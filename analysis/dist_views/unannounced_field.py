#!/usr/bin/env python3
"""Unannounced meals in the field, on the representative cohort (GOALS.md 2026-12-05).

EXCURSIONS are defined from glucose alone, retrospectively, so that the detector
being scored never defines its own truth:
  trough  the lowest reading within +-30 min, at or above 70 mg/dL (a rise from
          under 70 is a post-low rebound, usually rescue carbs: kept apart)
  peak    the highest reading in the next 150 min; the excursion counts if
          peak - trough >= 40 mg/dL. The next search starts after the peak.
  class   'announced' if a carb entry falls from trough-45 to the peak,
          'rebound' if the trough is under 70 or a reading under 70 falls in the
          45 min before it, else 'unannounced'.
Disrupted stretches (trough-60 .. peak+240) are skipped.

(a) Attribution: every minute above 180 is assigned to the most recent excursion
    starting within the previous 4 h (announced / unannounced / rebound), else
    'no excursion'. Reported as shares of time above 180, i.e. of TIR lost high.
(b) Detection, CAUSAL: a detector sees only readings up to t. Two detectors:
      velocity  15-min velocity >= th (2-h refractory)
      gated     velocity >= 0.6, then a score from what is known at the alarm
                (level, last 5-min step, 3-h range and low, step noise, hour,
                insulin over the last 1 h and 3 h above schedule), trained on
                OTHER people (5-fold by person) to predict a >= 40 mg/dL rise
    A real excursion is detected by +L min if an alarm falls in [trough, trough+L].
    A false alarm is one with no excursion trough from alarm-60 to alarm+15 and
    no carb entry from alarm-60 to alarm+15.
(c) Size and timing: rise (mg/dL), carb-equivalent grams = sum of ice_net over
    trough..peak+60 min x CR / ISF (Loop's own schedule values: the same
    bookkeeping Loop would use for an entry), local hour, count per day.

Writes OUT/unann/{excursions.csv, alarms.csv, summary.json}.
Run:  nice -n 10 python3 unannounced_field.py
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

UOUT = S.OUT / "unann"
REFR = 24


def frame(alias: str) -> dict:
    p = S.load(alias)
    p = p[~p.index.duplicated()]
    p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="5min"))
    sch = p.basal_sched.to_numpy()
    unit = float(np.nanmedian(sch[sch > 0]))
    return dict(
        bg=p.bg.to_numpy(float), dis=p.disrupted.fillna(True).astype(bool).to_numpy(),
        u=((p.basal_eff / 12 + p.bolus_u.fillna(0)) / (unit / 12)).to_numpy(float),
        carb=np.r_[0, np.diff(p.cob.fillna(0).to_numpy())] > 0,
        ice=p.ice_net.to_numpy(float), isf=p.isf.to_numpy(float), cr=p.cr.to_numpy(float),
        hour=(p.tod_min.to_numpy() // 60), n=len(p), idx=p.index)


def excursions(f: dict) -> list[dict]:
    bg, n = f["bg"], f["n"]
    s = pd.Series(bg)
    lmin = s.rolling(13, center=True, min_periods=9).min().to_numpy()
    out, i = [], 12
    while i < n - 30:
        if not (np.isfinite(bg[i]) and bg[i] == lmin[i]):
            i += 1; continue
        w = bg[i:i + 31]
        if np.isfinite(w).mean() < 0.8:
            i += 1; continue
        k = int(np.nanargmax(w)); pk = i + k
        if bg[pk] - bg[i] < 40:
            i += 1; continue
        lo, hi = max(i - 12, 0), min(pk + 48, n)
        if f["dis"][lo:hi].any():
            i = pk + 1; continue
        pre_low = np.nanmin(bg[max(i - 9, 0):i + 1]) < 70
        if f["carb"][max(i - 9, 0):pk + 1].any():
            cls = "announced"
        elif bg[i] < 70 or pre_low:
            cls = "rebound"
        else:
            cls = "unannounced"
        e = min(pk + 12, n)
        isf = np.nanmedian(f["isf"][i:e]); cr = np.nanmedian(f["cr"][i:e])
        grams = np.nansum(f["ice"][i:e]) * cr / isf if isf > 0 else np.nan
        out.append(dict(i=i, pk=pk, cls=cls, **causes(f, i, pk), trough=bg[i], peak=bg[pk], rise=bg[pk] - bg[i],
                        t_rise=k * 5, grams_eq=grams, hour=int(f["hour"][i])))
        i = pk + 1
    return out


SITES: dict = {}


def causes(f: dict, i: int, pk: int) -> dict:
    """Non-meal explanations an unannounced excursion may have, from data up to its peak.
    low90     a reading < 70 within 90 min before the trough (rebound / rescue carbs)
    withheld  delivery over the 60 min before the trough <= 25% of schedule (post-suspend rebound)
    compress  night (22-07 h) trough reached by a fall of >= 30 mg/dL in the prior 60 min, and the
              peak back within 15 mg/dL of the pre-fall level (compression-low recovery)
    slow      night (00-09 h) rise whose steepest 15-min velocity stays < 1.0 mg/dL/min (dawn-type ramp)
    site      a site change from 12 h before the trough to 6 h after: twiist cannula primes, and Omnipod
              pod changes inferred from runs of Loop's 'No pod paired' errors (ice/pull_pod_changes.py)"""
    bg, u = f["bg"], f["u"]
    h = int(f["hour"][i]); night_c = h >= 22 or h < 7
    pre = bg[max(i - 18, 0):i + 1]
    low90 = bool(np.nanmin(pre) < 70) if np.isfinite(pre).any() else False
    uu = u[max(i - 12, 0):i]
    withheld = bool(np.nanmean(uu) <= 0.25) if np.isfinite(uu).any() else False
    b60 = bg[max(i - 12, 0):i]
    pre_lvl = np.nanmax(b60) if np.isfinite(b60).any() else np.nan
    compress = bool(night_c and np.isfinite(pre_lvl) and pre_lvl - bg[i] >= 30 and bg[pk] - pre_lvl <= 15)
    v = (bg[i + 3:pk + 1] - bg[i:pk - 2]) / 15 if pk - i >= 3 else np.array([np.nan])
    slow = bool(h < 9 and np.isfinite(v).any() and np.nanmax(v) < 1.0)
    st = SITES.get(f.get("alias"))
    t0 = f["idx"][i]
    site = bool(st is not None and len(st) and (((st >= t0 - pd.Timedelta(hours=12)) & (st <= t0 + pd.Timedelta(hours=6))).any()))
    return dict(c_low90=low90, c_withheld=withheld, c_compress=compress, c_slow=slow, c_site=site)


