import json
import subprocess
from pathlib import Path


def test_recommend_cli(tmp_path):
    # Ensure a model exists by generating small data and training
    subprocess.run(["python", "-m", "src.qos_predictor.main", "generate", "--n", "100"], check=True)
    subprocess.run(["python", "-m", "src.qos_predictor.main", "train", "--max-depth", "3"], check=True)

    # Call recommend and capture JSON
    p = subprocess.run([
        "python",
        "-m",
        "src.qos_predictor.main",
        "recommend",
        "--latency",
        "50",
        "--loss",
        "1",
        "--jitter",
        "5",
        "--bandwidth",
        "1000",
    ], capture_output=True, text=True, check=True)

    out = json.loads(p.stdout)
    # basic keys
    for k in ["inputs", "ml_qos", "rule_qos", "agreement", "model_path"]:
        assert k in out
    assert isinstance(out["ml_qos"], int)
    assert isinstance(out["agreement"], bool)
