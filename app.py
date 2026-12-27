
import streamlit as st

st.set_page_config(page_title="LogSense AI", layout="wide")
st.title("LogSense AI")

file = st.file_uploader("Upload a log file", type=["log", "txt"])

if file:
    lines = file.read().decode("utf-8", errors="ignore").splitlines()
    st.metric("Total lines", len(lines))
    st.code("\n".join(lines[:20]))