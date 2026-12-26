# Situations where people go low, step 1: setups before field lows, ranked

From eda to project (loopeval), for `docs/situations.md`. 2026-12-13, TIDEPOOL-276.

## What was measured

- **Bed:** the broad bed, 1,057 Loop donors, 2026-06-01 → 10-07, weighted by `weight_cal`. As a check, the
  v33 representative cohort (147 eligible, 2026-04-01 → 10-07, `weight_cal_dev`), column "rep_v33".
- **Lows:** CGM below 70, and separately below 54, for at least 15 min. Runs less than 30 min apart merge,
  so a rescue bounce over the line and back is one low. Onset is the first reading below.
  - Below 70: 127,216 lows in 1,051 of 1,057 people. Median nadir 58, duration 30 min, net IOB 0.65 U at 54.
  - Below 54: 29,629 lows in 1,008 people. Median nadir 43, duration 25 min, net IOB 0.66 U at 54.
- **Setups:** flags built only from what Loop had at the time, looking back up to 6 h (24 h for "same time
  yesterday"). Carbs count from when Loop could see them; presets count from their start or end. Definitions
  are at the end.
- **Relative risk (RR):** P(onset within 150 min | setup) against times without it.
  - Mantel–Haenszel over strata of person × 3-hour local band.
  - Times are sampled every 15 min. Glucose must be at or above the threshold, with no low under way or
    ended in the last 30 min.
  - 95% CI by person bootstrap.
  - Two further columns:
    - **beyond glucose now:** strata also split by current glucose (70–100, 100–140, 140–180, >180);
    - **forecast min ≥ 80:** only times when Loop's 4-hour forecast minimum was at least 80. This is the
      risk Loop's forecast does not carry.
- **Reach:** a low counts toward a setup if the setup was present at any sampled time in the 150 min
  before onset. Columns:
  - people with at least one such low (n, and weighted share);
  - those lows per person-year, weighted;
  - excess lows per person-year, = rate × (1 − 1/RR).
- **Reliability:** "P(low ≤ 150 min after start)" is the share of setup starts followed by a low, against
  the same person's chance at any time. "Reliable for" counts people with at least 4 starts, at least half
  followed by a low, and at least twice their own base rate. In brackets is how many people would reach
  that by chance (binomial on each person's base rate).
- **Severity:** median nadir, duration below the threshold, and net IOB at the crossing of 54.
- **Flag "Forecast said ≥ 80":** the share of the setup's lows where Loop's forecast 60–90 min before onset
  had a 4-hour minimum of at least 80. The baseline over all lows is **60% (below 70) and 51% (below 54)**.
  A setup above that is one the forecast misses more often than usual.
  - The forecast is the broad bed's decision-time replay with each donor's deployed configuration
    (`broad_bed/forecasts`), not the recorded bgForecast, which is only in the warehouse.
- **Ranking:** (RR − 1) × weighted share of people. Setups marked ᵀ are glucose-trajectory states that Loop
  sees directly.
- **Rows shown:** setups whose CI lower bound is above 1.05, plus the S1/S2 family. Time of day and the
  null setups are listed after the tables.


**Below 70 mg/dL**

| Rank | Setup | RR (95% CI) | Beyond glucose now | Forecast min ≥ 80 | rep_v33 | People (n, wtd %) | Lows in setup /py (wtd) | Excess /py (wtd) | P(low ≤ 150 min after start) vs any time | Reliable for (chance) | Nadir | Dur, min | IOB at 54, U | Forecast said ≥ 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `fast_fall` ᵀ | 2.91 (2.83–3.01) | 2.32 | 2.68 | 3.48 | 1041, 97% | 143.5 | 94.2 | 32.2% vs 10.6% | 101 (0) | 55 | 30 | 1.11 | 57% |
| 2 | `post_high_fall` ᵀ | 2.34 (2.27–2.40) | 2.22 | 2.09 | 2.48 | 1004, 96% | 68.5 | 39.2 | 16.8% vs 8.1% | 29 (2) | 55 | 30 | 0.80 | 49% |
| 3 | `manual_descent` ᵀ | 2.20 (2.13–2.27) | 2.18 | 1.96 | 2.34 | 866, 80% | 26.0 | 14.2 | 18.4% vs 9.0% | 40 (3) | 55 | 30 | 0.99 | 40% |
| 4 | `auto_descent` ᵀ | 2.11 (2.00–2.22) | 2.31 | 2.07 | 1.91 | 512, 52% | 6.6 | 3.5 | 15.8% vs 7.3% | 17 (5) | 55 | 30 | 1.09 | 53% |
| 5 | `carbs_no_rise_hiIOB` | 1.38 (1.34–1.42) | 1.31 | 1.39 | 1.38 | 946, 84% | 45.2 | 12.5 | 16.2% vs 10.0% | 5 (0) | 57 | 30 | 1.97 | 59% |
| 6 | `carbs_no_rise` | 1.33 (1.30–1.36) | 1.14 | 1.31 | 1.35 | 964, 86% | 63.2 | 15.6 | 16.1% vs 10.2% | 2 (0) | 57 | 30 | 1.57 | 60% |
| 7 | `post_low_6h` | 1.28 (1.26–1.31) | 1.22 | 1.30 | 1.52 | 1007, 92% | 134.5 | 29.8 | 19.3% vs 12.7% | 0 (0) | 56 | 35 | 0.64 | 54% |
| 8 | `same_time_yday` | 1.26 (1.25–1.29) | 1.22 | 1.31 | 1.44 | 986, 89% | 100.7 | 21.1 | 19.2% vs 13.9% | 0 (0) | 57 | 35 | 0.76 | 59% |
| 9 | `S1_iob3` | 1.60 (1.49–1.70) | 1.47 | 1.33 | 1.23 | 406, 36% | 5.6 | 2.1 | 16.5% vs 8.0% | 34 (4) | 57 | 30 | 1.95 | 54% |
| 10 | `cgm_resume` | 1.23 (1.20–1.26) | 1.25 | 1.29 | 1.23 | 997, 92% | 36.5 | 6.8 | 12.8% vs 9.9% | 3 (1) | 55 | 30 | 0.48 | 57% |
| 11 | `S1_sens_start_hiIOB` | 1.53 (1.45–1.64) | 1.43 | 1.29 | 1.47 | 452, 39% | 6.7 | 2.3 | 17.0% vs 8.8% | 28 (4) | 56 | 25 | 1.42 | 56% |
| 12 | `S1_p90` | 1.69 (1.57–1.82) | 1.61 | 1.43 | 1.55 | 317, 27% | 2.8 | 1.2 | 18.5% vs 8.8% | 36 (3) | 56 | 25 | 1.96 | 54% |
| 13 | `cgm_resume_2h` | 1.21 (1.18–1.25) | 1.24 | 1.30 | 1.21 | 928, 85% | 20.7 | 3.7 | 12.7% vs 10.0% | 3 (1) | 55 | 30 | 0.56 | 57% |
| 14 | `loop_back` | 1.13 (1.11–1.16) | 1.14 | 1.16 | 1.14 | 955, 88% | 32.1 | 3.7 | 12.4% vs 9.9% | 4 (1) | 56 | 30 | 0.74 | 59% |
| 15 | `post_low_rebound` | 1.13 (1.11–1.16) | 1.36 | 1.10 | 1.21 | 960, 86% | 53.6 | 6.3 | 10.8% vs 12.4% | 0 (0) | 55 | 35 | 0.94 | 55% |
| 16 | `high_corr_on_iob` | 1.13 (1.09–1.17) | 1.51 | 1.00 | 1.01 | 888, 79% | 28.4 | 3.2 | 6.7% vs 8.6% | 2 (2) | 56 | 30 | 0.98 | 42% |
| 17 | `overbolus_meal` | 1.12 (1.09–1.15) | 1.22 | 1.07 | 1.18 | 916, 82% | 50.1 | 5.4 | 14.6% vs 10.7% | 4 (1) | 56 | 30 | 1.60 | 53% |
| 18 | `rebound_corrected` | 1.12 (1.09–1.15) | 1.27 | 1.07 | 1.16 | 766, 64% | 28.9 | 3.1 | 15.0% vs 14.7% | 2 (2) | 55 | 35 | 0.96 | 47% |
| 19 | `S1b_sens_start_loIOB` | 1.13 (1.08–1.19) | 0.94 | 0.98 | 1.05 | 567, 49% | 13.6 | 1.6 | 12.2% vs 8.4% | 13 (3) | 58 | 25 | 0.24 | 63% |
| 20 | `strong_active` | 1.14 (1.08–1.21) | 1.34 | 1.19 | 1.04 | 416, 34% | 15.4 | 1.9 | 10.5% vs 11.9% | 3 (3) | 57 | 30 | 1.02 | 60% |
| 21 | `tgt_start` | 1.30 (1.22–1.38) | 1.14 | 1.19 | 1.41 | 142, 12% | 3.8 | 0.9 | 13.3% vs 8.4% | 3 (1) | 58 | 30 | 0.59 | 59% |
| 22 | `S2r_sens_end_round` | 1.04 (1.00–1.09) | 1.03 | 1.11 | 1.13 | 491, 43% | 8.5 | 0.3 | 10.0% vs 9.0% | 10 (3) | 58 | 30 | 0.59 | 62% |
| 23 | `S2_hiIOB` | 1.02 (0.97–1.09) | 1.14 | 1.00 | 1.01 | 378, 32% | 3.6 | 0.1 | 10.1% vs 8.6% | 8 (3) | 56 | 30 | 1.56 | 53% |
| 24 | `S2_sens_end` | 1.00 (0.97–1.04) | 1.04 | 1.05 | 1.00 | 595, 51% | 17.5 | 0.0 | 9.4% vs 8.7% | 7 (3) | 57 | 30 | 0.79 | 61% |

**Below 54 mg/dL**

| Rank | Setup | RR (95% CI) | Beyond glucose now | Forecast min ≥ 80 | rep_v33 | People (n, wtd %) | Lows in setup /py (wtd) | Excess /py (wtd) | P(low ≤ 150 min after start) vs any time | Reliable for (chance) | Nadir | Dur, min | IOB at 54, U | Forecast said ≥ 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `fast_fall` ᵀ | 3.91 (3.72–4.09) | 3.26 | 3.17 | 4.54 | 967, 88% | 45.4 | 33.8 | 10.2% vs 2.7% | 2 (0) | 42 | 25 | 1.17 | 52% |
| 2 | `post_high_fall` ᵀ | 2.85 (2.72–2.98) | 2.76 | 2.21 | 2.96 | 803, 79% | 19.9 | 12.9 | 4.8% vs 2.0% | 1 (0) | 42 | 25 | 0.84 | 40% |
| 3 | `manual_descent` ᵀ | 2.71 (2.54–2.89) | 2.72 | 2.05 | 2.88 | 573, 52% | 7.5 | 4.7 | 5.2% vs 2.2% | 4 (0) | 42 | 25 | 1.09 | 33% |
| 4 | `cgm_resume` | 1.62 (1.56–1.71) | 1.62 | 1.74 | 1.50 | 808, 75% | 11.7 | 4.5 | 4.2% vs 2.4% | 0 (0) | 40 | 25 | 0.44 | 48% |
| 5 | `cgm_resume_2h` | 1.67 (1.59–1.77) | 1.68 | 1.80 | 1.55 | 717, 65% | 7.0 | 2.8 | 4.1% vs 2.4% | 0 (0) | 41 | 25 | 0.49 | 49% |
| 6 | `carbs_no_rise_hiIOB` | 1.62 (1.54–1.70) | 1.52 | 1.50 | 1.72 | 723, 62% | 12.5 | 4.8 | 4.3% vs 2.3% | 1 (0) | 44 | 25 | 2.25 | 53% |
| 7 | `auto_descent` ᵀ | 2.39 (2.18–2.64) | 2.71 | 2.76 | 2.35 | 253, 26% | 2.0 | 1.2 | 4.8% vs 2.0% | 2 (0) | 42 | 25 | 1.12 | 47% |
| 8 | `post_low_6h` | 1.43 (1.39–1.48) | 1.36 | 1.48 | 1.74 | 866, 77% | 38.4 | 11.6 | 4.9% vs 3.3% | 0 (0) | 43 | 25 | 0.66 | 48% |
| 9 | `carbs_no_rise` | 1.46 (1.39–1.52) | 1.26 | 1.32 | 1.59 | 768, 67% | 17.2 | 5.4 | 4.1% vs 2.4% | 1 (0) | 44 | 25 | 1.75 | 54% |
| 10 | `same_time_yday` | 1.35 (1.32–1.39) | 1.31 | 1.43 | 1.61 | 821, 72% | 28.8 | 7.5 | 5.0% vs 3.6% | 0 (0) | 43 | 25 | 0.77 | 52% |
| 11 | `post_low_rebound` | 1.35 (1.30–1.40) | 1.58 | 1.34 | 1.43 | 746, 66% | 17.3 | 4.5 | 3.4% vs 3.3% | 0 (0) | 42 | 25 | 1.02 | 47% |
| 12 | `loop_back` | 1.29 (1.23–1.36) | 1.28 | 1.34 | 1.37 | 707, 64% | 9.5 | 2.2 | 3.4% vs 2.5% | 0 (0) | 42 | 25 | 0.71 | 50% |
| 13 | `high_iob_nocob` | 1.35 (1.26–1.44) | 1.99 | 1.33 | 0.98 | 576, 51% | 8.9 | 2.3 | 2.8% vs 2.2% | 0 (0) | 42 | 25 | 1.91 | 30% |
| 14 | `S1_iob3` | 1.95 (1.67–2.25) | 1.73 | 1.39 | 1.03 | 218, 18% | 1.7 | 0.8 | 4.5% vs 1.8% | 2 (0) | 43 | 25 | 2.29 | 46% |
| 15 | `high_corr_on_iob` | 1.32 (1.25–1.39) | 1.72 | 1.15 | 1.15 | 603, 53% | 8.0 | 2.0 | 1.9% vs 2.0% | 0 (0) | 42 | 25 | 1.08 | 34% |
| 16 | `S1_sens_start_hiIOB` | 1.79 (1.58–2.02) | 1.60 | 1.39 | 1.21 | 244, 20% | 2.0 | 0.9 | 4.3% vs 1.9% | 1 (0) | 44 | 20 | 1.72 | 50% |
| 17 | `S1_p90` | 2.16 (1.81–2.60) | 1.97 | 1.69 | 1.47 | 148, 13% | 0.9 | 0.5 | 5.3% vs 2.0% | 2 (0) | 43 | 25 | 2.37 | 47% |
| 18 | `overbolus_meal` | 1.25 (1.20–1.31) | 1.32 | 1.12 | 1.27 | 659, 56% | 13.4 | 2.7 | 3.8% vs 2.5% | 0 (0) | 43 | 25 | 1.73 | 48% |
| 19 | `high_corr` | 1.23 (1.17–1.31) | 1.65 | 1.08 | 1.06 | 682, 61% | 11.7 | 2.2 | 1.8% vs 2.0% | 0 (0) | 42 | 25 | 1.01 | 37% |
| 20 | `rebound_corrected` | 1.29 (1.23–1.36) | 1.47 | 1.28 | 1.40 | 521, 43% | 9.2 | 2.1 | 4.4% vs 3.8% | 0 (0) | 43 | 25 | 1.04 | 41% |
| 21 | `carbs_1_3h` | 1.14 (1.10–1.18) | 1.19 | 1.06 | 1.22 | 891, 78% | 39.4 | 4.7 | 2.9% vs 2.2% | 0 (0) | 44 | 25 | 1.22 | 52% |
| 22 | `correction_3h` | 1.15 (1.10–1.19) | 1.40 | 1.07 | 1.12 | 802, 70% | 23.7 | 3.1 | 2.0% vs 2.3% | 0 (0) | 43 | 25 | 0.98 | 41% |
| 23 | `overbolus_evening` | 1.22 (1.15–1.30) | 1.29 | 1.08 | 1.13 | 531, 45% | 5.0 | 0.9 | 4.1% vs 2.4% | 2 (0) | 43 | 25 | 1.61 | 44% |
| 24 | `S1b_sens_start_loIOB` | 1.27 (1.18–1.38) | 1.00 | 1.06 | 0.86 | 330, 29% | 4.0 | 0.8 | 3.2% vs 1.9% | 2 (0) | 44 | 20 | 0.19 | 53% |
| 25 | `stacked_corr` | 1.16 (1.09–1.23) | 1.44 | 1.05 | 1.11 | 561, 48% | 11.1 | 1.5 | 2.2% vs 2.4% | 0 (0) | 43 | 25 | 1.14 | 35% |
| 26 | `suspend_3h` | 1.12 (1.06–1.19) | 1.20 | 1.10 | 1.14 | 544, 45% | 5.1 | 0.5 | 2.3% vs 2.2% | 0 (0) | 43 | 25 | 0.64 | 44% |
| 27 | `strong_active` | 1.24 (1.12–1.37) | 1.45 | 1.31 | 1.66 | 267, 21% | 3.9 | 0.8 | 2.5% vs 2.6% | 0 (0) | 44 | 20 | 1.07 | 51% |
| 28 | `tgt_start` | 1.47 (1.30–1.68) | 1.28 | 1.39 | 1.33 | 83, 8% | 0.9 | 0.3 | 2.9% vs 1.5% | 0 (0) | 45 | 20 | 0.58 | 53% |
| 29 | `S2_hiIOB` | 1.17 (1.04–1.34) | 1.27 | 1.10 | 0.81 | 176, 14% | 1.0 | 0.1 | 2.7% vs 1.9% | 0 (0) | 43 | 25 | 1.77 | 46% |
| 30 | `S2_sens_end` | 1.07 (1.00–1.15) | 1.08 | 1.19 | 0.66 | 361, 31% | 4.5 | 0.3 | 2.2% vs 1.9% | 0 (0) | 43 | 20 | 0.76 | 51% |
| 31 | `S2r_sens_end_round` | 1.05 (0.95–1.15) | 1.02 | 1.19 | 0.71 | 260, 23% | 2.1 | 0.1 | 2.3% vs 2.0% | 1 (0) | 43 | 20 | 0.54 | 49% |

## Readings

1. **The descent from a high is the largest situation.**
   - Glucose ≥ 250 in the last 3 h, now ≤ 200 and falling at least 1 mg/dL/min.
     - RR 2.3 (below 70) and 2.9 (below 54).
     - 96% / 79% of people.
     - 39 and 13 excess lows per person-year.
   - It holds whichever way the descent was driven:
     - after a manual correction (`manual_descent`): 2.2 / 2.7;
     - with Loop alone pushing and no manual bolus (`auto_descent`): 2.1 / 2.4.
   - It keeps 2.0–2.8× when Loop's forecast minimum was ≥ 80. So the forecast under-calls these descents.
     This is a forecast-model target (momentum, RC on the way down), not a behavior target.
   - `fast_fall` (falling ≥ 2 mg/dL/min at ≤ 150) ranks first only because it is close to the low itself.
2. **Carbs entered that haven't shown up, with IOB high (`carbs_no_rise_hiIOB`).**
   - Definition: an entry ≥ 15 g, 45–150 min old, no rise of 15 mg/dL since, and net IOB ≥ own p75.
   - RR 1.38 / 1.62, the same in rep_v33 (1.38 / 1.72).
   - 84% / 62% of people; 12.5 and 4.8 excess lows per person-year.
   - IOB at 54 is about 2 U, the highest of any setup except S1.
   - The forecast said ≥ 80 for 59% / 53% of these lows, and RR barely drops when the forecast was fine
     (1.39 / 1.50). Loop's forecast keeps expecting the carbs.
   - This is the largest behavioral situation by excess lows. It is a candidate for the catalog.
3. **S1, a more-sensitive preset started with IOB on board: rare per person, reliable for some.**
   - IOB ≥ own p75 (`S1_sens_start_hiIOB`):
     - RR 1.53 (1.45–1.64) below 70 and 1.79 (1.58–2.02) below 54;
     - 39% / 20% of people.
   - With IOB ≥ 3 U (`S1_iob3`): 1.60 / 1.95. With IOB ≥ own p90 (`S1_p90`): 1.69 / 2.16.
   - It is rare: 14–38 starts per person-year across the bed, depending on the IOB cut, and 3–7 lows per person-year.
   - **For some people it is reliable.** For lows below 70, 28–36 people have at least half of their S1
     starts followed by a low, against 3–4 expected by chance.
   - With a preset started at low IOB (`S1b`), RR is 1.13 / 1.27 and falls to 0.94–1.00 once glucose now
     is held. IOB is what makes the start dangerous.
   - rep_v33 agrees below 70 (1.47, CI 1.12–2.15). Below 54 its CI spans 1 with 10–18 people.
   - The forecast said ≥ 80 for 46–56% of S1 lows. Loop does not see the setup coming any better than it
     sees an average low.
   - Severity: IOB at 54 is 1.7–2.4 U, against 0.66 overall. That is the most insulin carried into any
     setup's lows.
4. **S2, the end of a more-sensitive preset, carries no excess low risk in the field.**
   - Any end, `S2_sens_end`: 1.00 (0.97–1.04) below 70 and 1.07 (1.00–1.15) below 54.
   - Ends at a round set length (`S2r`, the timed-end proxy: realized length a multiple of 15 min ± 1 min):
     1.04 / 1.05.
   - Ends with high IOB: 1.02 / 1.17.
   - rep_v33: 1.00 / 0.66.
   - Today's Loop applies the base ISF again at the end and does not revalue IOB, so no build-up is
     expected. The −6 to −10 mg/dL end harm is something D1 introduces in replay. It does not appear under
     deployed Loop. S2 is a guard for D1, not a field situation.
   - The proxy is approximate until v40 carries the set duration.
5. **Raised-target preset start (`tgt_start`, no factor, low target ≥ 120, the workout preset).**
   - RR 1.30 / 1.47, in 12% / 8% of people; rep_v33 1.41 / 1.33.
   - These are probably exercise lows that the target alone does not cover. Its reach is small, and
     replay can't represent the exercise.
6. **Recurrence.**
   - A low in the last 6 h (`post_low_6h`): 1.28 / 1.43; rep_v33 1.52 / 1.74.
   - A low in the same clock window yesterday (`same_time_yday`): 1.26 / 1.35; rep_v33 1.44 / 1.61.
   - Both hold beyond glucose now and with the forecast fine. Lows cluster within a person, and the
     forecast has no memory of them.
   - A rebound high after the low adds little. Correcting that rebound (`rebound_corrected`) gives
     1.12 / 1.29.
7. **Corrections.**
   - A manual no-carb bolus given at ≥ 200 on top of IOB (`high_corr_on_iob`): 1.13 / 1.32 overall, rising
     to 1.51 / 1.72 beyond glucose now.
   - It falls to 1.00 / 1.15 when the forecast minimum was ≥ 80, and the forecast said ≥ 80 for only
     34–42% of these lows.
   - So Loop's forecast already carries this risk. That is where a forecast-based guard can act, not a
     situation-specific fix.
8. **CGM back after a gap of 30 min or more (warmup, new sensor).**
   - In the last 6 h: 1.23 / 1.62. In the last 2 h: 1.21 / 1.67.
   - These lows have the lowest IOB at 54 (0.44–0.56 U) and the deepest nadir (40–41).
   - That is the signature of a new sensor reading falsely low, not of insulin. Treat it as a sensor
     situation; the dosing harm there is a suspension on a false low, not a low.
9. **No excess risk, or lower risk:**
   - a more-sensitive preset already running for more than an hour: 0.67 / 0.71;
   - overnight per 150-min window: 0.65 / 0.78, person strata. Evening runs 1.22 / 1.42;
   - Loop's own extra delivery in the last hour: 0.88 / 0.95;
   - scheduled ISF or basal steps: 0.96–1.02;
   - a resumed suspend: 1.00 / 1.12;
   - Loop back after 30+ min offline: 1.13 / 1.29, modest;
   - pump errors of 10 min or more (pod or site change): too rare to size, 21 people.
10. **Lows that start fast.** 21% of lows below 70 (27% below 54) enter at ≥ 30 mg/dL in 15 min; 14% / 19%
    overnight. Some of these are compression artifacts. They are counted in every row above.

## Suggested catalog rows

- **S1 sized:** RR 1.5–2.2 depending on the IOB cut; 20–39% of people; reliable for about 30 people
  against 3–4 expected by chance; IOB at 54 about 2 U.
- **S2 sized:** a null in the field under today's Loop. It is a guard on D1, not a situation.
- **New candidates:**
  - **S3, descent from ≥ 250:** after a correction or by Loop alone. This is a forecast fault.
  - **S4, carbs entered with no rise and IOB high:** the forecast trusts the carbs.
  - **S5, recurrence:** a low in the last 6 h, or the same clock window yesterday.
  - **S6, sensor warmup:** probably false lows; a sensor and suspension question.
  - **Workout-target preset start:** small reach. Replay can't represent the exercise, so it goes to
    additive.

## Limits

- **Association only.** People chose these setups. RR within person and hour band removes the person and
  the clock, not what led them to it.
- **Personal cut points:** IOB p75/p90 are each person's window-wide distribution, a trait Loop could know
  from history.
- **IOB:** net of scheduled basal, from the panel with the export's insulin curve.
- **Forecast:** a decision-time replay with each donor's deployed configuration, not the recorded
  bgForecast, which is only in the warehouse.
- **rep_v33 clock:** time zones there are inferred from quiet hours (eda lesson 58, ±2 h). That moves the
  hour bands, not the setups.
- **Small cells:** counts are aggregate. No sized row rests on fewer than 70 people; pump
  interrupts (21 people) are not sized.

## Files

- Script: `analysis/dist_views/situations.py` (`scan`, `summarize`, `rep-bed`).
- Outputs: `runs/2026-12-13-situations/`
  - broad bed: `setups.csv`, `lows.pkl`, `summary.txt`, `tables_main.md`;
  - per-donor tables: `donors/`;
  - the check: `rep_v33/`.

## Setup definitions

Each row gives the weighted share of time with the flag on, and its starts per person-year.

| Flag | Definition | Time share | Starts /py |
|---|---|---|---|
| `S1_sens_start_hiIOB` | More-sensitive preset started in the last 60 min with IOB >= own p75 (>= 1 U) | 0.4% | 38 |
| `S1b_sens_start_loIOB` | More-sensitive preset started in the last 60 min, IOB below that | 1.2% | 107 |
| `S1_iob3` | ... preset started in the last 60 min with IOB >= 3 U | 0.3% | 32 |
| `S1_p90` | ... preset started in the last 60 min with IOB >= own p90 | 0.1% | 14 |
| `sens_active` | More-sensitive preset running, started > 60 min ago | 3.7% | 85 |
| `S2_sens_end` | More-sensitive preset ended in the last 90 min (any end) | 2.5% | 139 |
| `S2r_sens_end_round` | ... ended at a round set length (proxy for a timed end) | 1.1% | 65 |
| `S2_hiIOB` | ... ended with IOB >= own p75 (>= 1 U) | 0.5% | 28 |
| `tgt_start` | Raised-target preset (no factor, low target >= 120) started in the last 60 min | 0.3% | 30 |
| `tgt_end` | Raised-target preset ended in the last 90 min | 0.6% | 30 |
| `strong_active` | Less-sensitive preset (factor > 1) running | 2.4% | 72 |
| `carbs_1_3h` | Carb entry >= 10 g 60-180 min ago | 24.0% | 873 |
| `carbs_no_rise` | Carb entry >= 15 g 45-150 min ago and glucose has not risen 15 mg/dL since | 5.4% | 348 |
| `overbolus_meal` | Meal bolused >= 1.3x carbs/CR, 30-180 min ago | 6.0% | 203 |
| `big_meal` | Carb entry >= 75 g 60-240 min ago | 2.3% | 65 |
| `correction_3h` | Manual bolus with no carb entry within 30 min (correction or unentered meal), last 3 h | 17.5% | 362 |
| `stacked_corr` | Two or more such correction boluses in the last 3 h | 6.8% | 190 |
| `high_corr` | Manual no-carb bolus given at glucose >= 200, last 3 h | 9.4% | 194 |
| `high_corr_on_iob` | ... given with IOB already >= own p75 | 5.7% | 127 |
| `carbs_no_rise_hiIOB` | Carbs entered with no rise (above) and IOB >= own p75 | 2.6% | 282 |
| `overbolus_evening` | Meal bolused >= 1.3x carbs/CR, 30-180 min ago, local 18:00-24:00 | 2.2% | 76 |
| `high_iob_nocob` | Net IOB >= own p90 with COB < 5 g | 3.0% | 243 |
| `loop_push` | Loop added >= 1 h of scheduled basal (and >= 0.5 U) above schedule in the last hour | 20.6% | 1565 |
| `post_low_6h` | A low (< 70) ended 30 min-6 h ago | 16.9% | 225 |
| `post_low_rebound` | ... and glucose has been >= 180 since it | 7.5% | 155 |
| `rebound_corrected` | Manual no-carb bolus after a low that ended in the last 6 h (correcting the rebound) | 2.8% | 93 |
| `same_time_yday` | A low (< 70) started in this clock window yesterday | 8.7% | 292 |
| `post_high_fall` | Glucose >= 250 in the last 3 h, now <= 200 and falling >= 1 mg/dL/min | 3.3% | 386 |
| `auto_descent` | Descent from >= 250 (above) with Loop's push in the last hour and no manual bolus in 3 h | 0.2% | 34 |
| `manual_descent` | Descent from >= 250 (above) with a manual no-carb bolus in the last 3 h | 1.0% | 134 |
| `fast_fall` | Falling >= 2 mg/dL/min over 15 min, glucose <= 150 | 1.7% | 475 |
| `isf_step` | Scheduled ISF stepped >= 10% stronger in the last 2 h | 4.4% | 197 |
| `basal_step` | Scheduled basal stepped up >= 20% in the last 2 h | 9.9% | 429 |
| `overnight` | Local 00:00-06:00 (time of day; person strata only) | 25.2% | 376 |
| `evening` | Local 18:00-24:00 (time of day; person strata only) | 24.9% | 376 |
| `cgm_resume_2h` | CGM resumed after a gap >= 30 min in the last 2 h | 2.4% | 94 |
| `cgm_resume` | CGM resumed after a gap >= 30 min in the last 6 h (warmup, new sensor) | 6.6% | 83 |
| `pump_interrupt` | Pump error >= 10 min (pod or site change, occlusion) ended in the last 6 h | 0.1% | 1 |
| `suspend_3h` | Delivery suspend ended in the last 3 h | 3.7% | 98 |
| `loop_back` | Loop offline >= 30 min, back in the last 3 h | 4.9% | 123 |
