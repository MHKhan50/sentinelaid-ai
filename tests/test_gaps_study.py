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


def _rows(country, districts, covered, indicator="idps", level=2):
    rows = [
        {
            "location_code": country,
            "admin2_code": f"{country}{a}",
            "admin_level": 2,
            "subcategory": "baseline-population",
        }
        for a in range(districts)
    ]
    rows += [
        {"location_code": country, "admin2_code": f"{country}{a}", "admin_level": level, "subcategory": indicator}
        for a in range(covered)
    ]
    return rows


def test_coverage_never_exceeds_one_and_is_per_country(tmp_path):
    rows = _rows("AFG", 4, 4) + _rows("AFG", 0, 6)  # duplicate and extra rows for the same districts
    rows += _rows("SOM", 5, 1)
    res = gs.run(pd.DataFrame(rows), str(tmp_path))
    cov = pd.read_csv(tmp_path / "district_coverage.csv", index_col=0)
    assert (cov.values <= 1.0).all()
    assert cov.loc["SOM", "idps"] == 0.2
    assert res["districts"] == 9


def test_country_without_district_baseline_is_not_scored_as_covered(tmp_path):
    rows = _rows("YEM", 3, 3) + [{"location_code": "SDN", "admin2_code": None, "admin_level": 1, "subcategory": "idps"}]
    res = gs.run(pd.DataFrame(rows), str(tmp_path))
    assert "SDN" not in res["per_location_mean_coverage"]
    best = pd.read_csv(tmp_path / "best_admin_level.csv", index_col=0)
    assert best.loc["SDN", "idps"] == 1
