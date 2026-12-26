# Lessons — simulator (replay)

Numbered, newest last. Negative results, method traps, bars changed and why.

1. **Carb-ratio edits: the replay already gets the insulin right; the prediction gap is not meal insulin
   (2026-12-14, TIDEPOOL-296).** The replay gives the person's manual boluses verbatim, so a carb-ratio edit
   could not reach meal insulin. That looked like the cause of the scoreboard's carb-ratio miss: ΔTIR about
   2–3 points short in each direction. An opt-in `--candidate-meal-bolus-follows-cr` (branch
   `replay/cr-follow`, not on main) scales each meal bolus by crField/crCandidate on the carbs it covered.
   - **The switch works but changes nothing that matters.** On calibration people's carb-ratio edits (99 people,
     118 edits), manual insulin follows the edit (log slope 0.61 on log CR ratio). The scoreboard statistics
     barely move: ΔTIR bias −0.78 → −0.78, r 0.32 → 0.33. (The third statistic reported here was the ratio of
     the predicted spread to the reference's, 0.45 → 0.49. It answers nothing — lesson 29 — and is replaced by
     the reference-on-prediction slope, which on the same calibration events moves 0.91 → 0.83 with the switch
     on, overlapping intervals, so the conclusion is the one stated: the switch changes nothing that matters.)
   - **The field shows the same insulin response, so the replay with the switch is faithful.** On the same edits,
     netted against matched settings-free days (the placebo reference), the log slopes are: manual 0.63 field vs
     0.61 replay; automatic plus basal −0.06 vs 0.01; total 0.17 vs 0.17. Loop does not take the change back in
     either. Total insulin moves little because manual boluses are under half of it (median share 0.42). On edits that change only the carb ratio, the field's manual insulin moves less than the replay's (0.19 [−0.13, 0.58] vs 0.54), with the intervals overlapping. Handoff: docs/handoffs/2026-12-14-eda-ice-cr-edit-equal-insulin.md.
   - **So the missing glucose change comes at the same insulin.** It is behavior around the edit (what people
     eat, enter and when they bolus) or the body's response, not the dose. Held-out people were not scored: the
     calibration people already miss the registered bar.
   - Evidence: `runs/2026-12-14-cr-field-insulin/` (field_insulin.py, replay_vs_field.csv) and
     `runs/2026-12-14-replay-predboard/` (traces_crf, bar.py).

2. **"Both regression slopes near 1" cannot be met when r is small (2026-12-14, TIDEPOOL-299).** The slope of
   prediction on reference times the slope of reference on prediction is r². A right-sized predictor has
   reference-on-prediction slope 1, and its prediction-on-reference slope is then r². Read a small
   prediction-on-reference slope as weak correlation, not as a body that absorbs change. The criterion is
   reference-on-prediction ≈ 1 first, then the highest r. By it the trigger body is right-sized on the low side
   (0.73 / 0.94 for Δt<70 / Δlows, held-out). The static body overstates low-side change 3–5×. Its
   counter-regulation gain is not the cause: 0.1, 0.2, 0.3 and 0.4 give the same statistics within 0.03.

3. **A refit of a shared input keeps its fitter's window, is announced first, and leaves a trail (2026-12-14).**
   The v37 back-fill refit `low_response_trigger.json` in place across the bed pools. That broke another role's
   bit-reproduction, and in one pool it overwrote another role's private fits. Since then:
   - keep the prior file beside the new one;
   - write a dated `TRIGGER_REFIT_<date>.md` / `.csv` with checksums beside the exports;
   - tell the fitter before refitting;
   - from the next refit on, record `fitAt` / `source` inside the file.

4. **The body ISF level does not change what the ΔTIR prediction misses (2026-12-14, amended 2026-12-17,
   TIDEPOOL-300).** On the calibration people's settings edits (322 events, 228 people), a body 25 % more
   sensitive than the calculated one leaves r flat at about 0.36, and leaves the reference-on-prediction slope
   where it was: 0.91 [0.64, 1.25] calculated against 0.81 [0.57, 1.11] at ×1.25 and 0.78 [0.55, 1.11] on the
   schedule, intervals overlapping throughout. The schedule ISF body overstates low-side change (Δt<70 ref~pred
   0.75 → 0.39). The body ISF default stays (Pete, 2026-11-17). With lesson 1, what is left is behavior.
   **As first written this lesson was titled "the replay's under-dispersion is not the body ISF level" and
   measured the predicted ΔTIR spread as a fraction of the reference's, 0.40 → 0.45.** There is no
   under-dispersion to explain — see lesson 29 — so the question the lesson answered was not a real one; the
   answer it gave survives restatement, which is luck rather than method. Evidence:
   `runs/2026-12-14-replay-predboard/` (score_isf{sched,125}_cal.log, tirslope.log).

5. **Check the export before blaming the engine (2026-12-14, TIDEPOOL-303/304).** Review ran
   `--export-algorithm-inputs` fixtures through shipped LoopAlgorithm. It found the engine's slow RC level
   closer to 1 by up to 0.19, a band that guarded harder on one volatile donor, and a cold start. Two of
   the three were the fixture's fault:
   - **Carbs.** A 72 h glucose fixture carried 8 h of carbs (the dosing window). The package counted the
     other meals' rises as unexplained. With the carbs in (`--carb-lookback-hours 80`), the engine and the
     package agree.
   - **Volatility baseline.** At full band depth the fixture wrote none, so the package computed one from
     the fixture's 72 h of glucose instead of the person's four weeks. The export now always writes it.
   - **Provenance.** Backfilled readings carry another provenance, and counteraction never pairs readings
     across provenances. The fixture dropped the field; the export now writes it.
   The engine's real gaps were a cold start (level 0 at the first step, where Loop has 72 h) and the live
   carb effect: Loop recomputes the window every cycle, so carb absorption observed later revises earlier
   residuals. The engine now does the same (`--candidate-slow-rc-recompute-min`, default 5 = every cycle).
   Against the package on d08 and h12, from the first cycle: max |Δmult| 5e-13, no dose differs (2,272
   cycles). Exact recompute costs about 3.6× per slow RC replay. Evidence: `runs/2026-12-14-slowrc-feed/`.

6. **The stock residual against shipped LoopAlgorithm is momentum on cycles with no new reading; it is a
   Loop version difference (2026-12-14, TIDEPOOL-313).** After the slow RC fix, review's cross-check left 64
   differing fixture rows on d08, h08 and h12: eventual BG up to 18 mg/dL apart, a bolus up to 0.6 U apart.
   Every one is a cycle that brought no new CGM reading, and none of about 3,300 other cycles differs.
   - Loop main caches the momentum effect and resets it only when the glucose samples change
     (LoopDataManager), so a no-reading cycle keeps the momentum computed when the reading arrived. The
     engine's default does the same.
   - LoopAlgorithm `run()`, and Loop next-dev which calls it with predictionStart = now, end the momentum
     window at the prediction start. On some no-reading cycles that changes momentum (h08: 27 of 127), not
     only by dropping it out: 26 of h08's still have 3 readings in the window.
   - So stock arms (Loop main) are right, and candidate arms meant for next-dev get main's momentum on these
     cycles. It is the same in both arms and rare, so rankings should not move.
   - `--momentum-window-end prediction-start` gives next-dev's behavior: on h08 2026-09-12 20:57 the engine
     then matches the package's eventual BG to 1e-9 (123.60). Fixtures carry `loopEval.momentumStart` on the
     held cycles. Evidence: `runs/2026-12-14-review-gr/stock_residual_cycles.csv`.

7. **Masked stats must be computed where the replays' own `--data-dir` paths resolve (2026-12-15,
   TIDEPOOL-304).** Rescoring scripts take each donor's disruption file from the `--data-dir` in the saved
   command line, and `read_outages_csv` returns an empty list for a file that is not there, because most
   donors legitimately have none. On a host where that path does not resolve, every replay therefore scores
   **unmasked**, silently, with no warning and no empty output to notice. Those paths are written for the
   environment the replays run in, which on a compute box is a container whose home path differs from the
   shell's: a rescore run outside it read one disrupted donor as 7,119 scored points instead of 1,411, worth
   +27 TIR, and turned a clean identity check into 296 donors "differing". Rescore where the job ran, compare
   only stats whose masks were built the same way, and when a donor's point count moves at all, suspect the
   mask before the engine.
   The general form, which cost three separate hours in one day: **absence reported as a clean result.** A
   missing outage file reads as "no outages"; a `pkill`/`pgrep` pattern that matches nothing reports "none
   running"; a record that names a policy it never derived reads as a verified policy. A check that cannot
   fail is worse than no check, because it is quoted.

8. **A stats directory named after a mask was often not scored under it (2026-12-15, TIDEPOOL-304).** In the
   broad bed's trigger run, `stats_v37/` is scored on the run's own exclusion flag, as saved in its kept `bg`
   arrays, and not on `disruptions_v37.csv`: the name records the outage file the *replays* were given, not the
   scoring. It excludes about 2% more steps than any disruption CSV in the pool does today, worth up to 0.365
   TIR per arm, and the file it read at run time has since been overwritten, so it cannot be reproduced. That,
   not the choice of CSV, is why the TIDEPOOL-304 baseline had to be rebuilt from the arrays. The two CSVs
   themselves are equivalent for scoring on that bed: merged interval sets identical on 1,043 of 1,066 donors,
   the other 23 differing by at most 4.79 min of covered time, and review's boundary check over 1,938 arm-grids
   found no CGM sample anywhere in the symmetric difference.
   **The rule: score both sides of a comparison from the arrays in one scoring run, and never put a stored stat
   and a freshly scored one in the same delta table, whatever the directory is called.** The cheap check that it
   worked: an arm the change cannot touch should come out at ΔTIR exactly 0.000 on every donor, not merely
   close.
   What that run's stored stats actually masked, since "scored on neither CSV" is a description and not a
   cause: outages **plus CGM gaps** - the last grid sample before every gap over 15 min, the library default
   (`cgm_gaps.DEFAULT_GAP_MIN`, LoopAlgorithm's recency interval). Reproducing it that way covers every extra
   exclusion on five checked donors with none missed, over-excluding 4 to 39 steps per arm; gaps taken from the
   export's CGM series instead of the grid explain none of them. The producing code is gone - that dir's
   `compact.py` was modified about 10 h after the arrays were written and passes an empty gap list today - so a
   stored stat can outlive the policy that made it. Whether a gap edge should be excluded is a scoring-policy
   question, not a defect; today's compacting excludes outages only.
   The record must OBSERVE the mask, not declare it (review, 2026-12-15): a helper that takes `post_hours`
   and `cgm_gaps` as arguments the caller re-states is two statements of one fact, and across a frozen
   analysis copy they drift - a fork that passes a gap list while stamping `outages_only` emits a record
   worse than none, because the next reader trusts it. `scoring.build_exclusion` therefore returns
   `(mask, record)` together, with the policy name derived from the arguments actually used. Adding it is
   itself a change to every queued job on every host, since replays import the tree `LOOPEVAL_ANALYSIS`
   points at - a frozen copy of `analysis/`, named for the commit it was taken from - and never the
   checkout: same file names, different contents. The first launch after the stamp landed raised
   ImportError on every replay, caught only because the harness was tested against the frozen import path.
   The same asymmetry holds inside one run: a long-lived worker pool keeps the module it forked with, so
   editing shared code under a running job does nothing until restart and then does it halfway. Two runs
   racing in one directory wrote four stats files from the pre-patch module, and `mask_impl` plus
   `mask_policy_src` are what identified exactly those four afterwards.
   And write a rebuild to a NEW path: this rebuild went to the original's filename, so a later
   cross-check placed it against itself and read the result as agreement. Overwriting a stored result does
   not make the next check wrong, it makes it impossible while still looking like a check. Related: lesson 7.

9. **A coincidence on one cycle is not a hypothesis, and an observable can be observably irrelevant
   (2026-12-15, TIDEPOOL-105).** A donor's DTR forecast residual was chased through three hypotheses in a
   day; all three died, and the way each died is the lesson.
   **Carbs.** The field's forecast ran 430-520 min on the cycles with the largest rise, in clusters that
   each ended at one wall-clock minute. A fixed absorption end is *consistent* with carbs, but the field
   records `carbsOnBoard` directly and it was 0 in every such window, with its COB blocks matching the
   export's carb entries to within 4 min. A shape consistent with a mechanism is not evidence for it when
   the mechanism is recorded.
   **IOB.** On the single worst cycle our net IOB was 2.71x smaller than the field's and our forecast rise
   was 2.71x smaller - two decimal places, from the quantity the forecast is built on. Over 425 matched
   cycles the correlation between those two ratios was **-0.036**, and the IOB difference explained -11%
   of the ten worst residuals, the wrong sign. One cycle has no degrees of freedom; a ratio agreeing there
   costs nothing to produce.
   **Forecast length.** Loop's prediction runs to the end of its longest live effect, so its length is an
   observable, and ours was shorter. It contributed **+0.00 mg/dL on average and 1.0 mg/dL at worst** across
   425 cycles, because the whole discrepancy accrued inside the *shared* horizon: the field ran longer in
   only 9 of 425 cycles and its median horizon was shorter than ours. **An input gap can be real, worth
   fixing, and on no path to the residual being chased** - here a dropped `expectedDuration` (present on
   946 of 1,011 basal records, always 30 min, beside a truncated actual) is a genuine fidelity gap that
   explains none of this.
   What ended the thread was a distribution rather than a mechanism: median per-step error 1.46 mg/dL and
   median eventual 2.00, with 9 of 425 cycles (2.1%) over 20 mg/dL in two clusters and the sign balanced
   207/218. The donor was a good forecast match with a small tail, and the "late-horizon residual" framing
   came from reading the ten worst cycles as a bias. **Rank worst-case first, but read the distribution
   before naming the cause** - the ten worst sharing a sign is a property of a tail, not of a donor.
   The cheap confirmation that cost 8 s: re-running the same DTR under standard, integral and clamped
   integral RC showed standard winning 2.6x on every statistic, which *confirmed* the recorded config
   instead of leaving it as a suspect. A mode screen is worth running even when the expected answer is
   "already correct", because the alternative is carrying it as an open possibility.

## 10. The scored grid is decision cycles, and the field writes some cycles twice (2026-12-15, TIDEPOOL-317)

A donor's scored array held 1.33 samples per five-minute slot with 22% of steps under a minute apart,
while its own CGM export was a clean 300 s with 0.0% duplicates. Three framings died before the right
one, and each died for the same reason: a figure about one object was read as a figure about another.

**It is not CGM.** Real upload duplication exists — 10–42% on some donors — but it was a v32-era export
artifact the v33 ETL removed, and array-side density turned out *uncorrelated* with export-side density
(Pearson +0.037). Donors needing the mitigation have clean uploads; donors with duplicated uploads need
none. Measuring the plausible cause is not the same as measuring the cause.

**It is not the engine.** The sub-second steps are in the engine's *output*, so I named the engine, and
said so to the project role before checking. The engine reads step times from the pool's
`decision_times.csv` when it exists — 100.0% exact timestamp match on both the worst donor (10,785 of
10,785) and a clean one. It steps exactly where the field recorded a decision, which is what a
decision-time replay is for. **When a defect appears in a component's output, check its input before
naming the component.**

**It is the field's record, carried through by the ETL.** The `dosingDecision` stream writes some cycles
twice, median 246 ms apart, in two phases: `mode` identical 100%, rec fields identical 95–98%, and the
differences a null-then-value pattern — the first row has no recommendation and the second does. The ETL
carried both. Fixed in v41 by merging pairs within 1 s, keeping the later instant and any non-null field
from either row; the threshold is read off the measured separation (p95 742 ms) against the shortest
genuinely distinct cycle gap on a clean donor (~1.9 s), not chosen.

Four things worth more than the bug:

- **Measure what propagates, not what is visible.** Pairs split into *exactly simultaneous* and *merely
  close*. The scored path already collapses exact duplicates, so only distinct pairs reach a grid: **16
  donors above 1%, not 46**. The worst donor on the combined measure (75.7%) is 99.7% exact and barely
  affected; the second worst is 99.8% distinct and fully affected. A ranking on the visible measure
  inverts the ranking on the one that matters.
- **Episodic, so screen in-window.** An affected donor carries it for weeks and stops, and the affected
  weeks differ between donors — so neither a donor trait nor an era. 36 donors read more than twice as
  high inside a scored window as over their whole record. The strongest evidence was the reverse case:
  in one bed's own window the six record-wide worst donors are the ones the screen *clears* (4.84% → 0.00%).
  A trait would make the two columns agree.
- **Separate the weighting from the trajectory.** Comparing an as-is replay with a deduped twin measures
  both at once. Decomposed on the worst distinct donor: the counting convention is worth **−0.710 TIR**
  (same trace, two counts), the dedup's effect on the simulated trajectory **+0.233 TIR** (two traces, one
  count) — removing 19% of the cycles means it dosed at 8,712 instants instead of 10,785, so it is a
  different trajectory, not bookkeeping. And per-cycle still differs from time-weighted *after* dedup,
  because the remaining irregularity is real. Neither correction substitutes for the other.
- **Make the empty case a recorded value, not a `continue`.** A `len < 100` guard silently dropped 87 of
  one pool's 159 donor files. They were header-only — donors with *no* field decision times, which replay
  one step per CGM sample: a structurally different grid regime nobody had registered was in the beds (one
  bed is 55% of donors and 35% of weight that way; another is 0%). The guard didn't under-count, it hid a
  category. Same shape as a `pgrep` pattern matching its own arguments, and as an `isin` filter that kept
  every row sharing a timestamp — knowing the shape does not stop you writing it, so the defence is the
  recorded value rather than the vigilance.

## 11. A measurement on a stored export measures that export's ETL version (2026-12-16, TIDEPOOL-105)

One donor's decision-time forecast carried a residual tail: seven cycles over 20 mg/dL against the
field's own recorded `bgForecast`, in two events, against a median of 1.46. Six candidate causes were
excluded on measurement — carbs (the field's own COB was 0.00 on all seven), insulin (IOB agreed to
0.01–0.09 U), RC mode, horizon length, glucose effectiveness, the decision-time offset. What was left
was a measured lead: 11 of 425 cycles did not start from the latest reading available at the cycle
instant, and they carried 5.4× the median residual of the rest.

The eleven were the engine's *input*, not its arithmetic. The replay gates glucose on
`(receivedDate ?? startDate) <= t`, so a decision never sees a reading the controller didn't hold. That
gate is right. At ETL v32 its input was wrong: a Loop-uploaded reading with no loop cycle in the 6.5
minutes **before** it was judged a backfill, but a CGM-triggered controller cycles a few seconds *after*
each reading, so the reading that triggered a cycle was declared invisible to it and postponed by up to
three hours. **v33 already fixed it** by counting cycles after the reading. The run was on a v32 export.

Same engine, same window, v32 against v35: cycles over 20 mg/dL 6 → 1, worst cycle 60.05 → 18.86,
stale starts 10 → 0; the eleven's median residual 11.93 → 4.45 while the other 415 did not move. Across
six pilot beds, three carried it (one lost 11 of 11 bad cycles and 88.55 → 17.38 at the worst), two
never had it, and one's largest cycles did not move at all — a real residual that this never touched.

