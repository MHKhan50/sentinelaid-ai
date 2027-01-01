import json
from pathlib import Path

from sentinelaid import brief_cli

ROOT = Path(__file__).resolve().parents[1]


def test_brief_adds_background_research(tmp_path):
    (tmp_path / "r").mkdir()
    (tmp_path / "r" / "papers.json").write_text(json.dumps({"papers": [
        {"title": "Water supply interruption and cholera in displacement settings", "year": 2022, "doi": "10.1/w"},
        {"title": "Stock markets", "year": 2020, "doi": "10.1/x"}]}))
    brief_cli.main([str(ROOT / "data"), "--title", "Water and health situation", "--research", str(tmp_path / "r"),
                    "--out", str(tmp_path / "o")])
    md = (tmp_path / "o" / "brief.md").read_text(encoding="utf-8")
    assert "Background research" in md and "10.1/w" in md and "Stock markets" not in md
