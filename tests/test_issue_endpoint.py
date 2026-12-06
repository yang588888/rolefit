"""Issue endpoint: admin-token protected license creation."""
import sys
import unittest
from pathlib import Path
import tempfile
import os

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from api import handle_issue  # noqa: E402
from license_store import LicenseStore  # noqa: E402


class TestIssueEndpoint(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        f.close()
        self.store = LicenseStore(f.name)
        self.path = f.name

    def tearDown(self):
        os.unlink(self.path)

    def test_valid_admin_token_issues_license(self):
        status, body = handle_issue(
            {"license_key": "NEWKEY", "credits": 10},
            admin_token="secret-admin", provided_token="secret-admin",
            licenses=self.store,
        )
        self.assertEqual(status, 200)
        self.assertEqual(self.store.remaining("NEWKEY"), 10)

    def test_wrong_token_rejected(self):
        status, body = handle_issue(
            {"license_key": "NEWKEY", "credits": 10},
            admin_token="secret-admin", provided_token="wrong",
            licenses=self.store,
        )
        self.assertEqual(status, 403)

    def test_missing_fields_rejected(self):
        status, body = handle_issue(
            {"credits": 10},
            admin_token="t", provided_token="t", licenses=self.store,
        )
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