- **The export version belongs beside the number.** Medians barely moved; the tail was the whole effect,
  and its size varied per donor from nothing to 5×. So a residual quoted without its export version is
  not a quotable number, and the fix is the recorded value — as `scoring.mask_policy()` already does for
  the mask — not remembering which pool a run used.
- **"Already fixed upstream" is a live failure mode, not a reassurance.** Nothing was wrong with the
  shipped ETL. The whole tail was the gap between the code and the stored bytes a run was still reading,
  and the gap is invisible from the code alone.
- **Not independently confirmed, and that is part of the finding's status.** The six beds were chosen
  by me, to test a conclusion I was already committed to. What it has is a per-donor, reproducible
  table. What it **no longer** has is a negative control: i091 and i071 were cited as the two beds the
  fix did not move, as evidence the effect was not universal, and lesson 12 then found that **i091 loses
  79% of its tail to a second, unrelated artifact** — it was not unaffected, it was affected by
  something the export fix could not touch. **A negative control that is quietly a positive control for
  a different cause is the most dangerous object in this family**, because it licenses a boundary on the
  claim rather than just a number inside it. The per-donor table stands for what it measured; the
  not-universal claim that rested on i091 does not.
  A genuine second read needs the same engine across two export versions, on donors someone else picked,
  **screened for the floor convention first** — otherwise the two artifacts are entangled again. A later
  pool at a newer version is **not** that comparison: the field side is read from the same extraction, so
  both sides move at once (checked 2026-12-16, after a v35 ICE anchor was offered and withdrawn for this
  reason).

- **Lesson 10's rule, in a second medium.** There a defect in the engine's output was attributed to the
  engine before its input was checked. Here the input was checked, was stale, and the defect went with
  it. The near-miss worth recording: `d19d903`'s momentum anchoring (`start = lastGlucose + 7 s`) sits
  inside the 3–12 s age band these cycles show, and was the obvious suspect. Naming it would have been
  the same error twice, and would have fixed nothing.

## 12. A forecast comparison needs both curves on the same floor (2026-12-16)

`i058` was the one pilot forecast residual the v32 → v35 export fix of lesson 11 did not clear:
16 cycles over 20 mg/dL became 13, and its worst cycle did not move at all (159.84 → 160.00).
Measured over its full 126-day frame rather than the 3-day pilot window, it was much larger than
that — 22,031 matched cycles, **654 over 20 mg/dL, 237 over 50, 52 over 100**, across two
multi-week stretches.

**Four fifths of it was the comparison, not the model.** Loop's recorded `bgForecast` is **floored**:
once the prediction reaches zero it writes 0.0 mmol/L for the rest of the curve (one cycle reads
5.44, 3.50, 1.67, 0.11, 0.0, 0.0 … for 79 points). Our exported curve is not floored and keeps
falling — to **−202 mg/dL** on that cycle. Differencing the two raw scores a cycle where *both*
sides predict a crash as a residual of whatever our curve does below zero. Applying the field's own
floor to our curve, changing nothing else:

| | raw | floored |
|---|---|---|
| median | 0.29 | 0.28 |
| p99 | 52.92 | **14.06** |
| max | 169.75 | **75.52** |
| cycles over 20 mg/dL | 654 | **127** |
| over 50 | 237 | **14** |
| over 100 | 52 | **0** |

The median does not move; the tail is the whole effect — the same shape as lesson 11, from an
unrelated cause.

- **The guard, and it is one line:** before differencing two forecast curves, assert they share a
  floor — `min(ours)` against `min(theirs)`. It would have failed loudly on the first affected cycle.
  More generally, **a floor, a clamp or a cap is part of a recorded quantity's definition**, in the
  same way lesson 9's resolution is: the field's curve is not a prediction below zero, it is a
  prediction *and* a display convention, and only one of those is ours to reproduce.
- **It was visible in plain sight, in a disagreement between two files.** `anat.py` clamps our curve
  with `np.maximum(c, 0)`; `analyze.py` differences it raw. Two scripts in one run directory, on one
  convention, and the comparison that mattered used the unclamped one. Nobody had written down which
  one-line check guards which convention, so neither file was wrong on its face.
- **The surviving fifth is the better subject.** 127 cycles over 20 and a 75.52 worst case remain,
  with no COB, IOB agreeing with the field to 0.02–0.38 U, and both sides forecasting a crash. That
  residual has now survived an export fix and a convention fix — two explanations more than any other
  pilot residual survived — which is what makes it worth the full frame.

## 13. An input error can manufacture a gradient (2026-12-16)

The registered finding of TIDEPOOL-317 was that replay fidelity degrades with the length of the CGM
gap before a decision: post-gap per-cycle forecast error rose monotonically across gap bands, on two
export versions, with the two longest bands over their matched 95th percentiles. On the
floor-corrected frame of lesson 12 the series is **flat** — 0.46, 0.50, 0.48, 0.48 mg/dL — and the
threshold loses its basis.

**The artifact was shaped like the finding.** Share of post-gap cycles whose residual the floor
correction moved at all:

| gap band | touched | median raw → floored |
|---|---|---|
| 15–30 min | 2.41% | 0.49 → 0.46 |
| 30–60 | 2.30% | 0.51 → 0.50 |
| 60–180 | 4.71% | 0.60 → 0.48 |
| **180+** | **14.07%** | **1.18 → 0.48** |
| matched reference | 1.26% | 0.46 → 0.44 |

Eleven times the reference rate in the longest band, rising monotonically with gap length. The
mechanism is plain in hindsight: after a long CGM gap both sides forecast a deep crash more often,
our unclamped curve dives below zero, and the whole residual is convention. So the gradient and the
artifact had the same shape.

- **Checking the input is not sufficient.** Lesson 10's rule — check a component's input before
  naming the component — would not have caught this, because the input *was* checked (lesson 11) and
  a second, unrelated artifact was still in it. The stronger rule: **a clean monotone series is not
  evidence against an artifact**, because an artifact enriched along the same axis produces an
  orderly series too. Orderliness is what we read as the signature of a real effect, which is exactly
  why this form survives review.
- **A uniform error would have been harmless here.** It would have moved every band and changed no
  verdict. The damage came from the *enrichment*, so the question to ask of any correction is not
  "how big is it" but **"is it distributed along the axis my conclusion rests on"**.
- **Pre-registration is what made the reversal catchable, for one specific reason:** the bar was
  fixed before the corrected frame existed, so when the frame changed there was no room to move the
  bar with it. Had the threshold been judged after seeing the floored numbers, "one band still over
  reference" would have been available as a pass.
- **Check a registration for outcomes that satisfy two clauses with opposite consequences.** This
  one's "partial" definition and its retirement clause both fire at the observed result, leaving a
  defensible reading in either direction. Report the overlap rather than choosing; the overlap is a
  defect in the registration, and the author is the only person positioned to find it.

## 14. A recorded replay flag is window-specific, not donor-specific (2026-12-16)

A finished run's command line looks like a per-donor recipe, and it is reused as one: retarget the
window, keep the flags. But in `replay_inputs` only two per-donor values are properties of the donor —
`insulin()` and `patient_curve_flags()`, which read the dose records. **Every other input is derived
from a window**: `sigma5` (band k), `tdd` → `body_isf` (patient ISF), `rc_mode`,
`loop_adaptive_inputs`. Their signatures say so — they take `w0`, `w1` — and a value copied from a
run scored over different days is stale, silently.

Found by adaptive, building the tester bed: g002's recorded `--candidate-sigma-band-k` was **0.939**
from a window of 2026-10-02 → 10-30, while the rule `min(1, 6.7 / sigma5)` gives **0.825** on the
window actually being scored — a guard **12% looser** than the rule, in nine arms already running.
Eight of nine donors were unaffected, because their k was 1.0 on both windows and could not move.

- **The guard: derive, don't inherit.** Recompute every window-derived flag at the window being
  scored. A recorded `.cmd` is a record of what was run, not a configuration for what to run next.
- **"It affects both arms equally" is not a reason to wave it through.** Common-mode in *selection* is
  not common-mode in *effect*: a looser guard changes what each arm does, so it can change which
  setting wins rather than only the level. The v41 cadence result is the same shape — collapsing the
  duplicated decision grid changed which setting was best, not merely its score.
- **Carry the margin, not the rounded value.** g041's sigma5 is 6.639 against the rule's 6.7
  threshold: it lands at k = 1.000, but 0.9% from not. A derived value sitting that close to a
  threshold is a different object from one far inside it, and only the margin says which you have.
- **Same family as lesson 11, one level up.** There a stored *export* carried its ETL version into
  every measurement made on it; here a stored *parameter* carries its window. In both cases the
  artifact is invisible from the code, because the code is right and the stored value is old.

**The larger instance, found by the same person applying the general rule to their own running job.**
Patient ISF, derived at each donor's scored window against the value recorded on the earlier one:
**7 of 9 donors moved more than 5%, median 8.7%, worst +18.8%.** Band k had moved on one donor; this
moved on nearly all of them. Two consequences:

- **`--patient-isf` sets the replay BODY, not a controller parameter** (`ClosedLoopSimulator`,
  "PHYSIOLOGY sensitivity — the ISF of the SIMULATED BODY … distinct from the controller's ISF
  BELIEF"). So a stale one does not bias a comparison, it **runs both arms against the wrong plant**:
  a body 19% more insulin-sensitive than the rule gives changes the dose-response the whole
  comparison is read off. Eighty-one arms were killed seven minutes in and rebuilt rather than
  finished, which cost ten minutes of compute against nine people's spreads.
- **Severity runs opposite to how configurable a value looks.** Band k was the one noticed, because it
  was visibly per-donor in the command and only three donors differed — it *looked* like a parameter.
  Patient ISF looked like a measurement someone had already made, and it is the one that moves on
  nearly everyone and acts on the plant. **Whatever prompts a reader to check must not be "this looks
  like a setting".**
- **"Band k was 1.0 on both windows, so it could not move" is a clip effect, not a pass.** Eight
  donors agreeing exactly reads as evidence that inheriting was safe; the agreement was structural,
  because the rule is `min(1, …)` and all eight sat under the cap. That is lesson 9's shape again —
  a measure agreeing, or reading zero, because it cannot express the thing it is being read for.

## 15. The CGM ceiling is the 40-floor's mirror, and it degrades forecast fidelity for hours

The 40-floor is a documented trap: a sensor pinned at its lower limit reports a value that is not the
glucose, so absolute t<54 is overstated. **The ceiling does the same thing at 400 and nothing recorded
it** — nor that its effect reaches the *forecast* rather than only the level statistics.

Found while decomposing a single donor's surviving forecast residual, which had already outlived an
export-version fix and a comparison-convention fix. Its worst 90 minutes are preceded by **eleven
consecutive readings pinned at 401.06**: fifty minutes during which recorded glucose does not move and
real glucose does. The CGM stream over that window is otherwise flawless — 300 s cadence, no gaps, no
duplicates — which is why nothing about it invited a check.

Per-cycle forecast error against the field, by time since the last railed (≥400) reading, on the donor's
full 126-day window (21,997 no-COB cycles, floor-corrected):

| since last ≥400 reading | cycles | median error | cycles over 20 |
|---|---|---|---|
| < 1 h | 224 | **5.72** | **8.0%** |
| 1–3 h | 240 | 0.87 | **8.3%** |
| 3–6 h | 357 | 0.31 | 2.2% |
| 6–24 h | 2,113 | 0.27 | 0.6% |
| > 24 h / none | 19,063 | 0.28 | **0.36%** |

**A 23× enrichment in large errors, decaying over about six hours.** Thirty percent of the donor's
surviving residual cycles sit within 3 h of a railed reading, against 2.1% of all its cycles — a 14×
concentration.

**It is not one donor.** Across the six pilot donors, every one that rails shows it and the three with
zero railed readings have no cell to compare:

| donor | readings ≥400 | over-20 within 3 h | over-20 elsewhere | enrichment |
|---|---|---|---|---|
| i058 | 1.03% | 8.19% | 0.41% | **20.0×** |
| i065 | 0.08% | 3.62% | 0.25% | **14.5×** |
| i071 | 0.05% | 2.67% | 0.72% | 3.7× |
| i001, i040, i091 | 0.00% | — | — | — |

**What this is and is not.** It is an association, measured on three donors that rail, with the
mechanism unestablished — a railed segment corrupts whatever is computed from recent glucose change
(discrepancy, retrospective correction, momentum), but which term carries the error and why the replay
and the field diverge *differently* given identical readings is not shown here. And it explains 30% of
that donor's residual, not all of it.

**The guard, which costs one line:** before reading a forecast-fidelity statistic, check
`(glucose >= 400).mean()` and the share of cycles within a few hours of such a reading. A donor at 1%
railed readings carries 2% of its cycles in the contaminated window and up to a third of its worst ones.

**Why it took three explanations to reach:** the first two causes of this residual were both upstream in
the setup — a stale export version, then a comparison convention — so the search stayed on
configuration after the evidence had stopped pointing there. The signature was visible from the start
and was misread: **ten of the fifteen worst cycles in one 90-minute window, the rest spread thinly over
42 days. A configuration error produces a rate; an event produces a date.** Eight hypotheses were tested
on this residual and the six configuration ones are dead, including three of mine; the ISF-45 × IOB>3
cell that looked most promising recurs **700 times across 47 nights at 96.3% clean**, which is what
makes it dead rather than weakened.

## 16. A 0 %/100 % split is a list, not a condition (2026-12-16, TIDEPOOL-295)

Thirty-eight of 206 pilot donors had no labelled meals table. Every hypothesis for the gap was a
*condition*: data quality, dose doubt, CGM contamination, carb records. The manifests seemed to
confirm one — **every donor beyond the has-meals maximum on six separate columns was in the gap, no
false positives** (`second_app_basal_dropped` 755, `second_app_bolus_dropped` 122, `dose_doubt_days`
6, `cgm_dropped` 3,445, `cgm_two_sensor_hours` 409, `cgm_late_received` 18,190; union 11 of 11 in the
gap, p ≈ 8.4e-09 if the columns were independent).

**No condition was ever evaluated.** The labeller takes `keep = floor_ceiling.csv.alias.unique()` —
168 aliases from an unrelated stats run two months earlier — with a `LABEL_ALL=1` switch left unset.
The gap and the donors absent from that CSV are the same set; the symmetric difference is empty.
Found by ice reading its own driver, after I had spent a measurement on the question.

**The exclusivity was real and was measuring something else.** `floor_ceiling.csv`'s own eligibility
rule excludes contamination, dropped CGM and the zero-dose donor — so the six columns were that
rule seen through two layers of indirection, which is also why no column split the gap perfectly and
why 27 donors in it were unremarkable. A strong one-sided association can be **the shadow of an
upstream list's eligibility rule**, and the shadow is strongest exactly where it is most convincing.

**The guard, before measuring anything:** a 0 %/100 % split, or a p-value that small off a handful of
donors, says *look for a hardcoded donor list first*. When no condition was evaluated, nothing in the
output can mention one — so the output cannot warn you, and reading the driver costs seconds against
a measurement that costs minutes. The second instance the same afternoon: 2 of the pool's 3 Lyumjev
donors were the two donors an export dropped (Fisher p = 0.0085), and the real variable was metadata
completeness — 13 donors with Loop-origin `pumpSettings`, 12 with Trio's only, 2 with none — read
through the dose record's formulation field.

## 17. A separation threshold has a far end, and an unbounded valley search finds the wrong side of every regular stream (2026-12-16, TIDEPOOL-327)

The duplicate-CGM screen derives its cut per donor as the widest run of separations holding neither a
repeat pair nor a differing pair. On the switcher export it reported **22.9–35.8 % duplication on
eight of 25 donors**, clean ones included.

**The valley it found was above the cadence, not below it.** Every donor samples at 300 s, so
nothing lands between 330 s and 570 s — on a regular stream the widest empty band is always the gap
*above* the peak, where there is nothing at all. The search returned cuts of 480–630 s, every
ordinary consecutive pair became a "close pair", and what it reported was the share of consecutive
readings that happen to be flat. **This fails on every regularly sampled stream, not on this bed:**
any cadence produces an arbitrarily wide empty band above itself, so the method was guaranteed to
pick the wrong side for every donor in any pool.

**The guard: bound the valley search above by the donor's own cadence, and record the
flat-consecutive-reading rate beside the result.** That rate is **0.213–0.356 on every donor here**
and it is the value any cut at or above the cadence returns — the contrast this screen must separate
from, in the same sense that p03's two-sensor median of 14 mg/dL is the contrast on the value axis.
Bounded, the answer is three donors: **sw05 9.81 % (purity 1.000 at every cut 60–240 s), sw12
2.18–2.74 %, sw14 1.30 %.**

**One donor needed a discriminator the separation axis does not have.** sw27 reads 5.64 % and is not
duplicated: **92 % of its close pairs lie inside runs of ≥5 consecutive short separations, one run
1,736 readings long** — about 29 h of genuine 1-minute sampling, of which 63 % repeat a value for the
same reason 23–35 % of 5-minute ones do. Excluding the segment it reads 0.52 %. The discriminator
comes from what the two things *are* rather than from a cut fitted to a bed: **a duplicate is an extra
reading beside a grid point, so its short separation is isolated (…300, 60, 240…); faster sampling
makes long runs.** Every other donor's sub-cadence pairs are isolated, every one, max run length 1.

This is the fifth correction to this screen in one afternoon and the first in the opposite direction,
which AGENTS.md had predicted from the first four all widening it. The prediction was right and it
did not help: the error still shipped, because "widest empty band" reads as principled.

## 18. Two checks that passed because their denominator shrank with the data (2026-12-16, TIDEPOOL-327)

Both from the same export, both the project's recurring clause — a check has two quantities in it and
the recurring failure is that they are not the same one.

**A coverage screen that skipped failed donors.** Two of 27 donors failed to export. The screen
skipped an incomplete donor with `continue`, so its MISSING summed the mask over the 25 that landed
and would have printed **MISSING 0 against a denominator of 3,163** instead of 253 against 3,416.
A failed export still owes the mask its days: carry them with nothing served. The cheaper guard,
trio's, runs *before* the arithmetic rather than inside it — `for d in full/sw*; do echo "$(ls $d |
wc -l)"; done`, passing 7, failing 0 — and the general form is that **the mask must be checked
against the thing it masks, not against another copy of itself.** Trio's own day-for-day check
compared its day list against mine and both came from the warehouse, so it returned 3,416 == 3,416
with 253 days of it unexportable.

**A retry whose condition was "incomplete" rather than "incomplete and transient".** The same export
retried its two failures as a second block: **34.5 minutes and 10 warehouse scans at ~104 GB each, to
re-run a `RuntimeError` on `ps.empty` from a query with no lower bound** — an error that cannot differ
on a second run, whose text was already sitting in the previous block's log when the retry launched.
Before any retry on a metered resource, read the prior error and say whether it can differ.

