#!/usr/bin/env python3
"""Goal item 3 (b): detecting a rise already under way, beyond bias-corrected Loop.

Decision steps: every 5-min step with 15-min velocity >= 0.6 mg/dL/min and nothing disrupted
in the last hour (unannounced_field.candidates), on the pilot donors with replayed forecasts.
Truth: an UNANNOUNCED meal-like rise (>= 40 mg/dL, non-meal causes removed) whose trough falls
from 60 min before the step to 15 min after. Steps near a carb entry are left out: an
announced meal is already in Loop's forecast.

Three detectors, each firing with a 2-h refractory period:
  B  bias-corrected Loop: Loop's predicted 60-min change + the expected residual for its cell
     (glucose band x predicted-change decile x 4-h block), fit on training people
  E  classifier on evidence at the step (glucose shape relative to now, level, 5/15-min
     velocity, acceleration, ICE over 30/60 min, insulin so far, Loop's forecast deltas)
  X  E + expectation (hour, time since the person's last rise and carb entry, their level so far)
Thresholds are set per detector to give 0.25, 0.5, 1 and 2 false alarms per day; hit rates are by +15 and
+30 min from the trough. 3 folds by person; pooled over people, unweighted.
Writes ~/.loop-eval/broad_bed/predict/v2/detect.json.
Run:  [SETS=e,x,cycle] OMP_NUM_THREADS=6 nice -n 10 python3 predict_detect.py   (default SETS=pilot)
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HC

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predictability as PR                                  # noqa: E402
import unannounced_field as UF                               # noqa: E402
import predict_v2 as V                                       # noqa: E402

OUT = PR.OUT / "v2"


def _load(a):
    return pd.read_pickle(PR.BED / "panels" / f"{a}.pkl")


def person(a: str):
    fc_f = PR.BED / "forecasts_csv" / f"{a}.csv.gz"
    if not fc_f.exists():
        return None
    UF.S.load = _load
    f = UF.frame(a); f["alias"] = a
    E = UF.excursions(f)
    C = UF.candidates(f)
    if not len(C):
        return None
    n = f["n"]; idx = f["idx"]; x = f["bg"]
    un = np.array(sorted(e["i"] for e in E if e["cls"] == "unannounced"
                         and not (e.get("c_compress") or e.get("c_slow") or e.get("c_low90"))), int)
    ii = C.i.to_numpy()
    if len(un):
        j = np.searchsorted(un, ii - 12)
        C["real"] = (j < len(un)) & (un[np.minimum(j, len(un) - 1)] <= ii + 3)
    else:
        C["real"] = False
    cc = np.r_[0, np.cumsum(f["carb"])]
    C["carb"] = (cc[np.minimum(ii + 4, n)] - cc[np.maximum(ii - 12, 0)]) > 0
    anyx = np.array(sorted(e["i"] for e in E), int)
    j = np.searchsorted(anyx, ii - 12) if len(anyx) else np.zeros(len(ii), int)
    C["any_exc"] = (j < len(anyx)) & (anyx[np.minimum(j, max(len(anyx) - 1, 0))] <= ii + 3) if len(anyx) else False
    # evidence: shape relative to now, acceleration, ICE
    for k in (3, 6, 12, 24, 36):
        C[f"s{k}"] = x[ii - k] - x[ii]
    C["acc"] = ((x[ii] - x[ii - 3]) - (x[ii - 3] - x[ii - 6])) / 15
    ice = pd.Series(_load(a).ice_net.to_numpy()[:n])
    C["ice30"] = ice.rolling(6, min_periods=4).mean().to_numpy()[ii]
    C["ice60"] = ice.rolling(12, min_periods=8).mean().to_numpy()[ii]
    # Loop's forecast at the step
    fc = pd.read_csv(fc_f); fc["t"] = pd.to_datetime(fc.t, utc=True, format="ISO8601")
    st = pd.DataFrame({"t": idx[ii]}).reset_index()
    m = pd.merge_asof(st.sort_values("t"), fc.sort_values("t"), on="t", direction="backward",
                      tolerance=pd.Timedelta("6min")).set_index("index").sort_index()
    for c in ("fc30", "fc60", "fc120", "fc_min240", "fc_max240"):
        C[f"lf_d{c[2:]}"] = m[c].to_numpy() - C.bg.to_numpy()
    # expectation: time since last rise / carb entry, level so far
    prev = lambda ev: np.where(np.searchsorted(ev, ii) > 0, (ii - ev[np.maximum(np.searchsorted(ev, ii) - 1, 0)]) * 5, 1440) if len(ev) else np.full(len(ii), 1440)
    # causal: a rise is known only once it has risen 40 mg/dL (its trough time would leak the label)
    conf = V.confirmed_rises(x)
    C["since_rise"] = np.minimum(prev(conf), 1440)
    C["since_carb"] = np.minimum(prev(np.flatnonzero(f["carb"])), 1440)
    C["p_level"] = pd.Series(x).expanding(288).mean().to_numpy()[ii]
    C["dy60"] = np.r_[x[12:] - x[:-12], [np.nan] * 12][ii]
    C["days"] = (np.isfinite(x) & ~f["dis"]).sum() / 288
    C["alias"] = a
    # unannounced troughs that fall outside disrupted stretches and away from carb entries
    keep = [t0 for t0 in un if not (cc[min(t0 + 4, n)] - cc[max(t0 - 12, 0)]) > 0]
    return C[~C.carb & C.lf_d60.notna()], (a, np.array(keep, int))


TROUGHS: dict = {}


def fire_eval(d: pd.DataFrame, score: str, th: float) -> tuple[dict, float]:
    hits = {15: 0, 30: 0}; n_true = 0; fa = 0; days = 0.0
    for a, g in d.groupby("alias"):
        days += g.days.iloc[0]
        fired, last = [], -10**9
        for i, s, real, anye in zip(g.i, g[score], g.real, g.any_exc):
            if s >= th and i - last >= 24:
                fired.append(i); last = i
                if not anye:
                    fa += 1
        fired = np.array(fired)
        # true events: unannounced troughs seen through the 'real' steps' troughs
        tr = TROUGHS.get(a, np.zeros(0, int))
        n_true += len(tr)
        for t0 in tr:
            k = np.searchsorted(fired, t0) if len(fired) else 0
            if len(fired) and k < len(fired):
                lag = (fired[k] - t0) * 5
                for L in hits:
                    hits[L] += lag <= L
    return {f"+{L}": round(hits[L] / max(n_true, 1), 3) for L in hits}, fa / max(days, 1e-9)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sets = [x for x in os.environ.get("SETS", "pilot").split(",") if x]
    st = pd.read_csv(PR.BED / "weights.csv").set_index("alias")["set"]
    ppl = sorted(a for a in (f.name.replace(".csv.gz", "") for f in (PR.BED / "forecasts_csv").glob("*.csv.gz"))
                 if st.get(a) in sets)
    with ProcessPoolExecutor(6) as ex:
        res = [r for r in ex.map(person, ppl, chunksize=4) if r is not None]
    D = pd.concat([r[0] for r in res], ignore_index=True)
    TROUGHS.update(dict(r[1] for r in res))
    EV = ["bg", "v15", "v5", "acc", "s3", "s6", "s12", "s24", "s36", "rng3h", "min3h", "noise",
          "ice30", "ice60", "ins60", "ins180", "lf_d30", "lf_d60", "lf_d120", "lf_d_min240", "lf_d_max240"]
    EXP = ["hour", "since_rise", "since_carb", "p_level"]
    rng = np.random.default_rng(0); pp = D.alias.unique()
    fold = dict(zip(pp, rng.integers(0, 3, len(pp)))); D["fold"] = D.alias.map(fold)
    for c in ("B", "E", "X"):
        D[c] = np.nan
    for k in range(3):
        tr, te = D[D.fold != k], D[D.fold == k]
        # B: cell-calibrated expected 60-min change
        def cell(d, edges):
            dec = np.clip(np.searchsorted(edges, d.lf_d60, side="right") - 1, 0, len(edges) - 2)
            return pd.MultiIndex.from_arrays([np.digitize(d.bg, [80, 120, 180, 250]), dec, (d.hour // 4).astype(int)])
        edges = np.unique(np.nanquantile(tr.lf_d60, np.linspace(0, 1, 11)))
        tab = (tr.dy60 - tr.lf_d60).groupby(cell(tr, edges)).median()
        D.loc[te.index, "B"] = te.lf_d60.to_numpy() + pd.Series(cell(te, edges).map(tab), dtype=float).fillna(0).to_numpy()
        for nm, cols in (("E", EV), ("X", EV + EXP)):
            s = tr.sample(min(500_000, len(tr)), random_state=k)
            m = HC(max_iter=300, learning_rate=0.05, max_leaf_nodes=31).fit(s[cols], s.real)
            D.loc[te.index, nm] = m.predict_proba(te[cols])[:, 1]
    D = D.sort_values(["alias", "i"])
    out = {"n_people": int(D.alias.nunique()), "n_steps": int(len(D))}
    for c in ("B", "E", "X"):
        r = {}
        for target_fa in (0.25, 0.5, 1.0, 2.0):
            lo, hi = float(D[c].min()), float(D[c].max())
            for _ in range(25):
                mid = (lo + hi) / 2
                _, fa = fire_eval(D, c, mid)
                lo, hi = (lo, mid) if fa < target_fa else (mid, hi)
            hits, fa = fire_eval(D, c, hi)
            r[f"fa_{target_fa:g}_per_day"] = {"hits": hits, "false_per_day": round(fa, 2)}
        out[c] = r
    (OUT / ("detect.json" if sets == ["pilot"] else "detect_" + "_".join(sets) + ".json")).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
