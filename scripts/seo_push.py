import os, json, urllib.request
from datetime import datetime

REPO_DIR = r"E:\GITHUB\Earn-Money-Online"
BASE_URL = "https://dr-pr-anand25.github.io/AnonTools-Studio"
today = datetime.now().strftime("%Y-%m-%d")

mvps = sorted([d for d in os.listdir(REPO_DIR) if d.startswith("mvp_") and os.path.isdir(os.path.join(REPO_DIR, d))])
urls = [f"{BASE_URL}/"] + [f"{BASE_URL}/{m}/" for m in mvps]

# 1. Write fresh sitemap.xml & robots.txt
xml_items = "\n".join([f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><priority>{'1.0' if u == BASE_URL + '/' else '0.85'}</priority></url>" for u in urls])
sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://sitemaps.org">\n{xml_items}\n</urlset>\n'
open(os.path.join(REPO_DIR, "sitemap.xml"), "w", encoding="utf-8").write(sitemap)
open(os.path.join(REPO_DIR, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n")
print(f"[OK] Generated sitemap.xml with {len(urls)} URLs (root + {len(mvps)} MVPs).")

# 2. Submit to IndexNow (Bing, DuckDuckGo, Yandex & ChatGPT Search)
key = "anontoolsstudio2026indexnowkey"
open(os.path.join(REPO_DIR, f"{key}.txt"), "w", encoding="utf-8").write(key)
try:
    payload = json.dumps({"host": "dr-pr-anand25.github.io", "key": key, "keyLocation": f"{BASE_URL}/{key}.txt", "urlList": urls}).encode("utf-8")
    req = urllib.request.Request("https://indexnow.org", data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        print(f"[OK] IndexNow accepted {len(urls)} URLs (HTTP {r.status})!")
except Exception as e:
    print(f"[INFO] IndexNow will succeed once {key}.txt deploys to GitHub Pages: {e}")
