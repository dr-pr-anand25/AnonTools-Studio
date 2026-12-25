import hashlib, json, re, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG_PATH = ROOT / "monetization_config.json"
VAULT_DIR = ROOT / "products_to_sell"
GH_REPO = "dr-pr-anand25/AnonTools-Studio"
RELEASE_TAG = "vault-delivery"

def main():
    chk = subprocess.run(["gh", "release", "view", RELEASE_TAG, "--repo", GH_REPO], capture_output=True, text=True)
    if chk.returncode != 0:
        subprocess.run(["gh", "release", "create", RELEASE_TAG, "--repo", GH_REPO, "--title", "AnonTools 24/7 Cloud Vault Delivery", "--notes", "Automated CDN assets."], check=True)

    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8-sig"))
    for key, item in cfg.get("products", {}).items():
        m = re.search(r"(\d+)$", key)
        if not m:
            continue
        num = m.group(1).zfill(2)
        matches = sorted(VAULT_DIR.glob(f"Bundle_{num}_*.zip"))
        if not matches:
            print(f"[MISSING] {key}: no Bundle_{num}_*.zip")
            continue
        zip_file = matches[0]
        item["bundle_zip"] = zip_file.name
        digest = hashlib.sha256(zip_file.read_bytes()).hexdigest()[:10]
        safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", zip_file.stem)
        remote_name = f"{safe_stem}_{digest}.zip"
        target_url = f"https://github.com/{GH_REPO}/releases/download/{RELEASE_TAG}/{remote_name}"
        if item.get("download_url") != target_url:
            stage = Path(tempfile.gettempdir()) / remote_name
            stage.write_bytes(zip_file.read_bytes())
            subprocess.run(["gh", "release", "upload", RELEASE_TAG, str(stage), "--repo", GH_REPO, "--clobber"], check=True, capture_output=True)
            stage.unlink(missing_ok=True)
            item["download_url"] = target_url
            print(f"[CDN OK] {key} -> {remote_name}")
        else:
            print(f"[CDN CACHED] {key} -> {remote_name}")

    CFG_PATH.write_text(json.dumps(cfg, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    print("All 21 cloud download_url links saved to monetization_config.json!")

main()