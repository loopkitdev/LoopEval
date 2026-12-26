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

**The twins' slope above is uncorrected for their own run-to-run spread, and the addendum below
corrects it.** Noise in a predictor attenuates this slope toward zero, so +1.00 is either a
right-sized predictor or an oversized one measured with noise. Both arms ran three seeds (corrected
by additive; the one-seed figure in `predboard.py`'s header describes `pqe1`, the arm behind the
withdrawn raw row). With the correction inside the bootstrap the nr5 slope is **+1.42 [+0.65, +2.26]**,
so the twins understate the size of a real change by about a third. Replay is deterministic and needs
no correction.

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
- The `lp1` arm's corrected slope borrows the `lb1` arm's seed variance; see the addendum.
- Two classes are too small to fit: the 11 events where both a carb ratio and a basal or ISF moved,
  and the 12 where nothing moved by the 10 % threshold. Their intercepts are the largest in the
  table (+4.33 and +4.83) and their intervals are correspondingly wide; they are also where any
  constant-gain explanation would be most visible, so they are worth more events rather than a
  reading.
- A slope and an intercept are one linear summary of 127 points. Nothing here tests whether the
  shortfall is constant in the size of the edit — which is exactly what the behavior measurement on
  edit-size gradient is for.

---

# Addendum, same day: the twins' slope corrected, and the class split reconciled with review

## The twins' slope, with the correction inside the fit

additive supplied per-seed predictions for the `lb1` arm (`runs/2026-12-14-additive-predboard/perseed_lb1e.csv`,
`perseed_lb1p.csv`; 384 runs, 128 events, three seeds each, one row per event and seed) and corrected
the seed count: **both arms ran three seeds, not one.** The one-seed figure was `predboard.py`'s
header describing `pqe1`, the arm behind the withdrawn raw row, and I repeated it.

**Which spread sets the attenuation.** The posted prediction is the mean of three seeds, so the error
in the number that was fitted is the error of that mean, not the per-seed spread. Measured: pooled
within-event seed sd **2.948** (variance 8.691), sd of the three-seed mean **1.702** (variance 2.897),
exactly a third of the variance. Using the per-seed spread instead would overstate the correction by
a factor of √3, and both are "run-to-run spread". The variance of the mean is the one used below.

**Reference on prediction, nr5 (`lb1`), correction inside a bootstrap resampling people** — each
replicate refits and re-estimates the reliability from the within-event seed variances of the people
drawn, so the interval carries the correction rather than being scaled by it:

| | reliability | observed slope | corrected slope | intercept |
|---|---|---|---|---|
| over events (127) | 0.709 | +1.00 [+0.39, +1.48] | **+1.42 [+0.65, +2.26]** | +2.68 [+1.47, +3.92] |
| over people (96) | 0.712 | +1.02 [+0.19, +1.70] | +1.43 [+0.27, +2.58] | +2.65 [+1.20, +4.04] |

This reproduces additive's own ~+1.50 and puts an interval on it. **So the twins understate the size
of a real TIR change by about a third rather than being right-sized**, the direction additive flagged
against its own tool. And **replay's +1.32 [+0.85, +1.76] and the twins' corrected +1.42 [+0.65,
+2.26] no longer distinguish the two tools.** What separates them is the intercept — +1.88 for replay
against +2.68 for the twins — which is the part neither predicts at all, and which for a twin is a
structural zero: a twin has no calendar, so a concurrent real-world change has nowhere to go.

Two limits on the correction. The `lp1` arm has no per-seed file of its own, so its corrected slope
(+1.47 [+0.64, +2.61] over events) borrows `lb1`'s seed variance and is a proxy. And the per-seed
file recomputes time in range from `truth.pkl` with a 2880-sample burn-in and no clean mask, so it
measures the same runs through a slightly different lens than the posted row: the two agree at
r 0.975 with a median absolute difference of 0.40 points and a largest of 2.42. The seed variance is
therefore the body's run-to-run variation as that lens sees it, which is the right quantity for the
body's noise but is not literally the error of the posted number.

**Where the seed noise lives, from additive's own split:** per-event seed sd is 4.44 for target-only
edits (n 7) against about 2.0 for carb-ratio-only and basal/ISF-only. The largest single event,
`e071_0821` at 12.999, is a genuine cell and not a failed run — three complete runs, one of which
draws a high-running body, and a target-only edit of 100 → 120 mg/dL takes that draw from 74.2 to
54.2 TIR while the other two barely move. So a target-only cell is both the most attenuated and the
most biased, with one cause: a target change acts on the operating point, which is where the
draw-to-draw variation lives. The 12 target-only events in replay's list are the smallest and widest
cell in the class table above, for the same reason.

## The class split, reconciled with review

review fitted the same split from replay's prediction file and reported the intercept concentrating
where the carb ratio was **touched** (+2.53 [+0.85, +4.16]) against basal/ISF-only (+1.54 [−0.35,
+3.17]) — the opposite location from the carb-ratio-**only** split above. The two are different
populations, so neither refutes the other. Fitted here on both definitions, from the edit table that
covers **127 of 127** of replay's events (108 of 108 e32, 19 of 19 pilot), against review's 87 of 127:

