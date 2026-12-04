# SentinelAid AI — Day 3 Task Pack (2026-12-03)

A defensive, humanitarian-focused research prototype for organizing public humanitarian evidence.
This daily increment adds a transparent evidence register and a **metadata-based completeness score**.
It does not verify truth, identify targets, recommend military action, or process sensitive personal locations.

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```
Open the local URL printed by Streamlit.

## Today's task
1. Add evidence records with publisher, publication date, URL, author, and summary.
2. Calculate a transparent metadata completeness score.
3. Filter records with missing metadata for human review.
4. Export the evidence register as JSON.

**Important:** completeness is not source credibility or factual verification. Human review is required.
