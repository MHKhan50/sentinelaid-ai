import sys
from pathlib import Path

from sentinelaid import brief_cli, ihl

ROOT = Path(__file__).resolve().parents[1]
FAKE = '''import json, pathlib, sys
a = sys.argv[1:]
out = pathlib.Path(a[a.index("--out") + 1])
(out / "principles.json").write_text(json.dumps([{"claim": "Shelling hit a market with civilians",
                                                   "principles": ["distinction"]}]))
'''


def test_ihl_tags_from_conflictlens_are_added(tmp_path, monkeypatch):
    fake = tmp_path / "cl.py"
    fake.write_text(FAKE)
    monkeypatch.setenv("CONFLICTLENS_CMD", f"{sys.executable} {fake}")
    brief_cli.main([str(ROOT / "data"), "--ihl", "--out", str(tmp_path / "o")])
    md = (tmp_path / "o" / "brief.md").read_text(encoding="utf-8")
    assert "IHL principles to look at" in md and "distinction: 1 claim" in md and "not findings" in md
    assert ihl.tags(ROOT / "data", "no-such-program-xyz") is None
