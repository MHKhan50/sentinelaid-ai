# SentinelAid AI — New Task 2 (2026-12-03)
## Humanitarian Response Gap Analysis

This increment compares assessed humanitarian needs with reported service coverage.
It highlights possible gaps for human review; it does **not** allocate real aid, identify sensitive locations, or make security/military recommendations.

### Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

### Today's deliverable
- Enter needs and reported coverage by broad service category.
- Calculate transparent unmet-need estimates.
- Sort categories by estimated gap.
- Export the analysis as JSON.

Use aggregate, non-identifying data only. Estimates depend on the quality and comparability of inputs. Humanitarian professionals must validate results before operational use.
