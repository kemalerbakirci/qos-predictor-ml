from src.qos_predictor import synth

def test_generate_creates_csv(tmp_path):
    train_p, test_p = synth.generate(n_samples=50, seed=42)
    assert train_p.exists()
    assert test_p.exists()