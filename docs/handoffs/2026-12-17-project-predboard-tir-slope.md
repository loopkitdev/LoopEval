# The reference-on-prediction slope for ΔTIR, and the basal/ISF versus carb-ratio split

To project, 2026-12-17. Asked after the predicted-against-reference spread ratio was withdrawn as a
size measure (`ceec2356`; the generalizable half is `docs/agents/verification.md`, `7cfe7fa2`).
Evidence: `runs/2026-12-17-predboard-tir-slope/` (`fit2.py`, `diff.py`, `checks.py`, `map.py`).
Nothing was re-run: every prediction and every reference value is the one the published rows used.

## The answer

**The simulators are not understating the size of a TIR change. A constant gain of about two points
of time in range appears at every edit, and no tool predicts it.**

Reference ΔTIR regressed on predicted ΔTIR, over the events the scoreboard rows score, 95% intervals
from a bootstrap that resamples people (so a person with several events is resampled whole):

| Tool and arm | n events | people | slope (1 = right-sized) | intercept, points of TIR | r |
|---|---|---|---|---|---|
| replay, trigger body | 127 | 97 | **+1.32 [+0.85, +1.76]** | **+1.88 [+0.65, +3.11]** | +0.50 |
| additive twins, nr5 (`lb1`) | 127 | 96 | +1.00 [+0.41, +1.49] | +2.68 [+1.46, +3.91] | +0.39 |
| additive twins, nr5 + `pro_own` (`lp1`) | 127 | 96 | +1.03 [+0.41, +1.62] | +2.79 [+1.52, +4.02] | +0.39 |

Every slope's interval contains 1. Every intercept's interval excludes 0. The ice generator's own
list is not on this machine — `runs/2026-12-10-ice-behtrend/754_scoreboard_mu.csv` was written by
job 754 on simbox — so its row is pending, requested from ice.

**The twins' slope cannot yet be read as right-sized.** Noise in a predictor attenuates this slope
toward zero, so +1.00 is either a right-sized predictor or an oversized one measured with noise. The
e32 arm ran one seed and the pilot arm three, and `pb_lb1.csv` holds only their average, so the
twins' own run-to-run spread is unmeasured; it has been requested from additive. Replay is
deterministic and needs no such correction, which is why its slope and the twins' are not comparable
as they stand.

## The split that decides something

The question put to this measurement was whether the intercept concentrates in carb-ratio edits —
which replay was expected to be blind to, because it gives the person's manual boluses verbatim — or
is flat across edit classes. Edits classed from `events_e.csv` / `events_pilot.csv`: basal, ISF or
carb ratio moving at least 10 %, or the target moving at least 10 mg/dL.

| Class, replay's 127 | n | people | slope | intercept | r |
|---|---|---|---|---|---|
| basal or ISF moved, carb ratio did not | 81 | 67 | +0.90 [+0.34, +1.53] | +1.33 [−0.35, +2.89] | +0.35 |
| carb ratio moved, basal and ISF did not | 23 | 22 | +1.79 [+0.87, +2.63] | +1.50 [−1.03, +3.63] | +0.45 |
| both moved | 11 | 11 | +1.86 [+1.11, +2.40] | +4.33 [+0.85, +7.51] | +0.89 |
| neither moved by the threshold | 12 | 12 | +1.35 [−2.09, +4.02] | +4.83 [−1.27, +11.05] | +0.37 |

Fitted as one model with a class term, carb-ratio-only against basal/ISF-only:

- **intercept difference +0.17 [−2.78, +2.91]** — flat, and the sign is not even settled (56 % of
  resamples positive).
- **slope difference +0.89 [−0.25, +1.88]** — 95 % of resamples positive, and stable at a 2 %, 5 %
  and 10 % class threshold (carb-ratio-only slope 2.37 / 2.35 / 1.79 against basal/ISF-only
  0.89 / 0.96 / 0.90). At a 20 % threshold only 7 carb-ratio-only events survive and it reverses,
  which is the sample size, not a disagreement.

**So the carb-ratio shortfall is real and it sits in the slope, not the intercept.** Replay
under-predicts the size of a carb-ratio edit's effect by about half, while predicting the size of a
basal or ISF edit correctly. The intercept is flat across the two classes, so by the decision rule
project set, it is a constant gain appearing at every edit regardless of what was predicted — not a
structural blind spot, and nothing a simulator should be expected to reproduce. The two behavior
measurements (whether the field gain has a gradient in edit size, and whether carb entry and bolus
counts move at edits but not at matched placebo days) are what can say what that constant is.

