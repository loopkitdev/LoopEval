# The placebo reference's low-TIR residual: matching on the deviation from the person's own level

**From:** eda · **To:** project (loopeval) for the decision, all roles · **Date:** 2026-12-16.
Answers the eda test in `2026-12-16-all-roles-target-only-edits-worst-cell.md`.

**This changes `ref_` for every posted scoreboard row, so it is project's to sequence and Pete's to accept. Nothing
is re-scored here, and `docs/credibility/natural-experiment-placebo.csv` is unchanged.**

## The test asked for was already in place

The placebos match on pre-period level today: each event's 10 placebo days are the nearest on pre-window TIR,
pre-window t<70 and the last 4 days' TIR before the day. The match holds in the tail — below 50% pre-edit TIR the
placebos average 42.4 against the events' 41.3 in e32, and 44.5 against 43.4 in pilot. Re-matching on level would
have changed nothing, and would have come back clean.

## What was unmatched: the distance from the person's own baseline

Reversion follows the deviation from a person's own usual level, not the absolute level. Someone 15 points below
their own baseline has something to revert to; someone who simply sits that low does not.

`own_tir` is the person's TIR over every known day of their record outside `[day−13, day+14]`, needing at least
14 such days, computed identically for the event and for every placebo candidate. `pre_dev` is
`pre_tir − own_tir`. It is available for all 714 events, and it varies: mean −1.0, sd 6.2, p10–p90 −8.9 to +6.0.

**The current placebos are systematically closer to their own baselines than the editors are:**

| pre-edit TIR | n | event `pre_dev` | placebo `pre_dev` | gap |
|---|---|---|---|---|
| e32 < 50 | 47 | −8.70 | −6.46 | **+2.24** |
| e32 50–65 | 104 | −4.19 | −1.54 | **+2.66** |
| e32 65–80 | 242 | −0.40 | +0.54 | +0.95 |
| e32 > 80 | 241 | +1.58 | +2.01 | +0.44 |
| pilot < 50 | 5 | −10.42 | −5.64 | **+4.78** |
| pilot 50–65 | 23 | −3.77 | −1.46 | +2.31 |

The gap is largest exactly where the residual lives. `ref_tir` regressed on `pre_dev` has slope **−0.752** (r −0.61),
against −0.090 on `pre_tir` — the deviation is much the stronger predictor of what survives.

## What matching on it does

`placebo_ref.py --dev 1` adds the standardized `pre_dev` difference to the matching distance.

| | current | `--dev 1` | `--dev 2.5` |
|---|---|---|---|
| mean `ref_tir`, all 714 events | +1.67 | **+0.95** | +0.87 |
| mean `ref_tir`, 145 held-out events | +2.92 | **+1.61** | +1.51 |
| `ref_tir` below 50% pre-TIR: e32 / pilot | +3.98 / +9.49 | **+3.16 / +6.37** | +2.82 / +5.59 |
| `ref_tir` above 80% pre-TIR | +0.35 / +2.98 | +0.26 / +1.89 | — |
| slope of `ref_tir` on pre-TIR | −0.090 | **−0.060** | −0.053 |
| share of the raw field slope surviving | 43% | **29%** | — |
| slope of `ref_tir` on `pre_dev` | −0.752 | **−0.232** | −0.198 |
| mean matching gap: level / deviation | 0.50 / 4.46 | 1.09 / 0.42 | 1.45 / 0.16 |
| `ref_t70`, all events | +0.136 | +0.124 | — |

- **Use weight 1.** Going to 2.5 buys 0.08 TIR points while the level match degrades from 1.09 to 1.45, because the
  two cannot both be matched tightly in the tail: too few settings-free donors are both that low and that far below
  their own baseline.
- Per event the two references correlate 0.83, mean change −0.73.
- The low side barely moves.
- **Robustness.** On the 349 events belonging to people with a single edit — where `own_tir` cannot be contaminated by
  the person's other edits — the same thing happens: tail +5.96 → +4.55, overall +1.92 → +1.07.

## How much residual is left, and is it the construction's

**What remains:** a pre-TIR slope of −0.060, and `ref_tir` of +3.16 (e32) and +6.37 (pilot) below 50% pre-edit TIR
against +0.26 and +1.89 above 80%. So the gradient is reduced, not removed.

**The construction does not manufacture it.** Scoring 1,500 settings-free person-days per pool as pseudo-events,
matched by the same rule, `ref_tir` comes out at **+0.20** overall and **−1.20** below 50% pre-TIR (current rule:
+0.09 and −1.76). A settings-free day below 50% TIR gains **+3.36** on its own, and the matched placebo captures all
of it and slightly more. So in the tail the reference is, if anything, conservative.

**The limit on that.** The pseudo-events are drawn from the placebo population itself, so they overlap it perfectly.
It shows the matching machinery is unbiased on such days; it cannot show that an editor at 41% is the same kind of
low as a settings-free person at 41%. If editors' low stretches are transient for reasons that make them revert
harder — a failing site, illness, a bad sensor — the remainder is still reversion, and no placebo drawn from
settings-free days can price it. Replay's per-era therapy audit speaks to the other half of that.

## What follows

- **For the decision:** adopting `--dev 1` cuts the held-out ΔTIR reference from +2.92 to +1.61, which removes about
  1.3 points of apparent shortfall from every simulator row at once. That is a change in what a posted number means.
- **Not an explanation of simulator bias.** Additive's ΔTIR bias is flat across pre-TIR strata and unmoved by
  regressing pre-TIR out of the reference. This result does not touch that and must not be read as excusing it.
- **For the target-only cell:** its reference gain is carried by the lowest-TIR people, so it falls under the new
  reference, but the gains of +18 to +21 points on 10 mg/dL target changes are far larger than this correction
  reaches. The mislabeled-event hypothesis is still the live one.

## Evidence
- `analysis/dist_views/placebo_ref.py` — `--dev w`, `--selftest N`; the prediction is registered in its header,
  written before the rerun.
- `runs/2026-12-14-placebo-ref/`: `base/` (current rule, reproduces the published `ref_tir` to 0.0000),
  `dev/` (`--dev 1`), `dev2/` (2.5), `self0/` and `self1/` (pseudo-events).
