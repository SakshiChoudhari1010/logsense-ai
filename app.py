import pandas as pd
import streamlit as st
from drain3 import TemplateMiner

st.set_page_config(page_title="LogSense AI", layout="wide")
st.title("LogSense AI")

file = st.file_uploader("Upload a log file", type=["log", "txt"])

if file:
    text = file.read().decode("utf-8", errors="ignore")
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    miner = TemplateMiner()
    for line in lines:
        miner.add_log_message(line)

    templates = pd.DataFrame(
        [(c.get_template(), c.size) for c in miner.drain.clusters],
        columns=["Template", "Count"],
    ).sort_values("Count", ascending=False)

    col1, col2 = st.columns(2)
    col1.metric("Total lines", len(lines))
    col2.metric("Unique templates", len(templates))
    st.dataframe(templates, hide_index=True)