def alarm_feats(f: dict, i: int) -> dict:
    x, u = f["bg"], f["u"]
    v = lambda j: (x[j] - x[j - 3]) / 15
    age = np.arange(72)[::-1] * 5 + 2.5
    uu = u[i - 71:i + 1]
    r = dict(bg=x[i], v15=v(i), v5=(x[i] - x[i - 1]) / 5, min3h=np.nanmin(x[i - 36:i + 1]),
             rng3h=np.nanmax(x[i - 36:i + 1]) - np.nanmin(x[i - 36:i + 1]),
             noise=np.nanstd(np.diff(np.diff(x[i - 12:i + 1]))), hour=f["hour"][i])
    for hl in (60, 180):
        w = 0.5 ** (age / hl); r[f"ins{hl}"] = np.nansum((uu - 1) * w) / w.sum()
    return r


def candidates(f: dict) -> pd.DataFrame:
    """Every 5-min step with 15-min velocity >= 0.6 and nothing disrupted in the last hour:
    the steps at which a detector may fire. Features use readings up to the step only."""
    x, u = f["bg"], pd.Series(f["u"]).fillna(1.0).to_numpy() - 1
    v15 = np.r_[[np.nan] * 3, x[3:] - x[:-3]] / 15
    v5 = np.r_[np.nan, np.diff(x)] / 5
    s = pd.Series(x)
    mn = s.rolling(37, min_periods=30).min().to_numpy(); mx = s.rolling(37, min_periods=30).max().to_numpy()
    d2 = pd.Series(np.r_[[np.nan] * 2, np.diff(np.diff(x))]).rolling(11, min_periods=8).std().to_numpy()
    age = np.arange(72) * 5 + 2.5
    ins = {}
    for hl in (60, 180):
        w = 0.5 ** (age / hl); w = w / w.sum()
        ins[hl] = np.convolve(u, w)[:len(u)]
    dis = pd.Series(f["dis"].astype(float)).rolling(13, min_periods=1).max().to_numpy() > 0
    i = np.flatnonzero((v15 >= 0.6) & ~dis & (np.arange(len(x)) >= 72))
    return pd.DataFrame(dict(i=i, bg=x[i], v15=v15[i], v5=v5[i], min3h=mn[i], rng3h=(mx - mn)[i],
                             noise=d2[i], hour=f["hour"][i], ins60=ins[60][i], ins180=ins[180][i]))