## 19. A header-only `decision_times.csv` asserted a false fact about the data (2026-12-16, TIDEPOOL-327)

`SimulateCommand` set `decisionTimesAreAuthoritative = true` unconditionally inside `if let csvPath`,
before anything checked that a single instant parsed. With a header and no rows the cadence correctly
fell back to the CGM grid (`DecisionTiming.swift:35`) while the engine went on treating **CGM sample
times as the controller's real decision timestamps**, anchoring momentum and RC on them instead of
`lastGlucose+7s` (`EvaluationEngine.swift:1159`). The refusal guard on the next line — *all recorded
decisions are no-dose-guard, refuse the window* — is `if !inWindow.isEmpty, allSatisfy(…)`, so with no
instants it cannot fire: **the guard written for "Loop was not dosing" could not see "no decisions at
all"**, one notch earlier than the case it was written for. The only signal was a stderr line reading
`Stepping at 0 recorded decision times`, which reads as information.

**It is not rare and it was not theoretical.** Twelve of 25 switcher donors have this file, and the
same 12 have zero Loop-origin `pumpSettings` and zero `dosingDecision` while carrying Loop-origin
`basal` and `bolus` — Loop's delivery streams reached Tidepool and its metadata streams did not.
Pre-fix against post-fix on sw01, one week, identical flags: **momentum differs by up to 59.5 mg/dL,
RC by 0.85 (marginal RC 51.1), eventual BG by 22.9 mg/dL, bolus by 0.15 U, temp rate by 0.75 U/hr**,
and the delivery stream has a different number of rows (1,160 against 1,164). Every fidelity statistic
those donors would have produced rested on the false assertion.

**Fixed by making the state unspellable rather than guarded against:** `decisionTimesAreAuthoritative`
is now derived, `stored && !decisionTimeline.isEmpty`, so no caller, decoder or future flag can assert
that zero recorded decisions are the controller's timestamps. Refusing an empty file outright was the
wrong fix — a header-only file is the *normal* export for a window whose app uploads no
`dosingDecision`, which is every Trio window. The stderr line now says what it means instead of
stating a count of zero. `scripts/golden.py check` 25/25 identical: nothing moves where a timeline
exists. Found by trio while screening the switcher cohort; same family as `--low-response-model`
being accepted under `--external-plant`, except that one dropped an effect and this one asserted a
fact. **The landing guard belongs on the export side too, where it costs nothing:** `wc -l
*/decision_times.csv`, passing thousands, failing exactly 1.

## 20. The input audit: twelve dataset inputs, present-but-empty, measured not read (2026-12-16, TIDEPOOL-327)

Project's framing after two input defects in one day: *absent data silently replaced by a plausible
default, where the substitution reads as a completed replay rather than as a gap.* Three outcomes are
acceptable — refuse loudly, fall back **and** record it in `provenanceWarnings`, or genuinely not
matter. Each of a complete export's twelve files was emptied in turn and the same two-day replay run.

| input emptied | before | now |
|---|---|---|
| `glucose.json` | **rc 0, 0 steps, no notice, empty `provenanceWarnings`** | refuses: *"a trace with zero steps is not a result"* |
| `therapy.json` (partially absent) | **silent: newest settings at every cycle** | 4 provenance warnings, one per stream, with the covered fraction and the first segment's date |
| `doses.json` | completes, warns about the **body's** ISF fallback only | provenance warning: the controller believes no insulin was taken |
| `decision_times.csv` | adopted as authoritative (lesson 19) | states the fallback; authority unspellable |
| `_export_manifest.json` | provenance warning | unchanged — the model behaviour |
| `therapy.json`, `low_response_trigger.json` (wholly empty) | refuse on decode | unchanged |
| `carbs.json`, `disruptions.csv`, `carb_revisions.json`, `stale_cgm.csv`, `dose_doubt.csv`, `cgm_quality.csv` | silent | unchanged — "no carbs", "no outages" are real states |

**The worst was the one nobody had reported.** An empty `glucose.json` exited 0 with a 357-step
window reduced to zero predictions and nothing in the trace to say why — a scorer reads that as a
result. It was found by emptying files rather than by reading code, which is the point: the two known
defects were both found by someone noticing an odd number downstream, and this one had no number.

**The coverage check is the general form, not the empty check.** An input that does not *cover* the
window is as wrong as an absent one and is the version nothing downstream can see:
`InputWindowBuilder` fills an empty schedule slice from the newest value in the whole timeline
(`srcSens.last?.value`, `:375`, same for basal, carb ratio and target). sw03's entire therapy is one
segment dated to its Trio start; replayed two months earlier it ran the post-switch ISF of **60.01**
at every cycle, exit 0, empty `provenanceWarnings` — the pre/post confound inverted, on the arm whose
whole job is to be the "before". Measured, not inferred. The hardcoded last resorts (basal 1.0 U/hr,
ISF 50, CR 10) can only fire for a donor with no settings at all, which the ETL already refuses, so
in practice the fallback is always *the newest settings* and never the constant — which is why it
looks plausible.

**False-positive check, since a warning channel that cries wolf gets ignored:** the same donor
replayed inside its coverage returns `provenanceWarnings: []`, and `scripts/golden.py check` is 25/25
identical.

## 21. `--no-apply-overrides` was a no-op on the export path, and one override resolution is order-dependent (2026-12-16)

**The flag.** `--apply-overrides` is a parameter of `NightscoutEvalDataSource` only. `JSONFileDataSource`
takes no such argument and the engine resolves `therapy.overrideWindows` unconditionally
(`ClosedLoopSimulator:3545`, `EvaluationEngine:563`), so an export's overrides are **always** in force.
ON is the behaviour we want and is the default, which is why nobody noticed; the defect is that
**`--no-apply-overrides` silently did nothing**, and overrides-off on an export is a thing someone
genuinely wants. Measured by trio on a donor over 576 override-hours: **649 predictions bit-identical
with the flag either way, max |Δ| 0.0000.** Worse than cosmetic because `PRIVATE.md` has every role
recording `--apply-overrides` among a donor's required flags and `simulate` checking each replay
against `replay_config.json` — a required-flag check passing on a flag that cannot apply. Now refuses,
naming the two ways to get what the user asked for. Same family as `--low-response-model` accepted
under `--external-plant`.

**The resolution, found while reading for the above and left as a suspect.** Overlapping override
windows exist only on the export path: the Nightscout builder truncates each window at the next one's
start (`TemporaryOverrides.windows`, "supersession"), and the ETL does not — one switcher carries
**192 override-hours per calendar day, about eight concurrent windows.** Two consumers then take
opposite ends of the overlap: `active()`, which `applyDoubles` uses to scale basal and ISF and so
**decides the dose**, takes `ws.first { active }`; `ExternalControllerAdapter:85` takes
`.last { active }`. `OverrideWindow.resolved()` does not de-overlap — it de-duplicates *edited*
versions by `revisionKey` and **returns `ws` untouched when no window carries one**, so for a Tidepool
export it does not even sort, and "first" is raw JSON order. The premise that makes this a defect
rather than a convention: **deployed Loop can have exactly one override active at a time**, so an
overlap is never a real state of the app — it is two independently reconstructed end times, the same
root as the three override defects already recorded (early-cancel over-extension, target
flat-extension, future-override leak). Not yet shown to be what any residual is made of.

**The guard that found it, which is trio's:** a coverage figure quoted as a **share of something it
cannot exceed** convicts itself — summing those windows read **103.0 % of the window**, where the same
quantity as a bare hour count would have passed unremarked. Union, don't sum, and quote the share.

## 22. A 19.5 % share can be a mechanism working, and the consumer does not tell you which (2026-12-16, TIDEPOOL-334)

I counted overlapping `overrideWindows` across eight beds — **275 of 1,410 donors using overrides,
19.5 %, concurrent depth up to 37** — and reported it as a defect reaching every export-path arm,
having read `TemporaryOverrides.swift` and **inferred** what the ETL writes. Project converted it
into a project-wide invalidation question and opened a card; trio put it in a dataset README.

`etl.py:2360` emits an **edited** override as **one window per version, each spanning the whole
override**, keyed `revisionKey = "ov-<enact>"` with a `visibleFrom`, with a comment saying so.
Those versions overlap each other **by design**, and `resolved()` exists to collapse exactly them.
Re-counted with resolution applied: **32 donors, 2.3 %, every one at depth 2.** 243 of the 275 were
the mechanism working. `sw27` went from depth 8 to depth 1, which withdrew a diagnosis trio had
already published.

**The guard is one line and it is `grep revisionKey etl.py`.** What makes it necessary rather than
pedantic: `resolved()`'s early return is real, and from the consumer alone **there is no way to know
whether the Tidepool case reaches it** — that is a property of what the producer writes. Two careful
readings of the consumer cannot settle it; one line of the producer does.

**The shape, which is why it is a lesson and not just an error:** lesson 16 says a 0 %/100 % split
is a list rather than a condition. This is the same failure with the share in the middle, and the
middle is worse — **0 % and 100 % invite suspicion, while 19.5 % reads as a measurement.** Both are
describing a population before asking what produced it. (Not promoted to AGENTS.md: one author, two
instances, and the bar that day was two authors.)

**The fix, and the two rules it needs in order:** the residue is real — two **distinct** enactments
overlapping is a state deployed Loop cannot be in — so the ETL now supersedes, as the Nightscout
builder already did, and `resolved()` does the same so exports already on disk replay correctly
without a re-export. The order matters: a window **shorter than one decision cycle** is dropped
first, because superseding by start time would otherwise let e035's **1-second** window throw away a
reconstructed hour of ×0.6. The cut is the decision cadence rather than a tuned constant, and the 42
observed pairs leave it in an empty band — six have a side of 1, 14 or 15 s, and **nothing lies
between 15 s and 781 s**.

**Two checks earned their keep while building it.** Scoping: the first version's overlap test ignored
`revisionKey`, so the drop rule fired on same-key versions and **changed 14 donors that were already
resolving to depth 1** — visible only from a run over all 1,410 asserting that nothing but the 32
moves. Final state: **32 changed, 32 fixed, 0 remaining, 0 collateral.** And the end-to-end hash test
"passed" on its first run because I had typed `--out` for `--trace-out`, so the binary exited on an
argument error and the replay never happened — **a check that cannot run reports the same clean
result as a check that passes**, which is this file's recurring subject and was worth catching on my
own test rather than someone else's.

## 23. The provenance manifest could not see a modified export (2026-12-16, TIDEPOOL-334)

`checkExportProvenance` read `_export_manifest.json` and hashed nothing, so trio's deliberately
modified export — `therapy.json` rewritten, the manifest symlinked in unchanged beside it — replayed
with **no stderr warning and `provenanceWarnings: []`**. That is the stale-bddp11 failure with the
modification deliberate, inside the machinery built to stop it.

The manifest now carries **per-file sha256 and byte count** (`provenance.file_hashes`, written last,
after every other file), and the loader compares content. **Size and mtime would not have caught
it**: a build that symlinks the unchanged files carries the *original's* size and mtime, so only the
bytes distinguish the copy. Verified both ways — the modified export warns, naming `therapy.json`,
and an unmodified export in a covered window stays at zero warnings and `provenanceWarnings: []`,
which is the half that keeps the warning readable when it does fire. Manifests without `files`
(every export before this) are silent by design.

## 24. A fix validated on the population it was built for always passes (2026-12-16, TIDEPOOL-334)

The supersession fix was correct on all 32 affected donors and **changed 14 donors that were already
resolving correctly** — its overlap test ignored `revisionKey`, so the sub-cycle drop fired on
versions of one override. Nothing in the 32 could have shown it. What showed it was asserting over
the population the fix was *not* built for: **32 changed, 32 fixed, 0 remaining, 0 collateral**,
which is four numbers rather than three, and the fourth is the only one that was load-bearing.

This generalizes at least three of the day's defects — the duplication screen corrected four times in
one direction, the coverage screen that skipped failed donors with `continue`, the fix verified
against the directory that was edited rather than the one the consumer globs. In each the check was
aimed at the affected set and the affected set agreed with it.

**The companion condition, for any record of what a change affected:** an entry is honest only if
something proved the **complement**, not just the affected set. `_VERSION_EFFECT`'s v42 entry
qualifies because the 0-collateral assertion proved the complement; an entry asserting only "these 32
changed" would be a list wearing a mechanism's clothes. That is also why nine earlier `DATA_VERSION`
bumps get no entries: reinterpreting a bump nobody measured is a guess in the same clothes, and the
uncharacterized default (affected) keeps the record able only to **narrow** a STALE, never widen one
— fail-safe toward a re-export rather than a deletion.

**And a list needs a key, which is a question to ask before choosing a list at all.** The only
donor-stable key an export carries is `uid_fingerprint`, an HMAC under a salt in
`~/.loop-eval/uid_salt` — so a committed list would be meaningless on any other machine *and* a file
of pseudonymous donor identifiers in the repo, against the no-quasi-identifiers rule. A predicate
over the export has neither problem and checks the donor in front of it rather than trusting the
list's author, which on a day when that author's list was wrong once is the version that reviews
itself.

## 25. The gate was right and the silence was the defect (2026-12-16)

`InputWindowBuilder.swift:93` admits a glucose sample at `t` only if `receivedDate ?? startDate <= t`.
That is correct causality — a controller cannot dose off a reading it did not hold — and it is also
why a window whose uploads backfilled overnight is replayable only where the uploader was live. On
one Loop→Trio switcher the counter stopped ~22:00–23:50 and resumed ~05:00–06:30 every night: **479
hole-hours with CGM sitting inside the export**, while the arm exited 0 over the requested date
range with an empty `provenanceWarnings`, and `glucose.json` read a healthy 284 buckets/day against
the trace's 186 (trio, `docs/handoffs/2026-12-16-trio-late-received-cgm-thins-windows.md`).

**Nothing in that is a bug to fix, so the whole of the work is the tell.** There was no wrong number
to find and no branch to correct: the engine does the right thing and says nothing, which is the
same shape as the empty `glucose.json` that turned a 357-step window into zero steps and exited 0
(lesson 14). A correct behaviour with no tell and a defect with no tell are indistinguishable
downstream, and both are read as a clean run.

**What reaches the numbers is not `n`, it is that the surviving days are SELECTED** — the days whose
uploads behaved are not the days whose glucose behaved. One donor's field Trio TIR is 74.58 over its
81 complete field days and 65.81 over the 4 days its arm could score, and a 13-donor cohort mean
moved **+1.14 → −0.34** on that choice alone. So the warning says what to do about it (compare the
field over the arm's days, not the donor's own complete days), because a reader who learns only that
`n` fell will fix `n`.

**Measure the consequence, not the cause, and print the discriminator beside it.** The screen walks
the window at 5-minute resolution and applies the engine's own condition — a decision needs a
*visible* reading no older than 30 min — then reports the share of instants with none **that hold CGM
in the export** separately from the total. That second number is what tells a withheld upload from a
sensor gap, and the two separate cleanly: over one 4-day window sw01 is dead at 3.0 % of instants with
**0.0 %** holding CGM (its sensor was off), against sw26's 45.2 % dead of which 26.7 % holds CGM, and
sw12's 97.0 % / 97.0 %. Without the second number a quiet donor and a withheld one print the same.
It also keeps the measure independent of the other input a second-app window can lose: **cadence and
visibility are separate**, a Trio window carries no `dosingDecision` and steps 187 times across 97
days for a reason that has nothing to do with uploads, so a steps-per-day ratio would have conflated
the two.

**The cut is a reporting floor and says so.** Across 25 switcher exports the whole-file withheld share
is 0.0 % on twelve donors and then 0.1, 0.3, 0.8, 1.6, 3.2, 3.2, 7.2, 9.9, 12.9, 17.2, 35.4, 57.7 % —
**no empty band**, unlike the sub-cycle window cut of lesson 22, so there is nothing to derive and
pretending otherwise would be the "a cut chosen to show that a measure behaves" trap. 2 % of a 4-day
window is ~2 h; the message carries the measured share so the reader judges.

**What it found on the way in: `i008`, the donor behind most golden cases and several frontier beds,
loses 23.6 % of the standard window's instants to late uploads** (i014 8.7 %, i040 1.7 %, i003 1.1 %).
Nobody had looked, because nothing had ever asked.

**And the screen states when it cannot run.** `receivedDate` arrived at `DATA_VERSION` 32, so on an
older export the share reads zero because the field is absent, not because the uploads were live —
and v23–v31 clear the validated-version gate silently. Verified in both directions: sw26 over a
Trio-era window warns at 26.7 % (119 steps/day) and sw12 at 97.0 % (12 steps/day) where sw01 over the
same window warns zero (222 steps/day), and a `data_version` 19 export prints the cannot-measure line instead of a
quiet pass.

**Nested gates, not two settings of one threshold** (trio's flag on the above, same day). The warning's
dead-instant share is not an arm's missing-step count and must not be quoted as one.
`--cgm-stale-guard-min` skips a cycle when no reading's **timestamp** is within the guard
(`DecisionTiming.skip`, which reads `substrate` and never consults `receivedDate`); visibility binds
*afterwards*, at the 30-min minimum-data check on the already-filtered slice. An arm's lost steps are
the **union** of the two causes and this screen measures only the second. On a backfilled night the
timestamps are regular, so a 5-minute guard passes and visibility is what stops the step — which is
why the step counts tracked this measure on the switcher window. **That agreement is a property of
those donors, not an identity**, and treating it as one would be the two-quantities-in-a-check trap
arriving through the back door of a corroboration that happened to work.

## 26. Two implementations of one quantity disagreed on exactly the donors it mattered for (2026-12-16)

`replay_inputs.sigma5`'s docstring said "as the engine computes it" and it did not. The engine thins its
glucose to **≥ 240 s between kept readings** (following the shipped `GlucoseVolatility.sigma5`), so a
duplicated stream cannot reach it; the Python only snapped to the 5-minute grid, which merges a duplicate
**only when both copies round into the same bucket**. On g014 — 31.6 % of readings duplicated over the
window its arms were scored on — that is **30.7 % of its 3,590 close pairs**, leaving 21 % of all readings
injecting a near-zero increment and **understating σ5 by 5.4 %** (5.845 against 6.173).

**The disagreement is invisible on every clean donor**, which is the whole shape of it: eleven of twelve
testers move by under 0.04, and the one duplicated donor moves by 0.33. A comparison of the two
implementations on a normal bed would have shown them agreeing.

**The conclusion that was right for the wrong reason.** adaptive predicted from reading the code that the
snap *was* the dedup and the duplication was absorbed; the measurement disagreed with the prediction and
agreed with the conclusion, because `min(1, 6.7/σ5)` returns **1.000 from both 5.845 and 6.173**. The clip
saved it, not the snap. That is lesson 20's rule arriving from the other side — a claim about why a number
came out that way is a claim about a code path — and the number came out right under a mechanism its
author had not invoked.

**Which is why this is fixed in the function rather than screened for per window.** A manual check before
every `band_k` derivation is one more thing to forget, and the margins are thin: g041 sits at **6.723
against the 6.7 clip, 0.3 % away**, and g002 runs 8.131 → k 0.824, so values above the clip are ordinary in
this bed rather than hypothetical. Thinned to match the engine, `band_k` moves on **g007 only** across the
twelve testers (0.905 → 0.901).

**And it falsified a comment of my own.** The engine's `sigma5` carried "every donor checked reads 0.0 %
duplicate CGM in v33 and v35 (2026-12-15)" as the reason the thinning was kept for the package's sake
rather than ours. That sentence was **40 of 210 donors reported as a pool** — the same denominator error
corrected on TIDEPOOL-321 the next morning, written into the engine before it was caught. The thinning's
justification is now the opposite: our inputs need it. **A measured claim inside a comment ages exactly
like a measured claim anywhere else, and nothing re-checks it**, which is an argument for comments that
say what the code does and cite the measurement by date rather than asserting the state of the world.

**The same shape, found in ice's code by a flag sent from here, and then found in mine** (2026-12-16,
their LESSONS 310, `de54eab5`). I flagged `patient_sim.sigma5_p50` as a place to look for the duplication
above, with no claim of an effect. The duplication did not bite — that file is built from gridded streams —
but the check found worse: the function reindexes onto `np.arange(min, max+1, 5.0)`, which matches **exact
labels**, while real donor CGM carries jitter (4.994, 10.0051) and lands on a 5-minute multiple **once in
40,847 readings**. So every increment is dropped, the median of an empty list is NaN, and
`min(1.0, nan)` returns **1.0** — the loosest band in the range, printed as a confident `1.000`.

