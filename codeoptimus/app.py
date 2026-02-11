
import streamlit as st
import requests

st.title("AI-Powered Resume Screening & Interview Q-Gen")

resume = st.file_uploader("Upload Resume (PDF, DOCX, TXT)")
jd = st.text_area("Paste Job Description")

if st.button("Evaluate"):
    if resume and jd:
        files = {"resume": resume}
        data = {"jd": jd}
        response = requests.post("http://localhost:8000/process/", files=files, data=data)
        output = response.json()
        st.subheader("Resume (Parsed):")
        st.markdown(output["structured_resume"])
        st.subheader("JD Match Result:")
        st.markdown(output["jd_match"])
        st.subheader("Generated Interview Questions:")
        st.markdown(output["questions"])
    else:
        st.warning("Please upload a resume and paste a JD.")
