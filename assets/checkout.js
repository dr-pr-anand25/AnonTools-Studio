(function () {
  const ctx = (window.location.pathname + " " + document.title).toLowerCase();
  let productKey = "business_ai";
  if (/gym|fit|calorie|macro|workout/.test(ctx)) {
    productKey = "fitness";
  } else if (/saas|churn|ltv|open.?source|docusign|security|vibecode|speed.?to.?lead|invoice|sop|missed.?call|geo|aeo/.test(ctx)) {
    productKey = "open_source_playbook";
  }

  const details = {
    fitness: {
      who: "People setting up a home workout space who want to avoid wasting $400+ on racks or barbells that do not fit their room.",
      problem: "Buying gym equipment before checking barbell plate-loading width or pull-up ceiling clearance often leads to unusable gear and costly returns.",
      zip: "00 Visual Room-Clearance HTML Guide (SVG diagrams), 01 90-Day Training Manual, 02 12-Week Workout Log (CSV/Excel), 03 Budget Planner (CSV/Excel), and 04 Curated Free Fitness Websites."
    },
    business_ai: {
      who: "Freelancers, developers, and AI builders who want to sell AI automation services to businesses without guessing how to price or pitch.",
      problem: "Builders know how to create AI workflows, but lose deals when clients ask for a formal proposal, ROI justification, or retainer pricing.",
      zip: "00 Visual Client-Closing HTML Guide, 01 15-Minute Discovery Script & Sales Playbook, 02 Copy-Paste Client Proposal Template, 03 Agency Pricing Calculator (CSV/Excel), and 04 Curated AI Agency Tools."
    },
    open_source_playbook: {
      who: "Small business owners, startup founders, and developers tired of paying $500–$2,500/month in per-user SaaS subscriptions.",
      problem: "Recurring seat-based fees for tools like Zapier, DocuSign, Mailchimp, and Intercom rapidly eat into small-business profit margins.",
      zip: "00 Visual Self-Hosted Architecture HTML Guide, 01 VPS Security & Deployment Manual, 02 7-Tool SaaS vs. Open-Source Savings Matrix (CSV/Excel), 03 Docker Compose Starter File, and 04 Official Open-Source Directory."
    }
  };

  fetch("../monetization_config.json")
    .then(r => r.json())
    .then(cfg => {
      const item = (cfg.products && cfg.products[productKey]) || cfg.products.business_ai;
      const info = details[productKey] || details.business_ai;
      if (!item) return;

      const box = document.createElement("div");
      box.style.cssText = "margin-top:26px;padding:22px;border:1px solid #cbd5e1;border-radius:12px;background:#f8fafc;text-align:left;font-family:system-ui,sans-serif;line-height:1.55;";
      box.innerHTML = `
        <div style="text-align:center;font-weight:800;font-size:1.12rem;color:#0f172a;margin-bottom:4px;">Optional Pro Toolkit: ${item.title}</div>
        <div style="text-align:center;font-size:0.86rem;color:#475569;margin-bottom:14px;">The calculator above is 100% free forever. Only buy this ZIP bundle if you need the ready-to-use files below:</div>

        <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:15px;margin-bottom:14px;font-size:0.87rem;color:#334155;">
          <div style="margin-bottom:8px;"><strong style="color:#0f172a;">&#128100; Who this is for:</strong> ${info.who}</div>
          <div style="margin-bottom:8px;"><strong style="color:#0f172a;">&#127919; What problem it solves:</strong> ${info.problem}</div>
          <div><strong style="color:#0f172a;">&#128230; Exact files inside the ZIP:</strong> ${info.zip}</div>
        </div>

        <div style="background:#f1f5f9;border-radius:8px;padding:12px 14px;margin-bottom:16px;font-size:0.84rem;color:#334155;">
          <div style="font-weight:700;color:#0f172a;margin-bottom:4px;">Why Buy This Instead of Searching YouTube for Free?</div>
          <div>&#10060; <strong>Free YouTube:</strong> Hours of scattered videos, sponsor ads, and starting from a blank page.</div>
          <div>&#9989; <strong>This ZIP Bundle:</strong> Visual HTML guides, pre-built Excel/CSV trackers, and copy-paste templates ready in 5 minutes.</div>
        </div>

        <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
          <a href="${item.dodo_checkout_url}" target="_blank" rel="noopener"
             style="padding:12px 18px;background:#16a34a;color:#fff;text-decoration:none;border-radius:7px;font-weight:700;font-size:0.95rem;">
             Global Card / PayPal (${item.usd_price} USD) &rarr;
          </a>
          <a href="${item.razorpay_checkout_url}" target="_blank" rel="noopener"
             style="padding:12px 18px;background:#2563eb;color:#fff;text-decoration:none;border-radius:7px;font-weight:700;font-size:0.95rem;">
             India UPI / RuPay / Cards (${item.inr_price} INR) &rarr;
          </a>
        </div>
        <div style="text-align:center;margin-top:14px;font-size:0.78rem;color:#64748b;">
          <a href="../terms.html" style="color:#64748b;">Terms</a> &bull;
          <a href="../privacy.html" style="color:#64748b;">Privacy</a> &bull;
          <a href="../refund.html" style="color:#64748b;">Refund Policy</a> &bull;
          <a href="../contact.html" style="color:#64748b;">Contact</a>
        </div>
      `;

      const oldCta = document.getElementById("cta-link");
      if (oldCta) {
        oldCta.replaceWith(box);
      } else {
        (document.querySelector(".card") || document.body).appendChild(box);
      }
    })
    .catch(() => {});
})();

