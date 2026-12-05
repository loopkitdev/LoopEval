#!/usr/bin/env python3
"""Per-decision outputs of the item-3 history models, for frontier/algo candidates (ledger C47).

For every replayed Loop decision of every broad-bed donor with forecasts, OUT-OF-FOLD: people are
split into 3 folds, and a person is only ever scored by models trained on the other two folds
(the conformal shifts come from a held-out fifth of those training people too).

Columns of per_decision/<alias>.parquet, keyed on the forecast parquet's `t`:
  t                 decision time (UTC), as in broad_bed/forecasts/<alias>.parquet
  fold              this person's fold (also in folds.csv)
  in_domain         the past 3 h of glucose is complete, nothing disrupted, delivery known; all
                    model outputs are NaN when False
  g_now             glucose at the decision (last 5-min grid value at or before t)
  lb_min4h_E/_X     10% lower bound on the 4-h minimum, mg/dL (absolute), evidence / + expectation
  p_norise2h_E/_X   P(no rise >= 30 mg/dL above now within 2 h)
  haz_onset30/60    P(a meal-like rise starts within 30 / 60 min); expectation + current level/trend
  det_score         P(this rising step belongs to an unannounced meal-like rise), evidence +
                    expectation; only on detector steps (15-min velocity >= 0.6, no disruption in
                    the last hour, no carb entry from 60 min before to 20 min after), else NaN
Every feature is causal: a meal-like rise enters "time since last rise" only once it has risen
40 mg/dL. Models and features are predict_v2.py's and predict_detect.py's.
Detection thresholds are the consumer's to set; at 1 false alarm/day the pilot's corresponding
hit rate is in predict/v2/detect.json (X: 45% of unannounced meal-like rises by +30 min).
The 8 pumpless donors (every cycle no-dose-guard) have no forecasts and so no file; they still
appear in folds.csv.
Writes ~/.loop-eval/broad_bed/predict/per_decision/ (+ folds.csv, README.md).
Run:  OMP_NUM_THREADS=8 nice -n 10 python3 predict_emit.py
"""
from __future__ import annotations

import os
import pickle
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HC
from sklearn.ensemble import HistGradientBoostingRegressor as H

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lowdim as LD                                          # noqa: E402
import predict_detect as PD                                  # noqa: E402
import predict_v2 as V                                       # noqa: E402
import predictability as PR                                  # noqa: E402

OUT = PR.OUT / "per_decision"
TMP = OUT / "_csv"
MODELS = OUT / "_models.pkl"
DET_EV = ["bg", "v15", "v5", "acc", "s3", "s6", "s12", "s24", "s36", "rng3h", "min3h", "noise",
          "ice30", "ice60", "ins60", "ins180", "lf_d30", "lf_d60", "lf_d120", "lf_d_min240", "lf_d_max240"]
DET_X = DET_EV + ["hour", "since_rise", "since_carb", "p_level"]


