"""Urdu and Arabic briefs. The brief's own words (headings, labels, notes) are written in the chosen language;
statements quoted from reports stay in their original words, since a machine translation of evidence could change
what a source said. Arabic and Urdu read right to left, so the Markdown, Word and PDF copies are marked RTL."""

from __future__ import annotations

import re
from typing import Dict

T: Dict[str, Dict[str, str]] = {
    "ur": {
        "Situation brief": "صورتحال کا خلاصہ",
        "## Figures": "## اعداد و شمار",
        "## Needs mentioned": "## بتائی گئی ضروریات",
        "## Timeline": "## واقعات کی ترتیب",
        "## Statements and their sources": "## بیانات اور ان کے ذرائع (اصل الفاظ میں)",
        "## Not known": "## جو معلوم نہیں",
        "## Check the dates": "## تاریخیں دیکھیں",
        "| Sector | Figure | Range | Independent sources | Confidence |":
            "| شعبہ | عدد | حد | آزاد ذرائع | اعتماد |",
        "corroborated": "تصدیق شدہ", "single source": "ایک ذریعہ",
        "food": "خوراک", "health": "صحت", "water sanitation": "پانی و صفائی", "shelter": "پناہ",
        "protection": "تحفظ", "education": "تعلیم", "access": "رسائی",
        "people": "افراد", "persons": "افراد", "children": "بچے", "families": "خاندان", "households": "گھرانے",
        "displaced": "بے گھر", "dead": "ہلاک", "killed": "ہلاک", "injured": "زخمی", "cases": "کیس",
        "refugees": "پناہ گزین",
        "_based": "محقق کی دی ہوئی {n} عوامی رپورٹس پر مبنی۔ اعداد ذرائع کے درمیان حد کی صورت میں دیے گئے ہیں؛ "
                  "ایک ہی رپورٹ کی نقلیں ایک بار گنی گئی ہیں۔",
        "_of": "{n} میں سے {k} رپورٹس", "_to": "سے", "_nofig": "{s} کے لیے کوئی عدد نہیں ملا",
        "_one": "{fig} ({s}) صرف ایک ذریعے پر ہے: {src}", "_old": "{src}: {d} دن پرانی",
        "_end": "یہ تحقیق کے لیے تیار کیا گیا ہے، عملی جائزہ نہیں؛ اسے شائع کرنا محقق کا فیصلہ ہے۔",
    },
    "ar": {
        "Situation brief": "موجز الوضع",
        "## Figures": "## الأرقام",
        "## Needs mentioned": "## الاحتياجات المذكورة",
        "## Timeline": "## التسلسل الزمني",
        "## Statements and their sources": "## التصريحات ومصادرها (بكلماتها الأصلية)",
        "## Not known": "## ما ليس معروفًا",
        "## Check the dates": "## تحقّق من التواريخ",
        "| Sector | Figure | Range | Independent sources | Confidence |":
            "| القطاع | الرقم | النطاق | مصادر مستقلة | الثقة |",
        "corroborated": "مؤكَّد", "single source": "مصدر واحد",
        "food": "الغذاء", "health": "الصحة", "water sanitation": "المياه والصرف الصحي", "shelter": "المأوى",
        "protection": "الحماية", "education": "التعليم", "access": "الوصول",
        "people": "أشخاص", "persons": "أشخاص", "children": "أطفال", "families": "أسر", "households": "أُسر",
        "displaced": "نازحون", "dead": "قتلى", "killed": "قتلى", "injured": "جرحى", "cases": "حالات",
        "refugees": "لاجئون",
        "_based": "يستند إلى {n} تقارير عامة قدّمها الباحث. تُعرض الأرقام كنطاقات بين المصادر؛ "
                  "وتُحتسب نسخ التقرير نفسه مرة واحدة.",
        "_of": "{k} من {n} تقارير", "_to": "إلى", "_nofig": "لا توجد أرقام عن {s}",
        "_one": "{fig} ({s}) يستند إلى مصدر واحد: {src}", "_old": "{src}: عمره {d} يومًا",
        "_end": "أُعدّ لأغراض البحث، وليس تقييمًا تشغيليًا؛ ونشره قرار الباحث.",
    },
}


