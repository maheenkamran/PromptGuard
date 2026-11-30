"""SOC dashboard.  streamlit run dashboard/app.py"""
import os
import sqlite3
import pandas as pd
import requests
import streamlit as st

DB = os.getenv("PG_DB", "data/promptguard.db")
PROXY = os.getenv("PROXY_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="PromptGuard SOC", layout="wide")
st.title("PromptGuard: live security console")

def load():
    if not os.path.exists(DB):
        return pd.DataFrame()
    with sqlite3.connect(DB) as c:
        df = pd.read_sql("SELECT * FROM logs ORDER BY id DESC LIMIT 2000", c)
    if not df.empty:
        df["time"] = pd.to_datetime(df.ts, unit="s")
        df["decision"] = df.allowed.map({1: "allowed", 0: "blocked"})
    return df

if st.button("Refresh"):
    st.rerun()
df = load()
if df.empty:
    st.info("No traffic yet. Send a request to the proxy or use the test box below.")
else:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Requests", len(df))
    c2.metric("Blocked", int((df.allowed == 0).sum()))
    c3.metric("Block rate", f"{100 * (df.allowed == 0).mean():.1f}%")
    c4.metric("Avg latency (ms)", f"{df.latency_ms.mean():.1f}")
    left, right = st.columns(2)
    left.subheader("Blocks by layer")
    left.bar_chart(df[df.allowed == 0].layer.value_counts())
    right.subheader("Risk over time")
    right.line_chart(df.sort_values("time").set_index("time").risk)
    st.subheader("Session explorer")
    sid = st.selectbox("Session", ["(all)"] + df.session_id.unique().tolist()[:200])
    view = df if sid == "(all)" else df[df.session_id == sid].sort_values("id")
    st.dataframe(view[["time", "session_id", "message", "risk", "layer", "decision", "reasons", "latency_ms"]], use_container_width=True)

st.divider()
st.subheader("Try a prompt")
sess = st.text_input("Session id", "dashboard-test")
msg = st.text_area("Message")
if st.button("Send") and msg:
    try:
        st.json(requests.post(PROXY + "/chat", json={"session_id": sess, "message": msg}, timeout=60).json())
    except Exception as e:
        st.error(f"Could not reach the proxy at {PROXY}: {e}")
