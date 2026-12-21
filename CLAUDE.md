# Earn-Money-Online — Vetted Digital Income & Micro-SaaS Builder

## Mandatory Workflow
1. Always run `python scripts/scan_youtube_summaries.py` first to refresh `verified_youtube_ideas.md` from `E:\Downloads\Youtube_Summaries`.
2. Apply `.claude/skills/realistic-monetization-vetter/SKILL.md` to ruthlessly filter out clickbait, scams, and low-ROI ideas—keep ONLY genuinely viable, technically buildable online income systems.
3. Organize vetted ideas into `IDEAS_ROADMAP.md` (ranked by realistic ROI, build time, and India payout compatibility) and build working MVP folders (`mvp_01_...`, `mvp_02_...`) with complete code and launch checklists.

## Mandatory Product Page Rule: Free vs. Paid Comparison Table
- Every product landing page (mvp_*) MUST display a side-by-side **Free Web Tool vs. Paid Pro ZIP Toolkit** comparison table immediately above the checkout card, driven dynamically via assets/checkout.js and monetization_config.json.


## Mandatory Calculator UX Rule
- Pure math/formula calculators (mvp_01, mvp_02, mvp_03, and future formula MVPs) MUST auto-calculate immediately on input change with **NO Calculate/Submit button**.
- API fetchers, text parsers, and multi-step generators (mvp_04–mvp_07) MUST keep an explicit action button.



## Mandatory Currency Conversion Rule
- NEVER calculate or invent separate INR prices for any product.
- Always convert the product's USD price directly into INR using the live USD-to-INR exchange rate (Math.round(usd_price * live_rate)).


## Mandatory Dual-Remote Sync Rule (GitHub + GitLab)
- Every code, product, config, or documentation change across all current and future products MUST be committed and pushed to **both GitHub and GitLab** (`git push origin main`).
- Both `github.com` and `gitlab.com` push URLs MUST remain configured under `origin` and verified during daily autopilot runs.

## Mandatory Single-Screen Zero-Scroll Layout Rule
- Every product landing page (mvp_*) MUST fit entirely within one desktop viewport (100vh, overflow: hidden) with **zero vertical scrollbars**.
- Render a side-by-side 2-column split layout via ssets/checkout.js: interactive tool on the left pane (.emo-left-pane), Free vs. Paid comparison table + checkout buttons on the right pane (.emo-right-pane).
- Keep input controls, padding, and comparison rows compact so users immediately see the payment options without scrolling.
- Left pane (.emo-left-pane) MUST include a compact single-line cross-link at the bottom pointing to the root hub page (../) for discovering all other projects without causing vertical overflow.


## Mandatory Minimal Dropdown & Zero-Scroll UI Rule
- Always minimize the usage of <select> dropdown boxes and scrollbars/scroll-down buttons across all current and future MVPs (mvp_*).
- Prefer instant 1-click pill toggles (like mvp_08), direct numeric inputs, and single-screen (100vh) split layouts (ssets/checkout.js).
- Use <select> dropdowns or scrollable containers very sparingly—only when a long option list makes pills or direct inputs inevitable.


## Mandatory Value-Aligned Pricing & Deliverable Depth Rule
- **Never overprice or underprice arbitrarily:** Set every product's USD price strictly according to the tangible depth, time saved, and immediate ROI of the `.zip` deliverables:
  - **$9 (Starter Micro-Kit):** Offline tool + 1 visual quickstart/checklist guide.
  - **$15?$19 (Pro Workflow Kit):** Must include at least **4?5 rich files** (Visual HTML Playbook, 3+ Copy-Paste Templates/Scripts, Spreadsheet/CSV Matrix, Offline HTML Calculator, and Python CLI).
  - **$29?$39 (Automation / Content Factory):** End-to-end local automation pipeline + multi-file generator + full SOP manual.
  - **$79+ (B2B / Institutional Suite):** Turnkey operational workflow saving hours/staff costs for schools, agencies, or teams.
- **Zero Thin Bundles:** Never ship a 1-file or placeholder `.zip` at $19+. Every generated bundle must deliver real, immediately usable templates, data matrices, and scripts worth 10x its price.

- **7-File Bundle Standard:** Every generated product `.zip` must include: (1) Interactive Offline HTML Studio, (2) Bulk CSV Processor `.py`, (3) Sample CSV, (4) 1-Click `.bat` Runner, (5) Visual Playbook HTML, (6) `04_10_Pro_AI_Prompts_Vault.md` with 10 domain-tailored AI prompts, and (7) `05_Product_FAQ_and_Troubleshooting.md`.

## Token-Budget Discipline & Local Scoping
- Follow Caveman concise output mode (skip long explanations; execute file writes and git commands directly).
- Use .claude/skills/frontend-design/SKILL.md only when building UI for mvp_* folders.


- **Zero Duplicate Products:** Before generating any new MVP, `auto_factory.py` must compare candidate idea keywords against all existing `mvp_*` folders, `monetization_config.json` product titles, and completed `IDEAS_ROADMAP.md` entries?automatically blocking any candidate with >= 50% keyword overlap.