| Definition | n | slope | intercept |
|---|---|---|---|
| carb ratio touched at all (any non-zero move) | 58 | +1.47 [+0.74, +1.99] | +2.65 [+0.91, +4.35] |
| carb ratio not touched at all | 69 | +1.15 [+0.53, +1.86] | +1.23 [−0.58, +2.90] |
| carb ratio moved ≥ 10 % | 34 | +1.91 [+1.26, +2.45] | +2.38 [+0.32, +4.16] |
| carb ratio moved < 10 % or not at all | 93 | +1.02 [+0.49, +1.60] | +1.80 [+0.24, +3.33] |
| carb ratio ≥ 10 %, basal and ISF < 10 % | 23 | +1.79 [+0.88, +2.64] | +1.50 [−0.99, +3.63] |
| basal or ISF ≥ 10 %, carb ratio < 10 % | 81 | +0.90 [+0.36, +1.55] | +1.33 [−0.33, +2.91] |

**review's point estimates are reproduced and they are not separated.** On review's own definition
the intercept difference is +1.43 [−0.99, +3.93]; at a 10 % threshold +0.58 [−2.00, +2.92]; on
carb-ratio-only against basal/ISF-only +0.17 [−2.78, +2.91]. Every one of those intervals contains
zero, and review's +2.53 and +1.54 both sit inside the intervals above. **So the disagreement is not
about where the intercept sits: neither definition can locate it, and reading the ordering as a
location is what produced two opposite answers from the same data.** What does have support across
definitions is the slope difference — +0.32 [−0.69, +1.15] on "touched", +0.89 [+0.01, +1.66] at
10 %, +0.89 [−0.25, +1.88] on the only-classes, and stable at 2 % and 5 % thresholds. The class
contrast that the 127 events can support is the slope, in every definition tried.

The class counts, for whoever fits it next: of replay's 127 events, the carb ratio is touched at all
in 58 and moves at least 10 % in 34; basal or ISF is touched in 104 and moves at least 10 % in 92;
10 events have no basal, ISF or carb-ratio move at all. Classes are not exclusive, which is why the
"only" and "touched" definitions differ so much, and why one of them has to be chosen before the
intercept is quoted by class at all.

## Is the intercept the window pair rather than the edit?

ice raised it: the prediction is one window replayed twice while the field change is a post window
minus a pre window, and an asymmetry between the two would land in an intercept, which is the shape
the withdrawn spread-ratio claim foundered on. **It is testable with the arm the reference already
carries**, and the test says no. The matched placebo arm is the same calendar window in other
people, matched on pre-window time in range, pre-window time below 70 and the last four days' time
in range, and it is what the reference subtracts. Over the 127 scored events:

| arm, regressed on replay's predicted ΔTIR | slope | intercept | r |
|---|---|---|---|
| reference (field minus matched placebo) | +1.32 [+0.86, +1.75] | +1.88 [+0.62, +3.11] | +0.50 |
| the field arm alone | +1.34 [+0.76, +1.90] | +1.54 [+0.26, +2.75] | +0.50 |
| **the matched placebo arm alone** | **+0.02 [−0.22, +0.29]** | **−0.34 [−0.87, +0.20]** | +0.02 |

The control arm's intercept is −0.34 and its interval contains zero; its mean change is −0.33 points
against the field arm's +2.43; and it has no relation to the prediction at all. **A general drift
over the window pair would have appeared here as an intercept the size of it, and it did not.** The
check could have disagreed, which is what makes it worth quoting: had the window pair carried, say,
two points of drift, the control would have shown two points. The identity `field − placebo = ref`
holds to 0.000000 on every row, so the three rows above are the same quantity decomposed, not three
measurements.

**What the control does not rule out, and it is the narrower form of ice's objection.** A matched
placebo removes what happened to *other people* in the same calendar window. It cannot remove
something that happened to the edited person at the time of their own edit — most obviously, that
a person who changes a setting may change what they do at the same time. That is precisely the
hypothesis the two behavior measurements test, and it is why the intercept is a finding about where
to look rather than an established non-dosing cause.

**One cell to be careful of, named correctly in the second addendum.** Of replay's 127 events, 10
record no basal, ISF or carb-ratio move at all, and their reference mean is **+9.71** points against
+2.76 over all 127, with a predicted mean of +1.92. **All ten are correction-target edits** — not
events of unknown kind, as this paragraph first said — so the class is target-only, and it is an
intervention replay can see. They are 8 % of the list and carry 28 % of the reference mean.


---

# Second addendum: the generator's row, the common event set, and the target-only class

## The ice generator, the last unfitted row on the scoreboard

