# S1 on the additive twins: a walk with a 75% preset after a bolused lunch

*Additive, 2026-12-14, for project and frontier (algo for the last section).* This answers project's S1 request
(docs/situations.md). Evidence is in `runs/2026-12-13-additive-s1/` (jobs 772 and 773 on simbox): `s1score.py`, `s1summary.py`,
`773_summary.log`, `s1deliv.py`. The details are in additive L 832.

## Setup

- **People:** 168 twins, one per pilot donor, on the nr5 body with the exercise-faithful setting (L 565). Each twin gets its
  donor's deployed RC.
- **Scenario:** `--enable scenario_s1`, off by default.
  - Day 4 at 12:30, a lunch of U × CR grams, entered in Loop and bolused with exactly U units (U = 1, 2, 3, 4 or 6).
  - GAP minutes later (30, 60 or 90), a 45-min walk at 4 METs. The body's sensitivity rise comes from the exercise
    component (acute boost, delayed state, insulin-independent uptake).
  - At the same moment, a 75% needs preset for 2 h. The twin sends it to Loop at its start.
  - The twin's other plans in the window (meals, snacks, activity, its own presets) are cleared in every arm. Its rescue and
    low-prevention behavior stay on.
- **Controllers:** c1 = Loop-main (class 1, dose-time ISF); c2 = LoopAlgorithm package (class 2); d1 = class 1 with
  mid-absorption ISF switched on alone. Each runs with and without the preset. The no-preset arm is also run without the
  walk, on c1 only.
- **Pairing:** each comparison is the same twin, lunch size and gap. Arms are bit-identical in true glucose until the start
  (10,080 of 10,080 pairs).
- **Metrics:** the 3 h after the start, on CGM. IOB is Loop's own, at the last decision before the start, binned to about
  1, 2, 3 and ≥3.5 U.

## Results

**1. The walk, not the IOB level, makes the low.** Against the same lunch without the walk (c1, no preset):

| IOB at start | n | Δ nadir (mg/dL) | Δ t<70 (points) | Δ t<54 (points) |
|---|---|---|---|---|
| <0.5 U | 170 | −7.1 [−8.1, −6.0] | +3.05 [+2.03, +4.15] | +0.41 [+0.05, +0.68] |
| ~1 U | 426 | −9.2 [−10.1, −8.3] | +1.34 [+0.88, +1.80] | +0.21 [+0.10, +0.33] |
| ~2 U | 516 | −10.6 [−11.5, −9.8] | +1.45 [+0.99, +1.90] | +0.25 [+0.15, +0.36] |
| ~3 U | 451 | −12.2 [−13.6, −10.8] | +0.76 [+0.41, +1.14] | +0.04 [−0.06, +0.15] |
| ≥3.5 U | 957 | −16.3 [−18.0, −14.7] | +0.97 [+0.68, +1.23] | +0.20 [+0.11, +0.28] |

The walk takes more glucose off as IOB rises. Absolute lows are still worst at the smallest lunches, because here IOB comes
with carbs that cover it. The field's S1 is probably different: there, IOB at the start is more often insulin left over
after the carbs.

**2. The 75% preset recovers about a tenth of what the walk takes, under every controller.** Preset minus no preset:

| IOB | c1 nadir / t<70 / t<54 | c2 nadir / t<70 / t<54 | d1 nadir / t<70 / t<54 |
|---|---|---|---|
| ~1 U | +1.4 / −0.16 / −0.03 | +1.3 / −0.35 / −0.05 | +1.5 / −0.25 / 0.00 |
| ~2 U | +1.2 / −0.08 / −0.01 | +1.3 / −0.08 / −0.02 | +1.5 / −0.12 / −0.05 |
| ~3 U | +0.9 / −0.05 / −0.01 | +1.5 / −0.33 / −0.02 | +1.3 / −0.18 / −0.01 |
| ≥3.5 U | +1.0 / −0.04 / 0.00 | +1.1 / −0.10 / −0.03 | +1.2 / −0.14 / −0.01 |

The 90% intervals are about ±0.3 mg/dL on the nadir and ±0.1 points on t<70 (`773_summary.log`). No twin's t<54 rises with
the preset.

**Why the preset helps so little:** all Loop can do after the start is withhold insulin. Without the preset, Loop is already
at zero temp for about 40% of the next 2 h. The preset cuts what Loop delivers in those 2 h by 0.4–0.5 U (c1: 2.23 → 1.73 U
at a 1 U lunch, 2.60 → 2.07 U at 6 U). Under mid-absorption ISF the zero-temp share rises to 0.55–0.62, against 0.44 for
class 1, but the units withheld are about the same. The lunch bolus is already in the body, and no forecast can take it back.

**3. Revaluing IOB at the preset's ISF (d1 against c1) is a small gain:** nadir +0.4 to +0.9 mg/dL, with intervals excluding
0 at ≤2 U. t<54 is mixed: −0.11 at ~1 U, but +0.15 [+0.07, +0.23] at ~2 U and +0.08 at ~3 U. Class 2 against class 1 shows
no consistent difference. At IOB <0.5 U it is worse: t<54 +0.54 [+0.19, +0.82].

Frontier's premise note estimates that class 1 misses about 50 mg/dL of forecast drop at 3 U. On a body that really does
become more sensitive, that miss turns into at most ~1 mg/dL of nadir. Loop cannot withhold more than its basal.

## For frontier and project

- A fix that acts at the preset start, through the forecast or ISF, has little room on this body. The "more cautious ISF"
  rule can only act through the same channel as d1, so expect a d1-sized effect: about +1 mg/dL of nadir. I'll run it when
  algo provides a flag.
- The leverage is upstream (the lunch bolus while a walk is planned) or at the walk (carbs, or a preset started earlier).
  Both are behavior or advice, not the controller's forecast at the start. If frontier wants it, I can run "preset started
  at the lunch bolus" next: the same grid with the preset start moved to t0.
- Limits: one walk type (45 min, 4 METs); a pilot-donor population; absolute t<54 is soft on this body; the lunch carbs scale
  with the bolus. "IOB not covered by carbs" (a correction before the walk) is a different setup and is not run here.

## For algo and frontier: a future preset leaked into mid-absorption ISF

In job 772 the preset was written into the export's therapy timeline. In the class-2 and d1 arms, 54 of 10,080 twins dosed
differently up to 4.5 h **before** the preset started. Class 1 never did. So the mid-absorption-ISF path reads a therapy
override before the causal gate opens it. Job 773 sends the preset at its start, and the leak is gone.

Replay exports donors' presets the same way. I have not checked whether this inflates D1's measured benefit at preset starts
in E82/E83; it should be checked before that benefit is used as S1's premise.
