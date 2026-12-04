# Research paper progress — Day 3

## Proposed subsection: Evidence register and provenance metadata
The prototype stores publisher, publication date, URL, author, summary, and reviewer notes. A deterministic rule-based assessment reports metadata presence and basic date/URL shape checks. The score is deliberately labelled metadata completeness, not credibility, reliability, or truth.

## Evaluation plan
- Measure missing-field detection on a small manually curated set of public reports.
- Report false positives from unusual but legitimate metadata formats.
- Have a human reviewer assess whether the register improves traceability.
- Do not infer factual accuracy from metadata scores.
