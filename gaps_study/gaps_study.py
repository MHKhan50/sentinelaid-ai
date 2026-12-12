"""Evidence gaps: for which crises and indicators is recent, local humanitarian data missing?

Data: the HDX HAPI data-availability table (OCHA Centre for Humanitarian Data), which lists, for each location and
indicator, the admin level and the reference period of the data HAPI holds. A situation brief built from these data
can only be as local and as recent as they are.

Measures per indicator: number of locations covered, share with district-level (admin-2) data, and the age of the
latest data in months at the time of the run. Per location: how many indicators are older than 12 months.
The raw table is saved first.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import numpy as np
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
    now = pd.Timestamp(now or datetime.now(timezone.utc).date())
    d = df.copy()
    ind = "subcategory" if "subcategory" in d else ("category" if "category" in d else d.columns[0])
    end = next(c for c in ("reference_period_end", "reference_period_start") if c in d)
    d["end"] = pd.to_datetime(d[end], errors="coerce", utc=True).dt.tz_localize(None)
    d["level"] = pd.to_numeric(d.get("admin_level", 0), errors="coerce").fillna(0)
    g = d.groupby([ind, "location_code"]).agg(latest=("end", "max"), max_level=("level", "max")).reset_index()
    g["age_months"] = ((now - g.latest).dt.days / 30.44).round(1)
    per_ind = g.groupby(ind).agg(locations=("location_code", "nunique"),
                                 admin2_share=("max_level", lambda s: float((s >= 2).mean())),
                                 median_age_months=("age_months", "median"),
                                 stale_share=("age_months", lambda s: float((s > 12).mean()))).sort_values("stale_share")
    per_loc = g.groupby("location_code").agg(indicators=(ind, "nunique"),
                                             stale=("age_months", lambda s: int((s > 12).sum())),
                                             admin2=("max_level", lambda s: int((s >= 2).sum()))).sort_values("stale", ascending=False)
    per_ind.to_csv(os.path.join(out, "per_indicator.csv")); per_loc.to_csv(os.path.join(out, "per_location.csv"))
    g.to_csv(os.path.join(out, "indicator_location.csv"), index=False)
    res = {"run_date": str(now.date()), "indicator_field": ind, "indicators": int(g[ind].nunique()),
           "locations": int(g.location_code.nunique()), "pairs": int(len(g)),
           "share_pairs_older_than_12_months": float((g.age_months > 12).mean()),
           "share_pairs_with_admin2": float((g.max_level >= 2).mean()),
           "per_indicator": per_ind.round(3).reset_index().to_dict("records")}
    with open(os.path.join(out, "summary.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if k != "per_indicator"}, indent=1), flush=True)
    print(per_ind.round(2).to_string(), flush=True)
    return res


def figure(out: str, path: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    p = pd.read_csv(os.path.join(out, "per_indicator.csv")).sort_values("median_age_months")
    name = p.columns[0]
    fig, ax = plt.subplots(1, 2, figsize=(12, 0.38 * len(p) + 1.6), sharey=True)
    y = np.arange(len(p))
    ax[0].barh(y, p.median_age_months, color="#1f5fbf"); ax[0].axvline(12, color="#d62728", ls="--", lw=1.5)
    ax[0].set_yticks(y); ax[0].set_yticklabels(p[name].str.replace("_", " ")); ax[0].set_xlabel("Median age of latest data (months)")
    ax[1].barh(y, p.admin2_share, color="#7cc47c"); ax[1].set_xlim(0, 1); ax[1].set_xlabel("Share of locations with district-level data")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False); a.grid(axis="x", alpha=0.3)
    fig.tight_layout(); fig.savefig(path, dpi=160)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="gaps_study/results")
    ap.add_argument("--raw", default=None); a = ap.parse_args()
    df = pd.read_csv(a.raw) if a.raw else get(a.out)
    try:
        run(df, a.out); figure(a.out, os.path.join(a.out, "evidence_gaps.png"))
    except Exception as e:  # noqa: BLE001
        print("analysis failed; raw table saved:", repr(e), flush=True)


if __name__ == "__main__":
    main()