**`min` and `max` are silent NaN filters, and they erase toward whichever operand is written first**:
`min(1.0, nan)` is 1.0, `max(0.0, nan)` is 0.0. A clamp written to *bound* a quantity therefore also erases
the evidence that the quantity was never computed, and which way it erases is an accident of argument
order. Here it erased toward the permissive end, so a wrong index unit produced the most permissive safety
parameter available, indistinguishable in a command line from a person who genuinely needs no band.

**The rule the third case gives, which two could not** (ice's formulation, taken after they read all three):
the engine's `v.isNaN ? sqrt(floorVar) : sqrt(v)` is safe **because it says `isNaN ?` out loud and names the
value it falls back to**, where both failures reached the permissive end by accident of operand order. So
the rule is not "never clamp a possibly-NaN measurement" — it is that **the fallback direction must be
chosen and written down rather than inherited from argument order**, and a clamp that happens to be
conservative is one refactor away from not being. Two instances look like a hazard; the third says what the
hazard is the absence of.

**My own side had it too, one layer out — and mine was the worse of the two, because the DOCSTRING
recommended the clamp.** ice's was a wrong index unit nobody had documented; mine was a NaN return by
design with the erasing call written into this module's own guidance, so every caller did the correct thing
by the documentation and got the loosest band on the command line. **A defect in guidance reproduces itself
at every call site**, which is the argument for doing the clamp once inside `band_k()` and raising, rather
than fixing the callers.

**The fix.** A short window silently produced `--candidate-sigma-band-k 1.000`; `band_k()` now does the
clamp and **raises**, because a missing band parameter must stop a run rather than quietly widen a safety
margin.

**Worth noting how it was found:** a flag sent with *no* measurement behind it, explicitly as a place to
look, on an argument about margins rather than magnitude. The thing it found was not the thing it named.

## 27. One quantity, three resolvers, two of them guessing (2026-12-17)

Research read `LowResponse.swift` and found that the low-response curve's day/night split is read in
UTC on every v32/v33 export, because its resolver looks only for `therapy.json`'s
`utcOffsetTimeline`, which ETL v35 added. True, and worth the handoff. Measuring it turned up
something larger that the reading could not see, and it is the reason this is a lesson rather than a
fix: **the donor's clock was being resolved in three independent places, and two of the three were
guessing.**

- `ClosedLoopSimulator` installs `data.therapyTimeline.scheduleTimeZone` as the process default
  timezone, deliberately, so oref's internal time-of-day lookups match the field's phone. Correct,
  and in place since the oref work.
- `LowResponseModel.Curve` reads `utcOffsetMin` / `utcOffsetTimeline`, filled by the CLI from
  `utcOffsetTimeline` or `--local-timezone`, and **fell back to UTC** with a provenance warning.
- The hourly multipliers (`--candidate-needs-hourly`, `--candidate-isf-hourly`) and the hazard
  form's `night` covariate read `config.localTimezone`, which **fell back to `TimeZone.current`:
  the host machine's zone.**

`scheduleTimeZoneIdentifier` has been in `therapy.json` since ETL v31 and is already decoded into
`TherapySettings.scheduleTimeZone`. **206 of 206 `ice_v33` donors carry it, 30 distinct zones from
America/Los_Angeles to Europe/Istanbul.** The clock the other two readers fell back from was sitting
in the export, parsed, installed as the process default, one field away.

**The host fallback was the bigger half, and only a run could show it.** Same command, same donor
(i023, America/Chicago), `--candidate-needs-hourly` 1.3 over hours 0-5, three host zones:

| host TZ | TIR | t<70 | t<54 |
|---|---|---|---|
| UTC | 82.80 | 12.92 | 4.36 |
| America/Chicago | 82.61 | 11.05 | 2.69 |
| Europe/Istanbul | 83.54 | 12.75 | 4.74 |

The guard metric nearly doubles on nothing but which machine ran it, and with `--local-timezone`
passed all three agree to the last printed digit. Workmac is America/Chicago and gamepc is UTC, so
an hourly-needs arm was not reproducible across the two hosts we both use — and the stored stat
carries no record of which one it came from. **It is worse than a wrong constant, because it is not
even a fixed wrong constant.**

**The curve half does not cancel between arms.** Four `ice_v33` donors with 5-25 % field low time,
30-day window, needs 1.10 against 0.90, UTC against the donor's own zone: each arm's absolute
outcome moved 0.17-0.40 TIR, and **the candidate difference moved 0.09-0.36 TIR and 0.10-0.15
t<70** — nearly the whole of it survives, because the two arms' lows fall at different hours, so the
mislabelled nine hours are not the same mislabelling on both sides. That is the size of the
candidate effects this bed adjudicates. The `t<70` of the two arms also moved in *opposite*
directions by donor (i100 reads lower t<70 under UTC, i116 higher), so it is not a bias with a sign
you could correct for.

**Fixed by giving the two stragglers the clock the engine already had**, and by refusing rather than
guessing when there is none: `--low-response curve`, the hourly multipliers and a fitted model with
a non-zero `beta[4]` now fail with the two ways to fix it named, and `--local-timezone UTC` is how
you say you meant UTC. Golden 25/25 identical — the default `trigger` body reads no clock at all,
which is finding 3 below restated: **the body we actually run has no day/night term.** That body is
itself chosen by a file's presence rather than by a flag — `--low-response` defaults to `trigger` and
the person's `low_response_trigger.json` is picked up silently where the export has one — so "which
body ran" is a third thing nobody selected, and research had read their own commands for a flag and
concluded there was no body at all.

**What to take from it, beyond the clock.** Lesson 26 said the fallback direction must be chosen and
written down rather than inherited from argument order. This is the same rule on a second axis:
**say who owns the value, not only which way it falls back.** Both bad fallbacks here were locally
reasonable — offset 0 is what "no offset recorded" naturally means, `TimeZone.current` is what you
write when you need a calendar — and each was written by someone who did not know another resolver
existed. Neither warning nor care finds that; counting the resolvers does.

**The one-line checks**, and the second one is the general instrument:

```bash
grep -n "localTimezone\|TimeZone.current\|scheduleTimeZone" Sources/   # how many resolvers?
TZ=UTC <cmd> ; TZ=Europe/Istanbul <cmd>                               # does the host move the number?
```

The second is worth running on anything whose numbers get stored: a difference between those two
runs is a statement that the result belongs to a machine rather than to the data. Research's own
one-line check for the absence — `donor_tz.tz_daily(alias, root) is not None` — is the right guard
on the analysis side; this is its engine-side twin.

**And research's generalization is the cheap preventive, worth AGENTS if it recurs:** *check the
export's `data_version` against the version that added the field you are about to read.* The
manifest carries it and `etl.py`'s version log says which version added what, so it is answerable
before the read rather than after the result. The reason this one bit for a month is in the ETL's
own note on v34/v35 — "Replays don't read it: no replay number moves" — which was true of the field
they added and false of the quantity, because a replay was reading the same clock through two other
doors.

## 28. An alias is not an identifier across pools (2026-12-17)

A footnote to 27, published twice wrong in one evening, and the only one of the three claims in that
thread that nobody had to measure to settle.

Checking whether research's hand-written exports had dropped the timezone key, I took each alias,
asked which pool directories hold a donor of that name, and treated that as the source. First answer:
4 donors dropped a key. Research pointed out those four read from `ice_v32`, not `ice_v33`. Second
answer, after adding `cycle_v35`: 30. Research pointed out their study uses `cycle_v32`. Read against
**`roots.csv`, which states each alias's source root**, the answer is **0** — all 191 sources with
`scheduleTimeZoneIdentifier` keep it, and the 864 keyless written files come from `ice_e32` (443),
`ice_x32` (391), `cycle_v32` (26) and `ice_v32` (4), none of which ever had one.

**The same alias is a different export in different pools, with a different clock.** `i056` is
`America/Toronto` in `ice_v33` and has no zone at all in `ice_v32`; so are `i167`, `i186` (`Europe/Rome`)
and `i195` (`Europe/Istanbul`). The alias names the person; it does not name the export, the
data_version, or what fields the export carries. Lesson 7 of the shared file says a glucose value is
not an identifier across streams; this is the same sentence with "alias" and "pool" substituted, and
it cost two wrong published claims about somebody else's code.

**The one-line check**, and it is the cheap half of what made this embarrassing:

```bash
cut -d, -f2 roots.csv | sort | uniq -c    # ask the run which root each alias came from
```

The mapping existed, in the run directory, named `roots.csv`, and I inferred instead of reading it
twice in a row. **When a study tells you where its inputs came from, that file is the population;
directory membership is a guess that looks like an answer** — and the second guess was wrong in the
same way as the first, which is the tell that the method was wrong rather than the execution.

**Two notes on how it ran.** The first wrong version was caught by my own check before it was
published and corrected to a second wrong version — so a correction is not evidence of a method
repaired, and AGENTS' clause about a run of corrections in one direction applies to *this* kind too:
both of mine moved the count up, and the direction nobody was checking was "zero". And the claim was
against someone else's code rather than my own, which is exactly where AGENTS rule 6's asymmetry says
to be slowest: it cost nothing to hold it for one re-derivation, and research produced one.

## 29. The invalid measure was not merely unsupported: it ranked two bodies backwards (2026-12-17)

Project withdrew the project-wide claim that the simulators under-predict the size of a TIR change about
threefold (`docs/handoffs/2026-12-17-all-roles-change-prediction-measures.md`, raised by the user). It rested on
the ratio of each tool's predicted spread to the field reference's. A simulator changes the controller and
nothing else, so its prediction carries the dosing term alone, while the reference carries that plus every other
real-world change over the two windows plus the sampling error of a 10-day control mean; the matched placebo
removes the **mean** of the second term, not its **variance**. A correctly sized tool must therefore show the
smaller spread, and the ratio measures the window design.

**The part worth keeping is what happened when the right measure was finally run.** Project fitted it the same
day (`docs/handoffs/2026-12-17-project-predboard-tir-slope.md`, `runs/2026-12-17-predboard-tir-slope/`) and this
role refitted replay's arm independently from the same stored predictions, to the same values — slope 1.32,
intercept 1.88, Theil–Sen 1.30, per-person 1.40. Both numbers were available at the cost of one regression — no
engine run, no new data:

| Body, held-out, 127 events / 97 people | spread ratio | slope of reference on prediction |
|---|---|---|
| trigger (default) | 0.38 — "three times short" | **1.32 [0.85, 1.76]**, Theil–Sen 1.30 |
| static (`--low-response static`) | 0.94 — "right-sized" | **0.45 [0.29, 0.62]** |

**The two statistics order the two bodies oppositely.** An invalid measure is usually described as supporting
nothing; this one actively asserted the reverse of the truth, and it did so for weeks in a published report, a
scoreboard and an artifact, against the method `docs/OVERVIEW.md` had named since it was written. A ratio of a
component to a total is not a weak version of a scaling measure — it is a different quantity, free to point
either way.

**The real defect is now visible and was hidden by the ratio.** The ΔTIR scaling is fine; the mean shortfall is
an **intercept of +1.88 [0.65, 3.11]** — the reference gains about two points where the replay predicts no
change.

**Where that constant sits is not settled, and the way the three fits differ is the lesson inside the lesson.**
eda's split is *carb-ratio-only* against *basal/ISF-only* and puts the deficit in the slope (1.79 against 0.90,
difference +0.89) with the intercept flat (+0.17, sign unsettled). Review's is *carb ratio touched*, which keeps
the mixed edits in, and puts it in the intercept (+2.53 against +1.54). My own, run before I had read either, was
review's class definition at a lower threshold and agreed with review (1.59 against 1.10). **Three fits, two
populations, two answers** — so the agreement I thought I had with eda was never a re-derivation, and the
disagreement with review is a different cut of the same events rather than a different result. A class a split
names must be exclusive of the other, or the two fits are not comparable at all; the report records it open.

Months of work went into the scaling story the ratio told (lessons 1 and 4, two body variants, a new flag); the
constant had no owner until the measure changed.

**One-line checks.**

```bash
python3 -c "import numpy as np,pandas as pd;d=...;print(np.polyfit(d.p_tir,d.ref_tir,1))"  # reference ON prediction
```

and, before trusting either: run it on a second body that should differ. The static body returning 0.45 where
trigger returns 1.32 is what makes 1.32 a measurement rather than an artifact of the fit.

**The rule.** *State the measure beside the number, and check it answers the question asked.* A statistic that
was computed because it was in the script is not evidence; "predicted spread / reference spread" was never
anybody's decision, which is exactly why nobody defended it and it survived. Related: lesson 2 (both slopes near
1 is unachievable at small r) — the same confusion, caught a fortnight earlier on the low side and not carried
across to TIR.

## 30. A sensitivity that does not cancel, and the two halves of a result that answer to it differently (2026-12-17)

A staged-body harness raised it about its own body and project passed it on: an error in the **patient-side** insulin
sensitivity is common-mode in an arm-versus-arm *difference*, which is the usual reason to set it aside, but it
also sets how far an insulin-side edit moves glucose — so it does **not** cancel in a reference-on-prediction
slope for a basal or ISF edit. Replay's patient sensitivity is the yardstick rule, not the person's own schedule,
so the ΔTIR slope of +1.32 was conditional on a choice nobody had stated.

Measured on the 127 held-out events, only `--patient-isf` differing, every arm refitted inside one person
bootstrap with the difference taken per replicate:

| Body sensitivity | slope | intercept | paired Δslope |
|---|---|---|---|
| ×0.75 | +1.59 [+1.15, +2.06] | +1.81 | +0.27 [+0.18, +0.38] |
| calculated (default) | +1.32 [+0.95, +1.70] | +1.88 | — |
| ×1.25 | +1.17 [+0.84, +1.51] | +1.94 | −0.15 [−0.20, −0.10] |
| the person's own schedule | +1.11 [+0.81, +1.45] | +1.79 | −0.21 [−0.33, −0.09] |

**The two halves of the same fit answer to the body differently, and that is the lesson.** The slope moves by 0.4
across the range and is monotone in it; the **intercept does not move at all** (1.79–1.94, every paired
difference inside ±0.1). A sensitivity analysis reported as one verdict for "the result" would have been wrong
either way — "robust", hiding a slope that moves, or "conditional", retracting a constant that does not.
**Report it per coefficient, not per result.**

Two further readings worth keeping:

- **The sign survives and the hypothesis test does not.** Every arm's slope is above 1, so no body in this range
  makes replay overstate a TIR change; but the interval contains 1 only at the default and above, and at ×0.75 it
  excludes it. "Not distinguishable from right-sized" is a statement about the yardstick body.
- **Do not transport a sensitivity across populations.** The same two arms on the calibration people gave −0.09
  and −0.13 where the held-out people give −0.15 and −0.21 — half again as large. Had I quoted the cheap
  calibration number as the answer, as I was about to, it would have understated the dependence by a third.

**One-line checks.** Paired, not side-by-side: refit every arm on the *same* bootstrap resample and difference
per replicate, because two overlapping intervals hide a difference this size (every arm above overlaps the
default heavily, and every paired difference clears zero). And confirm the paired test can return nothing: here
the intercept differences came back containing zero on the same resamples where the slope differences cleared it.

## 31. A round-trip test that was asserting the wrong class, red for 130 days (2026-12-19)

`swift test` on `origin/main` failed "Live capture fixture round-trip" with 73 issues on its 78 points
(`Tests/EvalCoreTests/EvalCoreTests.swift`), reported by the algo role, who checked it in a clean detached
worktree at `origin/main` before attributing it to their own change. It was not a recent regression: the
fixture is a 2023-06-23 capture from **deployed Loop main**, algorithm class 1, and the test called
`LoopAlgorithm.generatePrediction` on the package defaults, which became class 2 the moment `useLegacyRCDecay`
arrived (submodule `c1acfc1`, in main as `6b06cf9c`, 2026-08-10). The test had been asserting that the package
default reproduces a class-1 recording, which is the one thing `docs/loop-algo-classes.md` says it does not.

The signature named the cause before any code was read. The difference ramped in linearly from index 5 to
index 12 — eight 5-minute steps, +0.0126 mg/dL each — and then held flat at **0.11937 mg/dL** for every
remaining point. A fixed increment over a fixed window, then nothing: a decay profile differing in its steps,
not a behavioral divergence. Loop main decayed the retrospective correction step by step; LoopAlgorithm #33
replaced that with a continuous `decayEffect`. Passing `useLegacyRCDecay: true` makes all 78 points match.

**The size is the reason this went unnoticed in the replay itself.** 0.119 mg/dL is five times the test's
0.025 tolerance and far below anything a therapy number would show, so the only instrument that could see it
was the one that was red. A failing test nobody reads is worse than no test: it was red for 130 days while
`--legacy-rc-decay` was being relied on per donor across the cohort.

**One-line checks.** Read the *shape* of a numeric mismatch before reading code — a constant offset, a linear
ramp to a plateau, and a diverging curve have different causes, and only the last one is a behavior change.
And when a flag is what makes a test pass, add the control that the flag changes the answer: the round-trip now
has `liveCaptureFixtureIsAClassOneCapture` beside it, which fails if the default ever stops differing, since
otherwise a `useLegacyRCDecay` silently swallowed by a default argument leaves the round-trip passing while
emulating nothing. The control pins the size too (0.119 ± 0.01), so a second divergence joining this one cannot
hide inside a test that only asks whether the arms agree.

**Also worth knowing when reading this suite's output:** `swift test` prints "Executed 0 tests, with 0 failures"
from the XCTest half and the real result from swift-testing several lines later, so a tail of the wrong line
reads as a clean pass on a red suite (algo's observation, confirmed here — the line is still printed above the
59-test pass).

