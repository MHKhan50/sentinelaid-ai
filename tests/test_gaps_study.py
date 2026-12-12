import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "gaps_study"))
import gaps_study as gs  # noqa: E402


def test_run(tmp_path):
    df = pd.DataFrame({"category": ["a", "a", "a", "b", "b"], "subcategory": ["needs", "needs", "needs", "prices", "prices"],
                       "location_code": ["YEM", "YEM", "SDN", "YEM", "SDN"], "admin_level": [2, 1, 1, 2, 2],
                       "reference_period_start": ["2025-01-01"] * 5,
                       "reference_period_end": ["2025-12-31", "2024-12-31", "2023-12-31", "2026-11-30", "2026-10-31"]})
    res = gs.run(df, str(tmp_path), now="2026-12-12")
    pi = {r["subcategory"]: r for r in res["per_indicator"]}
    assert pi["needs"]["locations"] == 2 and pi["needs"]["stale_share"] == 0.5
    assert pi["prices"]["admin2_share"] == 1.0
    gs.figure(str(tmp_path), str(tmp_path / "f.png"))
