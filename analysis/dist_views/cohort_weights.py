#!/usr/bin/env python3
"""Population weights for the representative cohort — the ONE file every role uses.

The cohort is constructed, not sampled (Cohort Justification §7): its targeted
stratum over-samples people who bolus rarely, edit settings little, and run lower.
A pooled, unweighted statistic therefore describes nobody. The headline is the
cohort reweighted to the reference engagement proportions.

Weighting (post-stratification on the engagement cells, dosing × settings):

  1. Dosing half, <4 vs >=4 user boluses/day, to the only published reference
     proportions: Forlenza 2024 (Omnipod 5 real world, 110 mg/dL-target subset,
     n = 37,640): 12,519 bolus <4/day, 25,121 >=4/day -> 33.26% / 66.74%.
  2. Within each half, the split across the finer dosing bins (<3, 3-4 | 4-6, >6)
     and the settings-editing bins (none, 1-3, >3 per 30 d) has no published
     reference, so it follows the CORE stratum — the hash-ordered subset that
     matches the donor pool — with a 0.5 pseudocount per cell so no cell present
     in the cohort is given zero weight.
  3. A person's weight = target share of their cell / people in that cell.

Weights sum to 1. Kish effective sample size is reported beside them. Weighted
medians are the headline (GOALS.md); per-stratum figures are always reported
beside them, unweighted within stratum.

Writes OUT/rep_weights.csv (alias, cell, dosing, settings, stratum, weight) and
OUT/rep_weights.json (the targets, their source and the field outcomes).
Run:  python3 cohort_weights.py [measures.csv]   (default: cohort.csv)
A screen file (screen_cohort.py --out, e.g. screen_v33.csv) works as the measures: its cells
are binned here exactly as build.py bins them, and stratum comes from cohort.csv.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S                                            # noqa: E402

REF = {"source": "Forlenza GP et al., Diabetes Technol Ther 2024; Omnipod 5 real-world, "
                 "110 mg/dL-target subset (n = 37,640); bolus split and 59.9/72.4 from the paper's "
                 "Supplementary Table S5. Check: 110-target median TIR 68.8% (abstract)",
       "n_lt4": 12519, "n_ge4": 25121}
LOW = ("<3", "3-4")
PSEUDO = 0.5


def wmedian(x: np.ndarray, w: np.ndarray) -> float:
    o = np.argsort(x); x, w = x[o], w[o]
    c = np.cumsum(w) / w.sum()
    return float(x[np.searchsorted(c, 0.5)])


def weights(c: pd.DataFrame) -> pd.DataFrame:
    c = c.copy()
    c["half"] = np.where(c.dosing.isin(LOW), "lt4", "ge4")
    p_half = {"lt4": REF["n_lt4"] / (REF["n_lt4"] + REF["n_ge4"])}
    p_half["ge4"] = 1 - p_half["lt4"]
    cells = c.groupby(["half", "dosing", "settings"]).size().rename("n").reset_index()
    core = c[c.stratum.eq("core")].groupby(["dosing", "settings"]).size().rename("n_core")
    cells = cells.join(core, on=["dosing", "settings"]).fillna({"n_core": 0})
    cells["n_core"] += PSEUDO
    cells["within"] = cells.n_core / cells.groupby("half").n_core.transform("sum")
    cells["target"] = cells.half.map(p_half) * cells.within
    c = c.merge(cells[["dosing", "settings", "n", "target"]], on=["dosing", "settings"])
    c["weight"] = c.target / c.n
    assert abs(c.weight.sum() - 1) < 1e-9 and (c.weight > 0).all()
    return c


TWIIST_SHARE = 0.35    # the cohort design's device mix: ~65% Omnipod-class, ~35% twiist (Pete, 2026-12-11)
CAL = {"lt4": 59.9, "ge4": 72.4}       # Forlenza 2024, 110-target subset, median TIR by bolus half
TRIM = 5.0                              # cap: a person's weight <= TRIM x the mean weight in their half


def calibrate(c: pd.DataFrame, device: bool = False) -> pd.Series:
    """Estimator 2: engagement AND outcome. Within each bolus half one tilt lambda,
    w_i = (group target) * exp(lambda * TIR_i) / sum_group exp(lambda * TIR), so every group keeps
    its share while the half's weighted median TIR moves to the reference. Weights above
    TRIM x the half's mean are capped and the tilt re-solved (5 rounds).
    A group is a dosing x settings cell. With device=True it is a cell x device group: in a cell
    holding both devices twiist's target is TWIIST_SHARE of the cell's and the others' the rest,
    so the tilt is solved jointly with the device mix."""
    c = c.copy()
    c["dev"] = c.pump.eq("twiist") if device else False
    if device:
        mixed = c.groupby(["dosing", "settings"]).dev.transform("nunique").eq(2)
        c["target"] = np.where(~mixed, c.target,
                               c.target * np.where(c.dev, TWIIST_SHARE, 1 - TWIIST_SHARE))
    w = pd.Series(0.0, index=c.index)
    for h, tgt in CAL.items():
        g = c[c.half.eq(h)]
        x = g.tir.to_numpy(float)
        cap = np.full(len(g), np.inf)
        for _ in range(5):
            def wts(lam):
                e = np.exp(lam * (x - x.mean()) / 10)
                ww = np.zeros(len(g))
                for cell, idx in g.groupby(["dosing", "settings", "dev"]).indices.items():
                    ww[idx] = g.target.iloc[idx[0]] * e[idx] / e[idx].sum()
                return np.minimum(ww, cap)
            lo, hi = -20.0, 20.0
            for _ in range(80):
                mid = (lo + hi) / 2
                if wmedian(x, wts(mid)) > tgt:
                    hi = mid
                else:
                    lo = mid
            ww = wts((lo + hi) / 2)
            ww *= g.target.groupby([g.dosing, g.settings, g.dev]).first().sum() / ww.sum()
            new_cap = TRIM * ww.mean()
            if (ww <= new_cap + 1e-12).all():
                break
            cap = np.full(len(g), new_cap)
        w.loc[g.index] = ww
    return w / w.sum()


def outcomes(c: pd.DataFrame, w: np.ndarray) -> dict:
    o = {m: {"median": round(wmedian(c[m].to_numpy(float), w), 3),
             "mean": round(float((c[m].to_numpy(float) * w).sum() / w.sum()), 3)} for m in ("tir", "t70", "t54")}
    o["share_tir_gt70"] = round(float(w[c.tir.to_numpy() > 70].sum() / w.sum()), 3)
    o["kish_ess"] = round(float(w.sum() ** 2 / (w ** 2).sum()), 1)
    o["max_weight_x_mean"] = round(float(w.max() / w.mean()), 2)
    for h in ("lt4", "ge4"):
        m = c.half.eq(h).to_numpy()
        o[f"tir_median_{h}"] = round(wmedian(c.tir.to_numpy(float)[m], w[m]), 2)
    return o


def device_rescale(c: pd.DataFrame, col: str) -> pd.Series:
    """Within each dosing x settings cell that holds both devices, give twiist TWIIST_SHARE of the
    cell's weight and everyone else the rest, each group keeping its members' relative weights.
    A cell holding one device only keeps its weights. Cell totals are unchanged."""
    w = c[col].astype(float).copy()
    tw = c.pump.eq("twiist")
    for _, g in c.groupby("cell"):
        i_t, i_o = g.index[tw[g.index]], g.index[~tw[g.index]]
        if len(i_t) and len(i_o):
            tot = w[g.index].sum()
            w[i_t] *= TWIIST_SHARE * tot / w[i_t].sum()
            w[i_o] *= (1 - TWIIST_SHARE) * tot / w[i_o].sum()
    return w


def cells_from_screen(c: pd.DataFrame) -> pd.DataFrame:
    """Bin a screen file's engagement measures into the dosing × settings cells (build.py's cuts)."""
    co = pd.read_csv(S.OUT / "cohort.csv", usecols=["alias", "stratum"])
    c = c.merge(co, on="alias", how="left", validate="1:1")
    assert c.stratum.notna().all(), "screen holds people cohort.csv does not"
    c["dosing"] = pd.cut(c.user_boluses_per_day, [-.01, 3, 4, 6, 999],
                         labels=["<3", "3-4", "4-6", ">6"]).astype(str)
    c["settings"] = pd.cut(c.settings_sessions_per_30d, [-.01, .001, 3, 1e9],
                           labels=["none", "1-3", ">3"]).astype(str)
    return c


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else S.OUT / "cohort.csv"
    c = pd.read_csv(src)
    if "dosing" not in c:
        c = cells_from_screen(c)
    c = c[c.eligible.astype(bool)].reset_index(drop=True) if "eligible" in c else c
    c = weights(c)
    w = c.weight.to_numpy()
    ess = 1 / (w ** 2).sum()
    out = {"source_measures": str(src.name), "n": int(len(c)), "kish_ess": round(float(ess), 1),
           "reference": REF, "within_half": "core stratum composition, +0.5 pseudocount per cell",
           "weighted": {}, "unweighted": {}, "by_dosing": {}, "by_stratum": {}}
    for m in ("tir", "t70", "t54"):
        x = c[m].to_numpy(float)
        out["weighted"][m] = {"median": round(wmedian(x, w), 3), "mean": round(float((x * w).sum()), 3)}
        out["unweighted"][m] = {"median": round(float(np.median(x)), 3)}
    out["weighted"]["share_tir_gt70"] = round(float(w[c.tir.to_numpy() > 70].sum()), 3)
    for k, g in c.groupby("dosing"):
        out["by_dosing"][k] = {"n": int(len(g)), "weight": round(float(g.weight.sum()), 3),
                               **{m: round(float(g[m].median()), 3) for m in ("tir", "t70", "t54")}}
    for k, g in c.groupby("stratum"):
        out["by_stratum"][k] = {"n": int(len(g)), "weight": round(float(g.weight.sum()), 3),
                                **{m: round(float(g[m].median()), 3) for m in ("tir", "t70", "t54")}}
    c["weight_cal"] = calibrate(c)
    out["estimator_1_engagement"] = outcomes(c, c.weight.to_numpy())
    out["estimator_2_engagement_outcome"] = {"targets_tir_median_by_half": CAL, "trim": f"{TRIM}x half mean",
                                            **outcomes(c, c.weight_cal.to_numpy())}
    out["by_dosing_weight_cal"] = {k: round(float(g.weight_cal.sum()), 3) for k, g in c.groupby("dosing")}
    c["cell"] = c.dosing + "|" + c.settings
    cols = ["alias", "cell", "dosing", "settings", "stratum", "weight", "weight_cal"]
    if "pump" in c:
        c["weight_dev"] = device_rescale(c, "weight")
        c["weight_cal_dev"] = calibrate(c, device=True)
        tw = c.pump.eq("twiist")
        out["device_rescale"] = {
            "rule": f"weight_dev: within each cell holding both devices, twiist = {TWIIST_SHARE} of the cell's "
                    "weight, others the rest, proportional within each group; single-device cells unchanged. "
                    "weight_cal_dev: estimator 2's tilt re-solved over cell x device groups with those targets",
            "twiist_share": {k: round(float(c.loc[tw, k].sum()), 3)
                             for k in ("weight", "weight_cal", "weight_dev", "weight_cal_dev")},
            "weight_dev": outcomes(c, c.weight_dev.to_numpy()),
            "weight_cal_dev": outcomes(c, c.weight_cal_dev.to_numpy()),
            "by_device": {d: {k: outcomes(c[c.pump.eq("twiist") == (d == "twiist")].reset_index(drop=True),
                                          c.loc[c.pump.eq("twiist") == (d == "twiist"), k].to_numpy())
                              for k in ("weight_dev", "weight_cal_dev")} for d in ("twiist", "other")}}
        cols += ["weight_dev", "weight_cal_dev", "pump"]
    c[cols].sort_values("alias").to_csv(
        S.OUT / "rep_weights.csv", index=False)
    (S.OUT / "rep_weights.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
