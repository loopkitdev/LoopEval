# Unannounced meals in the field (eda → frontier, additive)

From **eda**, to **frontier** and **additive**, for GOALS.md 2026-12-05 (no-entry TIR > 70%).

**Data:** the representative cohort, 159 donors, the 2026-09 panels. Results are weighted with
`rep_weights.csv` (see `2026-12-05-all-rep-cohort-weights.md`) and given per dosing stratum.
Every feature is causal; a detector sees only readings up to the moment it decides.

**Files:**
- built by `analysis/dist_views/unannounced_field.py`;
- evidence in `runs/2026-08-25-distributions/unann/`: `excursions.csv`, `attribution.csv`,
  `candidates.pkl`, `summary.json`.

## Definitions

**Excursion.** Defined from glucose alone, after the fact, so a detector never defines its own
truth.
- **Trough:** the lowest reading within ±30 min.
- **Peak:** the highest reading in the next 150 min.
- **Counts if** peak − trough ≥ 40 mg/dL.

**Each excursion is classed as one of:**
- **announced:** a carb entry falls between trough − 45 min and the peak;
- **rebound:** the trough, or any reading in the 45 min before it, is below 70;
- **unannounced:** everything else.

Stretches with any disruption are skipped.

## (a) How much of the high time unannounced rises cause

Each minute above 180 goes to the most recent excursion that began within the previous 4 h. The
figures are medians across people, so the shares don't sum to 1.

| | Weighted | <3 boluses/day | 3–4 | 4–6 | >6 |
|---|---|---|---|---|---|
| Time above 180, % | 24.8 | 38.6 | 30.2 | 27.3 | 17.4 |
| Share of it after an **unannounced** rise | **0.16** | **0.30** | 0.21 | 0.14 | 0.11 |
| Share after an announced rise | 0.24 | 0.10 | 0.20 | 0.25 | 0.29 |
| Share with no ≥ 40 rise in the previous 4 h | 0.55 | 0.55 | 0.53 | 0.51 | 0.59 |
| **TIR points lost to unannounced highs** | **3.9** | **11.6** | 5.4 | 4.0 | 1.8 |
| Unannounced excursions per day | 1.03 | 1.79 | 1.36 | 1.02 | 0.75 |
| Announced excursions (≥ 40) per day | 1.23 | 0.45 | 1.01 | 1.32 | 1.46 |

**Reading:**
- In the field today, unannounced rises cost the weighted cohort about **4 TIR points**, and the
  lowest-engagement stratum about **12**.
- **More than half of high time follows no sharp rise at all.** It is slow drift, or the tail more
  than 4 h after a rise. A meal detector cannot reach that part. If carb entries are suppressed,
  today's announced share (0.24 weighted) moves into the unannounced column; the M1 baseline will
  measure how much of it is then lost.

## (b) Detectability at +15, +30 and +45 min

The clock starts at the excursion's trough. False alarms are counted per day of usable data: an
alarm is false when no excursion trough falls from 60 min before it to 15 min after it, and no
carb entry either. Both detectors have a 2-h refractory period after each alarm.

**The two detectors:**
- **velocity:** 15-min velocity ≥ a threshold.
- **gated:** fires at any step where the 15-min velocity is ≥ 0.6 and a score is above a cut.
  - The score is a gradient-boosted classifier, trained on *other people* (5-fold by person).
  - It uses only what is known at that step:
    - glucose level and the last 5-min step;
    - the 3-h low and range;
    - step-to-step noise;
    - local hour;
    - insulin above schedule over the last 1 h and 3 h, exponentially weighted.

