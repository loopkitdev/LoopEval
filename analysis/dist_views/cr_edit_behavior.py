"""What changes around a carb-ratio edit at equal insulin (replay handoff 2026-12-14-eda-ice-cr-edit-equal-insulin).

Per edit, the change from [day-13, day) to [day+1, day+14) in eating and bolusing behavior, netted against the edit's
matched settings-free placebo days (placebo_ref.py's placebo_days.csv), then regressed on log(CR before / CR after)
with the log basal/ISF change as a control (replay's field_insulin.csv: lcr, lneed). Calibration people only.

Behavior comes from ice's meal labeler (ice_<pool>/meals/<alias>.parquet: meal onset and ICE size, entry, bolus lead
and ratio, rescue) and its correction list, plus carbs.json entries. Per window:
  meals/day, ICE meal grams/day, announced share, carb entries/day, entered grams/day, entry/ICE-size ratio,
  bolus lead (min after onset; announced meals with a bolus, clipped -60..180), share pre-bolused (lead <= 0),
  bolus/recommendation ratio, corrections/day, correction U/day, rescue meals/day.
usage: cr_edit_behavior.py   (env PLACEBO_OUT, CR_EVENTS)"""
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dist_views import placebo_ref as P

L = Path.home() / ".loop-eval"
PO = Path(os.environ.get("PLACEBO_OUT", L / "runs/2026-12-14-placebo-ref"))
CRE = Path(os.environ.get("CR_EVENTS", L / "runs/2026-12-14-cr-field-insulin/field_insulin.csv"))
OUT = Path(os.environ.get("CRB_OUT", L / "runs/2026-12-14-cr-edit-behavior"))
SUMS = ["n_meal", "size", "n_ann", "n_entry", "grams", "er_s", "er_n", "lead_s", "lead_n", "pre_n", "br_s", "br_n",
        "n_corr", "corr_u", "n_resc", "n_cgm"]
METRICS = ["meals_d", "meal_g_d", "ann_share", "entries_d", "entered_g_d", "entry_ratio", "lead_min", "prebolus_share",
           "bolus_ratio", "corr_d", "corr_u_d", "rescue_d"]


def daily(alias, ice):
    m = pd.read_parquet(ice / "meals" / f"{alias}.parquet")
    if "onset" not in m: return None                                       # the labeler found no meals: not scored
    m["day"] = m.onset.dt.tz_convert("UTC").dt.tz_localize(None).dt.floor("D")
    ann = m.announced.astype(bool)
    hasb = ann & m.bolus_lead_min.notna() & (m.bolus_u.fillna(0) > 0)
    lead = m.bolus_lead_min.clip(-60, 180)
    er = m.estimate_ratio.clip(0, 3); br = m.bolus_ratio.clip(0, 3)
    d = pd.DataFrame(dict(day=m.day, n_meal=1, size=m.size_g, n_ann=ann, er_s=np.where(ann & er.notna(), er, 0),
                          er_n=ann & er.notna(), lead_s=np.where(hasb, lead, 0), lead_n=hasb, pre_n=hasb & (lead <= 0),
                          br_s=np.where(hasb & br.notna(), br, 0), br_n=hasb & br.notna(), n_resc=m.rescue.astype(bool)))
    D = d.groupby("day").sum()
    c = json.load(open(ice / "full" / alias / "carbs.json"))
    cd = pd.DataFrame(dict(day=pd.to_datetime([x["startDate"] for x in c], utc=True, format="mixed").tz_localize(None).floor("D"),
                           n_entry=1, grams=[x["grams"] for x in c])).groupby("day").sum()
    k = pd.read_parquet(ice / "meals" / f"{alias}_corrections.parquet")
    kd = pd.DataFrame(dict(day=k.t.dt.tz_convert("UTC").dt.tz_localize(None).dt.floor("D"), n_corr=1, corr_u=k.units)).groupby("day").sum()
    cg = P.daily(alias, ice)[["n"]].rename(columns={"n": "n_cgm"})
    D = cg.join([D, cd, kd], how="left").fillna(0)
    return D.reindex(columns=SUMS, fill_value=0)


