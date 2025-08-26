from pydantic import BaseModel, Field

class NetworkSample(BaseModel):
    latency_ms: float = Field(..., ge=0)
    loss_pct: float = Field(..., ge=0, le=100)
    jitter_ms: float = Field(..., ge=0)
    bandwidth_kbps: float = Field(..., ge=0)

class PredictionResult(BaseModel):
    inputs: NetworkSample
    ml_qos: int
    rule_qos: int
    agreement: bool