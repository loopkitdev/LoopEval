#!/usr/bin/env python3
"""Goal item 3 under AGENTS.md's disturbance rule: what history adds beyond Loop's forecast
PLUS its calibrated expected disturbance (pilot donors with replayed forecasts).

Baseline B ('bias-corrected Loop'): Loop's forecast + the expected residual for its cell
(glucose band x decile of Loop's predicted change x 4-h block of the day), fit on TRAINING
people, + the person's own causal offset (the mean of their past residuals whose outcome was
already known, shrunk with 20 pseudo-observations).

Two history models, kept apart because the rule allows them different uses:
  E  EVIDENCE at the decision: the 3-h glucose shape relative to now, current glucose, trend,
     volatility, the last 30/60 min of non-insulin flux (ICE: a rise or a change in insulin
     response already under way), insulin delivered so far, Loop's forecast.
  X  E + EXPECTATION: hour, 24-h hourly means, the person's typical level and spread so far,
     time since their last meal-like rise and last carb entry, the mechanism states.
     These may tune alarm thresholds, bounds and a priced anticipation, never the forecast.

Outputs (3 folds by person; weighted with weight_cal):
  (a) point MAE by horizon -- diagnostic only
  (b) a rise under way: hit rate by +15 / +30 min from the trough of an unannounced meal-like
      rise, at matched false alarms per day (5-min decision steps)
  (c) 'no rise coming' confidence: P(no rise >= 30 mg/dL in 2 h); how many decisions reach
      90% and 95% confidence and how often they are right
  (d) the 4-h minimum's 10% lower bound: coverage and width, E / X vs B
  (e) meal-onset hazard: P(a meal-like rise starts within 30 / 60 min), expectation features
      only; Brier score against per-hour base rates, reliability by decile
  (f) the 4-h minimum's 10% lower bound conditional on NO meal (no rise start, no carb entry
      in the 4 h): the cap an anticipatory dose must respect
Writes ~/.loop-eval/broad_bed/predict/v2/summary.json (+ reliability.csv).
Run:  OMP_NUM_THREADS=6 nice -n 10 python3 predict_v2.py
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
from sklearn.ensemble import HistGradientBoostingRegressor as H

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predictability as PR                                  # noqa: E402
import unannounced_field as UF                               # noqa: E402
from lowdim import MECH                                      # noqa: E402

SETS = [x for x in os.environ.get("SETS", "").split(",") if x]   # e.g. SETS=e; empty = every set with forecasts
OUT = PR.OUT / ("v2" + ("_" + "_".join(SETS) if SETS else ""))
HZ = {"d30": "lf_fc30", "d60": "lf_fc60", "d120": "lf_fc120", "mn240": "lf_fc_min240", "mx240": "lf_fc_max240"}
MAXN = 600_000


def _load(a):
    return pd.read_pickle(PR.BED / "panels" / f"{a}.pkl")


def person_events(a: str) -> dict:
    """Trough times of meal-like rises (unannounced and announced) and carb entries; ICE series."""
    UF.S.load = _load
    f = UF.frame(a); f["alias"] = a
    E = UF.excursions(f)
    idx = f["idx"]
    meal = [e for e in E if e["cls"] in ("unannounced", "announced")
            and not (e.get("c_compress") or e.get("c_slow") or e.get("c_low90"))]
    return {"alias": a,
            "troughs": idx[[e["i"] for e in meal]] if meal else pd.DatetimeIndex([], tz="UTC"),
            "unann": idx[[e["i"] for e in meal if e["cls"] == "unannounced"]] if meal else pd.DatetimeIndex([], tz="UTC"),
            "carbs": idx[np.flatnonzero(f["carb"])],
            # a rise is KNOWN to be meal-like only once it has risen 40 mg/dL: causal features use this time
            "confirmed": idx[confirmed_rises(f["bg"])]}


def confirmed_rises(bg: np.ndarray) -> np.ndarray:
    """Causal rise confirmations, as 5-min grid indices: the input to 'since_rise'.

    A rise is confirmed at step j when glucose is >= 40 mg/dL above the lowest reading since the
    later of (j - 150 min) and the previous confirmation, that low is >= 70, and there is no
    reading < 70 in the 45 min before the low (a rebound). Uses readings up to j only, so a
    controller can compute it live; a meal-like rise's TROUGH time would leak the label (lesson 56)."""
    out, start = [], 0
    for j in range(len(bg)):
        if not np.isfinite(bg[j]):
            continue
        lo0 = max(start, j - 30)
        w = bg[lo0:j + 1]
        m = int(np.nanargmin(w)); low = w[m]
        if bg[j] - low >= 40 and low >= 70:
            pre = bg[max(lo0 + m - 9, 0):lo0 + m]
            if not (np.isfinite(pre).any() and np.nanmin(pre) < 70):
                out.append(j); start = j
    return np.array(out, int)


