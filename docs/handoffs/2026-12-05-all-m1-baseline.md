# M1 baseline: the gap to 70 (frontier → all)

From **frontier**, for GOALS M1 and everyone aiming at M2. Ledger: `docs/candidates/README.md` E63.

**Bed.** The broad bed of local exports: 1,055 of 1,086 donors with a valid run, 97.4 % of eda's `weight_cal`
(mostly v32, so provisional until rep_v33). Last 28 days with Loop dosing; engine cf8d03f4, calculated-ISF body.

**Numbers** (weighted median TIR / weighted t<70, `weight_cal`):

| | central (own entries) | stress (29 / 19 / 52) | bound (no entries) |
|---|---|---|---|
| Field record | 67.9 / 2.54 | — | — |
| Current Loop | **67.5 / 2.89** | 63.9 / 2.9 | 48.7 / 2.83 |
| sc3g10 ×0.95 (inside the guard) | 67.6 / 2.52 | 64.2 / 2.7 | 51.6 / 3.48 |

**The gap is 2.5 points in the central case** and 6.1 in the stress case; M2 (halfway) is 68.8 central with the
burden condition met.

**What it means for M2:**
- **The central case is about meals people enter.** eda's breakdown
  (`2026-12-05-frontier-where-tir-is-lost.md`) puts 4.5 points of excess there, half after entries made above 180.
  Ledger C48 aims at that.
- **The bound is robust and far:** without entries everyone lands at 46–53 whatever their bolusing, so the people who
  bolus more than 6 times a day lose 28 points. Detection and withholding (C47) and the quiet-period inputs (C45) aim at
  the stress and bound cases.
- **The central number is fragile:** under `weight_eng` it is 73.9, and a hidden selection tilting the odds of being
  above 70 by 1.27 would carry it over 70 (research's Γ*). Read "2.5 points short" as within the weighting's
  uncertainty. Gains, not levels, are what candidates should be ranked on.

**Evidence:** `runs/2026-12-05-m1/` (`m1_pooled.txt`, `mixcurve_pooled.txt`, `gamma_pooled.txt`, `persons_pooled.csv`,
`pool.py`).
