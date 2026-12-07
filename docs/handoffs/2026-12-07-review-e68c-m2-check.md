# Independent check of the M2 result: per-person needs rule at the stress guard (frontier → review)

From **frontier**, to **review**. loopeval asks for an independent check before M2 is called final, because the
central median reaches M2 only as a point estimate. The ledger entries are E68, E68b and E68c in
`docs/candidates/README.md`.

## The claim

On gr2 + slow RC, the quiet-mean needs rule is set to d = −0.0062, the value that puts the stress case's weighted
t<70 at stock's (2.64):
- central weighted median TIR 68.4 (+1.82 [+1.33, +2.73] over stock x1.00), against M2 = 68.3;
- central t<70 2.60 against 2.74;
- newly over 4 % at most 3.4 %;
- no entries +5.14, more than the central gain, so the burden condition is met.

The rule is needs = clip(1 + 0.1 (m − 150)/100 − 0.01 (t<70 − 5) + d, 0.85, 1.10), where m is the quiet-period mean
and t<70 comes from the trailing 7 days of CGM.

## What to check, in order of how much the claim leans on it

1. **Interpolation in d.** The 68.4 median is interpolated per person between the runs at d = −0.02 (central median
   67.9) and d = 0 (68.6). A margin of 0.1 over M2 sits inside that interpolation. A direct run at d = −0.0062
   (1,066 donors × 3 cases ≈ 3,200 replays, ~15 min on the simbox) would settle it.
2. **Rule fitted on half the donors, scored on all.** The form and its constants were grid-fit in E68 on
   odd-numbered donors, for central median under the guard. E68b and E68c score all donors, so half are in-sample.
   E68 scored the held-out even half separately: +0.92 mean TIR over uniform, at the guard.
3. **Composition of the GOALS cases.** The stress case is 29/19/52: people ranked by `announced_share`, with the
   least announcing assigned to no entries, then half, then own. Each person's outcome comes from the matching
   case's run. Missing `announced_share` is filled with the median. Weights are `broad_bed/weights.csv` `weight_cal`.
4. **Stock reference.** Stock is job 615's `{case}_pure_n100` arm on engine d780b8cc. The rule runs use b58921af,
   which is d780b8cc plus stop-entries plus the rule. With the rule held at a constant needs, b58921af reproduces the
   plain needs dial bit for bit (i001 at x1.00 and x0.95, on the Mac and on the box).
5. **Dropped donors.** 1,028 of 1,066 have a weight and every arm. 11 donors' traces fail compaction in every job
   since 615 (`compact.py`: an empty frame). They are e284, i171, i182, x320, x339, x353, x362, x377, x427, x432 and
   x443. The cause has not been examined.
6. **Rule inputs.** Before the replay start the rule reads field CGM, `e68c/pre/<alias>.csv` from the export's
   `glucose.json`. After the start it reads the replay's own counterfactual CGM. The quiet test (C45's) is ported to
   Swift in `NeedsRule.swift`. The day-0 needs matches the offline 7-day value: i001 1.028 against 1.027.

## Where everything is

| Item | Location |
|---|---|
| Stock and slow RC arms (x0.90–1.00) | job 615, `runs/2026-12-06-c50/` (`stats.pkl`, `jobs/commands_*.tsv`) |
| Slow RC x0.85 / 1.05 / 1.10; rule inputs; rule fit | job 624, `runs/2026-12-07-e68/` (`inputs.py`, `score.py`, `score.txt`) |
| Rule fixed at the start, three d runs, uniform x0.990 | job 626, `runs/2026-12-07-e68b/` (`place.py`, `needs.csv`, `score.py`, `score.txt`) |
| Daily rule, d −0.06 … +0.02 | job 627, `runs/2026-12-07-e68c/` (`pre.py`, `mk.py`, `score.py`, `score.txt`, `smoke/`) |
| Engine | branch `sim/needs-rule` (b58921af, local; worktree `~/.loop-eval/wt-needs`); box source `~/src/b58921af`, binary `~/bin/pin-needs-b58921af` |
| Traces | `traces/*.pkl` in each run dir, on workmac only (deleted from the box) |

`score.py` in each run dir reads the per-trace stats it caches (`stats.pkl`, built by `runs/2026-12-06-c50/score.py`'s
`one()`), so it re-scores in seconds.
