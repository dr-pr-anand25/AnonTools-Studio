import os, sys, time, json, shutil, zipfile, tempfile, subprocess, urllib.request
import openpyxl
from playwright.sync_api import sync_playwright

ZIP_13 = r"E:\GITHUB\Earn-Money-Online\products_to_sell\Bundle_13_NPTEL_Exam_Proctor_Studio.zip"

def _make_sample_inputs(work_dir):
    xlsx_p = os.path.join(work_dir, "sample_rolls.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Roll No"])
    for r in ["22CS101", "22CS102", "22CS103", "22CS104"]:
        ws.append([r])
    wb.save(xlsx_p)

    md_p = os.path.join(work_dir, "sample_notes.md")
    md_text = """# Week 1 Scientific Computing Notes

| Package | Description |
| :--- | :--- |
| **NumPy** | Fundamental package for numerical computing with multi-dimensional arrays and vectorized math |
| **SciPy** | Scientific computing library built on NumPy providing optimization, integration, and signal processing |
| **Pandas** | Data manipulation and analysis library providing DataFrame and Series for structured tabular data |
| **Matplotlib** | Comprehensive plotting library for creating static, animated, and interactive visualizations in Python |
| **SymPy** | Symbolic mathematics library for algebraic simplification, calculus derivatives, and equation solving |
- **Broadcasting**: Arithmetic operations on arrays of different shapes by automatically expanding smaller dimensions
- **Vectorization**: Replacing explicit Python loops with compiled C array operations for orders-of-magnitude speedup
- **Contiguous Memory**: Storing homogeneous elements in adjacent RAM blocks to maximize CPU cache locality
- **Boolean Masking**: Filtering array elements cleanly using vectorized conditional truth arrays without branching
- **Eigenvalue Decomposition**: Factoring a square matrix into eigenvectors and eigenvalues to analyze linear transformations
- **Singular Value Decomposition**: Generalizing matrix factorization to rectangular matrices for dimensionality reduction
- **Fast Fourier Transform**: Computing the discrete Fourier transform in O(N log N) operations using divide-and-conquer
"""
    open(md_p, "w", encoding="utf-8").write(md_text)
    return xlsx_p, md_p

def test_bundle_13_end_to_end():
    tmp = tempfile.mkdtemp(prefix="qa_b13_")
    proc = None
    try:
        with zipfile.ZipFile(ZIP_13, "r") as zf:
            zf.extractall(tmp)
        studio_dir = None
        for r, _, fs in os.walk(tmp):
            if "exam_engine.py" in fs:
                studio_dir = r
                break
        assert studio_dir, "exam_engine.py missing from Bundle_13 ZIP!"
        sys.path.insert(0, studio_dir)
        import exam_engine as ee

        xlsx_p, md_p = _make_sample_inputs(tmp)
        import io
        buf = io.BytesIO(open(md_p, "rb").read()); buf.name = "sample_notes.md"
        sents = ee.extract_teaching_material([buf], "")
        ok, req, found, min_n, msg = ee.evaluate_material_worth(sents, 10, "Mixed (MCQ + Fill + Short)", (1.0, 2.0, 5.0))
        assert ok, f"Material worth check failed unexpectedly: {msg}"

        bank = ee.generate_questions_from_material(sents, 10, "Mixed (MCQ + Fill + Short)", (1.0, 2.0, 5.0))
        assert round(sum(q["marks"] for q in bank), 2) == 10.0, "Total marks mismatch!"
        assert len({q["q"] for q in bank}) == len(bank), "Duplicate questions detected!"

        portal_html = ee.build_nptel_student_html("QA Automated Test", "Prof. QA", 15, 0.0, bank, ["22CS101", "22CS102"], show_score=True, channel_id="qa-test-chan", entry_cutoff_mins=10)
        key_html = ee.build_master_answer_key_html("QA Automated Test", "Prof. QA", 15, bank, 10)
        assert "enterKiosk()" in portal_html and "SINGLE-ATTEMPT LOCK" in portal_html, "Security locks missing!"
        assert "Official Answer Key" in key_html, "Master Answer Key HTML invalid!"

        portal_file = os.path.join(tmp, "portal_verify.html")
        open(portal_file, "w", encoding="utf-8").write(portal_html)

        port = 8599
        proc = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "teacher_studio.py", "--server.port", str(port), "--server.headless", "true"],
            cwd=studio_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        for _ in range(30):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}", timeout=1)
                break
            except Exception:
                time.sleep(0.5)

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})

            # A. Verify Student HTML Portal E2E (Roll Dropdown -> Start -> Answer -> Submit -> Single-Attempt Lock)
            errs = []; page.on("pageerror", lambda e: errs.append(str(e))); page.goto("file:///" + portal_file.replace("\\", "/"))
            page.evaluate("localStorage.clear()"); dialogs = []; page.on("dialog", lambda d: (dialogs.append(d.message), d.accept())); page.select_option("#rSel", "22CS101")
            page.click("button:has-text('Start Proctored Exam')")
            assert page.locator("#qH").is_visible(), f"Student exam view did not open! JS errors: {errs}, Dialogs: {dialogs}"
            page.click("button:has-text('Submit Exam')")
            assert page.locator("#dBox").is_visible(), "Student result card did not appear on submit!"

            # B. Verify Teacher Streamlit Studio E2E (Upload -> Analyze -> Change Q -> All Tabs -> Zero Tracebacks)
            page.goto(f"http://127.0.0.1:{port}", wait_until="networkidle")
            body_txt = page.inner_text("body")
            assert "Traceback" not in body_txt and "Error" not in body_txt, "Startup error on Teacher Studio!"

            inputs = page.locator("input[type='file']")
            inputs.nth(0).set_input_files(xlsx_p)
            inputs.nth(1).set_input_files(md_p)
            time.sleep(1.0)
            page.click("button:has-text('Analyze Teaching Material')")
            page.wait_for_selector("text=Verified High-Worth Material", timeout=15000)
            assert any(k in page.inner_text("body") for k in ("Verified Correct Answer:", "Expected Answer:", "Model Answer:", "Change Q")), "Question review card missing!"

            # Click Change Q on Q1 and confirm zero errors
            page.locator("button:has-text('Change Q')").first.click()
            time.sleep(1.0)
            assert "Traceback" not in page.inner_text("body"), "Error after clicking Change Q!"

            # Switch across Tab 2 & Tab 3 and verify zero errors
            page.click("button:has-text('Live Viva-Voce Randomizer')")
            time.sleep(0.6)
            assert "Traceback" not in page.inner_text("body"), "Error in Tab 2!"
            page.click("button:has-text('Create Exam & Auto-Sync Excel Gradebook')")
            time.sleep(0.6)
            assert "Traceback" not in page.inner_text("body"), "Error in Tab 3!"

            browser.close()
        print("\n[PASS] ALL AUTOMATED E2E CHECKS PASSED (Engine + Student Portal + Teacher UI + All Tabs)!")
    finally:
        if proc:
            proc.terminate()
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    test_bundle_13_end_to_end()
