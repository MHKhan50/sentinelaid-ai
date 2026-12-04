import os
import requests
import streamlit as st
from dotenv import load_dotenv
from agents import run_pipeline

load_dotenv()
st.set_page_config(page_title="SentinelAid AI", page_icon="🕊️", layout="wide")
st.title("🕊️ SentinelAid AI")
st.caption("Multi-Agent Humanitarian Crisis Intelligence & Civilian Protection — research prototype")

with st.sidebar:
    st.header("Local model")
    base_url = st.text_input("Ollama URL", os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    model = st.text_input("Model", os.getenv("OLLAMA_MODEL", "qwen2.5:7b"))
    st.info("All inference is sent to your local Ollama server.")
    if st.button("Check Ollama connection"):
        try:
            r = requests.get(base_url.rstrip("/") + "/api/tags", timeout=5)
            r.raise_for_status()
            names = [m.get("name") for m in r.json().get("models", [])]
            st.success("Ollama is reachable.")
            st.write("Available models:", ", ".join(names) if names else "No models listed")
        except Exception as e:
            st.error(f"Could not connect: {e}")

sample = """[SYNTHETIC TRAINING EXAMPLE — NOT A REAL EVENT]
A local aid group says a neighbourhood clinic has suspended routine services
because its water supply is interrupted. A separate public bulletin says
several nearby households have requested emergency drinking water. The reports
do not provide independently verified figures or a confirmed restoration time."""
text = st.text_area("Paste public humanitarian reports", value=sample, height=220,
                    help="Remove personal data and sensitive precise locations before submitting.")
if st.button("Run humanitarian analysis", type="primary"):
    if not text.strip():
        st.warning("Please enter at least one report.")
    else:
        with st.spinner("Running the five analysis stages through Ollama..."):
            try:
                result = run_pipeline(text, base_url, model)
                st.session_state["report"] = result
            except Exception as e:
                st.error(f"Analysis failed: {e}")

if "report" in st.session_state:
    st.subheader("Humanitarian situation report")
    st.markdown(st.session_state["report"])
    st.download_button("Download Markdown report", st.session_state["report"],
                       file_name="sentinelaid_situation_report.md",
                       mime="text/markdown")
