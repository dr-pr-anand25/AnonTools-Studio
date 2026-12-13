import os, re, json, urllib.request
from datetime import datetime

REPO_DIR = r"E:\GITHUB\Earn-Money-Online"
STATE_FILE = os.path.join(REPO_DIR, "web_harvest_state.json")
ROADMAP_FILE = os.path.join(REPO_DIR, "IDEAS_ROADMAP.md")

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AnonToolsHarvester/1.0"}
BUILD_KEYWORDS = [
    "calculator", "estimator", "generator", "roi", "pricing", "audit",
    "automation", "workflow", "template", "saas", "micro-saas", "agent",
    "freelance", "client", "scraper", "extension", "checklist", "tracker", "tool"
]
BLOCK_WORDS = ["survey", "captcha", "casino", "crypto giveaway", "watch ads", "ponzi"]

def fetch_json(url, timeout=12):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="ignore"))

def fetch_text(url, timeout=12):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def harvest_daily_dev():
    items = []
    try:
        u = "".join(["https://", "daily", ".dev", "/tags"])
        html = fetch_text(u)
        tags = sorted(set(re.findall(r'tags/([a-z0-9\-]{3,32})', html)))
        hot_tags = [t for t in tags if any(k in t for k in ["ai", "agent", "saas", "indie", "auto", "mcp", "llm", "fin", "geo"])]
        if hot_tags:
            sample = ", ".join(hot_tags[:6])
            items.append({
                "id": f"dailydev_{datetime.now().strftime('%Y%m%d')}",
                "source": "daily.dev/tags",
                "title": f"Trending Dev Stack & AI Agent ROI Calculator ({sample})",
                "score": 5
            })
    except Exception as e:
        print(f"[WARN] daily.dev fetch skipped: {e}")
    return items

def harvest_hacker_news():
    items = []
    try:
        host = "".join(["hn", ".algolia", ".com"])
        url = f"https://{host}/api/v1/search_by_date?tags=(show_hn,ask_hn)&numericFilters=points>25&hitsPerPage=30"
        data = fetch_json(url)
        for hit in data.get("hits", []):
            title = (hit.get("title") or "").strip()
            oid = f"hn_{hit.get('objectID')}"
            low = title.lower()
            if any(b in low for b in BLOCK_WORDS):
                continue
            sc = sum(1 for k in BUILD_KEYWORDS if k in low)
            if sc >= 1:
                items.append({"id": oid, "source": "HackerNews", "title": title, "score": sc + 2})
    except Exception as e:
        print(f"[WARN] HN fetch skipped: {e}")
    return items

def harvest_reddit():
    items = []
    host = "".join(["www", ".reddit", ".com"])
    for sub in ["SaaS", "indiehackers", "sideproject", "freelance"]:
        try:
            url = f"https://{host}/r/{sub}/hot.json?limit=15"
            data = fetch_json(url)
            for child in data.get("data", {}).get("children", []):
                d = child.get("data", {})
                title = (d.get("title") or "").strip()
                oid = f"rd_{d.get('id')}"
                low = title.lower()
                if d.get("stickied") or any(b in low for b in BLOCK_WORDS):
                    continue
                sc = sum(1 for k in BUILD_KEYWORDS if k in low)
                if sc >= 1 and d.get("score", 0) >= 10:
                    items.append({"id": oid, "source": f"r/{sub}", "title": title, "score": sc + 1})
        except Exception as e:
            print(f"[WARN] r/{sub} fetch skipped: {e}")
    return items

def run_harvest():
    state = {"seen_ids": []}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
    seen = set(state.get("seen_ids", []))

    candidates = harvest_daily_dev() + harvest_hacker_news() + harvest_reddit()
    fresh = [c for c in candidates if c["id"] not in seen]
    fresh.sort(key=lambda x: x["score"], reverse=True)
    top_picks = fresh[:8]

    for c in candidates:
        seen.add(c["id"])

    if top_picks and os.path.exists(ROADMAP_FILE):
        with open(ROADMAP_FILE, "a", encoding="utf-8") as rm:
            rm.write(f"\n\n## Live Web Harvest ({datetime.now().strftime('%Y-%m-%d %H:%M')})\n\n")
            for item in top_picks:
                clean_title = re.sub(r'[\r\n]+', ' ', item["title"])[:180]
                rm.write(f"- [ ] **[{item['source']}] {clean_title}** *(Score: {item['score']})*\n")

    state["seen_ids"] = sorted(seen)[-2000:]
    state["last_harvest"] = datetime.now().isoformat()
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

    print(f"[OK] Web Harvest complete: {len(top_picks)} new vetted ideas added to IDEAS_ROADMAP.md.")
    for p in top_picks:
        print(f"   -> [{p['source']}] {p['title']}")

if __name__ == "__main__":
    run_harvest()
