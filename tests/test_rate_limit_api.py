"""API-level rate limit test: over-limit requests get 429 before hitting the LLM."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from api import handle_tailor  # noqa: E402


class CountingEngine:
    def __init__(self):
        self.calls = 0
    def tailor(self, resume, jd, llm=None):
        self.calls += 1
        return {"tailored": "OK", "keywords": [], "match_score": 0, "match_summary": "x"}


class TestApiRateLimit(unittest.TestCase):
    def test_over_limit_returns_429_without_calling_engine(self):
        from rate_limit import RateLimiter
        rl = RateLimiter(max_calls=1, window_seconds=3600, clock=lambda: 5000.0)
        eng = CountingEngine()
        status1, _ = handle_tailor({"resume": "r", "jd": "j"}, engine=eng, limiter=rl, client_key="ip1")
        status2, body2 = handle_tailor({"resume": "r", "jd": "j"}, engine=eng, limiter=rl, client_key="ip1")
        self.assertEqual(status1, 200)
        self.assertEqual(status2, 429)
        self.assertIn("error", body2)
        self.assertEqual(eng.calls, 1)  # engine never called on the blocked request

    def test_no_limiter_keeps_existing_behavior(self):
        eng = CountingEngine()
        status, _ = handle_tailor({"resume": "r", "jd": "j"}, engine=eng)
        self.assertEqual(status, 200)
        self.assertEqual(eng.calls, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