- **Calculator vs. 0?100 Grader Selection Rule:** Choose the interactive UI format strictly based on the product's core question:
  - **Quantitative Math Calculator:** Mandatory whenever the product computes concrete dollars, hours, percentages, or unit economics (`cost`, `bill`, `margin`, `acos`, `rpm`, `rate`, `churn`, `pricing`, `hours`, `savings`).
  - **0?100 Interactive Diagnostic Grader:** Mandatory whenever the product evaluates qualitative maturity, security posture, compliance, or workflow readiness (`readiness`, `security`, `breach`, `compliance`, `maturity`, `scorecard`, `grader`) where the user lacks raw financial figures.

## Tiered Pricing Rule ($5 Impulse Entry Tier)
- Price general-consumer, single-utility, or lower-urgency tools at **$5 USD** (converted to live INR) to maximize impulse conversions.
- Reserve **$15-$79 USD** pricing for B2B, institutional, and multi-file workflow automation toolkits.
- Keep free hub directory card titles free of price tags (($XX)) so visitors click into the free tool first; display Pro ZIP pricing inside the tool's checkout panel.

## 6. Mandatory Automated QA Gate (`testall`)
* **Zero Manual-Only Releases:** Whenever any new software bundle is built or modified, write an automated Playwright + Pytest verification test and run `testall` until all checks pass with zero errors before shipping to `Earn-Money-Online-Private-Vault` (keep test scripts out of customer ZIPs).

## Section 7: Mandatory Monetization & Checkout Link Registration Rule
Whenever a new product (mvp_XX_* and Bundle_XX_*.zip) is created:
1. Register its metadata key (	itle, usd_price, inr_price, zip, who, problem, ltGood, ltBad, comparison) in monetization_config.json.
2. Run python scripts/sync_payments.py to generate live Dodo Payments (https://checkout.dodopayments.com/buy/pdt_...) and Razorpay (https://rzp.io/rzp/...) checkout URLs.
3. Replace placeholder links in mvp_XX_*/index.html, root index.html, and products_to_sell/_My_Live_Storefront_Catalog.html with those exact live checkout URLs before committing.
4. Both .git/hooks/pre-commit (scripts/check_monetization_gate.py) and .git/hooks/pre-push (	estall) enforce this automatically.

## Section 8: Mandatory Auto-Promo & YouTube Shorts Publishing Rule
Whenever any new product (mvp_XX_* and Bundle_XX_*.zip) is created (manually or via the daily Auto-Factory):
1. Immediately generate its 30-second vertical promo kit by running makepromo <XX> (via scripts/promo_studio.py).
2. Immediately publish the generated Short to YouTube (@CSE-AIML-Tips) by running uploadyoutube <XX> public (via scripts/youtube_uploader.py) without asking for manual confirmation.
3. Verify the generated promo_kits/mvp_XX_*/promo_30s_vertical.mp4 exists before finishing the task.

## Section 9: Mandatory Pre-Push UI/UX Architect Gate
- Every `git push` triggers `scripts/ui_ux_auditor.ps1` via `.git/hooks/pre-push`.
- Modified files in `mvp_XX_*` and modified ZIP bundles in `products_to_sell/*.zip` are audited by a local Ollama LLM acting as a Principal Software Developer and UI Architect.
- If `[CRITICAL]` UI/usability bugs or broken payment CTAs are flagged, the push is blocked (exit 1). Fix all `[CRITICAL]` items before re-pushing.
- Non-blocking `[SUGGESTION]` items are logged locally to `UI_AUDIT_REPORT.md` (gitignored).


## Model Failover & Session Continuity
- Before starting any multi-file edit or new MVP build, read memory.md and update completed milestones there after each step so builds resume cleanly across provider switches.


## Section 10: Outside-In Product Benchmarking & Approval Gate
When asked to benchmark or clone a niche SaaS calculator or micro-tool:
1. **Public Surface Only:** Inspect only public landing pages, pricing tables, help docs, and terms of service. Never inspect proprietary source code, trademarks, or logos.
2. **Original Identity:** Assign an original AnonTools Studio product name, slug (`mvp_XX_*`), and `$5–$19` impulse tier.
3. **Plan & Pause:** Write `PRODUCT_PLAN.md` (20–25 core features + 4 E2E `pytest` test cases) and `memory.md` checkpoints, then **stop and wait for explicit user approval** before writing app or bundle code.
4. **Test-Verified Delivery:** Every new `mvp_XX_*` and `Bundle_XX_*.zip` must pass `pytest` E2E checks and `scripts/check_monetization_gate.py` before pushing.

## Section 11: 2027 YouTube Monetization & Product Flywheel Policy
- **Feb 1, 2027 Threshold Shift:** YouTube Partner Program eligibility rises on **Feb 1, 2027** to 1,000 subscribers + 8,000 long-form watch hours (or 20M Shorts views in 90 days). Treat YouTube Shorts primarily as a **high-intent lead-generation funnel** driving traffic to free `mvp_XX_*` web calculators and `$5-$49` digital toolkits rather than relying on AdSense alone.
- **One-Audience Flywheel:** Keep all new calculators, Shorts, and downloadable ZIP bundles aligned around repeatable problems for developers, educators, and small businesses—avoid splitting focus into unrelated blogs, newsletters, or manual courses.
- **Pre-Feb 2027 Queue Priority:** Prioritise publishing queued `promo_kits/` Shorts steadily through December 2026 and January 2027 with pinned links to live calculators.