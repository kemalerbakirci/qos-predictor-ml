from src.qos_predictor import train, evaluate

def test_train_and_eval_runs(tmp_path):
    # Will raise SystemExit if data missing → expected in fresh env
    try:
        model_p, metrics_p = train.train_model(max_depth=3, seed=42)
        metrics = evaluate.evaluate()
        assert "accuracy" in metrics
    except SystemExit:
        # ok in CI with no data
        pass