def add_context(t: pd.DataFrame, ev: dict) -> None:
    """Event labels and evidence/expectation columns per window (30-min windows)."""
    t["onset30"] = np.nan; t["onset60"] = np.nan; t["nomeal4h"] = np.nan
    t["since_rise"] = np.nan; t["since_carb"] = np.nan; t["ice30"] = np.nan; t["ice60"] = np.nan
    for a, g in t.groupby("alias"):
        e = ev.get(a)
        if e is None:
            continue
        tt = pd.DatetimeIndex(g.t)
        tr = e["troughs"].sort_values(); cb = e["carbs"].sort_values(); cf = e["confirmed"].sort_values()
        def nxt(ix, x):
            if not len(ix):
                return np.full(len(x), np.inf)
            j = ix.searchsorted(x, side="right")
            return np.where(j < len(ix), (ix[np.minimum(j, len(ix) - 1)] - x).total_seconds() / 60, np.inf)
        def prv(ix, x):
            if not len(ix):
                return np.full(len(x), np.nan)
            j = ix.searchsorted(x, side="right") - 1
            return np.where(j >= 0, (x - ix[np.maximum(j, 0)]).total_seconds() / 60, np.nan)
        nr = nxt(tr, tt); nc = nxt(cb, tt)
        t.loc[g.index, "onset30"] = (nr <= 30).astype(float)
        t.loc[g.index, "onset60"] = (nr <= 60).astype(float)
        t.loc[g.index, "nomeal4h"] = ((nr > 240) & (nc > 240)).astype(float)
        t.loc[g.index, "since_rise"] = np.minimum(prv(cf, tt), 1440)   # causal: since the last CONFIRMED rise
        t.loc[g.index, "since_carb"] = np.minimum(prv(cb, tt), 1440)
        p = _load(a)
        ice = p.ice_net.reindex(tt, method="ffill", tolerance=pd.Timedelta("5min"))
        r = p.ice_net.rolling(6, min_periods=4).mean().reindex(tt, method="ffill", tolerance=pd.Timedelta("5min"))
        r2 = p.ice_net.rolling(12, min_periods=8).mean().reindex(tt, method="ffill", tolerance=pd.Timedelta("5min"))
        t.loc[g.index, "ice30"] = r.to_numpy(); t.loc[g.index, "ice60"] = r2.to_numpy()