def decision_frame(a: str) -> pd.DataFrame:
    """lowdim.windows' features at every forecast decision, past only (no future gating)."""
    p = pd.read_pickle(PR.BED / "panels" / f"{a}.pkl")
    p = p[~p.index.duplicated()]
    p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="5min"))
    bg = p["bg"].interpolate(limit=3, limit_area="inside").to_numpy()
    raw_ok = np.isfinite(bg)
    dis = p["disrupted"].fillna(True).astype(bool).to_numpy()
    sched = p["basal_sched"].to_numpy()
    unit = float(np.nanmedian(sched[sched > 0])) if (sched > 0).any() else np.nan
    u = ((p["basal_eff"] / 12 + p["bolus_u"].fillna(0)) / (unit / 12)).to_numpy()
    cob = p["cob"].fillna(0).to_numpy()
    dcob = np.r_[0, np.diff(cob)].clip(0)
    hr = p["tod_min"].to_numpy() // 60
    hourly = pd.Series(bg).rolling(12, min_periods=8).mean().to_numpy()
    mech = LD.mechanisms(bg, u, dcob)
    fc = pd.read_csv(PR.BED / "forecasts_csv" / f"{a}.csv.gz")
    fc["t"] = pd.to_datetime(fc.t, utc=True, format="ISO8601")
    fc = fc.sort_values("t").reset_index(drop=True)
    i = p.index.searchsorted(fc.t, side="right") - 1              # last grid point at or before t
    ok = (i >= 288) & (i < len(bg))
    ii = np.where(ok, i, 288).astype(int)
    G = bg[ii[:, None] + np.arange(-LD.PAST, 1)]
    Uw = u[ii[:, None] + np.arange(-LD.UPAST + 1, 1)]
    with np.errstate(all="ignore"):
        ub = np.nanmean(Uw.reshape(len(ii), 24, 3), axis=2)
    HHv = hourly[ii[:, None] + np.arange(-287, 1, 12)]
    disr = np.array([dis[j - LD.PAST:j + 1].any() for j in ii])
    dom = ok & ~disr & np.isfinite(G).all(1) & (np.isnan(Uw).mean(1) <= 0.1) & np.isfinite(unit)
    t = pd.DataFrame(np.column_stack([G, ub, HHv]), columns=PR.G + PR.U + PR.HH)
    t["hour"] = hr[ii]; t["raw_frac"] = raw_ok[ii[:, None] + np.arange(-LD.PAST, 1)].mean(1)
    for j, c in enumerate(LD.MECH):
        t[c] = mech[ii, j]
    t["alias"] = a; t["t"] = fc.t; t["grid_t"] = p.index[ii]; t["in_domain"] = dom
    for c in fc.columns:
        if c not in ("t", "rc"):
            t[f"lf_{c}"] = fc[c].astype(float).to_numpy()
    return t


def training_frame():
    t = pd.read_pickle(PR.BED / "lowdim" / "windows.pkl")
    PR.features(t)
    PR.attach_forecast(t)
    t = t[t.lf_fc30.notna() & t.lf_fc_min240.notna()].reset_index(drop=True)
    return t


