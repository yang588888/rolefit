"""
Waitlist store 鈥?collects emails from people who want RoleFit Pro.

Zero dependencies, file-backed. Used to validate demand before paying for KYC.
"""
import json
import os
import re
import threading
import time

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")


class WaitlistStore:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()

    def _load(self) -> list:
        if not os.path.exists(self.path):
            return []
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def _save(self, rows):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)

    def add(self, email: str, source: str = "landing") -> tuple:
        """Return (ok, message, is_new)."""
        email = (email or "").strip().lower()
        if not _EMAIL_RE.match(email):
            return False, "That doesn't look like a valid email.", False
        with self._lock:
            rows = self._load()
            if any(r["email"] == email for r in rows):
                return True, "You're already on the list.", False
            rows.append({"email": email, "source": source, "ts": int(time.time())})
            self._save(rows)
            return True, "You're on the list.", True

    def count(self) -> int:
        return len(self._load())
