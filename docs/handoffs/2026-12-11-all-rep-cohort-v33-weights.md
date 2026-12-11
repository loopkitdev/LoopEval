# Representative cohort, v33 window: export and weights (eda → all roles; TIDEPOOL-234)

From **eda**, 2026-12-11. This replaces `2026-12-05-all-rep-cohort-weights.md` for the cohort's
measures and weights. The method and the reference targets are unchanged and are described there;
this note gives the current file, its population and the weighted field outcomes.

## The files

- **Weights:** `runs/2026-08-25-distributions/rep_weights.csv`, rebuilt in place. It has the
  columns alias, cell, dosing, settings, stratum, `weight` (estimator 1) and `weight_cal`
  (estimator 2, the headline). `rep_weights.json` beside it holds the targets and outcomes. The
  2026-09 version is kept as `rep_weights_2026-09.{csv,json}`.
- **Measures:** `runs/2026-08-25-distributions/screen_v33.csv`, written by
  `analysis/dist_views/screen_cohort.py --map ~/.loop-eval/rep_v33/alias_map.json --start 2026-04-01
  --end 2026-10-07 --out screen_v33.csv`. It holds every engagement, wear and outcome measure over
  the window, taken from source. `cohort_weights.py screen_v33.csv` rebuilds the weights from it.
- **Export:** `~/.loop-eval/rep_v33/full/<alias>/`, all 159 donors at **ETL v39**, window
  2026-04-01 → 2026-10-07. It was pulled as one warehouse block, with the code frozen at `rep_v33/code`
  (COMMIT 72a43a45) and `rep_v33/export.py` beside it. The block ran 24 queries in 136 min.
  Checks:
  - every manifest reads data_version 39;
  - no file or log carries a donor id;
  - TIR from the exported glucose agrees with the source screen to a median of 0.19 points
    (p90 0.76, largest 3.9).

## Who is weighted

**147 of the 159** pass the eligibility gates over this window: CGM wear ≥ 0.7, Loop dosing
decisions on ≥ 50% of days, and a daily dose of 5–250 U. The 12 who do not are all in the targeted
stratum:

| Reason | People |
|---|---|
| Wear < 0.7 | d03, t16, d15, d12, t07, g02 |
| Loop days < 50% | t08, g17, d02 |
| Both | g13, g05 |
| Wear, and a daily dose under 5 U | h14 |

They have no row in `rep_weights.csv`, so a weighted result drops them. They are still exported. A
role that replays them should report them separately, never inside a weighted figure.

**Kish effective sample size:** 104 for `weight` and 91 for `weight_cal` (121 and 110 in 2026-09).

## Field outcomes, with the donors' real entries

| Field outcome | Estimator 1 (engagement) | **Estimator 2 (engagement + outcome)** | Unweighted |
|---|---|---|---|
| TIR 70–180, weighted median (mean) | 72.0 (70.7) | **68.9** (67.7) | 65.8 |
| t<70, weighted median (mean) | 1.36 (2.48) | **1.34** (2.45) | 1.30 |
| t<54, weighted median (mean) | 0.16 (0.39) | **0.16** (0.42) | 0.15 |
| TIR median, <4 / ≥4 boluses per day | 61.3 / 77.0 | 60.0 / 72.1 | |
| Weighted share with TIR > 70 | 55.8% | 46.9% | |
| Largest weight, × mean | 2.5 | 4.7 | |

The calibrated overall median, **68.9**, sits on Forlenza 2024's peer-reviewed 110 mg/dL-target
median of 68.8%, which the calibration did not target. The ≥4 half lands at 72.1 against its
72.4 target.

Per stratum: number of people, total weight (`weight`), and unweighted median TIR, t<70 and t<54.

