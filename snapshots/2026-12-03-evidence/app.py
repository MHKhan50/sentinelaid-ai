import json
import streamlit as st
from evidence import prepare_record

st.set_page_config(page_title="SentinelAid AI — Evidence Register", layout="wide")
st.title("SentinelAid AI — Humanitarian Evidence Register")
st.caption("Day 3 prototype • Metadata completeness only; human verification required.")

if "records" not in st.session_state:
    st.session_state.records = []

with st.form("evidence_form"):
    publisher = st.text_input("Publisher / organisation")
    published_date = st.text_input("Publication date (YYYY-MM-DD)")
    url = st.text_input("Public source URL")
    author = st.text_input("Author (or 'Not stated')")
    summary = st.text_area("Short factual summary")
    note = st.text_area("Human reviewer note (optional)")
    submitted = st.form_submit_button("Add evidence record")
    if submitted:
        record = {"publisher": publisher, "published_date": published_date,
                  "url": url, "author": author, "summary": summary,
                  "reviewer_note": note}
        st.session_state.records.append(prepare_record(record))
        st.success("Record added. This is not a verification verdict.")

st.subheader("Evidence register")
if not st.session_state.records:
    st.info("Add a public humanitarian source to begin.")
else:
    for index, record in enumerate(st.session_state.records, start=1):
        assessment = record["assessment"]
        with st.expander(f"Record {index} — metadata score {assessment['metadata_score']}%"):
            st.write({k: v for k, v in record.items() if k != "assessment"})
            st.write("Assessment", assessment)
    payload = json.dumps(st.session_state.records, indent=2, ensure_ascii=False)
    st.download_button("Download evidence register (JSON)", payload,
                       file_name="sentinelaid_evidence_register.json",
                       mime="application/json")
