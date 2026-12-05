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
                 "110 mg/dL-target subset (n = 37,640)",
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


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else S.OUT / "cohort.csv"
    c = pd.read_csv(src)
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
    c["cell"] = c.dosing + "|" + c.settings
    c[["alias", "cell", "dosing", "settings", "stratum", "weight"]].sort_values("alias").to_csv(
        S.OUT / "rep_weights.csv", index=False)
    (S.OUT / "rep_weights.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
