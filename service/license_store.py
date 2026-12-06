"""
License / credit store — file-backed, zero dependencies.

A license key maps to a remaining credit count. Issue on payment (or webhook),
consume one credit per tailor. Suitable for single-instance MVP; move to a
database for multi-instance production.
"""
import json
import os
import threading


class LicenseStore:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()
        self._data = self._load()

    def _load(self) -> dict:
        if not os.path.exists(self.path):
            return {}
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}

    def _save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._data, f)
        os.replace(tmp, self.path)

    def issue(self, key: str, credits: int) -> None:
        """Idempotent: issuing an existing key does not reset/overwrite credits."""
        with self._lock:
            if key in self._data:
                return
            self._data[key] = {"credits": int(credits)}
            self._save()

    def redeem(self, key: str):
        """Credits remaining for a key, or None if unknown."""
        with self._lock:
            rec = self._data.get(key)
            return rec["credits"] if rec else None

    def remaining(self, key: str) -> int:
        rec = self._data.get(key)
        return rec["credits"] if rec else 0

    def consume(self, key: str) -> bool:
        """Atomically spend one credit. Returns False if unknown or exhausted."""
        with self._lock:
            rec = self._data.get(key)
            if not rec or rec["credits"] <= 0:
                return False
            rec["credits"] -= 1
            self._save()
            return True
