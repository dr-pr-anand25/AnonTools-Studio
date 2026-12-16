import io, os, re, random, zipfile
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

NAVY = RGBColor(0x14, 0x28, 0x50)
DARK_GREEN = RGBColor(0x1B, 0x5E, 0x20)
SOFT_GREEN_BG = RGBColor(0xE8, 0xF5, 0xE9)
DARK_GRAY = RGBColor(0x26, 0x32, 0x38)
BODY_TEXT = RGBColor(0x1E, 0x29, 0x3B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

STOPWORDS = {
    "which", "their", "there", "these", "those", "about", "using", "based", "given",
    "where", "while", "being", "other", "through", "between", "under", "after", "before",
    "would", "could", "should", "into", "from", "with", "that", "this", "have", "has",
    "unit", "syllabus", "topics", "introduction", "overview", "applications", "concepts"
}

def read_syllabus_text(uploaded_file, pasted_text=""):
    chunks = [pasted_text or ""]
    if uploaded_file is not None:
        uploaded_file.seek(0)
        nm = uploaded_file.name.lower()
        raw = uploaded_file.read()
        if nm.endswith(".pdf"):
            from pypdf import PdfReader
            chunks.append("\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages))
        elif nm.endswith(".docx"):
            import docx
            chunks.append("\n".join(p.text for p in docx.Document(io.BytesIO(raw)).paragraphs))
        else:
            chunks.append(raw.decode("utf-8", errors="ignore"))
    return "\n".join(chunks).strip()

def parse_units_from_syllabus(raw_text):
    clean = re.sub(r"```[\s\(\S\)]*?```", " ", raw_text or "")
    lines = [ln.lstrip("\ufeff").strip() for ln in clean.splitlines() if ln.strip()]
    unit_pat = re.compile(r"^(?:#+\s*)?(?:UNIT|MODULE|CHAPTER)\s*[-?:]?\s*([IVX]+|\d+)\s*[-?:.]?\s*(.*)$", re.IGNORECASE)
    has_explicit_units = any(unit_pat.match(re.sub(r"[*_`]+", "", ln)) for ln in lines)

    units = []
    cur = None
    for ln in lines:
        m = unit_pat.match(re.sub(r"[*_`]+", "", ln))
        if m:
            if cur and cur["lines"]:
                units.append(cur)
            u_num_raw = m.group(1).upper()
            roman_map = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}
            u_num = roman_map.get(u_num_raw, int(u_num_raw) if u_num_raw.isdigit() else len(units) + 1)
            u_title = m.group(2).strip(" -?:#*") or f"Unit {u_num}"
            cur = {"num": u_num, "title": u_title, "lines": []}
        else:
            if cur is None and not has_explicit_units:
                cur = {"num": 1, "title": "Core Syllabus Concepts", "lines": []}
            if cur is not None:
                cur["lines"].append(ln)
    if cur and cur["lines"]:
        units.append(cur)

    parsed = []
    for u in units:
        raw_body = "\n".join(u["lines"])
        items = []
        for line in u["lines"]:
            ln_clean = re.sub(r"^[#\-*?\d.)]+\s*", "", line)
            ln_clean = re.sub(r"[*_`]+", "", ln_clean).strip()
            if len(ln_clean) >= 8:
                parts = [p.strip(" .;") for p in re.split(r"[;?]|\.\s+", ln_clean) if len(p.strip(" .;")) >= 6]
                items.extend(parts or [ln_clean])
        dedup, seen = [], set()
        for it in items:
            k = it.lower()[:55]
            if k not in seen:
                seen.add(k)
                dedup.append(it)
        if dedup:
            parsed.append({"num": u["num"], "title": u["title"], "subtopics": dedup, "raw": raw_body})
    return parsed

def generate_unit_mcqs(unit_obj, num_questions=15, all_units=None):
    subs = unit_obj["subtopics"]
    other_subs = []
    for u in (all_units or []):
        if u["num"] != unit_obj["num"]:
            other_subs.extend(u["subtopics"])

    mcqs = []
    for i in range(num_questions):
        topic_line = subs[i % len(subs)]
        if ":" in topic_line and 2 <= len(topic_line.split(":", 1)[0].strip()) <= 48:
            term, desc = [x.strip(" .") for x in topic_line.split(":", 1)]
        else:
            words = [w.strip(".,;:()[]{}\"'") for w in topic_line.split() if len(w.strip(".,;:()[]{}\"'")) >= 4 and w.strip(".,;:()[]{}\"'").lower() not in STOPWORDS]
            term = " ".join(words[:3]) if words else f"Concept {i+1}"
            desc = f"Core mechanism and structured application of {topic_line.rstrip('.')} within {unit_obj['title']}"

        # Build 3 plausible distractors from sibling/other syllabus topics
        distractor_pool = [s.split(":", 1)[1].strip(" .") if ":" in s else f"Primary operational workflow governing {s.rstrip('.')}" for s in subs if s != topic_line]
        distractor_pool += [s.split(":", 1)[1].strip(" .") if ":" in s else f"Architectural design pattern used specifically for {s.rstrip('.')}" for s in other_subs]
        distractor_pool = [d for d in dict.fromkeys(distractor_pool) if d.lower() != desc.lower() and len(d) >= 14]
        random.shuffle(distractor_pool)

        d1 = distractor_pool[0] if len(distractor_pool) > 0 else f"Sequential state-machine scheduling independent of {term}"
        d2 = distractor_pool[1] if len(distractor_pool) > 1 else f"Static memory allocation bypassing {term} validation rules"
        d3 = distractor_pool[2] if len(distractor_pool) > 2 else f"Asymmetric token verification outside {unit_obj['title']}"

        # Balance option lengths and randomize correct slot A/B/C/D
        paired = [(desc, True), (d1, False), (d2, False), (d3, False)]
        random.shuffle(paired)
        opts = [p[0] for p in paired]
        ans_idx = next(idx for idx, p in enumerate(paired) if p[1])
        ans_letter = ["A", "B", "C", "D"][ans_idx]

        templates = [
            f"In {unit_obj['title']}, which statement accurately characterizes {term}?",
            f"When applying {term} in a practical system scenario, which behavior holds true?",
            f"Which of the following best defines the core role and mechanism of {term}?",
            f"During design and analysis of {unit_obj['title']}, how does {term} operate?"
        ]
        q_text = templates[i % len(templates)]
        explanation = f"{term} is defined in {unit_obj['title']} as: {desc}. Distinguishing this behavior prevents confusion with related syllabus mechanisms."
        mcqs.append({
            "q_no": i + 1,
            "subtopic": term,
            "question": q_text,
            "options": opts,
            "ans_idx": ans_idx,
            "ans_letter": ans_letter,
            "explanation": explanation
        })
    return mcqs

def _set_white_bg(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = WHITE

def _render_qa_slide(prs, q_obj, reveal=False):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_white_bg(slide)

    # Top header: Question number and question text (24 pt, bold, dark navy #142850, word-wrapped)
    hdr_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.45), Inches(12.03), Inches(1.45))
    tf_h = hdr_box.text_frame
    tf_h.word_wrap = True
    tf_h.margin_left = tf_h.margin_top = tf_h.margin_right = tf_h.margin_bottom = 0
    p_h = tf_h.paragraphs[0]
    p_h.text = f"Q{q_obj['q_no']}. {q_obj['question']}"
    p_h.font.name = "Calibri"
    p_h.font.size = Pt(24)
    p_h.font.bold = True
    p_h.font.color.rgb = NAVY

    # Body: Four options (A., B., C., D.) in exact same coordinates on Slide A and Slide B
    letters = ["A", "B", "C", "D"]
    for idx, opt_txt in enumerate(q_obj["options"]):
        y_pos = Inches(2.05 + idx * 0.78)
        opt_box = slide.shapes.add_textbox(Inches(0.85), y_pos, Inches(11.65), Inches(0.68))
        tf_o = opt_box.text_frame
        tf_o.word_wrap = True
        tf_o.margin_left = tf_o.margin_top = tf_o.margin_right = tf_o.margin_bottom = 0
        p_o = tf_o.paragraphs[0]
        p_o.text = f"{letters[idx]}. {opt_txt}"
        p_o.font.name = "Calibri"
        p_o.font.size = Pt(20)
        if reveal and idx == q_obj["ans_idx"]:
            p_o.font.bold = True
            p_o.font.color.rgb = DARK_GREEN
        else:
            p_o.font.bold = False
            p_o.font.color.rgb = BODY_TEXT

    # Slide B only: Soft green callout box (#E8F5E9) at y = 5.3", height = 1.6"
    if reveal:
        callout = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(5.30), Inches(12.03), Inches(1.60))
        callout.fill.solid()
        callout.fill.fore_color.rgb = SOFT_GREEN_BG
        callout.line.color.rgb = DARK_GREEN
        callout.line.width = Pt(1.5)

        tf_c = callout.text_frame
        tf_c.word_wrap = True
        tf_c.margin_left = Inches(0.22)
        tf_c.margin_right = Inches(0.22)
        tf_c.margin_top = Inches(0.14)
        tf_c.margin_bottom = Inches(0.12)

        p1 = tf_c.paragraphs[0]
        correct_full = f"{q_obj['ans_letter']}. {q_obj['options'][q_obj['ans_idx']]}"
        p1.text = f"Answer: {correct_full}"
        p1.font.name = "Calibri"
        p1.font.size = Pt(20)
        p1.font.bold = True
        p1.font.color.rgb = DARK_GREEN

        p2 = tf_c.add_paragraph()
        p2.space_before = Pt(6)
        p2.text = f"Explanation: {q_obj['explanation']}"
        p2.font.name = "Calibri"
        p2.font.size = Pt(16)
        p2.font.bold = False
        p2.font.color.rgb = DARK_GRAY

