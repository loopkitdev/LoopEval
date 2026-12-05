#!/usr/bin/env python3
"""Population weights and the three estimators for the BROAD bed (local exports).

Input: ~/.loop-eval/broad_bed/measures.csv (screen_local.py). The engagement cells and their
target shares are the representative cohort's (cohort_weights.py): Forlenza 2024's <4 / >=4
bolus split, finer bins from the cohort's core stratum. So the two beds are weighted to the
same reference.

Gates, matched to Forlenza 2024's inclusion where the data allow: >= 75% of days with >= 220
readings, total daily insulin >= 5 U, plus the cohort's own gate of Loop dosing on >= 50% of
days. (US residence and self-reported T1D cannot be checked.)

  1. weight_eng  engagement post-stratification
  2. weight_cal  engagement + outcome: each bolus half tilted on field TIR to the Forlenza
                 110-target medians (59.9 / 72.4), trimmed at 5x the half mean
  3. model-based standardization: an outcome model on baseline covariates, averaged over the
     reference covariate distribution. The reference is known only through its margins, so
     its covariate distribution is taken as the calibrated bed's (weight_cal); the model's
     contribution is to borrow strength across cells for noisy outcomes such as replay
     results. Validated here by predicting each held-out donor's second-half TIR from
     first-half covariates (5-fold by donor).

Writes ~/.loop-eval/broad_bed/weights.csv (alias, set, cell, weight_eng, weight_cal) and
weights.json (gates, the three estimators, per-stratum, by-set, overlap check).
Run:  nice -n 10 python3 broad_weights.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S                                            # noqa: E402
import cohort_weights as CW                                  # noqa: E402

BED = Path(os.path.expanduser("~/.loop-eval/broad_bed"))


def cells(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    d["dosing"] = pd.cut(d.user_boluses_per_day, [-1, 3, 4, 6, 1e9], right=False,
                         labels=["<3", "3-4", "4-6", ">6"]).astype(str)
    d["settings"] = pd.cut(d.settings_sessions_per_30d, [-1, 1e-4, 3 + 1e-4, 1e9],
                           labels=["none", "1-3", ">3"]).astype(str)
    d["half"] = np.where(d.dosing.isin(CW.LOW), "lt4", "ge4")
    d["cell"] = d.dosing + "|" + d.settings
    return d


def targets() -> pd.Series:
    c = pd.read_csv(S.OUT / "cohort.csv")
    c = CW.weights(c[c.eligible.astype(bool)].reset_index(drop=True))
    return c.groupby(c.dosing + "|" + c.settings).target.first()


def model_std(b: pd.DataFrame) -> dict:
    from sklearn.linear_model import RidgeCV
    F = ["tir_h1", "t70_h1", "user_boluses_per_day_h1", "settings_sessions_per_30d", "auto_boluses_per_day",
         "tdd", "carb_entries_per_day", "overrides_per_30d"]
    d = b.dropna(subset=F + ["tir_h2"]).copy()
    fold = np.random.default_rng(0).integers(0, 5, len(d))
    d["pred"] = np.nan
    X = np.column_stack([d[F].to_numpy(float),
                         np.log1p(d[["tdd", "carb_entries_per_day", "overrides_per_30d"]].to_numpy(float))])
    for k in range(5):
        m = RidgeCV(alphas=np.logspace(-2, 3, 20)).fit(X[fold != k], d.tir_h2.to_numpy()[fold != k])
        d.loc[fold == k, "pred"] = m.predict(X[fold == k])
    y, p = d.tir_h2.to_numpy(), d.pred.to_numpy()
    base = d.tir_h1.to_numpy()
    w = d.weight_cal.to_numpy()
    return {"model": "ridge on the covariates + log(TDD, carb rate, override rate)",
            "outcome": "second-half field TIR from first-half covariates (5-fold by donor)",
            "n": int(len(d)), "r2": round(float(1 - ((y - p) ** 2).mean() / y.var()), 3),
            "mae": round(float(np.abs(y - p).mean()), 2),
            "mae_carry_forward_h1": round(float(np.abs(y - base).mean()), 2),
            "weighted_median_observed_h2": round(CW.wmedian(y, w), 2),
            "weighted_median_model_h2": round(CW.wmedian(p, w), 2),
            "weighted_mean_observed_h2": round(float((y * w).sum() / w.sum()), 2),
            "weighted_mean_model_h2": round(float((p * w).sum() / w.sum()), 2)}


def main() -> int:
    m = pd.read_csv(BED / "measures.csv")
    gate = (m.days_220 >= 0.75) & (m.tdd >= 5) & (m.loop_frac >= 0.5)
    g_report = {"exports": int(len(m)), "days_220>=0.75": int((m.days_220 >= 0.75).sum()),
                "tdd>=5": int((m.tdd >= 5).sum()), "loop_frac>=0.5": int((m.loop_frac >= 0.5).sum()),
                "all": int(gate.sum())}
    b = cells(m[gate].reset_index(drop=True))
    tgt = targets()
    b["target"] = b.cell.map(tgt)
    miss = b.target.isna().sum()
    assert miss == 0, f"{miss} bed donors in a cell the reference has no share for"
    n = b.groupby("cell").cell.transform("size")
    # renormalise targets over the cells the bed actually occupies, within each half
    occ = b.groupby(["half", "cell"]).target.first().reset_index()
    occ["t2"] = occ.target / occ.groupby("half").target.transform("sum") * occ.half.map(
        {"lt4": CW.REF["n_lt4"] / (CW.REF["n_lt4"] + CW.REF["n_ge4"]), "ge4": CW.REF["n_ge4"] / (CW.REF["n_lt4"] + CW.REF["n_ge4"])})
    b["target"] = b.cell.map(occ.set_index("cell").t2)
    b["weight_eng"] = b.target / n
    b["weight_cal"] = CW.calibrate(b).to_numpy()
    out = {"gates": g_report, "reference": CW.REF, "calibration_targets": CW.CAL, "trim": f"{CW.TRIM}x half mean",
           "estimator_1_engagement": CW.outcomes(b, b.weight_eng.to_numpy()),
           "estimator_2_engagement_outcome": CW.outcomes(b, b.weight_cal.to_numpy()),
           "unweighted": {k: round(float(b[k].median()), 2) for k in ("tir", "t70", "t54")}}
    out["estimator_3_model_standardization"] = model_std(b)
    out["by_dosing"] = {k: {"n": int(len(q)), "w_eng": round(float(q.weight_eng.sum()), 3), "w_cal": round(float(q.weight_cal.sum()), 3),
                            "tir": round(float(q.tir.median()), 1), "t70": round(float(q.t70.median()), 2), "t54": round(float(q.t54.median()), 2)}
                        for k, q in b.groupby("dosing")}
    out["by_set"] = {k: {"n": int(len(q)), "w_cal": round(float(q.weight_cal.sum()), 3), "tir": round(float(q.tir.median()), 1),
                         "settings_sessions_per_30d": round(float(q.settings_sessions_per_30d.median()), 2),
                         "overrides_per_30d": round(float(q.overrides_per_30d.median()), 1),
                         "share_settings_gt3": round(float(q.settings.eq(">3").mean()), 3)}
                     for k, q in b.groupby("set")}
    w = b.weight_cal.to_numpy()
    out["overrides_per_30d_weighted_median"] = {"all": round(CW.wmedian(b.overrides_per_30d.to_numpy(float), w), 2),
                                               "without_cycle": round(CW.wmedian(b.overrides_per_30d[b.set.ne("cycle")].to_numpy(float), w[b.set.ne("cycle").to_numpy()]), 2)}
    # overlap with the representative cohort
    c = S.cohort("modelling").set_index("alias")
    ov = b[b.cohort_alias.isin(c.index)]
    out["overlap_with_rep_cohort"] = {"n": int(len(ov)), "tir_spearman": round(float(ov.tir.corr(c.loc[ov.cohort_alias, "tir"].reset_index(drop=True).set_axis(ov.index), method="spearman")), 2),
                                      "dosing_cell_agreement": round(float((ov.dosing.to_numpy() == c.loc[ov.cohort_alias, "dosing"].to_numpy()).mean()), 2),
                                      "settings_cell_agreement": round(float((ov.settings.to_numpy() == c.loc[ov.cohort_alias, "settings"].to_numpy()).mean()), 2)}
    b[["alias", "set", "cell", "dosing", "settings", "weight_eng", "weight_cal", "cohort_alias"]].to_csv(BED / "weights.csv", index=False)
    (BED / "weights.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
