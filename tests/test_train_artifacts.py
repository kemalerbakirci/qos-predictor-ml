import json
from pathlib import Path

from src.qos_predictor import synth, train, evaluate


def test_training_creates_artifacts(tmp_path):
    # generate small dataset
    synth.generate(n_samples=80, seed=123)

    model_p, metrics_p = train.train_model(max_depth=3, seed=123)

    assert Path(model_p).exists()
    assert Path(metrics_p).exists()

    metrics = evaluate.evaluate()
    assert "accuracy" in metrics
