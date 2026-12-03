"""One round of the per-person hepatic/peripheral split (`egp_share_own`; LESSONS 769).

Each template's twin mean glucose (sim_stats.csv, all runs pooled) against its donor's (median over
13-day blocks, the same target lvl_resid.py uses), then
    egp_share_own += gain x gap / slope
clipped to the EVIDENCED range [0.62, 0.95] (Romeres 2025, nadir EGP suppression 44 +- 17%, mapped
through LESSONS 195's egp_share 0.8 -> 0.50).

SIGN, written out because getting it backwards cost four arms this morning (job 481). `slope` is
d(level)/d(share) = +55.7 mg/dL per unit (job 490, measured on the real code path): raising the share
moves MORE of the person's calibrated insulin effect into the SATURATING hepatic channel, so the same
potency clears excursions less well and the level goes UP. `gap = donor - twin`. If the twin runs ABOVE
its donor then gap < 0, so the step is NEGATIVE, the share falls, and the level falls. Correct.

GUARD: |gap| p50 must not RISE between rounds. Job 481 ran a backwards fit for four arms with the damage
legible in exactly this statistic and nothing watching it; here a rise aborts with a non-zero exit.

    python egp_fit.py <template in> <template out> <run> [<run> ...] [--prev <run> ...]
Env: EGP_GAIN (default 0.74, L 741's reliability at 4 instances per donor), EGP_SLOPE (default 55.7),
     EGP_BLOCKS=odd (fit on the donors' odd blocks only, leaving the even ones held out).
"""
import sys, os, glob, pickle
from pathlib import Path
import numpy as np, pandas as pd

H = Path.home()
LO, HI = 0.62, 0.95
GAIN = float(os.environ.get("EGP_GAIN", "0.74"))
SLOPE = float(os.environ.get("EGP_SLOPE", "55.7"))

args = sys.argv[1:]
tin, tout = args[0], args[1]
rest = args[2:]
prev = rest[rest.index("--prev") + 1:] if "--prev" in rest else []
runs = rest[:rest.index("--prev")] if "--prev" in rest else rest


def twin_means(rs):
    out = []
    for r in rs:
        S = pd.read_csv(Path(r) / "sim_stats.csv")
        k = [c for c in S.columns if c in ("name", "who", "alias")][0]
        tm = {Path(d).name: pickle.load(open(d + "/person.pkl", "rb")).template
              for d in glob.glob(r + "/v[0-9]*")}          # v[0-9]* not v0*: seeds >= 10000 (L 767)
        S["tmpl"] = S[k].map(tm)
        out.append(S[["tmpl", "bg_mean"]])
    return pd.concat(out).groupby("tmpl").bg_mean.mean()


T = pd.read_csv(tin)
if "egp_share_own" not in T:
    T["egp_share_own"] = 0.80
B = pd.read_csv(H / ".loop-eval/runs/2026-10-15-additive-templates/real_pilot_blocks.csv")
if os.environ.get("EGP_BLOCKS") == "odd":
    B = B[B.block % 2 == 1]
D = B.groupby("alias").bg_mean.median()

now = twin_means(runs)
gap = (D.reindex(now.index) - now).dropna()
slope = SLOPE
if prev:
    before = twin_means(prev)
    d_twin = (now - before.reindex(now.index)).dropna()
    hist = (pd.read_csv(tin + ".step.csv").set_index("alias").step
            if Path(tin + ".step.csv").exists() else None)
    if hist is not None:
        j = pd.concat([d_twin, hist], axis=1, join="inner").dropna()
        j = j[j.iloc[:, 1].abs() > 0.01]
        if len(j) > 10:
            m = float(np.median(j.iloc[:, 0] / j.iloc[:, 1]))
            print(f"measured slope {m:+.2f} mg/dL per unit share (n {len(j)}), prior {SLOPE:+.2f}")
            if np.isfinite(m) and m > 10.0:
                slope = m
            elif np.isfinite(m) and m <= 10.0:
                print(f"  !! measured slope {m:+.2f} is not a usable positive value; KEEPING the prior")
    # THE GUARD
    gb = (D.reindex(before.index) - before).dropna()
    print(f"GUARD |gap| p50: previous {gb.abs().median():.2f} -> now {gap.abs().median():.2f}")
    if gap.abs().median() > gb.abs().median() + 1e-9:
        print("!! ABORT: |gap| p50 ROSE. The fit is diverging — check the sign before another round.")
        sys.exit(3)

step = GAIN * gap / slope
T = T.set_index("alias")
cur = T.loc[step.index, "egp_share_own"].astype(float)
new = (cur + step).clip(LO, HI)
T.loc[step.index, "egp_share_own"] = new
T.reset_index().to_csv(tout, index=False)
(new - cur).rename("step").rename_axis("alias").to_csv(tout + ".step.csv")

print(f"twins {len(now)}  |gap| p50 {gap.abs().median():.2f}  "
      f"gap p10/p50/p90 {gap.quantile([.1, .5, .9]).round(1).tolist()}  mean {gap.mean():+.2f}")
print(f"gain {GAIN:.2f}  slope {slope:+.2f}  twin-donor rho "
      f"{now.corr(D.reindex(now.index), method='spearman'):.3f}")
print(f"egp_share_own p10/p50/p90 {T.egp_share_own.quantile([.1, .5, .9]).round(3).tolist()}  "
      f"AT BOUNDS {int(((T.egp_share_own <= LO + 1e-9) | (T.egp_share_own >= HI - 1e-9)).sum())} of {len(T)}")
