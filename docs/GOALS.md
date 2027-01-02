# GOALS.md — what LoopEval is trying to find right now

## The goal

Improve the Loop dosing algorithm the point where a majority of a representative population of people with 
type 1 diabetes are able to reach consensus time in range and time below range in simulation while
announcing meals as much or as little as they choose.

In candidate versions, Meal Announcing stays available, and performance should not degrade for those who announce 
meals. Quality meal announcing will still likely outperform any improvements to automatic dosing.

We have two aims at once: handling unannounced meals, and reducing burden. With no meal entries the algorithm
has to dose for the meal on its own, and every meal left unannounced is one it must handle. Needing fewer 
settings to manage is the second half of burden; the Loop Adaptive role (`docs/agents/adaptive.md`) carries it.

### The population: representative, estimated from the breadth of the BDDP

**The reference** is the commercial AID population. Omnipod 5's median TIR is 69% at the common
110 mg/dL target (61% at 120, 54% at 130–150; Forlenza 2024, doi:10.1089/dia.2023.0578, abstract);
the overall median across all targets is 64.2%. In the 110-target group, the paper's results
(text, from its Supplementary Table S5) give a median TIR of 59.9% for people bolusing under 4
times a day and 72.4% for 4 or more, with t<70 at 0.85% and 1.28%. Of that group, 34.7% of
children and 49.8% of adults run above 70% TIR (Table 3). The 12,519 / 25,121 group sizes come
from Insulet's summary. Control-IQ's
mean TIR is 70.5% over the first 3 months after switching (Kovatchev 2022,
doi:10.2337/dc22-1217). The BDDP pool's median is about 75%, and its least-engaged users still run
about 72%. A result on the pool, or on the ice pilot (i001–i207, field TIR about 74%), is a
result on the easy population.

**The data** is the BDDP's full breadth wherever it helps. The pool's eligible donors (5,794 in
the 2026-09 screen) contain thousands of people in the low-engagement, low-TIR region that the
reference population is weighted toward, so a larger bed means smaller weights and tighter
intervals than any small cohort can give.

- **The replay bed** starts with eda's representative cohort: 159 eligible donors, built
  2026-09-04 (*BDDP Cohort Justification*, `analysis/dist_views/screen_cohort.py`,
  `runs/2026-08-25-distributions/cohort.csv`). Its v33 export goes to `~/.loop-eval/rep_v33/full`,
  window 2026-04-01 → 10-07.
- **It grows to a broad sample of the eligible pool**, about 1,000 donors stratified by engagement
  (dosing × settings cells) × baseline field TIR, with the low-TIR cells over-sampled and donors
  drawn by hash within each cell. eda draws it; simulator exports it. The pilot stays a
  development bed.

**Making it representative: three estimators, reported together.** We can be confident that the
target is reached when all three agree; where they disagree, the disagreement is the finding.

1. **Engagement post-stratification.** Weight the dosing × settings cells to the reference
   engagement mix (eda's `rep_weights.csv`, Forlenza's <4 / ≥4 split).
2. **Engagement and outcome calibration (the headline).** Rake the weights so the weighted field
   TIR in each engagement half matches the reference (59.9 / 72.4). Trim
   extreme weights and report the effective sample size. Check it against the peer-reviewed
   figure: the weighted overall median should come out near 68.8% (the 110 target). On the
   159-person cohort it gives 69.1%, without that figure being targeted.
3. **Model-based standardization.** Across the whole bed, fit each person's outcome and change
   against their baseline covariates (field TIR and t<70, engagement, strategy, TDD, carb-entry
   rate). Predict it over the reference population's covariate distribution, and validate on
   held-out donors before trusting it.

Every engagement stratum is reported beside the weighted figures. A pooled, unweighted figure
describes nobody.


### How the target is judged from replay (the user's decisions, 2027-01-01 and 2027-01-02)

A replayed level cannot decide it: resampling the representative cohort moves its median TIR by about 3 points.
The target is judged on a gain between two arms replayed on the same people.

1. **Two references.** Stock Loop for everyone stays the reference for ranking candidates. The target's gain is
   also stated against the as-deployed arm (each person on the configuration they really run), replay against
   replay, because a gain over stock is not a gain over what people have today.
2. **One configuration per candidate.** Every group in a comparison runs the same candidate configuration. It is
   not tuned separately for people who announce every meal, some, or none, or for any other subgroup.
3. **No pass mark to a tenth of a point.** Every mean gain is printed with the share of weighted people gaining and
   the bottom tenth of per-person gain beside it.
4. **No allowance on lows.** A candidate's weighted time below 70 is no higher than the reference arm's, in each
   group the guard is checked on. A rise too small for a paired replay to resolve is still a rise. Where a guard
   that holds with margin is wanted, the candidate's setting is backed off instead.
5. **The guard is not applied within glucose groups, and lows are reported by them.** The guard holds overall and
   in each announcing group. A candidate may meet it with more lows for people who run high and fewer for people
   who run low, so the change in time below 70 and below 54 is printed for each group of prior mean glucose
   beside every result.


## Secondary goal: simulators that predict outcomes

Replay, the ice generator and the additive simulator are judged by how well
they predict what really happened when people changed something: the natural experiments in the
BDDP (settings edits, algorithm and platform switches), scored on the held-out list in
`docs/credibility/`. Better prediction makes every candidate result more trustworthy.
Prediction performance should be tracked over time, and focused on three areas:

- **lows:** the change in time below 70 and in low episodes;
- **individual variation:** per-person predicted change against the field, not only the cohort mean;
- **hourly needs variation:** the change by hour of day.

Project keeps the scoreboard, `docs/credibility/prediction-scoreboard.md`: one row per simulator and
date, on fixed metrics.

## Where the history lives

Every candidate tried — including the ones that failed — is recorded in
**[docs/candidates/](candidates/README.md)**: one entry per mechanism, with the runs it
was tried in, the numbers, and the verdict. Add an entry *before* running a new
candidate (status `planned`), and update it when the numbers are in.
