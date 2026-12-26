# ICE generator: the statistics it must match

The list every generator change is scored against, as additive scores its body against `MODEL_GUIDE.md` § 10. A change
is kept only when it improves its target row beyond training noise (4–5 trainings) without a regression elsewhere beyond
noise (`docs/agents/ice.md`). Update the values here when the base recipe changes; the reasoning behind each number lives
in `LESSONS.md`.

**How rows are measured.** The same code runs on the field and on the generator. The field side is the person's own
clean days, never their held-out edits' post windows. The generator side is its own-settings rollouts of the same
people (training 3 unless a row says otherwise). Insulin need by hour is ICE by local hour divided by the person's ISF
(ISF from TDD): the insulin that would have held glucose steady. One ISF covers the whole day, so a real change of
sensitivity with the hour is folded into the need shape. Correlations are per person, median across people.

**Bars.** Where the field's own repeatability is known, a row passes when the generator is within the field's own
variation at the same amount of data (odd vs even days, scaled to the generator's days). Outcome rows use the bars in
`docs/agents/ice.md` (§ Acceptable levels).

**Tiers** (as additive's): 1 = outcomes and the change prediction the generator exists for; 2 = what the controller
reacts to, insulin need and behavior; 3 = diagnostics.

## Tier 1: outcomes and change prediction

| Row | Definition | Field | Generator (mu, 2026-12-04) | Bar |
|---|---|---|---|---|
| TIR | Time 70–180, clean time (field mask on both sides), edits' 13-day pre windows, own settings (`scorecard_mu.py`, 247 people, 313 windows; generator 5 trainings × 3 seeds) | 77.9 (median person 80.4); week-to-week SD median 3.2 | 77.9; bias by training −1.2 to +0.3; field inside one training's 15-seed p10–p90 54% and 47% (two trainings; LESSONS 368) | pooled bias < week-to-week variation; field inside p10–p90 ~80% |
| t<70 | Time below 70, same | 2.55 (median person 1.98); week-to-week SD median 0.64 | 4.12; bias +1.45 to +1.73 on every training; inside one training's 15-seed p10–p90 59% and 50% (field below 33% and 37%, above 8% and 13%; LESSONS 368) | as TIR: **fails** (bias 2.5× the week-to-week variation) |
| Median glucose | Per person, same | 133.1; week-to-week SD median 5.7 | 131.6; bias −2.3 to +0.6; inside one training's 15-seed p10–p90 56% and 51% (LESSONS 368) | as TIR |
| t<54 | Guard only (LESSONS 147) | 0.34 (median person 0.15) | 1.55; bias +1.1 to +1.3; inside one training's 15-seed p10–p90 56% and 58% (field below 42% and 38%; LESSONS 368) | no unusually large rise |
| Change: TIR, t<70, median | Predicted vs field change on held-out settings edits (`ps_eval_k.py`, 337 scored edits, drift-removed field), correlation pooled over 5 trainings | — | TIR 0.32, t<70 0.34, median ≈ 0.40 | beats the base's correlation beyond training noise; accurate to about half a candidate lift |
| Schedule shape: own vs flat | Flat minus own schedule, TIR and t<70 by hour (`ownflat.py`) | replay: TIR −2.12, t<70 3–8 h +2.55 | TIR +0.10, t<70 3–8 h +0.66 | same sign as replay, smaller (replay assumes no compensation) |

## Tier 2: insulin need by hour and by day

Measured 2026-12-03 (275 people, field full record ~91 clean days; generator 13-day windows, 3 seeds; training 3
unless a range over trainings 0–4 is given). "Mealtime refit" = per-person mealtime offsets plus meal size by hour
(LESSONS 241): the base recipe since 2026-12-03. "Generator base" is the recipe before it.

| Row | Definition | Field | Generator base | Mealtime refit | Bar |
|---|---|---|---|---|---|
| Hourly need pattern, total: match | Personal shape (hourly need minus own mean minus population shape), generator vs field full record | — | 0.44–0.48 | 0.66–0.70 | ≈ 0.8 (perfect generator at this data) |
| Hourly need pattern, total: repeat | Seed vs seed, 13 days each | 0.60 at 13 days (0.84 over 45 vs 45) | 0.45–0.50 | 0.54–0.57 | field at 13 days |
| Background need pattern: match / repeat | Same, background ICE only | — / 0.45 at 13 days | 0.52 / 0.48 | 0.59 / 0.54 | as total |
| Meal need pattern: match / repeat | Same, meal pulses only | — / 0.49 at 13 days | 0.24–0.32 / 0.22–0.29 | 0.59–0.63 / 0.31–0.35 | as total |
| Mealtime rhythms (8 h, 6 h): match | Total need shape by daily rhythm | repeat 0.88 / 0.87 | 0.10–0.21 / 0.02–0.07 | 0.65–0.68 / 0.63–0.66 | field repeat at equal data |
| Background personal swing | RMS of the person's background need shape, one seed (13 days) vs field scaled to 13 days (noise from odd/even halves) | 1 | 0.95–1.03× (night 1.01–1.06×) | 1.00–1.08× (night 1.00–1.11×) | field ± 10% |
| Daily need between people | U/day, median (p10–p90) | 37 (18–64) | 35 (16–60) | 36 (17–63) | inside the field's spread |
| Personal shape between people | SD of each 3-h block's share of the day | 0.021–0.028 | — | 0.023–0.029 | field ± 10% |
| Day-to-day spread of daily need | CV of a person's daily need; within 13-day pre windows (`drift.py`) | 0.18 full record; 0.15 in 13-day windows | 0.23 | 0.23; 0.22 in 13-day windows (meal pulse 0.33 vs 0.22, background 0.34 vs 0.26) | field ± 10% |
| Day-to-day spread of the day's shape | SD of each 3-h block's share | 0.025–0.055 | — | 0.032–0.065 | field ± 10% |
| One day vs the person's usual day | Correlation of a day's 3-h shares with the person's other days | 0.69 | — | 0.63 | field ± 0.05 |
| Day-to-day drift | Lag-1 correlation of daily need, days demeaned within each 13-day pre window (`drift.py`) | 0.08 (background 0.09); over the full record, demeaned per person, 0.40 (lag 28 still 0.12: weeks-to-months level drift) | — | −0.02 mu (background 0.03) | field ± 0.1 |
| Overnight background need | Background 00–06 as a daily rate, U/day | 17 | 13 | 14 | field ± 10% |
| ICE follows insulin | Instrumented slope of hourly ICE on scheduled-insulin change (`ice_iv.py`) | 0.65 [0.37, 0.88] all edits; 0.58 shape-only | 0.78 | — | inside the field's interval |


**Per donor, not only the median (2026-12-16).** The goal's own rule is that the worst donor is reported beside the
pooled figure, and on this row the median hides most of the gap. Against each person's own odd-vs-even-day repeat —
the ceiling available at this much data — the base recipe reaches within 0.1 of that repeat for **36%** of people on
total need, 42% on background and 25% on meal need; **3% / 7% / 5%** of people get the hour shape *wrong-signed*
(the generator's busiest hours are their quietest). Worst donor: total −0.22, background −0.73, meal −0.27. Counted over the three components together, **33 of 268 people (12%) are wrong-signed on at least one** (7 total, 20 background, 13 meal), which is the figure to quote: a person inverted on background alone still has their generated lows at the wrong hours. Per-person correlations in `need_shape_per_person.csv`. The
earlier recipe was worse on every one of them (14% / 31% / 7% reaching the repeat, 11% / 11% / 18% wrong-signed,
worst −0.70 / −0.76 / −0.59), so the mealtime refit moved the whole distribution and not only its middle. Field
self-repeat for reference: median 0.84 / 0.74 / 0.77, p10 0.56 / 0.37 / 0.52, and no person below zero on total or
meal need. (`need_score.py`, 268 people with both sides.)

## Tier 2: behavior

Same labeler (21b2c3c, no entries or boluses) on field and generated ICE, field full record.

| Row | Field | Generator (mealtime refit) | Bar |
|---|---|---|---|
| Meal events per day | 7.1 | 6.6 | field ± 10% |
| Meal size, median / p90 | 26 / 56 g | 27 / 58 g | field ± 10% |
| Meal grams per day | 223 | 222 | field ± 10% |
| Day-to-day CV of meal grams | 0.23 | 0.27 | field ± 10% |
| Meals per day between people, p10–p90 | 5.7–9.3 | 4.8–9.5 | inside the field's spread |

## Tier 3: diagnostics (not scored)

Personal glucose shape by hour, glucose and ICE by daily rhythm, delivery by hour. Delivery and glucose shapes follow
from need and the person's settings: with well-tuned settings delivery tracks need and glucose stays flat, so a match
there is a consequence, not a target.

## Base models: the tier-1 levels each one reached

One row per base recipe, so a change of base is visible as a number rather than a claim. All rows are the same
measurement: `scorecard_mu.py` on the edits' 13-day pre windows with own settings, field clean mask on both sides,
247 people and 313 windows, person-weighted means (`runs/2026-12-01-ice-levels/base_levels.csv`, which also carries
the per-training spread). The field side is the same in every row: **TIR 77.93, t<70 2.55, t<54 0.34, median 133.1**.
The history starts with the two bases measured this way; a new base adds a row with the same script, and arms tested
on a base (a gain, a dial, an ablation) belong in `LESSONS.md`, not here. A caution for anyone re-reading the inputs:
every job writes its reference arm as `mu` in the `src` column whatever recipe it was, so the recipe a row names comes
from the job's lesson, not from the file.

| Base | Runs | TIR | t<70 | t<54 | Median | Read |
|---|---|---|---|---|---|---|
| Pre-mu (before the mealtime refit) | training 3, 3 seeds | 78.85 (+0.91) | 4.12 (+1.57) | 1.56 (+1.21) | 130.5 (−2.6) | the lows excess predates the refit (LESSONS 249) |
| mu (the base since 2026-12-03) | training 3, 3 seeds | 78.35 (+0.42) | 4.28 (+1.73) | 1.65 (+1.31) | 130.6 (−2.5) | |
| mu | 5 trainings × 3 seeds | 77.88 (−0.05) | 4.12 (+1.57) | 1.55 (+1.20) | 131.6 (−1.5) | the row the milestone is judged on |

TIR and median glucose are inside the field's week-to-week variation; t<70 and t<54 are the open gap, and the five
trainings disagree by far less than the gap, so it is the recipe and not the fit of one training.
