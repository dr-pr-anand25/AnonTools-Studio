(function () {
  var scriptEl = document.currentScript || document.querySelector('script[src*="checkout.js"]');
  var explicitKey = scriptEl && scriptEl.getAttribute("data-product");

  if (!document.getElementById("emo-split-style")) {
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
      "  .emo-left-pane input, .emo-left-pane select, .emo-left-pane textarea { padding: 6px 9px !important; font-size: 0.88rem !important; margin-top: 2px !important; }",
      "  .emo-left-pane button { margin-top: 10px !important; padding: 9px !important; font-size: 0.9rem !important; }",
      "  .emo-left-pane .card, .emo-left-pane .res, .emo-left-pane #out, .emo-left-pane #result { margin-top: 10px !important; margin-bottom: 0 !important; padding: 10px 12px !important; font-size: 0.85rem !important; }",
      "  .emo-left-pane .grid { gap: 8px !important; margin-bottom: 8px !important; }",
      "}",
      "@media (max-width: 899px) { .emo-split-shell { display: flex; flex-direction: column; gap: 14px; } }"
    ].join("\n");
    document.head.appendChild(st);
  }

  var rightPane = document.createElement("div");
  rightPane.className = "emo-right-pane";
  rightPane.style.cssText = "padding:14px 16px;border:1px solid #cbd5e1;border-radius:12px;background:#f8fafc;color:#0f172a;text-align:left;font-family:system-ui,sans-serif;line-height:1.38;";
  rightPane.innerHTML = '<div style="text-align:center;color:#64748b;font-size:0.85rem;">Loading toolkit options...</div>';

  var mainTool = document.querySelector(".wrap, .container") || document.querySelector(".card:not(#out):not(#result)");
  if (mainTool && mainTool.parentNode === document.body) {
    var shell = document.createElement("div");
    shell.className = "emo-split-shell";
    document.body.insertBefore(shell, mainTool);
    mainTool.classList.add("emo-left-pane");
    var hubNote = document.createElement("div");
    hubNote.style.cssText = "margin-top:10px;padding-top:8px;border-top:1px solid rgba(148,163,184,0.28);font-size:0.78rem;text-align:center;opacity:0.9;";
    var hubUrl = new URL("../", scriptEl ? scriptEl.src : window.location.href).href;
    hubNote.innerHTML = 'For similar other projects, check <a href="' + hubUrl + '" style="color:inherit;font-weight:700;text-decoration:underline;">all free tools &amp; calculators &rarr;</a>';
    mainTool.appendChild(hubNote);
    shell.appendChild(mainTool);
    shell.appendChild(rightPane);
  } else {
    (mainTool || document.body).appendChild(rightPane);
  }
  function makeBtn(label, href, bg) {
    var el = document.createElement("a");
    el.textContent = label; el.href = href; el.target = "_blank"; el.rel = "noopener";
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

  function renderBox(item, usdToInr) {
    item.inr_price = resolveInr(item, usdToInr);
    item.who = cleanTxt(item.who); item.problem = cleanTxt(item.problem); item.altBad = cleanTxt(item.altBad);
    var rows = Array.isArray(item.comparison) ? item.comparison : [
      ["Core Tool", "Free browser calculator", "Full offline scripts + ready-to-use templates"],
      ["Deliverables", "Screen results only", "Client-ready exports, SOPs & visual manual"],
      ["Ownership", "Online web access", "100% local files, zero subscriptions"]
    ];
    var trHtml = rows.map(function (r) {
      return '<tr><td style="padding:5px 7px;border:1px solid #e2e8f0;font-weight:600;color:#0f172a;background:#fff;">' + r[0] + '</td>' +
        '<td style="padding:5px 7px;border:1px solid #e2e8f0;color:#334155;background:#fff;">' + r[1] + '</td>' +
        '<td style="padding:5px 7px;border:1px solid #e2e8f0;color:#334155;background:#fff;"><strong>' + r[2] + '</strong></td></tr>';
    }).join("");

    rightPane.innerHTML =
      '<div style="background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:9px;margin-bottom:9px;">' +
        '<div style="font-weight:700;font-size:0.86rem;margin-bottom:5px;text-align:center;color:#0f172a;">Free Web Tool vs. Paid Pro Toolkit (' + item.usd_price + ' / ' + item.inr_price + ')</div>' +
        '<table style="width:100%;border-collapse:collapse;font-size:0.76rem;line-height:1.3;"><thead><tr style="background:#f1f5f9;">' +
          '<th style="padding:5px 7px;border:1px solid #e2e8f0;color:#0f172a;text-align:left;">Feature</th>' +
          '<th style="padding:5px 7px;border:1px solid #e2e8f0;color:#0f172a;text-align:left;">Free Web Tool</th>' +
          '<th style="padding:5px 7px;border:1px solid #e2e8f0;color:#16a34a;text-align:left;">Paid Pro ZIP</th></tr></thead><tbody>' + trHtml + '</tbody></table></div>' +
      '<div style="text-align:center;font-weight:800;font-size:0.98rem;color:#0f172a;margin-bottom:2px;">Optional Pro Toolkit: ' + item.title + '</div>' +
      '<div style="text-align:center;font-size:0.76rem;color:#475569;margin-bottom:8px;">The web tool on the left is 100% free forever. Unlock the full offline ZIP bundle below:</div>' +
      ((item.title && item.title.toLowerCase().indexOf('python') !== -1) ? '<div style="background-color:#fffbeb;border:1px solid #f59e0b;padding:6px 10px;margin-bottom:8px;font-size:0.78rem;color:#92400e;border-radius:6px;text-align:center;">&#9888;&#65039; <strong>Compatibility Notice: Built specifically for Data Science Using Python (Pandas, NumPy &amp; Core Python) courses.</strong> This toolkit works <strong>only for Python programming</strong> courses.</div>' : '') +
      '<div style="background:#fff;border:1px solid #e2e8f0;border-radius:8px;padding:9px 11px;margin-bottom:8px;font-size:0.78rem;color:#334155;">' +
        '<div style="margin-bottom:4px;"><strong style="color:#0f172a;">👤 For:</strong> ' + item.who + '</div>' +
        '<div style="margin-bottom:4px;"><strong style="color:#0f172a;">🎯 Solves:</strong> ' + item.problem + '</div>' +
        '<div><strong style="color:#0f172a;">📦 Inside ZIP:</strong> ' + item.zip + '</div></div>' +
      '<div style="background:#f1f5f9;border-radius:8px;padding:8px 10px;margin-bottom:10px;font-size:0.76rem;color:#334155;">' +
        '<div>❌ <strong>Without Toolkit:</strong> ' + item.altBad + '</div>' +
        '<div style="margin-top:3px;">✅ <strong>With Pro ZIP:</strong> ' + item.altGood + '</div></div>';

    var btnRow = document.createElement("div");
    btnRow.style.cssText = "display:flex;gap:8px;justify-content:center;flex-wrap:wrap;";
    btnRow.appendChild(makeBtn("Global Card / PayPal (" + item.usd_price + " USD) \u2192", item.dodo_checkout_url, "#16a34a"));
    btnRow.appendChild(makeBtn("India UPI / RuPay (" + item.inr_price + " INR) \u2192", item.razorpay_checkout_url, "#2563eb"));
    rightPane.appendChild(btnRow);

    var footer = document.createElement("div");
    footer.style.cssText = "text-align:center;margin-top:8px;font-size:0.72rem;color:#64748b;";
    [["Terms", "../terms.html"], ["Privacy", "../privacy.html"], ["Refund Policy", "../refund.html"], ["Contact", "../contact.html"]].forEach(function (lk, idx) {
      if (idx > 0) footer.appendChild(document.createTextNode(" \u2022 "));
      var a = document.createElement("a"); a.textContent = lk[0]; a.href = lk[1]; a.style.color = "#64748b"; footer.appendChild(a);
    });
    rightPane.appendChild(footer);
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
    rightPane.innerHTML = '<div style="padding:10px;background:#fef2f2;color:#b91c1c;border:1px solid #fecaca;border-radius:8px;font-size:0.82rem;">Checkout loader notice: ' + err.message + '</div>';
  });
})();

