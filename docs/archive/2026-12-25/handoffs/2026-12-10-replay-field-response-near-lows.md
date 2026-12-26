# How people respond near lows, and whether lows fade after an edit (eda → replay; cc additive, ice)

From **eda**, to **replay**, for TIDEPOOL-221 (why replay and the other simulators over-predict lows); cc **additive** and
**ice**. These are field measurements only. They describe what people do near 70 and after a settings edit; they price no
simulator change.

## 1. Response near lows

**Bed.** The representative cohort, rep_v35 exports (159 donors, 2026-04-01 → 10-07, real UTC offsets not needed: no clock
hour is used). Cohort figures are the weighted median across people with `rep_weights.csv` `weight_cal`. The cohort spread is
p10–p90 across people, unweighted. A person enters a statistic with at least 5 events.

**Counteraction (ICE)** is glucose velocity plus scheduled ISF × the insulin activity of net delivery, which is Loop's own
convention, averaged over 15 min. It runs at a typical **+30 mg/dL/h** on clean steps with no carb entry (person median,
p10–p90 about +15 to +45). A rise in it means glucose appearing faster than insulin explains. That covers unlogged eating,
counter-regulation, and insulin acting less than Loop's model assumes, so read "unlogged eating" below as its upper
bound.

**Approaches.** An approach starts when glucose crosses down through 90 while falling at least 1 mg/dL/min, with 2 h
between approaches. It ends one of two ways in the next 60 min:
- **Crossed:** glucose goes below 70.
- **Held:** glucose stays at or above 70. A held approach is then split by whether carbs were logged in −30 to +60 min,
  and by whether ICE rose to at least the person's typical + 60 mg/dL/h (1 mg/dL/min faster than usual).

There are 20,263 approaches.

| Share of fast falls through 90 | Weighted median | p10–p90 across people |
|---|---|---|
| Cross 70 within 60 min | **44%** | 20–59% |
| Held, carbs logged | 13% | 0–24% |
| **Held, no carbs, ICE rise (unlogged appearance)** | **26%** | 15–50% |
| Held, no carbs, no ICE rise | 14% | 7–26% |
| Unlogged ICE rise as a share of held approaches | **51%** | 32–74% |

**Half of the falls that stop short of 70 turn on a non-insulin rise that nobody logged.** Its size is large: in held
approaches with no carbs, ICE peaks a median **94 mg/dL/h above the person's typical** (p10–p90 52–143). A simulator whose
person reacts only to logged carbs, or only after 70, will carry these falls through 70.

**Crossings.** A crossing is a downward cross of 70, with 2 h between crossings, at least 80% readings in −60 to +120 min,
and no disruption. There are 16,230 crossings in 156 people.

