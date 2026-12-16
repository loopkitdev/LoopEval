#!/usr/bin/env python3
"""Goal item 5: anatomy of the announced meal entered above 180 (broad bed, weighted), for C48.

One row per announced meal: carb entries (carbs.json, entryDate) of >= 5 g, entries within 15 min merged.
The grid step of a meal is the first 5-min step at or after its entryDate (where the panel's COB jumps).
A meal is kept when glucose at entry exists and nothing is disrupted from 1 h before to 4 h after.

Per meal:
  g0, tr15          glucose at entry and (g0 - g(-15 min)) / 15, mg/dL/min
  trough, late_min  the lowest glucose in the 3 h before entry and how long before entry it was
                    ("the rise's start"); rise_pre = g0 - trough
  hi_pre_min        minutes continuously above 180 up to the entry
  backdate_min      entryDate - startDate (how far the user dated the meal back)
  prev_carb_min     minutes since the previous meal (stacking)
  grams, cr, isf, target, iob0 (net IOB at entry)
  bolus             manual bolus from 15 min before to 30 min after the entry (U)
  meal_u            grams / CR;  corr_u = max(0, g0 - target) / ISF
  rec, requested    Loop's recommended bolus and what was requested, at the bolus decision nearest the
                    entry within -15..+30 min (bolus_decisions.parquet; absent for cycle donors)
  auto2h            automatic insulin in the 2 h after entry: automatic boluses + (delivered basal -
                    scheduled basal), U
  extra4h           all insulin above scheduled basal in the 4 h after entry (manual + automatic), U
  peak4h, min6h     max glucose in 4 h, min in 6 h after
  hi_after_min      minutes above 180 from entry until first back under 180 (capped at 6 h)
  hi4h_min          minutes above 180 in the 4 h after entry
  low6h             any reading < 70 in the 6 h after entry
  ice2h/4h, ia2h/4h  summed ICE_net (non-insulin appearance) and net insulin action over 2 / 4 h, mg/dL;
                    g(+4h) - g0 = ice4h - ia4h, so demand = (ice4h + g0 - target) / ISF and supplied = ia4h / ISF
  rise60            g0 - the lowest glucose in the 60 min up to the entry
  kind              meals entered > 180: late_on_rise if rise60 >= 40, else flat_high (research's C48 split)
  low2_5h, t70_2_5h any reading < 70 / minutes < 70 (and < 54) from 2 to 5 h after the entry
  need3h            max(0, (g(+3h) - target) / ISF - iob_net(+3h)): insulin still missing at +3 h by
                    Loop's own accounting (a lower bound on the shortfall)
Weights: a meal carries weight_cal / (person's days of CGM), so the weighted meal mix is the population's
per-person-day mix. Writes ~/.loop-eval/broad_bed/meal_anatomy/{meals.parquet,summary.json}.
Run:  nice -n 10 ~/.venv/bin/python meal_anatomy.py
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
import predictability as PR                                  # noqa: E402

LE = Path(os.path.expanduser(os.environ.get("LOOPEVAL_HOME", "~/.loop-eval")))
OUT = PR.BED / "meal_anatomy"
ROOTS = {"i": ("ice_v33/full", "ice_v32"), "e": ("ice_e32/full", "ice_e32"), "x": ("ice_x32/full", "ice_x32"),
         "c": ("cycle_v32/full", None)}
BD: dict = {}


def _bd(src):
    if src not in BD:
        BD[src] = None if src is None or not (LE / src / "bolus_decisions.parquet").exists() else \
            pd.read_parquet(LE / src / "bolus_decisions.parquet")
    return BD[src]


def person(a: str) -> pd.DataFrame | None:
    root, bsrc = ROOTS[a[0]]
    cf = LE / root / a / "carbs.json"
    pf = PR.BED / "panels" / f"{a}.pkl"
    if not cf.exists() or not pf.exists():
        return None
    p = pd.read_pickle(pf); p = p[~p.index.duplicated()]
    p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="5min"))
    c = pd.DataFrame(json.load(open(cf)))
    if c.empty:
        return None
    c["te"] = pd.to_datetime(c.entryDate, utc=True); c["ts"] = pd.to_datetime(c.startDate, utc=True)
    c = c[c.grams > 0].sort_values("te")
    grp = (c.te.diff() > pd.Timedelta("15min")).cumsum()
    c = c.groupby(grp).agg(te=("te", "first"), ts=("ts", "min"), grams=("grams", "sum")).reset_index(drop=True)
    c = c[(c.grams >= 5) & (c.te >= p.index[0]) & (c.te < p.index[-1])]
    if c.empty:
        return None
    bg = p.bg.to_numpy(float); n = len(p)
    dis = p.disrupted.fillna(True).astype(bool).to_numpy()
    man = p.manual_bolus_u.fillna(0).to_numpy(); auto = p.auto_bolus_u.fillna(0).to_numpy()
    ice = p.ice_net.to_numpy(float); ia = p.ia_net.to_numpy(float)
    tb = ((p.basal_eff - p.basal_sched) / 12).fillna(0).to_numpy()
    j0 = np.searchsorted(p.index.values, c.te.dt.tz_convert(None).values.astype("datetime64[ns]")
                         if p.index.tz is None else c.te.values, side="left")
    bd = _bd(bsrc)
    if bd is not None:
        bd = bd[bd.alias == a].copy()
        bd["t"] = pd.to_datetime(bd.t, utc=True); bd = bd.sort_values("t")
    days = np.isfinite(bg).sum() / 288
    prev_te = c.te.shift()
    rows = []
    for k, (r, j) in enumerate(zip(c.itertuples(), j0)):
        if j < 36 or j + 72 >= n or not np.isfinite(bg[j]) or dis[j - 12:j + 49].any():
            continue
        g0 = bg[j]
        tr = (g0 - bg[j - 3]) / 15 if np.isfinite(bg[j - 3]) else np.nan
        w = bg[j - 36:j + 1]
        if np.isfinite(w).sum() < 25:
            continue
        m = int(np.nanargmin(w)); trough = w[m]
        hp = 0
        while j - hp >= 0 and np.isfinite(bg[j - hp]) and bg[j - hp] > 180 and hp < 288:
            hp += 1
        isf, cr, tgt = p.isf.iat[j], p.cr.iat[j], p.target_lo.iat[j]
        bol = man[j - 3:j + 7].sum()
        rec = req = np.nan
        if bd is not None and len(bd):
            s = bd[(bd.t >= r.te - pd.Timedelta("15min")) & (bd.t <= r.te + pd.Timedelta("30min"))]
            if len(s):
                q = s.iloc[(s.t - r.te).abs().argmin()]; rec, req = q.rec, q.requested
        aft = bg[j:j + 73]
        ha = 0
        while ha < 72 and not (np.isfinite(aft[ha]) and aft[ha] <= 180):
            ha += 1
        g3 = bg[j + 36]
        need = max(0.0, (g3 - tgt) / isf - p.iob_net.iat[j + 36]) if np.isfinite(g3) and isf > 0 else np.nan
        rows.append(dict(
            alias=a, te=r.te, hour=int(p.tod_min.iat[j] // 60), grams=r.grams,
            backdate_min=(r.te - r.ts).total_seconds() / 60,
            prev_carb_min=(r.te - prev_te.iat[k]).total_seconds() / 60 if k else np.nan,
            g0=g0, tr15=tr, trough=trough, late_min=(36 - m) * 5, rise_pre=g0 - trough, hi_pre_min=hp * 5,
            isf=isf, cr=cr, target=tgt, iob0=p.iob_net.iat[j],
            bolus=bol, meal_u=r.grams / cr, corr_u=max(0.0, g0 - tgt) / isf, rec=rec, requested=req,
            auto2h=auto[j:j + 24].sum() + tb[j:j + 24].sum(),
            extra4h=man[j:j + 48].sum() + auto[j:j + 48].sum() + tb[j:j + 48].sum(),
            peak4h=np.nanmax(bg[j:j + 49]), min6h=np.nanmin(bg[j:j + 73]),
            hi_after_min=ha * 5 if g0 > 180 else 0, hi4h_min=5 * int(np.nansum(bg[j:j + 48] > 180)),
            low6h=bool(np.nanmin(bg[j:j + 73]) < 70), g3h=g3, need3h=need, days=days,
            g2h=bg[j + 24], g4h=bg[j + 48], sd_entry=(r.te - r.ts).total_seconds() != 0,
            ice2h=np.nansum(ice[j:j + 24]), ice4h=np.nansum(ice[j:j + 48]),
            ia2h=np.nansum(ia[j:j + 24]), ia4h=np.nansum(ia[j:j + 48]),
            ice_ok=np.isfinite(ice[j:j + 48]).mean(),
            rise60=g0 - np.nanmin(bg[j - 12:j + 1]),
            low2_5h=bool(np.nanmin(bg[j + 24:j + 61]) < 70), low54_2_5h=bool(np.nanmin(bg[j + 24:j + 61]) < 54),
            t70_2_5h=5 * int(np.nansum(bg[j + 24:j + 61] < 70)), t54_2_5h=5 * int(np.nansum(bg[j + 24:j + 61] < 54))))
    return pd.DataFrame(rows) if rows else None


def wq(x, w, q):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w)[o]
    c = np.cumsum(w) / w.sum()
    return float(np.interp(q, c, x))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    W = pd.read_csv(PR.BED / "weights.csv").set_index("alias")
    A = pd.read_csv(PR.BED / "announce.csv").set_index("alias")
    with ProcessPoolExecutor(8) as ex:
        res = [r for r in ex.map(person, sorted(W.index), chunksize=4) if r is not None]
    M = pd.concat(res, ignore_index=True)
    M["w"] = W.weight_cal.reindex(M.alias).to_numpy() / M.days
    M["dosing"] = W.dosing.reindex(M.alias).to_numpy()
    M["announce"] = pd.cut(A.announced_share.reindex(M.alias), [-0.01, 0.25, 0.75, 1.01],
                           labels=["rare", "partial", "full"]).astype(str).to_numpy()
    M["high"] = M.g0 > 180
    # research's split for C48 / C48c: a trough-to-entry rise of >= 40 mg/dL within 60 min = a late entry on a
    # rise under way; otherwise a meal on a flat or falling high. prior_meal: another entry in those 60 min + 45.
    M["kind"] = np.where(~M.high, "", np.where(M.rise60 >= 40, "late_on_rise", "flat_high"))
    M["prior_meal"] = M.prev_carb_min < 105
    M.to_parquet(OUT / "meals.parquet")
    print(len(M), "meals", M.alias.nunique(), "people", M.high.mean().round(3), "high")
    summarize(M)
    return 0


def wm(d, c):
    x = d[c]; ok = x.notna()
    return float((x[ok] * d.w[ok]).sum() / d.w[ok].sum())


def summarize(M: pd.DataFrame) -> None:
    """Weighted tables behind the item-5 handoff -> summary.json and cells.csv."""
    M = M[M.g0 >= 70].copy()
    M["to180_2h"] = np.clip((M.g2h - 180) / M.isf, 0, None)
    M["iceu4"] = M.ice4h / M.isf; M["gap2"] = (M.g2h - M.target) / M.isf
    M["stack3h"] = (M.prev_carb_min < 180).astype(float)
    M["band"] = pd.cut(M.g0, [69, 180, 250, 999], labels=["70-180", "180-250", ">250"]).astype(str)
    cols = ["g0", "tr15", "late_min", "rise_pre", "hi_pre_min", "grams", "meal_u", "corr_u", "iob0", "bolus", "rec",
            "auto2h", "extra4h", "iceu4", "peak4h", "hi4h_min", "low6h", "gap2", "to180_2h", "need3h", "stack3h"]
    S = {"weighted_share_entered_above_180": wm(M.assign(h=M.high.astype(float)), "h"),
         "by_band": {b: {c: wm(d, c) for c in cols} | {"share": float(d.w.sum() / M.w.sum())}
                     for b, d in M.groupby("band")}}
    H = M[M.high].copy()
    H["cov0"] = (H.iob0 + H.bolus) / (H.meal_u + H.corr_u)
    ok = H.rec > 0.1
    S["requested_over_rec_median"] = wq((H.requested / H.rec)[ok], H.w[ok], 0.5)
    S["bolus_over_carbs_cr_median"] = wq(H.bolus / H.meal_u, H.w, 0.5)
    S["quantiles_high"] = {c: [wq(H[c].fillna(0), H.w, q) for q in (.1, .25, .5, .75, .9)]
                           for c in ["late_min", "rise_pre", "tr15", "g0", "hi_pre_min", "grams"]}
    hiw = H.hi4h_min * H.w
    rows = []
    cuts = {"trend": pd.cut(H.tr15, [-99, -0.5, 0.5, 1.5, 99]), "hi_pre": pd.cut(H.hi_pre_min, [-1, 30, 90, 180, 1e4]),
            "g0": pd.cut(H.g0, [180, 220, 260, 300, 999]), "grams": pd.cut(H.grams, [0, 14, 29, 49, 999]),
            "cov0": pd.qcut(H.cov0, 5), "dosing": H.dosing, "announce": H.announce,
            "hour": pd.cut(H.hour, [-1, 5, 10, 16, 21, 23]),
            "gate": pd.Series(np.where((H.hi_pre_min >= 60) & (H.tr15 > -0.5), "in", "out"), index=H.index)}
    for nm, c in cuts.items():
        for k, d in H.groupby(c, observed=True):
            rows.append(dict(split=nm, cell=str(k), meals=d.w.sum() / H.w.sum(), tar=hiw[d.index].sum() / hiw.sum(),
                             **{x: wm(d, x) for x in ["hi4h_min", "low6h", "to180_2h", "g0", "stack3h"]}))
    pd.DataFrame(rows).to_csv(OUT / "cells.csv", index=False)
    P = M.groupby("alias").agg(w=("w", "first"), days=("days", "first"), share=("high", "mean"), hi=("high", "sum"))
    P["w"] *= P.days; P["hpd"] = P.hi / P.days
    P = P.sort_values("hpd", ascending=False)
    c = (P.hpd * P.w).cumsum() / (P.hpd * P.w).sum(); cw = P.w.cumsum() / P.w.sum()
    S["people"] = {"n": int(len(P)), "share_quantiles": [wq(P.share, P.w, q) for q in (.1, .25, .5, .75, .9)],
                   "top10pct_carry": float(np.interp(.1, cw, c)), "top25pct_carry": float(np.interp(.25, cw, c))}
    S["p_high_by_hour"] = M.assign(h=M.high.astype(float)).groupby("hour").apply(
        lambda d: float((d.h * d.w).sum() / d.w.sum())).to_dict()
    K = H.copy(); K["kind2"] = K.kind + np.where(K.prior_meal, "+prior_meal", "")
    kk = []
    for col in ("kind", "kind2"):
        for k, d in K.groupby(col):
            kk.append(dict(split=col, kind=k, meals=d.w.sum() / K.w.sum(), tar=hiw[d.index].sum() / hiw.sum(),
                           **{x: wm(d, x) for x in ["g0", "tr15", "rise60", "hi_pre_min", "grams", "bolus", "meal_u",
                                                    "corr_u", "iob0", "auto2h", "hi4h_min", "hi_after_min", "to180_2h",
                                                    "low2_5h", "low54_2_5h", "t70_2_5h", "t54_2_5h", "low6h"]}))
    pd.DataFrame(kk).to_csv(OUT / "kinds.csv", index=False)
    (OUT / "summary.json").write_text(json.dumps(S, indent=1, default=float))


if __name__ == "__main__":
    raise SystemExit(main())
