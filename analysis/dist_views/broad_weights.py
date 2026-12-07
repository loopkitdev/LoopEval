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


FORLENZA_T70 = {"lt4": 0.85, "ge4": 1.28}   # Supplementary Table S5, 110 target (an uncalibrated check)


def ess(w: np.ndarray) -> dict:
    return {"kish": round(float(w.sum() ** 2 / (w ** 2).sum()), 1), "sum_over_max": round(float(w.sum() / w.max()), 1)}


def reweight(b: pd.DataFrame, cell_share: pd.Series, half_tir: dict | None) -> np.ndarray:
    """Estimator 1 (half_tir None) or 2 on b, to arbitrary cell shares and per-half TIR medians."""
    d = b.copy()
    d["target"] = d.cell.map(cell_share).fillna(0)
    d = d[d.target > 0]
    n = d.groupby("cell").cell.transform("size")
    w = pd.Series(0.0, index=b.index)
    if half_tir is None:
        w.loc[d.index] = d.target / n
        return (w / w.sum()).to_numpy()
    old = dict(CW.CAL); CW.CAL.clear(); CW.CAL.update(half_tir)
    try:
        w.loc[d.index] = CW.calibrate(d).to_numpy()
    finally:
        CW.CAL.clear(); CW.CAL.update(old)
    return (w / w.sum()).to_numpy()


def diagnostics(b: pd.DataFrame) -> dict:
    out = {}
    for est, col in (("eng", "weight_eng"), ("cal", "weight_cal")):
        w = b[col].to_numpy()
        r = {"all": ess(w)}
        for h in ("lt4", "ge4"):
            m = b.half.eq(h).to_numpy(); wh = w[m]
            cap = CW.TRIM * wh.mean()
            r[h] = {**ess(wh), "people_at_trim_cap": int((wh >= cap * (1 - 1e-9)).sum()),
                    "weight_share_at_cap": round(float(wh[wh >= cap * (1 - 1e-9)].sum() / wh.sum()), 3),
                    "tir_median": round(CW.wmedian(b.tir.to_numpy()[m], wh), 2)}
            # balance on covariates the calibration did not use
            for c in ("t70", "tdd", "carb_entries_per_day", "user_boluses_per_day"):
                r[h][f"{c}_median"] = round(CW.wmedian(b[c].to_numpy(float)[m], wh), 2)
            r[h]["t70_reference_forlenza_S5"] = FORLENZA_T70[h]
        out[est] = r
    out["unweighted_by_half"] = {h: {c: round(float(b.loc[b.half.eq(h), c].median()), 2)
                                     for c in ("tir", "t70", "tdd", "carb_entries_per_day")} for h in ("lt4", "ge4")}
    # known-answer test: a low-TIR-tilted 25% subset plays the reference; calibrate the rest to its margins
    rng = np.random.default_rng(7)
    rows = []
    for rep in range(30):
        p = np.exp(-(b.tir.to_numpy() - 70) / 12); p = p / p.sum()
        sub = rng.choice(len(b), size=len(b) // 4, replace=False, p=p)
        S_ = b.iloc[sub]; R = b.drop(b.index[sub])
        cell_share = S_.cell.value_counts(normalize=True)
        half_tir = {h: float(S_.loc[S_.half.eq(h), "tir"].median()) for h in ("lt4", "ge4")}
        truth = {"tir_median": S_.tir.median(), "share_gt70": (S_.tir > 70).mean(),
                 "t70_median": S_.t70.median(), "t54_median": S_.t54.median(), "tdd_median": S_.tdd.median(),
                 "tir2_median": S_.tir_h2.median()}
        for est, ht in (("unweighted", None), ("eng", None), ("cal", half_tir)):
            w = np.ones(len(R)) / len(R) if est == "unweighted" else reweight(R, cell_share, ht)
            got = {"tir_median": CW.wmedian(R.tir.to_numpy(), w), "share_gt70": float(w[R.tir.to_numpy() > 70].sum()),
                   "t70_median": CW.wmedian(R.t70.to_numpy(), w), "t54_median": CW.wmedian(R.t54.to_numpy(), w),
                   "tdd_median": CW.wmedian(R.tdd.to_numpy(), w), "tir2_median": CW.wmedian(R.tir_h2.to_numpy(float), w)}
            rows.append({"rep": rep, "est": est, **{f"err_{k}": got[k] - truth[k] for k in truth}})
    K = pd.DataFrame(rows)
    out["known_answer"] = {"design": "30 reps; reference = a 25% subset drawn with p ~ exp(-(TIR-70)/12); "
                                     "the other 75% weighted to its cell shares (+ per-half TIR medians for cal)",
                           **{est: {c.replace("err_", ""): {"bias": round(float(g[c].mean()), 3),
                                                             "rmse": round(float(np.sqrt((g[c] ** 2).mean())), 3)}
                                    for c in K.columns if c.startswith("err_")} for est, g in K.groupby("est")}}
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
        for a, h in zip(ax, ("lt4", "ge4")):
            m = b.half.eq(h)
            for col, lab in (("weight_eng", "engagement"), ("weight_cal", "engagement + outcome")):
                ww = b.loc[m, col] / b.loc[m, col].mean()
                a.hist(ww, bins=40, alpha=0.6, label=lab)
            a.set_title(f"{'<4' if h == 'lt4' else '>=4'} boluses/day: weight / half mean", loc="left", fontsize=10)
            a.set_xlabel("relative weight"); a.legend(fontsize=8)
        fig.tight_layout(); fig.savefig(BED / "weights_hist.png", dpi=130); plt.close(fig)
    except Exception as ex:                           # noqa: BLE001
        out["hist_error"] = str(ex)
    return out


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
    out["diagnostics"] = diagnostics(b)
    b[["alias", "set", "cell", "dosing", "settings", "weight_eng", "weight_cal", "cohort_alias"]].to_csv(BED / "weights.csv", index=False)
    (BED / "weights.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
