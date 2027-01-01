"""The IHL part from ConflictLens: which principles (distinction, proportionality, precaution, medical protection,
humanitarian access) the reports' claims touch. ConflictLens runs as its own program (command in CONFLICTLENS_CMD,
for example `python -m conflict_lens.claims_cli`) on the same reports and writes principles.json. These are research
tags for the reader, never findings that a law was broken."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional


def tags(reports_path: Path, cmd: Optional[str] = None, timeout: int = 300) -> Optional[List[Dict]]:
    exe = (cmd or os.environ.get("CONFLICTLENS_CMD", "")).split()
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        try:
            r = subprocess.run([*exe, str(reports_path), "--out", tmp], capture_output=True, text=True,
                               timeout=timeout, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return None
        f = Path(tmp) / "principles.json"
        return json.loads(f.read_text(encoding="utf-8")) if r.returncode == 0 and f.exists() else None


def markdown(rows: List[Dict]) -> str:
    count = Counter(p for r in rows for p in r["principles"])
    lines = ["", "## IHL principles to look at (research tags from ConflictLens)", "",
             "Tags show which principle a reader may want to look at; they are not findings that a law was broken.", ""]
    lines += [f"- {k.replace('_', ' ')}: {v} claim(s)" for k, v in count.most_common()] or ["- none tagged"]
    lines += [""] + [f"- {r['claim']} ({', '.join(p.replace('_', ' ') for p in r['principles'])})" for r in rows[:15]]
    return "\n".join(lines) + "\n"
