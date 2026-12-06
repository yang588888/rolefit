"""License/credit system tests — public seam: issue, redeem, consume."""
import sys
import unittest
from pathlib import Path
import tempfile
import os

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from license_store import LicenseStore  # noqa: E402


class TestLicenseStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.tmp.close()
        self.store = LicenseStore(self.tmp.name)

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_issue_and_redeem(self):
        self.store.issue("ROLE-TEST-001", credits=10)
        self.assertEqual(self.store.redeem("ROLE-TEST-001"), 10)

    def test_consume_decrements_credits(self):
        self.store.issue("K", credits=3)
        self.assertTrue(self.store.consume("K"))
        self.assertTrue(self.store.consume("K"))
        self.assertEqual(self.store.remaining("K"), 1)

    def test_consume_fails_when_exhausted(self):
        self.store.issue("K", credits=1)
        self.assertTrue(self.store.consume("K"))
        self.assertFalse(self.store.consume("K"))
        self.assertEqual(self.store.remaining("K"), 0)

    def test_unknown_key(self):
        self.assertIsNone(self.store.redeem("NOPE"))
        self.assertFalse(self.store.consume("NOPE"))
        self.assertEqual(self.store.remaining("NOPE"), 0)

    def test_persistence_across_instances(self):
        self.store.issue("PERSIST", credits=5)
        self.store.consume("PERSIST")
        # new instance reading the same file
        store2 = LicenseStore(self.tmp.name)
        self.assertEqual(store2.remaining("PERSIST"), 4)

    def test_issue_is_idempotent(self):
        self.store.issue("K", credits=10)
        self.store.issue("K", credits=10)  # duplicate webhook delivery
        self.assertEqual(self.store.remaining("K"), 10)

    def test_keys_are_case_sensitive(self):
        self.store.issue("ABC", credits=1)
        self.assertEqual(self.store.remaining("abc"), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