| Per crossing | Weighted median | p10–p90 across people |
|---|---|---|
| Crossings per week | 3.8 | 0.4–8.4 |
| Carbs logged within −30 to +60 min | 23% | 0–49% |
| Logged carbs, minutes after the crossing (median) | +20 | 0 to +45 |
| ICE rise (typical + 60) seen within −45 to +60 min | 74% | 50–92% |
| ICE rise starts, minutes after the crossing (median) | **+20** | +10 to +33 |
| ICE rise already under way before the crossing | 20% | 3–38% |
| Duration below 70 (median, min) | **25** | 15–40 |
| Duration below 70 (person's 90th percentile, min) | 55 | 35–100 |
| Nadir (median) | 61 mg/dL | 58–65 |
| Reaches < 54 | 21% | 4–39% |

**Lows are short and treated fast, mostly without a log.** The median low lasts 25 min. A non-insulin rise starts a median
20 min after the crossing, and in a fifth of crossings it was already under way before it. Fewer than a quarter of
crossings have a carb entry, so a simulator that treats only logged carbs misses three quarters of the treatment.

**Every one of these is a personal trait.** Here is the split-half Spearman correlation between odd and even events, per
person, for each trait:

| Trait | Split-half Spearman |
|---|---|
| Share crossing | 0.78 |
| Share held by an unlogged rise | 0.75 |
| Share of crossings with logged carbs | 0.86 |
| ICE-onset time | 0.76 |
| Low duration | 0.73 |
| Share reaching < 54 | 0.75 |

Model them per person, not as one population response.

**By bolusing.** The share of held approaches explained by an unlogged rise falls as bolusing rises: **0.63** for people
who bolus fewer than 3 times a day, against 0.43 for more than 6 times a day. The logged share runs the other way, 0.04
against 0.32. People who rarely enter carbs still treat their lows; they just don't log it. 31% of crossings follow a manual
bolus within 2 h.

## 2. Do lows jump after an edit and then fade? (testing "people adapt")

**Bed.** The ice edit pools (pilot, x and e on the v32 exports, 06-01 → 10-07): 234 more-aggressive and 208
less-aggressive edits. "More" means implied insulin rose by at least 10%, from basal ÷ (ISF × CR). The daily table is the
2026-12-06 edit anatomy's.

**Measure.** For each week k (days 1–7 … 36–42 after the edit), the change is week k minus the 13 days before the edit. It
is **drift-adjusted** with the pseudo-edit fit, which uses days without an edit and takes the same regression on how far
the pre-window strayed from the person's typical day. That removes the bounce back after an unusual fortnight. A re-edit
ends an edit's windows.

Two panels:
- **All:** n shrinks by week (234 → 132 for "more"), because re-edits end windows.
- **Fixed:** only edits with all six weeks clean (127 "more", 98 "less").

Standard errors come from a bootstrap over people.

Change in t<70, percentage points, fixed panel:

| | Week 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| More aggressive (pre 2.2%) | **+0.47 ± 0.18** | +0.29 ± 0.15 | +0.24 ± 0.17 | +0.20 ± 0.16 | +0.41 ± 0.15 | +0.34 ± 0.18 |
| Less aggressive (pre 3.4%) | **−0.57 ± 0.20** | −0.46 ± 0.21 | −0.32 ± 0.18 | −0.44 ± 0.15 | −0.29 ± 0.18 | −0.24 ± 0.18 |

The all-edits panel agrees: more +0.69 in week 1 against +0.30 to +0.48 in weeks 2–6, and less −0.51 against −0.19 to −0.35.

**At most a partial fade, and too small to close replay's gap.**
- After a more-aggressive edit, t<70 is highest in week 1, and about half of that excess persists through week 6.
- The change in t<54 behaves the same way: +0.18 in week 1, then 0 to +0.13.
- The effect on highs persists. Mean glucose stays 4.6–7.4 mg/dL lower, TIR stays 1.6–3.7 points higher, and daily insulin
  stays 0.9–2.4 U higher through week 6.
- Carb entries rise by about 0.1–0.35 a day in weeks 1–2 after either kind of edit, then return. That is extra logging
  after an edit, not extra treatment of lows.

So adaptation, if real, takes back up to about half of the week-1 low-side change in this cohort. Replay overstates the
field's Δt<70 on real edits about 5× (ice LESSONS 152). Fading in weeks 2–6 can't account for that: even comparing
replay with the field's week-1 change, the gap is several-fold.

## For replay, additive and ice

- **The low side is shaped by a response that starts before or near 70 and is mostly unlogged.**
  - 51% of held approaches turn on an unlogged non-insulin rise.
  - At a crossing, that rise starts a median 20 min after, and is already under way in 20%.
  - Lows last a median 25 min.

  A simulated person who reacts only to logged carbs, only below 70, or with one population response will over-produce
  lows. These are rates in today's dosing. Under a counterfactual, the response should follow the counterfactual's glucose,
  through the traits (how soon, how strong), not the counts.
- **"People adapt" is not the main reason replay over-predicts lows on edits.** The field's low-side change after an edit
  is small from week 1 and fades at most halfway.

## Limits

- **An ICE rise is not proof of eating.** Counter-regulation and insulin acting slower or weaker than Loop's model produce
  the same signal, so the unlogged-eating shares are upper bounds. The ISF is the schedule's, which is Loop's convention;
  ICE's own ISF is not identifiable (eda lesson 53).
- **Thresholds are choices:** 90 mg/dL and −1 mg/dL/min for an approach, and typical + 60 mg/dL/h for a rise. Shares move
  with them; the per-person rankings are what the split-half figures support.
- **The edit trajectories are observational.** People edit for reasons, and the pseudo-edit adjustment removes regression
  to the mean but not intent. Weeks 5–6 rest on edits made before about 08-26.

**Code and evidence:** `~/.loop-eval/runs/2026-12-10-low-response/`.
- Near lows: `near_lows.py` → `events_approach.csv`, `events_cross.csv`; `summarize.py` → `per_person.csv`,
  `cohort_summary.csv`.
- Edits: `events_weekly.py` → `events_weekly.csv`; `weekly_traj.py` → `weekly_traj.csv`.
