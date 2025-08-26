import pytest

@pytest.fixture(scope="session")
def sample_conditions():
    """Provide a tuple (latency, loss, jitter, bandwidth)."""
    return 120, 7.0, 30.0, 200.0