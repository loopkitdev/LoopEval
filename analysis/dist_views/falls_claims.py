#!/usr/bin/env python3
"""Every number the falls page prints, from runs/.../falls/ (falls.py) and the
panels. Writes person_full.csv, legs2.pkl, exposure.csv, hourly.npy, halves.csv,
ahead.csv and falls_claims.json. Run after falls.py, before falls_views.py."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S     # noqa: E402
import falls as F     # noqa: E402

O = S.OUT / "falls"
BANDS = [0, 100, 140, 180, 250, 400]
BN = ["< 100", "100–140", "140–180", "180–250", "> 250"]


def mpr(s):
    s = pd.Series(s).dropna()
    return dict(med=float(s.median()), p10=float(s.quantile(.1)), p90=float(s.quantile(.9)),
                min=float(s.min()), max=float(s.max()), n=int(len(s)))


def main():
    L = pd.read_pickle(O / "legs.pkl"); T = pd.read_pickle(O / "turns.pkl")
    P = pd.read_csv(O / "person.csv")
    co = S.cohort()
    P = P.merge(co[["alias", "tir", "bg_cv", "bg_mean", "tdd", "t70", "t54", "user_boluses_per_day",
                    "carb_entries_per_day", "sensor", "pump", "strategy"]], on="alias")
    L["fast"] = L.max15 >= 30; L["vfast"] = L.max15 >= 45
    L["band"] = pd.cut(L.start, [0, 140, 180, 250, 400], labels=["< 140", "140–180", "180–250", "> 250"])
    L["ctx"] = np.where(L.s_carb <= 240, "carb entry <=4h",
                        np.where(L.s_man <= 180, "manual bolus <=3h, no carbs", "neither"))
    L["c"] = L.ctx.map({"carb entry <=4h": 0, "manual bolus <=3h, no carbs": 1, "neither": 2})
    L["hr"] = (L.tod // 60).astype(int)
    L["half"] = L.groupby("alias").t.transform(lambda s: (s > s.min() + (s.max() - s.min()) / 2).astype(int))
    L["iobh"] = L.iob / L.basal.replace(0, np.nan)
    L["prev_rate"] = L.prev_rise / L.prev_dur
    g = L.groupby("alias")
    P["fast_day"] = P.alias.map(g.fast.sum()) / P.days
    P["vfast_day"] = P.alias.map(g.vfast.sum()) / P.days
    P["legs_day"] = P.n_legs / P.days
    C = {"n": int(len(P)), "person_days": float(P.days.sum()), "n_legs": int(len(L)),
         "n_fast": int(L.fast.sum()), "n_vfast": int(L.vfast.sum())}
    for c in ["share_fall1", "share_fall2", "share_fall3", "share_rise1", "share_rise2", "share_rise3",
              "drop15_p999", "drop30_p999", "drop60_p999", "drop15_max", "drop30_max", "drop60_max",
              "rise15_p999", "rise60_p999", "fast_day", "vfast_day", "legs_day", "flips1_day", "flips2_day",
              "swing_p1", "swing_p01"]:
        C[c] = mpr(P[c])
    C["lt1_week"] = int((P.fast_day * 7 < 1).sum()); C["ge2_day"] = int((P.fast_day >= 2).sum())
    C["rise_gt_fall2"] = int((P.share_rise2 > P.share_fall2).sum())

    # turnarounds
    Tp = T[T["trough"].isna()]; Tt = T[T["trough"] == True]   # noqa: E712
    for c in ("turn1", "turn2"):
        x = Tp[c].dropna()
        C[c] = dict(n=int(len(x)), p5=float(np.percentile(x, 5)), p25=float(np.percentile(x, 25)),
                    p50=float(np.percentile(x, 50)), p75=float(np.percentile(x, 75)),
                    le15=float((x <= 15).mean()), le20=float((x <= 20).mean()), le30=float((x <= 30).mean()),
                    person=mpr(Tp.groupby("alias")[c].median()))
    x = Tt.turn1.dropna()
    C["turn_trough"] = dict(n=int(len(x)), p50=float(np.percentile(x, 50)), le20=float((x <= 20).mean()),
                            person=mpr(Tt.groupby("alias").turn1.median()))
    P["turn1_med"] = P.alias.map(Tp.groupby("alias").turn1.median())
    C["turn_found"] = float(Tp.turn1.notna().mean())

    # how far
    C["by_start"] = {str(b): dict(n=int(len(s)), drop50=float(s["drop"].median()), drop90=float(s["drop"].quantile(.9)),
                                  fast=float(s.fast.mean()), end50=float(s.end.median()),
                                  low70=float((s.end < 70).mean()), low54=float((s.end < 54).mean()))
                     for b, s in L.groupby("band", observed=True)}
    F2 = L[L.fast].copy(); F2["b2"] = pd.cut(F2.bg_at2, BANDS, labels=BN)
    C["after2"] = {str(b): dict(n=int(len(s)), rem50=float(s.rem_after2.median()), rem10=float(s.rem_after2.quantile(.1)),
                                rem90=float(s.rem_after2.quantile(.9)), min50=float(s.min_after2.median()),
                                end50=float(s.end.median()), low70=float((s.end < 70).mean()),
                                low54=float((s.end < 54).mean()))
                   for b, s in F2.groupby("b2", observed=True)}
    C["fast_low70"] = float((F2.end < 70).mean()); C["fast_low54"] = float((F2.end < 54).mean())
    C["fast_drop"] = dict(p50=float(F2["drop"].median()), p90=float(F2["drop"].quantile(.9)),
                          dur50=float(F2.dur.median()))
    C["all_drop"] = dict(p50=float(L["drop"].median()), p90=float(L["drop"].quantile(.9)), dur50=float(L.dur.median()))
    vs = (F2.dur <= 25) & (F2.reb30 >= 0.8 * F2["drop"]); C["vshape_fast"] = float(vs.mean())
    pl = F2.groupby("alias").agg(n=("end", "size"), low70=("end", lambda s: (s < 70).mean()), drop50=("drop", "median"))
    pl = pl[pl.n >= 30]
    C["person_low70"] = mpr(pl.low70); C["person_drop50"] = mpr(pl.drop50)
    C["person_low70_vs_t70"] = float(spearmanr(pl.low70, P.set_index("alias").loc[pl.index].t70)[0])
    C["drop_vs_prev_rise"] = float((L["drop"] / L.prev_rise).median())

    # panels: exposure by context/hour, and the look-ahead table
    ex, ah = [], []
    for a in P.alias:
        p = S.load(a)
        bg = p.bg.to_numpy(float).copy(); bg[(bg <= 40.5) | (bg >= 399.5)] = np.nan
        ok = np.isfinite(bg); n = len(bg)
        cob = p.cob.to_numpy(float); carb = np.zeros(n, bool); carb[1:] = np.diff(cob) > 1
        sc = F._since(carb); sm = F._since(p.manual_bolus_u.to_numpy(float) > 0)
        ctx = np.where(sc <= 240, 0, np.where(sm <= 180, 1, 2))[ok]
        hr = (p.tod_min.to_numpy()[ok] // 60).astype(int)
        ex.append({"alias": a, **{f"e{c}": (ctx == c).sum() / 288 for c in range(3)},
                   **{f"h{h}": (hr == h).sum() / 288 for h in range(24)}})
        # look ahead 60 min from every reading: needs all 12 readings present
        raw = p.bg.to_numpy(float)              # keep 40s so a low still counts as a low
        r15 = np.full(n, np.nan); r15[3:] = (bg[3:] - bg[:-3]) / 15
        fut = np.full(n, np.nan)
        W = np.lib.stride_tricks.sliding_window_view(raw, 12)
        fut[:n - 12] = W[1:].min(axis=1)        # NaN if any reading missing
        m = np.isfinite(r15) & np.isfinite(fut) & (bg >= 70)
        ah.append(pd.DataFrame({"alias": a, "bg": bg[m], "r": r15[m], "fut": fut[m]}))
    E = pd.DataFrame(ex); E.to_csv(O / "exposure.csv", index=False); E = E.set_index("alias")
    A = pd.concat(ah, ignore_index=True)
    A["b"] = pd.cut(A.bg, [70, 100, 140, 180, 250, 400], labels=["70–100", "100–140", "140–180", "180–250", "> 250"], right=False)
    A["s"] = pd.cut(-A.r, [-99, 0.5, 1, 2, 3, 99], labels=["steady or rising", "0.5–1", "1–2", "2–3", "≥ 3"], right=False)
    tab = A.groupby(["b", "s"], observed=True).agg(n=("fut", "size"), low70=("fut", lambda s: (s < 70).mean()),
                                                   low54=("fut", lambda s: (s < 54).mean()),
                                                   drop50=("fut", lambda s: 0.0)).reset_index()
    A["dd"] = A.bg - A.fut
    tab["drop50"] = A.groupby(["b", "s"], observed=True).dd.median().to_numpy()
    tab["drop90"] = A.groupby(["b", "s"], observed=True).dd.quantile(.9).to_numpy()
    tab["people"] = A.groupby(["b", "s"], observed=True).alias.nunique().to_numpy()
    tab.to_csv(O / "ahead.csv", index=False)
    C["ahead"] = tab.to_dict("records")

    rates = {}
    for c, nm in enumerate(["carb", "manual", "neither"]):
        k = L[L.fast & (L.c == c)].groupby("alias").size().reindex(E.index).fillna(0) / E[f"e{c}"].where(E[f"e{c}"] >= 3)
        rates[nm] = k; C[f"rate_{nm}"] = mpr(k)
        C[f"expo_{nm}"] = float((E[f"e{c}"] / E[["e0", "e1", "e2"]].sum(1)).median())
    m = rates["carb"].notna() & rates["neither"].notna()
    C["carb_vs_neither"] = dict(n=int(m.sum()), higher=int((rates["carb"][m] > rates["neither"][m]).sum()),
                                ratio=float((rates["carb"][m] / rates["neither"][m].where(rates["neither"][m] > 0)).median()),
                                p=float(wilcoxon(rates["carb"][m], rates["neither"][m]).pvalue))
    C["ctx_share_fast"] = L[L.fast].ctx.value_counts(normalize=True).to_dict()
    hh = np.array([(L[L.fast & (L.hr == h)].groupby("alias").size().reindex(E.index).fillna(0)
                    / E[f"h{h}"].replace(0, np.nan)).to_numpy() for h in range(24)])
    np.save(O / "hourly.npy", hh); hm = np.nanmedian(hh, 1)
    C["hour"] = dict(night=float(hm[3:8].mean()), evening=float(hm[16:24].mean()), min=float(hm.min()), max=float(hm.max()))

    # who
    h = L[L.fast].groupby(["alias", "half"]).size().unstack(fill_value=0).reindex(P.alias).fillna(0)
    d = (P.set_index("alias").days / 2)
    H = pd.DataFrame({"alias": P.alias.values, "sensor": P.sensor.values,
                      "first_half": (h[0] / d).values, "second_half": (h[1] / d).values})
    H.to_csv(O / "halves.csv", index=False)
    C["split_half"] = float(np.corrcoef(H.first_half, H.second_half)[0, 1])
    C["split_half_by"] = {s: float(np.corrcoef(*H.loc[H.sensor == s, ["first_half", "second_half"]].to_numpy().T)[0, 1])
                          for s in ("Dexcom G7", "Libre 3")}
    C["assoc"] = {c: float(spearmanr(P.fast_day, P[c], nan_policy="omit")[0])
                  for c in ["tir", "bg_cv", "bg_mean", "t70", "t54", "tdd", "user_boluses_per_day", "carb_entries_per_day"]}
    C["assoc_within"] = {s: {c: float(spearmanr(P.loc[P.sensor == s, "fast_day"], P.loc[P.sensor == s, c], nan_policy="omit")[0])
                             for c in ["tir", "bg_cv", "bg_mean", "tdd"]} for s in ("Dexcom G7", "Libre 3")}
    C["by_sensor"] = {s: dict(n=int(len(x)), fast_day=float(x.fast_day.median()), vfast_week=float(x.vfast_day.median() * 7),
                              turn=float(x.turn1_med.median()), d15=float(x.drop15_p999.median()))
                      for s, x in P.groupby("sensor") if len(x) >= 10}
    ag = pd.read_csv(S.OUT / "age.csv"); ac = [c for c in ag.columns if "age" in c.lower()][0]
    Ag = P.merge(ag[["alias", ac]], on="alias").dropna(subset=[ac]); Ag = Ag[Ag[ac] >= 3]
    Ag["ab"] = pd.cut(Ag[ac], [0, 13, 18, 26, 50, 120], right=False, labels=["under 13", "13–17", "18–25", "26–49", "50 and over"])
    C["age"] = dict(n=int(len(Ag)), rho=float(spearmanr(Ag.fast_day, Ag[ac])[0]),
                    bands={str(b): dict(n=int(len(x)), fast_day=float(x.fast_day.median()), d15=float(x.drop15_p999.median()))
                           for b, x in Ag.groupby("ab", observed=True)},
                    within={s: float(spearmanr(Ag.loc[Ag.sensor == s, "fast_day"], Ag.loc[Ag.sensor == s, ac])[0])
                            for s in ("Dexcom G7", "Libre 3")})
    # insulin on board at the peak, fast against slower, same person, same start band
    C["iob"] = {}
    for b in ["140–180", "180–250", "> 250"]:
        dd = L[L.band == b].groupby(["alias", "fast"]).iobh.median().unstack().dropna()
        C["iob"][b] = dict(slow=float(dd[False].median()), fast=float(dd[True].median()),
                           higher=int((dd[True] > dd[False]).sum()), n=int(len(dd)))
    rr = [spearmanr(x.max15, x.prev_rate, nan_policy="omit")[0] for _, x in L.groupby("alias") if x.prev_rate.notna().sum() >= 40]
    C["rise_then_fall"] = dict(rho=float(np.nanmedian(rr)), pos=int((np.array(rr) > 0).sum()), n=len(rr))

    P.to_csv(O / "person_full.csv", index=False); L.to_pickle(O / "legs2.pkl")
    (O / "falls_claims.json").write_text(json.dumps(C, indent=1, default=float))
    print(tab.to_string())
    print("wrote", O / "falls_claims.json")


if __name__ == "__main__":
    main()
