import time
import threading
from urllib.parse import urlparse
from typing import Optional
import requests

class RobotsGuard:
    def __init__(self, respect: bool = True, cache_minutes: int = 60, session: Optional[requests.Session] = None):
        self.respect = respect
        self.cache_minutes = cache_minutes
        self.session = session or requests.Session()
        self.cache = {}
        self.lock = threading.Lock()

    def _fetch_robots_txt(self, base_url: str) -> str:
        """Fetch and cache robots.txt content."""
        try:
            parsed = urlparse(base_url)
            robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
            r = self.session.get(robots_url, timeout=8)
            if r.status_code == 200:
                return r.text
        except Exception:
            pass
        return ""

    def disallow(self, url: str) -> bool:
        """Check if URL is disallowed by robots.txt."""
        if not self.respect:
            return False

        parsed = urlparse(url)
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        
        now = time.time()
        with self.lock:
            cache_entry = self.cache.get(base_url)
            if not cache_entry or now - cache_entry["timestamp"] > self.cache_minutes * 60:
                robots_content = self._fetch_robots_txt(base_url)
                self.cache[base_url] = {
                    "timestamp": now,
                    "content": robots_content
                }
            else:
                robots_content = cache_entry["content"]

        # Simple robots.txt parsing - only check root paths for this tool
        if not parsed.path or parsed.path in ('/', ''):
            return False

        for line in robots_content.splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if line.lower().startswith('disallow:'):
                try:
                    rule = line.split(':', 1)[1].strip()
                    if rule and parsed.path.startswith(rule):
                        return True
                except IndexError:
                    continue
        return False