def fire(steps: np.ndarray) -> np.ndarray:
    """First step of each burst, with a 2-h refractory after every alarm."""
    out, last = [], -10**9
    for i in np.sort(steps):
        if i - last >= REFR:
            out.append(i); last = i
    return np.array(out, int)


def alarms(f: dict, th: float) -> np.ndarray:
    x = f["bg"]
    v = np.r_[[np.nan] * 3, x[3:] - x[:-3]] / 15
    idx, last = [], -10**9
    for i in np.flatnonzero(v >= th):
        if i - last >= REFR and i >= 72 and not f["dis"][i - 12:i + 1].any():
            idx.append(i); last = i
    return np.array(idx, int)


def main() -> int:
    UOUT.mkdir(exist_ok=True)
    co = S.cohort("modelling")
    W = pd.read_csv(S.OUT / "rep_weights.csv").set_index("alias")
    tc = pd.read_pickle(S.OUT / "twiist_changes.pkl")
    tc = tc[tc.subType.eq("prime") & tc.target.eq("cannula")]
    for a_, g_ in tc.groupby("alias"):
        SITES[a_] = pd.DatetimeIndex(g_.t).sort_values()
    # Omnipod: pod changes inferred from runs of Loop's 'No pod paired' errors (ice/pull_pod_changes.py);
    # the new pod is paired at the end of the run
    pc = pd.read_pickle(S.OUT / "ice" / "pod_changes.pkl")
    for a_, g_ in pc.groupby("alias"):
        SITES[a_] = SITES.get(a_, pd.DatetimeIndex([], tz="UTC")).append(pd.DatetimeIndex(g_.t_end)).sort_values()
    exc, alm, att, days = [], [], [], {}
    for a in co.alias:
        try:
            f = frame(a); f["alias"] = a
        except Exception as ex:                       # noqa: BLE001
            print(f"  {a}: {type(ex).__name__} {ex}"); continue
        ok = np.isfinite(f["bg"]) & ~f["dis"]
        days[a] = ok.sum() / 288
        E = excursions(f)
        for e in E:
            e["alias"] = a
            e["sub"] = e["cls"]
            if e["cls"] == "unannounced":
                e["sub"] = ("unann_nonmeal" if (e["c_compress"] or e["c_slow"] or e["c_low90"])
                            else "unann_withheld" if e["c_withheld"] else "unann_meal")
        exc += E
        # (a) attribution of time above 180
        lab = np.full(f["n"], "none", dtype=object)
        for e in sorted(E, key=lambda z: z["i"]):
            lab[e["i"]:min(e["i"] + 48, f["n"])] = e["sub"]
        hi = ok & (f["bg"] > 180)
        for k in ("announced", "unann_meal", "unann_withheld", "unann_nonmeal", "rebound", "none"):
            att.append(dict(alias=a, cls=k, min_hi=5 * int((hi & (lab == k)).sum()),
                            min_ok=5 * int(ok.sum())))
        # (b) alarms at a low trigger, with features and truth
        tr = np.array([e["i"] for e in E], int)
        C = candidates(f)
        ii = C.i.to_numpy()
        if len(tr):
            j = np.searchsorted(tr, ii - 12)
            C["real"] = (j < len(tr)) & (tr[np.minimum(j, len(tr) - 1)] <= ii + 3)
        else:
            C["real"] = False
        cc = np.r_[0, np.cumsum(f["carb"])]
        C["carb"] = (cc[np.minimum(ii + 4, f["n"])] - cc[np.maximum(ii - 12, 0)]) > 0
        C["alias"] = a
        alm.append(C)
    X = pd.DataFrame(exc); A = pd.concat(alm, ignore_index=True); T = pd.DataFrame(att)
    X.to_csv(UOUT / "excursions.csv", index=False)
    T.to_csv(UOUT / "attribution.csv", index=False)
    pd.Series(days, name="days").rename_axis("alias").to_csv(UOUT / "days.csv")

    # gated score, 5-fold by person
    from sklearn.ensemble import HistGradientBoostingClassifier as HC
    F = ["bg", "v15", "v5", "min3h", "rng3h", "noise", "hour", "ins60", "ins180"]
    ppl = A.alias.unique(); rng = np.random.default_rng(0); fold = dict(zip(ppl, rng.integers(0, 5, len(ppl))))
    A["fold"] = A.alias.map(fold); A["score"] = np.nan
    for k in range(5):
        trn, te = A.fold != k, A.fold == k
        tix = A.index[trn]; tix = rng.choice(tix, min(len(tix), 400_000), replace=False)
        m = HC(max_iter=300, learning_rate=0.05, max_leaf_nodes=31).fit(A.loc[tix, F], A.loc[tix, "real"])
        A.loc[te, "score"] = m.predict_proba(A.loc[te, F])[:, 1]
    A.to_pickle(UOUT / "candidates.pkl")
    print(f"{len(X):,} excursions, {len(A):,} candidate steps, {len(co)} people", flush=True)
    summarize()
    return 0