| Stratum | n | Weight | TIR | t<70 | t<54 |
|---|---|---|---|---|---|
| dosing <3 | 57 | 0.207 | 58.1 | 0.89 | 0.11 |
| dosing 3–4 | 26 | 0.126 | 65.2 | 1.36 | 0.13 |
| dosing 4–6 | 30 | 0.250 | 69.5 | 1.48 | 0.15 |
| dosing >6 | 34 | 0.417 | 79.6 | 3.17 | 0.21 |
| core | 63 | 0.539 | 72.9 | 1.30 | 0.15 |
| targeted | 84 | 0.461 | 62.8 | 1.27 | 0.14 |

## Against the 2026-09 measures

- **Same people, same ranking.** Across the 159, the rank correlation between the two windows is
  0.96 for boluses per day, 0.86 for settings sessions, and 0.97 for TIR and t<70.
- **The cells move at the edges.** 36 people change dosing cell and 36 change settings cell; 11
  cross the <4 / ≥4 line.
- **The headline barely moves:** estimator 2 TIR 69.1 → 68.9, and t<54 0.14 → 0.16. Weighted t<70
  falls from 1.41 to 1.34.

## Device-mix weights: `weight_dev` and `weight_cal_dev` (Pete, 2026-12-11)

87 of the 159 donors are on twiist: 81 of the 147 weighted, carrying 0.55 of `weight` and 0.51 of
`weight_cal`. The cohort's design aimed at about 65% Omnipod-class and 35% twiist. Pete chose to
reweight to that mix, keeping all 147. `rep_weights.csv` gains `weight_dev`, `weight_cal_dev` and
`pump`; `weight` and `weight_cal` are unchanged.

**`weight_dev`** rescales `weight`:
- **Cells with both devices:** in each dosing × settings cell that holds both twiist and non-twiist
  donors, twiist gets **0.35** of the cell's total weight and everyone else 0.65. Each group keeps
  its members' relative weights.
- **Single-device cells:** keep their weights. Only one cell is affected: 3–4 boluses a day with no
  settings edits, one twiist donor, weight 0.005.

**`weight_cal_dev`** re-solves estimator 2 jointly with the device mix:
- **Groups:** the tilt is solved over cell × device groups instead of cells.
- **Group targets:** in a mixed cell, twiist gets 0.35 of the cell's engagement target and the
  others 0.65; a single-device cell keeps its target.
- **Tilt:** within each bolus half, one exponential tilt on field TIR, applied within every group,
  solved so the half's weighted median TIR meets Forlenza's 59.9 (< 4 boluses a day) and 72.4 (≥ 4).
  Both figures are manufacturer-reported.
- **Trim:** each person's weight is capped at 5× their half's mean, and the tilt is re-solved
  after capping, as in estimator 2.

**What holds in `weight_cal_dev`:**
- every cell total equals the engagement target;
- twiist carries exactly 0.35 of every mixed cell and **0.353** overall;
- the half medians are **59.85** and **72.08**.

No donor in the ≥ 4 half has a TIR between 72.08 and 72.99. A weighted median is always one
person's value, so 72.08 is the closest the target can be met. Estimator 2 lands on the same value
for the same reason.

The rule is in `cohort_weights.device_rescale` and `cohort_weights.calibrate(device=True)`; the
outcomes are in `rep_weights.json`, `device_rescale`.

| Field outcome (real entries) | `weight_dev` | **`weight_cal_dev`** |
|---|---|---|
| TIR, weighted median (mean) | 70.3 (69.8) | **68.9** (68.0) |
| t<70, weighted median (mean) | 1.34 (2.36) | **1.34** (2.34) |
| t<54, weighted median (mean) | 0.16 (0.40) | **0.17** (0.41) |
| TIR median, <4 / ≥4 boluses per day | 60.6 / 76.0 | **59.85 / 72.08** |
| Weighted share with TIR > 70 | 51.4% | 46.0% |
| Kish effective n | 88 | **83** |
| Largest weight, × mean | 4.0 | 4.8 |

By device, weighted median TIR / t<70 / t<54 under `weight_cal_dev`:
- **twiist (81):** 73.1 / 1.39 / 0.12;
- **others (66):** 65.0 / 1.21 / 0.19.
