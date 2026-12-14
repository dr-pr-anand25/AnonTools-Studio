import os, zipfile

def build_7file_bundle(out_zip, vault_dir, spec):
    os.makedirs(vault_dir, exist_ok=True)
    t = spec["display_title"]
    sub = spec["subtitle"]
    i1, d1 = spec["input1_label"], spec["input1_default"]
    i2, d2 = spec["input2_label"], spec["input2_default"]
    ml = spec["metric_label"]
    p0, p1, p2 = spec["pills"][0], spec["pills"][1], spec["pills"][2]

    offline_app = (
        "<!DOCTYPE html><html><head><meta charset='UTF-8'><title>" + t + " - Offline Pro Studio</title>"
        "<style>body{font-family:system-ui;background:#0f172a;color:#f8fafc;padding:24px}.wrap{max-width:860px;margin:auto}"
        ".card{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:20px;margin-bottom:16px}"
        "h1{color:#38bdf8;margin:0 0 6px}input{padding:8px;border-radius:6px;border:1px solid #475569;background:#0f172a;color:#fff;width:100%;box-sizing:border-box}"
        ".grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}.kpi{font-size:1.7rem;font-weight:800;color:#34d399;margin:12px 0}"
        "button{padding:9px 14px;border-radius:8px;border:none;font-weight:600;cursor:pointer;margin-right:8px;background:#38bdf8;color:#082f49}"
        "table{width:100%;border-collapse:collapse;margin-top:12px}th,td{border-bottom:1px solid #334155;padding:8px;text-align:left}</style></head>"
        "<body><div class='wrap'><div class='card'><h1>" + t + " - Offline Pro Studio</h1><p>" + sub + "</p>"
        "<div class='grid'><div><label>Scenario</label><input id='sn' value='Client A'></div>"
        "<div><label>" + i1 + "</label><input id='v1' type='number' value='" + str(d1) + "'></div>"
        "<div><label>" + i2 + "</label><input id='v2' type='number' value='" + str(d2) + "'></div></div>"
        "<div class='kpi' id='ko'>$0</div>"
        "<button onclick='saveRow()'>+ Save Scenario</button><button onclick='expCsv()'>Export CSV</button><button onclick='window.print()'>Print / PDF</button>"
        "</div><div class='card'><table><thead><tr><th>Scenario</th><th>" + i1 + "</th><th>" + i2 + "</th><th>" + ml + "</th></tr></thead><tbody id='tb'></tbody></table></div></div>"
        "<script>var k='emo_" + spec["product_key"] + "';"
        "function val(){return Math.round((parseFloat(v1.value)||0)*(parseFloat(v2.value)||0)*4.33*" + str(p1["mult"]) + ");}"
        "function upd(){ko.textContent='" + ml + ": $'+val().toLocaleString();}"
        "function rnd(){var r=JSON.parse(localStorage.getItem(k)||'[]');tb.innerHTML=r.map(x=>'<tr><td>'+x.n+'</td><td>'+x.a+'</td><td>'+x.b+'</td><td>$'+x.v.toLocaleString()+'</td></tr>').join('');}"
        "function saveRow(){var r=JSON.parse(localStorage.getItem(k)||'[]');r.push({n:sn.value,a:v1.value,b:v2.value,v:val()});localStorage.setItem(k,JSON.stringify(r));rnd();}"
        "function expCsv(){var r=JSON.parse(localStorage.getItem(k)||'[]');if(!r.length){saveRow();r=JSON.parse(localStorage.getItem(k)||'[]');}"
        "var c='Scenario,Metric1,Metric2,Result\\n'+r.map(x=>[x.n,x.a,x.b,x.v].join(',')).join('\\n');var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([c]));a.download='report.csv';a.click();}"
        "v1.oninput=upd;v2.oninput=upd;upd();rnd();</script></body></html>"
    )

    batch_py = "\n".join([
        "import csv, sys",
        "in_csv = sys.argv[1] if len(sys.argv) > 1 else '02_Sample_Bulk_Input.csv'",
        "rows = []",
        "with open(in_csv, 'r', encoding='utf-8-sig') as f:",
        "    for r in csv.DictReader(f):",
        "        a = float(r.get('Metric_1', " + str(d1) + ") or 0)",
        "        b = float(r.get('Metric_2', " + str(d2) + ") or 0)",
        "        rows.append([r.get('Item_Name', 'Item'), a, b, round(a*b*4.33*" + str(p0["mult"]) + ", 2), round(a*b*4.33*" + str(p1["mult"]) + ", 2), round(a*b*4.33*" + str(p2["mult"]) + ", 2)])",
        "with open('Batch_Audit_Results.csv', 'w', newline='', encoding='utf-8') as f:",
        "    w = csv.writer(f); w.writerow(['Item_Name', '" + i1 + "', '" + i2 + "', '" + p0["label"] + "', '" + p1["label"] + "', '" + p2["label"] + "']); w.writerows(rows)",
        "print(f'[OK] Audited {len(rows)} rows -> Batch_Audit_Results.csv')",
        "input('\\nPress Enter to exit...')"
    ])
    sample_csv = f"Item_Name,Metric_1,Metric_2\nClient_Alpha,{d1},{d2}\nClient_Beta,{round(d1*1.5,1)},{round(d2*1.2,1)}\nClient_Gamma,{round(d1*2.5,1)},{round(d2*1.4,1)}\n"
    bat_runner = "@echo off\r\npython 01_Batch_CSV_Auditor.py 02_Sample_Bulk_Input.csv\r\n"
    playbook = f"<!DOCTYPE html><html><body style='font-family:system-ui;max-width:760px;margin:40px auto'><h1>{t} - Quickstart Guide</h1><p>{sub}</p><ol><li>Open <b>00_Interactive_Offline_App.html</b> for offline modeling &amp; PDF quotes.</li><li>Run <b>Run_Batch_Auditor.bat</b> to process bulk CSV files.</li><li>Paste prompts from <b>04_10_Pro_AI_Prompts_Vault.md</b> into any LLM for deep custom analysis.</li></ol></body></html>"

    prompts_lines = [
        f"# {t} - 10 Sophisticated AI Prompts Vault",
        f"Paste any prompt below into ChatGPT, Claude, or Gemini with your {i1} and {i2} figures:\n",
        f"1. **Deep Diagnostic & Bottleneck Audit:** Act as a senior specialist in {t}. Given {i1} = [VALUE] and {i2} = [VALUE], identify the top 3 hidden cost leaks, rank by dollar impact, and give a 14-day fix plan.",
        f"2. **Three-Tier Client Proposal Generator:** Write a persuasive 1-page client proposal for {t} with {p0['label']}, {p1['label']}, and {p2['label']} tiers, anchoring ROI against the monthly baseline.",
        f"3. **Sensitivity & Worst-Case Stress Test:** Run best-case, base-case, and recession stress tests for {t} assuming a 25% drop in {i1} and 15% overhead spike. Output a markdown table with break-even thresholds.",
        f"4. **Executive Board Summary (150 Words):** Translate my {ml} projection of $[RESULT] into a crisp 150-word executive memo with 3 bullet KPIs and 1 immediate budget decision.",
        f"5. **SOP & Delegation Checklist:** Create a step-by-step SOP so a junior team member can collect {i1} and {i2} weekly, run the CSV batch audit, and flag anomalies.",
        f"6. **Python Batch Customizer:** Extend 01_Batch_CSV_Auditor.py to also flag rows where {ml} falls below $[TARGET] and export a separate urgent_actions.csv file.",
        f"7. **Objection-Handling Sales Script:** List the top 5 buyer objections when pitching solutions around {sub}, with data-backed responses using our {ml} metrics.",
        f"8. **90-Day Optimization Roadmap:** Build a week-by-week 90-day roadmap to improve {i1} by 30% and {i2} by 20%, specifying weekly milestones and leading indicators.",
        f"9. **Competitor & Pricing Benchmark Matrix:** Compare DIY spreadsheets, recurring SaaS subscriptions, and our offline workflow for {t} across setup time, annual cost, privacy, and customization.",
        f"10. **KPI Dashboard & Alert Rules:** Design a 5-metric KPI dashboard spec for tracking {t} monthly, including green/yellow/red alert thresholds for each metric."
    ]
    prompts_md = "\n".join(prompts_lines) + "\n"

    faq_lines = [
        f"# {t} - Frequently Asked Questions (FAQ)\n",
        "1. **Does 00_Interactive_Offline_App.html require internet?** No—it runs 100% locally in any browser with zero servers or subscriptions.",
        "2. **Where is my saved scenario table stored?** Inside your browser's localStorage on your machine until you clear browser data or export to CSV.",
        "3. **How do I audit hundreds of rows at once?** Paste rows into 02_Sample_Bulk_Input.csv (keeping header Item_Name,Metric_1,Metric_2) and double-click Run_Batch_Auditor.bat.",
        "4. **Why does the Python window say 'Press Enter to exit...'?** So Windows File Explorer keeps the console open until you finish reading the output.",
        "5. **Can I use this toolkit for paying clients?** Yes—your purchase includes a commercial-use license for unlimited client projects and internal workflows.",
        "6. **Which LLMs work with 04_10_Pro_AI_Prompts_Vault.md?** ChatGPT (GPT-4o/o3), Claude (Sonnet/Opus), Google Gemini, and local Ollama models.",
        "7. **How do I export a PDF quote for a client?** Open 00_Interactive_Offline_App.html, click Print / PDF, and select Save as PDF.",
        "8. **What Python version is required for 01_Batch_CSV_Auditor.py?** Python 3.8+ using only built-in standard libraries (csv, sys)—zero pip packages needed.",
        "9. **Can I customize the tier multipliers?** Yes—edit the multipliers directly inside 01_Batch_CSV_Auditor.py or 00_Interactive_Offline_App.html.",
        "10. **Are there any recurring monthly fees?** None. You pay once and own all 7 files permanently."
    ]
    faq_md = "\n".join(faq_lines) + "\n"

    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("00_Interactive_Offline_App.html", offline_app)
        zf.writestr("01_Batch_CSV_Auditor.py", batch_py)
        zf.writestr("02_Sample_Bulk_Input.csv", sample_csv)
        zf.writestr("Run_Batch_Auditor.bat", bat_runner)
        zf.writestr("03_Visual_SOP_and_Playbook.html", playbook)
        zf.writestr("04_10_Pro_AI_Prompts_Vault.md", prompts_md)
        zf.writestr("05_Product_FAQ_and_Troubleshooting.md", faq_md)
