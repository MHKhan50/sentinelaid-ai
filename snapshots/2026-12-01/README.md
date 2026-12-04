# SentinelAid AI — 1 Dec 2026 daily build
Humanitarian public-report analysis research prototype. Five local LLM stages produce structured claims, humanitarian needs, civilian-protection concerns, evidence gaps, and a draft situation report.

## Run
```bash
ollama serve
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```
Use public or synthetic information only. Never enter personal identifiers, precise sensitive locations, troop positions, or operational military details. Outputs are unverified research hypotheses and require human review. Not for targeting or military decisions.

GitHub repository: `MHKhan50/sentinelaid-ai`
