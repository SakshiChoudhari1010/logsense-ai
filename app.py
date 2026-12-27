import os
import re

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from drain3 import TemplateMiner
from groq import Groq
from sklearn.cluster import DBSCAN
from sklearn.ensemble import IsolationForest
from sklearn.feature_extraction.text import TfidfVectorizer

load_dotenv()

st.set_page_config(page_title="LogSense AI", layout="wide")


@st.cache_data(show_spinner=False)
def summarise(text):
    reply = Groq().chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content":
            "In 2 short sentences, explain these log errors and suggest one check:\n" + text}],
    )
    return reply.choices[0].message.content


st.title("LogSense AI")
st.caption("Find unusual activity and group related errors in server logs.")

with st.sidebar:
    st.header("How it works")
    st.write("1. Upload a log file")
    st.write("2. Drain3 finds log templates")
    st.write("3. Isolation Forest flags unusual blocks")
    st.write("4. DBSCAN groups related errors")
    st.write("5. An LLM explains a group on request")

file = st.file_uploader("Upload a log file", type=["log", "txt"])

if file:
    text = file.getvalue().decode("utf-8", errors="ignore")
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    miner = TemplateMiner()
    ids = [miner.add_log_message(line)["cluster_id"] for line in lines]

    templates = pd.DataFrame(
        [(c.get_template(), c.size) for c in miner.drain.clusters],
        columns=["Template", "Count"],
    ).sort_values("Count", ascending=False)

    col1, col2 = st.columns(2)
    col1.metric("Total lines", len(lines))
    col2.metric("Unique templates", len(templates))
    st.dataframe(templates, hide_index=True)

    st.subheader("Anomaly detection")
    size = 20
    full = len(ids) // size * size

    if full < size * 10:
        st.warning("Upload at least 200 lines to detect anomalies.")
    else:
        blocks = [i // size for i in range(full)]
        counts = pd.crosstab(pd.Series(blocks), pd.Series(ids[:full]))
        model = IsolationForest(contamination=0.05, random_state=42)
        flags = model.fit_predict(counts)
        bad = counts.index[flags == -1]

        st.metric("Unusual blocks", len(bad))
        names = {c.cluster_id: c.get_template() for c in miner.drain.clusters}
        st.line_chart(counts.rename(columns=names))
        for b in bad:
            with st.expander(f"Lines {b * size + 1} to {(b + 1) * size}"):
                st.code("\n".join(lines[b * size:(b + 1) * size]))

    st.subheader("Error groups")
    words = "fail|error|timeout|timed out|denied|exception"
    errors = templates[templates["Template"].str.contains(words, case=False)].copy()

    if errors.empty:
        st.info("No error messages found.")
    else:
        vectors = TfidfVectorizer().fit_transform(errors["Template"])
        errors["Group"] = DBSCAN(eps=0.7, min_samples=1, metric="cosine").fit_predict(vectors) + 1
        for group, rows in errors.groupby("Group"):
            st.write(f"**Group {group}: {rows['Count'].sum()} lines**")
            st.dataframe(rows[["Template", "Count"]], hide_index=True)

            if st.button("Explain this group", key=f"explain{group}"):
                prompt = "\n".join(rows["Template"].head(10))
                prompt = re.sub(r"\S+@\S+|\d+(\.\d+)+|\d{3,}", "<hidden>", prompt)
                if not os.getenv("GROQ_API_KEY"):
                    st.warning("API key not found.")
                else:
                    try:
                        st.info(summarise(prompt))
                        st.caption("AI-generated explanation. Please verify it.")
                    except Exception as e:
                        st.warning(f"Summary unavailable: {type(e).__name__}")