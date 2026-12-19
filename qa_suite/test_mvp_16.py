import os, zipfile, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MVP_16 = os.path.join(ROOT, "mvp_16_saas_churn_mrr_calculator", "index.html")
ZIP_16 = os.path.join(ROOT, "products_to_sell", "Bundle_16_SaaS_Churn_MRR_Retention_Pro_Kit.zip")

def test_mvp_16_and_bundle_end_to_end():
    assert os.path.exists(MVP_16), "mvp_16 index.html missing!"
    assert os.path.exists(ZIP_16), "Bundle_16 ZIP missing!"

    with zipfile.ZipFile(ZIP_16, "r") as zf:
        names = zf.namelist()
        assert "01_SaaS_Cohort_Batch_Analyzer.py" in names
        assert "02_Sample_SaaS_MRR_Cohorts.csv" in names

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto("file:///" + MVP_16.replace("\\", "/"))
        assert page.locator("#nrrVal").inner_text() == "101.6%"
        page.fill("#churnMrr", "3000")
        page.dispatch_event("#churnMrr", "input")
        assert page.locator("#nrrVal").inner_text() == "95.2%"
        assert not errs, f"JS errors on mvp_16: {errs}"
        browser.close()