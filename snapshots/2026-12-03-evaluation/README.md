# SentinelAid AI — Daily Task (2026-12-03)
## New module: Humanitarian Assessment Evaluation Bench

Build a reproducible evaluation harness for the existing SentinelAid assessment pipeline.
This does **not** perform crisis analysis itself. It evaluates a human-annotated set of
claims/needs against system predictions and reports precision, recall, F1, confusion
counts, and per-category results.

### Run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python evaluate.py --gold data/gold.jsonl --predictions data/predictions.jsonl --out reports/evaluation.json
pytest -q
```
The bundled dataset is entirely synthetic. Replace it only with de-identified,
public-interest research annotations and retain human review.

### JSONL schema
Each line: `{"id":"x1","category":"shelter","gold":"present","predicted":"present"}`
Labels are `present` or `absent`. Categories are user-defined.

### Deliverables
- `sentinelaid_eval/metrics.py`: confusion matrix and metrics
- `evaluate.py`: CLI evaluator and JSON report
- `data/`: small synthetic gold/prediction sample
- `tests/`: unit tests
- `TASK_TRACKER.md`: today's module and explicit exclusions
