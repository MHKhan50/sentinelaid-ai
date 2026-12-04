import os,json,streamlit as st,requests
from dotenv import load_dotenv
from agents import run_pipeline
from evidence import assess_source_metadata
load_dotenv(); st.set_page_config(page_title="SentinelAid AI",page_icon="🕊️",layout="wide")
st.title("🕊️ SentinelAid AI"); st.caption("2 Dec build · Humanitarian crisis intelligence research prototype")
st.warning("Public or synthetic reports only. No personal data or precise sensitive locations. Human review required.")
with st.sidebar:
 url=st.text_input("Ollama URL",os.getenv("OLLAMA_BASE_URL","http://localhost:11434"))
 model=st.text_input("Model",os.getenv("OLLAMA_MODEL","qwen2.5:7b"))
 if st.button("Check Ollama"):
  try:
   r=requests.get(url.rstrip("/")+"/api/tags",timeout=5);r.raise_for_status();st.success("Connected")
   st.write([m.get("name") for m in r.json().get("models",[])])
  except Exception as e: st.error(str(e))
a,b=st.columns(2)
with a: sn=st.text_input("Source / publisher"); dt=st.text_input("Publication date")
with b: org=st.text_input("Author / organisation"); link=st.text_input("Public URL")
meta={"source_name":sn,"publication_date":dt,"author_or_org":org,"url":link}
st.json(assess_source_metadata(**meta))
source=st.text_area("Public humanitarian report","[SYNTHETIC] A community clinic reports disrupted water service. No independently verified figures or restoration time are available.",height=160)
if st.button("Run five-agent analysis",type="primary"):
 try:
  with st.spinner("Running local agents..."): st.session_state.result=run_pipeline(source,url,model,meta)
 except Exception as e: st.error(str(e))
if "result" in st.session_state:
 st.json(st.session_state.result)
 st.download_button("Download JSON",json.dumps(st.session_state.result,indent=2),"sentinelaid_report.json","application/json")
