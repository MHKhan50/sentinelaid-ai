"""Code-only evidence tools for a researcher's situation brief, from public reports the researcher supplies: claims
with numbers, how many independent sources stand behind each, copies counted once, old or re-dated reports,
number ranges instead of single figures, a timeline, needs by sector, what is not known, and a brief in which every
sentence carries its source.

Research use only. Nothing here locates people, follows movements or advises on operations; names of private
people and contact details are masked.
"""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional

SECTORS = {
    "food": r"food|hunger|famine|malnutrition|ration|ipc",
    "health": r"health|hospital|clinic|cholera|disease|medical|injur|vaccin",
    "water_sanitation": r"water|sanitation|wash\b|latrine|sewage",
    "shelter": r"shelter|displac|tent|camp|homeless|housing",
    "protection": r"protection|child(ren)? (separated|unaccompanied)|gender-based|gbv|detention",
    "education": r"school|education|classroom|teacher",
    "access": r"access|blocked|checkpoint|road closed|convoy|aid delivery",
}
NUM = re.compile(
    r"(\d[\d,]*(?:\.\d+)?)\s*(million|thousand|m\b|k\b)?\s*(?:[a-z-]+\s+){0,2}?(people|persons|children|families|households|"
    r"displaced|dead|killed|injured|cases|refugees)",
    re.I,
)
DATE = re.compile(
    r"\b(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|"
    r"December) (\d{4})\b|\b(\d{4})-(\d{2})-(\d{2})\b"
)
MONTHS = {
    m: i
    for i, m in enumerate(
        [
            "january",
            "february",
            "march",
            "april",
            "may",
            "june",
            "july",
            "august",
            "september",
            "october",
            "november",
            "december",
        ],
        1,
    )
}


def read_reports(path: Path) -> List[Dict]:
    """CSV or JSON of reports: source, date (YYYY-MM-DD), url, text."""
    p = Path(path)
    if p.suffix.lower() == ".json":
        rows = json.loads(p.read_text(encoding="utf-8"))
    else:
        with open(p, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    for r in rows:
        r["date"] = str(r.get("date", ""))[:10]
    return rows


DAY_LIKE = re.compile(r"\d{4}-\d{2}-\d{2}|\d{1,2}[-/ ]\d{1,2}[-/ ]\d{2,4}")
PRIVATE_NAMES: List[str] = []          # names of civilians to hide, set from --names
COORD = re.compile(r"-?\d{1,3}\.\d{3,}\s*°?\s*[NSns]?\s*,\s*-?\d{1,3}\.\d{3,}\s*°?\s*[EWew]?")
DMS = re.compile(r"\d{1,3}°\s*\d{1,2}[′']\s*(?:\d{1,2}(?:\.\d+)?[″\"])?\s*[NS][, ]+\d{1,3}°\s*\d{1,2}[′']\s*"
                 r"(?:\d{1,2}(?:\.\d+)?[″\"])?\s*[EW]")
MGRS = re.compile(r"\b\d{1,2}[C-HJ-NP-X]\s?[A-HJ-NP-Z]{2}\s?\d{4,10}\b")
STREET = re.compile(r"\b\d{1,4}\s+[A-Z][a-z]+(?:\s[A-Z][a-z]+)*\s(?:Street|St|Road|Rd|Avenue|Ave|Lane|Way)\b")
PHOTO = re.compile(r"(<img[^>]*>|https?://\S+\.(?:jpe?g|png|webp|heic)\b|\b\S+\.(?:jpe?g|png|heic)\b)", re.I)


def mask(text: str) -> str:
    """Hides what could endanger people: emails, phone numbers, exact coordinates and grid references, street
    addresses, photo files and links, and the names of civilians given with --names."""
    text = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[email]", text)
    text = re.sub(r"\+?\d[\d ()-]{8,}\d",
                  lambda m: m.group(0) if DAY_LIKE.fullmatch(m.group(0).strip()) or
                  sum(ch.isdigit() for ch in m.group(0)) < 9 else "[phone]", text)
    text = DMS.sub("[exact location removed]", COORD.sub("[exact location removed]", text))
    text = MGRS.sub("[grid reference removed]", text)
    text = STREET.sub("[address removed]", text)
    text = PHOTO.sub("[photo removed]", text)
    for n in PRIVATE_NAMES:
        if n.strip():
            text = re.sub(r"\b" + re.escape(n.strip()) + r"\b", "[name]", text, flags=re.I)
    return text


def sentences(text: str) -> List[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?؟۔])\s+", " ".join(text.split())) if len(s.strip()) > 20]


def _num(m) -> float:
    v = float(m.group(1).replace(",", ""))
    mult = (m.group(2) or "").lower()
    return v * (1e6 if mult in ("million", "m") else 1e3 if mult in ("thousand", "k") else 1)


