# GOALS.md — what LoopEval is trying to find right now

Set 2026-12-05 (Pete). Supersedes the 2026-08-24 goal (find candidates that improve outcomes when
meals are unannounced), which this one sharpens into a target on a named population.

## The goal

**A Loop dosing algorithm with which a representative population of people with type 1 diabetes
reaches time in range above 70% without announcing meals.**

It serves two aims at once: handling unannounced meals, and reducing burden. With no meal
entries, the algorithm has to find the meal on its own. Needing fewer settings to manage is the
second half of burden; the Loop Adaptive role (`docs/agents/adaptive.md`) carries it.

### The population: the representative cohort, not the pilot

The BDDP donor pool runs well above the commercial AID population: median TIR about 75% against
64% on Omnipod 5 and 70.5% on Control-IQ (Forlenza 2024; Kovatchev 2022). Its least-engaged
users still run about 72%. A result on the pool, or on the ice pilot (i001–i207, field TIR about
74%), is a result on the easy population.

The target is scored on **eda's representative cohort**. It was built on 2026-09-04 and is
described in the *BDDP Cohort Justification* page. The screen is
`analysis/dist_views/screen_cohort.py`; the list is
`runs/2026-08-25-distributions/cohort.csv`.

- **Who is in it:** 159 eligible Loop donors from 21,950 screened. They are stratified by user
  boluses per day (<3, 3–4, 4–6, >6) × settings-editing sessions per 30 days (none, 1–3, >3),
  and less-engaged people are over-sampled on purpose.
- **Its two strata:** *core* is drawn by hash and matches the pool (median TIR 74). *Targeted*
  is chosen to reach low announcers and thin cells (median TIR 65).
- **Its v33 export:** `~/.loop-eval/rep_v33/full`, window 2026-04-01 → 10-07. The aliases are
  the cohort's own, and the map lives outside the repo.
- **The headline:** the cohort **reweighted to the reference engagement proportions**, with each
  engagement stratum reported beside it. eda owns the weights. A pooled, unweighted figure
  describes nobody.
- **The pilot still has a use:** it stays a development bed. It is never the headline.

### The target

- **Regime:** no meal entries. Carb entries and meal boluses are suppressed (`--no-carb-entries`,
  plus `--no-user-boluses` for the fully automated case); see *How to evaluate*. Correction
  boluses are the person's own behavior and stay where the harness can keep them.
- **Headline:** **weighted median TIR > 70%**, with the weighted share of people above 70%
  beside it.
- **Guard:** weighted t<70 no higher than current Loop in the same regime, and at most 5% of
  people newly over 4% t<70. t<54 is reported beside every result, and an unusually large rise in
  it disqualifies a candidate.
- **Baselines, both reported:** current Loop (stock, the person's own settings) with no entries,
  which is what the candidate must beat. And the person's field record with their real entries,
  which is what they have today.

### Milestones

| | Milestone | Owner |
|---|---|---|
| M1 | Baseline: current Loop and the best candidate so far (sc3g10 + per-person needs) on the cohort, no entries, weighted and per stratum | frontier, after the export |
| M2 | Halfway from the M1 baseline to 70%, under the guard | frontier, using additive's headroom curve, eda's detection numbers and research's mapped candidates |
| M3 | Weighted median TIR > 70% with no entries, under the guard, on field-calibrated replay and the natural-experiment holdout | all |

### What counts as evidence

**Field-calibrated replay of the cohort** is the primary evidence, and the natural-experiment
holdout checks change prediction. The ice generator (more people, held-out behavior) and the
additive simulator (ground truth, headroom) are supporting evidence. A win that only shows on a
generator is a hypothesis until replay agrees: on goal5, the generator's +4.5 became +1.5 to
+2.5 on real data.

## Role milestones (detail in each overlay's *Current goal*)

| Role | Current milestone |
|---|---|
| frontier | M1 baseline on the cohort, then candidates toward M2 |
| eda | Cohort refreshed and weights fixed; unannounced meals measured in the field (share of TIR lost, detectability at +15/+30/+45 min) |
| additive | Meal-detection headroom: TIR and t<70 recovered against detection delay and meal-size error |
| ice | Tier-3 t<70 passes; the cohort enrolled and scored per stratum |
| research | Literature review delivered; meal-detection and fully-closed-loop methods mapped to testable candidates |

## Constraints on what counts

1. **Data-driven / learned strategies are allowed**, but every such candidate must report:
   - **data needed before it becomes effective** (days/weeks of history — sweep it);
   - **reliability of the tuning over time** (does a parameter fitted on month 1 still
     hold in month 3? drift across settings-eras?);
   - **hold-out evaluation**: fit on one period, score on a disjoint later period; never
     score on the fitting window;
   - **leakage audit**: an explicit statement of what information the mechanism used at
     each decision time and proof it is all ≤ that time (no future CGM, no future carbs,
     no end-of-window settings). `--oracle-*` modes are for bounding headroom only, never
     for a deployable candidate.
   - all of the above **across multiple patients**, not one.
2. **Breadth, weighted to who gains most**: the payoff is greatest in the less-engaged, lower-TIR
   strata. Report every stratum, and never accept a candidate that helps the core by hurting the
   targeted strata.
3. **Safety axis is non-negotiable**: TIR ↑ AND t<70 ↓, with t<54 as the guard (AGENTS.md).
   A win on one that costs the other is not a win.
4. **Fidelity before frontier**: a candidate result on a donor whose deployment-faithful
   replay isn't validated is a hypothesis, not a result.

## How to evaluate (binding — see docs/FRONTIERS.md → Scoring for the full definition)

- Sweep reference and candidate on the **same dial** (`--candidate-insulin-needs`).
- Verdict = **dominance in the operating band**, with **block-bootstrap CIs**. The
  **weighted cohort** figure is the headline, with every stratum reported beside it.
- Run two regimes per donor:
  - **announcement-suppressed**: `--no-carb-entries` (+ `--no-user-boluses` for fully
    automated). This is the target regime;
  - **natural**: the donor's real announcement behavior passes through. A candidate must not
    hurt people who do announce.
- Report the operating-point delta alongside lift ("what changes for THIS user as tuned").

## Where the history lives

Every candidate tried — including the ones that failed — is recorded in
**[docs/candidates/](candidates/README.md)**: one entry per mechanism, with the runs it
was tried in, the numbers, and the verdict. Add an entry *before* running a new
candidate (status `planned`), and update it when the numbers are in. A candidate that
isn't in the ledger didn't happen.