def window(D, a, b):
    x = D[(D.index >= a) & (D.index < b) & (D.n_cgm >= 200)]          # days with CGM coverage, as the insulin test
    if len(x) < 5: return None
    s = x.sum(); n = len(x); q = lambda u, v: s[u] / s[v] if s[v] > 0 else np.nan
    return dict(meals_d=s.n_meal / n, meal_g_d=s["size"] / n, ann_share=q("n_ann", "n_meal"), entries_d=s.n_entry / n,
                entered_g_d=s.grams / n, entry_ratio=q("er_s", "er_n"), lead_min=q("lead_s", "lead_n"),
                prebolus_share=q("pre_n", "lead_n"), bolus_ratio=q("br_s", "br_n"), corr_d=s.n_corr / n,
                corr_u_d=s.corr_u / n, rescue_d=s.n_resc / n)


def change(D, day):
    p = window(D, day - pd.Timedelta(days=13), day); q = window(D, day + pd.Timedelta(days=1), day + pd.Timedelta(days=14))
    return None if p is None or q is None else {k: q[k] - p[k] for k in METRICS} | {f"pre_{k}": p[k] for k in METRICS}


def ols(d, y, X):
    A = np.column_stack([np.ones(len(d))] + [d[x].to_numpy() for x in X]); ok = np.isfinite(d[y].to_numpy()) & np.isfinite(A).all(1)
    return np.linalg.lstsq(A[ok], d[y].to_numpy()[ok], rcond=None)[0][1]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ev = pd.read_csv(CRE); pdays = pd.read_csv(PO / "placebo_days.csv", parse_dates=["day"])
    ev = ev[ev.lcr.abs() > 0.05]                                           # carb-ratio edits, as replay (|log| > 0.05)
    rows = []
    for pool, Pp in P.POOLS.items():
        E = ev[ev.pool == pool]; need = set(E.alias) | set(pdays[pdays.eid.isin(E.eid)].alias)
        DD = {a: daily(a, Pp["ice"]) for a in sorted(need) if (Pp["ice"] / "meals" / f"{a}.parquet").exists()}
        DD = {a: d for a, d in DD.items() if d is not None}
        for e in E.itertuples():
            if e.alias not in DD: continue
            pe = pdays[pdays.eid == e.eid]
            if pe.empty: continue
            day = pd.Timestamp(f"2026-{e.eid[-4:-2]}-{e.eid[-2:]}")
            f = change(DD[e.alias], day)
            if f is None: continue
            pl = [c for x in pe.itertuples() if x.alias in DD and (c := change(DD[x.alias], x.day))]
            if len(pl) < 5: continue
            plm = pd.DataFrame(pl)[METRICS].mean()
            rows.append(dict(pool=pool, alias=e.alias, eid=e.eid, lcr=e.lcr, lneed=e.lneed, ref_tot=e.ref_tot, n_pl=len(pl),
                             **{f"pre_{k}": f[f"pre_{k}"] for k in METRICS}, **{f"d_{k}": f[k] - plm[k] for k in METRICS}))
    R = pd.DataFrame(rows); R.to_csv(OUT / "cr_behavior_events.csv", index=False)
    R["cr_only"] = R.lneed.abs() <= 0.05                  # no basal/ISF change, as replay
    rng = np.random.default_rng(0); log = []
    for lab, d in (("all CR edits", R), ("CR-only", R[R.cr_only])):
        people = d.alias.unique(); log.append(f"{lab}: {len(d)} events, {len(people)} people. Slope per unit log(CR before/after) "
                                              f"[95% person bootstrap]; mean pre level")
        g = {a: x for a, x in d.groupby("alias")}
        for k in METRICS:
            X = ["lcr"] if lab == "CR-only" else ["lcr", "lneed"]
            b = ols(d, f"d_{k}", X)
            bs = [ols(pd.concat([g[a] for a in rng.choice(people, len(people))]), f"d_{k}", X) for _ in range(1000)]
            lo, hi = np.nanpercentile(bs, [2.5, 97.5])
            log.append(f"  {k:15s} {b:+8.3f} [{lo:+.3f}, {hi:+.3f}]{'  *' if lo > 0 or hi < 0 else ''}   pre {d[f'pre_{k}'].mean():.3f}")
    txt = "\n".join(log); print(txt); (OUT / "summary.txt").write_text(txt + "\n")


if __name__ == "__main__":
    main()
