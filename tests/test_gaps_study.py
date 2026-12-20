import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "gaps_study"))
import gaps_study as gs  # noqa: E402


def test_run(tmp_path):
    rows = []
    for a in range(10):
        rows.append(
            {"location_code": "YEM", "admin2_code": f"Y{a}", "admin_level": 2, "subcategory": "baseline-population"}
        )
        if a < 4:
            rows.append({"location_code": "YEM", "admin2_code": f"Y{a}", "admin_level": 2, "subcategory": "idps"})
        rows.append(
            {"location_code": "YEM", "admin2_code": f"Y{a}", "admin_level": 2, "subcategory": "humanitarian-needs"}
        )
    rows.append({"location_code": "SDN", "admin2_code": None, "admin_level": 1, "subcategory": "idps"})
    res = gs.run(pd.DataFrame(rows), str(tmp_path))
    r = {x["indicator"]: x for x in res["per_indicator_response_countries"]}
    assert r["idps"]["median_district_coverage"] == 0.4 and r["humanitarian-needs"]["median_district_coverage"] == 1.0
    assert res["response_countries"] == ["YEM"]
    gs.figure(str(tmp_path), str(tmp_path / "f.png"))
