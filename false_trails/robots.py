import time
import threading
from urllib.parse import urlparse
from typing import Optional
import requests

_MAX_ROBOTS_BYTES = 256_000  # avoid huge downloads

class RobotsGuard:
    """
    Minimal robots.txt guardian with per-domain cache.
    - respects: if False, always allow
    - cache_minutes: refetch policy file after this many minutes
    - session: optional requests.Session to reuse connection/headers
    """
    def __init__(self, respect: bool = True, cache_minutes: int = 60,
                 session: Optional[requests.Session] = None):
        self.respect = respect
        self.cache_minutes = cache_minutes
        self.session = session or requests.Session()
        self._cache: dict[str, dict[str, object]] = {}  # { base: {"ts": float, "txt": str} }
        self._lock = threading.Lock()

    def _fetch_robots_txt(self, base_url: str) -> str:
        try:
            r = self.session.get(f"{base_url}/robots.txt", timeout=8, allow_redirects=True)
            if r.status_code == 200 and r.headers.get("content-type","").lower().startswith("text"):
                text = r.text
                if len(text.encode("utf-8", errors="ignore")) <= _MAX_ROBOTS_BYTES:
                    return text
        except Exception:
            pass
        # For 404/403/timeout/etc: default to allowing (defensive, low-rate tool)
        return ""

    def disallow(self, url: str) -> bool:
        """Return True if robots.txt disallows fetching `url`."""
        if not self.respect:
            return False

        parsed = urlparse(url)
        base = f"{parsed.scheme}://{parsed.netloc}"
        path = parsed.path or "/"
        now = time.time()

        with self._lock:
            entry = self._cache.get(base)
            if not entry or (now - entry["ts"] > self.cache_minutes * 60):
                txt = self._fetch_robots_txt(base)
                self._cache[base] = {"ts": now, "txt": txt}
            else:
                txt = entry["txt"]  # type: ignore[assignment]

        # root paths are always allowed
        if path in ("", "/"):
            return False

        # Very simple parser: only Disallow lines, no UA sections (good enough for our slow tool)
        for line in str(txt).splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.lower().startswith("disallow:"):
                rule = line.split(":", 1)[1].strip()
                if rule and path.startswith(rule):
                    return True
        return False