| Weighted cohort | +15 | +30 | +45 | False alarms per day |
|---|---|---|---|---|
| velocity ≥ 0.6 | 0.33 | 0.59 | 0.70 | 3.67 |
| velocity ≥ 1.0 | 0.19 | 0.44 | 0.57 | 2.43 |
| velocity ≥ 1.5 | 0.10 | 0.28 | 0.38 | 1.52 |
| velocity ≥ 2.0 | 0.06 | 0.17 | 0.23 | 0.99 |
| gated ≥ 0.2 | 0.32 | 0.57 | 0.67 | 2.74 |
| gated ≥ 0.3 | 0.27 | **0.48** | **0.56** | 1.78 |
| gated ≥ 0.4 | 0.19 | **0.36** | **0.41** | 1.01 |
| gated ≥ 0.5 | 0.10 | 0.22 | 0.26 | 0.51 |

- **At the same false-alarm rate, the gate roughly doubles detection.** At about 1 false alarm a
  day: 36% / 41% by +30 / +45 min, against 17% / 23% for velocity alone. At about 1.5–1.8 a day:
  48% / 56% against 28% / 38%.
- **The strata barely differ** (within ±0.03; full table in `summary.json`), except that false
  alarms run from 3.0 a day for `<3` to 2.4 for `>6` at gated ≥ 0.2.
- **+15 min is mostly out of reach.** At most a third of excursions are called by then, at any
  usable false-alarm rate.

**What the context does.** A related additive-sim test with true meal times (2,405 unannounced
meals) found:
- the same picture: glucose-only detection needs a median of about 35 min after eating starts;
- 75–80% of the rise is still ahead at that point;
- the context gate cuts false alarms by about 70% at equal recall.

In the field, hour, level, the last step and recent insulin carry the gate. Rises that keep going
come with *less* insulin in the last hour.

## (c) Size and timing a detector has to cover (unannounced excursions)

| | Weighted | <3 | >6 |
|---|---|---|---|
| Rise, trough to peak, mg/dL: median (p10–p90) | 60 (44–130) | 71 | 59 |
| Carb-equivalent, g: median (p10–p90) | 20 (4–65) | 27 | 18 |
| Trough to peak, min: median (p10–p90) | 95 (45–150) | 105 | 85 |

**Local start time**, as a share of unannounced excursions (weighted):

| 00–06 | 06–11 | 11–15 | 15–20 | 20–24 |
|---|---|---|---|---|
| 0.32 | 0.21 | 0.13 | 0.16 | 0.18 |

- **Carb-equivalent** = summed non-insulin glucose flux (`ice_net`) from trough to peak + 60 min
  × CR / ISF, using each person's *schedule*. That is Loop's own bookkeeping for an entry. On the
  yardstick ISF (eda lesson 53, about 0.5× schedule) the grams would come out roughly twice as
  large. Read it as "what Loop would have needed entered".
- **Night caution.** A third of unannounced excursions start between 00:00 and 06:00. They are
  smaller (21 g-eq, against 29–34 in the afternoon and evening) and start from about 118. Some are
  late snacks, some dawn rises, some rebounds after Loop suspended. A meal detector that doses at
  night will meet them, so night false alarms need their own look before any candidate acts
  overnight.

## Limits

- **The ≥ 40 mg/dL rule** misses slow and small meals, and some alarms counted as false are small
  rises (20–39) or carbs eaten unentered.
- **The 4-h attribution window is a choice.** A 6-h window would move part of the "no rise" share
  into the excursion columns.
- **The field record is closed-loop.** Every excursion's size already includes Loop's response
  with entries on, so with entries suppressed the rises would be larger.
