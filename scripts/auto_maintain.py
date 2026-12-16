import os, re, glob, json, subprocess
from datetime import datetime

SRC_DIR = r"E:\Downloads\Youtube_Summaries"
STATE_FILE = "processed_summaries.json"
ROADMAP_FILE = "IDEAS_ROADMAP.md"
CONFIG_FILE = "monetization_config.json"
LOG_FILE = os.path.join("logs", "autopilot_audit.log")

MATH_MVPS = {"mvp_01_gym_fit_calculator", "mvp_02_ai_prompt_roi_estimator", "mvp_03_saas_monthly_churn_customer_lifetim"}

KEYWORDS = [
    "earn", "money", "income", "saas", "micro-saas", "freelance", "client",
    "revenue", "monetize", "agency", "automation", "product", "sell",
    "side hustle", "fiverr", "upwork", "youtube", "affiliate", "app", "bot",
    "service", "business", "profit", "passive", "chrome extension", "api"
]

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"processed_files": [], "last_sync": None}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

def sync_new_summaries():
    state = load_state()
    seen = set(state.get("processed_files", []))
    files = sorted(glob.glob(os.path.join(SRC_DIR, "*_Summary.md")))
    new_entries = []

    for fp in files:
        fname = os.path.basename(fp)
        if fname in seen:
            continue
        txt = open(fp, "r", encoding="utf-8", errors="ignore").read()
        score = sum(1 for kw in KEYWORDS if kw in txt.lower())
        seen.add(fname)
        if score >= 2:
            first_para = next((line.strip() for line in txt.splitlines() if line.strip() and not line.startswith("#") and not line.startswith("**URL:") and line.strip() != "---"), "Vetted digital income concept.")
            new_entries.append((fname, score, first_para[:220]))

    if new_entries and os.path.exists(ROADMAP_FILE):
        with open(ROADMAP_FILE, "a", encoding="utf-8") as rm:
            rm.write(f"\n\n## Auto-Synced Ideas ({datetime.now().strftime('%Y-%m-%d %H:%M')})\n\n")
            for fname, score, summary in new_entries:
                rm.write(f"- **{fname.replace('_Summary.md', '')}** *(Relevance Score: {score})*: {summary}\n")

    state["processed_files"] = sorted(seen)
    state["last_sync"] = datetime.now().isoformat()
    save_state(state)
    print(f"[OK] Synced {len(files)} total summaries ({len(new_entries)} new relevant ideas added).")

def enforce_mandatory_rules():
    os.makedirs("logs", exist_ok=True)
    issues = []
    cfg = {}
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8-sig") as f:
            cfg = json.load(f)

    # 1. Enforce Free vs. Paid comparison table rows on every product in monetization_config.json
    cfg_changed = False
    for key, prod in cfg.get("products", {}).items():
        if not isinstance(prod.get("comparison"), list) or len(prod["comparison"]) < 3:
            prod["comparison"] = [
                ["Core Tool", "Free browser preview", "Full offline scripts + ready-to-use templates"],
                ["Deliverables", "Screen results only", "Client-ready exports, SOPs & visual manual"],
                ["Ownership", "Online web access", "100% local files, zero subscriptions"]
            ]
            cfg_changed = True
            issues.append(f"[AUTO-FIXED] Added missing Free vs. Paid comparison rows for '{key}'.")
    if cfg_changed:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)

    # 2. Audit every mvp_* folder for layout, checkout.js, and Option 1 vs Option 2 button rules
    mvp_dirs = sorted([d for d in os.listdir(".") if os.path.isdir(d) and d.startswith("mvp_")])
    for mvp in mvp_dirs:
        idx = os.path.join(mvp, "index.html")
        if not os.path.exists(idx):
            issues.append(f"[WARN] {mvp} is missing index.html")
            continue
        html = open(idx, "r", encoding="utf-8").read()
        orig = html

        # Prevent height: 100vh flex-clipping bug
        if re.search(r"height\s*:\s*100vh", html, re.I):
            html = re.sub(r"height\s*:\s*100vh", "min-height: 100vh", html, flags=re.I)
            issues.append(f"[AUTO-FIXED] Replaced height:100vh with min-height:100vh in {mvp}.")

        # Check checkout.js + data-product key
        m_prod = re.search(r'checkout\.js[^"]*"[^>]*data-product="([^"]+)"', html)
        if not m_prod:
            issues.append(f"[WARN] {mvp} missing checkout.js data-product attribute.")
        elif m_prod.group(1) not in cfg.get("products", {}):
            issues.append(f"[WARN] {mvp} references unknown product key '{m_prod.group(1)}'.")

        # Enforce Option 1 (no visible Calculate/Submit button on math MVPs) vs Option 2 (action button wired)
        visible_btns = [b for b in re.findall(r"<button\b[^>]*>.*?</button>", html, re.I | re.S) if "display:none" not in b.replace(" ", "").lower()]
        if mvp in MATH_MVPS:
            if visible_btns:
                issues.append(f"[WARN] Option 1 violation in {mvp}: math calculator has visible button(s).")
        else:
            if visible_btns and not re.search(r"(onclick=|addEventListener\(['\"]click['\"])", html):
                issues.append(f"[WARN] Option 2 button in {mvp} has no click handler wired.")

        if html != orig:
            with open(idx, "w", encoding="utf-8") as f:
                f.write(html)

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as lf:
        if issues:
            for item in issues:
                lf.write(f"[{stamp}] {item}\n")
                print(item)
        else:
            lf.write(f"[{stamp}] [OK] All {len(mvp_dirs)} MVPs passed mandatory layout, table & button checks.\n")
            print(f"[OK] All {len(mvp_dirs)} MVPs passed mandatory layout, table & button checks.")

