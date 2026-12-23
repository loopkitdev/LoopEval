#!/usr/bin/env python3
"""Carb-entry drift after Loop start, and pre-Loop regimen against announcing (TIDEPOOL-169).

One warehouse scan pulls each donor's whole history as per-month counts by record type, subtype and
origin bucket. Loop start is the first month with a Loop dosingDecision. The analysis then asks:
  1. how the carb-entry rate changes with months since Loop start, within person;
  2. whether the pre-Loop regimen (pump records from a non-Loop uploader, logged injections, or
     CGM only) predicts how much a person announces once on Loop.

Origins are bucketed in SQL (loop / healthkit / twiist / uuid / none / other), so no bundle id,
device serial or user id reaches a file. Output rows carry the alias only.

Run:  python3 announce_drift.py --pull     (one scan; needs Databricks credentials)
      python3 announce_drift.py            (analysis from the cached pull)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S                                            # noqa: E402

R = Path(os.path.expanduser(os.environ.get("LOOPEVAL_HOME", "~/.loop-eval")))
OUT = S.OUT / "announce_drift"
MAPS = ["ice/alias_map_x.json", "ice/alias_map_e.json", "ice/alias_map_e_new.json",
        "cycle_v32/alias_map.json", "rep_v33/alias_map.json"]
TBL = os.environ.get("TIDEPOOL_TABLE") or "prod.default.device_data"
# Tidepool stores `time` two ways and reading only the $numberLong form gives the
# other a NULL time, which then fails every window filter silently. Use the ETL's
# one definition rather than a local copy (eda lesson 78).
from loopeval_analysis.tidepool.etl import T_MS as T  # noqa: E402
ORIGIN = ("CASE WHEN o IS NULL THEN 'none' "
          "WHEN o RLIKE '(?i)healthkit' THEN 'healthkit' "
          "WHEN o RLIKE '(?i)twiist|dekaresearch' THEN 'twiist' "
          "WHEN o RLIKE '(?i)loop' THEN 'loop' "
          "WHEN o RLIKE '^[0-9a-fA-F-]{36}$' THEN 'uuid' ELSE 'other' END")
TYPES = ("food", "dosingDecision", "bolus", "basal", "insulin", "cbg", "smbg", "pumpSettings", "wizard")


def amap() -> dict[str, str]:
    """alias -> uid over the broad bed members and the rep cohort, one alias per uid."""
    members = pd.read_csv(R / "broad_bed/members.csv")
    keep = set(members.loc[members.exclude_reason.isna(), "alias"])
    out: dict[str, str] = {}
    for f in MAPS:
        m = json.loads((R / f).read_text())
        rep = f.startswith("rep_v33")
        for a, u in m.items():
            if (rep or a in keep) and u not in out.values():
                out[a] = u
    return out


def pull() -> None:
    from loopeval_analysis.tidepool.conn import query
    m = amap()
    inv = {u: a for a, u in m.items()}
    ids = ",".join(f"'{u}'" for u in sorted(inv))
    types = ",".join(f"'{t}'" for t in TYPES)
    q = f"""
    SELECT _userId, mon, type, sub, origin, count(*) AS n, count(DISTINCT day) AS days,
           min(ts) AS first_ms, max(ts) AS last_ms
    FROM (SELECT _userId, type, COALESCE(subType, '') AS sub, {T} AS ts,
                 date_format(from_unixtime({T}/1000), 'yyyy-MM') AS mon,
                 to_date(from_unixtime({T}/1000)) AS day,
                 {ORIGIN} AS origin
          FROM (SELECT *, get_json_object(CAST(origin AS STRING), '$.name') AS o FROM {TBL}
                WHERE _userId IN ({ids}) AND type IN ({types})))
    GROUP BY 1, 2, 3, 4, 5"""
    t0 = time.time()
    print(f"{len(m)} donors, one scan…", flush=True)
    d = query(q)
    print(f"  {time.time() - t0:.0f} s, {len(d)} rows", flush=True)
    d["alias"] = d.pop("_userId").map(inv)
    assert d.alias.notna().all()
    for c in ("n", "days", "first_ms", "last_ms"):
        d[c] = pd.to_numeric(d[c])
    OUT.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT / "monthly.csv", index=False)
    print(f"wrote {OUT / 'monthly.csv'}")


# ---- analysis (reads OUT/monthly.csv) --------------------------------------------------------------
# step 1: start month (first month with >= 10 decision days) and the regimen in the 6 months before;
#         a "clean" start is >= 2 months past the warehouse's 2025-09 dosingDecision floor, has >= 3
#         months of CGM before it, and no Loop/twiist record before it.
# step 2: carb entries per CGM day by months since start, and the within-person slope (months 1-12).
# step 3: the same slope over calendar time in established users (start at the floor), and the new
#         starts' tenure slope with that calendar trend divided out.
from scipy.stats import wilcoxon                              # noqa: E402

def step_1():
    D=str(OUT)+'/'
    d=pd.read_csv(D+'monthly.csv',keep_default_na=False); d=d[d.mon.between('2014-01','2026-12')].copy()
    d['m']=pd.PeriodIndex(d.mon,freq='M')
    piv=lambda q,v='days': d[q].groupby(['alias','m'])[v].sum()
    cgm=d[d.type=='cbg'].groupby(['alias','m']).days.max()       # days with CGM (max over origins ~ union lower bound)
    dec=d[d.type=='dosingDecision'].groupby(['alias','m']).days.max()
    food_nat=d[(d.type=='food')&d.origin.isin(['loop','twiist'])].groupby(['alias','m']).n.sum()
    food_hk=d[(d.type=='food')&(d.origin=='healthkit')].groupby(['alias','m']).n.sum()
    hkbas=d[(d.type=='basal')&(d.origin=='healthkit')].groupby(['alias','m']).days.max()
    hkbol=d[(d.type=='bolus')&(d.origin=='healthkit')].groupby(['alias','m']).days.max()
    upbas=d[(d.type=='basal')&d.origin.isin(['none','other'])].groupby(['alias','m']).days.max()
    inj=d[(d.type=='insulin')].groupby(['alias','m']).n.sum()
    loopany=d[(d.origin.isin(['loop','twiist']))&(d.type!='cbg')].groupby('alias').m.min()
    P=pd.concat([cgm.rename('cgm'),dec.rename('dec'),food_nat.rename('food_nat'),food_hk.rename('food_hk'),hkbas.rename('hkbas'),hkbol.rename('hkbol'),upbas.rename('upbas'),inj.rename('inj')],axis=1).fillna(0).reset_index()
    P.to_pickle(D+'panel.pkl')
    FLOOR=pd.Period('2025-09','M')
    st=P[P.dec>=10].groupby('alias').m.min().rename('start')   # first month with >=10 decision days
    o=pd.DataFrame(st); o['loop_first']=loopany
    o['system']=d[d.type=='dosingDecision'].groupby('alias').origin.agg(lambda s:s.mode()[0])
    def pre(a,s,col,k=6):
        x=P[(P.alias==a)&(P.m<s)&(P.m>=s-k)]; return x[col].sum(), (x.cgm>=10).sum()
    rows=[]
    for a,r in o.iterrows():
        x=P[(P.alias==a)&(P.m<r.start)&(P.m>=r.start-6)]
        rows.append(dict(alias=a,pre_cgm_months=int((x.cgm>=10).sum()),pre_hkbas=x.hkbas.sum(),pre_hkbol=x.hkbol.sum(),pre_upbas=x.upbas.sum(),pre_inj=x.inj.sum(),pre_food_hk=x.food_hk.sum(), pre_any_months=int(((x.cgm>0)|(x.hkbol>0)|(x.upbas>0)).sum())))
    o=o.join(pd.DataFrame(rows).set_index('alias'))
    o['after_floor']=o.start>=FLOOR+2
    o['clean']=o.after_floor & (o.pre_cgm_months>=3) & (o.loop_first>=o.start-0)  # no loop-origin record before start month... allow same month
    def reg(r):
        if r.pre_hkbas>=30: return 'prior HK-basal AID'
        if r.pre_upbas>=30: return 'pump (uploader)'
        if r.pre_inj>=30 or r.pre_hkbol>=30: return 'injections / logged boluses'
        return 'CGM only'
    o['regimen']=o.apply(reg,axis=1)
    o.to_csv(D+'starts.csv')
    print('donors with a start month', len(o), '| start >= 2025-11', o.after_floor.sum(), '| + >=3 pre months CGM', (o.after_floor&(o.pre_cgm_months>=3)).sum(), '| clean (no loop record earlier)', o.clean.sum())
    print(o[o.clean].groupby(['system','regimen']).size())
    print(o[o.clean].start.value_counts().sort_index().to_dict())


def step_2():
    D=str(OUT)+'/'
    P=pd.read_pickle(D+'panel.pkl'); o=pd.read_csv(D+'starts.csv'); o['start']=pd.PeriodIndex(o.start,freq='M')
    P=P.merge(o[['alias','start','clean','regimen','system']],on='alias')
    P['k']=[(m-s).n for m,s in zip(P.m,P.start)]
    P=P[P.cgm>=10]
    P['rate_nat']=P.food_nat/P.cgm; P['rate_hk']=P.food_hk/P.cgm; P['rate_any']=np.maximum(P.food_nat,P.food_hk)/P.cgm
    P['hkbas_d']=P.hkbas/P.cgm
    c=P[P.clean]
    c['grp']=np.where(c.regimen=='prior HK-basal AID','prior HK-basal AID','no AID record before')
    for g,x in c.groupby('grp'):
        print('\n',g, x.alias.nunique())
        t=x[x.k.between(-6,12)].groupby('k').agg(n=('alias','nunique'),hk_food=('rate_hk','median'),nat_food=('rate_nat','median'),any_food=('rate_any','median'),mean_any=('rate_any','mean'),hkbas_days=('hkbas_d','median'))
        print(t.round(2).to_string())


    for g,x in c.groupby('grp'):
        y=x[x.k.between(1,12)].copy(); y['lr']=np.log(y.rate_any+0.1)
        # within-person slope: demean by person
        y['lr_d']=y.lr-y.groupby('alias').lr.transform('mean'); y['k_d']=y.k-y.groupby('alias').k.transform('mean')
        def slope(yy): return (yy.lr_d*yy.k_d).sum()/(yy.k_d**2).sum()
        b=slope(y); rng=np.random.default_rng(0); al=y.alias.unique(); gb=dict(tuple(y.groupby('alias')))
        bs=[slope(pd.concat([gb[a] for a in rng.choice(al,len(al))])) for _ in range(2000)]
        lo,hi=np.percentile(bs,[2.5,97.5])
        print(g,'within-person change per month %.1f%% (95%% CI %.1f..%.1f), n people %d, person-months %d'%(100*(np.exp(b)-1),100*(np.exp(lo)-1),100*(np.exp(hi)-1),y.alias.nunique(),len(y)))
        e=y[y.k.between(1,3)].groupby('alias').rate_any.mean(); l=y[y.k.between(7,12)].groupby('alias').rate_any.mean()
        j=pd.concat([e,l],axis=1,keys=['early','late']).dropna()
        print('   months 1-3 vs 7-12, same people n=%d: median %.2f -> %.2f /day, median ratio %.2f, share falling %.0f%%, wilcoxon p=%.3f'%(len(j),j.early.median(),j.late.median(),(j.late/j.early.replace(0,np.nan)).median(),100*(j.late<j.early).mean(),wilcoxon(j.early,j.late).pvalue))
        # share announcing < 1/day
        print('   share <1 entry/day: months1-3 %.0f%%, months 7-12 %.0f%%'%(100*(j.early<1).mean(),100*(j.late<1).mean()))


def step_3():
    D=str(OUT)+'/'
    P=pd.read_pickle(D+'panel.pkl'); o=pd.read_csv(D+'starts.csv'); o['start']=pd.PeriodIndex(o.start,freq='M')
    P=P.merge(o[['alias','start','clean','regimen']],on='alias'); P=P[(P.cgm>=10)&(P.dec>=10)]
    P['rate']=P.food_nat/P.cgm
    print('last month with data', P.m.max(), P.groupby('m').alias.nunique().tail(6).to_dict())
    def wslope(y,t):
        y=y.copy(); y['lr']=np.log(y.rate+0.1); y['t']=t
        y['lr_d']=y.lr-y.groupby('alias').lr.transform('mean'); y['t_d']=y.t-y.groupby('alias').t.transform('mean')
        s=lambda yy:(yy.lr_d*yy.t_d).sum()/(yy.t_d**2).sum()
        rng=np.random.default_rng(0); al=y.alias.unique(); gb=dict(tuple(y.groupby('alias')))
        bs=[s(pd.concat([gb[a] for a in rng.choice(al,len(al))])) for _ in range(1000)]
        f=lambda b:100*(np.exp(b)-1)
        return f(s(y)), f(np.percentile(bs,2.5)), f(np.percentile(bs,97.5)), y.alias.nunique()
    est=P[(P.start<=pd.Period('2025-09','M'))&(P.m>=pd.Period('2025-10','M'))]
    cal=lambda x: np.array([(m-pd.Period('2025-10','M')).n for m in x.m])
    print('established (start at floor), calendar slope %%/month: %.1f (%.1f..%.1f) n=%d'%wslope(est,cal(est)))
    print(est.groupby('m').rate.median().round(2).to_dict())
    new=P[P.clean&(P.regimen!='prior HK-basal AID')&(P.m>P.start)]
    # new starters: tenure and calendar together -> slope on tenure adjusting calendar by subtracting established calendar median trend
    med=est.groupby('m').rate.median(); new=new.copy(); new['rate_adj']=new.rate/ new.m.map(med) * med.mean()
    x=new.copy(); x['rate']=x.rate_adj
    print('new starts, tenure slope after removing the established calendar trend: %.1f (%.1f..%.1f) n=%d'%wslope(x,np.array([(m-s).n for m,s in zip(x.m,x.start)])))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pull", action="store_true")
    a = ap.parse_args()
    if a.pull:
        pull()
    step_1(); step_2(); step_3()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
