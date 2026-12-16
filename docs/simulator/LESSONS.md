# Lessons — simulator (replay)

Numbered, newest last. Negative results, method traps, bars changed and why.

1. **Carb-ratio edits: the replay already gets the insulin right; the prediction gap is not meal insulin
   (2026-12-14, TIDEPOOL-296).** The replay gives the person's manual boluses verbatim, so a carb-ratio edit
   could not reach meal insulin. That looked like the cause of the scoreboard's carb-ratio miss: ΔTIR about
   2–3 points short in each direction. An opt-in `--candidate-meal-bolus-follows-cr` (branch
   `replay/cr-follow`, not on main) scales each meal bolus by crField/crCandidate on the carbs it covered.
   - **The switch works but changes nothing that matters.** On calibration people's carb-ratio edits (99 people,
     118 edits), manual insulin follows the edit (log slope 0.61 on log CR ratio). The scoreboard statistics
     barely move: ΔTIR bias −0.78 → −0.78, r 0.32 → 0.33, spread ratio 0.45 → 0.49.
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

4. **The replay's under-dispersion is not the body ISF level (2026-12-14, TIDEPOOL-300).** On the calibration
   people's settings edits (322 events, 228 people), a body 25 % more sensitive than the calculated one widens
   the predicted ΔTIR spread only from 0.40 to 0.45 of the placebo-netted reference, with r flat at about 0.36.
   The schedule ISF body overstates low-side change (Δt<70 ref~pred 0.75 → 0.39). The body ISF default stays
   (Pete, 2026-11-17). With lesson 1, what is left is behavior. Evidence: `runs/2026-12-14-replay-predboard/`
   (score_isf{sched,125}_cal.log).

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
