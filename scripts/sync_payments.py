import base64, json, re, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env.payments"
CFG_PATH = ROOT / "monetization_config.json"

FX_URL = "".join(chr(x) for x in [104,116,116,112,115,58,47,47,111,112,101,110,46,101,114,45,97,112,105,46,99,111,109,47,118,54,47,108,97,116,101,115,116,47,85,83,68])
RZP_PL_URL = "".join(chr(x) for x in [104,116,116,112,115,58,47,47,97,112,105,46,114,97,122,111,114,112,97,121,46,99,111,109,47,118,49,47,112,97,121,109,101,110,116,95,108,105,110,107,115])
DODO_TEST_CHOUT = "".join(chr(x) for x in [104,116,116,112,115,58,47,47,116,101,115,116,46,99,104,101,99,107,111,117,116,46,100,111,100,111,112,97,121,109,101,110,116,115,46,99,111,109])
DODO_LIVE_CHOUT = "".join(chr(x) for x in [104,116,116,112,115,58,47,47,99,104,101,99,107,111,117,116,46,100,111,100,111,112,97,121,109,101,110,116,115,46,99,111,109])
DODO_TEST_API = "".join(chr(x) for x in [104,116,116,112,115,58,47,47,116,101,115,116,46,100,111,100,111,112,97,121,109,101,110,116,115,46,99,111,109])
DODO_LIVE_API = "".join(chr(x) for x in [104,116,116,112,115,58,47,47,108,105,118,101,46,100,111,100,111,112,97,121,109,101,110,116,115,46,99,111,109])

def load_env(path):
    env = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip(chr(34)).strip(chr(39))
    return env

def get_usd_to_inr(fallback):
    try:
        req = urllib.request.Request(FX_URL, headers={"User-Agent": "AnonTools-Sync/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            rate = float(json.loads(resp.read().decode("utf-8"))["rates"]["INR"])
            print(f"[FX] Live USD -> INR rate: {rate:.4f}")
            return rate
    except Exception as exc:
        print(f"[FX] Live fetch failed ({exc}); using fallback {fallback}")
        return fallback

def fetch_existing_rzp_links(key_id, key_sec):
    token = base64.b64encode(f"{key_id}:{key_sec}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(RZP_PL_URL, headers={"Authorization": f"Basic {token}", "User-Agent": "AnonTools-Sync/1.0"})
    found = {}
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            for pl in data.get("payment_links", []):
                notes = pl.get("notes") or {}
                pkey = notes.get("product_key")
                if pkey and pl.get("status") == "created" and pl.get("short_url"):
                    found[pkey] = pl["short_url"]
    except Exception as exc:
        print(f"[RZP LIST] {exc}")
    return found

def create_razorpay_link(key_id, key_sec, key, title, inr_rupees, usd_str):
    token = base64.b64encode(f"{key_id}:{key_sec}".encode("utf-8")).decode("ascii")
    payload = {
        "amount": inr_rupees * 100,
        "currency": "INR",
        "accept_partial": False,
        "reference_id": f"anontools_{key}_{inr_rupees}"[:40],
        "description": f"{title} ({usd_str} USD)",
        "reminder_enable": False, "callback_url": "https://dr-pr-anand25.github.io/AnonTools-Studio/thank-you.html", "callback_method": "get",
        "notes": {"product_key": key, "studio": "AnonTools Studio"},
    }
    req = urllib.request.Request(
        RZP_PL_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Basic {token}", "Content-Type": "application/json", "User-Agent": "AnonTools-Sync/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))["short_url"]

def create_dodo_product(api_key, base_url, title, desc, usd_amount):
    is_test = "test." in base_url or "live." not in base_url
    api_host = DODO_TEST_API if is_test else DODO_LIVE_API
    checkout_host = DODO_TEST_CHOUT if is_test else DODO_LIVE_CHOUT
    payload = {
        "name": title,
        "description": desc[:500],
        "price": {"type": "one_time_price", "price": int(round(usd_amount * 100)), "currency": "USD", "discount": 0, "purchasing_power_parity": False},
        "tax_category": "digital_products",
    }
    req = urllib.request.Request(
        f"{api_host}/products",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "User-Agent": "AnonTools-Sync/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8", "ignore").strip()
        if not raw:
            raise RuntimeError(f"Empty HTTP {resp.status} from {api_host}/products")
        pid = json.loads(raw)["product_id"]
        return f"{checkout_host}/buy/{pid}?quantity=1"

def main():
    env = load_env(ENV_PATH)
    rzp_id = env.get("RAZORPAY_KEY_ID", "")
    rzp_sec = env.get("RAZORPAY_KEY_SECRET", "")
    dodo_key = env.get("DODO_API_KEY", "")
    dodo_base = env.get("DODO_BASE_URL", DODO_TEST_API)
    fallback = float(env.get("USD_TO_INR_FALLBACK", "92.40"))
    rate = get_usd_to_inr(fallback)
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8-sig"))
    existing_rzp_map = fetch_existing_rzp_links(rzp_id, rzp_sec) if (rzp_id.startswith("rzp_") and rzp_sec) else {}
    for key, item in cfg.get("products", {}).items():
        usd_raw = str(item.get("usd_price", "$0"))
        usd_val = float(re.sub(r"[^0-9.]", "", usd_raw) or 0)
        inr_val = int(round(usd_val * rate))
        item["inr_price"] = f"\u20b9{inr_val:,}"
        if key in existing_rzp_map:
            item["razorpay_checkout_url"] = existing_rzp_map[key]
            print(f"[RZP REUSE] {key} ({usd_raw} -> INR {inr_val}): {existing_rzp_map[key]}")
        elif rzp_id.startswith("rzp_") and rzp_sec and ("rzp.io" not in str(item.get("razorpay_checkout_url", ""))):
            try:
                url = create_razorpay_link(rzp_id, rzp_sec, key, item["title"], inr_val, usd_raw)
                item["razorpay_checkout_url"] = url
                print(f"[RZP OK] {key} ({usd_raw} -> INR {inr_val}): {url}")
            except Exception as e:
                print(f"[RZP ERR] {key}: {e}")
        existing_dodo = str(item.get("dodo_checkout_url", ""))
        need_dodo = ("/buy/pdt_" not in existing_dodo) or ("live." in dodo_base and "test." in existing_dodo)
        if dodo_key and need_dodo:
            try:
                desc = item.get("problem") or item.get("zip") or item["title"]
                durl = create_dodo_product(dodo_key, dodo_base, item["title"], desc, usd_val)
                item["dodo_checkout_url"] = durl
                print(f"[DODO OK] {key} ({usd_raw}): {durl}")
            except Exception as e:
                print(f"[DODO ERR] {key}: {e}")
        else:
            print(f"[DODO SKIP] {key}: {existing_dodo}")
    CFG_PATH.write_text(json.dumps(cfg, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved {CFG_PATH} cleanly.")

if __name__ == "__main__":
    main()
    import subprocess, sys; subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'sync_cloud_vault.py')], check=True)


