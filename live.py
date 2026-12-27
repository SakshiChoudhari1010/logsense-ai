import os
import pandas as pd
import streamlit as st
from drain3 import TemplateMiner

st.title("LogSense AI: Live")

@st.fragment(run_every=2)
def monitor():
    if not os.path.exists("live.log"):
        st.info("Start log_generator.py first.")
        return
    with open("live.log") as f:
        lines = [x.strip() for x in f if x.endswith("\n")][-2000:]
    lines = lines[len(lines) % 20:]
    if len(lines) < 200:
        st.info(f"Collecting logs: {len(lines)} of 200 lines")
        return

    miner = TemplateMiner()
    ids = [miner.add_log_message(x)["cluster_id"] for x in lines]
    blocks = pd.Series([i // 20 for i in range(len(ids))])
    counts = pd.crosstab(blocks, pd.Series(ids))

    surge = counts.iloc[-1] - counts.iloc[:-1].median()
    if surge.max() >= 10:
        template = {c.cluster_id: c.get_template() for c in miner.drain.clusters}
        st.error(f"Anomaly: sudden rise in '{template[surge.idxmax()]}'")
    else:
        st.success("Latest block looks normal")
    st.code("\n".join(lines[-20:]))

monitor()