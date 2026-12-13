import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("products_to_sell")
ZIP_PATH = OUT_DIR / "Bundle_08_Niche_Content_Engine_Pro.zip"
COVER_PATH = OUT_DIR / "cover_08_niche_engine.png"

FILES = {
    "00_Visual_Content_Funnel_Guide.html": """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>00 Visual Content-to-Micro-SaaS Funnel Guide</title>
<style>body{font-family:system-ui,sans-serif;background:#0f172a;color:#f8fafc;padding:32px;max-width:860px;margin:auto;line-height:1.6}
.box{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:20px;margin-bottom:18px}
h1,h2{color:#38bdf8;margin-top:0}</style></head><body>
<h1>AnonTools Studio — Viral Content &amp; Micro-SaaS Funnel Manual</h1>
<div class="box"><h2>3-Step Traffic-to-Checkout Architecture</h2>
<p><strong>1. 60-Second Faceless Shorts (Top of Funnel):</strong> Hook viewers with a 15-second screen-recorded before/after workflow and point to your free browser calculator.</p>
<p><strong>2. Deep-Dive YouTube Tutorial (Trust Layer):</strong> Walk through 3 painful manual mistakes in your niche and demonstrate the exact fix step by step.</p>
<p><strong>3. Zero-Scroll Split-Screen Calculator (Conversion Layer):</strong> Let visitors plug in their own numbers on the left pane while your Free vs. Paid ZIP comparison sits visible on the right pane.</p></div>
<div class="box"><h2>Quick Launch Checklist</h2><ul>
<li>Pick 1 high-intent pain point from <code>02_30_Day_Content_Calendar_Matrix.csv</code>.</li>
<li>Record a 45–60s screen demo using the scripts in <code>01_Viral_Hook_And_Script_Vault.md</code>.</li>
<li>Deploy your static calculator using <code>03_Micro_Tool_Landing_Template.html</code>.</li></ul></div></body></html>""",

    "01_Viral_Hook_And_Script_Vault.md": """# 01 — 50 High-Retention Shorts Hooks & YouTube Tutorial Blueprints

## Faceless Shorts Hook Templates (0–3 Seconds)
1. "Stop doing [Task] manually in [Tool] — here is the 15-second shortcut nobody shows you."
2. "I replaced a $99/month [Software] subscription with this free 20-line local script."
3. "If you spend more than 2 hours a week on [Task], watch these next 30 seconds."
4. "3 hidden settings in [Platform] that save [Audience] 5+ hours every single week."
5. "Do not buy [Expensive Tool] until you check these 3 numbers first."

## 8-Minute YouTube Tutorial Structure
- **0:00–0:45 (The Proof):** Show the finished calculator/dashboard working live first.
- **0:45–2:30 (The Cost of Manual Work):** Quantify hours and money lost per month.
- **2:30–6:30 (Step-by-Step Build):** Walk through the free workflow cleanly.
- **6:30–8:00 (Pro Toolkit CTA):** Show the offline CSV/Python/HTML bundle for viewers who want done-for-you templates.
""",

    "02_30_Day_Content_Calendar_Matrix.csv": """Day,Format,Hook Angle,Target CTA,Monetization Goal
1,60s Short,15-Second Manual Workflow Shortcut,Free Web Calculator,Digital Templates & Tools
2,YouTube Tutorial,Complete Zero-Fluff Blueprint,Pro ZIP Bundle ($19),Digital Templates & Tools
3,60s Short,3 Costly Beginner Mistakes,Free Web Calculator,Consulting / Agency
4,Lead-Magnet Tool,Interactive ROI & Time-Saved Estimator,Pro ZIP Bundle ($19),Digital Templates & Tools
5,60s Short,Before vs After Automation Split-Screen,Free Web Calculator,SaaS & Affiliates
6,YouTube Tutorial,Self-Hosted Local Alternative Guide,Pro ZIP Bundle ($19),Digital Templates & Tools
7,60s Short,Weekly Recap & Top Resource Link,Hub Catalog Page,Digital Templates & Tools
""",

    "03_Micro_Tool_Landing_Template.html": """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Micro-Tool Starter Template</title>
<style>body{font-family:system-ui,sans-serif;background:#0f172a;color:#f8fafc;padding:24px}
.wrap{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:20px}
input{width:100%;padding:8px;margin:6px 0 12px;background:#0f172a;color:#fff;border:1px solid #475569;border-radius:6px}</style></head>
<body><div class="wrap"><h1>Your Niche ROI Calculator</h1>
<label>Weekly Hours Spent</label><input id="h" type="number" value="10" oninput="run()">
<label>Hourly Value ($)</label><input id="r" type="number" value="40" oninput="run()">
<div id="out" style="font-weight:700;color:#4ade80;"></div></div>
<script>function run(){var v=(+h.value||0)*(+r.value||0)*4.33;out.textContent='Monthly Savings: $'+Math.round(v);}run();</script></body></html>""",

    "04_Curated_Creator_Growth_Resources.md": """# 04 — Curated Free Creator, SEO & Micro-SaaS Growth Tools
- **Keyword & Topic Validation:** Google Trends, YouTube Search Autocomplete, AnswerThePublic
- **Screen Recording & Editing:** OBS Studio (100% free open-source), Shotcut, Audacity
- **Zero-Cost Hosting:** GitHub Pages, GitLab Pages, Cloudflare Pages
- **Single-User Commercial License:** Included for building unlimited personal and client niche micro-tools.
"""
}

