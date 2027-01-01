"""python -m sentinelaid.brief_cli reports.csv [--title "..."] [--docx] [--out out]   (columns: source,date,url,text)"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import brief_tools as B


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="sentinelaid.brief_cli")
    ap.add_argument("reports", type=Path, help="CSV/JSON of reports, or a folder of PDF, HTML and text files")
    ap.add_argument("--title", default="Situation brief")
    ap.add_argument("--docx", action="store_true", help="also write a Word copy (needs python-docx)")
    ap.add_argument("--pdf", action="store_true", help="also write a PDF copy")
    ap.add_argument("--out", type=Path, default=Path("out"))
    ap.add_argument("--lang", choices=["en", "ur", "ar"], default="en",
                    help="language of the brief's own words; quoted statements stay in their original words")
    ap.add_argument("--ihl", action="store_true", help="add ConflictLens's IHL principle tags (set CONFLICTLENS_CMD)")
    ap.add_argument("--research", type=Path, help="a MUAVİN deep research folder (papers.json): add related "
                    "papers as background reading")
    ap.add_argument("--names", type=Path, help="text file of civilians' names to hide, one per line")
    ap.add_argument("--ledger", type=Path, help="shared claims ledger (JSON) with ConflictLens and MENA verification")
    a = ap.parse_args(argv)
    if a.names:
        B.PRIVATE_NAMES[:] = [n.strip() for n in a.names.read_text(encoding="utf-8").splitlines() if n.strip()]
    if a.reports.is_dir():
        reports = [
            B.read_document(f)
            for f in sorted(a.reports.iterdir())
            if f.suffix.lower() in (".pdf", ".html", ".htm", ".txt")
        ]
    else:
        reports = B.read_reports(a.reports)
    md = B.brief(reports, a.title)
    if a.ihl:
        from . import ihl

        rows = ihl.tags(a.reports)
        if rows is None:
            print("IHL part skipped: ConflictLens is not set up (CONFLICTLENS_CMD)")
        else:
            md = md.rstrip("\n") + "\n" + ihl.markdown(rows)
    if a.research:
        from . import research_link as RL

        extra = RL.markdown(RL.related(RL.load(a.research), a.title + " " + " ".join(B.needs_summary(reports))),
                            "Background research (from MUAVİN's literature search)")
        md = md.rstrip("\n") + "\n" + extra
    a.out.mkdir(parents=True, exist_ok=True)
    if a.lang != "en":
        from . import languages as LG

        md = LG.localise(md, a.lang)
        (a.out / "brief.html").write_text(LG.html(md, a.lang), encoding="utf-8")
    (a.out / "brief.md").write_text(md, encoding="utf-8")
    cl = B.claims(reports)
    (a.out / "figures.json").write_text(json.dumps(B.figure_ranges(cl, reports), indent=1), encoding="utf-8")
    if a.ledger:
        from . import ledger as L

        origin = B.copies(reports)
        entries = [L.entry(c["sentence"], "SentinelAid", what=c["what"], date=c["date"], sources=[c["source"]],
                           links=[c["url"]] if c["url"] else [], low=c["value"], high=c["value"],
                           confidence="single source") for c in cl]
        merged = L.merge([], entries)
        for e in merged:                                    # corroborated when independent sources agree
            indep = {origin.get(s, s) for s in e["sources"]}
            if len(indep) >= 2:
                e["confidence"] = "corroborated"
                e["confidence_by_agent"]["SentinelAid"] = "corroborated"
        n = L.update(a.ledger, merged)
        print(f"ledger {a.ledger}: {n['claims']} claims, {n['new']} new, {n['joined']} joined with earlier ones, "
              f"{n['disagree']} where the tools disagree")
    if a.docx:
        B.to_docx(md, a.out / "brief.docx")
    if a.pdf:
        B.to_pdf(md, a.out / "brief.pdf")
    print(f"{len(reports)} reports, {len(cl)} figures; written to {a.out}/brief.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
