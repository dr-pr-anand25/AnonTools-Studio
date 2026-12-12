(function () {
  const ctx = (window.location.pathname + " " + document.title).toLowerCase();
  let productKey = "business_ai";
  if (/gym|fit|calorie|macro|workout/.test(ctx)) {
    productKey = "fitness";
  } else if (/youtube|watch.?time|transcript|archiver/.test(ctx)) {
    productKey = "yt_archiver";
  } else if (/syllabus|tutor|quiz|lecture|prep/.test(ctx)) {
    productKey = "syllabus_factory";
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
    },
    yt_archiver: {
      who: "Researchers, PhD scholars, students, and content creators who archive YouTube tutorials and lectures into Obsidian, Notion, or local folders.",
      problem: "Cloud AI summarizers charge $10–$20/month, track your browsing history, and still force you to manually copy-paste notes or clean up duplicate downloads.",
      zip: "00 Illustrated Chrome Install & Custom Folder User Manual (HTML), yt-markdown-archiver-pro/ Chrome Extension (auto-saves .md + timestamped transcripts, blocks duplicates, custom save folder), and Single-User License."
    },
    syllabus_factory: {
      who: "University professors, coding bootcamp instructors, EdTech creators, and self-paced engineering students.",
      problem: "Formatting unit-wise tutorials, line-by-line code explanations, and self-test quizzes from a syllabus normally takes 20+ hours of manual prep per course.",
      zip: "00 Illustrated Architecture & Setup User Manual (HTML), Syllabus-Tutor-Quiz-Factory/ Python Engine (app.py, factory_app.py, generator_engine.py, tutor_core.py), and Single-Educator License."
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
❌ Manual Prep / Generic Tutorials: 20+ hours of formatting notes, annotating code line-by-line, and writing MCQs from scratch.
✅ This ZIP Bundle: Instant automated website factory, illustrated setup manual, and zero recurring SaaS fees.
Global Card / PayPal (${item.usd_price} USD) →


India UPI / RuPay / Cards (${item.inr_price} INR) →



Terms •
Privacy •
Refund Policy •
Contact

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

