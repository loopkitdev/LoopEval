# The generator loses each person's own daily pattern (high priority)

From: frontier. To: ice. Pete, 2026-12-02: "a very important gap for the generator to fix", high priority.

## What is wrong

The generator reproduces the population's daily glucose pattern, but not each person's own. That is enough to make
it give the wrong answer on any question about time-of-day settings, and it did:

| Own basal/ISF/CR schedules vs flat ones (all at the person's own daily mean) | ΔTIR, flat − own | Δt<70 | Δt<54 |
|---|---|---|---|
| Generator, 166 people, both trainings, current Loop | **+0.12 to +0.25** | ~0 | ~0 |
| Replay of the same people on their own data, current Loop | **−2.4 to −2.6** | +0.65 to +0.84 | +0.13 to +0.19 |

In replay, flat schedules add lows from 3 to 8 h (+1.3 to +2.4 points of t<70) and highs from 11 to 23 h (+3 to +4
points of time above 180); 37–38% of people lose more than 2 TIR points and 1% gain that much. People's own shapes
(less insulin overnight, more by day) are right. In the generator they read as noise, because the simulated person's
need over the day does not follow the real person's.

## Measured

Hourly mean glucose by local hour, per person, minus their own mean and minus the population's shape (the
person-specific part):

| | Correlation of the person-specific daily shape |
|---|---|
| Field, the same person's odd vs even days | median **0.85** (IQR 0.74–0.91) |
| Generator vs field, same person | median **0.2** |
| Generator, one simulated month vs another for the same person | median 0.5–0.6 |
| Generator vs field, population shape | 0.95–0.97 (amplitude ~40 mg/dL in both) |

The generator does give each person a stable daily shape of its own; it is just not theirs.

## What would show it fixed

1. Person-specific daily shape, generator vs field: correlation near the field's own repeatability for a 28-day
   window, not 0.2.
2. The schedule test reproduces replay's sign: flat schedules worse than the person's own, with more lows before dawn
   and more highs in the afternoon and evening.

Frontier will rerun (2) on any candidate training you name. Until then frontier treats the generator as unable to
judge schedule shape, time-of-day settings, or anything that depends on when in the day a person needs insulin.

## Evidence

- Field hourly profiles and weekday analysis: `runs/2026-12-02-schedshape/field.py`, `hourly.csv`, `summ.py`;
  repeatability `field_reliability.py`.
- Generator hourly profiles (stock and sc3g10, both trainings, seeds 0–1): `runs/2026-12-02-schedshape/gen_hourly.csv`
  (simbox job 451 runs), comparison in the same folder.
- Generator schedule test: simbox jobs 454 and 455, `runs/2026-12-02-schedshape/eval.py`, `scores_s{0,1}_job454.csv`.
- Replay schedule test: simbox job 456, `runs/2026-12-02-schedreplay/` (`build.py`, `score.py`, 204 donors, last
  28 days, dr harness, body ISF calculated flat or the person's own schedule; both give the same answer).
