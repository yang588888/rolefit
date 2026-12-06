"""
RoleFit HTTP API — standard library only.

POST /api/tailor  {"resume": "...", "jd": "..."} -> {"tailored":..., "keywords":..., "match_score":...}
GET  /health      -> {"status":"ok"}

The LLM client is built lazily so importing this module (and running tests)
never requires credentials.
"""
import json
import logging
import os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

logger = logging.getLogger("rolefit.api")

from tailoring import TailorEngine
from rate_limit import RateLimiter
from license_store import LicenseStore
from webhook import handle_webhook
from waitlist import WaitlistStore

# Static site lives one directory up; served same-origin so /api/tailor just works.
STATIC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAX_LEN = 20000
# Free tier: 5 tailors/hour per IP — enough to try, costly to abuse.
_API_LIMITER = RateLimiter(
    max_calls=int(os.environ.get("RATE_LIMIT", "5")),
    window_seconds=3600,
)
# Paid licenses -> credit counts, persisted to disk.
_LICENSES = LicenseStore(os.environ.get("LICENSE_DB", os.path.join(STATIC_DIR, ".licenses.json")))
# Waitlist emails -> demand validation before paying for KYC.
_WAITLIST = WaitlistStore(os.environ.get("WAITLIST_DB", os.path.join(STATIC_DIR, ".waitlist.json")))


def handle_tailor(payload: dict, engine=None, llm=None, limiter=None, client_key=None, licenses=None):
    """Public seam: validate input, call the engine, return (status, body)."""
    if not isinstance(payload, dict):
        return 400, {"error": "Payload must be an object"}

    # License path: a valid, funded key grants a tailor and bypasses the free IP limit.
    key = payload.get("license_key")
    if key and licenses is not None:
        if licenses.redeem(key) is not None:  # key exists
            if not licenses.consume(key):
                return 402, {"error": "No credits left. Please top up."}
        # unknown key -> fall through to free IP limit below

    if not (key and licenses is not None and licenses.redeem(key) is not None):
        # No valid license: apply free-tier IP rate limit.
        if limiter is not None and client_key is not None:
            if not limiter.allow(client_key):
                return 429, {"error": "Too many requests. Please try again in an hour."}

    resume = payload.get("resume", "")
    jd = payload.get("jd", "")

    if not isinstance(resume, str) or not isinstance(jd, str):
        return 400, {"error": "resume and jd must be strings"}
    if not resume.strip() or not jd.strip():
        return 400, {"error": "resume and jd are required"}
    if len(resume) > MAX_LEN or len(jd) > MAX_LEN:
        return 400, {"error": "Input too long (max 20000 chars)"}

    eng = engine or TailorEngine()
    try:
        result = eng.tailor(resume, jd, llm)
    except Exception:
        # Log server-side for observability; never expose internals to the client.
        logger.exception("tailor failed")
        return 502, {"error": "Tailoring failed. Please try again."}
    if "error" in result:
        logger.warning("tailor returned error: %s", result["error"])
        return 502, {"error": "Tailoring failed. Please try again."}
    return 200, result


def handle_issue(payload: dict, admin_token: str, provided_token: str, licenses=None):
    """Admin-only seam: create a license with N credits after payment."""
    if provided_token != admin_token or not admin_token:
        return 403, {"error": "Forbidden"}
    key = payload.get("license_key") if isinstance(payload, dict) else None
    credits = payload.get("credits") if isinstance(payload, dict) else None
    if not isinstance(key, str) or not key.strip() or not isinstance(credits, int) or credits < 1:
        return 400, {"error": "license_key and positive credits are required"}
    if licenses is None:
        return 503, {"error": "License store unavailable"}
    licenses.issue(key.strip(), credits)
    return 200, {"license_key": key.strip(), "credits": credits}


class RoleFitHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def _send(self, status, body):
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        # Same-origin deployment: no CORS headers. If split-hosting is needed,
        # add an explicit origin allowlist here rather than a wildcard.
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self._send(200, {})

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok"})
        elif self.path == "/api/waitlist/count":
            # Public counter — useful social proof once it climbs.
            self._send(200, {"count": _WAITLIST.count()})
        elif self.path.startswith("/api/"):
            self._send(404, {"error": "Not found"})
        else:
            # Static files (/, /app.html, /styles.css, ...) served from STATIC_DIR
            super().do_GET()

    def do_POST(self):
        if self.path not in ("/api/tailor", "/api/license/issue", "/api/webhook", "/api/waitlist"):
            self._send(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 2 * MAX_LEN:
                self._send(400, {"error": "Input too long"})
                return
            raw = self.rfile.read(length)
        except (ValueError, OSError):
            self._send(400, {"error": "Invalid request"})
            return

        # Webhook needs the RAW body for signature verification.
        if self.path == "/api/webhook":
            signature = self.headers.get("X-Signature", "")
            secret = os.environ.get("LEMONSQUEEZY_WEBHOOK_SECRET", "")
            status, body = handle_webhook(raw, signature, secret, _LICENSES)
            self._send(status, body)
            return

        try:
            payload = json.loads(raw)
        except (ValueError, json.JSONDecodeError):
            self._send(400, {"error": "Invalid JSON"})
            return

        if self.path == "/api/waitlist":
            email = payload.get("email", "") if isinstance(payload, dict) else ""
            source = payload.get("source", "landing") if isinstance(payload, dict) else "landing"
            ok, message, is_new = _WAITLIST.add(email, source)
            status = 200 if ok else 400
            self._send(status, {"ok": ok, "message": message, "new": is_new,
                                "count": _WAITLIST.count()})
            return

        if self.path == "/api/license/issue":
            provided = self.headers.get("X-Admin-Token", "")
            admin_token = os.environ.get("ADMIN_TOKEN", "")
            status, body = handle_issue(payload, admin_token, provided, licenses=_LICENSES)
            self._send(status, body)
            return

        # Build the real LLM client lazily, per request.
        try:
            from llm_adapter import build_client
            llm = build_client()
        except RuntimeError:
            logger.exception("LLM client init failed")
            self._send(503, {"error": "Service temporarily unavailable."})
            return

        client_ip = self.client_address[0] if self.client_address else "unknown"
        status, body = handle_tailor(payload, llm=llm, limiter=_API_LIMITER,
                                     client_key=client_ip, licenses=_LICENSES)
        self._send(status, body)

    def log_message(self, fmt, *args):
        # Keep logs minimal; never log payload contents (may contain PII).
        pass


def main():
    port = int(os.environ.get("PORT", "8900"))
    host = os.environ.get("HOST", "0.0.0.0")  # cloud-ready; set HOST=127.0.0.1 locally
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    server = ThreadingHTTPServer((host, port), RoleFitHandler)
    print(f"RoleFit API listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
