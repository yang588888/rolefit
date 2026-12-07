// RoleFit config — the single place to wire payment + demo.
// Replace placeholders after the payment account is live (KYC approved).
(function () {
  var CFG = {
    // Live Dodo Payments checkout link (RoleFit Pro, $19 one-time, 10 tailors).
    checkoutUrl: "https://checkout.dodopayments.com/buy/pdt_0NtV98VsPwmhsGKHzmIn4?quantity=1&redirect_url=https%3A%2F%2Frolefit-8vku.onrender.com%2Fsuccess.html",
    tryFreeUrl:  "/app.html",
    contactEmail: "hello@rolefit.app"
  };

  // --- Traffic analytics (Abacus: free, no signup, CORS-enabled) ---
  var STATS = {
    base: "https://abacus.jasoncameron.dev",
    ns: "rolefit-yang"
  };

  function track(metric) {
    try {
      fetch(STATS.base + "/hit/" + STATS.ns + "/" + metric, { cache: "no-store" })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (metric === "unique-visits" && d && typeof d.value === "number") {
            var el = document.getElementById("visitCount");
            if (el && d.value >= 10) {
              el.textContent = d.value + " job seekers have used RoleFit";
              el.style.display = "block";
            }
          }
        })
        .catch(function () {});
    } catch (e) {}
  }

  // Page view always counts; unique visitor only once per browser.
  track("pageviews");
  try {
    if (!localStorage.getItem("rolefit_seen")) {
      localStorage.setItem("rolefit_seen", "1");
      track("unique-visits");
    }
  } catch (e) {
    track("unique-visits");
  }

  // Wire every checkout button to the real payment link.
  document.querySelectorAll("[data-checkout]").forEach(function (el) {
    el.addEventListener("click", function (e) {
      if (CFG.checkoutUrl.indexOf("YOUR_STORE") !== -1) {
        e.preventDefault();
        alert("Checkout link not configured yet. Set checkoutUrl in config.js once payment is live.");
      } else {
        e.preventDefault();
        window.location.href = CFG.checkoutUrl;
      }
    });
  });

  // Wire the "try free" link to the live demo.
  document.querySelectorAll("[data-tryfree]").forEach(function (el) {
    el.addEventListener("click", function (e) {
      e.preventDefault();
      if (CFG.tryFreeUrl.indexOf("YOUR_DEMO") !== -1) {
        alert("Free demo not live yet. Set tryFreeUrl in config.js.");
      } else {
        window.location.href = CFG.tryFreeUrl;
      }
    });
  });

  // Fallback: mailto if no payment link is set (for pre-sell validation).
  window.ROLEFIT_PRESELL_MAILTO =
    "mailto:" + CFG.contactEmail + "?subject=" +
    encodeURIComponent("I'll pay $19 for RoleFit");

  // --- Waitlist form (demand validation before payment verification) ---
  var form = document.getElementById("waitlistForm");
  if (form) {
    var emailEl = document.getElementById("waitlistEmail");
    var btn = document.getElementById("waitlistBtn");
    var msg = document.getElementById("waitlistMsg");
    var note = document.getElementById("waitlistNote");

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var email = (emailEl.value || "").trim();
      if (!email) return;

      btn.disabled = true;
      btn.textContent = "Adding you...";
      msg.className = "waitlist-msg";
      msg.textContent = "";

      // Intent signal: someone actually typed an email and hit submit.
      track("waitlist-intent");

      fetch("/api/waitlist", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email, source: "landing" })
      })
        .then(function (r) {
          if (!r.ok) throw new Error("api unavailable");
          return r.json();
        })
        .then(function (data) {
          if (data && data.ok) {
            msg.className = "waitlist-msg ok";
            msg.textContent = data.new
              ? "You're on the list. We'll email you the moment it's live."
              : "You're already on the list — we'll be in touch.";
            form.style.display = "none";
            note.style.display = "none";
          } else {
            throw new Error("not ok");
          }
        })
        .catch(function () {
          // Static hosting (GitHub Pages) has no backend — open the mail client instead.
          var subject = encodeURIComponent("RoleFit early access — $9");
          var body = encodeURIComponent(
            "Hi, I'd like early access to RoleFit Pro at $9.\n\nMy email: " + email
          );
          msg.className = "waitlist-msg ok";
          msg.innerHTML = 'Almost there — <a href="mailto:' + CFG.contactEmail +
            '?subject=' + subject + '&body=' + body + '">click here to send us your email</a>, ' +
            'or write to <strong>' + CFG.contactEmail + '</strong>.';
          // Also auto-open the mail client as a convenience.
          window.location.href = "mailto:" + CFG.contactEmail +
            "?subject=" + subject + "&body=" + body;
          btn.disabled = false;
          btn.textContent = "Reserve my spot — $19";
        });
    });
  }
})();
