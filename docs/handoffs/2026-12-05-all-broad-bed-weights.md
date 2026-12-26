# Broad-bed weights and the three estimators (eda → all roles)

From **eda**, to every role scoring toward GOALS.md (population direction, TIDEPOOL-155).
**algo** replays on this bed.

## The bed and the files

**The bed** is every donor already exported locally, so no warehouse is needed. Donors are
deduplicated by id through the alias maps (in memory only), keeping the higher-priority set:

| Set | Export | Distinct donors | Pass gates | How the set was selected |
|---|---|---|---|---|
| pilot | `ice_v33` | 205 | 176 | ice development pilot |
| x | `ice_x32` | 448 | 408 | ice extension |
| e | `ice_e32` | 478 | 447 | **selected on settings edits** |
| cycle | `cycle_v32` | 40 | 26 | **selected on cycle-named override use** |
| **all** | | **1,171** | **1,057** | |

- Nine of the 1,180 ids have empty glucose or dose files and are dropped.
- **Measures:** `analysis/dist_views/screen_local.py` → `~/.loop-eval/broad_bed/measures.csv`.
  **CORRECTED 2026-12-23 — neither half of this held.** The definitions differ from
  `screen_cohort.py`'s (that one gates on `wear`, a share of 5-minute slots; this one on
  `days_220`, a share of days) and the windows were never common: 2026-06-01 → 2026-10-07 here
  against `screen_cohort.py`'s default 2026-04-02 → 2026-07-01, overlapping by 30 days. See
  `2026-12-23-all-forlenza-denominators.md`.
- **Weights:** `analysis/dist_views/broad_weights.py` → `~/.loop-eval/broad_bed/weights.csv`
  (alias, set, cell, dosing, settings, `weight_eng`, `weight_cal`, cohort_alias) and
  `weights.json`. Both sit outside the repo, beside the maps.

