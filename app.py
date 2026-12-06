from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Resume Skill Extractor", layout="centered")
ROOT = Path(__file__).resolve().parent

@st.cache_resource(show_spinner="Loading resume models...")
def get_analyzer():
    from inference import Analyzer
    return Analyzer()

if not (ROOT / "metrics.json").is_file():
    st.error("The trained model files are missing from the models folder.")
    st.stop()

analyzer = get_analyzer()
st.title("Resume Skill Extractor")

mode = st.radio("Resume input", ["Upload file", "Paste text", "Sample resume"], horizontal=True)
resume_text = ""

if mode == "Upload file":
    upload = st.file_uploader("Upload a resume", type=["pdf", "docx", "txt"])
    if upload is not None:
        from inference import read_resume
        try:
            resume_text = read_resume(upload.name, upload.getvalue())
        except Exception as exc:
            st.error(f"Could not read the uploaded file: {exc}")
elif mode == "Paste text":
    resume_text = st.text_area("Paste resume text", height=240)
else:
    samples = sorted(ROOT.glob("sample_resume_*.txt"))
    if samples:
        selected = st.selectbox("Choose a sample resume", samples,
                                format_func=lambda path: path.stem.removeprefix("sample_resume_").replace("_example", "").replace("_", " ").title())
        resume_text = selected.read_text(encoding="utf-8", errors="replace")
    else:
        st.info("No sample resumes are included.")

if resume_text.strip():
    result = analyzer.analyze(resume_text, method="Combined")
    selected_groups = {
        "Sales & Marketing": ["Sales & Marketing"],
        "Technical Development": [
            "Web & Software Development", "Engineering & Technical", "Cloud, DevOps & IT",
            "Databases & Data Engineering", "Data Science & Analytics",
        ],
        "Programming Languages": ["Programming Languages"],
        "Design & Creative": ["Design & Creative"],
        "Soft Skills": ["Soft Skills"],
    }
    groups = result["groups"]
    displayed = {
        label: [item for source in sources for item in groups.get(source, [])]
        for label, sources in selected_groups.items()
    }
    skills_detected = sum(len(items) for items in displayed.values())

    st.subheader("Predicted professional category")
    st.write(result["category"].replace("-", " ").title())
    st.metric("Skills detected", skills_detected)
    st.subheader("Extracted skills by group")
    for label, items in displayed.items():
        st.markdown(f"**{label}**")
        if items:
            st.write(", ".join(skill if count < 2 else f"{skill} (mentioned {count} times)"
                                for skill, count in items))
        else:
            st.write("No skills detected")

    st.subheader("Related skills suggested by the model")
    if result["related"]:
        st.write(", ".join(skill for skill, _score in result["related"]))
    else:
        st.write("No related skills were suggested for this resume")
