#!/usr/bin/env python3
"""The fair test of predictability.py's edge over Loop's forecast: control for Loop's own
LATER reaction.

Loop's forecast assumes no dosing change beyond the running temp. The glucose that follows
includes Loop's later reaction (cuts as glucose falls, more insulin as it rises), which by
itself produces a 'low bias' growing with horizon. A model that learns that reaction is
circular for dosing. Two corrections, both from the insulin ACTUALLY delivered after the
decision (delivery above the scheduled basal; the running temp's first 30 min excluded,
since Loop's forecast already holds it):

  loop_adj   Loop's forecast + the glucose effect that future excess insulin has realised by
             each horizon: - ISF_schedule x sum_j excess_j x (1 - IOB_fraction(h - t_j)),
             with the person's own insulin curve (Loop's exponential model) and Loop's
             scheduled ISF -- i.e. Loop's forecast re-run with the delivered insulin.
  model_fi   the history model given that same future-insulin effect as an input.

Pilot donors with replayed forecasts; 3 folds by person; weighted with weight_cal.
Writes ~/.loop-eval/broad_bed/predict/fair/summary.json.
With AUTO_ONLY=1 the correction uses Loop's automatic delivery only (temps + automatic
boluses): a user's meal bolus comes with carbs the forecast also lacks, so adding its insulin
alone would inflate the corrected bias.
Run:  [AUTO_ONLY=1] OMP_NUM_THREADS=6 nice -n 10 python3 predict_fair.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as H

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import predictability as PR                                  # noqa: E402
from loopeval_analysis import dists as D                     # noqa: E402

HOR = {"d30": 6, "d60": 12, "d120": 24, "mx240": 48, "mn240": 48}
SKIP = 6                 # the running temp's first 30 min is already in Loop's forecast


AUTO_ONLY = os.environ.get("AUTO_ONLY") == "1"   # Loop's own reaction only: temps + automatic boluses


def future_effect(alias: str, times: pd.Series) -> pd.DataFrame:
    p = pd.read_pickle(PR.BED / "panels" / f"{alias}.pkl")
    bol = p.auto_bolus_u if AUTO_ONLY else p.bolus_u
    ex = ((p.basal_eff - p.basal_sched) / 12 + bol.fillna(0)).fillna(0).to_numpy()
    isf = p.isf.ffill().bfill().to_numpy()
    ins = "rapidActingAdult"
    for root in ("ice_v33/full", "ice_x32/full", "ice_e32/full", "cycle_v32/full"):
        f = Path(os.path.expanduser(f"~/.loop-eval/{root}/{alias}/therapy.json"))
        if f.exists():
            ins = json.loads(f.read_text()).get("insulinType", ins); break
    model = D.INSULIN_MODELS.get(str(ins).lower(), D.RAPID_ACTING_ADULT)
    iob = D._iob_kernel(model, 60)                    # IOB fraction by 5-min lag
    done = 1 - iob                                    # share of a dose's effect realised
    idx = p.index.get_indexer(pd.DatetimeIndex(times), method="nearest", tolerance=pd.Timedelta("3min"))
    out = {f"fi_{k}": np.full(len(idx), np.nan) for k in HOR}
    out.update({f"fu_{k}": np.full(len(idx), np.nan) for k in HOR})
    n = len(ex)
    for r, i in enumerate(idx):
        if i < 0 or i + 49 >= n:
            continue
        for k, h in HOR.items():
            js = np.arange(SKIP, h + 1)
            e = ex[i + js]
            lag = h - js
            eff = (e * done[np.minimum(lag, len(done) - 1)]).sum()
            if k in ("mx240", "mn240"):               # the extreme can come anytime: use the 2-h realised effect
                lag2 = np.clip(24 - js, 0, None); eff = (e * done[np.minimum(lag2, len(done) - 1)] * (js <= 24)).sum()
            out[f"fi_{k}"][r] = -isf[i] * eff
            out[f"fu_{k}"][r] = e.sum()
    return pd.DataFrame(out, index=times.index)


def main() -> int:
    od = PR.OUT / ("fair_auto" if AUTO_ONLY else "fair"); od.mkdir(parents=True, exist_ok=True)
    t = pd.read_pickle(PR.BED / "lowdim" / "windows.pkl")
    t = t[t.k % 2 == 0].reset_index(drop=True)
    F = PR.features(t)
    if not PR.attach_forecast(t):
        print("no forecasts"); return 1
    t = t[t.lf_fc30.notna()].reset_index(drop=True)
    parts = [future_effect(a, g.t) for a, g in t.groupby("alias")]
    t = t.join(pd.concat(parts))
    W = pd.read_csv(PR.BED / "weights.csv").set_index("alias")
    t["w"] = t.alias.map(W.weight_cal) / t.groupby("alias").alias.transform("size")
    LF = [c for c in t.columns if c.startswith("lf_") and c != "lf_rc"]
    FI = [c for c in t.columns if c.startswith(("fi_", "fu_"))]
    ppl = t.alias.unique(); rng = np.random.default_rng(0)
    fold = dict(zip(ppl, rng.integers(0, 3, len(ppl)))); t["fold"] = t.alias.map(fold)
    rows = []
    for k in range(3):
        tr = t[t.fold != k]; te = t[t.fold == k]
        if len(tr) > PR.MAXTRAIN:
            tr = tr.sample(PR.MAXTRAIN, random_state=k)
        for tgt in HOR:
            ok = tr[tgt].notna()
            m0 = H(max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(tr.loc[ok, F + LF], tr.loc[ok, tgt])
            m1 = H(max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(tr.loc[ok, F + LF + FI], tr.loc[ok, tgt])
            loop = PR.baseline(te, tgt, True, clip=True)
            rows.append(pd.DataFrame(dict(target=tgt, w=te.w, y=te[tgt].to_numpy(), loop=loop,
                                          loop_adj=loop + te[f"fi_{tgt}"].to_numpy(),
                                          model=m0.predict(te[F + LF]), model_fi=m1.predict(te[F + LF + FI]))))
            print(f"fold {k} {tgt}", flush=True)
    R = pd.concat(rows)
    S = {}
    for tgt, d in R.groupby("target"):
        ok = np.isfinite(d[["y", "loop", "loop_adj", "model", "model_fi"]].to_numpy()).all(1); d = d[ok]
        mae = lambda c: round(float(np.average(np.abs(d.y - d[c]), weights=d.w)), 2)
        bias = lambda c: round(float(np.average(d.y - d[c], weights=d.w)), 2)
        S[tgt] = {"n": int(len(d)), **{f"mae_{c}": mae(c) for c in ("loop", "loop_adj", "model", "model_fi")},
                  **{f"bias_{c}": bias(c) for c in ("loop", "loop_adj")},
                  "edge_vs_loop_pct": round(100 * (1 - mae("model") / mae("loop")), 1),
                  "edge_fair_pct (model_fi vs loop_adj)": round(100 * (1 - mae("model_fi") / mae("loop_adj")), 1)}
    (od / "summary.json").write_text(json.dumps(S, indent=1))
    print(json.dumps(S, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
