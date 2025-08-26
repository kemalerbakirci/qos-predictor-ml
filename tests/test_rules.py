from src.qos_predictor.rules import best_qos

def test_qos0_good_network():
    dec = best_qos(latency_ms=20, loss_pct=0.1, jitter_ms=2, bandwidth_kbps=5000)
    assert dec.qos == 0

def test_qos2_bad_network():
    dec = best_qos(latency_ms=600, loss_pct=20, jitter_ms=120, bandwidth_kbps=20)
    assert dec.qos == 2