import io, os, zipfile
import streamlit as st
from pptx_engine import read_syllabus_text, parse_units_from_syllabus, generate_unit_mcqs, build_unit_pptx_bytes

st.set_page_config(page_title="Syllabus-to-Classroom Reveal PPTX Studio", layout="wide")
st.markdown("<style>header[data-testid='stHeader']{display:none!important;} .block-container{padding-top:0.9rem!important;padding-bottom:1.2rem!important;} h1{font-size:1.55rem!important;margin-bottom:0.25rem!important;}</style>", unsafe_allow_html=True)
st.title("Syllabus-to-Classroom Interactive Reveal PPTX Studio (16:9)")

left_col, right_col = st.columns(2, gap="large")
with left_col:
    with st.container(border=True):
        st.subheader("1. Upload Course Syllabus (.pdf, .md, .docx, .txt)")
        syl_file = st.file_uploader("Upload Syllabus File *", type=["pdf", "md", "docx", "txt"])
        q_per_unit = st.number_input("MCQs per Unit (Default: 15)", min_value=3, max_value=30, value=15, step=1)
        st.caption("Automatically detects Unit I, Unit II, Unit III, Unit IV, Unit V and extracts every subtopic.")

with right_col:
    with st.container(border=True):
        st.subheader("2. Classroom Reveal Slide Specification")
        st.markdown("- **Widescreen 16:9 (`13.333\" x 7.5\"`)** clean white theme\n- **Slide A (Question):** 24 pt Navy `#142850` header + 20 pt options (`A.–D.`), answer hidden\n- **Slide B (Press Enter Reveal):** Same positions + bold `#1B5E20` green answer & `#E8F5E9` explanation callout at `y = 5.3\"`")
        gen_btn = st.button("Analyze Syllabus & Generate All Unit PPTX Decks", type="primary", use_container_width=True)

if gen_btn:
    raw_txt = read_syllabus_text(syl_file, "")
    if not raw_txt:
        st.error("Please upload a syllabus file (.pdf, .md, .docx, or .txt) first.")
    else:
        units = parse_units_from_syllabus(raw_txt)
        if not units:
            st.error("No units or subtopics could be parsed from the uploaded syllabus.")
        else:
            decks = []
            for u in units:
                mcqs = generate_unit_mcqs(u, int(q_per_unit), units)
                fname, ppt_bytes = build_unit_pptx_bytes(u, mcqs)
                decks.append({"unit": u, "mcqs": mcqs, "fname": fname, "bytes": ppt_bytes})
            st.session_state["ppt_decks"] = decks

decks = st.session_state.get("ppt_decks", [])
if decks:
    st.success(f"Generated {len(decks)} Interactive Unit Revision PowerPoint Decks ({sum(len(d['mcqs']) for d in decks)} Total MCQs)!")
    zip_io = io.BytesIO()
    with zipfile.ZipFile(zip_io, "w", zipfile.ZIP_DEFLATED) as zf:
        for d in decks:
            zf.writestr(d["fname"], d["bytes"])
    st.download_button(
        f"Download All {len(decks)} Unit PPTX Files Together (.zip)",
        data=zip_io.getvalue(),
        file_name="All_Units_Interactive_Revision_PPTs.zip",
        mime="application/zip",
        type="primary",
        use_container_width=True
    )
    cols = st.columns(min(3, len(decks)))
    for idx, d in enumerate(decks):
        with cols[idx % len(cols)]:
            with st.container(border=True):
                st.markdown(f"**Unit {d['unit']['num']}: {d['unit']['title']}**")
                st.caption(f"{len(d['unit']['subtopics'])} subtopics | {len(d['mcqs'])} MCQs ({1 + 2*len(d['mcqs'])} slides)")
                st.download_button(
                    f"Download {d['fname']}",
                    data=d["bytes"],
                    file_name=d["fname"],
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    key=f"dl_ppt_{idx}",
                    use_container_width=True
                )
