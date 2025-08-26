from __future__ import annotations
from dataclasses import dataclass
from .config import Thresholds

@dataclass
class QosDecision:
    qos: int
    reason: str

def best_qos(latency_ms: float, loss_pct: float, jitter_ms: float, bandwidth_kbps: float,
             thr: Thresholds = Thresholds()) -> QosDecision:
    """
    Rule-of-thumb oracle for labeling.
    Keep it simple & explainable; we’ll learn this with ML and compare.
    """
    # Hard case: clearly bad network → QoS2 (exactly-once)
    if loss_pct >= thr.LOSS_QOS2_MIN or (latency_ms >= thr.LAT_QOS2_HARD and jitter_ms >= thr.JITTER_QOS2_HARD):
        return QosDecision(2, "Unreliable path (high loss or severe latency+jitter) → QoS2")

    # Sweet spot: fast & stable → QoS0 (fire-and-forget)
    if loss_pct <= thr.LOSS_QOS0_MAX and latency_ms <= thr.LAT_QOS0_MAX and jitter_ms <= thr.JITTER_QOS0_MAX:
        return QosDecision(0, "Stable path (low loss/latency/jitter) → QoS0")

    # Otherwise: middle ground → QoS1 (at-least-once, duplicates tolerable)
    return QosDecision(1, "Moderate conditions or mixed signals → QoS1")