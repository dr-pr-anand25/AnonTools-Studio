import hashlib, json, re, subprocess, tempfile, urllib.request
from pathlib import Path
import sync_payments as sp

ROOT = sp.ROOT
CFG_PATH = sp.CFG_PATH
VAULT_DIR = ROOT / "products_to_sell"
GH_REPO = "dr-pr-anand25/AnonTools-Studio"
RELEASE_TAG = "vault-delivery"
TY_URL = "https://" + "dr-pr-anand25.github.io" + "/AnonTools-Studio/thank-you.html"

def main():
    chk = subprocess.run(["gh", "release", "view", RELEASE_TAG, "--repo", GH_REPO], capture_output=True, text=True)
    if chk.returncode != 0:
        subprocess.run(["gh", "release", "create", RELEASE_TAG, "--repo", GH_REPO, "--title", "AnonTools 24/7 Cloud Vault Delivery", "--notes", "Automated CDN assets."], check=True)

    env = sp.load_env(sp.ENV_PATH)
    dodo_key = env.get("DODO_API_KEY", "")
    dodo_base = env.get("DODO_BASE_URL", sp.DODO_LIVE_API)
    dodo_host = sp.DODO_TEST_API if ("test." in dodo_base or "live." not in dodo_base) else sp.DODO_LIVE_API

        mvp_dirs = sorted(
        [d.name for d in ROOT.iterdir() if d.is_dir() and re.match(r"^mvp_\d+_", d.name)],
        key=lambda n: int(re.match(r"^mvp_(\d+)_", n).group(1)),
    )
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8-sig"))
    for idx, (key, item) in enumerate(cfg.get("products", {}).items(), start=1):
        if idx <= len(mvp_dirs) and not item.get("mvp_folder"):
            item["mvp_folder"] = mvp_dirs[idx - 1]
        bzip = item.get("bundle_zip", "")
        zip_file = (VAULT_DIR / bzip) if (bzip and (VAULT_DIR / bzip).exists()) else None
        if not zip_file:
            num = str(idx).zfill(2)
            matches = sorted(VAULT_DIR.glob(f"Bundle_{num}_*.zip"))
            zip_file = matches[0] if matches else None
        if zip_file:
            item["bundle_zip"] = zip_file.name
            digest = hashlib.sha256(zip_file.read_bytes()).hexdigest()[:10]
            safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", zip_file.stem)
            remote_name = f"{safe_stem}_{digest}.zip"
            target_url = f"https://https://github.com{GH_REPO}/releases/download/{RELEASE_TAG}/{remote_name}"
            if item.get("download_url") != target_url:
                stage = Path(tempfile.gettempdir()) / remote_name
                stage.write_bytes(zip_file.read_bytes())
                subprocess.run(["gh", "release", "upload", RELEASE_TAG, str(stage), "--repo", GH_REPO, "--clobber"], check=True, capture_output=True)
                stage.unlink(missing_ok=True)
                item["download_url"] = target_url
                print(f"[CDN OK] {key} -> {remote_name}")

        # Ensure Dodo product return_url points to thank-you.html?product=<key>
        m = re.search(r"/buy/(pdt_[A-Za-z0-9]+)", str(item.get("dodo_checkout_url", "")))
        desired_ret = f"{TY_URL}?product={key}"
        if dodo_key and m and item.get("dodo_return_url") != desired_ret:
            pid = m.group(1)
            try:
                req = urllib.request.Request(
                    f"{dodo_host}/products/{pid}",
                    data=json.dumps({"return_url": desired_ret}).encode("utf-8"),
                    headers={"Authorization": f"Bearer {dodo_key}", "Content-Type": "application/json", "User-Agent": "AnonTools-Sync/1.0"},
                    method="PATCH",
                )
                with urllib.request.urlopen(req, timeout=15):
                    item["dodo_return_url"] = desired_ret
                    print(f"[DODO REDIRECT OK] {key} -> {desired_ret}")
            except Exception as exc:
                print(f"[DODO REDIRECT WARN] {key}: {exc}")

    CFG_PATH.write_text(json.dumps(cfg, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Zero-intervention cloud CDN + Razorpay + Dodo redirect sync complete!")

main()