(function () {
  var scriptEl = document.currentScript || document.querySelector('script[src*="checkout.js"]');
  var explicitKey = scriptEl && scriptEl.getAttribute("data-product");

  function injectSplitStyles() {
    if (document.getElementById("emo-split-style")) return;
    var st = document.createElement("style");
    st.id = "emo-split-style";
    st.textContent = [
      "@media (min-width: 900px) {",
      "  html, body { height: 100vh !important; max-height: 100vh !important; overflow: hidden !important; margin: 0 !important; padding: 12px 18px !important; max-width: 100% !important; box-sizing: border-box !important; display: flex !important; align-items: center !important; justify-content: center !important; }",
      "  .emo-split-shell { display: grid !important; grid-template-columns: 1.05fr 0.95fr !important; gap: 16px !important; width: 100% !important; max-width: 1360px !important; height: calc(100vh - 24px) !important; align-items: stretch !important; }",
      "  .emo-left-pane, .emo-right-pane { height: 100% !important; max-height: 100% !important; overflow: hidden !important; box-sizing: border-box !important; margin: 0 !important; max-width: 100% !important; display: flex !important; flex-direction: column !important; justify-content: center !important; }",
      "  .emo-left-pane h1 { font-size: 1.25rem !important; margin: 0 0 6px 0 !important; }",
      "  .emo-left-pane p { font-size: 0.84rem !important; margin: 0 0 10px 0 !important; line-height: 1.35 !important; }",
      "  .emo-left-pane label { font-size: 0.78rem !important; margin-top: 6px !important; margin-bottom: 2px !important; }",
      "  .emo-left-pane input, .emo-left-pane select { padding: 6px 9px !important; font-size: 0.88rem !important; margin-top: 2px !important; }",
      "  .emo-left-pane button { margin-top: 10px !important; padding: 9px !important; font-size: 0.9rem !important; }",
      "  .emo-left-pane .card, .emo-left-pane .res, .emo-left-pane #out, .emo-left-pane #result { margin-top: 10px !important; margin-bottom: 0 !important; padding: 10px 12px !important; font-size: 0.85rem !important; }",
      "  .emo-left-pane .grid { gap: 8px !important; margin-bottom: 8px !important; }",
      "}",
      "@media (max-width: 899px) { .emo-split-shell { display: flex; flex-direction: column; gap: 14px; } }"
    ].join("\n");
    document.head.appendChild(st);
  }

  function makeBtn(label, href, bg) {
    var el = document.createElement("a");
    el.textContent = label;
    el.href = href;
    el.target = "_blank";
    el.rel = "noopener";
    el.style.cssText = "flex:1 1 210px;text-align:center;display:inline-block;padding:9px 12px;background:" + bg + ";color:#fff;text-decoration:none;border-radius:7px;font-weight:700;font-size:0.84rem;";
    return el;
  }

  function cleanTxt(s) {
    var d = String.fromCharCode(36);
    return String(s || "").replace(/(^|[^0-9$]),500/g, "$1" + d + "1,500").replace(/\b(wasting|charge|Paying)\s*\+?\s*\/mo(nth)?/g, function (m, w, suf) {
      return w + " " + d + (w === "charge" ? "20" : "100") + "/mo" + (suf || "");
    });
  }

  function resolveInr(item, usdToInr) {
    var usdNum = parseFloat(String(item.usd_price || "0").replace(/[^0-9.]/g, "")) || 0;
    return (usdNum > 0 && usdToInr > 0) ? "\u20B9" + Math.round(usdNum * usdToInr).toLocaleString("en-IN") : (item.inr_price || "");
  }
  injectSplitStyles();
  var rightPane = document.createElement("div");
  rightPane.className = "emo-right-pane";
  rightPane.style.cssText = "padding:14px 16px;border:1px solid #cbd5e1;border-radius:12px;background:#f8fafc;color:#0f172a;text-align:left;font-family:system-ui,sans-serif;line-height:1.38;";
  rightPane.innerHTML = '<div style="text-align:center;color:#64748b;font-size:0.85rem;">Loading toolkit options...</div>';
  
  }

  var cfgUrl = new URL("../monetization_config.json?v=" + Date.now(), scriptEl ? scriptEl.src : window.location.href).href;
  Promise.all([
    fetch(cfgUrl).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }),
    fetch("https://er-api.com").then(function (r) { return r.json(); }).catch(function () { return null; })
  ]).then(function (pair) {
    var cfg = pair[0], fx = pair[1], rate = (fx && fx.rates && fx.rates.INR) ? fx.rates.INR : 92.40;
    var products = cfg.products || {}, key = (explicitKey && products[explicitKey]) ? explicitKey : "business_ai";
    if (!products[key]) throw new Error("Missing product key: " + key);
    renderBox(products[key], rate);
  }).catch(function (err) {
    var warn = document.createElement("div");
    warn.style.cssText = "margin-top:12px;padding:10px;background:#fef2f2;color:#b91c1c;border:1px solid #fecaca;border-radius:8px;font-size:0.82rem;";
    warn.textContent = "Checkout loader notice: " + err.message;
    (document.querySelector(".card") || document.body).appendChild(warn);
  });
})();