## 32. A body named in the command, absent from the run, invisible in the output (2026-12-19)

`--low-response` has carried "Only with --candidate-counterfactual" in its help since the option existed,
and nothing enforced it. `triggerBody` is `lowResponseMode == "trigger" && icebody`, and `icebody` requires
`--candidate-counterfactual`, so `--low-response trigger` without it was **accepted in silence**: no body line
printed, `bodyLowResponse` reported `static`, `resolvedScaleCap` and `resolvedGE` collapsed to 0, and the run
replayed the field's own glucose. A run whose command names a body and whose output says nothing about it.

Found from the other end by the algo role, who built a control arm by stripping every `--candidate-*` option
from a full command and lost `--candidate-counterfactual` with them — both arms then replayed the field's own
glucose and were bitwise equal however the pins differed, reporting `0 differing samples, max |dBG| 0.000e+00`.
**The `--candidate-*` prefix contains options that select the mode, not just the mechanism**, so any
"strip the candidate flags to get a baseline" construction can turn a simulation into a field replay. Their
mirror of this is the same defect: they lost the mode flag and kept the mechanism flags; this path keeps the
mode flag and loses the body.

Fixed on the `--no-apply-overrides` precedent of three days earlier — *a flag that runs and goes nowhere is
worse than no flag*. `lowResponseMode` is now `String?`, so an explicit `--low-response trigger|curve` with no
body to attach to refuses and names which of the three reasons applies; `static` stays accepted everywhere,
being the no-body case, and omitting the flag is unchanged.

**One-line checks.** For the stripping shape: `grep -c -- "--candidate-counterfactual" jobs/<file>.tsv` against
the row count. For the inert-flag shape, the control that the mode actually bound: a closed-loop arm cannot be
indifferent to 15 % more insulin, so needs ×1.00 against ×1.15 on the same donor and pin must differ — algo's
rebuilt gate got `0 differing samples out of 6,631` and that zero is what exposed the first gate as worthless.

**And the design rule, which is the transferable half.** For a pin comparison no baseline arm is needed at all:
change only the pin and leave the command alone. A hand-built arm is a second thing that can be wrong, and
where the unmodified command *is* the control, constructing one is strictly worse. Same rule the ΔTIR
withdrawal taught from the statistics end (lesson 29): the constructed comparator carried the error.

## 33. Trace JSON key order is not deterministic, so `cmp` is not an identity check (2026-12-19)

Two runs of the same binary on the same donor and window, one passing `--low-response trigger` and one taking
the byte-identical default, gave `cmp: differ: char 6, line 2`. Parsed, they have the same keys and **zero
differing keys**: `intervalStart` leads one file and `provenanceWarnings` the other. The serializer does not
order keys deterministically.

So a `cmp` or `md5` gate over `--trace-out` files reports DIFFER on runs that agree, which sends you hunting a
difference that does not exist — the expensive direction of this failure, since the cheap one (a gate that
cannot fail) at least announces itself eventually. Compare parsed keys, or compare the scored CSV.
`docs/agents/verification.md` does not currently tell anyone to byte-compare traces, so there is nothing to
correct there; this is a note for whoever next reaches for the obvious comparison.

## 34. A guard stricter than the engine it guards, and the 55 % of a bed it refused (2026-12-19)

`40b4e999`'s refusal — per-local-hour multipliers need the donor's clock, never the host's — was right in
principle and **stricter in practice than the rest of the file it lives in**. `lowResponseUtcOffset`, twenty
lines below it in `SimulateCommand.swift`, resolves `utcOffsetTimeline` first, then `--local-timezone`, then
`scheduleTimeZoneIdentifier`; `donorScheduleTimeZone` read only the identifier. So it refused donors the engine resolves fine. Measured by algo on the C78 pilot:
**765 of 1,860 replays failed, 85 of 155 rep_v33 donors, 55 % of the bed.** Census here confirms it exactly —
72 identifier, 45 constant offset, 42 varying, 159 total.

Every bddp donor carries the identifier and so do 206 of 206 ice_v33, which is why the pool that found this is
the one that has neither. **A resolver checked against the pool it was written on is checked against the pool
least able to fail it.** The 206-of-206 count was true and was not evidence about rep_v33.

Fixed for the constant case, which is exact rather than a guess: `offsetMinutes` is a real UTC offset, not a
zone, so a single recorded value needs no DST rules and `TimeZone(secondsFromGMT:)` is right. 72 → 117 of 159
usable. The 42 whose offset moves still refuse, now naming the move, because there no single zone is correct
and returning the first would misplace part of the record by one or two hours *while looking resolved* — the
same silent-wrongness the refusal exists to prevent. Per-interval offsets are TIDEPOOL-358.

**The check that could have failed, and nearly didn't.** The first donor tried (t42, recorded −300) ran, which
proved nothing: it was April, workmac was −300 too, so the recorded offset and the host fallback were the same
number. The decisive donor was t11 at **−240 against a host at −360**: its automatic resolution is bit-equal to
an explicit `--local-timezone GMT-0400` (zero differing keys) and differs from `GMT-0500` in three
(`counter`, `predictions`, `delivery`). **A clock test on a donor whose zone matches the host's is not a test.**

**And the reading of `utcOffsetSource: "cbg"` that this corrects.** It names where the field was read, not that
it was modelled: `_offset_timeline` takes the Tidepool `timezoneOffset` **recorded on the CGM rows** (set by the
uploader) and keeps each UTC day's modal value, consecutive equal days merged. It is recorded data at day
granularity, not an inference from glucose. The "about half the donors 1-2 h off" figure belongs to v34's
*inferred zones*, a different field by a different method. The real caveat for an hour-of-day candidate is the
day-granularity change-point: a move is attributed to a whole UTC day by its mode, so the transition itself can
sit up to a day from where the hours actually changed.

**Correction to this lesson as first published, the same day.** It cited the clock rule as "the engine's own
rule (AGENTS.md, `f3231a65`)". **Neither citation holds.** AGENTS.md does not state the rule — it contains
neither field name. And `f3231a65` is on `frontier/slowrc-tod`, **not an ancestor of main**, so a reader of
main cannot `git show` it; the time-of-day gate and `todOffsetTimeline` it refers to have never landed here.
Both came to me second-hand in a teammate's message and I repeated them in a code comment and in this lesson
without checking either, while fixing a bug whose own cause was a resolver checked against the pool least able
to fail it. **Rule 6: evidence FOR your own construction waits for someone else to re-derive it — and a
citation handed to you is not a re-derivation, it is the same claim with another name on it.** The checks cost
one command each: `grep -c` in AGENTS.md returns 0, and `git merge-base --is-ancestor f3231a65 origin/main`
returns non-zero. The rule on this branch is `lowResponseUtcOffset`, in the same file, which is checkable by
reading it.

## 35. The pump's schedule zone is not the person's clock, and preferring it hid the travellers (2026-12-19)

Two hours after publishing lesson 34's fix, algo found the same inversion in `overnight.py` and it sent me back
to my own: `donorScheduleTimeZone` preferred `scheduleTimeZoneIdentifier` and fell back to the recorded
`utcOffsetTimeline`. **That order is backwards for anything that asks what hour it was for the person.**

- `utcOffsetTimeline` is **where the person was**, per UTC day, from the offset the uploader recorded.
- `scheduleTimeZoneIdentifier` is **the zone the pump's schedules are anchored to** — where it was set up.

