import os, sys, json, re

REPO_DIR = r"E:\GITHUB\Earn-Money-Online"
PROMO_DIR = os.path.join(REPO_DIR, "promo_kits")
SECRET_FILE = os.path.join(REPO_DIR, "youtube_client_secret.json")
TOKEN_FILE = os.path.join(REPO_DIR, "youtube_token.json")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]

def get_youtube_service():
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    if not os.path.exists(SECRET_FILE):
        print(f"[SETUP NEEDED] Download your OAuth Desktop JSON from Google Cloud Console and save it as:\n  {SECRET_FILE}")
        sys.exit(1)

    creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES) if os.path.exists(TOKEN_FILE) else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(SECRET_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)

def upload_mvp_short(num, privacy="unlisted"):
    from googleapiclient.http import MediaFileUpload
    cfg = json.load(open(os.path.join(REPO_DIR, "monetization_config.json"), encoding="utf-8-sig"))
    prods = list(cfg.get("products", {}).items())
    if num < 1 or num > len(prods):
        print(f"[ERROR] Product #{num} not found.")
        return
    pkey, p = prods[num - 1]
    kit_dir = os.path.join(PROMO_DIR, f"mvp_{num:02d}_{pkey}")
    mp4_path = os.path.join(kit_dir, "promo_30s_vertical.mp4")
    if not os.path.exists(mp4_path):
        print(f"[INFO] Generating Promo Kit #{num:02d} first...")
        from promo_studio import build_promo_kit
        build_promo_kit(num)

    title_raw = p.get("title", pkey)
    yt_title = f"Stop doing this manually! ({title_raw}) #shorts"[:98]
    cap_file = os.path.join(kit_dir, "social_captions.md")
    desc = open(cap_file, encoding="utf-8").read().split("## 3. Reddit")[0] if os.path.exists(cap_file) else title_raw

    yt = get_youtube_service()
    ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"]
    print(f"[CHANNEL] Connected to YouTube Channel: {ch}")
    if "astrology" in ch.lower(): raise SystemExit("[ABORT] Connected to Astrology channel! Delete youtube_token.json and pick CSE & AIML Tips.")
    body = {
        "snippet": {
            "title": yt_title,
            "description": desc,
            "tags": ["shorts", "productivity", "automation", "ai", "microsaas"],
            "categoryId": "28"
        },
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    }
    print(f"[UPLOADING] {mp4_path} -> YouTube ({privacy})...")
    media = MediaFileUpload(mp4_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = req.execute()
    vid_id = resp.get("id")
    print(f"[OK] Uploaded! Watch/Edit in YouTube Studio: https://youtube.com{vid_id}/edit")

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 5
    priv = sys.argv[2].lower() if len(sys.argv) > 2 and sys.argv[2].lower() in ("public", "unlisted", "private") else "unlisted"
    upload_mvp_short(n, priv)
