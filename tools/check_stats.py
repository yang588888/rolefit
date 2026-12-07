"""Check RoleFit traffic and intent metrics at any time."""
import json
import sys
import time
import urllib.error
import urllib.request

BASE = "https://abacus.jasoncameron.dev"
NS = "rolefit-yang"

METRICS = [
    ("pageviews", "Total pageviews"),
    ("unique-visits", "Unique visitors"),
    ("waitlist-intent", "Waitlist intent (clicked button)"),
]


def getv(metric, tries=4):
    for a in range(tries):
        try:
            r = urllib.request.Request(f"{BASE}/get/{NS}/{metric}",
                                       headers={"User-Agent": "RoleFit"})
            with urllib.request.urlopen(r, timeout=25) as resp:
                return json.loads(resp.read()).get("value", 0)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 0
            if a == tries - 1:
                return None
            time.sleep(2)
        except Exception:
            if a == tries - 1:
                return None
            time.sleep(2)


def main():
    print("=" * 56)
    print("RoleFit dashboard")
    print("Site: https://yang588888.github.io/rolefit/")
    print("=" * 56)

    data = {}
    for key, label in METRICS:
        v = getv(key)
        data[key] = v
        shown = "unavailable" if v is None else str(v)
        print(f"{label:36s} {shown}")

    pv = data.get("pageviews") or 0
    uv = data.get("unique-visits") or 0
    intent = data.get("waitlist-intent") or 0

    print("-" * 56)
    if uv > 0:
        rate = round(intent / uv * 100, 1)
        print(f"{'Intent rate':36s} {rate}%  ({intent}/{uv})")
    else:
        print(f"{'Intent rate':36s} -- (no visitors yet)")

    print("-" * 56)
    if uv == 0:
        verdict = "No visitors yet -- start promoting."
    elif uv < 10:
        verdict = "Just starting -- keep promoting, sample too small."
    elif intent == 0:
        verdict = "Visitors but no intent -- check copy or price."
    elif intent / max(uv, 1) < 0.03:
        verdict = "Low intent -- optimize the pricing block."
    else:
        verdict = "Healthy intent -- worth doing KYC and pushing hard."
    print("Verdict:", verdict)
    print("=" * 56)
    return 0


if __name__ == "__main__":
    sys.exit(main())