def finish(t: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Shape relative to now and Loop's forecast deltas; returns the evidence and expectation columns."""
    for j, c in enumerate(PR.G):
        t[f"s{j:03d}"] = t[c] - t.g036                         # shape relative to now (level-free)
    t["lf_dch60"] = t.lf_fc60 - t.g036; t["lf_dch120"] = t.lf_fc120 - t.g036
    t["lf_dmin"] = t.lf_fc_min240 - t.g036; t["lf_dmax"] = t.lf_fc_max240 - t.g036
    SH = [f"s{j:03d}" for j in range(36)]
    EV = SH + ["g036", "tr15", "vol3h", "vol1h", "ice30", "ice60", "ins30", "ins60", "ins120", "ins240", "ins_last30",
               "lf_dch60", "lf_dch120", "lf_dmin", "lf_dmax"]
    EXP = ["hour"] + PR.HH + ["p_mean", "p_sd", "since_rise", "since_carb"] + MECH
    return EV, EXP


def bias_corrected(tr: pd.DataFrame, te: pd.DataFrame, tgt: str) -> np.ndarray:
    """Loop + cell-calibrated expected residual (training people) + the person's causal offset."""
    col = HZ[tgt]
    def cells(d, edges=None):
        dch = d[col] - d.g036
        if edges is None:
            edges = np.unique(np.nanquantile(dch, np.linspace(0, 1, 11)))
        dec = np.clip(np.searchsorted(edges, dch, side="right") - 1, 0, len(edges) - 2)
        band = np.digitize(d.g036, [80, 120, 180, 250])
        blk = (d.hour // 4).astype(int)
        return pd.MultiIndex.from_arrays([band, dec, blk]), edges
    ctr, edges = cells(tr)
    res = tr[tgt] - (tr[col] - tr.g036)
    tab = res.groupby(ctr).median()
    glob = res.median()
    cte, _ = cells(te, edges)
    base = (te[col] - te.g036).to_numpy() + pd.Series(cte.map(tab), dtype=float).fillna(glob).to_numpy()
    # person causal offset: residual after cell correction, known only once its outcome is (horizon lag)
    lag = {"d30": 1, "d60": 2, "d120": 4, "mn240": 8, "mx240": 8}[tgt]
    r = te[tgt].to_numpy() - base
    off = pd.Series(r, index=te.index).groupby(te.alias.to_numpy()).transform(
        lambda s: (s.shift(lag).expanding().sum() / (s.shift(lag).expanding().count() + 20)).fillna(0))
    return base + off.to_numpy()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    t = pd.read_pickle(PR.BED / "lowdim" / "windows.pkl")
    F = PR.features(t)
    if not PR.attach_forecast(t):
        print("no forecasts"); return 1
    t = t[t.lf_fc30.notna() & t.lf_fc_min240.notna()].reset_index(drop=True)
    if SETS:
        st = pd.read_csv(PR.BED / "weights.csv").set_index("alias")["set"]
        t = t[t.alias.map(st).isin(SETS)].reset_index(drop=True)
    ppl = sorted(t.alias.unique())
    with ProcessPoolExecutor(6) as ex:
        evs = {e["alias"]: e for e in ex.map(person_events, ppl, chunksize=4)}
    add_context(t, evs)
    W = pd.read_csv(PR.BED / "weights.csv").set_index("alias")
    t["w"] = t.alias.map(W.weight_cal) / t.groupby("alias").alias.transform("size")
    t["dosing"] = t.alias.map(W.dosing)
    EV, EXP = finish(t)
    XS = EV + EXP
    rng = np.random.default_rng(0)
    fold = dict(zip(ppl, rng.integers(0, 3, len(ppl)))); t["fold"] = t.alias.map(fold)
    S = {"n_people": len(ppl), "n_windows": int(len(t)), "point": {}, "norise": {}, "bound_min": {}, "hazard": {}, "bound_min_nomeal": {}}
    P, NR, BD, HZr, BN = [], [], [], [], []
    for k in range(3):
        trp = [p for p in ppl if fold[p] != k]
        calp = set(rng.choice(trp, len(trp) // 5, replace=False))
        tr_all = t[t.fold != k]
        tr = tr_all[~tr_all.alias.isin(calp)]; cal = tr_all[tr_all.alias.isin(calp)]; te = t[t.fold == k]
        trs = tr.sample(min(MAXN, len(tr)), random_state=k)
        # (a) point
        for tgt in HZ:
            ok = trs[tgt].notna()
            b = bias_corrected(tr, te, tgt)
            row = {"target": tgt, "y": te[tgt].to_numpy(), "w": te.w.to_numpy(), "dosing": te.dosing.to_numpy(), "loop": (te[HZ[tgt]] - te.g036).to_numpy(), "B": b}
            for nm, cols in (("E", EV), ("X", XS)):
                m = H(max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(trs.loc[ok, cols], trs.loc[ok, tgt])
                row[nm] = m.predict(te[cols])
            P.append(pd.DataFrame(row))
        # (c) no rise >= 30 in 2 h
        y_tr = (trs.mx120 < 30).astype(int); y_te = (te.mx120 < 30).to_numpy()
        okm = trs.mx120.notna()
        bmx = bias_corrected(tr, te, "mx240")
        from sklearn.linear_model import LogisticRegression
        btr = bias_corrected(cal, tr.sample(min(200_000, len(tr)), random_state=1), "mx240")  # B's calibration fit
        trb = tr.sample(min(200_000, len(tr)), random_state=1)
        lr = LogisticRegression().fit(btr.reshape(-1, 1), (trb.mx120 < 30).astype(int))
        row = {"y": y_te, "w": te.w.to_numpy(), "dosing": te.dosing.to_numpy(), "B": lr.predict_proba(bmx.reshape(-1, 1))[:, 1]}
        for nm, cols in (("E", EV), ("X", XS)):
            c = HC(max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(trs.loc[okm, cols], y_tr[okm])
            row[nm] = c.predict_proba(te[cols])[:, 1]
        NR.append(pd.DataFrame(row)[te.mx120.notna().to_numpy()])
        # (d) 4-h min lower bound; (f) same, no-meal windows only
        for store, mask_tr, mask_cal, mask_te in ((BD, trs.mn240.notna(), cal.mn240.notna(), te.mn240.notna()),
                                                 (BN, trs.mn240.notna() & trs.nomeal4h.eq(1), cal.mn240.notna() & cal.nomeal4h.eq(1),
                                                  te.mn240.notna() & te.nomeal4h.eq(1))):
            row = {"y": te.mn240[mask_te].to_numpy(), "w": te.w[mask_te].to_numpy(), "g": te.g036[mask_te].to_numpy(), "dosing": te.dosing[mask_te].to_numpy()}
            bc = bias_corrected(tr, cal, "mn240")[mask_cal.to_numpy()]
            sh = np.quantile(bc - cal.mn240[mask_cal].to_numpy(), 0.9)
            row["B"] = bias_corrected(tr, te, "mn240")[mask_te.to_numpy()] - sh
            for nm, cols in (("E", EV), ("X", XS)):
                q = H(loss="quantile", quantile=0.1, max_iter=300, learning_rate=0.08, max_leaf_nodes=63).fit(
                    trs.loc[mask_tr, cols], trs.loc[mask_tr, "mn240"])
                s2 = np.quantile(q.predict(cal.loc[mask_cal, cols]) - cal.mn240[mask_cal].to_numpy(), 0.9)
                row[nm] = q.predict(te.loc[mask_te, cols]) - s2
            store.append(pd.DataFrame(row))
        # (e) meal-onset hazard, expectation features only (+ current level/trend as context)
        HZF = EXP + ["g036", "tr15"]
        for lab in ("onset30", "onset60"):
            okh = trs[lab].notna()
            c = HC(max_iter=300, learning_rate=0.05, max_leaf_nodes=31).fit(trs.loc[okh, HZF], trs.loc[okh, lab])
            base = trs[okh].groupby("hour")[lab].mean()
            HZr.append(pd.DataFrame({"label": lab, "y": te[lab].to_numpy(), "w": te.w.to_numpy(),
                                     "p": c.predict_proba(te[HZF])[:, 1], "p_hour": te.hour.map(base).fillna(trs[lab].mean()).to_numpy()}))
        print(f"fold {k} done", flush=True)
    wavg = lambda x, w: float(np.average(x, weights=w))
    Pd = pd.concat(P)
    for tgt, d in Pd.groupby("target"):
        ok = np.isfinite(d[["y", "loop", "B", "E", "X"]].to_numpy()).all(1); d = d[ok]
        S["point"][tgt] = {c: round(wavg(np.abs(d.y - d[c]), d.w), 2) for c in ("loop", "B", "E", "X")}
        S["point"][tgt]["bias_B"] = round(wavg(d.y - d.B, d.w), 2)
        S.setdefault("point_by_dosing", {})[tgt] = {str(s): {c: round(wavg(np.abs(g.y - g[c]), g.w), 2) for c in ("loop", "B", "E", "X")} for s, g in d.groupby("dosing")}
    N = pd.concat(NR)
    for c in ("B", "E", "X"):
        r = {"brier": round(wavg((N[c] - N.y) ** 2, N.w), 4)}
        for th in (0.9, 0.95):
            m = N[c] >= th
            r[f"share_decisions_ge{th}"] = round(float(N.w[m].sum() / N.w.sum()), 3)
            r[f"no_rise_rate_when_ge{th}"] = round(wavg(N.y[m], N.w[m]), 3) if m.any() else None
        S["norise"][c] = r
        S.setdefault("norise_by_dosing", {})[c] = {str(s): {"share_ge0.9": round(float(g.w[g[c] >= 0.9].sum() / g.w.sum()), 3), "right_when_ge0.9": round(wavg(g.y[g[c] >= 0.9], g.w[g[c] >= 0.9]), 3) if (g[c] >= 0.9).any() else None} for s, g in N.groupby("dosing")}
    S["norise"]["base_rate_no_rise"] = round(wavg(N.y, N.w), 3)
    for key, store in (("bound_min", BD), ("bound_min_nomeal", BN)):
        Bd = pd.concat(store)
        S[key] = {c: {"coverage": round(wavg(Bd.y >= Bd[c], Bd.w), 3), "mean_width_below_now": round(wavg(-Bd[c], Bd.w), 1),
                      "coverage_<100": round(wavg((Bd.y >= Bd[c])[Bd.g < 100], Bd.w[Bd.g < 100]), 3)}
                  for c in ("B", "E", "X")}
        S[key]["n"] = int(len(Bd))
        band = pd.cut(Bd.g, [0, 100, 140, 180, 1000], labels=["<100", "100-140", "140-180", ">180"])
        S[key + "_by_band"] = {str(b): {c: {"coverage": round(wavg(g.y >= g[c], g.w), 3), "width": round(wavg(-g[c], g.w), 1), "bound_mgdl": round(wavg(g.g + g[c], g.w), 1)} for c in ("B", "E", "X")} for b, g in Bd.groupby(band, observed=True)}
        S[key + "_by_dosing"] = {str(s): {c: {"coverage": round(wavg(g.y >= g[c], g.w), 3), "width": round(wavg(-g[c], g.w), 1)} for c in ("B", "E", "X")} for s, g in Bd.groupby("dosing")}
    Hd = pd.concat(HZr); rel = []
    for lab, d in Hd.groupby("label"):
        d = d[d.y.notna()]
        S["hazard"][lab] = {"base_rate": round(wavg(d.y, d.w), 4), "brier_model": round(wavg((d.p - d.y) ** 2, d.w), 5),
                            "brier_hour_base_rate": round(wavg((d.p_hour - d.y) ** 2, d.w), 5)}
        S["hazard"][lab]["skill_vs_hour"] = round(1 - S["hazard"][lab]["brier_model"] / S["hazard"][lab]["brier_hour_base_rate"], 3)
        dec = pd.qcut(d.p.rank(method="first"), 10, labels=False)
        for q, g in d.groupby(dec):
            rel.append({"label": lab, "decile": int(q), "mean_pred": wavg(g.p, g.w), "observed": wavg(g.y, g.w), "n": len(g)})
    pd.DataFrame(rel).to_csv(OUT / "reliability.csv", index=False)
    S["hazard"]["reliability"] = "reliability.csv"
    (OUT / "summary.json").write_text(json.dumps(S, indent=1))
    print(json.dumps(S, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