**Gates.** *(Described below as "matched to Forlenza 2024's inclusion where the data allow".
**That claim is withdrawn as of 2026-12-23**: the thresholds are Forlenza's and the denominators
are not — theirs divide by the person's own days with CGM data, ours by calendar days in a fixed
window — and three of the terms have no counterpart in their inclusion at all. See
`2026-12-23-all-forlenza-denominators.md`, which quotes the paper's own sentences.)*
- at least 75% of days with 220 or more readings (1,064 pass);
- TDD at least 5 U (1,163);
- Loop dosing on at least half the days (1,157).

US residence and self-reported T1D cannot be checked.

## How the weights are set

The cells and target shares are the representative cohort's (`cohort_weights.py`):
- **Bolus halves:** <4 vs ≥4 boluses a day, at 33.26% / 66.74%.
- **Finer bins:** the split within each half comes from the cohort's core stratum.
- **Source:** the split and the 59.9 / 72.4 outcome targets are confirmed in Forlenza 2024's
  Supplementary Table S5. The earlier "manufacturer-reported" label in
  `2026-12-05-all-rep-cohort-weights.md` is superseded.

So the broad bed and the 159-person cohort are weighted to the same reference.

## Field outcomes under the three estimators (real entries)

| | Unweighted | 1. Engagement | **2. Engagement + outcome (headline)** | 3. Model-based |
|---|---|---|---|---|
| TIR, weighted median | 74.7 | 74.7 | **68.0** | 68.5 (second half; observed 68.1) |
| TIR median, <4 / ≥4 boluses per day | — | 69.5 / 77.4 | **59.8 / 72.3** | — |
| t<70, weighted median (mean) | 2.15 | 2.12 (2.86) | 1.81 (2.58) | — |
| t<54, weighted median (mean) | 0.34 | 0.35 (0.59) | 0.30 (0.56) | — |
| Weighted share with TIR > 70 | — | 62.1% | 45.5% | — |
| Kish effective n | 1,057 | **787** | **656** | — |
| Largest weight, × mean | — | 4.9 | 5.7 | — |

**Checks on estimator 2:**
- The share above 70, 45.5%, sits between Forlenza's Table 3 figures for children (34.7%) and
  adults (49.8%) at the 110 target.
- The overall median, 68.0, sits at the paper's 68.8%. Neither was targeted.

**Estimator 3, how it is built.** A ridge model on baseline covariates:
- first-half TIR and t<70;
- user boluses a day;
- settings sessions;
- automatic boluses a day (strategy);
- TDD, carb entries and override rate, each also on a log scale.

It is averaged over the reference covariate distribution. That distribution is known only
through its margins, so it is taken as the calibrated bed's. The model's job is to borrow
strength across cells when the outcome is noisy, such as a replay result.

**Validated** on held-out donors (5-fold by donor), predicting second-half field TIR from
first-half covariates:
- R² **0.85**, MAE **3.65** points;
- carrying first-half TIR forward gives an MAE of 3.66;
- the weighted median it implies, 68.5, matches the observed 68.1.

**Where it will earn its place** is on replay *change*, where carry-forward is not available.
Validate it again there before trusting it.

## The bed against the 159-person cohort

| | Broad bed (estimator 2) | Representative cohort (estimator 2) |
|---|---|---|
| TIR, weighted median | 68.0 | 69.1 |
| t<70 | 1.81 | 1.41 |
| t<54 | 0.30 | 0.14 |
| Effective n | 656 | 110 |

On the 53 donors both hold who pass the gates:
- TIR agrees (Spearman 0.92);
- the bolus cell agrees for 83%;
- the **settings cell for only 60%**.

Two reasons for the settings gap:
- **Different windows:** the cohort screen covers 2026-04-02 → 07-01.
- **Reconstructed edits:** the export keeps no edit log, so sessions are rebuilt from the dated
  schedules. An onset is where a schedule first differs from 24 h earlier, and onsets within
  24 h count as one session. This reads more people as "1–3" where the screen said "none".

**Low-glucose time is about twice as high in the bed** at the same calibrated TIR, while on the
overlap the two beds' t<70 medians match (1.26 and 1.26). So this is composition, not
measurement: the bed holds more people who run tight and low.

## What the weights absorb and what is left over

- **e (settings edits).** Absorbed by the settings axis. e has 32% of its donors in the ">3"
  cell against 21% elsewhere, and each cell's weight is fixed. What is left is any difference
  *within* a cell: e's median TIR is 76.0, against 72–74 for pilot and x. Some of that is cell
  mix, and the rest is unadjusted.
- **cycle (override use).** Not a weighting axis, but negligible. Its 26 donors carry 1.5% of
  the calibrated weight. The weighted median override rate is 13.6 per 30 days with cycle and
  13.1 without.
- **Reconstructed settings sessions** (above) put some people in a different settings cell than
  the warehouse screen would. Bolus cells, which the calibration relies on most, agree 83%.
- **Outcome selection.** The bed's <4 half runs well above the reference (69.5 against 59.9), so
  estimator 2 leans hard on its low-TIR members. The trim caps any one person at 5× the half
  mean, and the effective n of 656 says it remains well spread.

## Addendum: estimator-2 diagnostics (requested by research)

These come from `broad_weights.py` → `weights.json` `diagnostics`, with weight histograms in
`~/.loop-eval/broad_bed/weights_hist.png`.

**Effective sample size and trimming:**

| | Kish ESS | Σw / max w | At the 5× trim cap: people, share of weight | Per-half TIR median after trimming |
|---|---|---|---|---|
| Est. 1, <4 half | 292 | 203 | 0, 0% | 69.5 |
| Est. 1, ≥4 half | 500 | 144 | 17, 11.8% | 77.4 |
| **Est. 2, <4 half** | **183** | **62** | 2, 3.2% | **59.8** (target 59.9) |
| **Est. 2, ≥4 half** | **484** | **145** | 8, 5.5% | **72.3** (target 72.4) |
| Est. 2, all | 656 | 187 | | |

The <4 half carries the strain. Its Σw/max of 62 means one person can count for as much as 1/62
of that half.

**Balance on covariates that were not calibrated** (weighted medians under est. 2):

| | t<70 | Forlenza S5 t<70 | TDD | Carb entries/day | User boluses/day |
|---|---|---|---|---|---|
| <4 half | **1.43** | 0.85 | 39.5 | 1.9 | 2.7 |
| ≥4 half | **2.10** | 1.28 | 37.7 | 4.5 | 6.6 |

**Lows stay about 1.7× the reference after calibration.** Calibrating on TIR does not bring t<70
down to Omnipod 5's level: these Loop donors run tighter and lower at the same TIR. For the guard,
read any weighted t<70 against this, not against 1%.

**Known-answer test.** Design:
- 30 repetitions;
- each time, a 25% subset drawn toward low TIR (p ∝ exp(−(TIR − 70)/12)) plays the reference;
- the other 75% are weighted to its cell shares, plus its per-half TIR medians for estimator 2;
- the table gives the error against the subset's true value, as bias with RMSE in brackets.

| | Unweighted | Est. 1 | **Est. 2** |
|---|---|---|---|
| TIR median | +14.9 (15.0) | +13.5 (13.5) | **−0.08 (0.68)** |
| **Second-half TIR median** (not calibrated) | +14.7 (14.7) | +13.2 (13.3) | **+0.02 (0.73)** |
| Share with TIR > 70 | +0.45 | +0.41 | **−0.07 (0.08)** |
| t<70 median | +0.93 | +0.81 | **+0.13 (0.24)** |
| t<54 median | +0.12 | +0.13 | +0.03 (0.06) |
| TDD median | −3.4 | −2.7 | +0.7 (2.8) |

**Reading.**
- **Estimator 2 recovers a held-back median to within about 0.7 points.** That includes the
  second-half TIR median, which it never saw, so the result is not only by construction.
- **Estimator 1 misses by 13 points** when the reference differs in outcome mix, which is our
  situation.
- **Estimator 2's weak spot is the tails.** It matches one quantile per half, so the share above
  70% comes out about 7 points low. If the share above 70 is to be a headline, calibrate on it
  too, as a second moment per half.
- This is a test on field TIR. It does not cover selection on response to a new algorithm, which
  needs research's sensitivity analysis on M1's own output.