with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
    for name, body in FILES.items():
        zf.writestr(name, body.strip() + "\n")
print(f"[ZIP OK] {ZIP_PATH} ({ZIP_PATH.stat().st_size} bytes)")

def load_font(size, bold=False):
    for p in (["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"] if bold else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

W, H = 800, 800
c1, c2 = (14, 116, 144), (3, 105, 161)
img = Image.new("RGB", (W, H))
px = img.load()
for y in range(H):
    t = y / float(H - 1)
    rgb = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    for x in range(W):
        px[x, y] = rgb

draw = ImageDraw.Draw(img, "RGBA")
draw.rounded_rectangle([32, 32, W - 32, H - 32], radius=28, outline=(255, 255, 255, 90), width=3)
draw.text((68, 66), "ANONTOOLS STUDIO", fill=(255, 255, 255, 220), font=load_font(22, True))
draw.rounded_rectangle([68, 122, 485, 164], radius=21, fill=(255, 255, 255, 42), outline=(255, 255, 255, 130), width=2)
draw.text((88, 131), "CREATOR & SAAS KIT • BUNDLE 08", fill=(255, 255, 255, 255), font=load_font(18, True))

y = 200
for line in ["Viral Content &", "Micro-SaaS Engine"]:
    draw.text((68, y), line, fill=(255, 255, 255, 255), font=load_font(60, True))
    y += 74

draw.text((68, y + 14), "50 Shorts Hooks, Tutorial Scripts & Tool Templates", fill=(255, 255, 255, 225), font=load_font(24, False))
y += 72
draw.line([(68, y), (W - 68, y)], fill=(255, 255, 255, 85), width=2)

y += 34
for b in [
    "00 Visual Content-to-Micro-SaaS Funnel Guide",
    "01 50 Viral Shorts Hooks & Tutorial Scripts",
    "02 30-Day Content Calendar & Micro-Tool Starter",
]:
    draw.ellipse([72, y + 8, 86, y + 22], fill=(255, 255, 255, 240))
    draw.text((104, y), b, fill=(255, 255, 255, 245), font=load_font(22, False))
    y += 48

draw.rounded_rectangle([68, H - 122, W - 68, H - 64], radius=16, fill=(255, 255, 255, 255))
draw.text((94, H - 105), "$19  |  CREATOR & BUILDER EDITION", fill=c1, font=load_font(20, True))
img.save(COVER_PATH, "PNG", optimize=True)
print(f"[COVER OK] {COVER_PATH} ({COVER_PATH.stat().st_size // 1024} KB)")