def wmed(x, w):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w)[o]
    return float(x[np.searchsorted(np.cumsum(w) / w.sum(), 0.5)])


def summarize() -> None:
    W = pd.read_csv(S.OUT / "rep_weights.csv").set_index("alias")
    X = pd.read_csv(UOUT / "excursions.csv"); A = pd.read_pickle(UOUT / "candidates.pkl")
    T = pd.read_csv(UOUT / "attribution.csv"); D = pd.read_csv(UOUT / "days.csv").set_index("alias").days
    ppl = W.index.intersection(D.index)
    groups = {"weighted cohort": ppl}
    groups.update({f"dosing {k}": W.index[W.dosing.eq(k)].intersection(ppl) for k in ["<3", "3-4", "4-6", ">6"]})
    out = {}
    # (a) per person shares, then weighted / stratum medians
    piv = T.pivot_table(index="alias", columns="cls", values="min_hi", aggfunc="sum").fillna(0)
    tot = piv.sum(1); okm = T.groupby("alias").min_ok.first()
    sh = piv.div(tot.replace(0, np.nan), axis=0)
    hi_pct = 100 * tot / okm
    # (c) per person rates and sizes
    U = X[X.cls.eq("unannounced")]
    per = pd.DataFrame({"unann_per_day": U.groupby("alias").size() / D,
                        "ann_per_day": X[X.cls.eq("announced")].groupby("alias").size() / D}).reindex(ppl).fillna(0)
    for g, idx in groups.items():
        w = W.weight.reindex(idx).to_numpy() if g == "weighted cohort" else np.ones(len(idx))
        r = {"n": int(len(idx))}
        sh["unannounced"] = sh[["unann_meal", "unann_withheld", "unann_nonmeal"]].sum(1)
        sh["meal_like"] = sh[["unann_meal", "unann_withheld"]].sum(1)
        for k in ["unannounced", "meal_like", "unann_meal", "unann_withheld", "unann_nonmeal", "announced", "rebound", "none"]:
            r[f"share_hi_{k}"] = round(wmed(sh[k].reindex(idx).fillna(0), w), 3)
        r["pct_time_above180"] = round(wmed(hi_pct.reindex(idx), w), 2)
        for k in ["unannounced", "meal_like", "unann_meal"]:
            r[f"tir_pts_lost_{k}"] = round(wmed((hi_pct * sh[k]).reindex(idx).fillna(0), w), 2)
        for k in ["unann_per_day", "ann_per_day"]:
            r[k] = round(wmed(per[k].reindex(idx), w), 2)
        Ug = U[U.alias.isin(idx)]
        ww = W.weight.reindex(Ug.alias).to_numpy() / Ug.groupby("alias").alias.transform("size").to_numpy() \
            if g == "weighted cohort" else np.ones(len(Ug))
        for c in ["rise", "grams_eq", "t_rise"]:
            v = Ug[c].to_numpy(float); m = np.isfinite(v)
            q = [wmed(v[m] * 0 + v[m], ww[m])]
            r[f"{c}_median"] = round(q[0], 1)
            r[f"{c}_p10_p90"] = [round(float(np.nanpercentile(v, 10)), 1), round(float(np.nanpercentile(v, 90)), 1)]
        hh = np.bincount(Ug.hour.astype(int), weights=ww, minlength=24); hh = hh / hh.sum()
        r["hour_share_by_block"] = {b: round(float(hh[s:e].sum()), 3) for b, (s, e) in
                                    {"00-06": (0, 6), "06-11": (6, 11), "11-15": (11, 15), "15-20": (15, 20), "20-24": (20, 24)}.items()}
        # (b) detection at +15/+30/+45 and false alarms per day, for unannounced excursions
        Ag = A[A.alias.isin(idx)]; Dg = D.reindex(idx)
        Xg = X[X.alias.isin(idx)]
        for tag, keep in [("all_unannounced", ["unann_meal", "unann_withheld", "unann_nonmeal"]),
                          ("meal_like", ["unann_meal", "unann_withheld"]), ("strict_meal", ["unann_meal"])]:
            Ux = Xg[Xg["sub"].isin(keep)]
            wx = W.weight.reindex(Ux.alias).to_numpy() / Ux.groupby("alias").alias.transform("size").to_numpy() \
                if g == "weighted cohort" else np.ones(len(Ux))
            r[f"night_share_{tag}"] = round(float(wx[Ux.hour.to_numpy() < 6].sum() / wx.sum()), 3)
            r[f"per_day_{tag}"] = round(wmed((Ux.groupby("alias").size() / D).reindex(idx).fillna(0), w), 2)
            r[f"grams_eq_median_{tag}"] = round(wmed(Ux.grams_eq.fillna(0), wx), 1)
        det = {}
        rules = [("velocity>=%.1f" % th, Ag.v15 >= th) for th in (0.6, 1.0, 1.5, 2.0)]
        for q in (0.2, 0.3, 0.4, 0.5):
            rules.append((f"gated score>={q}", Ag.score >= q))
        for name, rule in rules:
            sel = Ag[rule]
            fired = {a: fire(g.i.to_numpy()) for a, g in sel.groupby("alias")}
            real = {a: set(g.i[g.real].tolist()) for a, g in sel.groupby("alias")}
            carb = {a: set(g.i[g.carb].tolist()) for a, g in sel.groupby("alias")}
            nonmeal = {a: set(g.i.tolist()) for a, g in Xg[Xg["sub"].eq("unann_nonmeal")].groupby("alias")}
            Um = Xg[Xg["sub"].isin(["unann_meal", "unann_withheld"])]
            mh = {15: 0, 30: 0, 45: 0}
            for a, ue in Um.groupby("alias"):
                ai = fired.get(a, np.zeros(0, int))
                for t0 in ue.i.to_numpy():
                    j = np.searchsorted(ai, t0)
                    if j < len(ai):
                        for L in mh:
                            mh[L] += (ai[j] - t0) * 5 <= L
            fa_nm = sum(sum(1 for i in v if (i not in real[a] and i not in carb[a]) or
                            any(0 <= i - t <= 15 // 5 + 12 for t in nonmeal.get(a, ()))) for a, v in fired.items()) / Dg.sum()
            hits = {15: 0, 30: 0, 45: 0}
            for a, ue in Ug.groupby("alias"):
                ai = fired.get(a, np.zeros(0, int))
                for t0 in ue.i.to_numpy():
                    j = np.searchsorted(ai, t0)
                    if j < len(ai):
                        lag = (ai[j] - t0) * 5
                        for L in hits:
                            hits[L] += lag <= L
            fa = sum(sum(1 for i in v if i not in real[a] and i not in carb[a]) for a, v in fired.items()) / Dg.sum()
            det[name] = {f"+{L}": round(hits[L] / max(len(Ug), 1), 3) for L in hits}
            det[name]["false_per_day"] = round(float(fa), 2)
            det[name]["meal_like"] = {f"+{L}": round(mh[L] / max(len(Um), 1), 3) for L in mh}
            det[name]["meal_like"]["false_per_day_incl_nonmeal_rises"] = round(float(fa_nm), 2)
        r["detection"] = det
        out[g] = r
    (UOUT / "summary.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "summary":
        summarize(); raise SystemExit(0)
    raise SystemExit(main())
