#!/usr/bin/env python3
"""Does recent glucose/insulin history predict the next 30 min - 4 h better than Loop's own
forecast, and can it give honest excursion bounds?  (eda goal item 3; broad bed)

Rows: lowdim.py's 30-min windows on the broad bed, one every hour per person.
Features, all causal:
  glucose 3 h (37 readings), insulin memory (exp-weighted excess delivery, half-lives
  30/60/120/240 min, last 30 min), 3-h volatility, 24-h hourly means, local hour,
  mechanism states (lowdim MECH), and the person's OWN history so far (expanding mean and SD
  of glucose over earlier windows) -- never the person's future.
Baselines: 'trend' (now + 15-min trend held for 30 min, then flat) and, when
  ~/.loop-eval/broad_bed/forecasts/<alias>.parquet exists, LOOP'S FORECAST at the same
  decision (the latest decision at or before the window). With it, the model also gets the
  forecast as a feature, so the question is what history adds BEYOND Loop's forecast.
Targets: glucose change at +30/+60/+120 min; future max and min over 4 h (minus now).
Validation: 3 folds BY PERSON. Inside the training people a calibration slice of people
  is held back for split-conformal: the quantile models' 10/90% bounds are shifted so the
  calibration people hit 80% coverage, then coverage is reported on the test people:
  marginal, by glucose band, by meal state, per dosing stratum, and weighted (weight_cal).
Writes ~/.loop-eval/broad_bed/predict/{trend,loop}/{point.pkl, bounds.pkl, summary.json}.
Run:  OMP_NUM_THREADS=6 nice -n 10 python3 predictability.py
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
from lowdim import MECH                                      # noqa: E402

BED = Path(os.path.expanduser("~/.loop-eval/broad_bed"))
OUT = BED / "predict"
G = [f"g{k:03d}" for k in range(37)]
HH = [f"h{k:02d}" for k in range(24)]
U = [f"u{k:02d}" for k in range(24)]
TARGETS = {"d30": (0.1, 0.9), "d60": (0.1, 0.9), "d120": (0.1, 0.9), "mx240": (None, 0.9), "mn240": (0.1, None)}
MAXTRAIN = 700_000
MIN_FC_PEOPLE = 50                                       # run the Loop-baseline comparison from this many


def features(t: pd.DataFrame) -> list[str]:
    Ug = t[U].fillna(1).to_numpy(np.float32)
    age = np.arange(24)[::-1] * 15 + 7.5
    for hl in (30, 60, 120, 240):
        w = 0.5 ** (age / hl); t[f"ins{hl}"] = (Ug - 1) @ (w / w.sum())
    t["ins_last30"] = Ug[:, -2:].mean(1) - 1
    dg = np.diff(t[G].to_numpy(np.float32), axis=1)
    t["vol3h"] = dg.std(1); t["vol1h"] = dg[:, -12:].std(1)
    t["tr15"] = (t.g036 - t.g033) / 15
    g = t.groupby("alias").g036
    t["p_mean"] = g.transform(lambda s: s.shift(1).expanding(24).mean())
    t["p_sd"] = g.transform(lambda s: s.shift(1).expanding(24).std())
    return G + HH + ["hour", "ins30", "ins60", "ins120", "ins240", "ins_last30", "vol3h", "vol1h", "tr15",
                     "p_mean", "p_sd"] + MECH


def attach_forecast(t: pd.DataFrame) -> bool:
    fdir, cdir = BED / "forecasts", BED / "forecasts_csv"
    if not fdir.exists() or len(list(fdir.glob("*.parquet"))) < MIN_FC_PEOPLE:
        return False
    # this interpreter has no parquet engine; ~/.venv has pyarrow, so convert there once
    cdir.mkdir(exist_ok=True)
    todo = [f for f in fdir.glob("*.parquet") if not (cdir / f"{f.stem}.csv.gz").exists()
            or (cdir / f"{f.stem}.csv.gz").stat().st_mtime < f.stat().st_mtime]
    if todo:
        import subprocess
        code = ("import sys,pandas as pd\n"
                "for f in sys.argv[2:]:\n"
                "    try:\n"
                "        pd.read_parquet(f).to_csv(sys.argv[1]+'/'+f.split('/')[-1].replace('.parquet','.csv.gz'),index=False)\n"
                "    except Exception as e:\n"
                "        print('skip', f, type(e).__name__)")   # a file being rewritten by the replay job
        subprocess.run([os.path.expanduser("~/.venv/bin/python"), "-c", code, str(cdir)] + [str(f) for f in todo], check=True)
    parts = []
    for a, g in t.groupby("alias"):
        f = cdir / f"{a}.csv.gz"
        if not f.exists():
            continue
        fc = pd.read_csv(f).sort_values("t")
        fc["t"] = pd.to_datetime(fc.t, utc=True, format="ISO8601")
        m = pd.merge_asof(g.sort_values("t")[["t"]].reset_index(), fc, on="t", direction="backward",
                          tolerance=pd.Timedelta("6min"))
        parts.append(m.set_index("index"))
    if not parts:
        return False
    F = pd.concat(parts)
    for c in F.columns:
        if c not in ("t", "rc"):
            t.loc[F.index, f"lf_{c}"] = F[c].astype(float)
    return t.filter(like="lf_").notna().any(axis=None)


def baseline(t: pd.DataFrame, tgt: str, loop: bool, clip: bool = False) -> np.ndarray:
    tr = t.tr15.to_numpy()
    if loop:
        col = {"d30": "lf_fc30", "d60": "lf_fc60", "d120": "lf_fc120", "mx240": "lf_fc_max240", "mn240": "lf_fc_min240"}[tgt]
        fc = t[col].to_numpy(float)
        if clip:          # Loop does not clamp its forecast; the CGM floor is 39
            fc = np.clip(fc, 39, 401)
        return fc - t.g036.to_numpy()
    if tgt in ("d30", "d60", "d120"):
        return tr * 30                                   # trend held for 30 min, then flat
    return np.where(tgt == "mx240", np.maximum(tr * 30, 0), np.minimum(tr * 30, 0))


def main() -> int:
    OUT.mkdir(exist_ok=True)
    t = pd.read_pickle(BED / "lowdim" / "windows.pkl")
    t = t[t.k % 2 == 0].reset_index(drop=True)           # one window per hour
    F = features(t)
    loop = bool(attach_forecast(t))
    od = OUT / ("loop" if loop else "trend"); od.mkdir(exist_ok=True)
    LF = [c for c in t.columns if c.startswith("lf_") and c != "lf_rc"] if loop else []
    W = pd.read_csv(BED / "weights.csv").set_index("alias")
    t["w"] = t.alias.map(W.weight_cal) / t.groupby("alias").alias.transform("size")
    t["dosing"] = t.alias.map(W.dosing)
    t["band"] = pd.cut(t.g036, [0, 80, 180, 1000], labels=["<80", "80-180", ">180"]).astype(str)
    t["meal"] = np.where(t.cob_now > 0, "carbs on board", np.where(t.carb_next2h > 0, "entry within 2 h", "no entry"))
    if loop:
        t = t[t.lf_fc30.notna()].reset_index(drop=True)
    ppl = t.alias.unique(); rng = np.random.default_rng(0)
    fold = dict(zip(ppl, rng.integers(0, 3, len(ppl)))); t["fold"] = t.alias.map(fold)
    feats = F + LF
    pts, bnd = [], []
    for k in range(3):
        trp = [p for p in ppl if fold[p] != k]
        calp = set(rng.choice(trp, len(trp) // 5, replace=False))
        tr = t[(t.fold != k) & ~t.alias.isin(calp)]
        cal = t[t.alias.isin(calp)]
        te = t[t.fold == k]
        if len(tr) > MAXTRAIN:
            tr = tr.sample(MAXTRAIN, random_state=k)
        for tgt, (ql, qh) in TARGETS.items():
            ok_tr = tr[tgt].notna()
            m = H(max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(tr.loc[ok_tr, feats], tr.loc[ok_tr, tgt])
            y = te[tgt].to_numpy(); pr = m.predict(te[feats]); bl = baseline(te, tgt, loop)
            res = dict(alias=te.alias, w=te.w, dosing=te.dosing, band=te.band, meal=te.meal,
                       target=tgt, y=y, model=pr, base=bl)
            if loop:
                res["base_clip"] = baseline(te, tgt, True, clip=True)
            if loop:   # research's check: fit the RESIDUAL against Loop's forecast, not the change
                rt = tr.loc[ok_tr, tgt] - baseline(tr.loc[ok_tr], tgt, True)
                okr = rt.notna()
                mr = H(max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(tr.loc[ok_tr].loc[okr, feats], rt[okr])
                res["model_resid"] = bl + mr.predict(te[feats])
            pts.append(pd.DataFrame(res))
            for q in (ql, qh):
                if q is None:
                    continue
                mq = H(loss="quantile", quantile=q, max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(
                    tr.loc[ok_tr, feats], tr.loc[ok_tr, tgt])
                yc = cal[tgt].to_numpy(); pc = mq.predict(cal[feats]); okc = np.isfinite(yc)
                # split conformal: shift so the calibration people reach the nominal one-sided level
                e = (yc - pc)[okc] if q > 0.5 else (pc - yc)[okc]
                shift = np.quantile(e, q if q > 0.5 else 1 - q)
                pq = mq.predict(te[feats]) + (shift if q > 0.5 else -shift)
                bnd.append(pd.DataFrame(dict(alias=te.alias, w=te.w, dosing=te.dosing, band=te.band, meal=te.meal,
                                             target=tgt, q=q, y=y, bound=pq, base=bl)))
            print(f"fold {k} {tgt} done", flush=True)
    P = pd.concat(pts); B = pd.concat(bnd)
    P.to_pickle(od / "point.pkl"); B.to_pickle(od / "bounds.pkl")
    S = summarize(P, B, loop)
    (od / "summary.json").write_text(json.dumps(S, indent=1))
    print(json.dumps(S, indent=1))
    return 0


def summarize(P: pd.DataFrame, B: pd.DataFrame, loop: bool) -> dict:
    def mae(d, c):
        ok = d.y.notna()
        return float(np.average(np.abs(d.y[ok] - d[c][ok]), weights=d.w[ok]))
    S = {"baseline": "Loop forecast (replayed)" if loop else "now + 15-min trend held 30 min", "point": {}, "bounds": {}}
    for tgt, d in P.groupby("target"):
        r = {"weighted_mae_model": round(mae(d, "model"), 2), "weighted_mae_baseline": round(mae(d, "base"), 2)}
        if "base_clip" in d:
            r["weighted_mae_loop_clipped_39"] = round(mae(d, "base_clip"), 2)
        if "model_resid" in d:
            r["weighted_mae_model_on_residual"] = round(mae(d, "model_resid"), 2)
        for s, q in d.groupby("dosing"):
            r[f"mae_{s}"] = [round(mae(q, "model"), 2), round(mae(q, "base"), 2)]
        for s, q in d.groupby("meal"):
            r[f"mae_{s}"] = [round(mae(q, "model"), 2), round(mae(q, "base"), 2)]
        S["point"][tgt] = r
    for (tgt, q), d in B.groupby(["target", "q"]):
        d = d[d.y.notna()].copy()
        d["cov"] = (d.y <= d.bound) if q > 0.5 else (d.y >= d.bound)
        r = {"nominal_one_sided": q if q > 0.5 else 1 - q,
             "coverage_weighted": round(float(np.average(d["cov"], weights=d.w)), 3),
             "mean_bound_minus_now": round(float(np.average(d.bound, weights=d.w)), 1)}
        for col in ("band", "meal", "dosing"):
            r[f"coverage_by_{col}"] = {k: round(float(np.average(g["cov"], weights=g.w)), 3) for k, g in d.groupby(col)}
        S["bounds"][f"{tgt}_q{q}"] = r
    return S


if __name__ == "__main__":
    raise SystemExit(main())
