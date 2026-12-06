"""API integration: license key bypasses IP limit and consumes a credit."""
import sys
import unittest
import os
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from api import handle_tailor  # noqa: E402
from license_store import LicenseStore  # noqa: E402
from rate_limit import RateLimiter  # noqa: E402


class CountingEngine:
    def tailor(self, resume, jd, llm=None):
        return {"tailored": "OK", "keywords": [], "match_score": 0, "match_summary": "x"}


class TestLicenseApi(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        f.close()
        self.store = LicenseStore(f.name)
        self.path = f.name

    def tearDown(self):
        os.unlink(self.path)

    def test_valid_license_succeeds_and_consumes_credit(self):
        self.store.issue("GOOD", credits=2)
        rl = RateLimiter(max_calls=0, window_seconds=3600, clock=lambda: 1.0)  # IP limit exhausted
        status, body = handle_tailor(
            {"resume": "r", "jd": "j", "license_key": "GOOD"},
            engine=CountingEngine(), limiter=rl, client_key="ip", licenses=self.store
        )
        self.assertEqual(status, 200)
        self.assertEqual(self.store.remaining("GOOD"), 1)

    def test_exhausted_license_returns_402(self):
        self.store.issue("USED", credits=1)
        self.store.consume("USED")
        status, body = handle_tailor(
            {"resume": "r", "jd": "j", "license_key": "USED"},
            engine=CountingEngine(), licenses=self.store
        )
        self.assertEqual(status, 402)
        self.assertIn("error", body)

    def test_invalid_license_falls_back_to_ip_limit(self):
        rl = RateLimiter(max_calls=1, window_seconds=3600, clock=lambda: 1.0)
        status1, _ = handle_tailor(
            {"resume": "r", "jd": "j", "license_key": "FAKE"},
            engine=CountingEngine(), limiter=rl, client_key="ip", licenses=self.store
        )
        status2, _ = handle_tailor(
            {"resume": "r", "jd": "j", "license_key": "FAKE"},
            engine=CountingEngine(), limiter=rl, client_key="ip", licenses=self.store
        )
        self.assertEqual(status1, 200)
        self.assertEqual(status2, 429)

    def test_no_license_uses_ip_limit(self):
        rl = RateLimiter(max_calls=1, window_seconds=3600, clock=lambda: 1.0)
        status1, _ = handle_tailor({"resume": "r", "jd": "j"}, engine=CountingEngine(),
                                   limiter=rl, client_key="ip", licenses=self.store)
        status2, _ = handle_tailor({"resume": "r", "jd": "j"}, engine=CountingEngine(),
                                   limiter=rl, client_key="ip", licenses=self.store)
        self.assertEqual(status1, 200)
        self.assertEqual(status2, 429)


if __name__ == "__main__":
    unittest.main(verbosity=2)
