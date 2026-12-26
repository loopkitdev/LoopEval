"""Block-separation decay test for sigma_meas (lesson 75's open question).

Per donor: N-day blocks, one value per block. Centre on the SENSOR-FAMILY mean
(not the person mean, which would bias every lag negative), then correlate block
b with block b+k across donors, per separation k.
  flat and > 0      -> a persistent per-person level (or very slow habit)
  decays toward 0   -> slow wandering, no fixed level
  ~0 at every k     -> no person component beyond family
Controls: v_sd and bg_cv through the same code (known reliable -> must be high
and flat); donors permuted within family (must be ~0).
Blocks are indexed by cumulative sample count, as in ac_decomp.py, so a
separation is in days of DATA, slightly shorter than calendar days.
"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0,"analysis"); sys.path.insert(0,"analysis/dist_views")  # run from the repo root
from dist_views import style
from loopeval_analysis.traits import _hurst_and_noise
rng=np.random.default_rng(0)
co=style.cohort("modelling")
fam=dict(zip(co.alias, co.sensor.fillna("unlabelled"))) if "sensor" in co else {}
KEYS=["sigma_meas","v_sd","bg_cv"]; MINPTS=180
def stats(rs,cad):
    d=np.concatenate([np.diff(x) for x in rs])
    if len(d)<400: return None
    g=np.concatenate(rs)
    return {"sigma_meas":_hurst_and_noise(rs,cad)[2],"v_sd":d.std(),"bg_cv":100*g.std()/g.mean()}
out={}
for N in (7,13):
    tab={k:{} for k in KEYS}
    for al in co.alias:
        try: runs,cad=style.raw_runs(al)
        except Exception: continue
        runs=[np.asarray(x,float) for x in runs if len(x)>=12]
        if not runs: continue
        lens=np.array([len(x) for x in runs]); pd_=int(round(1440/cad))
        day=np.concatenate([[0],np.cumsum(lens)[:-1]])//pd_
        blk={}
        for x,dd in zip(runs,day): blk.setdefault(int(dd//N),[]).append(x)
        for b,rs in blk.items():
            if sum(len(x) for x in rs)<MINPTS*N: continue
            s=stats(rs,cad)
            if not s: continue
            for k in KEYS:
                if np.isfinite(s[k]): tab[k].setdefault(al,{})[b]=float(s[k])
    out[N]=tab
    print(f"\n===== {N}-day blocks =====")
    for k in KEYS:
        t=tab[k]; als=[a for a in t if len(t[a])>=3]
        # family-centre
        fm={}
        for a in als: fm.setdefault(fam.get(a,"?"),[]).extend(t[a].values())
        fm={f:np.mean(v) for f,v in fm.items()}
        c={a:{b:v-fm[fam.get(a,"?")] for b,v in t[a].items()} for a in als}
        def lagcorr(cc,k_):
            x=[];y=[];who=[]
            for a,d in cc.items():
                for b in d:
                    if b+k_ in d: x.append(d[b]);y.append(d[b+k_]);who.append(a)
            return np.array(x),np.array(y),np.array(who)
        maxk=max(max(d) -min(d) for d in c.values())
        print(f"\n{k}: {len(als)} donors, blocks/donor median {np.median([len(c[a]) for a in als]):.0f}")
        print(f"  {'sep(blocks)':>11} {'days':>5} {'pairs':>6} {'donors':>6} {'r':>7} {'95% CI (donor bootstrap)':>26} {'perm r':>7}")
        for k_ in range(1,maxk+1):
            x,y,who=lagcorr(c,k_)
            u=np.unique(who)
            if len(u)<30: continue
            r=np.corrcoef(x,y)[0,1]
            idx={a:np.where(who==a)[0] for a in u}; bs=[]
            for _ in range(400):
                pick=np.concatenate([idx[a] for a in rng.choice(u,len(u))])
                bs.append(np.corrcoef(x[pick],y[pick])[0,1])
            lo,hi=np.percentile(bs,[2.5,97.5])
            # permutation control: pair each donor's block b with ANOTHER same-family donor's b+k
            byf={}
            for a in u: byf.setdefault(fam.get(a,"?"),[]).append(a)
            px=[];py=[]
            for f,mem in byf.items():
                if len(mem)<2: continue
                sh=list(rng.permutation(mem))
                if any(s==m for s,m in zip(sh,mem)): sh=sh[1:]+sh[:1]
                for a,o in zip(mem,sh):
                    for b in c[a]:
                        if b+k_ in c[o]: px.append(c[a][b]);py.append(c[o][b+k_])
            pr=np.corrcoef(px,py)[0,1] if len(px)>30 else np.nan
            print(f"  {k_:>11} {k_*N:>5} {len(x):>6} {len(u):>6} {r:>+7.3f}   [{lo:+.3f}, {hi:+.3f}]{'':>8} {pr:>+7.3f}")
pd.to_pickle(out, style.OUT / "sigma_decay" / "decay_blocks.pkl")
