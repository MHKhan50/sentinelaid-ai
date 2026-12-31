"""python -m sentinelaid.brief_cli reports.csv [--title "..."] [--docx] [--out out]   (columns: source,date,url,text)"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import brief_tools as B


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="sentinelaid.brief_cli")
    ap.add_argument("reports", type=Path)
    ap.add_argument("--title", default="Situation brief")
    ap.add_argument("--docx", action="store_true", help="also write a Word copy (needs python-docx)")
    ap.add_argument("--out", type=Path, default=Path("out"))
    a = ap.parse_args(argv)
    reports = B.read_reports(a.reports)
    md = B.brief(reports, a.title)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "brief.md").write_text(md, encoding="utf-8")
    cl = B.claims(reports)
    (a.out / "figures.json").write_text(json.dumps(B.figure_ranges(cl, reports), indent=1), encoding="utf-8")
    if a.docx:
        B.to_docx(md, a.out / "brief.docx")
    print(f"{len(reports)} reports, {len(cl)} figures; written to {a.out}/brief.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
