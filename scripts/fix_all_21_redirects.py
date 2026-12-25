import base64, json, re, urllib.error, urllib.request
from pathlib import Path
import sync_payments as sp

CFG_PATH = sp.CFG_PATH

def rzp_req(token, path, method="GET", payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Authorization": f"Basic {token}", "User-Agent": "AnonTools-Fix/1.0"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{sp.RZP_PL_URL}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    env = sp.load_env(sp.ENV_PATH)
    rzp_id = env.get("RAZORPAY_KEY_ID", "")
    rzp_sec = env.get("RAZORPAY_KEY_SECRET", "")
    dodo_key = env.get("DODO_API_KEY", "")
    dodo_base = env.get("DODO_BASE_URL", sp.DODO_LIVE_API)
    dodo_host = sp.DODO_TEST_API if ("test." in dodo_base or "live." not in dodo_base) else sp.DODO_LIVE_API
    rate = sp.get_usd_to_inr(float(env.get("USD_TO_INR_FALLBACK", "92.95")))

    token = base64.b64encode(f"{rzp_id}:{rzp_sec}".encode("utf-8")).decode("ascii")
    pls = rzp_req(token, "?count=100").get("payment_links", [])
    by_key = {(pl.get("notes") or {}).get("product_key"): pl for pl in pls if pl.get("status") == "created"}

    # Extract exact verified thank-you.html URL from tool_kit_20
    ty_url = (by_key.get("tool_kit_20") or {}).get("callback_url", "")
    if "thank-you.html" not in ty_url:
        raise RuntimeError(f"Could not read verified thank-you.html URL: {ty_url}")
    print(f"[VERIFIED CALLBACK BASE] {ty_url}")

    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8-sig"))
    products = cfg.get("products", {})

    # 1. Upgrade any Razorpay link missing callback_url
    for key, item in products.items():
        pl = by_key.get(key)
        cb = (pl.get("callback_url") or "") if pl else ""
        if pl and "thank-you.html" in cb:
            item["razorpay_checkout_url"] = pl["short_url"]
            continue
        if pl:
            try:
                rzp_req(token, f"/{pl['id']}/cancel", method="POST")
                print(f"[RZP CANCELLED OLD] {key} ({pl['id']})")
            except Exception as ce:
                print(f"[RZP CANCEL WARN] {key}: {ce}")
        usd_raw = str(item.get("usd_price", "$9"))
        usd_val = float(re.sub(r"[^0-9.]", "", usd_raw) or 9)
        inr_val = int(round(usd_val * rate))
        new_pl = rzp_req(token, "", method="POST", payload={
            "amount": inr_val * 100,
            "currency": "INR",
            "accept_partial": False,
            "reference_id": f"anontools_{key}_{inr_val}"[:40],
            "description": f"{item['title']} ({usd_raw} USD)",
            "reminder_enable": False,
            "callback_url": ty_url,
            "callback_method": "get",
            "notes": {"product_key": key, "studio": "AnonTools Studio"},
        })
        item["razorpay_checkout_url"] = new_pl["short_url"]
        print(f"[RZP NEW WITH CALLBACK] {key} -> {new_pl['short_url']}")

    # 2. Ensure tool_kit_21 has its own Dodo product & PATCH all 21 Dodo return_urls to ty_url?product=<key>
    if products["tool_kit_21"]["dodo_checkout_url"] == products["tool_kit_20"]["dodo_checkout_url"]:
        item21 = products["tool_kit_21"]
        usd21 = float(re.sub(r"[^0-9.]", "", str(item21.get("usd_price", "$19"))) or 19)
        item21["dodo_checkout_url"] = sp.create_dodo_product(dodo_key, dodo_base, item21["title"], item21["problem"], usd21)
        print(f"[DODO CREATED] tool_kit_21 -> {item21['dodo_checkout_url']}")

    for key, item in products.items():
        m = re.search(r"/buy/(pdt_[A-Za-z0-9]+)", str(item.get("dodo_checkout_url", "")))
        if not m:
            continue
        pid = m.group(1)
        target_redirect = f"{ty_url}?product={key}"
        req = urllib.request.Request(
            f"{dodo_host}/products/{pid}",
            data=json.dumps({"return_url": target_redirect}).encode("utf-8"),
            headers={"Authorization": f"Bearer {dodo_key}", "Content-Type": "application/json", "User-Agent": "AnonTools-Fix/1.0"},
            method="PATCH",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            print(f"[DODO REDIRECT OK] {key} ({pid}) -> {target_redirect}")

    CFG_PATH.write_text(json.dumps(cfg, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\nAll 21 Razorpay & Dodo redirects updated and saved!")

main()