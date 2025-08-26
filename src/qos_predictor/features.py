import pandas as pd

FEATURES = ["latency_ms", "jitter_ms", "loss_pct", "bandwidth_kbps"]

def normalize(df: pd.DataFrame) -> pd.DataFrame:
    """Min-max normalize features to [0,1] range for experimentation."""
    normed = df.copy()
    for col in FEATURES:
        min_v, max_v = df[col].min(), df[col].max()
        if max_v > min_v:
            normed[col] = (df[col] - min_v) / (max_v - min_v)
    return normed