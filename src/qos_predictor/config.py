from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass

# Resolve project root from this file location: .../src/qos_predictor/config.py -> repo root
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"
MODELS = ROOT / "models"
ARTIFACTS = MODELS / "artifacts"
REPORTS = MODELS / "reports"

@dataclass(frozen=True)
class Thresholds:
    # Very conservative starter thresholds (we’ll tune later)
    LOSS_QOS0_MAX: float = 1.0     # %
    LAT_QOS0_MAX: int = 50         # ms
    JITTER_QOS0_MAX: int = 20      # ms

    LOSS_QOS2_MIN: float = 10.0    # %
    LAT_QOS2_HARD: int = 200       # ms
    JITTER_QOS2_HARD: int = 50     # ms

SEED = 42

def ensure_dirs() -> None:
    for p in (DATA, RAW, INTERIM, PROCESSED, MODELS, ARTIFACTS, REPORTS):
        p.mkdir(parents=True, exist_ok=True)