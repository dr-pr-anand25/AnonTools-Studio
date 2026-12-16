import os, sys, zipfile, tempfile

ZIP_06 = r"E:\GITHUB\Earn-Money-Online\products_to_sell\Bundle_06_Parent_Absent_Notifier_Pro.zip"

def test_bundle_06_gender_voice_translation():
    with tempfile.TemporaryDirectory(prefix="qa_b06_") as tmp:
        with zipfile.ZipFile(ZIP_06, "r") as zf:
            zf.extractall(tmp)
        app_dir = os.path.join(tmp, "ParentAbsentNotifier")
        app_py = os.path.join(app_dir, "absentee_caller_app.py")
        assert os.path.exists(app_py), "absentee_caller_app.py missing!"
        code = open(app_py, encoding="utf-8", errors="ignore").read()
        assert "normalize_gender" in code and "build_telugu_notice" in code, "Gender-aware notice missing in Bundle_06!"
        assert "rate_val" in code and "pitch_val" in code, "Enhanced voice prosody (rate/pitch) missing in Bundle_06!"
        assert "English translation" in code, "Dual-language parent reply translation missing in Bundle_06!"
