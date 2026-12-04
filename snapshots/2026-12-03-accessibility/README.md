# SentinelAid AI — Task 3: Multilingual Public Information Accessibility

A new module for humanitarian communication teams: transform a reviewed public-information notice into a plain-language version in a selected language, while preserving key facts and surfacing terms that need human review.

This is an offline prototype using a small phrasebook, not a production translation engine. It must not be used for emergency instructions without qualified human review.

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

## Deliverables
- Plain-language simplification for English notices
- Phrasebook-based English-to-Urdu / English-to-Spanish draft translation
- Preservation checks for numbers, dates, URLs and named organisations
- Human-review flags for unsupported terms
- JSON export of source, draft and checks
