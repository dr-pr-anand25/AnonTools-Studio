import json, re, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
cfg = json.loads((root / "monetization_config.json").read_text(encoding="utf-8"))
prods = cfg.get("products", cfg)

mvp_dirs = sorted([d for d in root.iterdir() if d.is_dir() and re.match(r"^mvp_\d+_", d.name)])
errors = []

if len(prods) < len(mvp_dirs):
    errors.append(f"monetization_config.json has {len(prods)} products, but repo has {len(mvp_dirs)} mvp_* folders.")

for k, v in prods.items():
    dodo = v.get("dodo_checkout_url", "")
    rzp = v.get("razorpay_checkout_url", "")
    if not dodo.startswith("https://checkout.dodopayments.com/buy/pdt_"):
        errors.append(f"[{k}] Missing live Dodo checkout URL: {dodo}")
    if not rzp.startswith("https://rzp.io/rzp/"):
        errors.append(f"[{k}] Missing live Razorpay URL: {rzp}")

for d in mvp_dirs:
    idx = d / "index.html"
    if idx.exists():
        txt = idx.read_text(encoding="utf-8", errors="ignore")
        if 'href="https://dodopayments.com"' in txt or 'href="https://rzp.io"' in txt:
            errors.append(f"[{d.name}/index.html] Contains generic root checkout link instead of product checkout URL.")

if errors:
    print("[MONETIZATION GATE FAILED]")
    for e in errors:
        print(" -", e)
    print("Fix: Add the product to monetization_config.json, run 'python scripts/sync_payments.py', and wire its URLs into index.html.")
    sys.exit(1)

print(f"[MONETIZATION GATE PASSED] All {len(mvp_dirs)} MVP folders and {len(prods)} products have live Dodo + Razorpay checkout URLs.")
