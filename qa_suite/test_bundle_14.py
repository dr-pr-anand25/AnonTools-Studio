import io, os, sys, time, zipfile, tempfile, subprocess, urllib.request
from pptx import Presentation
from playwright.sync_api import sync_playwright

ZIP_14 = r"E:\GITHUB\Earn-Money-Online\products_to_sell\Bundle_14_Syllabus_Reveal_PPTX_Studio.zip"

def test_bundle_14_end_to_end():
    with tempfile.TemporaryDirectory(prefix="qa_b14_") as tmp:
        with zipfile.ZipFile(ZIP_14, "r") as zf:
            zf.extractall(tmp)
        studio_dir = os.path.join(tmp, "Syllabus-Reveal-PPTX-Studio")
        sys.path.insert(0, studio_dir)
        import pptx_engine as pe

        sample_md = os.path.join(studio_dir, "Sample_Syllabus.md")
        raw_txt = open(sample_md, encoding="utf-8").read()
        units = pe.parse_units_from_syllabus(raw_txt)
        assert len(units) == 5, f"Expected 5 units, found {len(units)}"

        for u in units:
            mcqs = pe.generate_unit_mcqs(u, 15, units)
            assert len(mcqs) == 15
            fname, ppt_bytes = pe.build_unit_pptx_bytes(u, mcqs)
            assert fname.startswith(f"Unit_{u['num']}_") and fname.endswith(".pptx")
            prs = Presentation(io.BytesIO(ppt_bytes))
            assert round(prs.slide_width.inches, 3) == 13.333 and round(prs.slide_height.inches, 3) == 7.5
            assert len(prs.slides) == 31, f"Expected 31 slides (1 title + 15*2), got {len(prs.slides)}"
            # Slide A (index 1) must NOT reveal Answer/Explanation; Slide B (index 2) MUST reveal both
            s_a_txt = "\n".join(sh.text for sh in prs.slides[1].shapes if sh.has_text_frame)
            s_b_txt = "\n".join(sh.text for sh in prs.slides[2].shapes if sh.has_text_frame)
            assert "Explanation:" not in s_a_txt, "Slide A leaked explanation!"
            assert "Answer:" in s_b_txt and "Explanation:" in s_b_txt, "Slide B missing Answer/Explanation box!"

        port = 8598
        proc = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "ppt_studio.py", "--server.port", str(port), "--server.headless", "true"],
            cwd=studio_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        try:
            for _ in range(30):
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{port}", timeout=1)
                    break
                except Exception:
                    time.sleep(0.5)
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(viewport={"width": 1440, "height": 900})
                page.goto(f"http://127.0.0.1:{port}", wait_until="networkidle")
                page.locator("input[type='file']").set_input_files(sample_md)
                time.sleep(1.0)
                page.click("button:has-text('Analyze Syllabus')")
                page.wait_for_selector("text=Generated 5 Interactive Unit Revision PowerPoint Decks", timeout=15000)
                assert "Traceback" not in page.inner_text("body")
                browser.close()
        finally:
            proc.terminate()