def claims(reports: List[Dict]) -> List[Dict]:
    """Sentences that state a count (people displaced, cases, deaths...), one row per figure, with the source."""
    from . import figures_ml, lexicon

    ml_sector = {"medical": "health", "water": "water_sanitation", "food": "food", "shelter": "shelter",
                 "transport": "access"}
    out = []
    for r in reports:
        for s in sentences(r.get("text", "")):
            if not s.isascii():                 # Arabic, Persian, Urdu, Turkish, Russian, Ukrainian, French...
                for f in figures_ml.figures(s):
                    need = next((ml_sector[n] for n in lexicon.needs(s) if n in ml_sector), "general")
                    out.append({"what": f["what"], "value": f["value"], "sentence": mask(s)[:300],
                                "source": r.get("source", ""), "url": r.get("url", ""), "date": r.get("date", ""),
                                "sector": need, "language_read": lexicon.script(s)})
                if not re.search(r"[A-Za-z]{4,} [A-Za-z]{4,}", s):
                    continue
            for m in NUM.finditer(s):
                out.append(
                    {
                        "what": m.group(3).lower(),
                        "value": _num(m),
                        "sentence": mask(s)[:300],
                        "source": r.get("source", ""),
                        "url": r.get("url", ""),
                        "date": r.get("date", ""),
                        "sector": next((k for k, rx in SECTORS.items() if re.search(rx, s, re.I)), "general"),
                    }
                )
    return out


def _shingles(t: str, k: int = 5) -> set:
    w = re.findall(r"\w+", t.lower())
    return {" ".join(w[i : i + k]) for i in range(max(1, len(w) - k + 1))}


def copies(reports: List[Dict], threshold: float = 0.4) -> Dict[str, str]:
    """Reports that largely repeat another one's wording count as the same source: maps source -> origin."""
    origin = {}
    rs = sorted(reports, key=lambda r: r.get("date", ""))
    for i, r in enumerate(rs):
        a = _shingles(r.get("text", ""))
        for earlier in rs[:i]:
            b = _shingles(earlier.get("text", ""))
            if a and b and len(a & b) / min(len(a), len(b)) >= threshold and earlier["source"] != r["source"]:
                origin[r["source"]] = origin.get(earlier["source"], earlier["source"])
                break
    return origin


def figure_ranges(cl: List[Dict], reports: List[Dict]) -> List[Dict]:
    """For each kind of figure and sector: the range across independent sources, and how many stand behind it."""
    origin = copies(reports)
    g = defaultdict(list)
    for c in cl:
        g[(c["sector"], c["what"])].append(c)
    out = []
    for (sector, what), rows in g.items():
        indep = {origin.get(r["source"], r["source"]) for r in rows}
        vals = [r["value"] for r in rows]
        conf = "corroborated" if len(indep) >= 2 else "single source"
        out.append(
            {
                "sector": sector,
                "figure": what,
                "low": min(vals),
                "high": max(vals),
                "independent_sources": len(indep),
                "reports": len(rows),
                "confidence": conf,
                "sources": sorted({r["source"] for r in rows}),
            }
        )
    return sorted(out, key=lambda x: (-x["independent_sources"], x["sector"]))


def stale(reports: List[Dict], today: Optional[date] = None, days: int = 30) -> List[str]:
    """Reports older than `days`, and reports whose text names a date much older than their own date."""
    today = today or date.today()
    out = []
    for r in reports:
        try:
            d = date.fromisoformat(r["date"])
        except ValueError:
            out.append(f"{r.get('source')}: no readable date")
            continue
        if (today - d).days > days:
            out.append(f"{r.get('source')}: {(today - d).days} days old")
        for m in DATE.finditer(r.get("text", "")):
            try:
                inner = (
                    date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
                    if m.group(1)
                    else date(int(m.group(4)), int(m.group(5)), int(m.group(6)))
                )
            except (ValueError, KeyError):
                continue
            if (d - inner).days > 180:
                out.append(f"{r.get('source')}: describes {inner.isoformat()}, may be old content re-shared")
                break
    return out


def timeline(reports: List[Dict]) -> List[Dict]:
    rows = []
    for r in reports:
        for s in sentences(r.get("text", "")):
            m = DATE.search(s)
            if m:
                try:
                    d = (
                        date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
                        if m.group(1)
                        else date(int(m.group(4)), int(m.group(5)), int(m.group(6)))
                    )
                except (ValueError, KeyError):
                    continue
                rows.append({"date": d.isoformat(), "event": mask(s)[:240], "source": r.get("source", "")})
    return sorted(rows, key=lambda x: x["date"])


