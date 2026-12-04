import os,json,streamlit as st,requests
from dotenv import load_dotenv
from agents import run_pipeline
load_dotenv()
st.set_page_config(page_title="SentinelAid AI",page_icon="🕊️",layout="wide")
st.title("🕊️ SentinelAid AI")
st.caption("Humanitarian crisis intelligence — local multi-agent research prototype")
st.warning("Public or synthetic reports only. Do not enter personal data, precise sensitive locations, or military operational details. Human review is mandatory.")
with st.sidebar:
    url=st.text_input("Ollama URL",os.getenv("OLLAMA_BASE_URL","http://localhost:11434"))
    model=st.text_input("Model",os.getenv("OLLAMA_MODEL","qwen2.5:7b"))
    if st.button("Check Ollama"):
        try:
            r=requests.get(url.rstrip("/")+"/api/tags",timeout=5); r.raise_for_status()
            st.success("Connected"); st.write([m.get("name") for m in r.json().get("models",[])])
        except Exception as e: st.error(str(e))
sample="[SYNTHETIC — NOT REAL] A community clinic reports disrupted water service. A separate aid bulletin mentions household requests for drinking water. No independently verified figures or restoration time are available."
source=st.text_area("Public humanitarian report",sample,height=180)
if st.button("Run five-agent analysis",type="primary"):
    try:
        with st.spinner("Running local agents..."): st.session_state.result=run_pipeline(source,url,model)
    except Exception as e: st.error(str(e))
if "result" in st.session_state:
    st.json(st.session_state.result)
    st.download_button("Download JSON report",json.dumps(st.session_state.result,indent=2), "sentinelaid_report.json","application/json")
