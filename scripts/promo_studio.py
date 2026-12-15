import os, sys, json, textwrap, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

REPO_DIR = r"E:\GITHUB\Earn-Money-Online"
PROMO_DIR = os.path.join(REPO_DIR, "promo_kits")
BASE_URL = "https://" + "dr-pr-anand25" + ".github" + ".io/AnonTools-Studio"

def get_font(size):
    for fp in [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()

def wrap_draw(draw, text, x, y, font, fill, width=32, line_h=56):
    for line in textwrap.wrap(text or "", width=width)[:7]:
        draw.text((x, y), line, font=font, fill=fill)
        y += line_h
    return y

def build_promo_kit(num):
    cfg = json.load(open(os.path.join(REPO_DIR, "monetization_config.json"), encoding="utf-8-sig"))
    prods = list(cfg.get("products", {}).items())
    if num < 1 or num > len(prods):
        print(f"[ERROR] Product #{num} not found (available: 1..{len(prods)}).")
        return
    pkey, p = prods[num - 1]
    mvps = sorted([d for d in os.listdir(REPO_DIR) if d.startswith(f"mvp_{num:02d}_")])
    slug = mvps[0] if mvps else ""
    url = f"{BASE_URL}/{slug}/" if slug else f"{BASE_URL}/"

    out_dir = os.path.join(PROMO_DIR, f"mvp_{num:02d}_{pkey}")
    os.makedirs(out_dir, exist_ok=True)

    title = p.get("title", pkey)
    price = p.get("usd_price", "$19")
    problem = p.get("problem", "Save hours of manual work every week.")
    good = p.get("altGood", "Automated local workflow + ready-to-use templates.")
    zip_desc = p.get("zip", "Complete offline software & templates bundle.")
    who = p.get("who", "Creators, educators, and founders")

    # 1. Write ready-to-paste LinkedIn, YouTube Shorts & Reddit captions
    captions = f"""# Promo Captions — {title} ({price})
Live Free Calculator & Tool: {url}

---
## 1. LinkedIn Post (B2B / Educator / Founder Angle)
Most {who.lower()} still lose hours every week to this problem:
"{problem}"

So I built a free interactive estimator you can test right in your browser (no signup required):
👉 {url}

And if you want the complete offline toolkit ({zip_desc}), the full Pro Bundle is available right beside the calculator for a one-time {price} (zero subscriptions).

#Productivity #Automation #AI #OpenSource #MicroSaaS

---
## 2. YouTube Shorts / Instagram Reels Title & Description
**Title:** Stop doing this manually! ({title}) #shorts #productivity #automation
**Description:**
Test the free interactive calculator here (no login needed):
{url}

Need the full offline toolkit ({price} one-time, zero monthly fees)? Grab it directly on the page above.

---
## 3. Reddit Value-First Post (Share free calculator first, mention bundle transparently)
**Title:** I built a free browser calculator for {title.lower()} (no login/paywall)
**Body:**
Hey everyone — I kept running into the issue where {problem.lower()}

I put together a lightweight, zero-signup browser calculator so anyone can test their numbers in 10 seconds: {url}

*(Full disclosure: there's also an optional {price} offline toolkit on the side for folks who want the downloadable scripts/templates, while the web calculator itself is 100% free.)* Would love any feedback on the numbers!
"""
    open(os.path.join(out_dir, "social_captions.md"), "w", encoding="utf-8").write(captions)
    # 2. Render 5 vertical 1080x1920 slides (6s each = 30-second 9:16 MP4)
    slides_data = [
        ("STOP LOSING HOURS", problem, "#f43f5e"),
        ("FREE INTERACTIVE TOOL", title, "#38bdf8"),
        ("HOW IT SOLVES IT", good, "#34d399"),
        ("COMPLETE PRO BUNDLE", zip_desc[:180], "#fbbf24"),
        (f"TRY FREE OR UNLOCK ({price})", f"No subscriptions. One-time {price}.\n\nVisit:\ndr-pr-anand25.github.io/AnonTools-Studio", "#a78bfa"),
    ]
    f_tag, f_big, f_body = get_font(38), get_font(62), get_font(44)
    slide_paths = []
    for idx, (tag, body, accent) in enumerate(slides_data):
        img = Image.new("RGB", (1080, 1920), "#0f172a")
        d = ImageDraw.Draw(img)
        d.rectangle([60, 180, 1020, 1740], fill="#1e293b", outline=accent, width=6)
        d.text((110, 260), "ANONTOOLS STUDIO", font=f_tag, fill="#94a3b8")
        d.text((110, 340), tag, font=f_tag, fill=accent)
        y_next = wrap_draw(d, title if idx == 0 else tag, 110, 440, f_big, "#ffffff", width=22, line_h=74)
        wrap_draw(d, body, 110, max(y_next + 50, 760), f_body, "#cbd5e1", width=32, line_h=58)
        d.text((110, 1620), f"Slide {idx+1}/5  |  dr-pr-anand25.github.io/AnonTools-Studio", font=get_font(30), fill="#64748b")
        sp = os.path.join(out_dir, f"slide_{idx+1}.png")
        img.save(sp)
        slide_paths.append(sp)

    mp4_out = os.path.join(out_dir, "promo_30s_vertical.mp4")
    if shutil.which("ffmpeg"):
        cmd = [
            "ffmpeg", "-y", "-framerate", "1/6",
            "-i", os.path.join(out_dir, "slide_%d.png"),
            "-c:v", "libx264", "-r", "30", "-pix_fmt", "yuv420p", mp4_out
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            import cv2
            vw = cv2.VideoWriter(mp4_out, cv2.VideoWriter_fourcc(*"mp4v"), 1, (1080, 1920))
            for sp in slide_paths:
                frame = cv2.imread(sp)
                for _ in range(6):
                    vw.write(frame)
            vw.release()
        except Exception as e:
            print(f"[WARN] MP4 encoder skipped ({e}); 5 PNG slides saved.")

    print(f"[OK] Promo Kit #{num:02d} ready -> {out_dir}")

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 5
    build_promo_kit(n)