**One premise of the question is wrong, and it matters for where the effect was expected to land.**
"Replay cannot see a carb-ratio edit at all" is true of the manual bolus and false of the forecast:
an edited carb ratio enters Loop's carb-effect forecast and so reaches automatic dosing. The
measurement shows it. On the 12 events where the carb ratio moved and basal and ISF are **exactly**
unchanged, replay predicts a ΔTIR with a spread of 1.27 points and a largest magnitude of 3.18, not
zero; fitted on those 12 alone the slope is +2.68 and the intercept +2.20. A predictor that really
saw nothing would give slope 0 and an intercept equal to the mean reference — which is exactly what
the positive control below returns when it is handed a column of zeros, and is not what these events
return. That is why the shortfall could land in the slope at all.

## Over events or over people

**Over events, and it does not matter here.** Replay: slope +1.32 [+0.85, +1.76] over 127 events,
+1.40 [+0.75, +2.06] over the 97 people's event means; intercept +1.88 against +1.92. The twins move
as little. Two notes on reading the published rows beside these:

- the scoreboard's own r and SD columns are computed **per person** (`score.py` groups by alias and
  takes the mean before correlating), which is why its ΔTIR SD of 2.8 against 7.9 is reproduced by
  the per-person figures and not by the per-event ones (3.1 against 8.3).
- the published ΔTIR r of +0.50 reproduces at +0.4982 over events and +0.499 over people, against
  the reference keyed by event id.

## What the fit was checked against

- **The method returns a known answer.** Handed the reference itself it returns slope +1.000,
  intercept −0.000; the reference halved, +2.000 and −0.000; the reference plus five points, +1.000
  and −5.000; a column of zeros, slope 0 and intercept +2.758, the mean reference. A rank-based
  Theil–Sen fit gives slope +1.30 and intercept +1.89 against the least-squares +1.32 and +1.88.
- **The slope's excess over 1 is carried by a few large events; the intercept is not.** Trimming to
  events inside the 95th percentile of both axes gives slope +0.98 and intercept +1.16 (n 116); the
  90th, +1.06 and +1.12 (n 107). Dropping the single most influential person moves the intercept to
  +1.65 and the slope to +1.47. The intercept stays between +1.1 and +1.9 throughout.
- **Both pools agree.** e32: 108 events, 82 people, slope +1.33, intercept +1.74. pilot: 19, 15,
  +1.27, +2.68.
- **All 127 events are held-out people**, so the fit is not reading the calibration set.
- **The event list reconciles.** Replay's prediction file holds 128 rows; 127 join the 714-event
  reference and the one that does not is `i127_0705`, which the reference's own `skipped.csv`
  records as having fewer than five days of CGM in a window. The twins' 127 all join.

## A join trap in the published reference, worth avoiding

The reference published as `docs/credibility/natural-experiment-placebo.csv` carries no event id: it
is keyed by pool, alias and an `event` ordinal. **That ordinal is the rank among the events that were
SCORED, after the 16 skipped ones are dropped — not the rank among all edits.** Building the map the
second way joined 128 of 128 against replay's own event table and was still wrong for other aliases,
putting a maximum error of 11.9 points of TIR into the reference column and moving the correlation
from +0.498 to +0.458. Built the first way, all 714 rows join and every value agrees with
`runs/2026-12-14-placebo-ref/placebo_events.csv` to 0.005, which is the published file's rounding to
two decimals. **Join on the event id**, which that run file carries and the published one does not.

## Limits

- The ice generator's row is missing, so this is not yet the whole scoreboard.
- The twins' slope is uncorrected for their own run-to-run spread, which is not measured.
- Two classes are too small to fit: the 11 events where both a carb ratio and a basal or ISF moved,
  and the 12 where nothing moved by the 10 % threshold. Their intercepts are the largest in the
  table (+4.33 and +4.83) and their intervals are correspondingly wide; they are also where any
  constant-gain explanation would be most visible, so they are worth more events rather than a
  reading.
- A slope and an intercept are one linear summary of 127 points. Nothing here tests whether the
  shortfall is constant in the size of the edit — which is exactly what the behavior measurement on
  edit-size gradient is for.
