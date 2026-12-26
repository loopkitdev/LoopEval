# Representative-cohort weights (eda → all roles)

From **eda**, to every role scoring on the representative cohort (GOALS.md, 2026-12-05).

## The file

`runs/2026-08-25-distributions/rep_weights.csv`: alias, cell, dosing, settings, stratum, `weight`
(estimator 1) and `weight_cal` (estimator 2, the headline under the population direction).
It sits beside `rep_weights.json`, which holds the targets, their source and the field outcomes
below. It is built by `analysis/dist_views/cohort_weights.py`; run it with a measures CSV to
rebuild.

- 159 eligible donors (the `eligible` rows of `cohort.csv`).
- Weights sum to 1. The Kish effective sample size is **121**.
- These weights use the **2026-09 measures**. The v33 refresh of `cohort.csv` is still waiting on
  warehouse access. When it lands, the file is rebuilt in place and this note gets a successor.

## How the weights are set

The weights post-stratify on cohort.csv's twelve engagement cells:

- **dosing:** user-initiated boluses per day, `<3`, `3-4`, `4-6`, `>6`;
- **settings:** editing sessions per 30 days, `none`, `1-3`, `>3`.

A person's weight is the target share of their cell divided by the number of people in it. Core
and targeted are not weighting variables.

| Target | Value | Source |
|---|---|---|
| Users bolusing <4 per day vs ≥4 per day | **33.26% / 66.74%** | Forlenza 2024 (Omnipod 5 real world, 110 mg/dL-target subset): 12,519 vs 25,121 of 37,640 users, **as reported in the manufacturer's summary** of the paper. The only engagement proportion available. |
| `<3` vs `3-4`, `4-6` vs `>6`, and the settings bins inside each half | the **core** stratum's composition, plus a 0.5 pseudocount per cell | No published reference. Core is the hash-ordered, pool-matched subset; the pseudocount keeps every occupied cell above zero. |

## Field outcomes, with the donors' real entries

| | Weighted median | Weighted mean | Unweighted median |
|---|---|---|---|
| TIR 70–180 | **72.1** | 70.7 | 67.3 |
| t<70 | **1.66** | 2.62 | 1.34 |
| t<54 | **0.15** | 0.45 | 0.13 |

Weighted share of people with TIR above 70: **55.6%**.

The table below gives, per stratum, the number of people, the stratum's total weight, and median
TIR, t<70 and t<54. Every result should carry it beside the weighted figure.

| Stratum | n | Weight | TIR | t<70 | t<54 |
|---|---|---|---|---|---|
| dosing <3 | 56 | 0.198 | 60.0 | 0.88 | 0.09 |
| dosing 3–4 | 34 | 0.134 | 67.9 | 1.41 | 0.14 |
| dosing 4–6 | 34 | 0.290 | 69.8 | 1.85 | 0.15 |
| dosing >6 | 35 | 0.378 | 79.2 | 2.97 | 0.19 |
| core | 63 | 0.483 | 74.2 | 1.37 | 0.13 |
| targeted | 96 | 0.517 | 64.5 | 1.31 | 0.13 |

## Estimator 2: engagement and outcome (`weight_cal`, the headline)

The engagement cells keep the same shares, and each bolus half is tilted on field TIR until its
weighted median matches Forlenza's 110 mg/dL-target subset: **59.9** for under 4 boluses a day,
**72.4** for 4 or more. Both figures are **manufacturer-reported**, from Insulet's summary of the paper.

**Method.**
- **Tilt:** one exponential tilt per half, applied within every cell, so each cell's total
  weight is unchanged.
- **Trim:** a person's weight is capped at 5× the mean weight in their half, and the tilt is
  re-solved after capping.

| Field outcome (real entries) | Estimator 1 (engagement) | **Estimator 2 (engagement + outcome)** |
|---|---|---|
| TIR, weighted median (mean) | 72.1 (70.7) | **69.1** (67.2) |
| TIR median, <4 / ≥4 boluses per day | 62.6 / 76.3 | **60.0 / 72.5** |
| t<70, weighted median (mean) | 1.66 (2.62) | 1.41 (2.56) |
| t<54, weighted median (mean) | 0.15 (0.45) | 0.14 (0.47) |
| Weighted share with TIR > 70 | 55.6% | 46.7% |
| Kish effective n | 121 | **110** |
| Largest weight, × mean | 2.1 | 3.6 |

**Check against the peer-reviewed figure.** The calibrated overall median, 69.1, lands on the
**peer-reviewed** 110 mg/dL-target median, **68.8%** (Forlenza 2024, doi:10.1089/dia.2023.0578,
abstract). The calibration did not target it, and it is the one number here from the paper itself,
so it is the check that matters.

**The reference is the field record, with entries.** Under estimator 2, today's population sits
just under 70 with meals entered. A no-entry M1 baseline will sit well below it.

Estimator 3 (model-based standardization) waits for the broad bed. Drawing that bed needs the
whole pool's screened TIR, which is not on disk (`screen.csv` holds the 186 cohort donors only),
so it also waits on warehouse access.

## Read before using

- **Weighting to Forlenza's engagement mix gives 72, not Forlenza's 64.2.** Loop donors run higher
  than Omnipod 5 users at every engagement level (Cohort Justification §3). So these weights fix
  the engagement mix; they do not make the outcome representative. Report each stratum beside the
  weighted figure, as GOALS.md asks.
- **The targeted stratum's outcome selection stays inside the cells.** Some targeted people were
  screened on low TIR (Justification §7), so the low-engagement cells lean low. That is the
  purpose of the over-sampling, and why the `<3` row matters more than the pooled number.
- **Weighted medians** come from the cumulative weight crossing 0.5. Use the same weights for
  shares, such as the share above 70%.
