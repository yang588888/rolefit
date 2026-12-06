"""Rate limiter tests — public seam: RateLimiter.allow(key) -> bool."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from rate_limit import RateLimiter  # noqa: E402


class TestRateLimiter(unittest.TestCase):
    def test_allows_up_to_limit(self):
        rl = RateLimiter(max_calls=3, window_seconds=3600, clock=lambda: 1000.0)
        self.assertTrue(rl.allow("1.2.3.4"))
        self.assertTrue(rl.allow("1.2.3.4"))
        self.assertTrue(rl.allow("1.2.3.4"))

    def test_blocks_over_limit(self):
        rl = RateLimiter(max_calls=2, window_seconds=3600, clock=lambda: 1000.0)
        rl.allow("1.2.3.4")
        rl.allow("1.2.3.4")
        self.assertFalse(rl.allow("1.2.3.4"))

    def test_keys_are_independent(self):
        rl = RateLimiter(max_calls=1, window_seconds=3600, clock=lambda: 1000.0)
        self.assertTrue(rl.allow("a"))
        self.assertTrue(rl.allow("b"))
        self.assertFalse(rl.allow("a"))

    def test_window_expiry_resets(self):
        clock = {"t": 1000.0}
        rl = RateLimiter(max_calls=1, window_seconds=10, clock=lambda: clock["t"])
        self.assertTrue(rl.allow("a"))
        self.assertFalse(rl.allow("a"))
        clock["t"] = 1011.0  # 11s later, window expired
        self.assertTrue(rl.allow("a"))

    def test_remaining_returns_count(self):
        clock = {"t": 1000.0}
        rl = RateLimiter(max_calls=3, window_seconds=60, clock=lambda: clock["t"])
        rl.allow("a"); rl.allow("a")
        self.assertEqual(rl.remaining("a"), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
