import os, re, json, socket, subprocess, ctypes

REPO_DIR = r"E:\GITHUB\Earn-Money-Online"
LOCK_FILE = os.path.join(REPO_DIR, "factory_daily_lock.json")
ROADMAP_FILE = os.path.join(REPO_DIR, "IDEAS_ROADMAP.md")

MB_YESNO = 0x04
MB_ICONQUESTION = 0x20
MB_ICONINFO = 0x40
MB_TOPMOST = 0x40000
IDYES = 6

def popup(title, text, icon=MB_ICONQUESTION):
    return ctypes.windll.user32.MessageBoxW(0, text, title, MB_YESNO | icon | MB_TOPMOST) == IDYES

def peek_next_idea():
    if not os.path.exists(ROADMAP_FILE):
        return None
    for line in open(ROADMAP_FILE, encoding="utf-8").read().splitlines():
        m = re.match(r"^\s*-\s*\[\s*\]\s*(.+)$", line)
        if m:
            t = re.sub(r"\*+|\[\w+[^\]]*\]", "", m.group(1)).strip()
            return re.sub(r"\(Score:.*?\)", "", t).strip(" :-")
    return None

def local_llm_online():
    import shutil
    if shutil.which('ollama'):
        return True
    for port in (1234, 11434):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.4):
                return True
        except Exception:
            pass
    return False

def trigger_extra_build():
    if os.path.exists(LOCK_FILE):
        os.remove(LOCK_FILE)
    subprocess.run(["python", os.path.join(REPO_DIR, "scripts", "auto_factory.py")], cwd=REPO_DIR, check=False)
    vault = os.path.join(REPO_DIR, "products_to_sell")
    subprocess.run(["git", "-C", vault, "add", "."], check=False)
    subprocess.run(["git", "-C", vault, "commit", "-m", "chore(vault): on-demand bundle & cover"], check=False)
    subprocess.run(["git", "-C", vault, "push"], check=False)
    subprocess.run(["git", "-C", REPO_DIR, "add", "."], check=False)
    subprocess.run(["git", "-C", REPO_DIR, "commit", "-m", "feat(factory): on-demand MVP build & payment sync"], check=False)
    subprocess.run(["git", "-C", REPO_DIR, "push", "origin", "HEAD:main"], check=False)

def ask_and_build(finished_mvp=None, direct_cli=False):
    nxt = peek_next_idea()
    if not nxt:
        if direct_cli:
            print("[INFO] No unchecked ideas left in IDEAS_ROADMAP.md.")
        return

    if not direct_cli:
        msg1 = f"{finished_mvp or 'Today\'s MVP'} finished!\n\nNext queued idea:\n• {nxt[:110]}\n\nDo you want to build another MVP?"
        if not popup("AnonTools Auto-Factory", msg1, MB_ICONINFO):
            return

    llm_up = local_llm_online()
    est_time = "60 to 120 seconds" if llm_up else "15 to 25 seconds"
    mode_lbl = "Ollama (qwen2.5-coder:7b) + 5-File Bundle + Payment Sync & Git Push" if llm_up else "Domain-Smart Engine + Payment Sync + Git Push"

    msg2 = (
        f"Estimated time needed with your laptop ON:\n"
        f"⏱️  ~{est_time}\n"
        f"⚙️  Mode: {mode_lbl}\n\n"
        f"Next MVP: {nxt[:100]}\n\n"
        f"Is this time acceptable? Click YES to keep your laptop awake and start building now."
    )
    if popup("Confirm Laptop Awake Time — AnonTools Studio", msg2, MB_ICONQUESTION):
        print(f"[START] Building next MVP (~{est_time})...")
        trigger_extra_build()
        new_last = json.load(open(LOCK_FILE, encoding="utf-8")).get("last_mvp", "New MVP") if os.path.exists(LOCK_FILE) else "New MVP"
        ask_and_build(finished_mvp=new_last, direct_cli=False)
    else:
        print("[CANCELLED] Extra MVP build skipped.")

if __name__ == "__main__":
    import sys
    if "--cli" in sys.argv:
        ask_and_build(direct_cli=True)
    else:
        last = json.load(open(LOCK_FILE, encoding="utf-8")).get("last_mvp", "MVP") if os.path.exists(LOCK_FILE) else "MVP"
        ask_and_build(finished_mvp=last, direct_cli=False)
