from pathlib import Path

from sentinelaid import brief_cli

ROOT = Path(__file__).resolve().parents[1]


def test_example_brief(tmp_path):
    brief_cli.main([str(ROOT / "data"), "--title", "Fictional scenario", "--out", str(tmp_path)])
    assert (tmp_path / "brief.md").read_text().strip()
