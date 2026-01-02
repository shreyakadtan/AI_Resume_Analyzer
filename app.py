import streamlit as st
from PyPDF2 import PdfReader
import math
from collections import Counter
from skills import SKILLS
from job_data import jobs

st.set_page_config(page_title="AI Resume Analyzer")
st.title("📄 AI Resume Analyzer & Job Recommendation System")

# -------- Helper Functions --------
def extract_text(pdf):
    reader = PdfReader(pdf)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text.lower()

def text_to_vector(text):
    words = text.split()
    return Counter(words)

def cosine_similarity(vec1, vec2):
    intersection = set(vec1.keys()) & set(vec2.keys())
    numerator = sum(vec1[x] * vec2[x] for x in intersection)

    sum1 = sum(v ** 2 for v in vec1.values())
    sum2 = sum(v ** 2 for v in vec2.values())
    denominator = math.sqrt(sum1) * math.sqrt(sum2)

    if not denominator:
        return 0.0
    return float(numerator) / denominator

# -------- UI --------
uploaded_file = st.file_uploader("Upload your Resume (PDF)", type=["pdf"])

if uploaded_file:
    resume_text = extract_text(uploaded_file)
    resume_vector = text_to_vector(resume_text)

    st.subheader("✅ Extracted Skills")
    found_skills = [skill for skill in SKILLS if skill in resume_text]
    st.write(found_skills if found_skills else "No skills detected")

    st.subheader("🎯 Job Recommendations")

    scores = {}
    for job, desc in jobs.items():
        job_vector = text_to_vector(desc)
        score = cosine_similarity(resume_vector, job_vector)
        scores[job] = score

    for job, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        st.write(f"**{job}** → Match: {round(score * 100, 2)}%")

    best_job = max(scores, key=scores.get)
    required_skills = jobs[best_job].split()
    missing_skills = [s for s in required_skills if s not in found_skills]

    st.subheader("📉 Skill Gap Analysis")
    st.write("Best Matched Job:", best_job)
    st.write("Missing Skills:", missing_skills if missing_skills else "No missing skills 🎉")
