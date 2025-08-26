from __future__ import annotations
import argparse
import json
from pathlib import Path

import joblib
import numpy as np

from typing import List

from .config import ARTIFACTS
from .rules import best_qos

MODEL_PATH: Path = ARTIFACTS / "qos_tree.joblib"


def _tree_path_explanation(clf, x: np.ndarray, feature_names: List[str]) -> List[str]:
    """Return simple, human‑readable split conditions followed for sample x.
    Works with sklearn DecisionTree-like classifiers.
    """
    # Guard: if the model doesn't expose a sklearn-like tree, bail out gracefully
    if not hasattr(clf, "tree_") or not hasattr(clf, "decision_path"):
        return []

    tree = clf.tree_
    node_indicator = clf.decision_path(x)
    leave_id = clf.apply(x)[0]

    feature = tree.feature
    threshold = tree.threshold

    # indices of the nodes visited by x
    node_index = node_indicator.indices[node_indicator.indptr[0] : node_indicator.indptr[1]]

    lines: List[str] = []
    for node_id in node_index:
        if leave_id == node_id:
            break  # reached leaf
        feat_idx = int(feature[node_id])
        if feat_idx < 0:
            continue
        thr = float(threshold[node_id])
        val = float(x[0, feat_idx])
        op = "<=" if val <= thr else ">"
        lines.append(f"{feature_names[feat_idx]} {op} {thr:.2f} (value {val:.2f})")
    return lines


def recommend(latency: float, loss: float, jitter: float, bandwidth: float) -> None:
    """
    Print a JSON object with:
      - inputs (validated)
      - ml_qos: model prediction (0/1/2)
      - ml_confidence: probability of the predicted class (if available)
      - rule_qos + rule_reason: baseline rule-of-thumb decision
      - agreement: whether ML and rule agree
      - ml_path: interpretable split conditions taken by the tree (if available)
    """
    if not MODEL_PATH.exists():
        raise SystemExit(
            f"No model found at {MODEL_PATH}. Train first: "
            "python -m src.qos_predictor.main train"
        )

    # Basic input validation / clipping to sane ranges
    latency = float(max(0.0, latency))
    jitter = float(max(0.0, jitter))
    loss = float(min(max(0.0, loss), 100.0))  # percent
    bandwidth = float(max(0.0, bandwidth))    # kbps

    clf = joblib.load(MODEL_PATH)

    feature_names = ["latency_ms", "jitter_ms", "loss_pct", "bandwidth_kbps"]
    x = np.array([[latency, jitter, loss, bandwidth]], dtype=float)

    # Model prediction + confidence (if supported)
    ml_pred = int(clf.predict(x)[0])
    ml_conf = None
    if hasattr(clf, "predict_proba"):
        probs = clf.predict_proba(x)
        # Map predicted class to its probability using clf.classes_
        try:
            class_index = list(clf.classes_).index(ml_pred)
            ml_conf = float(probs[0][class_index])
        except Exception:
            ml_conf = float(np.max(probs))

    # Rule baseline
    rule = best_qos(latency_ms=latency, loss_pct=loss, jitter_ms=jitter, bandwidth_kbps=bandwidth)

    # Simple interpretation for tree models
    ml_path = _tree_path_explanation(clf, x, feature_names)

    out = {
        "inputs": {
            "latency_ms": latency,
            "loss_pct": loss,
            "jitter_ms": jitter,
            "bandwidth_kbps": bandwidth,
        },
        "ml_qos": ml_pred,
        "ml_confidence": None if ml_conf is None else round(ml_conf, 4),
        "rule_qos": rule.qos,
        "rule_reason": rule.reason,
        "agreement": ml_pred == rule.qos,
        "ml_path": ml_path,
        "model_path": str(MODEL_PATH),
    }
    print(json.dumps(out, indent=2))


def _cli() -> None:
    p = argparse.ArgumentParser(description="Recommend MQTT QoS using ML and rules baseline")
    p.add_argument("--latency", type=float, required=True, help="Latency in ms")
    p.add_argument("--loss", type=float, required=True, help="Packet loss in percent")
    p.add_argument("--jitter", type=float, required=True, help="Jitter in ms")
    p.add_argument("--bandwidth", type=float, required=True, help="Bandwidth in kbps")
    a = p.parse_args()
    recommend(a.latency, a.loss, a.jitter, a.bandwidth)


if __name__ == "__main__":
    _cli()