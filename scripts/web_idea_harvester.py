import os, re, json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime

REPO_DIR = r"E:\GITHUB\Earn-Money-Online"
STATE_FILE = os.path.join(REPO_DIR, "web_harvest_state.json")
ROADMAP_FILE = os.path.join(REPO_DIR, "IDEAS_ROADMAP.md")

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AnonToolsHarvester/2.0"}
BUILD_KEYWORDS = [
    "calculator", "estimator", "generator", "roi", "pricing", "audit",
    "automation", "workflow", "template", "saas", "micro-saas", "agent",
    "freelance", "client", "scraper", "extension", "checklist", "tracker", "tool", "cost"
]
BLOCK_WORDS = ["survey", "captcha", "casino", "crypto giveaway", "watch ads", "ponzi", "conjecture", "pull request", "acquires", "hiring", "recruiter", "patch tuesday", "game on mobile"]

def fetch_text(url, timeout=12):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def fetch_json(url, timeout=12):
    return json.loads(fetch_text(url, timeout=timeout))

def score_title(title):
    low = title.lower()
    if any(b in low for b in BLOCK_WORDS):
        return 0
    return sum(1 for k in BUILD_KEYWORDS if k in low)

def harvest_daily_dev():
    items = []
    base = "".join(["https://", "daily", ".dev"])
    pages = [
        ("/tags", r'tags/([a-z0-9\-]{3,32})', "daily.dev/tags"),
        ("/sources", r'sources/([a-z0-9\-]{3,40})', "daily.dev/sources"),
        ("/users", r'@([a-z0-9_\-]{3,35})', "daily.dev/users"),
        ("/marketplace", r'marketplace/([a-z0-9\-]{3,45})', "daily.dev/marketplace"),
        ("/explore", r'posts/([a-z0-9\-]{6,60})', "daily.dev/explore"),
        ("/blog", r'blog/([a-z0-9\-]{6,65})', "daily.dev/blog"),
    ]
    stamp = datetime.now().strftime("%Y%m%d")
    for path, pat, label in pages:
        try:
            html = fetch_text(base + path)
            slugs = sorted(set(re.findall(pat, html)))
            hot = [s for s in slugs if any(k in s for k in ["ai", "agent", "saas", "indie", "auto", "cloud", "cost", "llm", "fin", "dev", "tool"])]
            if hot:
                sample = ", ".join(s.replace("-", " ") for s in hot[:4])
                items.append({
                    "id": f"dd_{label.replace('/', '_')}_{stamp}",
                    "source": label,
                    "title": f"ROI & Workflow Estimator ({sample})",
                    "score": 5
                })
        except Exception as e:
            print(f"[WARN] {label} skipped: {e}")
    try:
        hl_html = fetch_text(base + "/highlights")
        for m in re.findall(r'>([^<]{25,110})</(?:a|h2|h3|p|span)>', hl_html):
            clean = re.sub(r'\s+', ' ', m).strip()
            sc = score_title(clean)
            if sc >= 1 and any(w in clean.lower() for w in ["ai", "cost", "breach", "cloud", "rust", "gpt", "agent", "api", "cut", "save"]):
                items.append({
                    "id": f"dd_hl_{abs(hash(clean)) % 10000000}",
                    "source": "daily.dev/highlights",
                    "title": f"ROI & Risk Estimator: {clean}",
                    "score": sc + 4
                })
    except Exception as e:
        print(f"[WARN] daily.dev/highlights skipped: {e}")
    return items

def harvest_hacker_news():
    items = []
    try:
        url = "".join(["https://", "hn", ".algolia", ".com/api/v1/search_by_date?tags=(show_hn,ask_hn)&numericFilters=points>25&hitsPerPage=30"])
        for hit in fetch_json(url).get("hits", []):
            title = (hit.get("title") or "").strip()
            sc = score_title(title)
            if sc >= 1:
                items.append({"id": f"hn_{hit.get('objectID')}", "source": "HackerNews", "title": title, "score": sc + 2})
    except Exception as e:
        print(f"[WARN] HN skipped: {e}")
    return items

def harvest_devto():
    items = []
    try:
        url = "https://" + "dev.to/api/articles?top=1&per_page=25"
        for art in fetch_json(url):
            title = (art.get("title") or "").strip()
            sc = score_title(title)
            if sc >= 1:
                items.append({"id": f"devto_{art.get('id')}", "source": "DEV.to", "title": title, "score": sc + 2})
    except Exception as e:
        print(f"[WARN] DEV.to skipped: {e}")
    return items

