import streamlit as st
import pdfplumber
import openai
import os

# -----------------------------
# Setup OpenAI API Key
# -----------------------------
openai.api_key = os.getenv("OPENAI_API_KEY")  # set your API key in environment variable

# -----------------------------
# Helper function: Extract text from PDF
# -----------------------------
def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

# -----------------------------
# Helper function: Ask GPT for feedback
# -----------------------------
def get_resume_feedback(resume_text, job_description):
    prompt = f"""
    You are a professional resume reviewer.
    Compare the following resume with the given job description.

    Resume:
    {resume_text}

    Job Description:
    {job_description}

    Please provide:
    1. Section-wise feedback (Education, Experience, Skills, Projects, Formatting).
    2. Missing skills or keywords relevant to the job.
    3. Suggestions for improving clarity and impact (e.g., action verbs, metrics).
    4. Highlight redundancy or vague language.
    5. Overall score (0–10) for alignment with the job.
    6. (Optional) A rewritten improved version of the resume.
    """

    response = openai.ChatCompletion.create(
        model="gpt-4",  # or gpt-3.5-turbo for cheaper option
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
        temperature=0.7,
    )

    return response.choices[0].message["content"]

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="Smart Resume Reviewer", layout="wide")
st.title("📄 Smart Resume Reviewer")

st.markdown("Upload your resume and paste a job description to get AI-powered feedback!")

# Upload Resume
uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
resume_text = ""

if uploaded_file is not None:
    resume_text = extract_text_from_pdf(uploaded_file)
    st.success("Resume uploaded and text extracted successfully!")

# Paste Job Description
job_description = st.text_area("Paste Job Description", height=200)

# Get Feedback
if st.button("🔍 Review Resume"):
    if resume_text.strip() == "" or job_description.strip() == "":
        st.error("Please upload a resume and paste a job description.")
    else:
        with st.spinner("Analyzing resume..."):
            feedback = get_resume_feedback(resume_text, job_description)
        st.subheader("📝 Resume Feedback")
        st.write(feedback)