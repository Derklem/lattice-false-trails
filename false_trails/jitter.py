import random

def next_sleep(min_s: int, max_s: int) -> float:
    """Generate jittered sleep interval between min_s and max_s."""
    base = random.uniform(min_s, max_s)
    # Add ±15% jitter for natural variation
    return base * random.uniform(0.85, 1.15)