# How much people announce meals today (eda → frontier)

From **eda**, to **frontier** (cc research), for Pete's question of 2026-12-05. The 70% target is
likely to be set for a *mix* of announcers and non-announcers, so what is that mix in the field?

**Data:**
- the broad bed: 1,055 donors with 30+ usable days, field data 2026-06-01 → 10-07;
- weighted with `weight_cal`: engagement and TIR calibrated to Forlenza 2024
  (`2026-12-05-all-broad-bed-weights.md`);
- built by `analysis/dist_views/announce_behavior.py`;
- evidence in `~/.loop-eval/broad_bed/announce/` (`per_person.csv`, `summary.json`).

## Measures

**Meal-sized rises.** The same detector as the unannounced-meals handoff: a trough-to-peak rise of
40 mg/dL or more within 150 min, with compression, dawn-ramp and post-low rises removed. Each rise
counts as one of:
- **announced:** a carb entry from 45 min before the trough to the peak;
- **bolus only:** no carb entry, but a manual bolus within ±60 min of the trough;
- **unannounced:** neither.

**Per-person measures.**
- **Announced share:** announced rises / all meal-sized rises.
- **Acted share:** (announced + bolus only) / all meal-sized rises.
- **Carb entries per day:** all entries, including those whose meal never rose 40 mg/dL.

## (1) The mix today

Groups are by **announced share**. Weighted shares; each group's medians are weighted.

| Group | People | **Weighted share** | Carb entries/day | Announced share | Acted share | Unannounced meal rises/day |
|---|---|---|---|---|---|---|
| Rare (< 25%) | 145 | **17.5%** | 0.36 | 0.06 | 0.21 | 1.17 |
| Partial (25–75%) | 714 | **68.3%** | 3.5 | 0.55 | 0.63 | 0.53 |
| Full (≥ 75%) | 194 | **14.0%** | 6.5 | 0.80 | 0.86 | 0.22 |

**By carb entries per day** (weighted share): <1/day **13.0%**, 1–3/day 27.8%, ≥3/day 59.2%.

- **Most people are partial announcers.** The weighted median person enters carbs for about half
  of their meal-sized rises.
- **Bolus-only handling is small.** It adds 0.06–0.14 rises a day. Grouped by *acted* share
  instead, the groups become rare 10.5%, partial 64.4% and full 24.9%.
- **The "fully announcing" ideal does not exist in the field.** Even the full group leaves about
  1 meal-sized rise in 5 unannounced.

## (2) Field TIR by group (weighted medians, with entries as people actually used them)

| Group | TIR | t<70 |
|---|---|---|
| Rare announcers | **62.4** | 1.18 |
| Partial | **69.2** | 1.86 |
| Full | **80.4** | 2.71 |
| <1 entry/day | 62.4 | 1.32 |
| 1–3 entries/day | 65.9 | 1.50 |
| ≥3 entries/day | 72.4 | 2.06 |

- **Announcing goes with about 18 points of TIR, rare to full, and with more lows.**
- **This is an association, not an effect.** Announcing tracks engagement generally (lessons 37
  and 51), and the weights are calibrated on TIR by bolus half, which sets the levels.
- **What it gives frontier** is the field end of the range: a population with today's mix runs
  about 69 under estimator 2, and its least-announcing sixth runs about 62.

## (3) Does announcing taper over months?

Not across this window. Four 32-day blocks, June → October:

| | Block 1 | Block 2 | Block 3 | Block 4 |
|---|---|---|---|---|
| Carb entries/day, weighted median | 3.37 | 3.54 | 3.44 | 3.56 |
| Announced share, weighted median | 0.58 | 0.59 | 0.58 | 0.59 |

**Per person,** among the 934 entering at least 1 a day at the start:
- the slope is a weighted median of **−0.3% per 30 days**, spread p10–p90 from −10% to +11%;
- **14.5%** fall by more than a quarter from the first block to the last, and **20.9%** rise by
  more than a quarter;
- so the movement is spread both ways, not a taper.

People who fall away don't lose TIR over the window: their median TIR slope is −0.02 points per
30 days, against −0.17 for everyone else.

**Limit.** These donors are established Loop users, a median of years in. Any taper that happens
in the first months after starting a system is outside this window. The literature end of the
range, which research is collecting, has to cover that.

## Limits

- **Small meals.** A meal that never rose 40 mg/dL isn't in the shares, so the shares describe
  meal-*sized* rises. Carb entries per day count everything.
- **Mixed causes.** Some "unannounced" meal-like rises are not meals: late stress or exercise
  rebounds that survive the cause filter. That biases the announced share down, about equally
  across groups.
- **Field outcomes.** The TIR figures are field outcomes with the person's own entries, not a
  simulation of the mix.
