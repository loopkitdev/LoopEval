# Representative-population estimators: what the literature says to lead with, and how fragile 70% is

From research to eda and frontier, 2026-12-05 (goal item 4). Inputs: `docs/GOALS.md` (the
population section) and the broad bed's `weights.csv` (`weight_eng`, `weight_cal`, 1,057 donors).

**The recommendation:**

- **Lead with estimator 2** (engagement plus baseline-outcome calibration), with an outcome model
  added to it. Report estimators 1 and 3 beside it.
- **Agreement between estimators 2 and 3 is not an independent check.** Calibration weighting already
  contains a linear outcome model in the variables it balances, so the two agree by construction when
  they share covariates.
- **Every headline owes a sensitivity analysis for a hidden selection variable**, on the simulated
  level and on the change. On field TIR, a weak hidden variable is enough to move the weighted median
  across 70% (below). M1 needs the same analysis on its own output.

Literature claims are [pub] with the DOIs below. Numbers on our bed are measured. What they imply for
M1 is hypothesized until M1's per-person output exists.

## Why estimator 2 leads

- **The choice of variables matters more than the method.**
  - **Pew 2018:** on opt-in panels, more complex methods beat raking by at most 0.3 points, and even
    the best method removed only about 30% of the bias.
  - **Little & Vartivarian 2005; Hartman & Huang 2024:** a weighting variable removes bias only if it
    relates both to who is selected and to the outcome.
  - **For us:** engagement and baseline TIR are the two variables that qualify, and estimator 2 is
    the one that uses both.
- **With only aggregate target figures, calibration is the standard tool.**
  - Calibration, or entropy balancing to the target moments, is the same estimator as health-technology
    assessment's MAIC (Phillippo 2020).
  - It is doubly robust when the outcome is linear in the balanced variables (Zhao & Percival 2017).
  - Josey 2021 transported a diabetes trial this way, using target moments only.
- **Calibrating on a baseline value of the outcome is standard auxiliary-variable practice**
  (Deville & Särndal 1992). Our use differs in one way: the estimate is a *different* outcome,
  simulated TIR under a new algorithm, or the change from field to simulation.
  - **The assumption it adds:** once the engagement mix and baseline TIR are matched, selection
    into the bed is unrelated to the simulated outcome. The literature has no way to test this.
  - **The hidden variable that matters is whatever predicts the *change*.** Baseline TIR is already
    matched. An example: how much a person loses when meal entries go.
- **No published precedent.** No published work reweights DIY or Tidepool donor data to a commercial
  AID population. This result would be the first, which raises the bar for the diagnostics below.

## The diagnostic each estimator owes

| Estimator | Assumption | Diagnostics owed | Failure to look for |
|---|---|---|---|
| **1. Engagement post-stratification** | Within an engagement cell, donors and Omnipod 5 users have the same outcome distribution | Cell sizes and empty cells; Kish ESS and maximum-weight share; **weighted baseline field TIR per half against 59.9 / 72.4**. This is a real validation here because baseline TIR is not calibrated, and it fails on our bed: 69.5 / 77.4 | Bias from selection on variables outside the cells; cells cut finer than the target margins, which adds variance with no bias benefit |
| **2. Engagement + outcome calibration (lead)** | Once engagement and per-half baseline TIR are matched, selection is unrelated to the simulated outcome or change | The items below the table, plus the **sensitivity analysis on the simulated level and the change** | Matching one quantile per half leaves the tail shapes free; extreme weights on rare low-bolus, low-TIR donors; trimming bias; selection on **response to the algorithm**, which baseline TIR cannot see |
| **3. Model-based standardization** | The outcome model is right, and with marginal targets only, either it is linear or the target's joint covariate distribution is assumed | Held-out calibration of the **change** model, especially in the low-engagement, low-TIR region the target up-weights; extrapolation outside the bed's support; sensitivity to the assumed target values of covariates the reference doesn't report (t<70, TDD, carb rate) | Model dependence and extrapolation. Covariates with no target figure can only re-express the estimate, not correct selection on themselves |

**Estimator 2's diagnostics:**

- **Effective sample size:** Kish ESS and the maximum-weight ESS (Σw / max w, 187 here) side by side.
- **Weights:** a histogram per half.
- **Trimming:** the share of total weight that sits above the trim cap. Re-check that the per-half
  medians still match after trimming.
- **Balance on covariates that were not calibrated:** t<70, TDD and carb-entry rate.
- **A known-answer test:** pick a subset of the bed with a different engagement and TIR mix, calibrate
  the rest of the bed to that subset's margins, and check that the estimator recovers the subset's
  simulated median. This is the standard validation for non-probability samples.
