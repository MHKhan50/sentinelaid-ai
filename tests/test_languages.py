from pathlib import Path

from sentinelaid import brief_cli

ROOT = Path(__file__).resolve().parents[1]


def test_urdu_and_arabic_briefs_keep_quotes_original(tmp_path):
    for lang, head in (("ur", "## اعداد و شمار"), ("ar", "## الأرقام")):
        out = tmp_path / lang
        brief_cli.main([str(ROOT / "data"), "--title", "Situation brief", "--lang", lang, "--out", str(out)])
        md = (out / "brief.md").read_text(encoding="utf-8")
        en = (ROOT / "examples" / "expected_brief.md").read_text(encoding="utf-8")
        assert head in md and "## Figures" not in md and "Prepared for research" not in md
        quotes = [x for x in en.split("## Timeline")[1].split("##")[0].splitlines() if x.startswith("- ")]
        assert quotes and all(q in md for q in quotes)
        assert 'dir="rtl"' in (out / "brief.html").read_text(encoding="utf-8")
