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
   **unmasked**, silently, with no warning and no empty output to notice. On the box the replays run inside
   a container where `/Users/pete` is a symlink to the home directory; a rescore run from a plain shell
   outside it read one disrupted donor as 7,119 scored points instead of 1,411, worth +27 TIR, and turned a
   clean identity check into 296 donors "differing". Compare only stats whose masks were built the same way,
   and when a donor's point count moves at all, suspect the mask before the engine.

8. **Two stats sets in one run dir can sit under different masks, and the directory name will not say so
   (2026-12-15, TIDEPOOL-304).** In the broad bed's trigger run, `stats_v37/` holds per-replay stats scored
   on the run's own compact mask, while `stats_v37.pkl` holds the same replays scored on `disruptions_v37.csv`:
   the "v37" in the directory name refers to the outages the *replays* used, not the scoring. On that bed the
   two masks differ by mean 0.031 TIR, p95 0.097 and max 0.41, with scored-point counts up to 106 apart - the
   same order as the candidate effects being measured, so a delta table built across them reads as a signal.
   Take both sides of any comparison from one scoring run, and check it the cheap way: an arm the change
   cannot touch should come out at ΔTIR exactly 0.000 on every donor, not merely close. Related: lesson 7.