def localise(md: str, lang: str) -> str:
    if lang not in T:
        return md
    t = T[lang]
    word = lambda w: t.get(w.strip().lower(), w.strip())  # noqa: E731
    out = []
    section = ""
    for line in md.splitlines():
        if line.startswith("## "):
            section = line
            out.append(t.get(line, line))
            continue
        if line.startswith("# "):
            title = line[2:]
            out.append("# " + t.get(title, title))
            continue
        m = re.match(r"Based on (\d+) public reports", line)
        if m:
            out.append(t["_based"].format(n=m.group(1)))
            continue
        if line.startswith("Prepared for research."):
            out.append(t["_end"])
            continue
        if line in t:
            out.append(t[line])
            continue
        if section == "## Figures" and line.startswith("| ") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            cells[0], cells[1], cells[4] = word(cells[0]), word(cells[1]), word(cells[4])
            cells[2] = cells[2].replace(" to ", f" {t['_to']} ")
            out.append("| " + " | ".join(cells) + " |")
            continue
        if section == "## Needs mentioned":
            m = re.match(r"- (.+): (\d+) of (\d+) reports", line)
            if m:
                out.append(f"- {word(m.group(1))}: {t['_of'].format(k=m.group(2), n=m.group(3))}")
                continue
        if section == "## Not known":
            m = re.match(r"- no figures found for (.+)", line)
            if m:
                out.append("- " + t["_nofig"].format(s=word(m.group(1))))
                continue
            m = re.match(r"- (.+?) \((.+?)\) rests on one source: (.+)", line)
            if m:
                out.append("- " + t["_one"].format(fig=word(m.group(1)), s=word(m.group(2)), src=m.group(3)))
                continue
        if section == "## Check the dates":
            m = re.match(r"- (.+): (\d+) days old", line)
            if m:
                out.append("- " + t["_old"].format(src=m.group(1), d=m.group(2)))
                continue
        out.append(line)
    return "\n".join(out) + "\n"


def html(md: str, lang: str) -> str:
    """A right-to-left HTML copy for reading in a browser or printing."""
    import html as H

    body = []
    for line in md.splitlines():
        e = H.escape(line)
        if line.startswith("# "):
            body.append(f"<h1>{H.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            body.append(f"<h2>{H.escape(line[3:])}</h2>")
        elif line.startswith("|---"):
            continue
        elif line.startswith("| "):
            body.append("<tr>" + "".join(f"<td>{H.escape(c.strip())}</td>" for c in line.strip('|').split('|')) + "</tr>")
        elif line.startswith("- "):
            body.append(f"<li>{H.escape(line[2:])}</li>")
        elif line:
            body.append(f"<p>{e}</p>")
    inner = "\n".join(body)
    inner = re.sub(r"((?:<tr>.*</tr>\n?)+)", r"<table>\1</table>", inner)
    inner = re.sub(r"((?:<li>.*</li>\n?)+)", r"<ul>\1</ul>", inner)
    font = "'Noto Nastaliq Urdu','Jameel Noori Nastaleeq',serif" if lang == "ur" else "'Noto Naskh Arabic',serif"
    return (f'<!doctype html><html lang="{lang}" dir="rtl"><meta charset="utf-8"><title>brief</title><style>'
            f"body{{font-family:{font};max-width:860px;margin:2em auto;line-height:2;padding:0 1em}}"
            "table{border-collapse:collapse}td{border:1px solid #bbb;padding:.3em .6em}"
            "li{direction:auto;unicode-bidi:plaintext}h1{color:#1F5AA6}h2{border-bottom:3px solid #F2B705}"
            f"</style><body>{inner}</body></html>")