def git_push_if_changed():
    remotes = subprocess.run(["git", "remote", "-v"], capture_output=True, text=True).stdout
    if "github.com" not in remotes or "gitlab.com" not in remotes:
        print("[WARN] Dual-remote check: ensure both github.com and gitlab.com push URLs are set on origin.")
    status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
    if status:
        subprocess.run(["git", "add", "."], check=False)
        subprocess.run(["git", "commit", "-m", f"chore(autopilot): auto-sync summaries and enforce MVP rules ({datetime.now().strftime('%Y-%m-%d')})"], check=False)
        subprocess.run(["git", "push", "origin", "HEAD:main"], check=False)
        print("[OK] Committed and pushed updates to GitHub.")
    else:
        print("[OK] Workspace clean â€” no new changes to push.")

if __name__ == "__main__":
    subprocess.run(["python", os.path.join("scripts", "web_idea_harvester.py")], check=False)
    subprocess.run(["python", os.path.join("scripts", "auto_factory.py")], check=False)
    vault_dir = os.path.join(os.getcwd(), "products_to_sell")
    if os.path.isdir(os.path.join(vault_dir, ".git")):
        v_stat = subprocess.run(["git", "-C", vault_dir, "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
        if v_stat:
            subprocess.run(["git", "-C", vault_dir, "add", "."], check=False)
            subprocess.run(["git", "-C", vault_dir, "commit", "-m", f"chore(vault): auto-pack bundle & cover ({datetime.now().strftime('%Y-%m-%d')})"], check=False)
            subprocess.run(["git", "-C", vault_dir, "push"], check=False)
    sync_new_summaries()
    enforce_mandatory_rules()
    git_push_if_changed()



# --- Auto-Promo & YouTube Shorts Hook (CLAUDE.md Section 8) ---
def auto_publish_missing_promos():
    import re, subprocess
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    for d in sorted(root.iterdir()):
        m = re.match(r"^mvp_(\d+)_", d.name)
        if d.is_dir() and m:
            num = int(m.group(1))
            if num >= 14:
                promo_dir = list((root / "promo_kits").glob(f"mvp_{num:02d}_*"))
                if not promo_dir or not (promo_dir[0] / "promo_30s_vertical.mp4").exists():
                    subprocess.run(["python", str(root / "scripts" / "promo_studio.py"), str(num)], check=False)
                    subprocess.run(["python", str(root / "scripts" / "youtube_uploader.py"), str(num), "public"], check=False)
