"""Evidence gaps: for which crises and indicators is recent, local humanitarian data missing?

Data: the HDX HAPI data-availability table (OCHA Centre for Humanitarian Data), which lists, for each location and
indicator, the admin level and the reference period of the data HAPI holds. A situation brief built from these data
can only be as local and as recent as they are.

Measures: for each country and indicator, the share of the country's districts (admin-2 units in the
baseline-population table) that have district-level data; per indicator, how many countries have any data and how
many have district-level data. The table carries no reference dates, so data age is not measured here.
The raw table is saved first.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import urllib.parse
import urllib.request

import pandas as pd

BASE = "https://hapi.humdata.org/api/v2/"
APP = base64.b64encode(b"masmatix-research:muzammal@masmatixinnovations.co.uk").decode()
PATHS = ["metadata/data-availability", "metadata/data_availability"]


def fetch(path, limit=10000):
    rows, off = [], 0
    while True:
        q = urllib.parse.urlencode({"output_format": "json", "limit": limit, "offset": off, "app_identifier": APP})
        with urllib.request.urlopen(BASE + path + "?" + q, timeout=300) as r:
            d = json.loads(r.read()).get("data", [])
        rows += d
        if len(d) < limit:
            return pd.DataFrame(rows)
        off += limit


def get(out):
    os.makedirs(out, exist_ok=True)
    for p in PATHS:
        try:
            df = fetch(p)
            if len(df):
                df.to_csv(os.path.join(out, "raw_availability.csv"), index=False)
                print(p, df.shape, list(df.columns), flush=True)
                return df
        except Exception as e:  # noqa: BLE001
            print("failed", p, e, flush=True)
    raise SystemExit("availability table not found")


def run(df: pd.DataFrame, out: str, now=None) -> dict:
    """Coverage of each indicator by location and admin level. The availability table lists which admin units each
    indicator covers (it has no reference dates), so gaps are measured as coverage: for each country, the share of its
    districts (the admin-2 units in the baseline-population table) that have district-level data for each indicator."""
    os.makedirs(out, exist_ok=True)
    d = df.copy()
    d["admin_level"] = pd.to_numeric(d["admin_level"], errors="coerce").fillna(0).astype(int)
    ind = "subcategory" if "subcategory" in d else "category"
    base = d[(d[ind] == "baseline-population") & (d.admin_level == 2)].groupby("location_code").admin2_code.nunique()
    cov = (
        d[d.admin_level == 2]
        .groupby(["location_code", ind])
        .admin2_code.nunique()
        .unstack(fill_value=0)
        .reindex(base.index, fill_value=0)
    )
    share = cov.div(base, axis=0).clip(upper=1.0)
    best = d.groupby(["location_code", ind]).admin_level.max().unstack()
    indicators = [c for c in share.columns if c != "baseline-population"]
    share = share[indicators]
    share.round(3).to_csv(os.path.join(out, "district_coverage.csv"))
    best.to_csv(os.path.join(out, "best_admin_level.csv"))
    locs = sorted(d.location_code.unique())
    per_ind = []
    for c in indicators:
        lv = best[c].reindex(locs) if c in best else pd.Series(index=locs, dtype=float)
        per_ind.append(
            {
                "indicator": c,
                "locations_with_any_data": int(lv.notna().sum()),
                "locations_with_district_data": int((lv >= 2).sum()),
                "median_district_coverage": float(share[c].median()),
                "countries_full_district_coverage": int((share[c] >= 0.95).sum()),
            }
        )
    per_ind = sorted(per_ind, key=lambda r: -r["median_district_coverage"])
    # countries with a humanitarian response (they have humanitarian-needs data at any level)
    hrp = sorted(set(d[d[ind] == "humanitarian-needs"].location_code) & set(share.index))
    sh = share.loc[hrp]
    hrp_rows = [
        {
            "indicator": c,
            "median_district_coverage": float(sh[c].median()),
            "countries_over_90pct": int((sh[c] >= 0.9).sum()),
            "countries_zero": int((sh[c] == 0).sum()),
        }
        for c in indicators
    ]
    sh.round(3).to_csv(os.path.join(out, "district_coverage_response_countries.csv"))
    res = {
        "locations": len(locs),
        "locations_with_district_baseline": int(len(base)),
        "districts": int(base.sum()),
        "indicators": indicators,
        "per_indicator": per_ind,
        "response_countries": hrp,
        "per_indicator_response_countries": sorted(hrp_rows, key=lambda r: -r["median_district_coverage"]),
        "per_location_mean_coverage": share.mean(axis=1).round(3).sort_values().to_dict(),
    }
    with open(os.path.join(out, "summary.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(pd.DataFrame(per_ind).to_string(), flush=True)
    return res


def figure(out: str, path: str):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap

    f = os.path.join(out, "district_coverage_response_countries.csv")
    s = pd.read_csv(f if os.path.exists(f) else os.path.join(out, "district_coverage.csv"), index_col=0)
    s = s[s.mean().sort_values(ascending=False).index]
    s = s.loc[s.mean(axis=1).sort_values(ascending=False).index]
    cmap = ListedColormap(["#d62728", "#f2c12e", "#7cc47c", "#1f5fbf"])
    norm = BoundaryNorm([0, 0.1, 0.5, 0.9, 1.0001], cmap.N)
    fig, ax = plt.subplots(figsize=(3.0 + 0.6 * s.shape[1], 1.4 + 0.28 * s.shape[0]))
    im = ax.imshow(s.to_numpy(), aspect="auto", cmap=cmap, norm=norm)
    ax.set_xticks(range(s.shape[1]))
    ax.set_xticklabels([c.replace("-", " ") for c in s.columns], rotation=45, ha="right")
    ax.set_yticks(range(s.shape[0]))
    ax.set_yticklabels(s.index)
    ax.set_title(
        "Countries with a humanitarian response: share of districts\nwith district-level data, by indicator (HDX HAPI)",
        fontsize=10,
    )
    cb = fig.colorbar(im, ax=ax, fraction=0.03, ticks=[0.05, 0.3, 0.7, 0.95])
    cb.ax.set_yticklabels(["under 10%", "10-50%", "50-90%", "90% or more"])
    fig.tight_layout()
    fig.savefig(path, dpi=160)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="gaps_study/results")
    ap.add_argument("--raw", default=None)
    a = ap.parse_args()
    df = pd.read_csv(a.raw) if a.raw else get(a.out)
    try:
        run(df, a.out)
        figure(a.out, os.path.join(a.out, "evidence_gaps.png"))
    except Exception as e:  # noqa: BLE001
        print("analysis failed; raw table saved:", repr(e), flush=True)


if __name__ == "__main__":
    main()
