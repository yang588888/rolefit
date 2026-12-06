"""HTTP API seam tests — the public contract that the browser calls."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from api import handle_tailor  # noqa: E402


class FakeEngine:
    def tailor(self, resume, jd, llm=None):
        return {"tailored": "OK", "keywords": ["SQL"], "match_score": 50}


class TestHandleTailor(unittest.TestCase):
    def test_valid_payload_returns_result(self):
        payload = {"resume": "my resume", "jd": "job with SQL"}
        with patch("api.TailorEngine", return_value=FakeEngine()):
            status, body = handle_tailor(payload)
        self.assertEqual(status, 200)
        self.assertEqual(body["tailored"], "OK")
        self.assertEqual(body["match_score"], 50)

    def test_missing_resume_returns_400(self):
        with patch("api.TailorEngine", return_value=FakeEngine()):
            status, body = handle_tailor({"jd": "some job"})
        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_missing_jd_returns_400(self):
        with patch("api.TailorEngine", return_value=FakeEngine()):
            status, body = handle_tailor({"resume": "some resume"})
        self.assertEqual(status, 400)

    def test_empty_strings_returns_400(self):
        with patch("api.TailorEngine", return_value=FakeEngine()):
            status, body = handle_tailor({"resume": "   ", "jd": ""})
        self.assertEqual(status, 400)

    def test_input_length_is_capped(self):
        huge = "x" * 100000
        with patch("api.TailorEngine", return_value=FakeEngine()):
            status, body = handle_tailor({"resume": huge, "jd": "job"})
        self.assertEqual(status, 400)
        self.assertIn("too long", body["error"].lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