def build_unit_pptx_bytes(unit_obj, mcqs):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1 (Title Slide)
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    _set_white_bg(s1)

    t_box = s1.shapes.add_textbox(Inches(0.9), Inches(2.35), Inches(11.533), Inches(1.5))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.alignment = PP_ALIGN.CENTER
    p_t.text = f"Unit {unit_obj['num']}: {unit_obj['title']}"
    p_t.font.name = "Calibri"
    p_t.font.size = Pt(40)
    p_t.font.bold = True
    p_t.font.color.rgb = NAVY

    sub_box = s1.shapes.add_textbox(Inches(1.2), Inches(4.05), Inches(10.933), Inches(0.9))
    tf_s = sub_box.text_frame
    tf_s.word_wrap = True
    p_s = tf_s.paragraphs[0]
    p_s.alignment = PP_ALIGN.CENTER
    p_s.text = "Interactive Unit Revision MCQs | Press Enter to Reveal Answer"
    p_s.font.name = "Calibri"
    p_s.font.size = Pt(22)
    p_s.font.color.rgb = DARK_GREEN

    # Two-Slide-Per-Question Reveal Flow
    for q in mcqs:
        _render_qa_slide(prs, q, reveal=False)
        _render_qa_slide(prs, q, reveal=True)

    bio = io.BytesIO()
    prs.save(bio)
    sanitized = re.sub(r"[^A-Za-z0-9]+", "_", unit_obj["title"].strip()).strip("_") or f"Unit_{unit_obj['num']}"
    fname = f"Unit_{unit_obj['num']}_{sanitized}.pptx"
    return fname, bio.getvalue()