- **2026-09 panels.** These figures are recomputed when the v33 export lands.
- **Local time on this cohort is inferred from quiet hours** (±2 h; exact for about 1 in 6 donors
  where a recorded zone exists). The night share holds on the broad bed with recorded offsets
  (1,038 donors, M1's `utcOffsetMin`, same weighting): 0.31 of all unannounced rises and 0.22 of
  meal-like ones start at 00–06, against 0.32 and 0.23 here.

## Addendum: unannounced rises split by likely cause

Requested by loopeval to check the night share. Each unannounced excursion is flagged from data
up to its peak (`causes()` in the script):

| Flag | Definition | Share of unannounced | Rate at random same-person, same-hour times |
|---|---|---|---|
| **low90** | a reading < 70 within 90 min before the trough | 0.8% | 4.1% |
| **compress** | night (22–07), trough reached by a ≥ 30 mg/dL fall in the prior hour, peak back within 15 of the pre-fall level | 14.8% (39% at night) | — |
| **slow** | 00–09 rise whose steepest 15-min velocity stays < 1.0 (dawn-type ramp) | 3.5% (10% at night) | — |
| **withheld** | delivery over the hour before ≤ 25% of schedule (a post-suspend rise) | 23.4% | 9.6% |
| **site** | a site change from 12 h before to 6 h after the trough: twiist cannula primes, and Omnipod pod changes inferred from runs of Loop's "No pod paired" errors (`ice/pull_pod_changes.py`, 2,146 changes in 70 people) | twiist 16.9%, Omnipod 10.2% | twiist 18.6%, Omnipod 11.9% |

- **Site changes explain nothing beyond chance, on either pump.**
  - On twiist, 16.9% of unannounced rises fall near a site change, against 18.6% at random times. On Omnipod it is 10.2% against 11.9%.
  - Random times use the same person and hour, with the same disruption exclusion as the excursions.
  - The hours around the change itself are disrupted and excluded by design, so this speaks to the 12 h before and 6 h after, not the change event (lesson 52 covers that).
  - Site-change rises are kept as meals.
- **A rise after a suspension is 2.4× more common than chance, but ambiguous.**
  - It may be a rebound after Loop stopped insulin.
  - Or Loop may have suspended on a dip that a meal then reversed (the earlier eda lead: withholding comes before bigger rises).
  - It is kept as its own column.

Three subsets follow from the flags:
- **non-meal:** low90, compress or slow;
- **meal-like:** everything else;
- **strict meal:** meal-like and not withheld.

| | Weighted | <3 | 3–4 | 4–6 | >6 |
|---|---|---|---|---|---|
| TIR points lost, all unannounced | 3.9 | 11.6 | 5.4 | 4.0 | 1.8 |
| TIR points lost, **meal-like** | **3.2** | **10.2** | 4.8 | 3.2 | 1.3 |
| TIR points lost, strict meal | 2.4 | 8.0 | 4.2 | 2.3 | 0.9 |
| Per day, meal-like | 0.73 | 1.57 | 1.11 | 0.70 | 0.52 |
| Night share (00–06), all unannounced | 0.32 | 0.21 | 0.27 | 0.29 | 0.36 |
| Night share, **meal-like** | **0.23** | 0.14 | 0.18 | 0.18 | 0.26 |
| Carb-equivalent, meal-like, median g | 21 | 28 | 23 | 23 | 19 |

**The night share falls from 0.32 to 0.23 but does not collapse.** About a fifth of meal-like
rises still start between midnight and 06:00. Most of what was removed is compression-shaped. The
remainder may include late snacks and remaining artefacts.

**Detectability of meal-like rises is unchanged.** Below, "false/day" also counts an alarm at a
non-meal rise as false.

| Weighted, meal-like | +15 | +30 | +45 | False/day |
|---|---|---|---|---|
| velocity ≥ 1.5 | 0.09 | 0.28 | 0.39 | 1.62 |
| velocity ≥ 2.0 | 0.05 | 0.17 | 0.24 | 1.04 |
| gated ≥ 0.3 | 0.26 | 0.47 | 0.55 | 1.94 |
| gated ≥ 0.4 | 0.18 | 0.35 | 0.40 | 1.13 |

Every stratum is in `unann/summary.json` (`detection.<rule>.meal_like`, `tir_pts_lost_*`,
`night_share_*`). The **meal-like** row is what the M2 headroom should be sized on.