def harvest_product_hunt():
    items = []
    try:
        xml_txt = fetch_text("".join(["https://", "www", ".producthunt", ".com/feed"]))
        root = ET.fromstring(xml_txt)
        for entry in root.findall(".//{http://w3.org}entry")[:20]:
            t_el = entry.find("{http://w3.org}title")
            id_el = entry.find("{http://w3.org}id")
            title = (t_el.text or "").strip() if t_el is not None else ""
            sc = score_title(title)
            if sc >= 1 and id_el is not None:
                items.append({"id": f"ph_{id_el.text}", "source": "ProductHunt", "title": title, "score": sc + 3})
    except Exception as e:
        print(f"[WARN] ProductHunt skipped: {e}")
    return items

def harvest_huggingface():
    items = []
    try:
        url = "https://" + "huggingface.co/api/spaces?sort=likes&direction=-1&limit=15"
        for sp in fetch_json(url):
            sid = sp.get("id", "")
            sc = score_title(sid.replace("-", " ").replace("/", " "))
            if sc >= 1:
                items.append({"id": f"hf_{sid}", "source": "HuggingFace", "title": f"AI Utility Calculator for {sid}", "score": sc + 2})
    except Exception as e:
        print(f"[WARN] HuggingFace skipped: {e}")
    return items

def harvest_buyer_pain_niches():
    import xml.etree.ElementTree as ET
    base_r = "https://www." + "reddit" + ".com/r/"
    feeds = [
        ("AmazonFBA", base_r + "FulfillmentByAmazon/new/.rss"),
        ("Educators", base_r + "Teachers/new/.rss"),
        ("Freelancers", base_r + "freelance/new/.rss"),
        ("DevOps", base_r + "devops/new/.rss"),
        ("SmallBiz", base_r + "smallbusiness/new/.rss"),
    ]
    pain_keys = [
        "automate", "automation", "spreadsheet", "excel", "csv", "template",
        "calculator", "pricing", "invoice", "grade", "grading", "syllabus",
        "quiz", "audit", "acos", "margin", "profit", "retainer", "proposal",
        "manual", "tracking", "compliance", "checklist", "estimate", "quote"
    ]
    out = []
    for niche, url in feeds:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (AnonTools-Harvester/2.0)"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                xml_data = resp.read()
            root = ET.fromstring(xml_data)
            ns = {"atom": "http://www." + "w3" + ".org/2005/Atom"}
            for entry in root.findall("atom:entry", ns):
                title_el = entry.find("atom:title", ns)
                title = (title_el.text or "").strip() if title_el is not None else ""
                low = title.lower()
                if len(title) < 18 or "?" not in title and not any(k in low for k in pain_keys):
                    continue
                if any(k in low for k in pain_keys):
                    out.append((f"NichePain/{niche}", f"{niche} Workflow & Audit Toolkit: {title}"))
        except Exception:
            continue
    return out[:6]

def harvest_lobsters():
    items = []
    try:
        url = "".join(["https://", "lobste", ".rs/newest.json"])
        for post in fetch_json(url)[:25]:
            title = (post.get("title") or "").strip()
            sc = score_title(title)
            if sc >= 1:
                items.append({"id": f"lob_{post.get('short_id')}", "source": "Lobsters", "title": title, "score": sc + 2})
    except Exception as e:
        print(f"[WARN] Lobsters skipped: {e}")
    return items

def run_harvest():
    state = {"seen_ids": []}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
    seen = set(state.get("seen_ids", []))

    candidates = (
        harvest_daily_dev() + harvest_hacker_news() +
        harvest_devto() + harvest_product_hunt() + harvest_huggingface() + harvest_lobsters() + harvest_buyer_pain_niches()
    )
    fresh = [c for c in candidates if c["id"] not in seen]
    fresh.sort(key=lambda x: x["score"], reverse=True)
    top_picks = fresh[:10]

    for c in candidates:
        seen.add(c["id"])

    if top_picks and os.path.exists(ROADMAP_FILE):
        with open(ROADMAP_FILE, "a", encoding="utf-8") as rm:
            rm.write(f"\n\n## Multi-Source Live Harvest ({datetime.now().strftime('%Y-%m-%d %H:%M')})\n\n")
            for item in top_picks:
                clean_title = re.sub(r'[\r\n]+', ' ', item["title"])[:180]
                rm.write(f"- [ ] **[{item['source']}] {clean_title}** *(Score: {item['score']})*\n")

    state["seen_ids"] = sorted(seen)[-3000:]
    state["last_harvest"] = datetime.now().isoformat()
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

    print(f"[OK] Multi-Source Harvest complete: {len(top_picks)} new vetted ideas queued in IDEAS_ROADMAP.md.")
    for p in top_picks:
        print(f"   -> [{p['source']}] {p['title']}")

if __name__ == "__main__":
    run_harvest()
