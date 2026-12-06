"""
Lemon Squeezy webhook handler.

Verifies the HMAC-SHA256 X-Signature over the RAW body, then on a paid,
non-test `order_created` event issues a 10-credit license keyed by order id.
Idempotent: re-delivered webhooks do not overwrite credits.
"""
import hashlib
import hmac
import json
import logging

logger = logging.getLogger("rolefit.webhook")

CREDITS_PER_ORDER = 10
KEY_PREFIX = "ROLE-"


def verify_signature(raw_body: bytes, signature: str, secret: str) -> bool:
    if not secret or not signature:
        return False
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    # constant-time comparison to avoid timing attacks
    return hmac.compare_digest(expected, signature)


def handle_webhook(raw_body: bytes, signature: str, secret: str, licenses) -> tuple:
    """Public seam: return (http_status, body)."""
    if not secret:
        return 503, {"error": "Webhook secret not configured"}
    if not verify_signature(raw_body, signature, secret):
        return 401, {"error": "Invalid signature"}

    try:
        data = json.loads(raw_body)
        event = data["meta"]["event_name"]
        attrs = data["data"]["attributes"]
        order_id = str(data["data"]["id"])
    except (json.JSONDecodeError, KeyError, TypeError):
        return 400, {"error": "Malformed payload"}

    # Only real, paid orders grant credits.
    if event != "order_created":
        return 200, {"issued": False, "reason": "unrelated event"}
    if attrs.get("test_mode") is True:
        return 200, {"issued": False, "reason": "test mode"}
    if attrs.get("status") != "paid":
        return 200, {"issued": False, "reason": "not paid"}

    key = KEY_PREFIX + order_id
    licenses.issue(key, CREDITS_PER_ORDER)  # idempotent
    logger.info("issued license for order %s", order_id)
    return 200, {"issued": True, "license_key": key, "credits": CREDITS_PER_ORDER}
