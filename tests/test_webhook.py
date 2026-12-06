"""Lemon Squeezy webhook tests: signature verification + license issuance."""
import sys
import unittest
import json
import hmac
import hashlib
import os
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "service"))

from webhook import handle_webhook  # noqa: E402
from license_store import LicenseStore  # noqa: E402

SECRET = "ls_wh_test_secret_123"


def signed_payload(payload_dict, secret=SECRET):
    raw = json.dumps(payload_dict, separators=(",", ":")).encode()
    sig = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return raw, sig


def order_payload(event="order_created", status="paid", test_mode=False, order_id="1174326"):
    return {
        "meta": {"event_name": event},
        "data": {
            "type": "orders",
            "id": order_id,
            "attributes": {
                "status": status,
                "test_mode": test_mode,
                "identifier": "abc-123",
                "user_email": "buyer@example.com",
                "first_order_item": {"product_name": "RoleFit Pro"},
            },
        },
    }


class TestWebhook(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        f.close()
        self.store = LicenseStore(f.name)
        self.path = f.name

    def tearDown(self):
        os.unlink(self.path)

    def test_valid_paid_order_issues_license(self):
        raw, sig = signed_payload(order_payload())
        status, body = handle_webhook(raw, sig, SECRET, self.store)
        self.assertEqual(status, 200)
        # license key derived from order id
        self.assertEqual(self.store.remaining("ROLE-1174326"), 10)

    def test_invalid_signature_rejected(self):
        raw, _ = signed_payload(order_payload())
        status, body = handle_webhook(raw, "deadbeef", SECRET, self.store)
        self.assertEqual(status, 401)
        self.assertEqual(self.store.remaining("ROLE-1174326"), 0)

    def test_test_mode_order_does_not_issue(self):
        raw, sig = signed_payload(order_payload(test_mode=True))
        status, body = handle_webhook(raw, sig, SECRET, self.store)
        self.assertEqual(status, 200)
        self.assertEqual(body.get("issued"), False)

    def test_non_paid_order_does_not_issue(self):
        raw, sig = signed_payload(order_payload(status="pending"))
        status, body = handle_webhook(raw, sig, SECRET, self.store)
        self.assertEqual(status, 200)
        self.assertEqual(body.get("issued"), False)

    def test_unrelated_event_ignored(self):
        raw, sig = signed_payload(order_payload(event="subscription_created"))
        status, body = handle_webhook(raw, sig, SECRET, self.store)
        self.assertEqual(status, 200)
        self.assertEqual(body.get("issued"), False)

    def test_duplicate_webhook_is_idempotent(self):
        raw, sig = signed_payload(order_payload())
        handle_webhook(raw, sig, SECRET, self.store)
        handle_webhook(raw, sig, SECRET, self.store)
        self.assertEqual(self.store.remaining("ROLE-1174326"), 10)

    def test_missing_secret_rejected(self):
        raw, sig = signed_payload(order_payload())
        status, body = handle_webhook(raw, sig, "", self.store)
        self.assertEqual(status, 503)

    def test_malformed_json_rejected(self):
        raw = b"not json"
        sig = hmac.new(SECRET.encode(), raw, hashlib.sha256).hexdigest()
        status, body = handle_webhook(raw, sig, SECRET, self.store)
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
