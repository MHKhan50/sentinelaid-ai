"""The data-coverage paragraph a situation brief should carry (study finding 4).

    python -m sentinelaid.coverage SDN [--lang en]

From the study's committed table (gaps_study/results/district_coverage.csv: share of a country's districts with
district-level HDX HAPI data, per indicator), it writes which evidence a brief for that country can rest on at
district level, which only partly, and which not at all, so that a missing alarm is not read as a calm district.
The table is one snapshot (12 December 2026); the paragraph says so.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict

TABLE = Path(__file__).resolve().parents[1] / "gaps_study" / "results" / "district_coverage.csv"
NAMES = {
    "conflict-events": "conflict events",
    "food-prices-market-monitor": "market food prices",
    "food-security": "food security (IPC)",
    "hazards-rainfall": "rainfall hazards",
    "humanitarian-needs": "humanitarian needs",
    "idps": "displacement (IDPs)",
    "operational-presence": "who is working where (3W)",
}


def load(path=TABLE) -> Dict[str, Dict[str, float]]:
    with open(path, newline="") as fh:
        return {r.pop("location_code"): {k: float(v) for k, v in r.items()} for r in csv.DictReader(fh)}


def paragraph(country: str, table: Dict[str, Dict[str, float]]) -> str:
    c = country.upper()
    if c not in table:
        return (
            f"No district list for {c} in HDX HAPI (snapshot 12 Dec 2026), so district coverage cannot be "
            "stated. Treat every district-level statement in this brief as unsupported unless a source is cited."
        )
    row = table[c]
    full = [NAMES[k] for k, v in row.items() if v >= 0.9]
    part = [f"{NAMES[k]} ({v:.0%} of districts)" for k, v in row.items() if 0 < v < 0.9]
    none = [NAMES[k] for k, v in row.items() if v == 0]
    out = [f"Evidence coverage for {c} (HDX HAPI, snapshot 12 Dec 2026):"]
    out.append("- District-level data for most districts: " + (", ".join(full) or "none") + ".")
    if part:
        out.append("- Only some districts: " + ", ".join(part) + ".")
    if none:
        out.append(
            "- No district-level data: " + ", ".join(none) + ". Silence on these in a district is a gap in "
            "the data, not evidence that the district is calm."
        )
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sentinelaid.coverage")
    ap.add_argument("country", help="ISO3 code, e.g. SDN")
    a = ap.parse_args(argv)
    text = paragraph(a.country, load())
    print(text)
    return text


if __name__ == "__main__":
    main()