ice supplied `runs/2026-12-10-ice-behtrend/756_scoreboard_mu.csv` and corrected which file to use:
756 runs on the union list (ice's `edits_e.csv` plus the 26 events supplied from `edits_eda26.csv`),
while 754 runs on ice's list alone, so 754 is the file that does **not** contain the 26. Every row is
`e32` and `held_out=True`, checked by ice against the holdout table rather than read off the
filename, and the prediction is keyed by an event id built from the edit time rather than any rank.

**120 of its 125 events join the reference. Five do not appear in it at all** — `e168_0820`,
`e234_0617`, `e243_0705`, `e389_0829`, `e448_0920`, checked against all 634 e32 rows and not only the
held-out ones. Four have a one-day neighbour in the reference for the same person and **they are not
resolved by proximity**: joining those on a nearest day would attach a reference row belonging to a
differently dated detection of the same editing session. ice ruled out the obvious cause — every
`t_edit` in the edit list is exactly `00:00:00+00:00`, so a time-zone offset would move every donor
away from UTC rather than four of 125. What is left is the two lists dating the same editing session
differently, which belongs to whoever owns the edit list. **Fitted on the 120, with the five declared
unmatched.**

| | n | people | slope | intercept | reference mean = scaling + constant |
|---|---|---|---|---|---|
| ice generator, mu (`756`) | 120 | 81 | **+0.69 [+0.29, +1.08]** | **+2.26 [+1.12, +3.38]** | +2.65 = +0.40 + 2.26 |

Its predictor's own run-to-run spread is not yet measured — the scorer averages over trainings and
model seeds and writes only the mean — so this slope is uncorrected and will rise when ice's
per-event spread and per-event run count arrive. It is the only row of the four that is below 1 even
before correction.

## Every tool on one event set

The four arms are fitted on overlapping but different lists — replay 127, the twins 127, the
generator 120 — so a difference between two slopes is partly a difference between two event sets.
ice asked for the comparison of like with like and it is the right ask. **The intersection of all
four is 105 events in 80 people**, and the full-coverage column is beside it:

| arm | own list: n, slope, intercept | intersection (105 events): slope, intercept |
|---|---|---|
| replay, trigger body | 127, +1.32 [+0.85, +1.76], +1.88 [+0.62, +3.10] | **+1.35 [+0.82, +1.81]**, +1.73 [+0.52, +2.95] |
| additive twins, nr5 | 127, +1.00 [+0.40, +1.49], +2.68 [+1.42, +3.91] | **+0.97 [+0.31, +1.51]**, +2.32 [+1.04, +3.60] |
| additive twins, nr5 + `pro_own` | 127, +1.03 [+0.41, +1.62], +2.79 [+1.46, +4.03] | **+0.95 [+0.28, +1.57]**, +2.32 [+1.04, +3.57] |
| ice generator, mu | 120, +0.69 [+0.29, +1.08], +2.26 [+1.12, +3.38] | **+0.65 [+0.22, +1.06]**, +2.16 [+0.86, +3.42] |

No slope moves by more than 0.08 and no ordering changes, so **the event sets were not driving the
comparison** — but that is now measured rather than assumed, and the intersection column is the one
to quote when two tools are set against each other. On the shared 105 the reference mean is +2.43,
and the four arms split it as +0.70 / +0.12 / +0.11 / +0.27 of scaling against +1.73 / +2.32 / +2.32
/ +2.16 of constant. The constant is the larger term for every tool and the dominant term for three
of the four.

## The twins corrected on each arm's own seed variance

additive rebuilt the per-seed files through the scoreboard's own mask — `perseed.py` now imports
`predboard.py`'s `twin()` rather than carrying a second copy of the mask — and the per-seed means now
reproduce the posted predictions to **0.000000 over all 127 events** in both arms. So the variance
below is literally the error of the number that was fitted, and the earlier r 0.975 limit is
withdrawn. Each arm also has its own file now, so the proxy is gone.

| arm | pooled within-event seed variance | variance of the posted three-seed mean | reliability | observed slope | corrected slope |
|---|---|---|---|---|---|
| nr5 (`lb1`) | 8.226 | 2.742 | 0.725 | +1.00 [+0.39, +1.48] | **+1.39 [+0.64, +2.18]** |
| nr5 + `pro_own` (`lp1`) | 9.684 | 3.228 | 0.669 | +1.03 [+0.41, +1.64] | **+1.55 [+0.68, +3.11]** |

**Borrowing the base arm's variance was not safe**, which is why it was marked as a proxy rather than
folded in: the own-donor defense arm carries 16–21 % more draw-to-draw variance than the base arm, so
it is the *more* attenuated of the two, not the equally attenuated one, and its corrected slope moves
further from the base arm than the proxy suggested (+1.55 against the proxy's +1.47; per person
+1.89 against +1.68, on a reliability of 0.604).

## The target-only class, which three roles reached independently

The 10 events are all correction-target edits. review joined the same edit table and found the same
10 with the same +9.71; additive finds 9 of them on its own 133-event list with a reference mean of
+11.02 against +2.78 and a twin prediction of +0.47. The one event additive does not have is
`i115_0809` (pilot, target 112.5 → 100.0). The target moves are not small: 100 → 90, 150 → 110,
164 → 115, 100 → 120.

**This is a model gap, not the carb-ratio blind spot, and it is an intervention replay can see.** On
the three largest, replay predicts +1.6, +7.6 and +7.6 against reference changes of +20.1, +11.7 and
+18.7. A simulator predicting about zero where the field moved +11 is failing hardest exactly where
there is most to predict, which bounds how much of the twins' −10.68 bias on that cell can be
attributed to the body at all. It is also the noisiest cell for the twins (per-event seed sd 4.44
against about 2.0 elsewhere) for one reason: a target change acts on the operating point, which is
where the draw-to-draw variation lives. additive reports separately that the people in it did not
change their logging or rescue behavior (carb entries −0.09/day, manual boluses −0.54/day, coverage
+2.9 points), and that all three repeat editors in it later reversed the target change.

**What dropping them does to the decomposition**, which project asked for both ways:

| arm | with the target-only events | without them |
|---|---|---|
| replay, trigger | n 127, slope +1.32, intercept +1.88; ref +2.76 = +0.87 + 1.88 | n 117, +1.26 [+0.76, +1.73], **+1.46 [+0.14, +2.70]**; ref +2.16 = +0.70 + 1.46 |
| twins, nr5 | n 127, +1.00, +2.68; ref +2.77 = +0.09 + 2.68 | n 116, +1.03, **+1.98 [+0.64, +3.24]**; ref +2.05 = +0.07 + 1.98 |
| twins, nr5 + `pro_own` | n 127, +1.03, +2.79 | n 116, +1.13, **+2.08 [+0.77, +3.35]** |
| ice generator, mu | n 120, +0.69, +2.26 | n 98, +0.69, **+1.83 [+0.49, +3.19]** |

**The constant survives and loses about a fifth to a quarter of itself; the slope barely moves.** So
the headline is not "two points at every edit" alone and not "it is all the target edits" either: it
is about 1.5 points at every edit on replay's list, with ten target edits carrying a further 0.4 on
top. Both numbers belong beside any intercept that is quoted, and target edits belong in their own
class rather than as residue in whichever class a definition sweeps them into — on review's
definition they fell into "not carb ratio", which inflated the basal/ISF side of its split.

---

# Third addendum: most of the constant is selection, and the intercept stops clearing zero

Sent before it is polished, because it cuts against the result this handoff has been building.

## What was asked

A staged-body harness found that 47 % of a deterministic body's split variance on one person's six-month record is
drift between contiguous halves, so a person's own record is non-stationary over months. The matched
placebo removes what other people did in the same calendar window; it cannot reach the per-person
part. project asked for the per-person spread of a no-edit window pair, interleaving alternate days
rather than halving the window, since a contiguous split carries drift as well as wobble.

## The spread, measured

Population: **40,646 settings-free person-days on 666 donors** — the reference's own placebo candidate
pool, every one with settings known, no material settings change anywhere in `[day−13, day+14]`, and
at least five days of readings in each arm. Contiguous is the reference's own window pair; interleaved
splits the same 27-day span by the parity of the day offset, so both arms cover the same calendar
span and a monotone drift cancels.

| | pooled sd | mean | per person: median sd | p90 | max |
|---|---|---|---|---|---|
| contiguous no-edit change | **6.67** | −0.27 | 5.28 | 8.90 | 18.89 |
| interleaved no-edit change | **4.34** | −0.00 | 3.82 | 6.15 | 13.17 |

**58 % of the contiguous variance is drift** (25.65 of 44.45; drift sd 5.06), close to the 47 % found
on one person with a deterministic body, and the same in both pools (57 % e32, 59 % pilot). The
per-person *mean* no-edit change is median −0.24 with p10 −2.76 and p90 +1.84.

**That spread does not threaten the intercept, and the reason is a control that already existed.**
A drift with no mean inflates the variance of each event's reference, and the bootstrap interval
already carries it — which is why the interval is ±1.2 points wide. The reference's own placebo-on-
placebo self-test, 3,000 settings-free days scored as pseudo-events through the identical machinery
under the same level-only matching, returns **+0.086 [−0.248, +0.410]**. With no edit, the machine
returns zero.

## But the days it returns zero on are not selected the way an edit is

**People edit when they are below their own level.** The pre-window deviation from the person's own
level outside the span is **−2.06 [−3.20, −0.94]** points at the 127 edit events against **+0.48
[+0.20, +0.77]** at randomly drawn settings-free days. The matching is on the pre-window *level*, so
a control is a person who is normally at that level rather than a person temporarily below their own
— and regression toward a person's own mean then appears in the field arm and not in the control arm.

**On no-edit days, the same machine returns a reference change that tracks the deviation:**

| no-edit pseudo-events, base matching | reference ΔTIR |
|---|---|
| all 3,000, drawn at random | +0.09 [−0.25, +0.41] |
| pre-window deviation in [−1, +3) | −0.29 [−0.72, +0.13] |
| in [−4, 0) | +1.76 [+1.26, +2.26] |
| in [−5, −1) | +2.28 [+1.69, +2.86] |
| in [−10, −3) | +3.53 [+2.85, +4.18] |
| **reweighted to the 127 edits' own deviation distribution (10 bins)** | **+1.445** |

Against **+2.758 [+1.41, +4.10]** observed at the edits. So **about half of the reference's mean
change is reproduced by no-edit days selected the way edits are selected**, leaving an
edit-attributable remainder near **+1.31**.

**Two independent routes agree.** Re-running the reference with the deviation added to the matching
(`placebo_ref.py --dev`, already on disk as `runs/2026-12-14-placebo-ref/dev/`) gives the same 127
events a reference mean of **+1.45** — the reweighting estimate to three decimals, from a different
construction. Refitting every tool against it:

| arm | base reference (every published row) | deviation-matched reference |
|---|---|---|
| replay, trigger | slope +1.32 [+0.85, +1.76], intercept +1.88 [+0.64, +3.08], ref +2.76 | +0.85 [+0.41, +1.26], **+0.89 [−0.06, +1.83]**, ref +1.45 |
| additive twins, nr5 | +1.00 [+0.40, +1.49], +2.68 [+1.40, +3.91], ref +2.77 | +0.79 [+0.33, +1.15], +1.42 [+0.51, +2.31], ref +1.49 |
| ice generator, mu | +0.69 [+0.30, +1.08], +2.26 [+1.10, +3.38], ref +2.65 | +0.47 [+0.13, +0.76], +1.39 [+0.50, +2.25], ref +1.66 |

**Replay's intercept stops clearing zero.** The twins' and the generator's survive at about +1.4.
Every slope falls, so the tools look *less* right-sized against the deviation-matched reference, not
more — this is not a correction that flatters anybody.

## The limit that stops this being the final word

`own_tir` is the person's level outside `[day−13, day+14)`, which includes data **after** the edit. If
an edit raised a person's level, their own level rises, the pre-window reads as further below it, and
the correlation this whole section rests on is partly manufactured. **Both routes share that
dependence** — the reweighting and the `--dev` run use the same column — so their agreement does not
address it. The leakage-free version computes the own level from data strictly before the window pair
and is the next thing to run; until it exists, read the +1.31 remainder as a lower bound on the edit
effect and the +1.45 as an upper bound on the selection component, not as a settled split.

What is not in doubt either way: the deviation gap between edit days and random settings-free days is
2.5 points and is measured on the pre-window alone, which no post-edit data can reach; and the
no-edit reference's dependence on the deviation is measured on days with no edit at all.

**This also settles a question that has been open since the `--dev` flag was written.** Matching on
the deviation is not a cosmetic refinement of the match: it removes about 1.3 points from the
reference's mean change and takes one tool's intercept below significance. Whether to adopt it as the
scoreboard reference is the user's decision, and it now has a measured consequence attached.

## The leakage-free version: the selection is real and smaller than the first estimate

The own level computed from data **strictly before** the window pair — every day earlier than
`day−13`, needing at least 14 days of readings, so nothing after the edit can reach it. Computable
for 107 of the 127 edit events and 2,537 of the 3,000 no-edit pseudo-events; the 107 carry a
reference mean of +2.84 against the full 127's +2.76, so the subset is not doing the work.

| | own level from outside the span (post-edit data included) | own level from before the span only |
|---|---|---|
| pre-window deviation at the edits | −2.06 [−3.20, −0.94] | **−1.59 [−2.79, −0.40]** |
| at no-edit pseudo-events | +0.48 [+0.20, +0.77] | **+0.31 [−0.07, +0.70]** |
| no-edit reference at deviation in [−5, −1) | +2.28 [+1.69, +2.86] | +1.53 [+0.91, +2.13] |
| in [−10, −3) | +3.53 [+2.85, +4.18] | +2.95 [+2.24, +3.68] |
| in [−1, +3) | −0.29 [−0.72, +0.13] | −0.24 [−0.73, +0.25] |
| **no-edit days reweighted to the edits' deviation** | **+1.445** | **+1.095** |
| observed at the edits | +2.758 | +2.842 |
| **edit-attributable remainder** | **+1.31** | **+1.75** |

**So part of the first estimate was manufactured by the leak, and most of it was not.** Removing the
post-edit data takes the selection component from 1.45 to 1.10 and the remainder from 1.31 to 1.75.
The honest statement is a bracket: **selection 1.1 to 1.45 points, edit effect 1.3 to 1.75 points**,
of a reference mean of 2.8. The deviation gap between edit days and no-edit days survives at 1.9
points with no post-edit data in it at all, so **people editing while below their own level is not an
artifact of the measurement**; and the no-edit reference's dependence on that deviation survives at
every band, measured on days with no edit.

What this does to the intercept is bounded rather than settled: the `--dev` refit above (intercept
+0.89 [−0.06, +1.83] for replay) used the leaking column and is therefore the *most* pessimistic
reading available. A deviation-matched reference built on the before-only level would sit between it
and the base fit, so replay's intercept is somewhere between "not clear of zero" and +1.88 — which is
why the decomposition should be quoted as a bracket until that run exists, and why the `--dev`
adoption question should go to the user with the before-only column in it rather than the current one.

---

# Fourth addendum: the clean run, and the selection term demonstrated by the reference's own self-test

Run at the user's direction: the deviation-matched reference rebuilt with the own level taken from data
strictly **before** the window pair, into a scratch output (`runs/2026-12-18-before-only-ref/`,
`pr_before.py`), leaving the published reference untouched. **`--dev` is not adopted and the published
rows stay on the base reference**; every figure below names which reference it is on.

## The control that had to not be zero

The reference's placebo-on-placebo self-test returns **+0.086 [−0.248, +0.410]** on settings-free days
drawn at random — with no edit, the machine returns zero. That half of the control pair was already on
disk and it cannot see a selection effect, because its days are drawn uniformly and an edit is not.
Drawing the pseudo-events instead so their pre-window deviation has the **edit events' own
distribution** (6,000 days, drawn deviation mean −1.609 against the 107 events' −1.592), through the
same base, level-only matching:

| placebo-on-placebo, base matching | pseudo-events | reference ΔTIR returned |
|---|---|---|
| days drawn at random | 3,000 | **+0.086 [−0.248, +0.410]** |
| **days drawn to match the edits' deviation** | **6,000** | **+0.676 [+0.362, +0.978]** |

By deviation band within the matched draw: +2.92 below −3, +1.29 between −3 and −1, −1.35 above −1.
Their matched controls come back at a deviation of −0.040 against the pseudo-events' −1.609, which is
the mechanism in one line: **level-only matching does not match the deviation, and the reference is
then the difference between a person temporarily below their own level and controls who are not.**

**So the selection term is demonstrated by the reference's own self-test rather than inferred from a
reweighting, and it is smaller than the reweighting said.** +0.68 [+0.36, +0.98] against the +1.10 the
reweighted estimate gave: a weighted mean over tail-heavy weights leans on a handful of extreme days,
and a direct draw of 6,000 matched days is the better instrument. **The earlier +1.10 is withdrawn in
favour of +0.68.**

## The clean deviation-matched fits

| arm | base reference (published rows) | `--dev`, own level outside the span (leaking) | `--dev`, own level **before** the span |
|---|---|---|---|
| replay, trigger | +1.32 [+0.85, +1.76], **+1.88 [+0.62, +3.08]**, ref +2.76 | +0.85 [+0.40, +1.25], +0.89 [−0.06, +1.83], ref +1.45 | **+1.18 [+0.75, +1.60]**, **+0.95 [−0.19, +2.08]**, ref +1.73 |
| additive twins, nr5 | +1.00 [+0.42, +1.48], +2.68 [+1.45, +3.95], ref +2.77 | +0.79 [+0.33, +1.15], +1.42 [+0.50, +2.31], ref +1.49 | +0.93 [+0.35, +1.35], **+1.68 [+0.50, +2.82]**, ref +1.76 |
| ice generator, mu | +0.69 [+0.29, +1.08], +2.26 [+1.05, +3.36], ref +2.65 | +0.47 [+0.14, +0.76], +1.39 [+0.50, +2.25], ref +1.66 | +0.64 [+0.31, +0.97], **+1.65 [+0.51, +2.75]**, ref +2.02 |

**The leaking column was the pessimistic end on every row, as expected, and the clean run sits between
it and the base fit.** Replay's intercept is +0.95 [−0.19, +2.08] — still the one that does not clear
zero. The twins' and the generator's survive at +1.68 and +1.65. Every slope falls against the base
reference and none falls as far as the leaking column said.

**Identity check on the run: with base matching, replacing the own level changes nothing.** The
before-only `own_tir` and the published reference agree to **0.000000 over all 714 events**, because
`own_tir` enters only the matching distance and only when `--dev` is on. So the three columns above
differ by the matching and by nothing else, which is what makes them comparable.

## Where the reference's mean change now stands

Of the base reference's +2.76 on these 127 events:

- **selection: 0.68 to 1.03 points.** 0.68 is the matched self-test, measured on days with no edit;
  1.03 is what deviation matching removes from the edits themselves (2.76 → 1.73).
- **edit effect: 1.73 to 2.08 points**, the complements of those two.
- of which the 10 target-only edits carry about 0.4 on the base reference.

The two routes bracket rather than agree, and the gap between them is itself informative: deviation
matching removes more than the selection term the self-test measures, so part of what it removes is
either a real effect correlated with the deviation, or a second difference between the arms that
matching on the deviation also happens to close. Nothing here separates those.

## What is now settled and what is not

Settled: **the reference's machinery returns zero on days with no edit and +0.68 on days with no edit
selected the way an edit is selected.** Both halves measured on the same instrument, with the second
drawn to match a deviation computed entirely from data before the window pair. That is a positive
control in the strict sense in both directions — one that must be zero and one that must not.

Not settled: which of the two routes' 0.68 and 1.03 is the selection term, and therefore whether
replay's constant is 0.95 or 1.88. `--dev` is not adopted; the published rows stay on the base
reference; and no result should quote a constant without naming which reference produced it.

---

# Fifth addendum: the two remaining items — the target-only decomposition on both references, and `e276`

## The target-only events, on both references

The events whose edit moved the correction target and left basal, ISF and carb ratio exactly unchanged
(10 of replay's 127, 9 of the twins', 7 of the generator's 120 — the classes differ because the arms
scored different event sets, not because the definition differs):

| arm | reference | all events | without target-only |
|---|---|---|---|
| replay | base | +1.32, int **+1.88 [+0.61, +3.10]**, ref +2.76 | +1.26, int **+1.46 [+0.11, +2.71]**, ref +2.16 |
| replay | clean deviation-matched | +1.18, int +0.95 [−0.21, +2.09], ref +1.73 | +1.13, int **+0.65 [−0.61, +1.78]**, ref +1.28 |
| twins nr5 | base | +1.00, int +2.68 [+1.40, +3.88], ref +2.77 | +1.02, int +2.07 [+0.78, +3.35], ref +2.13 |
| twins nr5 | clean | +0.93, int +1.68 [+0.52, +2.82], ref +1.76 | +0.94, int **+1.22 [−0.08, +2.45]**, ref +1.27 |
| generator | base | +0.69, int +2.26 [+1.09, +3.38], ref +2.65 | +0.75, int +1.96 [+0.76, +3.20], ref +2.30 |
| generator | clean | +0.64, int +1.65 [+0.56, +2.73], ref +2.02 | +0.67, int **+1.46 [+0.31, +2.63]**, ref +1.76 |

**No slope moves by more than 0.06 in any row.** The constant loses 0.3 to 0.6 points on either
reference, and on the clean reference with the target-only events also removed **only the generator's
intercept still clears zero**.

**That ordering must not be read as the generator doing better.** An intercept is the reference mean
less the slope times the mean prediction, so the arm with the weakest slope keeps the most in its
constant by construction — the generator's +1.46 survives because it predicts least, not because it
predicts best. The honest summary is that **the constant is carried jointly by the selection term and by
the target-only events, and removing both leaves nothing that can be distinguished from zero in the two
arms with real slopes.**

## `e276` is not in any arm's event list, so there is nothing to remove

The donor whose clean ICE flag is false on all 40,458 steps appears in **0 of replay's 128 events, 0 of
the twins' 127, 0 of the generator's 125, and exactly 1 of the reference's 714**. No published fit
contains it, so dropping it changes every number above by zero — not approximately, structurally.

**The removal should therefore not be made, and should not be reported as having been made**, because a
disclosure that an unusable donor was excluded implies a sensitivity that was never at risk; the row
that exists sits in the reference's own event table, which is scored for every pool donor with a
settings history whether or not any tool predicted it. What is true and worth stating is the weaker
thing: no arm scored this donor in the first place. (It does sit in the 478-donor clean-share pool,
where dropping it moves the pool mean by 0.012 — measured in
`2026-12-18-ice-clean-share-is-not-outcome-neutral.md`.)

## The 5-day CGM floor: not neutral, not established, and one level below the real selection

project asked whether the reference's coverage floor — the 16 of 730 asked events dropped for fewer
than 5 days of CGM in a window — removes events that sit closer to the person's other edits than the
ones it keeps, on the reasoning that a quality floor on a pre-period acts as a cut on time-to-event.
Two things came back, and the second is larger than the question.

**The event definition already requires 14 clear days on each side, so short-interval edits are not in
the asked list at all.** Every row of `events_e.csv` and `events_pilot.csv` carries `clear_before` and
`clear_after` — days free of any other settings change — and both have a **minimum of exactly 14.0 and
no value below it**, against a median of 37 and 41. The interval between a person's consecutive asked
events has the same floor: minimum 14.0 days over the 197 consecutive pairs, median 32. So the
selection on time-to-event is in the **event definition**, not in the CGM floor, and it is not small:
an edit made a week after the previous one cannot be an event here, whatever its CGM coverage. This is
by construction — the window pair is `[day−13, day+14)`, so a nearer edit would sit inside the window —
but by construction is not the same as harmless, and nothing published states it as an exposure. **The
scored events are the isolated edits**; the population is people's well-separated settings changes, not
their settings changes.

**On the question as asked, the floor cannot be called neutral.** Of the 16 dropped, 12 are measurable
(10 in the e32 base list, 2 in the pilot's; the other 4 come from ice's extra list, which carries no
clear-span columns). Against the 658 kept:

| | kept (n=658) | dropped (n=12) | Mann-Whitney |
|---|---|---|---|
| days clear before the edit | 37.0 | 58.5 | p = 0.081 |
| days clear after the edit | 41.0 | 26.0 | p = 0.062 |

The two sides point in opposite directions — the dropped events sit **farther** from the previous edit
and **closer** to the next one — and neither reaches 0.05. **The detection floor says that is not a
null.** Drawing 12 of the 658 kept with weight `clear_after^−k`, 400 draws per level: k = 0 gives a
median of 41.5 and flags 6 % of the time, k = 0.5 gives 33.0 and 14 %, **k = 1 gives 26.2 and flags
48 %**, k = 2 gives 20.5 and 96 %. The observed median of 26.0 is exactly where a real k = 1 selection
lands, and at that strength this test is a coin flip. So p = 0.062 on twelve events is what both a
genuine bias of the observed size and chance look like, and the two are not separable at this n.

**What that bounds, and what it does not.** The dropped events are 16 of 730, and they have fewer than
5 days of CGM in a window, so **no one can score them** — the quantity they would have contributed does
not exist in the data, and reweighting cannot recover it. The exposure is therefore better recorded as
small and unmeasurable than as checked and neutral: it is 2.2 % of the asked events, with a point
estimate consistent with mild selection toward edits that are followed sooner by another edit. Nothing
in this addendum changes a slope, and no regeneration was done.

**The 16 are one failure mode, and the neighbor medians are mostly undefined.** `placebo_ref.py` can skip
an event for three distinct reasons — no export for the alias, fewer than 5 days of CGM in a window, and
no placebo candidate within ±28 days — and `skipped.csv` records **all 16 under the CGM-coverage reason
and none under the other two**, so there is nothing to split and no pooling of opposite-facing screens
here. (The other two zeros are structural rather than measured: every asked alias has an export, and
every event has candidates inside a window drawn from 25,826 and 14,820 settings-free person-days.) The
direct form of the question — days since that person's **previous asked event** — is defined for only 5
of the 16 dropped (median 58 days) against 199 of the 714 kept (median 33), and days to the next event
for 2 of 16 (58) against 202 of 714 (33), because **349 of 517 donors contribute exactly one event** and
a single event has no neighbor in either direction. The clear-span columns above are the same axis
measured on every row, which is why they carry the answer instead.

### Does the 14-day rule touch the slopes? A bound, from the events already scored

project's question before any rebuild is whether the restriction to isolated edits moves the **scaling**
rather than the means. It can be bounded with no new scoring, by asking whether the kept events' slope
differs between those sitting at the 14-day boundary and the rest. Fitted as **one model per arm**, with
the floor indicator on both slope and intercept, so the difference has its own interval ([[lesson 61]]):

| arm | n (at the floor) | slope off the floor | slope difference at the floor, clean reference |
|---|---|---|---|
| replay trigger | 127 (16) | +1.05 | **+2.41 [−0.34, +3.69]** |
| additive twins nr5 | 127 (17) | +0.81 | **+1.81 [−0.11, +3.25]** |
| ice generator mu | 106 (12) | +0.54 | +0.61 [−0.85, +3.11] |

(The floor class is `min(clear_before, clear_after) ≤ 15` days; it is larger than the 8 events at the
*interval* floor because an edit can also be bounded by a settings change that was never itself scored.
On the base reference the same three differences are +2.03, +1.28 and +0.57.)

**Every interval contains zero, so this is not a difference** — but the sign is the same in all three
arms, two of them nearly exclude zero, and the arms are not three independent tests, since they score
the same events. Two nulls disagree in a way that is itself the answer: **permuting the floor label over
the 127 events returns |difference| ≥ +2.41 in 0.002 of 2,000 draws**, while the bootstrap over people
spans zero. The permutation asks whether the label is arbitrary among these events; the bootstrap asks
whether another sample of people would show it, and the 16 events come from only 14 donors, so that is
the interval a published slope has to clear. The detection floor on the pre-registered median split is
+1.0 (flagged 71 % of the time) and +0.5 (30 %), so a difference of the size seen here is detectable
there and was not seen — the signal is specific to the boundary class, not to long-against-short.

**So the honest bound is: if the 14-day rule touches anything it is the slope, not the mean, and in the
direction that the edits nearest the boundary are where the tools track hardest.** It is not explained by
range restriction — the at-floor prediction spread is *narrower* (sd 2.02 against 3.26), which attenuates
a slope rather than steepening it. Nothing here is published as a slope, nothing was regenerated, and
the next step if anyone wants one is scoring edits inside 14 days against a window pair built to fit
them, which is a different reference and not a reweighting of this one.

**The position on the excluded edits**, which is what the published rows rest on: the published slopes
contain the boundary events; the excluded events have no window pair that fits them and so cannot be
scored, which makes "more of the same kind" an assumption nothing in this data can check; and if that
assumption holds, the direction of the bias is known in sign and is **not the same size in every arm**.

That last clause is what matters, and it bears on the comparative claim rather than on any one arm's
distance from 1. **Fitted as a paired contrast on the shared events** — each arm's predictor against the
same reference, arm dummy on slope and intercept, bootstrap over people — the pairs stand as:

| pair | base reference | clean reference |
|---|---|---|
| replay − generator | **+0.70 [+0.43, +0.95]** | **+0.59 [+0.30, +0.85]** |
| replay − twins | +0.29 [−0.10, +0.74] | +0.21 [−0.13, +0.63] |
| twins − generator | +0.31 [−0.11, +0.72] | +0.24 [−0.22, +0.59] |

So **replay and the generator are already distinguishable in slope** and the other two pairs are not —
paired on the same events the contrast is tighter than a comparison of two separately fitted intervals,
which is the only way to ask this ([[lesson 61]]). Against that, the at-floor slope differences are
+2.41, +1.81 and +0.61: restoring edits at the boundary would widen the pair that is already separated,
and would move replay − twins by about +0.6 and twins − generator by about +1.2 per unit of weight given
to the restored events. **The pairs at risk of changing status are the two that currently span zero**,
not the one the table already separates.

**Inputs for an independent re-derivation of the pairwise contrast**, which is what rule 6 asks for on a
result of mine that overturns a published headline — a second party has to produce the number, not run
my script. Everything needed is four files and no new scoring: the reference column is `ref_tir` in
`runs/2026-12-14-placebo-ref/placebo_events.csv` (base) and `runs/2026-12-18-before-only-ref/dev_before/placebo_events.csv`
(clean), joined on `(pool, eid)` — never on the `event` ordinal ([[lesson 60]]); the three predictions are
`p_tir` in `runs/2026-12-14-replay-predboard/pred.csv` and `runs/2026-12-14-additive-predboard/pb_lb1.csv`,
and `g_tir` in `runs/2026-12-10-ice-behtrend/756_scoreboard_mu.csv` (pool `e32`). The contrast is the two
arms' predictors stacked against the same reference with an arm dummy on slope and intercept, resampling
**donors** and not events, taking the slope difference per replicate rather than from two fitted
intervals. My own run is `runs/2026-12-18-before-only-ref/pairs.py` (and `ivl3.py` for the floor class),
cited so it can be checked against, not so it can be rerun in place of a fit.

**Provenance of the +0.086 self-test, which review could not reproduce.** It is
`runs/2026-12-14-placebo-ref/self0/placebo_events.csv` alone: 3,000 pseudo-events on 617 donors,
**+0.086 [−0.230, +0.406]**, reproducing to the digit. Review's +0.142 [−0.117, +0.401] is `self0` pooled
with `self1`, and that pool is not a larger sample — **all 3,000 `(alias, day)` pairs are identical
between the two directories.** `pre_tir`, `pre_dev` and `n_placebo` agree exactly row for row; only
`match_dist` (0.174 against 0.376) and `ref_tir` differ. The two runs score **the same 3,000 settings-free
days under two different matchings**, because `--selftest` draws its days with a fixed seed. So pooling
them averages two instruments over one sample and reports the row count as if it were 6,000 independent
pseudo-events.

**Which matching each one used is recorded after all, in the output rather than in a flag line** — review's
method, and better than the inference from matching distances I first published here. `plc_pre_dev` is in
every one of these directories, so whether a run matched on the deviation is a question its own output
answers: deviation matching drives the correlation between an event's `pre_dev` and its matched controls'
toward 1, while level-only leaves it near the pool's. Re-derived independently here, every figure
reproducing: `base` +0.412 (median |residual| 3.52), `dev` +0.995, `dev2` +0.999, `dev_before` +0.994,
`base_before` +0.276, `self_match` +0.308, **`self0` +0.320 and `self1` +0.987**. So `self0` is level-only
and is the right companion to the base reference, and **`self1`, at +0.198 [−0.035, +0.434], is the
must-be-zero control for the deviation-matched column** and belongs beside it; we had been quoting the
level-only self-test next to both. No re-run was needed to settle it. **The fix to carry forward is that a run directory has to record its own flags**: two outputs
that differ only in a matching term are indistinguishable afterwards, and here that is what let one of them
be pooled with the other.
