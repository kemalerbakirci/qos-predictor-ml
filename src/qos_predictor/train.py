from __future__ import annotations
import argparse, json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from .config import ensure_dirs, PROCESSED, ARTIFACTS, REPORTS, SEED

FEATURES = ["latency_ms", "jitter_ms", "loss_pct", "bandwidth_kbps"]

def train_model(max_depth: int = 4, seed: int = SEED) -> tuple[Path, Path]:
    ensure_dirs()
    train_csv = PROCESSED / "train.csv"
    test_csv  = PROCESSED / "test.csv"
    if not train_csv.exists() or not test_csv.exists():
        raise SystemExit("No processed data. Run: python -m src.qos_predictor.synth --n 1000")

    train_df = pd.read_csv(train_csv)
    test_df  = pd.read_csv(test_csv)

    X_train, y_train = train_df[FEATURES].values, train_df["label"].values
    X_test,  y_test  = test_df[FEATURES].values,  test_df["label"].values

    clf = DecisionTreeClassifier(max_depth=max_depth, random_state=seed)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    cm  = confusion_matrix(y_test, y_pred).tolist()

    model_path = ARTIFACTS / "qos_tree.joblib"
    joblib.dump(clf, model_path)

    metrics = {"accuracy": acc, "confusion_matrix": cm, "max_depth": max_depth, "seed": seed}
    metrics_path = REPORTS / "metrics.json"
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    return model_path, metrics_path

def cli():
    parser = argparse.ArgumentParser(description="Train QoS classifier")
    parser.add_argument("--max-depth", type=int, default=4)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    model_p, metrics_p = train_model(args.max_depth, args.seed)
    print(f"[train] model → {model_p}\n[train] metrics → {metrics_p}")

if __name__ == "__main__":
    cli()