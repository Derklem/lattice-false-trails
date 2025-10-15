from false_trails.jitter import next_sleep
def test_range():
    for _ in range(50):
        v = next_sleep(10, 20)
        assert 8.5 <= v <= 23.0
