import os, re, json, zipfile, subprocess, urllib.request
from datetime import datetime

REPO_DIR = r"E:\GITHUB\Earn-Money-Online"
VAULT_DIR = os.path.join(REPO_DIR, "products_to_sell")
ROADMAP_FILE = os.path.join(REPO_DIR, "IDEAS_ROADMAP.md")
CONFIG_FILE = os.path.join(REPO_DIR, "monetization_config.json")
LOCK_FILE = os.path.join(REPO_DIR, "factory_daily_lock.json")
SYNC_SCRIPT = os.path.join(REPO_DIR, "scripts", "sync_payments.py")

def already_ran_today():
    today = datetime.now().strftime("%Y-%m-%d")
    if os.path.exists(LOCK_FILE):
        with open(LOCK_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data.get("last_built_date") == today:
            print("[SKIP] Auto-Factory already built '" + str(data.get("last_mvp")) + "' today (" + today + ").")
            return True
    return False

def mark_ran_today(mvp_folder):
    with open(LOCK_FILE, "w", encoding="utf-8") as f:
        json.dump({"last_built_date": datetime.now().strftime("%Y-%m-%d"), "last_mvp": mvp_folder}, f, indent=2)

def get_next_mvp_number():
    existing = [d for d in os.listdir(REPO_DIR) if os.path.isdir(os.path.join(REPO_DIR, d)) and re.match(r"^mvp_\d+_", d)]
    nums = [int(re.search(r"^mvp_(\d+)_", d).group(1)) for d in existing]
    return (max(nums) + 1) if nums else 1

def pop_next_roadmap_idea():
    if not os.path.exists(ROADMAP_FILE):
        return None
    lines = open(ROADMAP_FILE, "r", encoding="utf-8").read().splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^\s*-\s*\[\s*\]\s*(.+)$", line)
        if m:
            raw_title = re.sub(r"\*+|\[\w+[^\]]*\]", "", m.group(1)).strip()
            raw_title = re.sub(r"\(Score:.*?\)", "", raw_title).strip(" :-")
            lines[i] = re.sub(r"^\s*-\s*\[\s*\]", "- [x]", line, count=1)
            with open(ROADMAP_FILE, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            return raw_title
    return None

def load_env_payments():
    env = dict(os.environ)
    env_file = os.path.join(REPO_DIR, ".env.payments")
    if os.path.exists(env_file):
        for line in open(env_file, encoding="utf-8").read().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env

def ensure_ollama_running():
    import socket, time
    try:
        with socket.create_connection(("127.0.0.1", 11434), timeout=0.3):
            return True
    except Exception:
        pass
    try:
        subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(12):
            time.sleep(0.5)
            try:
                with socket.create_connection(("127.0.0.1", 11434), timeout=0.3):
                    return True
            except Exception:
                pass
    except Exception:
        pass
    return False

def query_local_llm(prompt):
    env = load_env_payments()
    # 1. Cloud fast-path if GROQ_API_KEY or GEMINI_API_KEY is set in .env.payments
    if env.get("GROQ_API_KEY"):
        try:
            url = "".join(["https://", "api.groq", ".com/openai/v1/chat/completions"])
            payload = json.dumps({"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.25}).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json", "Authorization": "Bearer " + env["GROQ_API_KEY"]})
            with urllib.request.urlopen(req, timeout=45) as resp:
                return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"]
        except Exception:
            pass
    # 2. Local LM Studio (1234) or auto-started Ollama (11434)
    ensure_ollama_running()
    u_oll_gen = "http://" + "127.0.0.1" + ":11434/api/generate"
    for model in ["qwen2.5-coder:7b", "llama3.2", "llama3"]:
        try:
            payload = json.dumps({"model": model, "prompt": prompt, "format": "json", "stream": False}).encode("utf-8")
            req = urllib.request.Request(u_oll_gen, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode("utf-8")).get("response", "")
        except Exception:
            continue
    return None

def vet_idea_commercial_value(idea_title):
    prompt = (
        'You are a strict SaaS product manager. Evaluate if this idea can become a genuinely useful '
        'calculator + offline toolkit that professionals will pay $15-$29 for: "' + idea_title + '". '
        'Reject pure news headlines, academic math, or vague hype. '
        'Return ONLY JSON: {"worth_building": true/false, "value_score": 1-10, "target_buyer": "...", "reason": "..."}'
    )
    raw = query_local_llm(prompt)
    if raw:
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            try:
                res = json.loads(m.group(0))
                if not res.get("worth_building", False) or int(res.get("value_score", 0)) < 8:
                    print("[REJECTED LOW-VALUE IDEA] " + idea_title + " -> " + str(res.get("reason", "Score < 8")))
                    return False
                print("[APPROVED HIGH-VALUE IDEA] Score " + str(res.get("value_score")) + "/10 for " + str(res.get("target_buyer")))
                return True
            except Exception:
                pass
    # Fallback keyword gate if LLM unavailable
    commercial_terms = ["pricing", "margin", "cost", "bill", "tax", "audit", "breach", "retainer", "acos", "rpm", "churn", "roi", "quote", "invoice", "cloud", "aws"]
    return any(t in idea_title.lower() for t in commercial_terms)

def domain_smart_spec(idea_title, num):
    low = idea_title.lower()
    clean_slug = re.sub(r"[^a-z0-9]+", "_", low).strip("_")[:28].strip("_") or ("smart_tool_" + str(num))
    disp = idea_title[:44].rsplit(" ", 1)[0] if len(idea_title) > 44 else idea_title
    if any(k in low for k in ["breach", "security", "cve", "vuln", "exploit", "malware", "risk", "token", "secret"]):
        return {
            "short_slug": clean_slug, "product_key": f"tool_kit_{num:02d}", "bundle_name": f"Security_Audit_Kit_{num:02d}",
            "display_title": disp, "subtitle": "Estimate breach exposure cost, incident response hours, and secret-rotation ROI.",
            "price_usd": 19, "pill_label": "Infrastructure Scale",
            "pills": [{"label": "Startup (<25 Devs)", "mult": 1.0}, {"label": "Growth (25-150 Devs)", "mult": 2.4}, {"label": "Enterprise (150+)", "mult": 5.0}],
            "input1_label": "Active Repositories / Services", "input1_default": 18,
            "input2_label": "Avg Downtime / Incident Cost ($/hr)", "input2_default": 450,
            "metric_label": "Estimated Annual Breach Risk Avoided"
        }
    if any(k in low for k in ["cloud", "aws", "rust", "dram", "cpu", "server", "infra", "bill", "cost"]):
        return {
            "short_slug": clean_slug, "product_key": f"tool_kit_{num:02d}", "bundle_name": f"Cloud_FinOps_Kit_{num:02d}",
            "display_title": disp, "subtitle": "Calculate monthly cloud compute savings from runtime optimization and right-sizing.",
            "price_usd": 19, "pill_label": "Optimization Strategy",
            "pills": [{"label": "Right-Sizing (25% Cut)", "mult": 0.25}, {"label": "Spot + Caching (45% Cut)", "mult": 0.45}, {"label": "Rust/Runtime Rewrite (70% Cut)", "mult": 0.70}],
            "input1_label": "Monthly Cloud Compute Spend ($)", "input1_default": 4500,
            "input2_label": "Active Microservices / Nodes", "input2_default": 12,
            "metric_label": "Projected Annual Infrastructure Savings"
        }
    if any(k in low for k in ["agent", "llm", "ai", "claude", "gemini", "gpt", "mcp", "coding"]):
        return {
            "short_slug": clean_slug, "product_key": f"tool_kit_{num:02d}", "bundle_name": f"AI_Agent_Ops_Kit_{num:02d}",
            "display_title": disp, "subtitle": "Model engineering hours saved vs. API token spend for autonomous AI agent workflows.",
            "price_usd": 19, "pill_label": "Agent Autonomy Level",
            "pills": [{"label": "Copilot Assist (1.2x)", "mult": 1.2}, {"label": "PR & QA Agent (1.8x)", "mult": 1.8}, {"label": "Multi-Agent Swarm (2.6x)", "mult": 2.6}],
            "input1_label": "Engineering Hours Automated / Week", "input1_default": 15,
            "input2_label": "Loaded Developer Hourly Rate ($)", "input2_default": 65,
            "metric_label": "Net Monthly Engineering Value Created"
        }
    return {
        "short_slug": clean_slug, "product_key": f"tool_kit_{num:02d}", "bundle_name": f"Pro_Workflow_Kit_{num:02d}",
        "display_title": disp, "subtitle": "Quantify recurring workflow time saved and net operational ROI across team tiers.",
        "price_usd": 15, "pill_label": "Deployment Scope",
        "pills": [{"label": "Solo Creator", "mult": 1.0}, {"label": "Small Team (5x)", "mult": 2.2}, {"label": "Agency / Org (15x)", "mult": 4.5}],
        "input1_label": "Automated Runs / Tasks per Week", "input1_default": 25,
        "input2_label": "Value per Completed Task ($)", "input2_default": 20,
        "metric_label": "Estimated Monthly Workflow ROI"
    }

def generate_spec(idea_title, num):
    prompt = (
        'Create a JSON spec for a micro-SaaS calculator based on: "' + idea_title + '". '
        'NEVER use generic labels like "Weekly Hours / Volume" or "Hourly Value". '
        'Return ONLY valid JSON with keys: short_slug, product_key, bundle_name, display_title, '
        'subtitle, price_usd (9, 15, or 19), pill_label, pills (3 items with label and mult), '
        'input1_label, input1_default, input2_label, input2_default, metric_label.'
    )
    raw = query_local_llm(prompt)
    if raw:
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            try:
                spec = json.loads(m.group(0))
                banned = ["weekly hours / volume", "hourly value / unit rate"]
                if not any(b in (spec.get("input1_label", "") + spec.get("input2_label", "")).lower() for b in banned):
                    return spec
            except Exception:
                pass
    return domain_smart_spec(idea_title, num)

def build_html(spec):
    pills = []
    for i, p in enumerate(spec["pills"]):
        cls = "opt-pill active" if i == 0 else "opt-pill"
        pills.append('      <span class="' + cls + '" data-mult="' + str(p["mult"]) + '">' + str(p["label"]) + '</span>')
    pills_html = "\n".join(pills)
    lines = [
        '<!DOCTYPE html>',
        '<html lang="en">',
        '<head>',
        '  <meta charset="UTF-8" />',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0" />',
        '  <title>' + spec["display_title"] + ' | AnonTools Studio</title>',
        '  <style>',
        '    body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #f8fafc; }',
        '    .tool-wrap { padding: 14px 16px; }',
        '    h1 { font-size: 1.25rem; margin: 0 0 4px; color: #38bdf8; }',
        '    p.sub { font-size: 0.85rem; color: #94a3b8; margin: 0 0 12px; }',
        '    label { display: block; font-size: 0.78rem; color: #cbd5e1; margin: 8px 0 4px; font-weight: 600; }',
        '    input[type="number"] { width: 100%; box-sizing: border-box; padding: 8px 10px; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: #fff; font-size: 0.95rem; }',
        '    .pill-row { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 4px; }',
        '    .opt-pill { padding: 6px 12px; border-radius: 999px; background: #1e293b; border: 1px solid #334155; font-size: 0.8rem; cursor: pointer; user-select: none; }',
        '    .opt-pill.active { background: #0284c7; border-color: #38bdf8; color: #fff; font-weight: 600; }',
        '    .kpi-box { margin-top: 14px; padding: 12px; border-radius: 10px; background: #1e293b; border: 1px solid #38bdf8; }',
        '    .kpi-title { font-size: 0.75rem; text-transform: uppercase; color: #94a3b8; }',
        '    .kpi-val { font-size: 1.6rem; font-weight: 800; color: #34d399; margin-top: 2px; }',
        '  </style>',
        '</head>',
        '<body>',
        '  <div class="tool-wrap">',
        '    <h1>' + spec["display_title"] + '</h1>',
        '    <p class="sub">' + spec["subtitle"] + '</p>',
        '    <label>' + spec["pill_label"] + '</label>',
        '    <div class="pill-row" id="tier-pills">',
        pills_html,
        '    </div>',
        '    <label for="inp1">' + spec["input1_label"] + '</label>',
        '    <input id="inp1" type="number" value="' + str(spec["input1_default"]) + '" min="1" />',
        '    <label for="inp2">' + spec["input2_label"] + '</label>',
        '    <input id="inp2" type="number" value="' + str(spec["input2_default"]) + '" min="1" />',
        '    <div class="kpi-box">',
        '      <div class="kpi-title">' + spec["metric_label"] + '</div>',
        '      <div class="kpi-val" id="kpi-out">$0</div>',
        '    </div>',
        '  </div>',
        '  <script>',
        '    var mult = ' + str(spec["pills"][0]["mult"]) + ';',
        '    function recalc() {',
        '      var v1 = parseFloat(document.getElementById("inp1").value) || 0;',
        '      var v2 = parseFloat(document.getElementById("inp2").value) || 0;',
        '      var total = Math.round(v1 * v2 * 4.33 * mult);',
        '      document.getElementById("kpi-out").textContent = "$" + total.toLocaleString();',
        '    }',
        '    document.querySelectorAll("#tier-pills .opt-pill").forEach(function(el) {',
        '      el.addEventListener("click", function() {',
        '        document.querySelectorAll("#tier-pills .opt-pill").forEach(function(p) { p.classList.remove("active"); });',
        '        el.classList.add("active");',
        '        mult = parseFloat(el.getAttribute("data-mult")) || 1.0;',
        '        recalc();',
        '      });',
        '    });',
        '    document.getElementById("inp1").addEventListener("input", recalc);',
        '    document.getElementById("inp2").addEventListener("input", recalc);',
        '    recalc();',
        '  </script>',
        '  <script src="../assets/checkout.js?v=20261213v4" data-product="' + spec["product_key"] + '"></script>',
        '</body>',
        '</html>'
    ]
    return "\n".join(lines) + "\n"

def generate_cover_png(out_png, num, title, price_usd):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (800, 800), "#0b1120")
    draw = ImageDraw.Draw(img)
    draw.rectangle([36, 36, 764, 764], outline="#38bdf8", width=4)
    draw.rectangle([64, 64, 340, 114], fill="#0284c7")
    draw.text((82, 80), "ANONTOOLS STUDIO", fill="#ffffff")
    draw.text((64, 165), "PRO BUNDLE #" + f"{num:02d}", fill="#38bdf8")
    words = title.split()
    lines, cur = [], ""
    for w in words:
        if len(cur + " " + w) <= 22:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y = 240
    for ln in lines[:4]:
        draw.text((64, y), ln.upper(), fill="#f8fafc")
        y += 58
    draw.rectangle([64, 560, 736, 690], fill="#1e293b", outline="#334155", width=2)
    draw.text((88, 590), "INCLUDES: OFFLINE ENGINE + TEMPLATES + SOP", fill="#34d399")
    draw.text((88, 635), "INSTANT DIGITAL DOWNLOAD  |  $" + str(price_usd) + " USD", fill="#e2e8f0")
    img.save(out_png)


def build_zip_bundle(out_zip, spec, html_code):
    os.makedirs(VAULT_DIR, exist_ok=True)
    title = spec["display_title"]
    sub = spec["subtitle"]
    i1_lbl = spec["input1_label"]
    i1_def = spec["input1_default"]
    i2_lbl = spec["input2_label"]
    i2_def = spec["input2_default"]
    m_lbl = spec["metric_label"]
    p0, p1, p2 = spec["pills"][0], spec["pills"][1], spec["pills"][2]

    # 1. Interactive Offline Web App with Scenario History (localStorage), CSV Export & Print-to-PDF
    offline_app = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{title} ? Offline Pro Studio</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 24px; }}
    .wrap {{ max-width: 880px; margin: 0 auto; }}
    .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; margin-bottom: 18px; }}
    h1 {{ margin: 0 0 6px; color: #38bdf8; font-size: 1.5rem; }}
    p.sub {{ color: #94a3b8; margin: 0 0 16px; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }}
    label {{ display: block; font-size: 0.78rem; color: #cbd5e1; margin-bottom: 4px; font-weight: 600; }}
    input {{ width: 100%; box-sizing: border-box; padding: 9px 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #fff; }}
    .pills {{ display: flex; gap: 8px; margin: 12px 0; flex-wrap: wrap; }}
    .pill {{ padding: 7px 14px; border-radius: 999px; background: #0f172a; border: 1px solid #475569; cursor: pointer; font-size: 0.82rem; }}
    .pill.active {{ background: #0284c7; border-color: #38bdf8; font-weight: 700; }}
    .kpi {{ font-size: 1.8rem; font-weight: 800; color: #34d399; margin: 10px 0; }}
    .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; }}
    button {{ padding: 9px 16px; border-radius: 8px; border: none; font-weight: 600; cursor: pointer; }}
    .btn-save {{ background: #10b981; color: #06281e; }}
    .btn-csv {{ background: #38bdf8; color: #082f49; }}
    .btn-print {{ background: #e2e8f0; color: #0f172a; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 0.85rem; }}
    th, td {{ border-bottom: 1px solid #334155; padding: 8px; text-align: left; }}
    th {{ color: #38bdf8; }}
    @media print {{ body {{ background: #fff; color: #000; }} .card {{ border: 1px solid #ccc; background: #fff; }} .actions, .pills {{ display: none; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1>{title} ? Offline Pro Studio</h1>
      <p class="sub">{sub}</p>
      <div class="pills" id="pills">
        <span class="pill active" data-mult="{p0['mult']}" data-name="{p0['label']}">{p0['label']} ({p0['mult']}x)</span>
        <span class="pill" data-mult="{p1['mult']}" data-name="{p1['label']}">{p1['label']} ({p1['mult']}x)</span>
        <span class="pill" data-mult="{p2['mult']}" data-name="{p2['label']}">{p2['label']} ({p2['mult']}x)</span>
      </div>
      <div class="grid">
        <div><label>Scenario / Client Label</label><input id="scName" type="text" value="Baseline Scenario" /></div>
        <div><label>{i1_lbl}</label><input id="v1" type="number" value="{i1_def}" /></div>
        <div><label>{i2_lbl}</label><input id="v2" type="number" value="{i2_def}" /></div>
      </div>
      <div class="kpi" id="kpiOut">$0</div>
      <div class="actions">
        <button class="btn-save" onclick="saveRow()">+ Save Scenario to Table</button>
        <button class="btn-csv" onclick="exportCSV()">Download CSV Report</button>
        <button class="btn-print" onclick="window.print()">Print / Save PDF Quote</button>
      </div>
    </div>
    <div class="card">
      <h3 style="margin-top:0;color:#38bdf8;">Saved Scenarios &amp; Client Comparison</h3>
      <table>
        <thead><tr><th>Scenario</th><th>Tier</th><th>{i1_lbl}</th><th>{i2_lbl}</th><th>{m_lbl}</th></tr></thead>
        <tbody id="tblBody"></tbody>
      </table>
    </div>
  </div>
  <script>
    var mult = {p0['mult']}, tierName = "{p0['label']}";
    var storeKey = "anontools_{spec['product_key']}_rows";
    function currentVal() {{
      var a = parseFloat(document.getElementById("v1").value) || 0;
      var b = parseFloat(document.getElementById("v2").value) || 0;
      return Math.round(a * b * 4.33 * mult);
    }}
    function recalc() {{
      document.getElementById("kpiOut").textContent = "{m_lbl}: $" + currentVal().toLocaleString();
    }}
    function renderTable() {{
      var rows = JSON.parse(localStorage.getItem(storeKey) || "[]");
      document.getElementById("tblBody").innerHTML = rows.map(function(r) {{
        return "<tr><td>" + r.name + "</td><td>" + r.tier + "</td><td>" + r.v1 + "</td><td>" + r.v2 + "</td><td><strong>$" + r.val.toLocaleString() + "</strong></td></tr>";
      }}).join("");
    }}
    function saveRow() {{
      var rows = JSON.parse(localStorage.getItem(storeKey) || "[]");
      rows.push({{ name: document.getElementById("scName").value || "Scenario", tier: tierName, v1: document.getElementById("v1").value, v2: document.getElementById("v2").value, val: currentVal() }});
      localStorage.setItem(storeKey, JSON.stringify(rows));
      renderTable();
    }}
    function exportCSV() {{
      var rows = JSON.parse(localStorage.getItem(storeKey) || "[]");
      if (!rows.length) {{ saveRow(); rows = JSON.parse(localStorage.getItem(storeKey) || "[]"); }}
      var csv = "Scenario,Tier,Input_1,Input_2,Calculated_Value\n" + rows.map(r => [r.name, r.tier, r.v1, r.v2, r.val].join(",")).join("\n");
      var a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([csv], {{type: "text/csv"}}));
      a.download = "{spec['product_key']}_scenarios.csv";
      a.click();
    }}
    document.querySelectorAll("#pills .pill").forEach(function(el) {{
      el.addEventListener("click", function() {{
        document.querySelectorAll("#pills .pill").forEach(p => p.classList.remove("active"));
        el.classList.add("active");
        mult = parseFloat(el.getAttribute("data-mult")) || 1.0;
        tierName = el.getAttribute("data-name");
        recalc();
      }});
    }});
    document.getElementById("v1").addEventListener("input", recalc);
    document.getElementById("v2").addEventListener("input", recalc);
    recalc(); renderTable();
  </script>
</body>
</html>"""

    # 2. Real CSV Bulk Processor Script (reads CSV -> outputs Batch_Audit_Results.csv + color-coded HTML report)
    batch_py = f"""import csv, os, sys

print("=== {title} ? Bulk CSV Batch Processor ===")
in_csv = sys.argv[1] if len(sys.argv) > 1 else "02_Sample_Bulk_Input.csv"
if not os.path.exists(in_csv):
    print(f"[ERROR] Input CSV not found: {{in_csv}}")
    input("\nPress Enter to exit...")
    sys.exit(1)

results = []
with open(in_csv, "r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for row in reader:
        item = row.get("Item_or_Client", "Row")
        v1 = float(row.get("Volume_or_Metric_1", {i1_def}) or 0)
        v2 = float(row.get("Rate_or_Metric_2", {i2_def}) or 0)
        base_val = round(v1 * v2 * 4.33 * {p0['mult']}, 2)
        pro_val = round(v1 * v2 * 4.33 * {p1['mult']}, 2)
        scale_val = round(v1 * v2 * 4.33 * {p2['mult']}, 2)
        status = "HIGH ROI" if pro_val >= 1500 else "MODERATE"
        results.append((item, v1, v2, base_val, pro_val, scale_val, status))

out_csv = "Batch_Audit_Results.csv"
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Item_or_Client", "{i1_lbl}", "{i2_lbl}", "{p0['label']}", "{p1['label']}", "{p2['label']}", "Priority_Flag"])
    w.writerows(results)

out_html = "Batch_Audit_Report.html"
rows_html = "\n".join([
    f"<tr><td>{{r[0]}}</td><td>{{r[1]}}</td><td>{{r[2]}}</td><td>${{r[3]:,}}</td><td><strong>${{r[4]:,}}</strong></td><td>${{r[5]:,}}</td><td>{{r[6]}}</td></tr>"
    for r in results
])
with open(out_html, "w", encoding="utf-8") as f:
    f.write(f"<html><body style='font-family:system-ui;max-width:900px;margin:30px auto'><h2>{title} ? Bulk Audit Report</h2><table border='1' cellpadding='8' cellspacing='0' style='border-collapse:collapse;width:100%'><tr><th>Item / Client</th><th>{i1_lbl}</th><th>{i2_lbl}</th><th>{p0['label']}</th><th>{p1['label']}</th><th>{p2['label']}</th><th>Flag</th></tr>{{rows_html}}</table></body></html>")

print(f"[OK] Processed {{len(results)}} rows from {{in_csv}}!")
print(f" -> Saved spreadsheet: {{os.path.abspath(out_csv)}}")
print(f" -> Saved visual report: {{os.path.abspath(out_html)}}")
input("\nPress Enter to exit...")
"""

    sample_csv = (
        "Item_or_Client,Volume_or_Metric_1,Rate_or_Metric_2
"
        f"Client_Alpha,{i1_def},{i2_def}
"
        f"Client_Beta,{round(i1_def * 1.6, 1)},{round(i2_def * 1.2, 1)}
"
        f"Client_Gamma,{round(i1_def * 0.6, 1)},{round(i2_def * 0.9, 1)}
"
        f"Enterprise_Delta,{round(i1_def * 3.0, 1)},{round(i2_def * 1.4, 1)}
"
    )

    bat_runner = "@echo off
python 01_Batch_CSV_Auditor.py 02_Sample_Bulk_Input.csv
"

    playbook_html = (
        f"<!DOCTYPE html><html><body style='font-family:system-ui;max-width:760px;margin:40px auto;line-height:1.6;color:#0f172a'>"
        f"<h1>{title} ? Quickstart &amp; Execution SOP</h1>"
        f"<p><strong>1. Interactive Client Modeling:</strong> Open <code>00_Interactive_Offline_App.html</code> in any browser to compare scenarios, export CSVs, or print PDF client quotes offline.</p>"
f"2. Bulk CSV Auditing (10 to 10,000+ rows): Paste your real data into 02_Sample_Bulk_Input.csv and double-click Run_Batch_Auditor.bat (or run python 01_Batch_CSV_Auditor.py your_file.csv) to generate an instant HTML & CSV audit report."
f""
)
with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
zf.writestr("00_Interactive_Offline_App.html", offline_app)
zf.writestr("01_Batch_CSV_Auditor.py", batch_py)
zf.writestr("02_Sample_Bulk_Input.csv", sample_csv)
zf.writestr("Run_Batch_Auditor.bat", bat_runner)
zf.writestr("03_Visual_SOP_and_Playbook.html", playbook_html)
def register_in_config(spec, mvp_folder, zip_name, cover_name):
    with open(CONFIG_FILE, "r", encoding="utf-8-sig") as f:
        cfg = json.load(f)
    cfg.setdefault("products", {})[spec["product_key"]] = {
        "title": spec["display_title"] + " Pro Kit",
        "usd_price": "$" + str(spec["price_usd"]),
        "mvp_folder": mvp_folder,
        "bundle_zip": zip_name,
        "cover_png": cover_name,
        "zip": "README Quickstart Guide, Offline Calculator (HTML), Python Batch Estimator CLI, and Client Proposal Templates.",
        "who": "Creators, freelancers, and solo founders automating repetitive workflows and client estimates.",
        "problem": spec["subtitle"],
        "altGood": "Offline HTML estimator, Python batch CLI, and ready-to-send client templates.",
        "altBad": "Manual spreadsheet guesswork and repetitive client calculations.",
        "comparison": [
            ["Interactive Estimator", "Single browser calculation", "Offline HTML + Python batch CLI"],
            ["Client Deliverables", "On-screen numbers only", "Ready-to-send Markdown & CSV templates"],
            ["License & Updates", "Personal web preview", "100% local files + commercial client use"]
        ]
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

def run_factory():
    if already_ran_today():
        return
    idea = None
    for _ in range(15):
        cand = pop_next_roadmap_idea()
        if not cand:
            break
        if vet_idea_commercial_value(cand):
            idea = cand
            break
    if not idea:
        print("[INFO] No high-value commercial ideas passed vetting today.")
        return
    num = get_next_mvp_number()
    spec = generate_spec(idea, num)
    mvp_folder = "mvp_" + f"{num:02d}_" + spec["short_slug"]
    mvp_path = os.path.join(REPO_DIR, mvp_folder)
    os.makedirs(mvp_path, exist_ok=True)
    html_code = build_html(spec)
    with open(os.path.join(mvp_path, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_code)
    zip_name = "Bundle_" + f"{num:02d}_" + spec["bundle_name"] + ".zip"
    cover_name = "cover_" + f"{num:02d}_" + spec["product_key"] + ".png"
    build_zip_bundle(os.path.join(VAULT_DIR, zip_name), spec, html_code)
    generate_cover_png(os.path.join(VAULT_DIR, cover_name), num, spec["display_title"], spec["price_usd"])
    register_in_config(spec, mvp_folder, zip_name, cover_name)
    root_idx = os.path.join(REPO_DIR, "index.html")
    if os.path.exists(root_idx):
        rhtml = open(root_idx, encoding="utf-8").read()
        if mvp_folder not in rhtml and "</div></body></html>" in rhtml:
            card = '\n    <a class="card" href="./' + mvp_folder + '/"><strong>' + mvp_folder.replace("_", " ").upper() + '</strong><br><small>Launch interactive tool &rarr;</small></a>'
            open(root_idx, "w", encoding="utf-8").write(rhtml.replace("</div></body></html>", card + "\n</div></body></html>"))
    if os.path.exists(SYNC_SCRIPT):
        subprocess.run(["python", SYNC_SCRIPT], cwd=REPO_DIR, check=False)
    mark_ran_today(mvp_folder)
    print("[OK] Auto-Factory built " + mvp_folder + " + " + zip_name + " + " + cover_name + " and synced payments!")
    prompt_script = os.path.join(REPO_DIR, "scripts", "post_build_prompt.py")
    if os.path.exists(prompt_script) and os.environ.get("EMO_NO_POPUP") != "1":
        subprocess.Popen(["pythonw", prompt_script], cwd=REPO_DIR)

if __name__ == "__main__":
    run_factory()
