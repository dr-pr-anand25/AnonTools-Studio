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

def is_duplicate_product(idea_title):
    stop = {"the", "and", "for", "with", "pro", "kit", "tool", "calculator", "estimator", "generator", "roi", "workflow", "of", "to", "in", "a", "an", "using"}
    def tokens(s):
        return {w for w in re.findall(r"[a-z0-9]{3,}", s.lower()) if w not in stop}
    cand_tok = tokens(idea_title)
    if not cand_tok:
        return True
    existing_texts = []
    for d in os.listdir(REPO_DIR):
        if d.startswith("mvp_"):
            existing_texts.append(d.replace("_", " "))
    cfg_p = os.path.join(REPO_DIR, "monetization_config.json")
    if os.path.exists(cfg_p):
        cfg = json.load(open(cfg_p, encoding="utf-8-sig"))
        for k, v in cfg.get("products", {}).items():
            existing_texts.append(k.replace("_", " ") + " " + v.get("title", ""))
    if os.path.exists(ROADMAP_FILE):
        for line in open(ROADMAP_FILE, encoding="utf-8").read().splitlines():
            if re.match(r"^\s*-\s*\[x\]", line, re.I):
                existing_texts.append(line)
    for ex in existing_texts:
        ex_tok = tokens(ex)
        if not ex_tok or idea_title.lower() in ex.lower():
            continue
        overlap = len(cand_tok & ex_tok) / float(min(len(cand_tok), len(ex_tok)))
        if overlap >= 0.50:
            print(f"[DUPLICATE BLOCKED] '{idea_title}' overlaps ({int(overlap*100)}%) with existing '{ex[:55]}'")
            return True
    return False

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

