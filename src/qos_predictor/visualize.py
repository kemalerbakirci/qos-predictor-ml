import matplotlib.pyplot as plt
import numpy as np
from .config import REPORTS, PROCESSED
import pandas as pd
import joblib
from pathlib import Path

FEATURES = ["latency_ms", "jitter_ms", "loss_pct", "bandwidth_kbps"]

def plot_latency_loss_decision(model_path: Path, out_path: Path = REPORTS/"decision_surface.png"):
    """2D plot: latency vs loss → predicted QoS."""
    clf = joblib.load(model_path)

    # grid
    lat = np.linspace(0, 400, 100)
    loss = np.linspace(0, 30, 100)
    L, P = np.meshgrid(lat, loss)
    X = np.c_[L.ravel(), np.zeros_like(L.ravel()), P.ravel(), np.full_like(L.ravel(), 1000)]

    Z = clf.predict(X).reshape(L.shape)

    plt.figure(figsize=(6,4))
    cs = plt.contourf(L, P, Z, cmap="viridis", alpha=0.6)
    plt.colorbar(cs, label="Predicted QoS")
    plt.xlabel("Latency (ms)")
    plt.ylabel("Loss (%)")
    plt.title("Decision surface (latency vs loss)")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path)
    print(f"[visualize] wrote {out_path}")