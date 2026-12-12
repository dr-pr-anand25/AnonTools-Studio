(function () {
  const scriptEl = document.currentScript || document.querySelector('script[src*="checkout.js"]');
  const explicitKey = scriptEl && scriptEl.getAttribute("data-product");

  function makeBtn(label, href, bg) {
    const el = document.createElement("a");
    el.textContent = label;
    el.href = href;
    el.target = "_blank";
    el.rel = "noopener";
    el.style.cssText = "display:inline-block;padding:12px 18px;background:" + bg + ";color:#fff;text-decoration:none;border-radius:7px;font-weight:700;font-size:0.95rem;";
    return el;
  }

  fetch("../monetization_config.json?v=" + Date.now())
    .then(r => r.json())
    .then(cfg => {
      const key = (explicitKey && cfg.products && cfg.products[explicitKey]) ? explicitKey : "business_ai";
      const item = cfg.products[key];
      if (!item || !item.who) return;

      const box = document.createElement("div");
      box.style.cssText = "margin-top:26px;padding:22px;border:1px solid #cbd5e1;border-radius:12px;background:#f8fafc;text-align:left;font-family:system-ui,sans-serif;line-height:1.55;";
      box.innerHTML = `
        <div style="text-align:center;font-weight:800;font-size:1.12rem;color:#0f172a;margin-bottom:4px;">Optional Pro Toolkit: ${item.title}</div>
        <div style="text-align:center;font-size:0.86rem;color:#475569;margin-bottom:14px;">The calculator above is 100% free forever. Only buy this ZIP bundle if you need the ready-to-use files below:</div>
        <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:15px;margin-bottom:14px;font-size:0.87rem;color:#334155;">
          <div style="margin-bottom:8px;"><strong style="color:#0f172a;">&#128100; Who this is for:</strong> ${item.who}</div>
          <div style="margin-bottom:8px;"><strong style="color:#0f172a;">&#127919; What problem it solves:</strong> ${item.problem}</div>
          <div><strong style="color:#0f172a;">&#128230; Exact files inside the ZIP:</strong> ${item.zip}</div>
        </div>
        <div style="background:#f1f5f9;border-radius:8px;padding:12px 14px;margin-bottom:16px;font-size:0.84rem;color:#334155;">
          <div style="font-weight:700;color:#0f172a;margin-bottom:4px;">Why Buy This Instead of DIY / Generic Videos?</div>
          <div>&#10060; <strong>Without This Toolkit:</strong> ${item.altBad}</div>
          <div>&#9989; <strong>With This ZIP Bundle:</strong> ${item.altGood}</div>
        </div>
      `;

      const btnRow = document.createElement("div");
      btnRow.style.cssText = "display:flex;gap:10px;justify-content:center;flex-wrap:wrap;";
      btnRow.appendChild(makeBtn("Global Card / PayPal (" + item.usd_price + " USD) \u2192", item.dodo_checkout_url, "#16a34a"));
      btnRow.appendChild(makeBtn("India UPI / RuPay / Cards (" + item.inr_price + " INR) \u2192", item.razorpay_checkout_url, "#2563eb"));
      box.appendChild(btnRow);

      const footer = document.createElement("div");
      footer.style.cssText = "text-align:center;margin-top:14px;font-size:0.78rem;color:#64748b;";
      [["Terms", "../terms.html"], ["Privacy", "../privacy.html"], ["Refund Policy", "../refund.html"], ["Contact", "../contact.html"]].forEach((pair, idx) => {
        if (idx > 0) footer.appendChild(document.createTextNode(" \u2022 "));
        const link = document.createElement("a");
        link.textContent = pair[0];
        link.href = pair[1];
link.style.color = "#64748b";
footer.appendChild(link);
});
box.appendChild(footer);
const oldCta = document.getElementById("cta-link");
if (oldCta) {
oldCta.replaceWith(box);
} else {
(document.querySelector(".card") || document.body).appendChild(box);
}
})
.catch(() => {});
})();
