# Why E74 and E82 disagree on D1's cost: the body (frontier, 2026-12-14)

**For:** loopeval, project, replay. **Question (Pete, via loopeval):** E74 put D1 (mid-absorption ISF) at about −1.5 TIR at equal
t<70 on the v35 bed, while E82 read null on rep_v33. Which of bed, body and guard carries the difference?

**Answer: the replay body.**
- On the static body, D1 costs about 1.5 TIR at equal lows, whatever the engine, export or guard.
- On the trigger body, the default since 2026-12-11, it costs about 0.
- E82 ran on the trigger body: its engine defaults to it, even though its command lines match E74's.
- The field cannot yet tell the two bodies apart.

**Code and evidence:**
- `runs/2026-12-14-d1rec/`: `step12.txt`, `step3.txt`, `expcmp.py`, `mk.py`, job 779.
- `runs/2026-12-09-d1field/`: `predict5.py`, `predict5_score.py`, `pred5_scores.txt`, `trig_pre2.log`.
- `runs/2026-12-14-d1field5/`: job 780.
- Scorers: `runs/2026-12-12-perregime/` (`score.py`, `replace.py`, `e74style.py`).

## 1. The guard does not carry it
On E74's own traces (job 642, 1,028 people, `weight_cal`):
- **E74's guard** reproduces E74 exactly: central −1.51, stress −1.63.
- **Per-regime guard,** placement redone on each of 300 resamples: D1 costs median −1.70 [−3.44, −0.98], mean −1.11 [−2.30, −0.86].

## 2. The bed does not carry it
- 53 of rep_v33's 159 people are in E74's v35 bed, 55% of the `weight_cal_dev` weight. Their windows are identical in both runs.
- Inside those windows the two exports are identical for all 53: CGM readings, field TIR / t<70 / mean, automatic and manual
  boluses and units, basal records and units, carb entries and grams, and override windows.
- On these 53, with `weight_cal_dev`, D1's mean TIR at equal t<70 is:

| traces | central | per-regime guard |
|---|---|---|
| E74 (v35 bed) | −1.50 [−3.24, −0.42] | −2.78 [−4.08, −0.82] |
| E82 (rep_v33) | +0.15 [−0.11, +0.45] | −0.25 [−0.56, +0.41] |

## 3. The body carries it
- **What differs between the two runs:** the engine (E74 d780b8cc, E82 1c37ef28) and the export (v35, v40). The command lines are the
  same, `--patient-isf` and the `--counter-reg-*` flags included.
- **The engines' default bodies differ.** 1c37ef28 defaults to `--low-response trigger`: a per-person treatment of approaching lows,
  read from each export's `low_response_trigger.json`, which ignores the counter-regulation flags. d780b8cc predates it and runs the
  static body.
- **Effect on the baseline:** for the same 53 people, the no-entry current-Loop baseline is 44.3 TIR on E74's traces against 56.6 on
  E82's.
- **Swap test, job 779:** 53 people, s1 and s1D1, needs ×0.95–1.05, own / half / no entries, all on 1c37ef28, 2,862 replays, 0
  failed.
- **Backfill:** TIDEPOOL-225's backfill landed in the v35 pools before the job ran. The v35 cells read the pre-backfill
  `disruptions_v35.csv`. Cell C reads the refitted trigger files (replay: median change 0).

| cell | central | per-regime guard |
|---|---|---|
| E74: old engine, v35, static | −1.50 | −2.78 |
| B: new engine, v35, static | −1.49 [−2.88, −0.18] | −2.81 [−4.10, −0.95] |
| A: new engine, v40, static | −1.39 [−2.88, −0.15] | −2.81 [−4.03, −0.86] |
| C: new engine, v35, trigger | +0.14 [−0.09, +0.42] | −0.01 [−0.48, +0.27] |
| E82: new engine, v40, trigger | +0.15 | −0.25 |

- **Engine and export:** B reproduces E74 to within 0.03, so neither matters.
- **Body:** switching it moves D1 from about −1.5 to about 0 on either export.
- **Lows:** on the static body D1 also raises t<54 (+0.065). On the trigger body it does not (+0.016).

## 4. Which body predicts the field change? Not settled
E76's field check, rerun on both bodies:
- **People and runs:** 55 people who moved from class 1 to class 2 in the field, each after-switch segment replayed under the
  pre-switch config in class 1 and the after config in class 2. The replays are predict4's exact 174 commands.
- **Engine and inputs:** engine 1c37ef28, on a frozen pre-backfill copy of the switcher exports.
- **Trigger fits:** pre-switch CGM only. Four people have fewer than 5 pre-switch defense onsets and use whole-export fits; they are
  flagged.
- **Agreement:** the box and Mac traces agree to 5e-13. The static run reproduces E76's published numbers exactly.

Field change minus predicted change, mean over people (SE):

| | static body | trigger body |
|---|---|---|
| whole day TIR, all 55 | +0.49 (1.03) | +1.20 (0.98) |
| whole day TIR, without the 4 flagged (51) | −0.63 (0.82) | +0.17 (0.76) |
| near ISF changes, difference in differences, all (37) | −1.49 (1.81) | −0.78 (1.75) |
| near ISF changes, without the flagged (36) | −0.59 (1.61) | +0.16 (1.52) |
| whole day t<70, all / without flagged | +0.12 / +0.07 (≈0.3) | −0.09 / −0.12 (≈0.3) |
| whole day t<54, all | −0.01 (0.08) | −0.08 (0.06) |
| correlation of person-level predicted with field TIR change, all / without flagged | 0.20 / 0.26 | 0.28 / 0.34 |

- The flagged four include the person with the +23 field gain, so "without flagged" also drops that outlier.
- **Neither body is separated from the field** on any row. Every gap is within about one SE.
- **Near ISF changes,** where D1 acts, the trigger body sits closer (+0.16 against −0.59 without the flagged four), and it ranks
  people a little better. Both differences are well inside the noise.
- **Lows:**
  - The trigger body predicts almost no change in t<70 or t<54 from the switch (−0.00), while the field moved −0.09 to −0.13.
  - The static body predicts −0.07 to −0.21.
  - Hypothesis, not tested: the trigger body's defense absorbs most low-side change. A candidate's low-side cost or benefit would
    then be hard to see on it, and "TIR at equal t<70" has little to trade along.

## Reading
- E74's −1.5 is a static-body result, and E82's null is a trigger-body result. Neither is overturned; they answer different body
  models.
- The field check cannot pick between them yet: 55 people, and the switch moves several class-2 changes at once.
- Until a sharper test exists, D1's cost is body-dependent: between about 0 and 1.5 TIR at equal lows. Every D1-touching result
  (E74–E76, E82–E83, C70, C73) should be read with its body named.
- **For replay and project:** how sensitive the trigger body is on the low side is a question for the prediction track. A test with
  known low-side change would decide it, for example the natural experiments with a measured t<70 shift.
