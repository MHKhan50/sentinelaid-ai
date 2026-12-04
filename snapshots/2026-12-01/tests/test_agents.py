from agents import SYSTEM, run_pipeline
def test_humanitarian_safety_scope():
    assert "humanitarian" in SYSTEM.lower() and "targeting" in SYSTEM.lower()
def test_pipeline_callable():
    assert callable(run_pipeline)
