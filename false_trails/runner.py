import time
import random
import logging
import threading
import hashlib
import sys
import os
import signal
from pathlib import Path
from typing import List, Dict, Any
import requests
import yaml
from pydantic import BaseModel, HttpUrl, Field
from pydantic.v1 import validator

# Make sure local imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from jitter import next_sleep
    from robots import RobotsGuard
    from storage import RotatingLog
    from version import __version__
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all module files exist in false_trails/")
    sys.exit(1)


def load_config(path: str) -> 'TargetConfig':
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return TargetConfig(**data)
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in config: {e}")
    except Exception as e:
        raise ValueError(f"Failed to parse config: {e}")


def make_session(cfg: 'TargetConfig') -> requests.Session:
    s = requests.Session()
    s.headers.update({
        "User-Agent": f"lattice-false-trails/{__version__} (+https://github.com/Derklem/lattice-false-trails; respectful, allowlist-only)"
    })
    s.verify = bool(cfg.session.get("verify_tls", True))
    s.max_redirects = 3
    s.timeout = cfg.session.get("timeout_seconds", 12)
    return s


def pick_url(urls: List[str]) -> str:
    """Rotate target URLs hourly for distribution."""
    h = int(time.time() // 3600)
    bucket = sorted(urls, key=lambda u: hashlib.md5(f"{u}{h}".encode()).hexdigest())
    half = max(1, len(bucket) // 2)
    return random.choice(bucket[:half])


class TargetConfig(BaseModel):
    targets: List[HttpUrl] = Field(..., description="List of allowed target URLs")
    interval_seconds: Dict[str, int] = Field(..., description="Min/max sleep intervals")
    session: Dict[str, Any] = Field(default_factory=dict)
    robots: Dict[str, Any] = Field(default_factory=dict)
    runtime: Dict[str, Any] = Field(default_factory=dict)
    logging: Dict[str, Any] = Field(default_factory=dict)

    @validator('interval_seconds')
    def validate_intervals(cls, v):
        if 'min' not in v or 'max' not in v:
            raise ValueError('interval_seconds must have "min" and "max"')
        if v['min'] >= v['max'] or v['min'] < 10:
            raise ValueError('Invalid interval range')
        return v

    @validator('targets')
    def validate_targets(cls, v):
        if not v:
            raise ValueError('At least one target URL required')
        return v

    @validator('runtime', pre=True)
    def set_runtime_defaults(cls, v):
        v = v or {}
        v.setdefault('max_requests_per_hour', 40)
        v.setdefault('parallelism', 1)
        return v


class GracefulShutdown:
    def __init__(self):
        self.shutdown = False
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        self.shutdown = True
        logging.info(f"Shutdown signal {signum} received")


def run(config_path: str = "config.yaml"):
    shutdown = GracefulShutdown()
    cycle_count = 0
    start_time = time.time()

    try:
        cfg = load_config(config_path)
        logging.basicConfig(level=logging.INFO)
        logging.info(f"Starting lattice-false-trails v{__version__}")
        logging.info(f"Loaded {len(cfg.targets)} targets")

        log_handler = RotatingLog(cfg.logging)
        session = make_session(cfg)

        min_interval = cfg.interval_seconds['min']
        max_interval = cfg.interval_seconds['max']
        max_rph = cfg.runtime['max_requests_per_hour']
        parallelism = cfg.runtime['parallelism']

        robots_guard = RobotsGuard(
            respect=bool(cfg.robots.get("respect", True)),
            cache_minutes=int(cfg.robots.get("cache_minutes", 60)),
            session=session
        )

        urls = [str(u) for u in cfg.targets]
        logging.info(f"Config: {min_interval}-{max_interval}s, {parallelism} parallel, {max_rph}/hour")

        request_counter = 0
        hour_window_start = time.time()

        def make_request():
            nonlocal request_counter, hour_window_start
            now = time.time()
            if now - hour_window_start >= 3600:
                request_counter = 0
                hour_window_start = now
                log_handler.info("New hour - counter reset")

            if request_counter >= max_rph:
                log_handler.warning(f"Hourly limit {max_rph} reached")
                return False

            target_url = pick_url(urls)
            try:
                if robots_guard.disallow(target_url):
                    log_handler.info(f"robots.txt: {target_url}")
                    return False

                response = session.get(target_url, allow_redirects=True)
                response.raise_for_status()

                request_counter += 1
                log_handler.info(f"SUCCESS {target_url} -> {response.status_code} "
                                 f"({len(response.content)} bytes) [{request_counter}/{max_rph}]")
                return True
            except Exception as e:
                log_handler.warning(f"FAILED {target_url}: {str(e)[:50]}")
                return False

        logging.info("Starting production loop (Ctrl+C to stop)")

        while not shutdown.shutdown:
            cycle_count += 1
            threads = []
            cycle_success = [0]

            for _ in range(parallelism):
                def worker():
                    if make_request():
                        cycle_success[0] += 1

                t = threading.Thread(target=worker, daemon=True)
                t.start()
                threads.append(t)

            for t in threads:
                t.join()

            successful = cycle_success[0]
            log_handler.info(f"Cycle {cycle_count}: {successful}/{parallelism} successful")

            if not shutdown.shutdown:
                sleep_duration = next_sleep(min_interval, max_interval)
                log_handler.info(f"Sleeping {sleep_duration:.1f}s")

                sleep_remaining = sleep_duration
                while sleep_remaining > 0 and not shutdown.shutdown:
                    time.sleep(min(5.0, sleep_remaining))
                    sleep_remaining -= 5.0

        runtime = (time.time() - start_time) / 3600
        log_handler.info(f"Stopped after {runtime:.2f}h, {cycle_count} cycles")

    except Exception as e:
        logging.error(f"Fatal: {e}")
        raise


if __name__ == "__main__":
    config_file = sys.argv[1] if len(sys.argv) > 1 else "config.yaml"
    run(config_file)
