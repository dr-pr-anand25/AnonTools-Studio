import json, re, shutil, subprocess, urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG_PATH = ROOT / "monetization_config.json"
ROADMAP_PATH = ROOT / "IDEAS_ROADMAP.md"
INBOX_PATH = ROOT / "IDEAS_INBOX.md"
HARVESTER = ROOT / "scripts" / "web_idea_harvester.py"
OLLAMA_HOST = "http://127.0.0.1" + ":11434"

def run_harvester_isolated():
    old_roadmap = ROADMAP_PATH.read_text(encoding="utf-8") if ROADMAP_PATH.exists() else ""
    if HARVESTER.exists():
        subprocess.run(["python", str(HARVESTER)], cwd=str(ROOT), check=False)
    new_roadmap = ROADMAP_PATH.read_text(encoding="utf-8") if ROADMAP_PATH.exists() else ""
    # Restore clean approved-only IDEAS_ROADMAP.md
    ROADMAP_PATH.write_text(old_roadmap, encoding="utf-8")
    candidates = []
    for line in new_roadmap.splitlines():
        if line not in old_roadmap:
            m = re.match(r"^\s*-\s*\[\s*\]\s*(.+)$", line)
            if m:
                candidates.append(m.group(1).strip())
    return candidates[-15:]

def get_existing_titles():
    if not CFG_PATH.exists():
        return []
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8-sig"))
    return [v.get("title", "") for v in cfg.get("products", {}).values()]

def explain_with_ai(raw_items, existing_titles):
    prompt = (
        "You are an indie SaaS product strategist for AnonTools Studio (21 existing micro-SaaS calculators + downloadable PowerShell/Python ZIP toolkits priced $9-$19).\n"
        f"Existing 21 products (DO NOT duplicate): {json.dumps(existing_titles)}\n"
        f"Freshly harvested signals from daily.dev / YouTube / DEV.to: {json.dumps(raw_items)}\n\n"
        "Select the top 5 distinct, high-converting micro-tool ideas. For each idea, output clean Markdown with:\n"
        "### Idea N: <Clear Tool Name> (Recommended Price: $9 or $19)\n"
        "- **Target Buyer**: ...\n"
        "- **Real Pain Point**: ...\n"
        "- **Free Web Calculator (LHS)**: Exact inputs and outputs\n"
        "- **Paid Pro ZIP Bundle (RHS)**: 3 concrete scripts/templates included in the ZIP\n"
        "- **To Approve (copy this line into IDEAS_ROADMAP.md)**: `- [ ] <Clear Tool Name> ($9)`\n"
    )
    for cli in ("fcc-claude", "claude"):
        exe = shutil.which(cli)
        if exe:
            try:
                res = subprocess.run([exe, "-p", prompt], capture_output=True, text=True, timeout=90, shell=True)
                if res.returncode == 0 and len(res.stdout.strip()) > 120:
                    return res.stdout.strip()
            except Exception:
                pass
    try:
        tags = json.loads(urllib.request.urlopen(f"{OLLAMA_HOST}/api/tags", timeout=3).read().decode("utf-8"))
        models = [m["name"] for m in tags.get("models", [])]
        chosen = next((m for m in models if re.search(r"(7b|8b|9b|14b)", m)), models[0] if models else "")
        if chosen:
            body = json.dumps({"model": chosen, "prompt": prompt, "stream": False}).encode("utf-8")
            req = urllib.request.Request(f"{OLLAMA_HOST}/api/generate", data=body, headers={"Content-Type": "application/json"}, method="POST")
            out = json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8"))
            if out.get("response"):
                return out["response"].strip()
    except Exception:
        pass
    lines = []
    for idx, raw in enumerate(raw_items[:5], start=1):
        clean = re.sub(r"\(Score:.*?\)|\[[^\]]+\]", "", raw).strip(" -*[]")
        lines.append(f"### Idea {idx}: {clean} ($9)\n- **Source Signal**: {raw}\n- **To Approve**: `- [ ] {clean} ($9)`\n")
    return "\n".join(lines)

def main():
    raw = run_harvester_isolated()
    existing = get_existing_titles()
    report = explain_with_ai(raw, existing)
    header = (
        f"# AnonTools Studio — Curated MVP Ideas Inbox\n"
        f"_Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')} IST from daily.dev, YouTube & developer trends._\n\n"
        "Review the ideas below. Copy ONLY the `- [ ] ...` approval lines you want into `IDEAS_ROADMAP.md` and run `python scripts/auto_factory.py`.\n\n---\n\n"
    )
    INBOX_PATH.write_text(header + report + "\n", encoding="utf-8")
    print(f"Saved clearly explained MVP proposals to {INBOX_PATH}")

if __name__ == "__main__":
    main()