"""Full end-to-end verification of the deployed RoleFit site."""
import json
import re
import sys
import urllib.error
import urllib.request

PAGES = "https://yang588888.github.io/rolefit"
API = "https://rolefit-8vku.onrender.com"

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + ("  " + detail if detail else ""), flush=True)


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=timeout)


# 1. All pages return 200
for path in ["/", "/app.html", "/success.html", "/privacy.html", "/terms.html",
             "/refund.html", "/styles.css", "/config.js", "/robots.txt",
             "/sitemap.xml", "/seo/tailor-resume-to-job-description.html",
             "/seo/ats-resume-keywords.html", "/seo/best-ai-resume-tailor.html"]:
    try:
        r = get(PAGES + path)
        check(f"page {path}", r.status == 200, f"{r.status} {len(r.read())}b")
    except Exception as e:
        check(f"page {path}", False, type(e).__name__)

# 2. Encoding correctness — no mojibake
try:
    html = get(PAGES + "/").read().decode("utf-8", "strict")
    check("encoding: em-dash present", "—" in html)
    check("encoding: checkmark present", "✓" in html)
    check("encoding: no mojibake", "✕?" not in html and "â€" not in html)
except Exception as e:
    check("encoding read", False, str(e)[:60])

# 3. Waitlist form present and wired
try:
    check("waitlist form exists", 'id="waitlistForm"' in html)
    check("waitlist input exists", 'id="waitlistEmail"' in html)
    check("early access badge", "EARLY ACCESS" in html or "Early Access" in html)
    check("early bird hook", "$9" in html)
except Exception as e:
    check("waitlist structure", False, str(e)[:60])

# 4. config.js has mailto fallback
try:
    cfg = get(PAGES + "/config.js").read().decode("utf-8", "strict")
    check("config: mailto fallback", "mailto:" in cfg)
    check("config: waitlist handler", "waitlistForm" in cfg)
except Exception as e:
    check("config.js read", False, str(e)[:60])

# 5. app.html points at live API on static host
try:
    app = get(PAGES + "/app.html").read().decode("utf-8", "strict")
    check("app: github.io API redirect", "github.io" in app and "rolefit-8vku.onrender.com" in app)
    check("app: license input", 'id="licenseKey"' in app)
except Exception as e:
    check("app.html read", False, str(e)[:60])

# 6. Live API health
try:
    r = get(API + "/health", timeout=120)
    body = json.loads(r.read())
    check("api /health", r.status == 200 and body.get("status") == "ok", str(body))
except Exception as e:
    check("api /health", False, type(e).__name__)

# 7. Live API real tailoring call
try:
    payload = json.dumps({
        "resume": "Senior PM. Led a 12-person team. Shipped B2B SaaS from 0 to 3M ARR.",
        "jd": "Need a product leader with B2B SaaS and product-led growth experience."
    }).encode()
    req = urllib.request.Request(API + "/api/tailor", data=payload, method="POST",
                                 headers={"Content-Type": "application/json"})
    r = urllib.request.urlopen(req, timeout=240)
    d = json.loads(r.read())
    ok = r.status == 200 and len(d.get("tailored") or "") > 100 and isinstance(d.get("match_score"), int)
    check("api /api/tailor", ok, f"score={d.get('match_score')} len={len(d.get('tailored') or '')}")
except Exception as e:
    check("api /api/tailor", False, type(e).__name__ + " " + str(e)[:60])

# 8. SEO canonical + meta
try:
    seo = get(PAGES + "/seo/tailor-resume-to-job-description.html").read().decode("utf-8", "strict")
    check("seo: canonical", 'rel="canonical"' in seo)
    check("seo: meta description", 'name="description"' in seo)
except Exception as e:
    check("seo read", False, str(e)[:60])

print("\n" + "=" * 50)
passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
print(f"TOTAL: {passed}/{total} passed")
if passed != total:
    print("FAILURES:")
    for n, ok, d in results:
        if not ok:
            print(f"  - {n}: {d}")
    sys.exit(1)
print("ALL CHECKS PASSED")
