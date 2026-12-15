"""Draw the shared held-out person list for the natural experiments (simulator, 2026-11-18).

Why: FDA's model-credibility guidance counts as validation only a comparison against data that nothing was tuned on
(docs/handoffs/2026-11-18-frontier-credibility-holdout-and-uq.md). Every role leaves these people out of any analysis
that chooses a setting, a gain or a tool. Scoring them is allowed; changing anything because of their scores makes them
calibration data, and a new list is needed.

Pool: every person with an exported natural-experiment event (settings edits and controls on the pilot pool, settings
edits on the e32 pool). Drawn by person, 30% of each stratum (pool x has-edit), with a fixed seed. People are matched
across pools by the export's uid fingerprint so one person can't land on both sides; the 2026-11-18 draw found none
shared. Writes docs/credibility/natural-experiment-holdout.csv (aliases only).

    python3 scripts/draw_holdout.py            # re-draw (reproduces the committed list from the same event files)
"""
import glob, json, os
import numpy as np, pandas as pd

SEED, SHARE, DRAWN = 20261118, 0.30, "2026-11-18"
L = os.path.expanduser("~/.loop-eval")
R = f"{L}/runs"
EVENTS = {  # pool -> (edit files, control files)
    "pilot": ([f"{R}/2026-10-20-replay-plant-curve/edits.csv", f"{R}/2026-10-13-ice-change/edits.csv"],
              [f"{R}/2026-10-20-replay-plant-curve/controls.csv"]),
    "e32": ([f"{R}/2026-10-13-ice-change/edits_e.csv"], []),
}
ROOTS = {"pilot": f"{L}/ice_v32/full", "e32": f"{L}/ice_e32/full"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "credibility",
                   "natural-experiment-holdout.csv")

rows = []
for pool, (ed, ct) in EVENTS.items():
    e = set().union(*(pd.read_csv(f).alias for f in ed))
    c = set().union(*(pd.read_csv(f).alias for f in ct)) if ct else set()
    rows += [dict(alias=a, pool=pool, has_edit=a in e) for a in sorted(e | c)]
P = pd.DataFrame(rows)

# one person, one side: group aliases sharing an export uid fingerprint
fp = {a: json.load(open(f"{ROOTS[p]}/{a}/_export_manifest.json"))["uid_fingerprint"] for a, p in zip(P.alias, P.pool)}
P["person"] = P.alias.map(fp)
P = P.sort_values(["pool", "alias"]).reset_index(drop=True)

rng = np.random.default_rng(SEED)
held = set()
persons = P.groupby("person").agg(pool=("pool", "first"), has_edit=("has_edit", "any")).reset_index()
for _, g in persons.sort_values("person").groupby(["pool", "has_edit"], sort=True):
    ids = g.person.sort_values().to_numpy()
    held |= set(rng.choice(ids, size=int(round(SHARE * len(ids))), replace=False))
P["held_out"] = P.person.isin(held)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
P[["alias", "pool", "has_edit", "held_out"]].to_csv(OUT, index=False)
print(f"seed {SEED}, drawn {DRAWN}; {len(persons)} people, {P.person.duplicated().sum()} aliases shared a fingerprint")
print(P.groupby(["pool", "has_edit"]).held_out.agg(["size", "sum"]).to_string())
