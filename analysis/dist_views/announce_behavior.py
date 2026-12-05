#!/usr/bin/env python3
"""How much do people announce meals today, what TIR goes with it, and does it taper?
(broad bed, field, weighted to the reference population with weight_cal)

Per person, from the 5-min panels (2026-06-01 -> 10-07) and unannounced_field.py's detector:
  entries_per_day     carb entries (bins where announced COB rises)
  announced_frac      announced excursions / all meal-sized rises (announced + meal-like unannounced,
                      >= 40 mg/dL): the share the person entered carbs for
  acted_frac          the same, also counting a rise with a manual bolus within +-60 min of its
                      trough and no carb entry ('bolus only': the person acted, without carbs)
  groups              by fraction: rare < 0.25, partial 0.25-0.75, full >= 0.75; and by entries per
                      day: < 1, 1-3, >= 3
  drift               the same two quantities in four 32-day blocks; slope per 30 days by
                      least squares, and the share of people whose announcing falls by more
                      than a quarter of their own first-block level
Writes ~/.loop-eval/broad_bed/announce/{per_person.csv, summary.json}.
Run:  nice -n 10 python3 announce_behavior.py
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cohort_weights as CW                                  # noqa: E402
import unannounced_field as UF                               # noqa: E402

BED = Path(os.path.expanduser("~/.loop-eval/broad_bed"))
OUT = BED / "announce"
BLOCKS = 4


def _load(alias: str) -> pd.DataFrame:
    return pd.read_pickle(BED / "panels" / f"{alias}.pkl")


def person(alias: str) -> dict | None:
    UF.S.load = _load                                  # same detector, broad-bed panels
    try:
        f = UF.frame(alias); f["alias"] = alias
    except Exception:                                  # noqa: BLE001
        return None
    E = UF.excursions(f)
    n = f["n"]
    ok = np.isfinite(f["bg"]) & ~f["dis"]
    days = ok.sum() / 288
    if days < 30:
        return None
    blk = np.minimum((np.arange(n) * BLOCKS) // n, BLOCKS - 1)
    r = {"alias": alias, "days": days, "entries_per_day": f["carb"].sum() / (n / 288)}
    sub = []
    for e in E:
        s = e["cls"]
        if s == "unannounced":
            s = "nonmeal" if (e["c_compress"] or e["c_slow"] or e["c_low90"]) else "meal_like"
        sub.append((e["i"], s))
    S_ = pd.DataFrame(sub, columns=["i", "s"]) if sub else pd.DataFrame(columns=["i", "s"])
    # a meal bolus without a carb entry is still the person acting on the meal: count it apart
    mb = _load(alias).manual_bolus_u.fillna(0).to_numpy()
    mb = mb[:n] if len(mb) >= n else np.r_[mb, np.zeros(n - len(mb))]
    cmb = np.r_[0, np.cumsum(mb > 0)]
    if len(S_):
        ii = S_.i.to_numpy().astype(int)
        hasb = (cmb[np.minimum(ii + 13, n)] - cmb[np.maximum(ii - 12, 0)]) > 0
        S_.loc[(S_.s == "meal_like").to_numpy() & hasb, "s"] = "bolus_only"
    a = (S_.s == "announced").sum(); u = (S_.s == "meal_like").sum(); bo = (S_.s == "bolus_only").sum()
    r["announced_frac"] = a / (a + u + bo) if a + u + bo >= 10 else np.nan
    r["acted_frac"] = (a + bo) / (a + u + bo) if a + u + bo >= 10 else np.nan
    r["bolus_only_per_day"] = bo / days
    r["n_meal_rises"] = int(a + u + bo)
    r["meal_like_per_day"] = u / days
    v = f["bg"][ok]
    r["tir"] = 100 * np.mean((v >= 70) & (v <= 180)); r["t70"] = 100 * np.mean(v < 70)
    for b in range(BLOCKS):
        m = blk == b
        okb = ok & m
        if okb.sum() < 288 * 10:
            r[f"ent_b{b}"] = r[f"frac_b{b}"] = r[f"tir_b{b}"] = np.nan
            continue
        r[f"ent_b{b}"] = f["carb"][m].sum() / (m.sum() / 288)
        sb = S_[blk[S_.i.astype(int)] == b] if len(S_) else S_
        ab, ub = (sb.s == "announced").sum(), (sb.s == "meal_like").sum()
        r[f"frac_b{b}"] = ab / (ab + ub) if ab + ub >= 5 else np.nan
        vb = f["bg"][okb]; r[f"tir_b{b}"] = 100 * np.mean((vb >= 70) & (vb <= 180))
    return r


def slope(row, pre):
    y = np.array([row[f"{pre}_b{b}"] for b in range(BLOCKS)], float)
    x = np.arange(BLOCKS) * 32 / 30
    k = np.isfinite(y)
    return np.polyfit(x[k], y[k], 1)[0] if k.sum() >= 3 else np.nan


def main() -> int:
    OUT.mkdir(exist_ok=True)
    W = pd.read_csv(BED / "weights.csv").set_index("alias")
    with ProcessPoolExecutor(6) as ex:
        rows = [r for r in ex.map(person, list(W.index), chunksize=4) if r]
    P = pd.DataFrame(rows).set_index("alias")
    P["w"] = W.weight_cal.reindex(P.index)
    P["dosing"] = W.dosing.reindex(P.index)
    P["grp_frac"] = pd.cut(P.announced_frac, [-0.01, 0.25, 0.75, 1.01], labels=["rare (<25%)", "partial (25-75%)", "full (>=75%)"]).astype(str)
    P["grp_acted"] = pd.cut(P.acted_frac, [-0.01, 0.25, 0.75, 1.01], labels=["rare (<25%)", "partial (25-75%)", "full (>=75%)"]).astype(str)
    P["grp_ent"] = pd.cut(P.entries_per_day, [-0.01, 1, 3, 1e9], right=False, labels=["<1/day", "1-3/day", ">=3/day"]).astype(str)
    P["ent_slope"] = P.apply(lambda r: slope(r, "ent"), axis=1)
    P["frac_slope"] = P.apply(lambda r: slope(r, "frac"), axis=1)
    P["tir_slope"] = P.apply(lambda r: slope(r, "tir"), axis=1)
    P["taper"] = (P.ent_b3 < 0.75 * P.ent_b0) & (P.ent_b0 >= 1)
    P["rise"] = (P.ent_b3 > 1.25 * P.ent_b0) & (P.ent_b3 >= 1)
    P.to_csv(OUT / "per_person.csv")
    # the per-person file other roles order by (algo's mixcurve.py)
    P.reset_index()[["alias", "announced_frac", "entries_per_day", "n_meal_rises", "acted_frac"]].rename(
        columns={"announced_frac": "announced_share", "acted_frac": "acting_share"}).to_csv(BED / "announce.csv", index=False)
    wm = lambda x, w: CW.wmedian(np.asarray(x, float), np.asarray(w, float))
    out = {"n": int(len(P)), "weights": "weight_cal (engagement + outcome calibrated to Forlenza 2024)"}
    for g in ("grp_frac", "grp_acted", "grp_ent"):
        d = {}
        for k, q in P.groupby(g):
            if k == "nan":
                continue
            d[k] = {"n": int(len(q)), "weighted_share": round(float(q.w.sum() / P.w.sum()), 3),
                    "tir_weighted_median": round(wm(q.tir, q.w), 1), "t70_weighted_median": round(wm(q.t70, q.w), 2),
                    "entries_per_day": round(wm(q.entries_per_day, q.w), 2),
                    "announced_frac": round(wm(q.announced_frac.fillna(0), q.w), 2),
                    "acted_frac_entry_or_bolus": round(wm(q.acted_frac.fillna(0), q.w), 2),
                    "bolus_only_per_day": round(wm(q.bolus_only_per_day, q.w), 2),
                    "meal_like_unannounced_per_day": round(wm(q.meal_like_per_day, q.w), 2)}
        out[g] = d
    ok = P.ent_slope.notna()
    out["drift"] = {
        "entries_per_day_slope_per_30d_weighted_median": round(wm(P.ent_slope[ok], P.w[ok]), 3),
        "entries_relative_slope_weighted_median_pct": round(100 * wm((P.ent_slope / P.ent_b0.where(P.ent_b0 >= 1))[ok].fillna(0), P.w[ok]), 1),
        "announced_frac_slope_per_30d_weighted_median": round(wm(P.frac_slope.dropna(), P.w[P.frac_slope.notna()]), 3),
        "share_tapering_gt25pct_first_to_last_block": round(float(P.w[P.taper].sum() / P.w[P.ent_b0 >= 1].sum()), 3),
        "share_rising_gt25pct": round(float(P.w[P.rise].sum() / P.w[P.ent_b0 >= 1].sum()), 3),
        "block_weighted_median_entries_per_day": [round(wm(P[f"ent_b{b}"].dropna(), P.w[P[f'ent_b{b}'].notna()]), 2) for b in range(BLOCKS)],
        "block_weighted_median_announced_frac": [round(wm(P[f"frac_b{b}"].dropna(), P.w[P[f'frac_b{b}'].notna()]), 3) for b in range(BLOCKS)],
        "corr_entry_slope_tir_slope": round(float(P[["ent_slope", "tir_slope"]].corr().iloc[0, 1]), 3)}
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