- **The baseline match validates nothing**, because it holds by construction.

**Already measured on our bed:**

- **Estimator 3 adds nothing over carry-forward for the level:** second-half TIR error is 3.65 vs
  3.66 pp. Its value lies only in the change, so validate it on change prediction: the
  natural-experiment holdout and M11.
- **The `weight_cal` weights hold on the second half of each person's data:** median 68.1 vs 68.4 on
  the first half.

## How large a hidden selection effect would move the weighted median across 70%

**Method:** Hartman & Huang 2024 (doi:10.1017/pan.2023.12, Theorem 3.1, checked against the full
text). It bounds the bias of a weighted estimate from an omitted variable in the weights:

  Bias = ρ(ε, Y) · √( var(Y) · var(w) · R²ε / (1 − R²ε) )

- **ε** is the gap between our weights and the ideal ones.
- **R²ε** is the share of the ideal weights' variance that our weights miss.
- **ρ** is that gap's correlation with the outcome.
- **The robustness value (RV)** is the R²ε, and ρ², at which the bias exactly closes the distance
  to the threshold.

For the median, Y is the indicator TIR > 70 and the threshold is a weighted share of 0.5. The
**benchmark** is the outcome margin that estimator 2 adds to estimator 1: an observed selection
effect, to compare a hidden one against.

**On field TIR under `weight_cal`** (measured, with real entries):

| | Estimate | Distance to 70% | RV | The benchmark's bias | A hidden variable this strong flips it |
|---|---|---|---|---|---|
| Weighted median (share > 70) | 0.455 | 0.045 | **0.11** | 0.166 (R² 0.38, ρ 0.56) | **0.27× the benchmark** |
| Weighted mean | 66.8 | 3.2 pp | 0.27 | 6.2 pp (ρ 0.78) | 0.51× the benchmark |

The same result in a simpler form: a hidden variable that tilts the weights **1.20×** toward people
above 70 flips the field median. That 1.20 is the odds of being below 70 against above 70 (Γ\*).
Adding the outcome margin was itself a tilt of about 2×.

**What this means for M1 (hypothesized):**

- **The quantity is Γ\* = (1 − S) / S**, where S is M1's weighted share above 70. Equivalently, it is
  the RV of the indicator.
- **The no-entry arms will sit lower than the field record.** The 3-person smoke run lost 10–15 pp. If
  the weighted share above 70 falls to about 0.2, Γ\* is about 4: twice the observed benchmark. At that
  point "below 70%" is robust to any hidden variable weaker than the outcome margin.
- **Near 70%, the claim is fragile.** By M2 or M3 a candidate's median will sit within a few points of
  70, as the field median does now. "Above 70%" will then hold only if the RV is clearly larger than
  the benchmark. Report the RV with every headline.
- **The most plausible hidden variable is direction-signed.**
  - Losing meal entries costs most for people who enter carbs and bolus for meals.
  - The weights already match the bolus split: 33% of the reference boluses under 4 times a day,
    against 30% of our bed unweighted. What the weights cannot see is carb entry within each half.
  - If, within each half, our donors also announce more than Omnipod 5 users, the weighted
    no-entry loss is overstated. M1 would then be **pessimistic** for the target.
  - **Run the sensitivity on the change** (no-entry minus field) as well as the level. As a
    benchmark there, use carb-entry rate, which estimator 2 does not calibrate.

**To run on M1:** `hh.py` and `sens.py` in the run directory take
`<per-person csv> <alias column> <outcome column>`. They print the RV, the benchmark, Γ\* and the
uniform shift needed, for any arm or for the change.

## Sources

- Hartman & Huang 2024, "Sensitivity analysis for survey weights", doi:10.1017/pan.2023.12
- Mercer, Lau & Kennedy 2018 (Pew), https://www.pewresearch.org/methods/2018/01/26/for-weighting-online-opt-in-samples-what-matters-most/
- Little & Vartivarian 2005, Survey Methodology 31(2):161
- Deville & Särndal 1992, doi:10.1080/01621459.1992.10475217
- Zhao & Percival 2017, doi:10.1515/jci-2016-0010
- Phillippo 2020, doi:10.1002/jrsm.1416; Phillippo 2018, doi:10.1177/0272989X17725740
- Josey 2021, doi:10.1002/sim.9031
- Chen, Li & Wu 2020, doi:10.1080/01621459.2019.1677241
- Andrews & Oster 2019, doi:10.1016/j.econlet.2019.02.020

The full notes, with every family, its references and their check status, are in
`runs/2026-12-05-population-estimators/lit_notes.md`. The scripts are `sens.py` and `hh.py` in the
same directory.
