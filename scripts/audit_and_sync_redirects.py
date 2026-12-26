import base64, json, re, urllib.error, urllib.request
from pathlib import Path
import sync_payments as sp

CFG_PATH = sp.CFG_PATH
BASE_SITE = "https://github.io"

def main():
    env = sp.load_env(sp.ENV_PATH)
    rzp_id = env.get("RAZORPAY_KEY_ID", "")
    rzp_sec = env.get("RAZORPAY_KEY_SECRET", "")
    dodo_key = env.get("DODO_API_KEY", "")
    dodo_base = env.get("DODO_BASE_URL", sp.DODO_LIVE_API)
    dodo_host = sp.DODO_TEST_API if ("test." in dodo_base or "live." not in dodo_base) else sp.DODO_LIVE_API

    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8-sig"))
    products = cfg.get("products", {})

    print("=== 1. RAZORPAY CALLBACK AUDIT ===")
    token = base64.b64encode(f"{rzp_id}:{rzp_sec}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(f"{sp.RZP_PL_URL}?count=100", headers={"Authorization": f"Basic {token}", "User-Agent": "AnonTools-Audit/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        pls = json.loads(resp.read().decode("utf-8")).get("payment_links", [])
    by_key = {(pl.get("notes") or {}).get("product_key"): pl for pl in pls if pl.get("status") == "created"}
    for key in products:
        pl = by_key.get(key)
        if not pl:
            print(f"[RZP DASHBOARD] {key}: created manually in dashboard (check Redirect URL in Razorpay UI)")
            continue
        cb = pl.get("callback_url") or ""
        print(f"[RZP {'OK' if 'thank-you.html' in cb else 'MISSING_CB'}] {key} -> {pl.get('short_url')} | callback={cb or 'NONE'}")

    print("\n=== 2. DODO PAYMENTS REDIRECT SYNC ===")
    seen = set()
    for key, item in products.items():
        m = re.search(r"/buy/(pdt_[A-Za-z0-9]+)", str(item.get("dodo_checkout_url", "")))
        if not m or m.group(1) in seen:
            continue
        pid = m.group(1)
        seen.add(pid)
        target_redirect = f"{BASE_SITE}?product={key}"
        req = urllib.request.Request(
            f"{dodo_host}/products/{pid}",
            data=json.dumps({"return_url": target_redirect}).encode("utf-8"),
            headers={"Authorization": f"Bearer {dodo_key}", "Content-Type": "application/json", "User-Agent": "AnonTools-Audit/1.0"},
            method="PATCH",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                print(f"[DODO OK] {key} ({pid}) -> HTTP {resp.status} | redirect={target_redirect}")
        except urllib.error.HTTPError as he:
            print(f"[DODO HTTP {he.code}] {key} ({pid}): {he.read().decode('utf-8', 'ignore')[:140]}")

main()