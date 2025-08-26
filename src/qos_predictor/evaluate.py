from .train import train_model
from .config import PROCESSED, REPORTS, ARTIFACTS
import pandas as pd
import json
import joblib
from sklearn.metrics import accuracy_score


def evaluate():
    """Evaluate trained model on test set and return a metrics dict.

    Prefer the saved `metrics.json` in `REPORTS/`. If it's missing, try loading
    the persisted model in `ARTIFACTS/` and compute accuracy on the test CSV.
    """
    test_csv = PROCESSED / "test.csv"
    if not test_csv.exists():
        raise SystemExit("No test set found. Run generate first.")

    df = pd.read_csv(test_csv)
    print(f"[evaluate] loaded {len(df)} test samples")

    metrics_file = REPORTS / "metrics.json"
    if metrics_file.exists():
        with open(metrics_file, "r") as f:
            metrics = json.load(f)
        return metrics

    # Fallback: compute accuracy from saved model if available
    model_path = ARTIFACTS / "qos_tree.joblib"
    if model_path.exists():
        model = joblib.load(model_path)
        FEATURES = ["latency_ms", "jitter_ms", "loss_pct", "bandwidth_kbps"]
        if "label" in df.columns and all(feat in df.columns for feat in FEATURES):
            y_true = df["label"].values
            X = df[FEATURES].values
            y_pred = model.predict(X)
            acc = float(accuracy_score(y_true, y_pred))
            return {"accuracy": acc, "count": len(df)}

    # As a last resort return minimal info
    return {"count": len(df)}