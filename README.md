# Earn-Money-Online — Autonomous Micro-SaaS & Digital Toolkit Hub

Automated portfolio of client-side calculators, Chrome extensions, and self-hosted Python/desktop toolkits built and maintained by **AnonTools Studio**.

## Live Products & Pro Toolkits
1. **`mvp_01_gym_fit_calculator`** — Home Gym Equipment & Room Clearance Calculator + *90-Day Home Gym Blueprint & Macro Guide*
2. **`mvp_02_ai_prompt_roi_estimator`** — AI Automation ROI & Agency Quote Calculator + *AI Agency Proposal & Pricing Toolkit*
3. **`mvp_03_saas_monthly_churn_customer_lifetim`** — SaaS Monthly Churn & LTV Calculator + *Zero-Subscription Open-Source AI Automation Playbook*
4. **`mvp_04_yt_markdown_archiver`** — YouTube Transcript & Knowledge Estimator + *YT Markdown Archiver Pro (Chrome Extension)*
5. **`mvp_05_syllabus_tutor_quiz_factory`** — Syllabus Study Time & Quiz Estimator + *Syllabus-to-Tutor & Quiz Website Factory*
6. **`mvp_06_parent_absentee_notifier`** — School & College Absentee IVR Cost-Savings Calculator + *Multi-Language Automated Parent Absentee Notifier (Desktop + Android ADB, 10+ Neural Languages)*
7. **`mvp_07_daily_briefing_generator`** — Multi-Topic, Custom Site & Email Daily Briefing Generator + *AI Executive Daily Briefing Engine (Python + RSS + Multi-Gmail IMAP)*

## Architecture & Mandatory Guardrails
- **Central Monetization (`monetization_config.json` + `assets/checkout.js`):** Single source of truth for product deliverables, tailored **Free vs. Paid Pro ZIP** comparison tables, live USD-to-INR conversion, and dual-currency checkout links.
- **Enforced UX Rules (`CLAUDE.md`):**
  - Side-by-side **Free Web Tool vs. Paid Pro Toolkit** comparison table above every checkout box.
  - **Option 1 (Instant Auto-Calculate, No Submit Button)** for pure math calculators (`mvp_01`–`mvp_03`, `mvp_06`).
  - **Option 2 (Explicit Action Button)** for API fetchers, parsers, and generators (`mvp_04`, `mvp_05`, `mvp_07`).
  - Direct USD-to-INR currency conversion across all products.
- **Daily Autopilot (`scripts/auto_maintain.py`):** Runs daily at 8:00 PM IST to sync new ideas from `IDEAS_ROADMAP.md`, audit MVP compliance, and push updates to GitHub Pages.
