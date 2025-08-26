from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from .config import ensure_dirs, PROCESSED, SEED
from .rules import best_qos

def generate(n_samples: int = 1000, seed: int = SEED) -> tuple[Path, Path]:
    rng = np.random.default_rng(seed)

    # Feature ranges (quick but realistic-ish)
    latency_ms   = rng.uniform(5, 400, size=n_samples)          # ms
    jitter_ms    = rng.uniform(0, 150, size=n_samples)          # ms
    loss_pct     = rng.uniform(0, 30, size=n_samples)           # %
    bandwidth_kb = rng.uniform(32, 20000, size=n_samples)       # kbps

    rows = []
    for L, J, P, B in zip(latency_ms, jitter_ms, loss_pct, bandwidth_kb):
        dec = best_qos(L, P, J, B)
        rows.append({"latency_ms": L, "jitter_ms": J, "loss_pct": P, "bandwidth_kbps": B, "label": dec.qos})

    df = pd.DataFrame(rows)

    # Simple stratified split
    train_df, test_df = train_test_split(df, test_size=0.2, random_state=seed, stratify=df["label"])
    ensure_dirs()
    train_path = PROCESSED / "train.csv"
    test_path  = PROCESSED / "test.csv"
    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)
    return train_path, test_path

def cli():
    parser = argparse.ArgumentParser(description="Generate synthetic network/QoS dataset")
    parser.add_argument("--n", "--n-samples", type=int, default=1000, dest="n")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    train_p, test_p = generate(args.n, args.seed)
    print(f"[synth] wrote: {train_p} and {test_p}")

if __name__ == "__main__":
    cli()