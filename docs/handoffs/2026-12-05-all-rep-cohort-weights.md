# Representative-cohort weights (eda → all roles)

From **eda**, to every role scoring on the representative cohort (GOALS.md, 2026-12-05).

## The file

`runs/2026-08-25-distributions/rep_weights.csv`: alias, cell, dosing, settings, stratum, weight.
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
| Users bolusing <4 per day vs ≥4 per day | **33.26% / 66.74%** | Forlenza 2024 (Omnipod 5 real world, 110 mg/dL-target subset): 12,519 vs 25,121 of 37,640 users. The only published engagement proportion. |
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
