import json
import streamlit as st
from gap_analysis import analyze_gaps

st.set_page_config(page_title="SentinelAid AI — Response Gap Analysis", layout="wide")
st.title("SentinelAid AI — Humanitarian Response Gap Analysis")
st.caption("Aggregate decision-support prototype. Validate estimates with humanitarian experts.")

sample = [
    {"category": "Clean water", "people_in_need": 12000, "people_reached": 7600},
    {"category": "Emergency shelter", "people_in_need": 8500, "people_reached": 4100},
    {"category": "Healthcare access", "people_in_need": 6000, "people_reached": 5200},
]
if "gap_rows" not in st.session_state:
    st.session_state.gap_rows = sample

st.write("Enter broad service categories and aggregate estimates. Do not enter personal data or precise sensitive locations.")
with st.form("gap_form"):
    category = st.text_input("Service category", placeholder="e.g. Food assistance")
    need = st.number_input("Estimated people in need", min_value=0, step=100)
    reached = st.number_input("People reportedly reached", min_value=0, step=100)
    add = st.form_submit_button("Add category")
    if add:
        st.session_state.gap_rows.append({
            "category": category, "people_in_need": int(need), "people_reached": int(reached)
        })

try:
    results = analyze_gaps(st.session_state.gap_rows)
    st.subheader("Estimated service gaps")
    st.dataframe(results, use_container_width=True)
    st.download_button("Download gap analysis JSON",
        json.dumps({"results": results, "limitations": "Estimates require human validation."}, indent=2),
        "sentinelaid_response_gaps.json", "application/json")
except ValueError as exc:
    st.error(str(exc))
