from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("products_to_sell")

COVERS = [
    {
        "filename": "cover_04_yt_archiver.png",
        "c1": (127, 29, 29),
        "c2": (185, 28, 28),
        "badge": "CHROME EXTENSION • BUNDLE 04",
        "title": ["YT Markdown", "Archiver Pro"],
        "subtitle": "1-Click Local Transcript & Note Exporter",
        "bullets": [
            "Zero-cloud privacy & offline Markdown vault",
            "Auto-formatted timestamps, chapters & metadata",
            "Obsidian, Notion & Local LLM ready templates",
        ],
        "price": "$19  |  ONE-TIME LICENSE",
    },
    {
        "filename": "cover_05_syllabus_factory.png",
        "c1": (17, 94, 89),
        "c2": (13, 148, 136),
        "badge": "EDTECH GENERATOR • BUNDLE 05",
        "title": ["Syllabus-to-Tutor", "& Quiz Factory"],
        "subtitle": "Turn Any Course Syllabus into Interactive Sites",
        "bullets": [
            "Unit-wise tutorials & code walkthrough builder",
            "Auto-generated self-test MCQ & exam banks",
            "Static HTML export — zero hosting cost",
        ],
        "price": "$39  |  EDUCATOR & CREATOR KIT",
    },
    {
        "filename": "cover_06_parent_notifier.png",
        "c1": (30, 27, 75),
        "c2": (55, 48, 163),
        "badge": "INSTITUTIONAL EDITION • BUNDLE 06",
        "title": ["Parent Absentee", "Notifier Pro"],
        "subtitle": "10-Language Neural Voice & ADB Auto-Dialer",
        "bullets": [
            "Telugu, Hindi, Tamil, Kannada & 6 more voices",
            "Editable spoken templates + bundled ADB tools",
            "Offline desktop app with visual setup manual",
        ],
        "price": "$79  |  CAMPUS & SCHOOL LICENSE",
    },
    {
        "filename": "cover_07_daily_briefing.png",
        "c1": (120, 53, 15),
        "c2": (180, 83, 9),
        "badge": "AI AUTOMATION • BUNDLE 07",
        "title": ["AI Executive Daily", "Briefing Engine"],
        "subtitle": "Multi-Niche RSS + Local Ollama Summarizer",
        "bullets": [
            "Full-article scraping + 2-bullet AI synthesis",
            "Local Ollama & OpenAI API dual-engine support",
            "Multi-Gmail IMAP sync & daily digest delivery",
        ],
        "price": "$29  |  FULL PYTHON SOURCE KIT",
    },
]

def load_font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def make_gradient(w, h, c1, c2):
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / float(h - 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    return img

def render_cover(spec):
    W, H = 800, 800
    img = make_gradient(W, H, spec["c1"], spec["c2"])
    draw = ImageDraw.Draw(img, "RGBA")

    # Outer crisp frame
    draw.rounded_rectangle([32, 32, W - 32, H - 32], radius=28, outline=(255, 255, 255, 90), width=3)

    f_brand = load_font(22, bold=True)
    f_badge = load_font(18, bold=True)
    f_title = load_font(62, bold=True)
    f_sub = load_font(25, bold=False)
    f_bul = load_font(22, bold=False)
    f_foot = load_font(20, bold=True)

    # Brand header
    draw.text((68, 66), "ANONTOOLS STUDIO", fill=(255, 255, 255, 220), font=f_brand)

    # Category pill badge
    draw.rounded_rectangle([68, 122, 470, 164], radius=21, fill=(255, 255, 255, 42), outline=(255, 255, 255, 130), width=2)
    draw.text((88, 131), spec["badge"], fill=(255, 255, 255, 255), font=f_badge)

    # Main title
    y = 200
    for line in spec["title"]:
        draw.text((68, y), line, fill=(255, 255, 255, 255), font=f_title)
        y += 74

    # Subtitle
    y += 14
    draw.text((68, y), spec["subtitle"], fill=(255, 255, 255, 225), font=f_sub)

    # Divider
    y += 58
    draw.line([(68, y), (W - 68, y)], fill=(255, 255, 255, 85), width=2)

    # Feature bullets
    y += 34
    for b in spec["bullets"]:
        draw.ellipse([72, y + 8, 86, y + 22], fill=(255, 255, 255, 240))
        draw.text((104, y), b, fill=(255, 255, 255, 245), font=f_bul)
        y += 48

    # Bottom price / deliverable pill
    draw.rounded_rectangle([68, H - 122, W - 68, H - 64], radius=16, fill=(255, 255, 255, 255))
    draw.text((94, H - 105), spec["price"], fill=spec["c1"], font=f_foot)

    out = OUT_DIR / spec["filename"]
    img.save(out, "PNG", optimize=True)
    print(f"[COVER OK] {out} ({out.stat().st_size // 1024} KB)")

if __name__ == "__main__":
    for c in COVERS:
        render_cover(c)
