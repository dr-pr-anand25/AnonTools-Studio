---
name: frontend-design
description: High-conversion, clean, responsive UI/UX design standard for Earn-Money-Online web apps and calculators (scoped strictly to this repo to avoid global token bloat).
---

# High-Conversion Frontend Design Standard

When building any `mvp_*` web tool or updating `index.html`:
1. **Visual Polish & Trust:** Use a cohesive dark/light palette, clear visual hierarchy, generous spacing, subtle card borders, and responsive CSS Grid/Flexbox that works cleanly on both mobile and desktop without external heavy frameworks.
2. **Instant Interactivity:** Live-calculate results on every `input` event (no page reloads) with clear, highlighted primary output metrics.
3. **Ethical Conversion Placement:** Place one clear, non-intrusive primary CTA button wired to `monetization_config.json` and a subtle back-link (`../index.html`) to the main tool directory.
4. **Zero Bloat:** Keep HTML/CSS/JS self-contained and syntax-verified (`node --check`).
