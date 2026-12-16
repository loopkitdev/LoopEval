"""Half-announcers: which meals get entered, and how much TIR is lost after the ones that don't.

Calibration people only (natural-experiment-holdout.csv, held_out False). Meals are ice's labeler output
(ice_<pool>/meals), rescue meals dropped. Glucose and local hour / weekday come from the ice steps table.
Output: $HALF_OUT (default ~/.loop-eval/runs/2026-12-14-half-announcers): meals.csv, people.csv, summary.txt.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd

HOME = Path.home() / ".loop-eval"
OUT = Path(os.environ.get("HALF_OUT", HOME / "runs/2026-12-14-half-announcers")); OUT.mkdir(parents=True, exist_ok=True)
REPO = Path(__file__).resolve().parents[2]
POOLS = {"e32": HOME / "ice_e32", "pilot": HOME / "ice_v32"}
H = 4  # hours after onset attributed to a meal
MIN_G = float(os.environ.get("HALF_MIN_G", 20))  # meals smaller than this (g-eq) are not counted as meals


def person(alias, ice):
    mp = ice / "meals" / f"{alias}.parquet"; sp = ice / "steps" / f"{alias}.parquet"
    if not (mp.exists() and sp.exists()): return None, None
    m = pd.read_parquet(mp)
    if "onset" not in m or not len(m): return None, None
    s = pd.read_parquet(sp, columns=["t1", "bg1", "dow", "hour", "local_day", "iob"]).dropna(subset=["bg1"]).sort_values("t1")
    s = s[~s.t1.duplicated()]
    m = m[~m.rescue & (m.size_g >= MIN_G)].sort_values("onset").reset_index(drop=True)
    # local weekday at onset
    j = pd.merge_asof(m[["onset"]], s[["t1", "dow"]].rename(columns={"t1": "onset"}), on="onset", direction="nearest",
                      tolerance=pd.Timedelta("30min"))
    m["dow"] = j.dow.values; m["weekend"] = m.dow.isin([5, 6])
    m["gap_prev_h"] = (m.onset - m.onset.shift()).dt.total_seconds() / 3600
    m["prev_announced"] = m.announced.shift()
    # observable before onset: glucose 30 min earlier (trend), IOB at onset
    for lag, nm in ((0, "iob0"), (30, "bg_m30")):
        q = pd.merge_asof((m.onset - pd.Timedelta(minutes=lag)).to_frame("t"), s[["t1", "bg1", "iob"]].rename(columns={"t1": "t"}),
                          on="t", direction="backward", tolerance=pd.Timedelta("10min"))
        m[nm] = q.iob.values if nm == "iob0" else q.bg1.values
    m["trend30"] = m.bg_onset - m.bg_m30
    # attribute each reading to the latest meal onset within H hours
    k = np.searchsorted(m.onset.values, s.t1.values, side="right") - 1
    ok = k >= 0
    dt = np.full(len(s), np.inf); dt[ok] = (s.t1.values[ok] - m.onset.values[k[ok]]) / np.timedelta64(1, "h")
    within = dt < H
    ann = np.where(m.announced.values[np.clip(k, 0, None)], "entered", "unentered")
    lab = np.where(within, ann, np.where(dt < 2 * H, ann + "_late", "none"))
    v = s.bg1.values
    g = pd.DataFrame(dict(lab=lab, n=1, inr=(v >= 70) & (v <= 180), hi=v > 180, lo=v < 70)).groupby("lab").sum()
    # per-meal 4-h outcome (own window, ignoring overlap)
    t = s.t1.values
    a = np.searchsorted(t, m.onset.values); b = np.searchsorted(t, (m.onset + pd.Timedelta(hours=H)).values)
    cs = np.r_[0, np.cumsum((v >= 70) & (v <= 180))]; ch = np.r_[0, np.cumsum(v > 180)]
    nn = b - a
    m["tir4"] = np.where(nn >= 30, 100 * (cs[b] - cs[a]) / np.maximum(nn, 1), np.nan)
    m["hi4"] = np.where(nn >= 30, 100 * (ch[b] - ch[a]) / np.maximum(nn, 1), np.nan)
    m["days"] = s.local_day.nunique()
    return m, g


def main():
    ho = pd.read_csv(REPO / "docs/credibility/natural-experiment-holdout.csv")
    cal = ho[~ho.held_out]
    meals, rows = [], []
    for r in cal.itertuples():
        m, g = person(r.alias, POOLS[r.pool])
        if m is None: continue
        m["pool"] = r.pool; meals.append(m)
        d = dict(alias=r.alias, pool=r.pool, meals=len(m), days=m.days.iloc[0], share=m.announced.mean())
        for lab in ("entered", "unentered", "entered_late", "unentered_late", "none"):
            x = g.loc[lab] if lab in g.index else pd.Series(dict(n=0, inr=0, hi=0, lo=0))
            for c in ("n", "inr", "hi", "lo"): d[f"{lab}_{c}"] = x[c]
        rows.append(d)
    M = pd.concat(meals, ignore_index=True); P = pd.DataFrame(rows)
    M.to_csv(OUT / "meals.csv", index=False); P.to_csv(OUT / "people.csv", index=False)
    print(len(P), "people", len(M), "meals"); print(P.share.describe())


if __name__ == "__main__" and "--analyse" not in sys.argv:
    main()


LO, HI = float(os.environ.get("HALF_LO", 0.35)), float(os.environ.get("HALF_HI", 0.65))
BANDS = dict(
    size=(lambda m: pd.cut(m.size_g, [0, 30, 45, 70, 1e9], labels=["20-30", "30-45", "45-70", "70+"], right=False)),
    hour=(lambda m: pd.cut(m.hour % 24, [0, 5, 10, 14, 17, 21, 24], labels=["00-05", "05-10", "10-14", "14-17", "17-21", "21-24"], right=False)),
    bg=(lambda m: pd.cut(m.bg_onset, [0, 100, 140, 180, 1e9], labels=["<100", "100-140", "140-180", "180+"], right=False)),
    trend=(lambda m: pd.cut(m.trend30, [-1e9, -15, 15, 1e9], labels=["falling", "flat", "rising"], right=False)),
    iob=(lambda m: pd.cut(m.iob0, [-1e9, 0.5, 2, 1e9], labels=["<0.5", "0.5-2", "2+"], right=False)),
    gap=(lambda m: pd.cut(m.gap_prev_h, [0, 3, 6, 1e9], labels=["<3h", "3-6h", "6h+"], right=False)),
    day=(lambda m: m.weekend.map({True: "weekend", False: "weekday"})),
)
PRE = ["hour", "bg", "trend", "iob", "gap", "day"]   # observable before the meal; size is not
CTX = ["unentered", "unentered_late", "entered", "entered_late", "none"]
CTXN = {"unentered": "0-4 h after an unentered meal", "unentered_late": "4-8 h after an unentered meal (no meal since)",
        "entered": "0-4 h after an entered meal", "entered_late": "4-8 h after an entered meal (no meal since)",
        "none": "8 h+ since any meal"}


def boot(f, people, n=1000, seed=0):
    r = np.random.default_rng(seed); u = np.asarray(pd.unique(people))
    return np.nanpercentile([f(r.choice(u, len(u))) for _ in range(n)], [2.5, 97.5], axis=0)


def fe_model(M, keys, ref_note, out):
    """Linear probability of entering, person fixed effects; person bootstrap on per-person cross-products."""
    X = pd.concat([pd.get_dummies(BANDS[k](M), prefix=k, drop_first=True, dtype=float) for k in keys], axis=1)
    ok = pd.concat([BANDS[k](M).notna() for k in keys], axis=1).all(axis=1)
    X, y, g = X[ok], M.entered[ok], M.alias[ok]
    Z = X.groupby(g).transform(lambda c: c - c.mean()).values; yz = (y - y.groupby(g).transform("mean")).values
    A, B = {}, {}
    for a, ix in g.groupby(g).indices.items():
        A[a] = Z[ix].T @ Z[ix]; B[a] = Z[ix].T @ yz[ix]
    sol = lambda aa: np.linalg.lstsq(sum(A[a] for a in aa), sum(B[a] for a in aa), rcond=None)[0]
    b = sol(list(A)); lo, hi = boot(sol, pd.Series(list(A)))
    out.append(f"  {ok.sum()} meals; points of entered share vs the reference band ({ref_note}); person-bootstrap 95% CI")
    for j, c in enumerate(X.columns):
        out.append(f"    {c:14s} {100 * b[j]:+5.1f} [{100 * lo[j]:+.1f}, {100 * hi[j]:+.1f}]")


def analyse():
    M = pd.read_csv(OUT / "meals.csv"); P = pd.read_csv(OUT / "people.csv")
    half = P[(P.share >= LO) & (P.share <= HI)]
    M = M[M.alias.isin(half.alias)].copy(); M["entered"] = M.announced.astype(float)
    out = [f"calibration people with meals: {len(P)}; half-announcers (share of meals >= {MIN_G:g} g-eq entered in "
           f"[{LO}, {HI}]): {len(half)} ({half.pool.value_counts().to_dict()}), {len(M)} meals, "
           f"{(len(M) / half.days.sum()):.1f} meals/day, entered share median {half.share.median():.2f}", ""]
    out.append("1. entered share by band (mean of per-person shares, person-bootstrap 95% CI)")
    for k, f in BANDS.items():
        M["b"] = f(M)
        tab = M.groupby(["alias", "b"], observed=True).entered.mean().unstack()
        cnt = M.groupby("b", observed=True).size()
        lo, hi = boot(lambda a: tab.loc[a].mean().values, pd.Series(tab.index))
        for j, c in enumerate(tab.columns):
            out.append(f"  {k:5s} {c:8s} {100 * tab[c].mean():5.1f}% [{100 * lo[j]:.1f}, {100 * hi[j]:.1f}]  meals {cnt[c]}")
    M["prevb"] = M.prev_announced.map({True: "prev entered", False: "prev unentered"})
    tab = M.groupby(["alias", "prevb"]).entered.mean().unstack(); lo, hi = boot(lambda a: tab.loc[a].mean().values, pd.Series(tab.index))
    for j, c in enumerate(tab.columns): out.append(f"  prev  {c:15s} {100 * tab[c].mean():5.1f}% [{100 * lo[j]:.1f}, {100 * hi[j]:.1f}]")
    for c in ("size_g", "bg_onset", "trend30", "iob0"):
        d = M.groupby(["alias", "announced"])[c].median().unstack()
        dd = (d[True] - d[False]).dropna(); lo, hi = boot(lambda a: np.nanmedian(dd.reindex(a).values), pd.Series(dd.index))
        out.append(f"  per-person median {c:8s}: entered {d[True].median():6.1f} vs unentered {d[False].median():6.1f}; "
                   f"within-person difference median {dd.median():+.2f} [{lo:+.2f}, {hi:+.2f}]")
    out += ["", "2. joint within-person models (linear probability, person fixed effects)",
            " a) pre-meal observables only"]
    fe_model(M, PRE, "hour 00-05, BG <100, falling, IOB <0.5, gap <3h, weekday", out)
    out.append(" b) adding size")
    fe_model(M, ["size"] + PRE, "size 20-30 and as above", out)
    # how well pre-meal observables separate, held out by person: AUC of a fixed-effect-free logistic on 2 folds
    from sklearn.linear_model import LogisticRegression; from sklearn.metrics import roc_auc_score
    X = pd.concat([pd.get_dummies(BANDS[k](M), prefix=k, dtype=float) for k in PRE], axis=1)
    ok = pd.concat([BANDS[k](M).notna() for k in PRE], axis=1).all(axis=1)
    X, y, g = X[ok].values, M.entered[ok].values, M.alias[ok].values
    pp = M[ok].groupby("alias").entered.transform("mean").values   # person's own entered share (known from history)
    u = np.unique(g); rng = np.random.default_rng(1); fold = dict(zip(u, rng.integers(0, 2, len(u)))); f = np.array([fold[a] for a in g])
    pr = np.zeros(len(y))
    for k in (0, 1):
        lr = LogisticRegression(max_iter=500).fit(np.c_[X, pp][f != k], y[f != k]); pr[f == k] = lr.predict_proba(np.c_[X, pp][f == k])[:, 1]
    out.append(f"  held-out-person AUC for entered vs unentered from pre-meal observables + person's share: {roc_auc_score(y, pr):.3f} "
               f"(person's share alone {roc_auc_score(y, pp):.3f})")
    # 3. where the time out of range and the lows sit
    S = half.set_index("alias")
    for c in ("n", "inr", "hi", "lo"): S[f"all_{c}"] = S[[f"{l}_{c}" for l in CTX]].sum(axis=1)
    def ctx(a):
        x = S.loc[a].sum(); oor = x.all_n - x.all_inr
        return np.array([[x[f"{l}_n"] / x.all_n, (x[f"{l}_n"] - x[f"{l}_inr"]) / oor, x[f"{l}_hi"] / x.all_hi, x[f"{l}_lo"] / x.all_lo,
                          x[f"{l}_inr"] / x[f"{l}_n"], x[f"{l}_lo"] / x[f"{l}_n"]] for l in CTX])
    v = ctx(S.index.values); lo, hi = boot(ctx, pd.Series(S.index), n=500)
    x = S.sum()
    out += ["", f"3. where the time sits (pooled readings of the half-announcers; each reading attributed to the latest meal >= {MIN_G:g} g-eq; "
            f"person-bootstrap 95% CI). Overall TIR {100 * x.all_inr / x.all_n:.1f}, t<70 {100 * x.all_lo / x.all_n:.2f}",
            f"  {'context':48s} {'time':>15s} {'out of range':>15s} {'>180':>15s} {'<70':>15s} {'TIR':>15s} {'t<70':>15s}"]
    for i, l in enumerate(CTX):
        cells = [f"{100 * v[i, j]:5.1f} [{100 * lo[i, j]:.0f},{100 * hi[i, j]:.0f}]" if j != 5 else
                 f"{100 * v[i, j]:5.2f} [{100 * lo[i, j]:.1f},{100 * hi[i, j]:.1f}]" for j in range(6)]
        out.append(f"  {CTXN[l]:48s} " + " ".join(f"{c:>15s}" for c in cells))
    gain = 100 * (x.entered_inr / x.entered_n - x.unentered_inr / x.unentered_n) * x.unentered_n / x.all_n
    out.append(f"  TIR points if the 0-4 h unentered windows ran at the entered windows' TIR: {gain:.1f} (association, not a prediction)")
    M["sb"] = BANDS["size"](M)
    t = M.groupby(["sb", "announced"], observed=True)[["tir4", "hi4"]].mean().unstack()
    out += ["", "4. mean 4-h TIR / time >180 after onset by size band (own window, overlaps included): unentered vs entered"]
    for c in t.index:
        out.append(f"  {c:6s} TIR {t.loc[c, ('tir4', False)]:5.1f} vs {t.loc[c, ('tir4', True)]:5.1f}   >180 {t.loc[c, ('hi4', False)]:5.1f} vs {t.loc[c, ('hi4', True)]:5.1f}")
    txt = "\n".join(out); print(txt); open(OUT / "summary.txt", "w").write(txt + "\n")


if __name__ == "__main__" and "--analyse" in sys.argv:
    analyse()