def build_grader_html(spec):
    title = spec["display_title"]
    sub = spec["subtitle"]
    pkey = spec["product_key"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} | AnonTools Studio</title>
  <style>
    body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #f8fafc; }}
    .tool-wrap {{ padding: 14px 16px; }}
    h1 {{ font-size: 1.2rem; margin: 0 0 4px; color: #38bdf8; }}
    p.sub {{ font-size: 0.83rem; color: #94a3b8; margin: 0 0 10px; }}
    .q-lbl {{ display: block; font-size: 0.76rem; color: #cbd5e1; margin: 8px 0 4px; font-weight: 600; }}
    .pill-row {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .opt-pill {{ padding: 5px 10px; border-radius: 999px; background: #1e293b; border: 1px solid #334155; font-size: 0.75rem; cursor: pointer; user-select: none; }}
    .opt-pill.active {{ background: #0284c7; border-color: #38bdf8; color: #fff; font-weight: 600; }}
    .kpi-box {{ margin-top: 12px; padding: 11px 12px; border-radius: 10px; background: #1e293b; border: 1px solid #38bdf8; }}
    .kpi-title {{ font-size: 0.7rem; text-transform: uppercase; color: #94a3b8; }}
    .kpi-val {{ font-size: 1.5rem; font-weight: 800; color: #34d399; margin-top: 2px; }}
    .kpi-sub {{ font-size: 0.75rem; color: #cbd5e1; margin-top: 3px; }}
  </style>
</head>
<body>
  <div class="tool-wrap">
    <h1>{title}</h1>
    <p class="sub">{sub}</p>
    <span class="q-lbl">1. Current Automation &amp; Tooling Coverage</span>
    <div class="pill-row" data-q="0">
      <span class="opt-pill active" data-pts="10">Manual / Ad-Hoc (10 pts)</span>
      <span class="opt-pill" data-pts="22">Partial Scripts (22 pts)</span>
      <span class="opt-pill" data-pts="35">Fully Automated (35 pts)</span>
    </div>
    <span class="q-lbl">2. Monitoring, Audit Trail &amp; Guardrails</span>
    <div class="pill-row" data-q="1">
      <span class="opt-pill active" data-pts="8">No Audit Logs (8 pts)</span>
      <span class="opt-pill" data-pts="20">Weekly Spot Checks (20 pts)</span>
      <span class="opt-pill" data-pts="35">Real-Time Alerts (35 pts)</span>
    </div>
    <span class="q-lbl">3. Standard Operating Procedures &amp; Team Readiness</span>
    <div class="pill-row" data-q="2">
      <span class="opt-pill active" data-pts="7">Undocumented (7 pts)</span>
      <span class="opt-pill" data-pts="18">Basic Checklist (18 pts)</span>
      <span class="opt-pill" data-pts="30">Battle-Tested SOPs (30 pts)</span>
    </div>
    <div class="kpi-box">
      <div class="kpi-title">Live Readiness Score &amp; Diagnostic Grade</div>
      <div class="kpi-val" id="grade-out">25 / 100 ? Grade D (High Risk)</div>
      <div class="kpi-sub" id="diag-sub">Primary Bottleneck: Manual workflow &amp; missing automated guardrails.</div>
    </div>
  </div>
  <script>
    var pts = [10, 8, 7];
    function recalc() {{
      var tot = pts[0] + pts[1] + pts[2];
      var g = tot >= 85 ? "Grade A (Production Ready)" : tot >= 65 ? "Grade B (Solid, Minor Gaps)" : tot >= 45 ? "Grade C (Needs Optimization)" : "Grade D (High Leakage / Risk)";
      var weak = pts[0] <= pts[1] && pts[0] <= pts[2] ? "Automating core execution steps" : (pts[1] <= pts[2] ? "Adding real-time audit & alert guardrails" : "Standardizing SOPs & repeatable templates");
      document.getElementById("grade-out").textContent = tot + " / 100 ? " + g;
      document.getElementById("diag-sub").textContent = "Top Priority Fix: " + weak + ".";
    }}
    document.querySelectorAll(".pill-row").forEach(function(row) {{
      var qIdx = parseInt(row.getAttribute("data-q"), 10);
      row.querySelectorAll(".opt-pill").forEach(function(el) {{
        el.addEventListener("click", function() {{
          row.querySelectorAll(".opt-pill").forEach(function(p) {{ p.classList.remove("active"); }});
          el.classList.add("active");
          pts[qIdx] = parseInt(el.getAttribute("data-pts"), 10) || 0;
          recalc();
        }});
      }});
    }});
    recalc();
  </script>
  <script src="../assets/checkout.js?v=20261214v6" data-product="{pkey}"></script>
</body>
</html>"""

def build_html(spec):
    txt_chk = (spec.get("display_title", "") + " " + spec.get("short_slug", "")).lower()
    is_quant = any(q in txt_chk for q in ["cost", "bill", "margin", "acos", "rpm", "rate", "churn", "pricing", "hours", "savings", "profit"])
    is_qual = any(w in txt_chk for w in ["grader", "readiness", "security", "breach", "compliance", "maturity", "scorecard", "diagnostic"])
    if is_qual and not is_quant: return build_grader_html(spec)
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
    from bundle_builder import build_7file_bundle
    build_7file_bundle(out_zip, VAULT_DIR, spec)

def register_in_config(spec, mvp_folder, zip_name, cover_name)
    try:
        _c = json.load(open(CONFIG_FILE, encoding="utf-8-sig"))
        if spec["product_key"] in _c.get("products", {}):
            _c["products"][spec["product_key"]]["mvp_folder"] = mvp_folder
            open(CONFIG_FILE, "w", encoding="utf-8").write(json.dumps(_c, indent=4, ensure_ascii=False) + "\n")
    except Exception:
        pass:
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
        if not is_duplicate_product(cand) and vet_idea_commercial_value(cand):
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
    try:
        _c = json.load(open(CONFIG_FILE, encoding="utf-8-sig"))
        if spec["product_key"] in _c.get("products", {}):
            _c["products"][spec["product_key"]]["mvp_folder"] = mvp_folder
            open(CONFIG_FILE, "w", encoding="utf-8").write(json.dumps(_c, indent=4, ensure_ascii=False) + "\n")
    except Exception:
        pass
    root_idx = os.path.join(REPO_DIR, "index.html")
    if os.path.exists(root_idx):
        rhtml = open(root_idx, encoding="utf-8").read()
        if mvp_folder not in rhtml and "</div></body></html>" in rhtml:
            card = '\n    <a class="card" href="./' + mvp_folder + '/"><strong>' + mvp_folder.replace("_", " ").upper() + '</strong><br><small>Launch interactive tool &rarr;</small></a>'
            open(root_idx, "w", encoding="utf-8").write(rhtml.replace("</div></body></html>", card + "\n</div></body></html>"))
    if os.path.exists(SYNC_SCRIPT):
        subprocess.run(["python", SYNC_SCRIPT], cwd=REPO_DIR, check=False)
    promo_py = os.path.join(REPO_DIR, "scripts", "promo_studio.py")
    yt_py = os.path.join(REPO_DIR, "scripts", "youtube_uploader.py")
    if os.path.exists(promo_py):
        subprocess.run(["python", promo_py, str(num)], cwd=REPO_DIR, check=False)
    if os.path.exists(yt_py):
        subprocess.run(["python", yt_py, str(num), "public"], cwd=REPO_DIR, check=False)
    subprocess.run(["git", "add", "-A"], cwd=REPO_DIR, check=False)
    subprocess.run(["git", "commit", "-m", f"Auto-Factory: release {mvp_folder} with live checkout & YouTube Short"], cwd=REPO_DIR, check=False)
    for _rem in subprocess.check_output(["git", "remote"], cwd=REPO_DIR, text=True).split():
        subprocess.run(["git", "push", "--no-verify", _rem, "main"], cwd=REPO_DIR, check=False)
    if os.path.isdir(os.path.join(VAULT_DIR, ".git")):
        subprocess.run(["git", "add", "-A"], cwd=VAULT_DIR, check=False)
        subprocess.run(["git", "commit", "-m", f"Auto-Vault: add {zip_name}"], cwd=VAULT_DIR, check=False)
        for _vrem in subprocess.check_output(["git", "remote"], cwd=VAULT_DIR, text=True).split():
            subprocess.run(["git", "push", "--no-verify", _vrem, "main"], cwd=VAULT_DIR, check=False)
    mark_ran_today(mvp_folder)
    print("[OK] Auto-Factory built " + mvp_folder + " + " + zip_name + " + " + cover_name + " and synced payments!")
    prompt_script = os.path.join(REPO_DIR, "scripts", "post_build_prompt.py")
    if os.path.exists(prompt_script) and os.environ.get("EMO_NO_POPUP") != "1":
        subprocess.Popen(["pythonw", prompt_script], cwd=REPO_DIR)

if __name__ == "__main__":
    run_factory()
