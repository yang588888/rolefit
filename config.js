// RoleFit config — the single place to wire payment + demo.
// Replace placeholders after the payment account is live (KYC approved).
(function () {
  var CFG = {
    checkoutUrl: "https://YOUR_STORE.lemonsqueezy.com/buy/YOUR_PRODUCT_ID",
    tryFreeUrl:  "/app.html",
    contactEmail: "hello@rolefit.app"
  };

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
})();
