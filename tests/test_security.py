"""Security regression tests: no internal error leakage, no wildcard CORS."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from api import handle_tailor, RoleFitHandler  # noqa: E402


class BrokenEngine:
    def tailor(self, resume, jd, llm=None):
        raise RuntimeError("secret internal detail: /srv/keys/api.key leaked")


class TestErrorLeakage(unittest.TestCase):
    def test_engine_exception_does_not_leak_internal_detail(self):
        status, body = handle_tailor({"resume": "r", "jd": "j"}, engine=BrokenEngine())
        self.assertEqual(status, 502)
        self.assertNotIn("secret internal detail", str(body))
        self.assertNotIn("api.key", str(body))
        self.assertIn("error", body)


class TestCors(unittest.TestCase):
    def test_no_wildcard_cors_header(self):
        # Same-origin deployment: handler must not emit Access-Control-Allow-Origin: *
        handler = RoleFitHandler.__new__(RoleFitHandler)
        sent = {}
        handler.send_response = lambda code: sent.update(code=code)
        handler.send_header = lambda k, v: sent.update({k: v})
        handler.end_headers = lambda: None
        handler.wfile = type("W", (), {"write": lambda self, d: None})()
        handler._send(200, {"ok": True})
        self.assertNotEqual(sent.get("Access-Control-Allow-Origin"), "*")


if __name__ == "__main__":
    unittest.main(verbosity=2)
