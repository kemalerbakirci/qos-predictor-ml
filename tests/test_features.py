import pandas as pd
import pytest

from src.qos_predictor.features import normalize


def test_normalize_basic():
    df = pd.DataFrame(
        {
            "latency_ms": [10.0, 30.0, 20.0],
            "jitter_ms": [2.0, 6.0, 4.0],
            "loss_pct": [0.0, 2.0, 1.0],
            "bandwidth_kbps": [100.0, 200.0, 150.0],
            "label": [0, 1, 1],
        }
    )

    norm = normalize(df)

    for col in ["latency_ms", "jitter_ms", "loss_pct", "bandwidth_kbps"]:
        assert pytest.approx(0.0, rel=1e-6) == float(norm[col].min())
        assert pytest.approx(1.0, rel=1e-6) == float(norm[col].max())
