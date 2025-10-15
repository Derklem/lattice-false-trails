from pydantic import ValidationError
from false_trails.runner import TargetConfig
def test_minimal():
    TargetConfig(
        targets=["https://example.org"],
        interval_seconds={"min":45,"max":120}
    )
