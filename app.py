import os

import streamlit as st
from dotenv import load_dotenv

from ai_feedback import get_feedback
from analyzer import analyze, extract_text

load_dotenv()
st.set_page_config(page_title="Resume Analyzer", page_icon="📄")
st.title("AI-Powered Resume Analyzer")
st.write("See how well your resume matches a job, and what to fix.")

file = st.file_uploader("Resume (PDF or DOCX)", type=["pdf", "docx"])
job = st.text_area("Job description", height=200)
use_ai = st.checkbox("Add AI feedback (sends resume and job text to Google Gemini)")

if st.button("Analyze resume", type="primary"):
    if not file or not job.strip():
        st.warning("Upload a resume and paste a job description.")
        st.stop()
    try:
        resume = extract_text(file.name, file.getvalue())
    except Exception:
        st.error("Could not read that file. Try another PDF or DOCX.")
        st.stop()
    if not resume.strip():
        st.error("No text found. Scanned image resumes are not supported.")
        st.stop()

    result = analyze(resume, job)
    st.metric("Match score", f"{result['score']}/100")
    st.progress(result["score"] / 100)
    st.caption(f"Text similarity: {result['similarity']}%. This is a guide, not a real ATS score.")

    left, right = st.columns(2)
    left.subheader("Matched skills")
    left.write(", ".join(result["matched"]) or "None found")
    right.subheader("Missing skills")
    right.write(", ".join(result["missing"]) or "None found")

    st.subheader("Resume checks")
    for label, ok in result["checks"].items():
        st.write(f"{'✅' if ok else '❌'} {label}")

    if use_ai:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            st.info("Set GEMINI_API_KEY in a .env file to enable AI feedback.")
        else:
            st.subheader("AI feedback")
            try:
                with st.spinner("Reviewing your resume"):
                    st.markdown(get_feedback(resume, job, key))
            except Exception as e:
                st.error(f"AI feedback failed: {e}")