def fit_all() -> dict:
    W = pd.read_csv(PR.BED / "weights.csv")
    have = {f.name.replace(".csv.gz", "") for f in (PR.BED / "forecasts_csv").glob("*.csv.gz")}
    ppl = sorted(a for a in W.alias if a in have and (PR.BED / "panels" / f"{a}.pkl").exists())
    rng = np.random.default_rng(0)
    fold = dict(zip(ppl, rng.integers(0, 3, len(ppl)).tolist()))
    t = training_frame()
    t = t[t.alias.isin(fold)].reset_index(drop=True)
    with ProcessPoolExecutor(8) as ex:
        evs = {e["alias"]: e for e in ex.map(V.person_events, sorted(t.alias.unique()), chunksize=4)}
        det = [r for r in ex.map(PD.person, ppl, chunksize=4) if r is not None]
    V.add_context(t, evs)
    EV, EXP = V.finish(t)
    XS = EV + EXP
    HZF = EXP + ["g036", "tr15"]
    D = pd.concat([r[0] for r in det], ignore_index=True)
    t["fold"] = t.alias.map(fold); D["fold"] = D.alias.map(fold)
    models = {"fold": fold, "EV": EV, "XS": XS, "HZF": HZF}
    for k in range(3):
        trp = sorted(p for p in t.alias.unique() if fold[p] != k)
        calp = set(rng.choice(trp, len(trp) // 5, replace=False))
        tr_all = t[t.fold != k]
        tr = tr_all[~tr_all.alias.isin(calp)]; cal = tr_all[tr_all.alias.isin(calp)]
        trs = tr.sample(min(V.MAXN, len(tr)), random_state=k)
        m = {}
        okm, okc = trs.mn240.notna(), cal.mn240.notna()
        for nm, cols in (("E", EV), ("X", XS)):
            q = H(loss="quantile", quantile=0.1, max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(
                trs.loc[okm, cols], trs.loc[okm, "mn240"])
            shift = float(np.quantile(q.predict(cal.loc[okc, cols]) - cal.mn240[okc].to_numpy(), 0.9))
            m[f"lb_{nm}"] = (q, shift)
            okr = trs.mx120.notna()
            m[f"nr_{nm}"] = HC(max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(
                trs.loc[okr, cols], (trs.mx120[okr] < 30).astype(int))
        for lab in ("onset30", "onset60"):
            okh = trs[lab].notna()
            m[lab] = HC(max_iter=300, learning_rate=0.05, max_leaf_nodes=31).fit(trs.loc[okh, HZF], trs.loc[okh, lab])
        dtr = D[D.fold != k]
        dtr = dtr.sample(min(500_000, len(dtr)), random_state=k)
        m["det"] = HC(max_iter=300, learning_rate=0.05, max_leaf_nodes=31).fit(dtr[DET_X], dtr.real)
        models[k] = m
        print(f"fold {k} fitted", flush=True)
    return models


_M: dict = {}


def _init():
    _M.update(pickle.loads(MODELS.read_bytes()))


def score(a: str) -> str | None:
    try:
        k = _M["fold"][a]; m = _M[k]
        t = decision_frame(a)
        PR.features(t)
        g = t.g036.where(t.in_domain)
        t["p_mean"] = g.shift(1).expanding(144).mean(); t["p_sd"] = g.shift(1).expanding(144).std()
        V.add_context(t, {a: V.person_events(a)})
        V.finish(t)
        out = pd.DataFrame({"t": t.t, "fold": k, "in_domain": t.in_domain, "g_now": t.g036})
        d = t.in_domain.to_numpy()
        for nm, cols in (("E", _M["EV"]), ("X", _M["XS"])):
            q, shift = m[f"lb_{nm}"]
            v = np.full(len(t), np.nan); v[d] = t.g036[d] + q.predict(t.loc[d, cols]) - shift
            out[f"lb_min4h_{nm}"] = v
            v = np.full(len(t), np.nan); v[d] = m[f"nr_{nm}"].predict_proba(t.loc[d, cols])[:, 1]
            out[f"p_norise2h_{nm}"] = v
        for lab in ("onset30", "onset60"):
            v = np.full(len(t), np.nan); v[d] = m[lab].predict_proba(t.loc[d, _M["HZF"]])[:, 1]
            out[f"haz_{lab}"] = v
        out["det_score"] = np.nan
        r = PD.person(a)
        if r is not None and len(r[0]):
            C = r[0]
            f = PD.UF.frame(a)
            ct = pd.DataFrame({"grid_t": f["idx"][C.i.to_numpy()], "s": m["det"].predict_proba(C[DET_X])[:, 1]})
            s = t[["grid_t"]].reset_index().merge(ct, on="grid_t", how="left").set_index("index")["s"]
            out["det_score"] = np.where(d, s.reindex(t.index).to_numpy(), np.nan)
        out.to_csv(TMP / f"{a}.csv.gz", index=False)
        return None
    except Exception as ex:                                       # noqa: BLE001
        return f"{a}: {type(ex).__name__} {ex}"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(exist_ok=True)
    if not MODELS.exists():
        MODELS.write_bytes(pickle.dumps(fit_all()))
    M = pickle.loads(MODELS.read_bytes())
    pd.Series(M["fold"], name="fold").rename_axis("alias").to_csv(OUT / "folds.csv")
    todo = [a for a in M["fold"] if not (TMP / f"{a}.csv.gz").exists()]
    with ProcessPoolExecutor(8, initializer=_init) as ex:
        for err in ex.map(score, todo, chunksize=2):
            if err:
                print(err, flush=True)
    code = ("import sys,glob,os,pandas as pd\n"
            "for f in glob.glob(sys.argv[1]+'/*.csv.gz'):\n"
            "    d=pd.read_csv(f); d['t']=pd.to_datetime(d.t,utc=True,format='ISO8601')\n"
            "    d.to_parquet(sys.argv[2]+'/'+os.path.basename(f).replace('.csv.gz','.parquet'),index=False)\n")
    subprocess.run([os.path.expanduser("~/.venv/bin/python"), "-c", code, str(TMP), str(OUT)], check=True)
    (OUT / "README.md").write_text(__doc__)
    print(f"{len(list(OUT.glob('*.parquet')))} parquet files in {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