def unknowns(ranges: List[Dict]) -> List[str]:
    """What the brief cannot say: sectors with no figures, and figures resting on a single source."""
    have = {r["sector"] for r in ranges}
    out = [f"no figures found for {s.replace('_', ' ')}" for s in SECTORS if s not in have]
    out += [
        f"{r['figure']} ({r['sector'].replace('_', ' ')}) rests on one source: {', '.join(r['sources'])}"
        for r in ranges
        if r["confidence"] == "single source"
    ]
    return out


def brief(reports: List[Dict], title: str = "Situation brief", today: Optional[date] = None) -> str:
    cl = claims(reports)
    rg = figure_ranges(cl, reports)
    lines = [
        f"# {title}",
        "",
        f"Based on {len(reports)} public reports supplied by the researcher. Figures are given "
        "as ranges across sources; copies of the same report count once.",
        "",
        "## Figures",
        "",
        "| Sector | Figure | Range | Independent sources | Confidence |",
        "|---|---|---|---|---|",
    ]
    for r in rg:
        rng = f"{r['low']:,.0f}" if r["low"] == r["high"] else f"{r['low']:,.0f} to {r['high']:,.0f}"
        lines.append(
            f"| {r['sector'].replace('_', ' ')} | {r['figure']} | {rng} | {r['independent_sources']} | "
            f"{r['confidence']} |"
        )
    ns = needs_summary(reports)
    lines += ["", "## Needs mentioned", ""] + [
        f"- {k.replace('_', ' ')}: {v} of {len(reports)} reports" for k, v in ns.items() if v
    ]
    tl = timeline(reports)
    if tl:
        lines += ["", "## Timeline", ""] + [f"- {t['date']}: {t['event']} ({t['source']})" for t in tl[:20]]
    lines += ["", "## Statements and their sources", ""]
    for c in cl[:30]:
        lines.append(f"- {c['sentence']} [{c['source']}{', ' + c['url'] if c['url'] else ''}]")
    lines += ["", "## Not known", ""] + [f"- {u}" for u in unknowns(rg)]
    st = stale(reports, today)
    if st:
        lines += ["", "## Check the dates", ""] + [f"- {x}" for x in st]
    lines += [
        "",
        "Prepared for research. It is not an operational assessment; publishing it is the researcher's decision.",
    ]
    return "\n".join(lines) + "\n"


def to_docx(markdown: str, path: Path) -> None:
    from docx import Document

    doc = Document()
    for line in markdown.splitlines():
        if line.startswith("# "):
            doc.add_heading(line[2:], 1)
        elif line.startswith("## "):
            doc.add_heading(line[3:], 2)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:], style="List Bullet")
        elif line.startswith("|") and not line.startswith("|---"):
            doc.add_paragraph(" · ".join(c.strip() for c in line.strip("|").split("|")))
        elif line.strip():
            doc.add_paragraph(line)
    doc.save(str(path))


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def read_document(path: Path, source: str = "", day: str = "") -> Dict:
    """One report from a PDF, a saved web page (.html) or a text file the researcher supplies."""
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        text = "\n".join(page.extract_text() or "" for page in PdfReader(str(p)).pages)
    else:
        text = p.read_text(encoding="utf-8", errors="replace")
        if p.suffix.lower() in (".html", ".htm"):
            text = re.sub(r"(?is)<(script|style).*?</\1>", " ", text)
            text = re.sub(r"<[^>]+>", " ", text)
    return {"source": source or p.stem, "date": day, "url": "", "text": " ".join(text.split())}


def needs_summary(reports: List[Dict]) -> Dict[str, int]:
    """How many reports mention each sector of need (food, health, shelter...)."""
    out = {}
    for s, rx in SECTORS.items():
        out[s] = sum(1 for r in reports if re.search(rx, r.get("text", ""), re.I))
    return out


def to_pdf(markdown: str, path: Path) -> None:
    from xml.sax.saxutils import escape

    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    st = getSampleStyleSheet()
    flow = []
    for line in markdown.splitlines():
        if line.startswith("# "):
            flow.append(Paragraph(escape(line[2:]), st["Title"]))
        elif line.startswith("## "):
            flow.append(Paragraph(escape(line[3:]), st["Heading2"]))
        elif line.startswith("|---"):
            continue
        elif line.startswith("|"):
            flow.append(Paragraph(escape(" · ".join(c.strip() for c in line.strip("|").split("|"))), st["BodyText"]))
        elif line.startswith("- "):
            flow.append(Paragraph("• " + escape(line[2:]), st["BodyText"]))
        elif line.strip():
            flow.append(Paragraph(escape(line), st["BodyText"]))
        else:
            flow.append(Spacer(1, 6))
    SimpleDocTemplate(str(path)).build(flow)
