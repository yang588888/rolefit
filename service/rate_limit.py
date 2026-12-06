"""
Simple in-memory sliding-window rate limiter.

Per-key (client IP) call counting with a fixed time window. Good enough for an
MVP behind a single process; swap for Redis in multi-instance production.
"""
import threading
import time


class RateLimiter:
    def __init__(self, max_calls: int, window_seconds: int, clock=None):
        self.max_calls = max_calls
        self.window = window_seconds
        self._clock = clock or time.time
        self._hits = {}
        self._lock = threading.Lock()

    def _prune(self, key, now):
        timestamps = self._hits.get(key, [])
        cutoff = now - self.window
        fresh = [t for t in timestamps if t > cutoff]
        self._hits[key] = fresh
        return fresh

    def allow(self, key: str) -> bool:
        now = self._clock()
        with self._lock:
            fresh = self._prune(key, now)
            if len(fresh) >= self.max_calls:
                return False
            fresh.append(now)
            self._hits[key] = fresh
            return True

    def remaining(self, key: str) -> int:
        now = self._clock()
        with self._lock:
            fresh = self._prune(key, now)
            return max(0, self.max_calls - len(fresh))
