(function () {
  var scriptEl = document.currentScript || document.querySelector('script[src*="checkout.js"]');
  var explicitKey = scriptEl && scriptEl.getAttribute("data-product");

  function makeBtn(label, href, bg) {
    var el = document.createElement("a");
    el.textContent = label;
    el.href = href;
    el.target = "_blank";
    el.rel = "noopener";
    el.style.cssText = "display:inline-block;padding:12px 18px;background:" + bg + ";color:#fff;text-decoration:none;border-radius:7px;font-weight:700;font-size:0.95rem;";
    return el;
  }

  function cleanTxt(s) { var d = String.fromCharCode(36); return String(s || "").replace(/(^|[^0-9$]),500/g, "$1" + d + "1,500").replace(/\b(wasting|charge|Paying)\s*\+?\s*\/mo(nth)?/g, function(m, w, suf){ return w + " " + d + (w === "charge" ? "20" : "100") + "/mo" + (suf || ""); }); }
    function resolveInr(item, usdToInr) {
    var usdNum = parseFloat(String(item.usd_price || "0").replace(/[^0-9.]/g, "")) || 0;
    if (usdNum > 0 && usdToInr > 0) {
      return "\u20B9" + Math.round(usdNum * usdToInr).toLocaleString("en-IN");
    }
    return item.inr_price || "";
  }
  function renderBox(item, usdToInr) {
    item.inr_price = resolveInr(item, usdToInr);
    item.who = cleanTxt(item.who); item.problem = cleanTxt(item.problem); item.altBad = cleanTxt(item.altBad);
    var rows = Array.isArray(item.comparison) ? item.comparison : [
      ["Core Tool", "Free browser calculator", "Full offline scripts + ready-to-use templates"],
      ["Deliverables", "Screen results only", "Client-ready exports, SOPs & visual manual"],
      ["Ownership", "Online web access", "100% local files, zero subscriptions"]
    ];

    var trHtml = "";
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      trHtml += '<tr>' +
        '<td style="padding:8px;border:1px solid #e2e8f0;font-weight:600;color:#0f172a;background:#ffffff;">' + r[0] + '</td>' +
        '<td style="padding:8px;border:1px solid #e2e8f0;color:#334155;background:#ffffff;">' + r[1] + '</td>' +
        '<td style="padding:8px;border:1px solid #e2e8f0;color:#334155;background:#ffffff;"><strong>' + r[2] + '</strong></td>' +
      '</tr>';
    }

    var cmpHtml =
      '<div style="background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:14px;margin-bottom:16px;">' +
        '<div style="font-weight:700;font-size:0.95rem;margin-bottom:8px;text-align:center;color:#0f172a;">' +
          'Free Web Tool vs. Paid Pro Toolkit (' + item.usd_price + ' / ' + item.inr_price + ')' +
        '</div>' +
        '<table style="width:100%;border-collapse:collapse;font-size:0.84rem;">' +
          '<thead><tr style="background:#f1f5f9;">' +
            '<th style="padding:8px;border:1px solid #e2e8f0;color:#0f172a;">Feature</th>' +
            '<th style="padding:8px;border:1px solid #e2e8f0;color:#0f172a;">Free Web Tool</th>' +
            '<th style="padding:8px;border:1px solid #e2e8f0;color:#16a34a;">Paid Pro ZIP</th>' +
          '</tr></thead>' +
          '<tbody>' + trHtml + '</tbody>' +
        '</table>' +
      '</div>';

    var box = document.createElement("div");
    document.documentElement.style.overflowAnchor = "none"; document.body.style.overflowAnchor = "none"; box.style.cssText = "overflow-anchor:none;margin-top:26px;padding:22px;border:1px solid #cbd5e1;border-radius:12px;background:#f8fafc;text-align:left;font-family:system-ui,sans-serif;line-height:1.55;";
    box.innerHTML = cmpHtml +
      '<div style="text-align:center;font-weight:800;font-size:1.12rem;color:#0f172a;margin-bottom:4px;">Optional Pro Toolkit: ' + item.title + '</div>' +
      '<div style="text-align:center;font-size:0.86rem;color:#475569;margin-bottom:14px;">The calculator above is 100% free forever. Only buy this ZIP bundle if you need the ready-to-use files below:</div>' +
      '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:15px;margin-bottom:14px;font-size:0.87rem;color:#334155;">' +
        '<div style="margin-bottom:8px;"><strong style="color:#0f172a;">&#128100; Who this is for:</strong> ' + item.who + '</div>' +
        '<div style="margin-bottom:8px;"><strong style="color:#0f172a;">&#127919; What problem it solves:</strong> ' + item.problem + '</div>' +
        '<div><strong style="color:#0f172a;">&#128230; Exact files inside the ZIP:</strong> ' + item.zip + '</div>' +
      '</div>' +
      '<div style="background:#f1f5f9;border-radius:8px;padding:12px 14px;margin-bottom:16px;font-size:0.84rem;color:#334155;">' +
        '<div style="font-weight:700;color:#0f172a;margin-bottom:4px;">Why Buy This Instead of DIY / Generic Videos?</div>' +
        '<div>&#10060; <strong>Without This Toolkit:</strong> ' + item.altBad + '</div>' +
        '<div>&#9989; <strong>With This ZIP Bundle:</strong> ' + item.altGood + '</div>' +
      '</div>';

    var btnRow = document.createElement("div");
    btnRow.style.cssText = "display:flex;gap:10px;justify-content:center;flex-wrap:wrap;";
    btnRow.appendChild(makeBtn("Global Card / PayPal (" + item.usd_price + " USD) \u2192", item.dodo_checkout_url, "#16a34a"));
    btnRow.appendChild(makeBtn("India UPI / RuPay / Cards (" + item.inr_price + " INR) \u2192", item.razorpay_checkout_url, "#2563eb"));
    box.appendChild(btnRow);

    var footer = document.createElement("div");
    footer.style.cssText = "text-align:center;margin-top:14px;font-size:0.78rem;color:#64748b;";
    var links = [["Terms", "../terms.html"], ["Privacy", "../privacy.html"], ["Refund Policy", "../refund.html"], ["Contact", "../contact.html"]];
    for (var j = 0; j < links.length; j++) {
      if (j > 0) footer.appendChild(document.createTextNode(" \u2022 "));
      var link = document.createElement("a");
      link.textContent = links[j][0];
      link.href = links[j][1];
      link.style.color = "#64748b";
      footer.appendChild(link);
    }
    box.appendChild(footer);

    var oldCta = document.getElementById("cta-link");
    if (oldCta) {
      oldCta.replaceWith(box);
    } else {
      var host = document.querySelector(".wrap, .container") || document.querySelector(".card:not(#out):not(#result)") || document.body; host.appendChild(box);
    }
  }

  var cfgUrl = new URL("../monetization_config.json?v=" + Date.now(), scriptEl ? scriptEl.src : window.location.href).href;
  Promise.all([fetch(cfgUrl).then(function(r){ if(!r.ok) throw new Error("HTTP "+r.status); return r.json(); }), fetch("https://er-api.com").then(function(r){ return r.json(); }).catch(function(){ return null; })])
    .then(function (pair) { var cfg = pair[0]; var fx = pair[1]; var rate = (fx && fx.rates && fx.rates.INR) ? fx.rates.INR : 92.40;
      var products = cfg.products || {};
      var key = (explicitKey && products[explicitKey]) ? explicitKey : "business_ai";
      var item = products[key];
      if (!item) throw new Error("Missing product key: " + key);
      renderBox(item, rate);
    })
    .catch(function (err) {
      var warn = document.createElement("div");
      warn.style.cssText = "margin-top:16px;padding:10px;background:#fef2f2;color:#b91c1c;border:1px solid #fecaca;border-radius:8px;font-size:0.82rem;";
      warn.textContent = "Checkout loader notice: " + err.message;
      (document.querySelector(".card") || document.body).appendChild(warn);
    });
})();