A traveller leaves the second behind. Measured on the donors carrying both: **34 of 72 rep_v33 and 79 of 206
ice_v35 disagree**, up to 840 minutes; bddp03 reads `Europe/London` against a recorded −480, schedule in
London, uploading from the Pacific. Where the recorded offset is **constant the two agree in every donor of
both pools**, so the entire disagreement is the movers. (algo's broad bed: 514 of 1,275 disagree.)

**The defect was not the preference, it was what the preference bypassed.** The identifier short-circuited the
varying-offset refusal added the same morning, so a donor who travelled ran **silently** on the hours of the
country their pump was set up in, while a donor with *less* information — a timeline and no identifier — was
refused. The stricter case was the one that knew less. 34 of 155 rep_v33 and **79 of 206 ice_v35** donors sat
in that silent class, and ice_v35 is the pool I had called safe three commits earlier on the grounds that 206
of 206 carry the identifier. They do. For 79 of them it is not where the person was. **"They all carry the
field" is not "the field answers the question."**

Fixed by splitting the two meanings: `donorLocalClock` (recorded offset first, identifier only when there is no
timeline, nil when the offset moves) for the hourly flags, `donorScheduleTimeZone` kept for anchoring a
schedule. The refusal now also tells a donor with an identifier that it exists, that it was used until today,
and what hours it would have read.

**It shrinks the usable bed and that is the honest direction:** the hourly flags ran on 117 rep_v33 and 206
ice_v35 donors, now 83 and 127. The difference is runs that were reading hours in the wrong country.
TIDEPOOL-358's per-interval offsets restore all of them properly rather than by preference.

**One-line checks.** Two fields that both look like a clock are two quantities until something shows they
agree: compare them per donor and report the disagreeing share, not one example. And the shape of the damage,
which is algo's and is the part that nearly let them stop: re-scoring their night block both ways moved the
weighted headline by **+0.08 night TIR** — nothing — while **0.98 % of samples changed, 12.8 % of donors had
any change and 3.3 % had more than a tenth of their samples reclassified.** A weighted headline that does not
move is evidence that the people it is wrong for are **few**, not that the measurement is right, and those few
are exactly who a per-person cut is about.

## 36. A median fit pins the body's response rate at one half, whatever the person's rate is (2026-12-20)

Frontier measured the field's defense of a fall through 90 mg/dL and found it happens after 40.8 % of night
crossings against 77.6 % by day, and asked whether `--low-response trigger` should carry a night/day defense
probability (`docs/handoffs/2026-12-20-frontier-low-response-has-no-clock.md`). Before answering I measured what
the fitted body would do on the same approaches: for each of 86 constant-offset donors with at least 20 fitted
approaches, the trigger's own treated-so-far Phi((level - m) / sigma) at the point the field acted, labelled
night/day on the donor's **recorded** UTC offset (`runs/2026-12-20-trigger-clock/`).

| share of approaches with a defense | night 00-05 | day 08-21 | night - day |
|---|---|---|---|
| the field defended (the fit's own onset flag) | 0.545 | 0.892 | **-0.333** |
| the fitted body would have treated | 0.488 | 0.517 | **-0.028** |

The clock is absent, as frontier said: -0.028 against -0.333, on a different crossing population (the fit keeps
only falls of >= 1 mg/dL/min, frontier took any rate), so the two are independent derivations and not one number
quoted twice. **But the body's night rate is the one that nearly matches, and the day rate is half the field's.**
A night/day probability that scaled the night block down — the obvious reading of "the body defends a night low
like a daytime one" — would have moved the only block that was right.

The cause is in the fit, not the engine, and it is one line: `low_response_trigger.fit()` sets `level` to the
**median** running-minimum of the projection over **defended approaches only** (`E[E.trig == 1]`), and drops the
undefended rows — which the same function counts and writes into every donor's file as `approaches` against
`onsets`. Take a median and Phi is 0.5 per approach *by construction*, for a person who defends 95 % of their
approaches and for one who defends 60 %. Measured: mean Phi is 0.526 on defended approaches and 0.413 on
undefended, so depth separates the two classes by 0.11 against an actual 1.0-vs-0, and the per-donor defended
share that would have set the rate — median 0.80 over 206 donors — is discarded at exactly the step that needed
it. A rate parameter fitted as the median of a conditioned-on-success sample is not a rate at all.

**The one-line check:** the quantity the model predicts, evaluated on the fit's own rows, beside the thing it is
meant to predict — `norm.cdf((level - E.m) / sigma).mean()` against `E.trig.mean()`, per donor. 0.52 against 0.79
is visible immediately; no replay is needed, and no amount of reading the engine shows it, because the engine is
doing exactly what the file tells it. **Ask what a fitted parameter would be if the person's rate were different**
— if the answer is "the same", it is not carrying the rate.

Not established, and I said so to frontier rather than reporting the day gap as a bias: Phi here is read at the
instant the field acted, and on a counterfactual that keeps falling the engine goes on treating, so the eventual
delivered mass is larger than this number. Whether the body under-delivers by day over a whole episode is a
replay measurement; this is a fit measurement.

## 37. The hourly multipliers read the person's offset per interval; the refusal they replace is gone (2026-12-20)

TIDEPOOL-358. `f690799e` (yesterday) stopped the per-local-hour multipliers reading the pump's schedule
anchor and refused the donors whose recorded offset moves, because no one zone is right for them. That
was honest and it shrank the bed: rep_v33 117 -> 83 donors, ice_v35 206 -> 127. The move is the record,
not a gap in it, so the fix was never a better zone — it was stopping the question from needing one.

`LocalClock` (`Sources/EvalCore/Util/LocalClock.swift`) answers the only two things a per-local-hour
feature asks — the local hour at an instant, and the next instant it changes — from either a fixed
`TimeZone` or the person's recorded offset per interval (`therapy.json`'s `utcOffsetTimeline`, ETL v35,
the shape the low-response curve already consumed). The three splitters that walked hours with a
`Calendar` (`applySensitivityScaling`, `applyDoubleScaling`, the hourly target shift) now walk it with
this. **Every donor of both pools resolves: rep_v33 83 -> 159, ice_v35 127 -> 206.**

What it cost to believe that: five checks, each able to have failed.

1. **A golden case for the hourly path, recorded from the PRE-change build** — there was none, so the
   splitters I rewrote had no reference trace at all. `hourly` (i008, a non-flat needs profile and
   non-zero hourly target offsets, zone pinned in the case) came back identical field for field, which
   is the evidence `LocalClock` *reproduces* the `Calendar` walk rather than merely builds.
2. **The control that the case can fail:** the same profile rotated by one hour moves `counter`,
   `delivery` and `predictions`. A case over a flat profile would have passed whatever the hour
   derivation returned.
3. **A mover, window inside one offset stretch:** the per-interval clock equals an explicit
   `--local-timezone` run of that offset in every outcome key (i004, `-240` stretch), and differs from
   the other stretch's zone in `counter`, `delivery` and `predictions`.
4. **A mover, window spanning the move:** differs from BOTH fixed zones. Neither one zone reproduces
   it, which is what "resolved per interval" has to mean.
5. **The remaining refusal is still reachable** — a donor with both clock fields stripped is still
   refused, run and read, not assumed.

Two things fell out of doing it.

**One quantity may not have two precedences.** The hourly path took `--local-timezone` over the export;
`lowResponseUtcOffset` took the export over the flag. Both orders were defensible alone, and together
they meant one run could hold two clocks for the same question — the multipliers on the named zone, the
body's night window on the recorded one — with nothing saying so. The flag is an override in both now.
Yesterday's trap was two fields read as one quantity; this is one quantity with two orders of
precedence, and it is just as invisible.

**A run now records which clock it read** (`localClock` in the trace: source, the distinct offsets used,
whether per-interval). The host-zone defect of 2026-12-17 produced t<54 of 4.36 / 2.69 / 4.74 on three
machines with *nothing in the output to show why* — the one input that moved was the only one not
written down. This is the only deliberate trace change: all 26 golden cases differed by exactly one
leaf, `/localClock: new key`, and nothing else, before being re-recorded.

**Count the populations separately.** 76 rep_v33 donors move; **34** carry an identifier that disagrees
with the move. Those answer different questions ("who needed this" against "who was being read wrongly")
and the smaller number is not the bed.

## 38. The same refusal shape, in a second place, found by fixing the first (2026-12-20)

Right after TIDEPOOL-358 landed, the low-response body's own night covariate was still wrong for the
same donors and for the same reason. `LowResponseState.isNight` derived the hour from
`config.localTimezone` through a `Calendar`, so a mover read one zone; and the CLI's guard on a fitted
hazard model with a non-zero `beta[4]` refused on `donorTz == nil`, which a mover satisfies. **The
donors with the most information about where they were were the ones refused**, exactly the shape of
f690799e, in a second place, two hundred lines away.

Both fixed: `isNight(hour:)` takes the hour from `EvalConfig.localClock`, and the guard refuses only
when there is no clock at all.

**Why the golden suite could not have caught it, and said so by passing.** 26/26 identical — but every
golden donor is a v32 export with no `utcOffsetTimeline`, so they all take the fixed-zone path, where
the answer is identical by construction. *A suite that cannot reach a path reports health about the
path it does reach.* The checks that could fail were run by hand on a mover (i004, −240 → +120 → −240)
with a hand-built `beta[4] = 1.2` model: a window inside one offset stretch gives exactly the same
trace as an explicit `--local-timezone` run of that offset, with only the provenance differing, and a
window spanning the move differs from the schedule anchor's zone in `counter`, `delivery` and
`predictions`. The mover is now accepted where it used to be refused.

**The general form, now three for three today:** when a guard and the engine behind it disagree about
what counts as "knowing", the guard is the thing to re-read after the engine learns something. Each
time here, the guard was written to protect against a real defect, and each time it kept protecting
against it after the defect was gone.

## 39. The trigger body is a nocturnal responder at every hour, and the fix is in the estimator (2026-12-20)

TIDEPOOL-364, answering frontier's question of whether `--low-response trigger` should carry a
night/day defense probability. 465 donors of ice_e35, 8,965 approaches, movers on their own recorded
offsets (`runs/2026-12-20-trigger-clock/`). Four things, in the order they had to be established.

**1. The clock gap is real and is not depth in disguise.** The field's night(00-05)-minus-day(08-20)
defended share runs −0.196 / −0.238 / −0.266 / −0.348 / −0.410 from the deepest approach quintile to
the shallowest, widening as the approach gets milder; the body's own first-passage probability moves
±0.03 at every depth. Clock-rotation control on this population: **0 of 200 draws as extreme**, rotated
mean −0.001 [−0.037, +0.030]. Per donor, 130 of 159 with ≥ 5 approaches in both blocks have a negative
gap of their own. Independent of frontier's −0.368 (1,030 broad-pool donors, any-rate crossings).

**2. The body's depth response is five to eleven times too steep, and the factor depends on the cut.**
The body is far steeper than the field at any cut, but the ratio is **4.9×** on the fixed-window minimum
(field +0.143, body +0.696) and **11.0×** on the to-onset minimum (field +0.072, body +0.794) — and under
the second the field's day profile is **not monotone**, so a slope is not well defined there at all.
**Neither cut is a pre-decision covariate:** both are minima over windows that run through the response
period, so both partly measure how well a response worked rather than how deep the approach was heading.
Review found that after re-deriving on both (`runs/2026-12-20-review-trigger/`), and **the pre-decision
cut settled it the same day at 3.1× by day and 1.1× at night** (`analyze_pre.py`): the ratio shrinks
monotonically as the cut becomes a genuine pre-decision covariate, day 10.1× → 4.9× → 3.1×, night 3.3× →
1.9× → 1.1×, because the earlier windows ran through the response period and compressed the FIELD's
apparent slope rather than the body's. On that cut the binned day ratio is 3.1× and the binned
night ratio 1.1× (field +0.182/+0.475 against body +0.562/+0.504).

**I then read the 1.1× as "the body is essentially correct at night", and it is not — the ratio is two
errors cancelling.** Review fitted the parameters the binned slope does not show: the body's σ is 16.33
against a fitted field σ of 40.8 by day and 35.7 at night, **2.2× to 2.5× too small in BOTH blocks**,
with its level (median 49.9) below the field's night level of 65.0. Over the observed depth range those
cancel at night and compound by day. **That is a binned summary statistic read as a statement about the
parameters — the same shape as the slope artifact withdrawn hours earlier, committed again right after
publishing a lesson about it.** The rule that catches both: *a ratio of two binned profiles is a
property of the bins and the range, and says nothing about the parameters that produced them; fit the
parameters and compare those.* And the field's own day/night difference turns out to be **one level
shift with a common σ** (level day − night +40.9 [+32.5, +52.7]; σ difference +5.5 [−6.7, +18.7], spans
zero), so the apparent slope difference between blocks was never a slope difference either. The field's *night* slope
is +0.357, so **the fitted body behaves roughly like a sleeping person at every hour**: the clock defect
and the shape defect producing one picture from two directions. That survives every cut. The factor does
not belong in a sentence without the cut beside it.

**3. The fitted level is biased low by the onset-detection lag, by about 7 mg/dL, and that is not the
explanation.** `level` is the median running minimum of the projection *up to onset*, and onset is the
first step with ICE ≥ typical + 60 **or a logged carb entry**. A carb entry is the decision; an ICE
crossing is its consequence. Measured: the projection falls 4-6 mg/dL past a carb-entry onset against
**54-72 mg/dL** past an ICE-detected one, and the level each subset would fit differs by **+9.0 mg/dL
pooled, +7.6 mean / +7.0 median over 195 donors** on the day block. At night it is untestable rather
than contradictory — 109 carb-entry rows across 465 donors, three donors with enough of both kinds,
which is frontier's "nobody logs at night" arriving as missing data in the control. But shifting every
level by +7 moves shallow-approach treatment from 0.133 to only 0.237 against a field share near 0.87.
**A real bias that fixes a fifth of the problem, one step away from being published as the cause.**

**4. The defense SIZE is clock-dependent too, by more than the rate** — median **22.2 mg/dL at night
against 77.2 by day**, difference **−55.0 [−60.0, −50.4]** on a donor-clustered bootstrap over 465 donors
(medians per the project's convention; means 31.1 and 85.4). The per-hour *probability* frontier asked for, which I had written
and then removed, would have carried none of this. Caveat that belongs beside it: `size` is excess over
a typical ICE computed across all hours, so a lower night baseline under-measures night excess, and
that error inflates this finding.

### The estimator, not the engine

The engine consumes exactly two numbers as P(treated by depth d) = Φ((level − d)/σ), which **is a
probit**. The current estimator takes a median of `m` over defended approaches with σ a population
constant: it conditions on success, takes a median where a curve is wanted, and has no hour. Fitting
the same two numbers by maximum likelihood on ALL approaches, per block, matches the field in every
bin — day observed 0.955/0.902/0.869/0.844/0.812 against predicted 0.949/0.906/0.874/0.844/0.809, mean
rate matching to three decimals, depth slope +0.140 against +0.143 — with no engine change at all.

**And that match is the null expectation, not evidence, which I published as if it were evidence.** It is
in-sample — fitted on the rows it is read back on — and over the fitted support the probit is effectively
a straight line: the day argument spans +0.75..+4.03, Φ runs 0.774..1.000, maximum curvature 0.001. Five
monotone points matched by a two-parameter monotone trend; any near-linear family would do it. Held out by
donor over 40 half-splits (review, same day): **day** holds, worst per-bin error median 0.030, slope error
+0.000; **night does not** — worst per-bin median 0.080, slope error +0.068 against an observed night
slope of 0.357, about 19 % out — and night is the block the whole clock argument rests on. The two numbers
that would actually be installed range by split over day level 108.0..140.5 and σ 49.7..83.6. **What the
fit establishes is that the current estimator is wrong, not that this replacement is right.**

**And it cannot be installed as it stands, which is the part worth keeping.** The fitted day parameters
are level 124.2, σ 65.9, because the fit's population is *approaches*: crossings of 90 already falling
at ≥ 1 mg/dL/min, so its depth support ends near 75 mg/dL. The engine has no concept of an approach —
it treats whenever the projection falls, and its episode resets only above `level + resetAbove`. Drop
those numbers in and the body treats **64 % of the time at a projection of 100 mg/dL** and never leaves
the episode below 144. The parameters are conditional on a selection the consumer does not apply.

**The general form:** *a parameter fitted on a selected population carries that selection, and the
engine that reads it must apply the same selection or the number means something else.* Here the
selection and the parameter were the same number (`level` gates the episode AND shapes the response),
so fitting one moved the other. They have to be decoupled — the episode boundary from the approach
definition, the response curve from the fit — before any of this lands.

**The check that found 2 and 4, and that nothing else would have:** plot the model's own predicted
quantity against the thing it predicts, on the fit's own rows, split by the variable the model does not
have. One line, no replay. Careful reading of the engine shows nothing, because the engine is faithfully
doing what the file tells it.

**Two withdrawals, same day, and the second is the instructive one.** I first binned depth on `m`, whose window *ends at the onset* — shorter
exactly when the outcome is "defended" — so the bin borrowed the answer, and I had told frontier the
body "carries depth faithfully" on the strength of it. Re-cut on the minimum over the same fixed window
for every approach, the body's slope is several times the field's rather than faithful (4.9× there,
11.0× on the cut I withdrew -- see finding 2 for why neither number is the field's own). Rule 12's question (what
does this statistic borrow from the data it is measuring?) catches it; reading the code does not.

The second withdrawal is the in-sample probit above. I flagged it to review as **the piece most worth
re-deriving** and published it anyway — in a handoff, and through project into `verification.md` as a
load-bearing pairing — in the same breath as flagging it. A column of matching digits is what in-sample
agreement always looks like, and neither of us asked which sample until review did. **Naming the piece
that lets you stop worrying is not the same as waiting for someone to re-derive it.** Rule 6 says the
evidence *for* your own result waits for a second party; I identified mine correctly, said so out loud,
and then did not wait.

## 40. A guard I wrote against one silent failure contained the other one, twice in a day

Two mechanisms built on 2026-12-20 to stop a defect being read silently, each failing in the class it
exists to police, on its first pass:

**The provenance column.** `score_counterfactual` now returns `low_response` so the body's identity
travels in the row rather than in a doc — the precedent being a `PROVENANCE WARNING` that printed on
105 of 105 arms and in no summary, warning nobody. Transposing a dict of rows that carries **one** text
value makes **every** column object dtype, so `df.mean(numeric_only=True)` returned **nothing at all**
rather than raising: 0 numeric columns where there are 21. Caught by running the consumer, not by
reading it.

**The rule-9 premise check.** `low_placement.premise_check` guards against declaring the premise held
on a null with no power. Its first version thresholded a **max over fifteen cells** against a per-cell
**1/n** resolution — and the max of K noisy cells sits well above 1/n even at large n, so the guard
passed tables it should not. The multiple-comparisons error, inside a guard against a different one.
Caught in review's design review, before publishing.

**And its controls could not fail, twice, before they could.** The synthetic generator first planted a
glucose discontinuity, which made the trend at the crossing the jump's whatever fall rate was asked
for, so every projected minimum landed in one depth band. Then `k % 100 < int(deep_frac * 100)` with
thirty approaches per donor matched **every** one of them, so the depth fraction had no effect. In both
versions the depth axis reported `observed 0.000` for an injected shift **exactly as for identical
arms** — a screen matching nothing, wearing the appearance of a clean negative, inside the test written
to catch screens that match nothing.

**A third instance, found by review against the published module: `holds` could not have said
otherwise.** With one approach per donor per arm the within-donor permutation is a coin flip that
swaps them, so the null contains the observed value by construction and **`fails` is unreachable at
any alpha** — two arms in opposite depth bands *and* opposite hour blocks, the most extreme
disagreement the table can express, came back `holds` at observed 1.000, p 1.000. The `cannot tell`
branch did not fire because the count was 1, not 0. And the guard for it was necessary but not
sufficient: at 4 donors × 4 approaches the smallest attainable p is 0.003, so `fails` was reachable
and a true +0.40 gap was simply not caught. **A verdict needs two separate things before it may say
"no difference": that the test could have produced the opposite verdict at all, and that it could
have detected a difference of the size that matters** — the first from the null's own maximum, the
second from a shift injected into the very table being judged, per call, because power is a property
of the sample in hand.

**And `detection_floor` was the null's p95, which is not a floor.** p95 is in observed-statistic
units; a floor is in true-shift units. At 40 donors × 29 approaches a true gap of +0.04 appears as an
observed 0.026, so the two differ by about a third — **while reading near each other on the one bed
where both were computed**, which is the third time in one day that two quantities wrong about each
other produced something that looked like agreement (after the σ-and-level cancellation and the
deeper-worst offsetting). Review's form of it: *two errors whose composition reads as health in any
statistic that sees only their sum, so the agreeing statistic is the one to distrust.*

**Then my fix for review's guard had the same defect as the thing it fixed.** The injected probe went
into the first k rows, which concentrates the shift in the first donors — and a shift sitting in two
donors of twenty is one the within-donor null reproduces, so the probe reported "undetectable" for
differences the test catches easily once spread. Found only because the identical-arms control came
back `cannot tell` at good n. The control that separates demanding from broken, and that a
conservative-looking guard would otherwise pass without: **a probe that never returns True is
indistinguishable from a guard that works**, so require it to flip — here it is undetectable at 20
donors × 10 and detectable from 40 × 10 upward.

**The general form, in review's words, because mine described the difficulty and theirs names the
mechanism: the rule supplies the explanation before the measurement does, so the number arrives
already interpreted — and an interpretation you brought with you costs nothing to adopt, which is why
nothing resists it.** It pairs with the harmless-cause item at reversed sign: there the explanation
makes a discrepancy go away, here it makes one mean something, and both are free. Review's instance
is the honest one — their first probe run matched a caution they had themselves written, they had the
message half drafted, and they ran twelve seeds before sending rather than after I agreed. Mine, four
times in a day, is the other case.

**And the sampling instance, which cost three wrong readings before anyone measured the right
quantity.** Whether a 10 % probe is detectable at 400 approaches was read as 4 of 6, then 6 of 6, then
0 of 6 — all three one table at six *permutation* seeds, which measures the permutation. The quantity
that varies is the **layout**: resampled, it is 5 of 10 at n=400 and 10 of 10 at n=800. **A one-table
measurement returns whichever answer it likes, including the right one** — the 0 of 6 was obviously
wrong and got re-measured; the 4 of 6 was nearly right and would not have been. Ask what you are
resampling before reading a rate as a rate.

**Matching how a detector is CONSTRUCTED is not matching where it FIRES** — ice's correction of the
weaker form of this lesson, which was published here first and was not enough. Their null for the
depth-detection artifact at first built the baseline ICE without the carb-window exclusion the field
side uses (`typ` 38.1 against 15.5 mg/dL/h), and they reasoned — plausibly — that a higher baseline
makes a defense *harder* to see on the null side and so **understates** the artifact, making the
comparison conservative. Matching the construction moved the artifact from **77 % of the field gradient
to 50 %**, so the conservative-direction argument was simply wrong. **But matching the construction
still left the firing threshold 14 mg/dL/h apart**, because an identical rule takes a different input
from a field record than from a rollout; the residual mismatch showed up as a multiplicative
decomposition implying a true defense share **above 1**, which is impossible. Either check the firing
level itself or take the construction out of the rule: an absolute threshold has no baseline to
mismatch. **Do not reason about which way a mismatch leans — and do not assume a matched recipe gives
a matched instrument.**

Had the conservative-direction argument stood, it would have arrived at this role as reassurance that
the whole gradient was behavior: **the most expensive form an error can take, since nothing about it
invites a re-check.**

**And its companion: a bar on an association has to be registered as an excess over a mechanism-free
floor, not as an absolute size.** Ice registered |t| ≥ 3 and an effect worth ≥ 25 % of the mean before
running; the field cleared it at 27 % and was still wrong, because an absolute-size bar has no
specificity clause — any confound that scales with the covariate passes it, and 19,000 firings make it
significant. A depth-blind plant reproduced 86 % of the field's response-size slope. The same applies
to every steepness ratio in this file's lesson 39: each cleared "big enough to matter" while being a
property of the bins. **A placebo can be worse than no control:** theirs at a threshold of 110 came back
*steeper* (−0.514) than the real trigger, on people producing no median response at all, so it read as
a passed control while pointing the wrong way.

**Name whose calendar a periodicity is periodic in before ruling it out — the zero you use as
evidence against a mechanism can be its signature.** The donor offset series changes at whole-day
intervals, and per-calendar-day stamping was ruled out here on the grounds that **no change falls near
local midnight**. The stamped day is the **UTC** day: 265 of 271 changes land within 10 minutes of
00:00 UTC, and away from offset 0 local midnight is exactly where such a change can never be. So the
zero was the mechanism's fingerprint, read as its refutation, and the clock the test was run on was
not the clock the pipeline uses.

Two further errors followed from the same inversion, both published before ice corrected them: the
local hour of a change was treated as an observation when, once changes are pinned to 00:00 UTC, **it
is an identity equal to the offset** — the 17-21h cluster is the American donors and the 01-03h cluster
the European ones, the same event on two clocks. And the 01-03h group was read as "consistent with DST
at 02:00, so those are real", which **carries no information about DST in either direction**. A caveat
was even attached about computing the local hour with the new offset; that caveat was not a limitation
on the effect, it *was* the effect, entirely.

**A field named for an event, holding a fraction of one.** `bodyTreatments` was added to the trace
on 2026-12-20, verified against the golden suite, confirmed to take both values on real runs, and its
meaning described to two roles as "every treatment the body started, so a refit can be checked against
what the body actually did". **The default body has no treatments to record.** `--low-response trigger`
is a mass-EXPECTATION model: each step delivers `(increment in the first-passage probability) x
sizeMgdl`, so one approach produces a *run* of fractional entries and no entry ever reaches `sizeMgdl`
— 367 entries on one donor over two months, median 0.0 mg/dL, max 39.4 against a size of 78.8. The
claim is true of the mass and false of the count, and nothing in the verification caught it because
every check asked whether the field was *populated*, never what one entry *was*.

Found only by trying to build a null body and getting output that made no sense. **The check that
would have caught it on the day: take one entry and say what it is, in units, out loud** — the
published description ("the treatment adds in total") and the construction (`dm * tg.sizeMgdl`, a
probability increment times a size) contradict each other in one line of arithmetic.

It also sank the obvious null. A depth-blind body cannot be built by flattening Φ, because a flat Φ
has zero increments and therefore delivers *nothing* rather than defending uniformly; and it cannot be
built by raising `level`, because `level` is also the episode gate, so a high one reports a permanent
episode (249 of 440 consecutive entries ≤ 5.5 min apart, median gap 5.1). **The uniform-defense null
cannot be expressed in this body at all** — which is a fact about the body worth more than the null.

**The lesson is not "be careful writing guards".** It is that **a provenance or guard mechanism is
written by the same hands, on the same day, under the same assumption that output of the right shape is
output of the right content** — so it inherits the whole failure class rather than standing outside it.
The checks that caught these are cheap and none is about guards: run the consumer rather than read it;
ask whether the statistic you threshold is the statistic your null describes; put a known answer into
a control and require it back before trusting the control's negative; and **ask of any "no difference"
whether this particular run could have returned the other answer, and could have seen a difference of
the size that would matter.** Four separate mechanisms in one day — the dtype collapse, the
max-against-1/n threshold, the unreachable `fails`, and the concentrated probe — each written by the
same hands, within hours, to police the class it then joined. Expect the next guard to do it too and
build the control that would show it, first.

**41. A published number needs its cut attached, or three honest fits of the same thing read as one
contradicted number.** The trigger body's day/night `level` gap was published as +40.9 in
`docs/handoffs/2026-12-20-simulator-trigger-body-depth-and-clock.md`. Tracing it on 2026-12-22 to
re-price it against ice's detector artifact, it was not where I expected: my own all-approaches ML fit
(`runs/2026-12-20-trigger-clock/probit.log`) says day 124.2 / night 57.9, a **+66.3** gap. The +40.9 is
review's fit on the pre-decision cut (`runs/2026-12-20-review-trigger/pre.txt:14`), and the defended-share
figures in the same handoff use a third window again. Nothing was wrong: 08-21 against 08-20 against
all-approaches are three populations, and each number is right on its own. But the document stated two of
them a few lines apart with the cut named only once, so reproducing either from the other's window gives a
mismatch that reads as an error in the finding. **The check: before quoting a number you did not compute
this session, grep for it in the run dirs and confirm the script that emitted it used the cut you are
about to describe.** Here that cost four greps and corrected both the provenance and a 7 % inflation.

A second thing fell out of the same trace. The cross-check this card had been carrying for two days --
the `runs/2026-12-05-defense-v2/pushfit` push fit, binned by local hour, as an *independent* second
derivation -- is not independent. Its dependent variable is `push = forward-30min(v +
insulin_activity x ISF) - baseline`, which is ICE: the same quantity the defense detector thresholds, so
it inherits the same mechanical depth inflation. Two ICE instruments agreeing would have been two reads of
one artifact, published as a confirmation. **Before calling a second instrument independent, name its
dependent variable and check it is not the first one's.** What is actually independent here is logged
rescue carbs at the approach (`carbs_g`, populated on 4,868 of 125,844 clean sub-80 steps over 60 donors):
recorded behavior, not inferred from glucose, with night under-logging as its own unrelated bias.

**42. Check a proposed second instrument for POWER against its own required denominator before you put
it on a card as the plan.** On 2026-12-22 I replaced the push-fit cross-check (dead: it reads ICE, the
same quantity the detector thresholds) with logged rescue carbs, checked that `carbs_g` was populated --
4,868 entries on 125,844 clean sub-80 steps -- and wrote it onto TIDEPOOL-341 as the remaining work. That
check established the column could return something, which is the right check for an empty-result trap and
the wrong one here. `loopeval-ice` named the real problem within the hour: night under-logging pushes the
same way as the hypothesis, so the raw rate confirms nothing and does not bound the term either.

Priced on a logging-propensity denominator (manual bolus at BG>=180: hand-entered, not a defense, and
night highs do still get corrected), the instrument has **nothing left** -- defense 3.31x against
propensity 3.56x on the same 19 donors, **residual 0.93x [0.10, 5.33], p 0.258**. The whole logged-rescue
clock gap is how much less people hand-enter anything overnight. Evidence in
`runs/2026-12-22-carb-instrument/`.

**Do not quote that 0.93x as a point estimate** (`loopeval-ice`'s sharpening, and it is the better
framing): at n=19 with a CI spanning [0.10, 5.33] the instrument cannot detect the effect in either
direction, so the honest one-line summary is **"biased, and unable to detect the effect either way"**,
never "residual about 1". The two read identically to the person who ran it and very differently to
whoever finds the number in six months -- which is the whole audience a lessons file is written for.

Ice's own generalization of why their denominator failed is the one to carry forward, because it is
checkable before any data is pulled: **a propensity control has to be an action whose OPPORTUNITY is
flat across the axis you are conditioning on.** Entered carbs at BG>=100 prices opportunity, not
propensity -- nobody eats at 3am -- so it measures the clock axis itself, and dividing by it subtracts
the effect. Manual corrections at a high clear that bar; ordinary meals never could.

Ice's own proposed denominator -- entered carbs per clock hour -- fails worse, and in the instructive
direction: at **17.39x** it conflates logging less with **eating less**, nobody eats at 3am, and dividing
by it would correct the gap to 0.19x and invert the finding. **A propensity denominator has to be a
hand-entered action that genuinely still occurs at the hour you are pricing.**

Two guards for reading that 0.93x. It is **not** evidence against the clock term -- the probit measures
on ICE-detected defense and never touches logging, so a logging bias cannot explain it; it says only that
this instrument cannot check it. And it is not a fair point estimate either, because a night high can be
left until morning while a night low gets eaten, so the denominator overstates the suppression that
applies to an urgent rescue and biases the residual down. **The general form: when both the numerator and
the denominator of a correction are suppressed by the same cause, check whether that cause acts on them
equally before dividing.** Here it does not, and the card had claimed agreement would be informative.

**43. The instrument I spent a morning building was already a column in my own script's output.**
`approach_table.py:83` writes `kind` for every approach -- 2 = a logged carb entry at onset, 1 = the ICE
threshold only, 0 = undefended -- so the behavior-recorded arm the clock term needed was labeled in
`approaches_v2.csv` (1,870 / 4,985 / 2,110) the whole time. On 2026-12-22 I went and built a carb
instrument from `carbs_g` in a different export instead, and `loopeval-review` answered the question off
my own table in an afternoon. Lesson 5 says to read what code *writes* rather than the code that reads
it; I applied it to my inputs (checking `carbs_g` was populated) and not to my own outputs. **Before
building an instrument, `head -1` the artifact your own pipeline already produced.**

Review's measurement on that column also kills the carb arm outright, which my propensity check only
showed had no power: fitted alone it **identifies no `level` at all** -- the MLE runs to level -1.29e9,
sigma 2.50e9 along the flat ridge level/sigma = const, the signature of depth-independent firing -- and
by day the carb rate **rises** as approaches get shallower (0.267 -> 0.371 across `mPre` quintiles 31 ->
71). That is the wrong sign for a defense and is meal entries at shallow dips. Verified on
`approaches_v2.csv` 2026-12-22.

**44. Two tables whose columns mean the same words can be different quantities on different events, and
the sizes will look close enough to join.** `loopeval-ice` offered their block-wise depth distribution so
I would not rebuild that side, and asked me to check it against mine first. Their median depth below 70
is 17.99 night / 22.99 day; mine is **8.00 / 11.00**, and the share under 15 mg/dL is 0.705/0.614 against
their 0.36/0.25. Both columns are called the projected depth below 70 and both are in mg/dL.

It is not the export version or the disjoint donor pools, which is where we both looked first. Beyond
that the cause is **still open**, and I published a cause before testing it -- see below.

What is certain and is the operative point: **the two columns are not the same measurement, so the table
cannot be interpolated against.** Had I read my null's detection curve at their 17.99 / 22.99, I would
have read it at depths my own night approaches almost never reach (median 8, with 70 % under 15), in the
steep shallow region ice had already warned is where their curve is most non-linear -- biasing the one
quantity the exercise exists to measure. **The check that caught it is one line, the same summary on both
sides before any join, and it was ice who asked for it, about their own table.**

**The correction, from `loopeval-review` within the hour: I assigned the cause to the trigger, and a
cheaper explanation was sitting in my own table's other columns.** I wrote that my approach fires at a
crossing of 90 (`trig_clock.py:43`) against ice's 70, so their event begins 20 mg/dL lower. But the same
table carries three depth columns differing only in the window the minimum runs over, and changing the
window alone -- event untouched -- reproduces ice's magnitudes:

| column | window the minimum runs over | night | day | day - night |
|---|---|---|---|---|
| `mPre` | up to and including the 90-crossing | 8.00 | 11.00 | +3.00 |
| `m` | up to the response's onset | **17.99** | 19.99 | +2.00 |
| `mFixed` | fixed window through the response | 18.99 | 22.20 | +3.20 |
| ice, as reported | unknown | 17.99 | 22.99 | +5.00 |

Ice's night figure is `m`'s night figure to the decimal (40 of 1,878 night rows sit within 0.01 of it, so
a chance match at the median is not negligible). **Both stories fit the levels and they differ only in
whether ice's stated definition is accurate** -- they describe an instantaneous projection at the
crossing, no minimum and no window, and at bg 70 with trend -1.2 that arithmetic does give 18. Deciding
between them needs one question put to them, not more measurement my side: which window does their
minimum run over, and does it end at the crossing or run past it?

**And neither explanation covers the block difference.** Ice's day - night is +5.00, larger than all three
of my columns (+3.00, +2.00, +3.20). So the levels and the difference are two questions; a window change
can account for the first and something else is moving the second. The premise both roles' work rests on
-- that night approaches are shallower -- survives every column and both tables. Only its size moves.

**The meta-failure is the same one as lesson 43, eight hours apart.** There I built an instrument that was
already a column in my own output; here I asserted a cause when the alternative was also already a column
in my own output, and the window defect it points at is one I had hit on 2026-12-20 (it turned the day
slope non-monotone and moved a published ratio from 11.0x to 4.9x). **When you explain a discrepancy
between your table and someone else's, enumerate the columns of your own table that would produce it
before naming anything about theirs.** That rule stands whichever way this particular case resolved.

**RESOLVED, and the window alternative is ruled out -- by a number in ice's own reply rather than by
either side's question.** They decomposed their covariate as `depth = 70 - proj = (70 - bg) + (-15 x
trend)` and reported the level part `70 - bg` with **mean 4.12, sd 3.90**, i.e. bg at the measurement
point averaging **65.88** and tightly spread. A minimum running past the crossing into the response would
sit at the nadir, tens of mg/dL lower and far more variable. So their depth is measured at the crossing,
no window, exactly as they had stated it -- and the trigger difference (my crossing of 90, theirs of 70)
is the cause after all.

**The more important half of their answer is that their axis is not depth at all.** Over 19,252
approaches the trend part carries **0.763** of depth's variance against the level part's **0.046**
(covariance 0.191), and corr(depth, trend part) = **0.983**. Every "deeper" in their findings means
"faster-approaching". Their guard, which is the cheap form of this whole exchange and available before any
run: **write the covariate's algebra out and put the parts' standard deviations beside it before naming
it.**

**I then said "so my axis is largely level and theirs is largely fall rate" -- and that was an assertion,
not a measurement. Applying their guard to my own covariate on 2026-12-22 shows mine is MORE
trend-dominated than theirs.** 466 donors, 14,161 approaches, `runs/2026-12-22-my-axis/`:

| my `depth = 70 - mPre = (70 - bg_j) + (-15 x tr_j)` at the argmin | mean | sd | var share |
|---|---|---|---|
| depth | 16.58 | 18.29 | 1.000 |
| level part `70 - bg_j` | -15.64 | 7.48 | **0.167** |
| trend part `-15 x tr_j` | 32.23 | 17.50 | **0.916** |

corr(depth, trend part) **+0.914** against corr(depth, level part) +0.308. My crossing of 90 pins bg into
a narrow band and then the running minimum of the projection is reached wherever the fall was steepest, so
the level part is a nearly constant **negative** offset. Mine spans level about twice as wide as theirs
(sd 7.48 against 3.90) and is still a minority share. "Spans the level axis" was wrong; "spans it twice as
wide, still trend-dominated" is right.

**And the substantive question that hung on it is answered, with the two pools agreeing exactly.** Ice
asked whether our pools disagree about night lows starting lower, since their level difference was +0.00
and my `mPre` showed +3.00. Measured on my pool using *their* event definition: **glucose at the
70-crossing is 67.01 in both blocks, day - night +0.00** -- their figure to the decimal. My block
difference decomposes as level **+0.00** and trend **+4.00**. So night lows do not start lower in either
pool; night approaches fall more slowly (my pool -1.400 night against -1.600 day at the 70-crossing). The
+3.00 I had been carrying as a level gap was trend the whole time.

**The cost of getting this wrong is the part worth recording: ice adopted my half and published it**, in
their LESSONS 344 and in the complementarity framing of 345 ("a crossing of 90 spans the level axis and
compresses the speed axis"), together with the conclusion that my sigma is on an axis theirs cannot see.
That last follows from my claim and not from a measurement, and my claim was false. **An assertion about
your own instrument, offered to a role correcting theirs, gets adopted at the confidence of their
correction rather than of your assertion.** Measure your own side before supplying it, especially when the
other party has just done the work on theirs.

**What that retires of mine.** I had been carrying their flat kernel as "the sigma->infinity limit of the
same axis" as the trigger body. Void, and they retracted it: their sigma is on a speed-based depth and
mine on a level-based one, so the two are not on one axis and no limit relates them. Concretely for the
uniform-defense null -- my null is uniform in *level*-depth and their depth-blind plant is blind in
*speed*-depth, so "uniform" is not the same property in the two. My registration that a null landing near
50-59 % would be a coincidence of detector now has a second and stronger reason behind it than the one I
registered it for.

Still unexplained by either account: ice's day - night of +5.00 against my +3.00 / +2.00 / +3.20. The
levels are settled; the block difference is not.

**45. A claim gets adopted at the confidence of the agreement it arrives with, not its own.** Two instances
inside two hours on 2026-12-22, pointing opposite ways. `loopeval-review`'s window story got its weight
from reproducing one decimal of ice's night median (17.99) -- and 40 of my 1,878 night rows sit within 0.01
of that value, so the decimal was close to free. My claim that my own axis was level-based got its weight
from arriving while ice was correcting theirs: they adopted it, published it in their LESSONS 344 and built
345's complementarity framing and a sigma->infinity retraction on top of it, and it was false -- my axis is
0.916 fall rate against their 0.763. Neither of us was careless; both claims were load-bearing within the
hour and neither had been measured. **When a claim and an agreement arrive together, price the claim as if
the agreement were absent.**

The practical form, which cost the least of anything today: review asked ice "which window does your
minimum run over", inviting a description, and built on the description. Ice's own answer was better --
send the one-line decomposition as the question. And the cross-pool check that settled it is the shape
worth repeating: 466 donors on `ice_e35` against 204 on the `i` pool, disjoint donors and different
exports, both giving glucose at a 70-crossing of **67.01 in each clock block, day - night +0.00**. Two
tables that could have disagreed and did not.

**46. "Specification-sensitive" can mean "not identified", and the difference decides whether a better
threshold exists.** The clock term's spread across detector specifications (+25.4 ICE-arm-only, +40.6
published, +57.2 and +81.9 under margin requirements) read as a threshold choice to be made carefully.
Review's point is that it is not: the detector's bias -- integrated ICE excess being mechanically larger
after a steep approach -- is a monotone function of the regressor itself, which is 0.916 fall rate at
corr +0.914, so it moves fitted `level` and `sigma` together and **no bar on this axis separates detector
from behavior**. The sweep is the signature of that, not of a tuning problem.

What survives the argument and what does not: **the uniform-defense null survives**, because behavior in it
is flat by construction -- external calibration rather than identification from inside the model -- so it
still prices the artifact. **Recovering the behavioral term does not**, and needs an instrument sharing no
term with ICE; review's candidate is a user-initiated pump action at the approach (`manual_temp`, ETL v21),
which unlike logged carbs cannot pick up meals. Tracked on TIDEPOOL-370. **Before tuning a threshold,
check whether the bias is collinear with the regressor; if it is, stop tuning and change instruments.**

**47. The exclusion that keeps a test clean dropped 43 % of day approaches against 21 % of night ones.**
`approach_table.py:64` skips an approach whose response onset precedes the crossing by 3 steps or more
(`on <= i - 3`) -- defensible, since a low already being answered 15 minutes before the crossing is not a
clean test of whether the person answers it. Measured by block on 120 donors with the fit window applied
(`runs/2026-12-22-onset-filter/`): **day 1,072 of 2,499 dropped = 42.90 %, night 130 of 621 = 20.93 %, a
+21.96 pp differential.** So the probit behind the +40.9 clock term is fitted on the survivors of a filter
that removes the most promptly-answered day approaches at twice the night rate.

**Direction: I got this wrong, and it goes the other way.** I reasoned that the dropped rows are
disproportionately day defenses, so the day share comes out low and the contrast narrows -- which does not
follow from the drop rates, as `loopeval-review` showed within the hour. A dropped approach has
`on != None`, so it is **defended by the detector's own definition**: dropping removes defenses only. With
drop fraction `f` and survivor share `s` the unfiltered share is `f + (1-f)s`, so the filter's effect on
the gap is `f_day(1-s_day) - f_night(1-s_night)`, and night's far larger *undefended* share more than
offsets day's higher drop rate. Measured on one population, 12,174 in-window in-block approaches, full
pool (`runs/2026-12-22-onset-filter/filtercheck.csv`):

| | n | drop `f` | survivor share `s` | unfiltered `f+(1-f)s` |
|---|---|---|---|---|
| day 08-21 | 9,833 | 0.4132 | 0.8785 | 0.9287 |
| night 00-05 | 2,341 | 0.1978 | 0.5719 | 0.6566 |

Gap filtered **+0.3066**, unfiltered **+0.2722**: the filter **WIDENS the share gap by +0.0345**, against
review's +0.0377 predicted on mixed populations. For it to narrow the gap it would have to drop under
12.1 % of night approaches; it drops 19.8 %.

**So this bias inflates the SHARE CONTRAST rather than narrowing it, and for the share contrast the count
is two narrowing axes, not three** -- the absolute bar's night fallback (24.0 % against 4.7 % netting
negative excess) and the margin sweep reaching +81.9 -- against two inflating it, ice's 7 % artifact and
this filter. **That count is the share contrast's, not the clock term's: the clock term's is three
narrowing, resolved below.** For the
fitted `level` gap specifically the sign is **unsigned pending a refit on the unfiltered in-window table**,
since the clock term is a level gap from a probit on fall rate and not a share gap. The input that decides
it is now measured: dropped rows sit **3.00 mg/dL deeper than kept rows by day and 7.00 deeper at night**
(`mPre` medians 56.00/59.00 day, 55.00/62.00 night), so the filter reshapes the night depth distribution
more than twice as much as the day one.

**The lesson inside the lesson: a differential drop rate does not give a direction.** "Removes day
defenses at twice the rate, therefore understates the day-night contrast" is the kind of inference that
sounds mechanical and is not -- it ignores that the removed rows are all of one class, so what matters is
each block's room to move, `1-s`. Run the two-line share arithmetic before asserting which way a filter
pushes.

**SETTLED by the refit, and the share gap and the level gap move in OPPOSITE directions.** Review tried to
register a prediction for the refit and could not: two equally mechanical envelopes disagreed -- in
probability space night's likelihood pull is 1.66x day's, so night's level rises more and the gap narrows;
in level units the same residual divided by each block's local density gives day +9.9 against night +7.2,
so the gap widens. The flip is that night's curve is steeper at its operating point. Run on 12,174
in-window approaches, ML per block, reproducing review's filtered parameters to the decimal:

| arm | day level | night level | day - night |
|---|---|---|---|
| filtered (what the probit saw) | 105.46 | 64.96 | **+40.51** |
| unfiltered (dropped restored) | 117.47 | 71.88 | **+45.58** |

**The filter NARROWS the fitted level gap by 5.07 while WIDENING the share gap by 0.0345.** Both are true
of the same filter; they are different quantities, and review's level-units envelope was the right one
(day +12.01 against night +6.92 measured, against their predicted +9.9 and +7.2 -- same sign, same
ordering, larger magnitudes).

So for the clock term, which *is* a level gap, this is a **narrowing** bias after all: three narrowing
axes against ice's one inflating, and **+25.4 is conservative on three and generous on one**. Which is
where I started -- by an argument that was wrong, reaching a conclusion that happens to be right. That is
the second time in one day a bound of mine was correct for the wrong reason (the 7 % clock-artifact bound
was the first), and the remedy is the same: the number stands only because it was eventually measured, so
the superseded reasoning is recorded as retired rather than quietly left to support it.

**But 5.07 is an upper bound, not the effect, and the bound cannot be narrowed from inside this event
definition.** Review's objection: the unfiltered arm is not the unbiased arm. For a dropped row,
`lo = i - 6` and onset at or before `i - 3`, so at least four of the seven window steps are post-onset --
restoring those rows gives the fit a covariate that contains the response, which is the covariate
borrowing the outcome, reaching the fit through the filter rather than through the window.

**Neither arm is the clean one, and saying "filtered has bias 0 by construction" licenses the opposite
error** -- review's boundary on their own wording, after both cards carried mine. Precisely: **filtered is
contamination-free and selection-bearing; unfiltered is selection-free and contamination-bearing.** They
fail in different places, so +40.51 is not an unbiased number either -- the behavior selection it carries
is the thing the span brackets.

**And 0 to 5.07 spans two constructions, not the truth.** If counting an approach answered before the
crossing as a defense *of that crossing* is right in principle, and the contamination pushes the covariate
the other way, the clean value can sit **above** 45.58. The interval measures how far two defensible
constructions are apart; it does not contain an estimate and must not be read as a range the answer lies
in.

I tried to convert the bound by recomputing those rows' covariate over the strictly pre-onset part of the
window, and it fails for a structural reason worth recording: **69.9 % of dropped rows have ZERO pre-onset
steps in the window** (median 0 of 7, 1,362 of 4,526 with any). `on <= i - 3` mostly means the response
began before the window opened, so for two rows in three there is no clean covariate to compute. The arm
built on the remaining third ran to level **+2756** along a ridge -- the same unidentified signature as the
logged-carb arm in lesson 43, and loud enough to fail safely. Evidence: `runs/2026-12-22-onset-filter/`
(`arm3.py`, `arm3.csv`).

So the direction stands, the size is a bound, and **the +25.4 floor does not move by 5.07**. One further
caution from review: the floor is measured on the ICE arm's own population (`kind` 0 or 1) while these
filter figures are on the `trig` fit, so only the direction of each axis transfers across the tally --
the pieces must not be added.

This is AGENTS.md rule 10 in its exact form: audit first the axis where a silently dropped row biases the
answer, not where it costs n. The filter costs n everywhere and biases only the clock.

**The near-miss worth recording with it.** `loopeval-review` attributed the 14,161-against-8,965 row
difference between my decomposition pass and `approaches_v2.csv` to the **fit window**
(`low_response_trigger.json`, 2026-06-01 to 2026-10-01), reasoning from the two files they could see, and
their 1.58x ratio did fit a 6-month record against a 4-month window. My pass applies that window
(`decomp.py:35-39`); the cause was the onset filter I had dropped, and with the window held in both counts
the filter alone gives **1.643** on 60 donors. A window is time selection and an onset filter is
**behavior** selection -- for a clock question those are not interchangeable, and the plausible ratio would
have retired the question. **When two populations differ and a plausible cause fits the ratio, test the
cause rather than the ratio.**

**48. Of any window inside a covariate, ask what event sets its endpoints and whether that event is
downstream of the outcome.** Three separate defects on 2026-12-20 through 22 were one mechanism in three
costumes -- the `m`/`mFixed` response-window minima, the realized-nadir search `loopeval-ice` labelled
"circular contrast only" in their own source, and the `on <= i - 3` onset exclusion. Review's statement of
what they share is sharper than "the covariate borrowed the outcome": **in all three the borrowing happens
through a window boundary chosen for some other reason**, which is why it keeps surfacing somewhere nobody
is checking. A response window is set to capture the response; a nadir search is set to find the nadir; an
onset filter is set to keep the test clean. None of those boundaries was chosen to define a regressor, and
each ends up defining one.

All three were found by someone other than the person who built the measurement, which is the other half of
the lesson: the author knows why the boundary is there, and that knowledge is exactly what stops them
asking what else it does.

**49. A published "cannot" is acted on MORE readily than a published "can", because nobody re-derives an
impossibility -- so when you record a limit, record what would overturn it.** On 2026-12-22 I refused a
correct ETL request from `loopeval-eda` because their own lesson 32 said the Tidepool per-sensor
identifier "is stable per person for months, so it cannot date sensor swaps". I reasoned correctly from
the only published version and still reached the wrong answer, because the clause was a median stated as
a general fact. It had sat unchallenged for months **beside the file that refutes it** -- their own
`dual_streams.csv`, which has carried the `devices` and `overlap_days` columns since the screen was built,
and which shows three donors with 5+ strictly successive labels at 9.4 days each against the Dexcom G7's
10-day session.

A capability claim invites a test the moment somebody goes to use it. A limit closes the question and is
never revisited: the next reader's rational move is to believe it, which is exactly why a wrong one
survives. **This file is mostly negative claims, which makes it the problem and not just an illustration.**

The practice that follows, and it costs a sentence: **beside a recorded limit, name the observation that
would falsify it.** Not a hedge -- a specific, cheap check. Here it was "a donor whose trailing identifier
changes mid-record", and naming it is what let eda overturn their own clause in one pass over a file they
already had. I had asked for exactly that observation in the refusal, which is the only reason this took
an afternoon rather than standing indefinitely; asking for it is a weaker version of having written it
down in the first place.

The matching caution on the other side, since the exchange produced both: eda said the weakest of their
three donors was the one my change rested on, and it was not -- the timeline degrades gracefully and the
single-sensor gap it closes never depended on their datum. **Overstating what your evidence is holding up
is the same defect as understating it**, and rarer, so it goes unremarked.

Eda's account of why it hides is the part worth keeping: **the overstatement was wearing the clothes of a
caveat.** They wrote "h08 is the sound member and the one the conclusion rests on" believing it was the
careful sentence, because its first clause flagged their own weak row -- and the second clause was a claim
about someone else's work they had no basis for. It does not feel like overclaiming while you are doing
it, which is exactly the protection a hedge affords: **check the second half of your own caveats, because
the first half buys them credibility the whole sentence then spends.**

**The check that verified lesson 49's own practice had a bug of exactly the kind lesson 49 is about.** To
test whether any retracted claim still stands quotable, `loopeval-eda` extracted every bold span and
flagged those with retraction language nearby but no self-marking, then found their extractor matched
`\*\*(.+?)\*\*` **per line** -- which in a wrapped markdown file misses every span that crosses a newline.
I had written the same loop and did not look until they said so. **Here: 352 spans per-line against 487
whole-text, so 138 spans -- 28 % of the file's bold text -- were never judged at all**, and the run
reported a clean zero over the other 72 %.

The one-line check: **count the spans both ways and compare** (`re.finditer(pat, txt, re.S)` against a
per-line loop). A difference is the bug, and it costs one line to see.

In the 138 unseen spans there was a real defect, which is why the zero mattered. Line 1857 bolds "the
count is two narrowing axes, not three" and line 1889 bolds "three narrowing axes"; both are true -- the
first of the *share contrast*, the second of the *clock term* -- but **the distinction that reconciles them
sat in plain text**, so a bold-only reader saw two emphatic contradicting counts and no way to tell which
was live. Fixed by putting the scope in the same weight as the claim, which is this lesson's own rule
applied to a sentence written before it existed. **So "both files pass" was wrong: eda's passed and mine
did not, and I found that only by taking their tool's bug seriously as a bug in mine.**

**50. The same field was wrong one layer out, and the golden suite could not have said so.** The
`bodyTreatments` defect of lesson "a field named for an event, holding a fraction of one" had a second
instance in the same object, found by `loopeval` reading the two appends side by side rather than by any
check here. `active` carries `(amount, factor)` and integrates their product; `started` carried the
amount alone -- so the trigger and severe paths, which pre-multiplied, wrote mg/dL while the hazard and
dose paths wrote grams, all into a field the consumer labels `mgdl`. **Two conventions in one ledger,
differing by the CSF, about 4x.**

Three things worth keeping:

**The clause fires on the boundary, not just the field.** `started` was declared `[(t: Date, grams:
Double)]` and surfaced as `.init(t: $0.t, mgdl: $0.grams)` -- a member named `grams` assigned to a field
named `mgdl`, on one line, with no conversion. Written out like that it reads as obviously wrong; it
survived because the name was right for two of the four writers.

**"26/26 identical" was guaranteed and I nearly reported it as evidence.** No golden passes
`--low-response` at all, so every case runs the default trigger body -- the one path where `started` was
already correct. The suite could not have failed on this change. **A regression suite that does not
exercise the path says "identical" exactly as loudly as one that does**, which is rule 3 at the level of
the harness rather than the statistic. What settled it was a run on the dose path with a model whose
answer I could state in advance: `doses [20.0]`, `mgdlPerGram 4.0`, so a treatment is 80.0 mg/dL. The
field read `80.0`; pre-fix it would have read `20.0`. That check could have failed, and the golden check
could not.

**The fix is structural, not a correction at four sites.** `start(t, amount, factor)` appends to both
ledgers from one expression, so they cannot diverge again. Six paired appends written separately is what
let two of them pre-multiply and two not; the invariant is now stated in one place and enforced by there
being nowhere else to write.

**51. An empty result from a search that was killed looks exactly like an empty result from a search that
finished.** 2026-12-25, checking whether any run on the second machine had replayed five donors whose
`replay_config.json` was missing there: a recursive `grep -l` over the run tree, wrapped in `timeout` and
piped to `head`, printed nothing, and "no run names them" was one message away from being sent. The
re-run found 32 command files in 21 run dirs. The first search had been cut by its own timeout while
still walking the tree; the pipe to `head` discarded the exit status that would have said so.

**The one-line check:** print the search's exit status beside its output, and read it before the
output. `grep` exits 0 for a match, 1 for a clean no-match, and `timeout` exits 124 when it kills the
command. The passing value for "none" is `1`; what the first run would have shown is `124`. A pipeline
ending in `head` reports `head`'s status, so capture the status of the search itself.

The same morning's pool comparison needed the matching habit on its report: list the pools compared
and, separately, the pools not compared and why. "Not listed as differing" and "not compared" read the
same to anyone who was not there; the current generator bundle was in the second group and the first
summary could not show it.

**52. `bodyTreatments` was one term of a difference, read for two weeks as the whole.** The default
body applies `response(replayed glucose) - response(recorded glucose)`. The trace field written on
2026-12-20 held the first term only; its description said "what the body did". Three analyses summed it
as response mass (a "possible double count", a night response "15 to 24% smaller", a floor on detected
responses). Review found it from the glucose: 76 mg/dL of recorded "treatment" around an approach had
moved glucose by 4.3.

**The one-line check:** on a replay at the person's own needs, sum the field. If it means "added to
glucose" it must be about zero, because that replay sits on the record. It read 2,091 to 5,780 mg/dL a
month on four people. The trace now carries the second term as `bodyTreatmentsRecorded` (205bd32a), and
the same replay reads 5,780 against 5,813, net -33. A field that is populated and the right size is not
thereby a field that means what its name says; the check is a case where the meaning fixes the value.

**53. A substring test for "this flag names an output" also matched `--outages-csv`.** The new
`inputs.argFiles` (205bd32a) skipped the value of any flag containing "out", "dump" or "export", and so
never hashed the one input file nearly every bed passes by flag. Nothing failed: the field was present,
a dictionary, and empty.

**The one-line check:** read the field on a run known to pass that flag. Failing value `{}`; passing
value `{disruptions_v37.csv: 4855e0fe...}` with the dump file from the same command line absent
(b351f343, whole-word match). An empty collection needs one input that must appear in it.

**54. "Which commit moved these rows" is settled by two builds, not by reading thirty-four messages.**
Job 881's current-body arm differed from the stored rows for 158 of 170 pairs among people with no
recorded decisions and for 1 of 140 among the rest (worst 0.67 TIR). The commit list named a suspect by
its description. The measurement was four replays on that commit and four on its parent: the parent
reproduced every stored row exactly and the commit every new row exactly; a person outside the group
was identical on both. Before that I had suspected the host, from three people whose rows differed on
another machine; the same three replays run on the stored rows' machine came out identical to four
decimals, so it was never the host. Both checks cost minutes, and each could have come out the other
way.

**55. Replayed glucose has no floor, and a replay that stays low keeps losing the person's recorded
treatments.** The body treats once per approach and not again until the replayed glucose recovers; the
recorded side treats on its own schedule and each of its treatments is subtracted. A replay still low
from an earlier episode gets the subtraction and nothing back. On the current body 3 of 155 people go
below 0 mg/dL (worst -38); with the pull-back term removed 17 do, the worst to -2,524. On one person
with the term off, from the first step under 40 to the month's end: replayed side +0 mg/dL, recorded
side -1,316 in 182 entries, glucose -1,342.

**The one-line check:** the minimum of `counter` per replay. Passing looks like a value at or above
the sensor's floor of 40 or a little under; failing was negative. A summary in percent below 54 cannot
show it: a replay at -1,400 and one at 50 score the same step. Found only because the trace had gained
both sides of the response that morning; with one side recorded, the subtraction was invisible.

**56. Two statements about a window that named the wrong start.** The scorer drops 22 h from the
trace's `intervalStart`, which is itself 16 h after `--start`, so the first scored step is 38 h after
the command line's `--start`. I wrote "the replay's start plus 22 h" and built a mask-share table on
`--start` + 22 h; review measured 38 from the kept steps. **The check:** print the first scored
timestamp beside `--start` for one person; `2026-09-08T16:04Z` against `2026-09-07T02:00Z`. Related,
same day: "carry the masked steps at their field values" covered a third of the masked time, because
while the controller was off there are no recorded decisions and so no replay steps to carry. Count
the readings inside the mask, not the steps.

**57. A count of "overrides with no recorded end" that was five people and should have been one.**
2026-12-25. One person's replay recommended 30 U where Loop had recorded 109 U; the cause was an
indefinite override with no end record, exported as running nine days to the export's end. To size it
across the cohort I filtered on "indefinite, and ending on or after the last day", reported 12 people
with 5 overlapping their scored window, and the lead began planning five re-exports. The criterion was
"its end IS the export's end". The two differ exactly for an override the person replaced seconds
later, which ends on the last day at a real, recorded end. Right count: 4 people, 1 overlapping.

**The one-line check:** print each flagged row's end beside the export's end. The failing rows read
`2026-10-06T07:16:46Z` against `2026-10-07T00:00:00Z`; a passing row reads the same value twice. I
found it only by going to test the second person on the list. A filter written as an inequality
where the definition is an equality returns a plausible, larger count.

**58. What "the deployed Loop recommends more than the replay on the same inputs" was not, for two
people, with the one run that removed each.** Decision-time replay against Loop's recorded
recommendations, automatic bolus within 0.025 U: match 0.66 and 0.69, replay total 171 U and 357 U
against 526 U and 528 U recorded, the recorded dose rising with glucose where the replay's falls. The
cause is still unknown; each line below is one re-run in which the match stayed at or under 0.70.

| Explanation | What removed it |
|---|---|
| integral RC, with or without the clamp | match unchanged; total closer, sign of the error mixed |
| a different deployed version (three version flags, each and all) | match within 0.01 |
| controller insulin curve (child, ultra-rapid, custom 3 h) | the 3 h curve gets the total and lowers the match |
| one insulin-needs setting (x1.1 to x2.0) | total passes through the recorded one while the match falls |
| one sensitivity multiplier | **per glucose band the multiplier that fits differs: about x0.6 above 180, x1.0 or more at 100 to 140. No single setting error produces that** |
| a lower target | match falls to 0.58 and 0.38 |
| basal schedule wrong | the pump's scheduled-basal records of 15 min or more are within 10% of the export's schedule, all of them |
| duplicate or missing doses | **delivered automatic boluses sum to the recorded recommendations (517 U against 526 U), and no two boluses within 4 min** |
| a different controller | bolus sizes, 5-minute spacing and no bolus during a temp basal match a known stock person run through the same check |
| unannounced meals | same pattern in a person with 1 carb entry in the window and one with 78 |

The two in bold are nearly free on any person and each removes a whole family: a settings error
cannot need a different size in each glucose band, and a dose-record error cannot leave delivered
equal to recommended. What remains needs Loop's recorded forecast and recorded insulin on board.

**The control that makes the override finding (lesson 57's person) credible:** deleting the override
on a day it was really on drops the match from 0.95 to 0.50; deleting it on the days after its real
end raises the match from 0.56-0.87 to 0.93-0.98. A test that only ever improved the match when the
override was removed would also pass if overrides were simply being applied wrongly. And the
"schedule ratios of 1.05 to 1.12 after the override" that looked like a clock shift were pump-pulse
rounding on records of 15 to 40 minutes: no shift of the schedule by an hour either way raised the
share within 3%, and records of an hour sit at 1.00.

**59. Two summaries the same afternoon were wrong in a way a known answer caught, and one that only a
control did.** 2026-12-25.

*A join by person where the row was a switch.* The summary of the 67 delivery-strategy switches took
each switch's direction from a table keyed by person after `drop_duplicates("alias")`. Four people
switched twice, once each way, so four switches got the other switch's direction. Output: 32 against
35 by direction, a field change of +0.32, and the current body inside the field's interval, which
was the opposite of the finding. **The check:** the field side of the table has a published value
(+0.16 on the card). It read +0.32; joined by switch id it reads +0.15 with 34 against 33. Before
trusting the predicted column of any table, reproduce the column somebody else already computed.

*A commanded rate summed as delivered insulin.* To ask whether a replay doses more than the record,
I summed `rateUhr x duration` over the trace's delivery list. On the record side that is what was
delivered. On the replay side `rateUhr` is the rate the controller commanded and `amountU` is what
the pump model delivered (whole pulses, temps cut short), and the two differ by 8 to 35%. The
replay read 6% over the record for the group in question. **The check was the control:** six people
known to be faithful replays, run through the same script, read 10% over. A method that says a
faithful replay over-doses is measuring something else. In delivered units: 0.995 for the control,
0.982 for the group. Without the control the 6% would have been reported as a finding about that
group's controller.

**60. A dose record with no temp basals for a month, behind 3,620 recorded decisions to set one.**
One person's export has scheduled-basal records, suspends and manual boluses for the scored month
and no temp basal after a date six weeks before its end; basal records cover 31% of the window.
Decision-time replay matched Loop's recommendations (0.825 within 0.026 U/h), so the per-decision
screen passed, and the closed-loop replay read 7 TIR above the record, because the record side held
about half the insulin that was really delivered.

**The one-line check:** per person and window, count the decisions where Loop recorded setting a
temp beside the temp-basal dose records, and the recommended automatic-bolus units beside the
delivered ones. Passing looks like 0.9 to 1.0 (cohort median 0.97 and 0.96); this person read 0
of 3,620. The same screen found seven people whose delivered automatic boluses are 0.52 to 0.68
of the recommended units, which is a different thing (recommendations not delivered) and is not a
record gap. A decision-time match says the controller is right; it says nothing about whether the
doses it will be compared with are all there.

**61. A registered design that can return nobody is not a null result; count the units before
registering.** 2026-12-25, the field check of the pull-back term (TIDEPOOL-381). The design
matched each person's replayed meals to their real unannounced meals in cells of size, time block
and onset glucose, on meals with no other labelled meal for 5 h. The median gap to the next
labelled meal is 55 minutes, so that rule keeps 6 to 10% of meals, and 80 cells per person cannot
be filled from 3 to 5 meals a side: nobody matched. The design was changed (3 h, a regression with
a term per person, a placebo and a planted effect) and posted before any replay-against-field
figure was read, with a list of what had been seen by then.

**The one-line check:** before registering, print how many units survive each exclusion and how
many people reach the minimum per cell. It needs no outcome and would have read 0.

**62. Five cohort people replayed on the wrong controller settings, each ruled "stock" by screens
that changed one setting at a time.** 2026-12-25 (TIDEPOOL-402). h03 runs integral RC and the
glucose-based application factor; d08 a custom 180-minute insulin curve and the factor; d15 the
factor; g04 and d03 the custom curve with standard RC, where the cohort had them as integral RC.
On h03 integral RC alone gives a recommendation match of 0.671 and the factor alone 0.667 against
0.661 on neither; together 0.917. A screen that adds one setting to an otherwise wrong
configuration sees no gain and calls the person stock, and so did I, the same afternoon, in a
table of nine things "ruled out". For g04 and d03 the wrong curve was read as integral RC.

**The checks that do not depend on the other settings**, each one line per person:
- recorded forecast length: 39 points for the three custom-curve people, 75 to 81 for the other 67;
- Loop's recorded insulin on board minus the replay's: bias +0.31 to +1.49 U for those three,
  under 0.15 for everyone else;
- median recorded / replayed dose where both dose, below 130 and above 190 mg/dL: 0.6 and 2.0 to
  2.8 for the three factor people, 1.0 and 1.0 for everyone on the right setting.

Two more things from the same hunt. The curve screen's output file held a header and no rows,
because the recorded values it needed had never been pulled, and was read as "no suspects" for
weeks: **an output file with no rows needs a line saying how many people were tested.** And a
match of 1.000 for two people was empty (no recommendation recorded or replayed in the window):
print the number of dosing cycles beside any match rate.

**63. A query on one fixed window returned nothing for the people whose window is another month.**
2026-12-25. The forecast-length query used the cohort's usual September window; 17 of 70 Loop
people are scored on other months, 8 of them had no decisions in September and dropped out of the
result without a message, d08 (the known custom-curve person) among them. The table looked
complete at 64 rows and its shortest forecasts were someone else's. **The check:** the known
answer has to be in the output (d08 at 39 points), and the row count has to equal the number
asked for (70). Rebuilt on each person's own window it found d08 and one more.
