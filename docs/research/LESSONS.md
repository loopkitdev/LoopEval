# Lessons — research

Numbered, newest last. Negative results, method traps, bars changed and why.

1. **A hash-keyed cache written without an atomic rename turns one interrupted write into a permanent
   wrong answer for one key (2026-12-17, TIDEPOOL-339).** The schedule-optimum study caches a candidate
   `therapy.json` per multiplier vector, keyed by md5 of (base, vector), via a plain
   `json.dump(U, open(out, "w"))`. One file was left truncated at 16,354 bytes, ending mid-object just
   under 16 KiB — the signature of an unflushed write. Because the key is a content hash, every later
   run that wanted that vector reused the poisoned file, so the failure was **deterministic for that
   one donor and invisible for all the others**. The same donor succeeded in a later study whose search
   explored different multipliers, and therefore different hashes, which made it look intermittent.
   - **The one-line check:** a cached JSON file must parse. `json.load` on every file in the cache
     settles it, because these files end in `]}` and a truncated one cannot balance its brackets, so
     parse-validity is a near-complete structural test for this failure mode. Run over the whole cache
     it found **86,415 profiles, exactly 1 corrupt**. The passing value is "parses"; the failing value
     was `DecodingError.dataCorrupted: The given data was not valid JSON`.
   - **The check that could have disagreed is cheap and the diagnosis that replaced it was not.** The
     recorded cause was "failed on a flag conflict", which came from a `--counter-reg-*` *warning* that
     all 140 donors emit, surviving as the only text after `p.stderr[-300:]` was truncated again by
     `str(e)[:200]`. Two truncations composed into a plausible wrong cause, which then propagated into
     the card, a published document's method line, a message to another role, and that role's report.
   - **Two fixes, in order of preference.** Do not write the cache to disk at all — hand the engine a
     temp file and unlink it, or hold it per worker in memory; at ~700 KB per entry the directory
     reached 67 GB and 90,909 files, 40% of everything on the box. If it must persist, write to a temp
     name and `os.rename` into place, which is atomic on the same filesystem.
   - **Never truncate an error string you have not read.** `[-300:]` and `[:200]` on an exception path
     cost more here than the disk did.
   - Evidence: `runs/2026-12-16-schedule-optimum`; the full message was recovered by monkeypatching
     `opt.run` to print it untruncated.

2. **Before deleting a derived cache, prove regeneration is exact, and chase the sample that misses
   (2026-12-18, TIDEPOOL-339).** Clearing the 67 GB above rested on the claim that the per-event
   profiles are a pure function of (therapy.json, multiplier vector, base) and that the vectors survive
   in the aggregates. Both are true, but the test that established it failed first on the case that
   mattered most.
   - **The test:** take sampled rows, rebuild the multiplier set from the vector recorded in the rows
     CSV, move the existing cache file aside, re-run the builder, compare bytes. First pass: **6 of 8
     byte-identical, 2 hash-misses, both shape-constrained arms** — the arms a population-pooling study
     needs. The misses were a defect in the *test*, which expanded the vector naively instead of calling
     `pack()` and its mean-1 renormalization. Corrected: **12 of 12 byte-identical** across free and
     shape-constrained, coupled and independent, k = 1/4/24, both bases.
   - **The dependency is worth more than the result.** Recovery is exact only because the CSV stores the
     **pre**-renormalization vector, which is grid-valued (0.70/0.80/0.90/1.00/1.10/1.25/1.40), so
     rounding it to 3 decimals is lossless and the division is recomputed at full precision. Had it
     stored the post-renormalization vector, 3 decimals would have been lossy and the cache would have
     had to be kept. Name that kind of dependency rather than reporting the pass rate.
   - A derived cache deleted on an untested claim is not recoverable by care afterwards.

3. **A near-zero whole-day average can be two real effects cancelling; resolve the axis before
   concluding absence (2026-12-18, TIDEPOOL-337, TIDEPOOL-349).** Three bodies agreed that the
   basal/sensitivity/carb-ratio day schedules people carry are worth about nothing against the same
   schedules flattened (replay +0.27, ICE generator −0.57, additive −0.09/−0.40 ΔTIR). This role read
   that as "there is no useful daily pattern". **That conclusion was wrong and is retracted.**
   - Resolved by local hour, the same replay data holds structure of **both signs**: the evening shape
     earns up to −0.81 TIR an hour (basal −0.67 of it), the overnight shape *loses* +0.17 to +0.31, and
     carb ratio earns in the morning (−0.16 to −0.26 across 07:00–10:00) while losing in the evening.
     The hourly swing is about five times the whole-day median it averages to.
   - **Dilution compounded the cancellation:** 15% of the 1041 have a basal schedule already flat to
     within a median daily max/min of 1.05, so flattening is a null operation for them and contributes
     an exact zero. The per-person medians read 0.000 while the means were large — that pattern in a
     result is the tell.
   - **The check that settles it is a dose–response on the intervened axis.** Split on how shaped the
     person's own schedule is: the flattest quartile loses 0.13 TIR to flattening, the most-shaped 0.59
     (Spearman −0.172, n = 1041), and in the evening band the most-shaped quartile earns 1.79 TIR at
     essentially unchanged insulin. Because the shape is removed and the same window re-run, that is a
     lever test and not an association (AGENTS.md rule 11).
   - **What genuinely failed is narrower and still stands:** a per-person fixed multiplier on the local
     clock, fitted on recent history, does not deploy, and 84 days does not fix it — the
     in-sample/out-of-sample gap does not close (+1.66 against +0.86 at 14 days, +1.65 against +1.08 at
     84). A large population pattern and an unrecoverable per-person fit of it are compatible, and only
     the second was ever tested.
   - **The general trap:** reporting a whole-day, whole-population average of a quantity whose
     components have opposite signs, over a population part of which has nothing to measure. Per
     AGENTS.md rule 1, name what each side counts and on which clock; per rule 7, enumerate the
     population before the number. Either would have caught this.
   - Evidence: `runs/2026-12-13-flat-schedules`; write-up `docs/research/SCHEDULE_DAY_SHAPE.md`.

4. **Matching the low side is part of the claim, not a robustness check (2026-12-18, TIDEPOOL-339).**
   Every ΔTIR in the schedule-optimum study was reported at unequal time below 70 until the user asked
   whether the comparisons matched lows, on the reasoning that nobody accepts more lows for range. Moving
   the flat comparison up its insulin dial until its time below 70 equals the candidate's collapses every
   arm: their own schedules +0.47 → +0.04, the 4-block shape +1.30 → +0.25, and the tuned insulin amount
   **+5.67 → +0.31 with a 0.00 median and 12% of people better off**.
   - **A dial sweep is the instrument**, since a one-block coupled multiplier on the flat base *is* the
     insulin dial, term for term.
   - **Do not drop the people whose dial curve is not monotone.** 30 of 140 are non-monotone in time
     below 70 (noise at 14 days on small percentages); excluding them selects on an axis tied to the
     outcome. Isotonic projection keeps all 140, and strict-exclusion, isotonic-all and
     isotonic-interpolated-only agreed in sign and size for every arm.
   - **Say which side of the match extrapolates.** For the insulin-amount arm, 71 of 140 fall outside the
     swept dial range, so its headline figure must be read on the 69 that interpolate.

5. **Ask the binary, not the source, for a flag's spelling (2026-12-18).** A handoff told the next
   study to use `--candidate-insulin-needs-hourly`. **No such flag exists**; it is
   `--candidate-needs-hourly`. The declaration does not contain the name —
   `SimulateFlags.swift:225` is `@Option(name: .long)` on `var candidateNeedsHourly`, so
   ArgumentParser derives it — and the help text beside it opens with "Per-local-hour INSULIN-NEEDS
   multipliers", which reads like a name and is not one. The behavior described in that handoff was
   right; only the spelling was invented, by reading prose as an identifier.
   - **The check:** `loop-eval simulate --help | grep <flag>` on the built binary. One line, and it
     disagrees immediately.
   - **The signal that was read past:** `grep -rn "candidate-insulin-needs-hourly" Sources/` returned
     **nothing**, and a second, looser grep for `insulin-needs` then matched the help text, which was
     treated as confirmation of the name. An empty result for the exact string you are checking is the
     answer, not a reason to loosen the pattern until something matches. This is AGENTS.md rule 5 in
     flag form: the artifact was opened and the thing quoted was not the thing in it.
   - Cost if undetected: an unknown-option error in an overnight job file, found the next morning.

6. **An instantaneous dose carries its volume with no duration; a rate-based allocator credits it zero
   (2026-12-18, daily-pattern study).** Building a per-local-hour table of delivered insulin, each dose
   was turned into a rate (`volume / duration`) and spread over the hours it spanned. Every bolus in
   `doses.json` has `startDate == endDate`, so duration is 0, and the zero-duration branch wrote
   `0.0` units. The table was **basal-only** while looking entirely plausible: a basal-only day
   profile is smooth, sensibly shaped, and peaks where you would expect.
   - **The one-line check:** per-person daily insulin total against `persons_pooled_valid.csv`'s `tdd`,
     one row per person. Failing value: median 12.8 U/day against the table's 38.1, correlation 0.47.
     Passing value after the fix: 38.9 against 38.1, correlation 0.934. The residual spread is
     expected and must be stated — the table's TDD covers the 14 days *before* each window
     (`replay_inputs.tdd`), the new table covers the window, so they are different days by construction.
   - **What localized it was a second quantity that passed.** Glucose from the same extraction matched
     the same table exactly (TIR and time-below-70 correlation 1.0000, median absolute difference
     0.000), which placed the fault on the insulin side rather than in the window or the clock. Compute
     one statistic you already know the answer to per axis, not one overall.
   - A smaller instance of the same bug class, found by the same check: basal-record **gaps** were not
     filled with scheduled basal (a gap means scheduled basal is running, per AGENTS.md's data traps).
     Worth 2.9% of basal here — real, and far too small to explain the 3× discrepancy, which is why
     the check had to be re-run rather than assumed fixed after the first repair.

7. **`pgrep -f` matches the waiting loop's own command line (2026-12-18).** A background job was watched
   with `until [ -z "$(pgrep -f 'python3 sched.py')" ]; do sleep 10; done`. The pattern matched the
   `until` loop's own shell, whose command text contains that string, so the loop waited on itself and
   could never exit. Two such waiters ran for over an hour reporting a job that had in fact **crashed
   within a second**: `multiprocessing.Pool` at module level under the spawn start method, with no
   `if __name__ == "__main__"` guard. The empty log read as "buffered output from a running job" and
   was in fact the whole story.
   - **The check:** `ps -o pid,etime,%cpu -p $(pgrep ...)` — the matches were the waiters, at 0% CPU,
     and no Python process existed. Better, match on something only the real process has (the
     interpreter path), or wait on the PID you launched.
   - **A silent failure in the watcher is worse than one in the job**, because it converts a crash
     into an indefinite wait, and the usual signal of a crash — no output — is exactly what a buffered
     pipe looks like. Have the job itself write a terminal line (`echo EXIT=$?`), so the log
     distinguishes "not finished" from "finished badly".

8. **A sentinel argument that means "no override" can mean "no override of the person's own setting",
   not "the neutral setting" (2026-12-19, TIDEPOOL-353).** A reused replay helper took a multiplier
   dict `m`, and `m=None` skipped writing a schedules JSON, so the replay ran the donor's *own*
   schedules. In that study `own` and `flat` were two different arms: `own` was `m=None` and `flat`
   was `m` = all-ones, which still goes through the profile writer and produces a genuinely flat
   schedule. A cross-application script written against the same helper passed `None` and labelled
   the rows `flat`, which would have measured every gain against the wrong baseline — and a vestigial
   empty `flat/<alias>/` directory left over from an earlier study made the mistake look confirmed.
   - **The check:** a flat baseline must differ from the own-schedule arm for anyone whose schedule
     is not already flat. `flat_tir == own_tir` for most people is the failing value; here it was
     caught before scoring because both arms existed in the source run and could be compared.
   - More generally, when a helper's "do nothing" path is the *uninstrumented* path, it produces the
     deployed behavior, not the neutral one. Name such arms after what runs, not after what is absent.

9. **A control that should be an identity is a measurement, not an assumption (2026-12-19,
   TIDEPOOL-353).** Shaping only the sensitivity schedule and setting the shape to 1 should make the
   dose-time and mid-absorption ISF regimes bit-identical, because a constant ISF has nothing to
   integrate. It was identical for only 51 of 140 people on one half and 32 on both. The cause was
   not overrides — the baked/raw ratio was identically 1 for all 140, which ruled that out in one
   query — but **schedule eras**: flattening a schedule that the donor edited mid-window flattens
   each era separately, so the "flat" timeline still steps at the era boundary and the regimes
   diverge. People whose flattened ISF has one distinct value had a median gap of 0.000 against
   0.139 for those with four.
   - **The check:** subtract the two regimes' control arms per person and count the exact zeros.
     Reporting the median difference alone hides it: the median was 0.053 TIR while the max was 5.8.
   - The finding survived re-running the whole contrast on the 32 people with an exact identity, so
     the leak did not create it — but that subset is defined by *having never edited a schedule*,
     which is a population statement, and the re-run is what licenses the claim, not the median.

10. **A TIR gain quoted against a comparator sitting at a different low-side operating point is
    mostly that operating point (2026-12-19, TIDEPOOL-339).** The schedule-optimum study's
    level-only arm — one multiplier on insulin needs, no shape — beat people's own settings by
    **+5.67 TIR**. Moving the comparison arm up its own insulin dial until its time below 70 equalled
    the candidate's left **+0.31**, with only 12% of people better off. Nearly the whole headline was
    the arm buying range with lows, which the raw contrast does not price. The shape arms, by
    contrast, kept most of their (much smaller) gain through the same matching, which is what makes
    the collapse a statement about the level lever and not about the method.
    - **The check:** before quoting a TIR delta, print the two arms' time below 70 side by side. If
      they differ, the delta is a mixture of a therapy effect and a move along the insulin dial, and
      it has to be re-scored at a matched low-side point before it means anything.
    - Dial curves are not always monotone. Project them isotonically (pool adjacent violators) rather
      than dropping the non-monotone people: that filter selects on the very axis the outcome is
      measured on. Say which side of the dial extrapolated.
    - It reproduces across candidates and across roles — but **by the same matching method** in every
      case, so a flaw in dial-matching would produce all of the replications. Independent
      confirmation would need a comparator built some other way.

11. **A simulated body configured by environment variables has a default body, and it is not the one
    the world was built with (2026-12-20, TIDEPOOL-2).** The sim-of-the-sim plant reads its
    counter-regulation threshold, counter-regulation gain, rescue-eating probability and rescue size
    from `SOS_*` environment variables at import. `SOS_RESC_P` defaults to **0.0** — no rescue eating
    at all — and `SOS_CR_GTH` to 70 rather than the 54 this world is named after. Re-running cells
    from a shell without the launch script's exports produced twenty arms that completed normally,
    wrote full-length CGM, railed at 39 mg/dL, and were a different patient.
    - **The check:** count the plant's rescue events per cell and read them beside a stored cell for
      the same subject at the same dial point. The failing value was **0 rescues** in cells where
      glucose was lowest, against **29 and 43** in the stored cells on those same subjects; the CGM
      length, the exit status and the metric tables all looked fine. A zero that sits next to a
      non-zero is the whole signal.
    - After restoring the exports, the stored dial points reproduced to the printed digits
      (−0.54, +0.27, +1.73, +4.21, +6.24), which is what established the environment was right —
      not the absence of an error message.
    - A run script that exports configuration is a configuration file with no reader. The driver now
      refuses to start unless all four variables match, and the guard was tested by running it
      without them before it was trusted.

12. **A failure that reproduces under one configuration and vanishes under another is evidence about
    the configuration, not a transient (2026-12-20, TIDEPOOL-2).** The same plant subject crashed
    simglucose's ODE solver at three dial points under the world's real settings and sailed through
    them under the defaults. Read the other way round — "it worked on the retry, so October's crash
    was noise" — it licensed a conclusion that the solver breaks on the subjects the plant drives
    lowest, which there was no evidence for. The crash is real and it is caused by rescue carbs
    landing during a deep low, which is exactly the behavior the defaults had switched off.
    - It is also **not monotone in the dial**: the same subject fails at ×1.25, ×1.50 and ×1.75 and
      completes at ×2.00. So "it failed at the top of the dial" cannot be assumed either; print the
      per-cell outcome and compute the curve on the subjects present at every point beside the curve
      on whoever survived each point.

13. **Sweep the comparison dial in both directions, or you select on the sign of the difference
    (2026-12-20, TIDEPOOL-349).** To re-score the hour-resolved day-shape result at matched lows,
    the flattened comparison arm has to be moved along its own insulin dial until its whole-day time
    below 70 equals the deployed arm's. I swept **upward only** — ×1.05 to ×1.20 — on the assumption
    that flattening a schedule gives up lows that matching must hand back. It does not: for 64 of
    150 people the deployed arm has *fewer* lows than the flattened arm already at ×1.00, so those
    need the comparison moved **down**. Only 83 of 150 fell inside the one-sided dial, and those 83
    are exactly the people whose low-side difference has one sign — the outcome axis itself, i.e.
    lesson 10's filter applied by accident three hours after writing it.
    - **The check:** before scoring, print how many people's candidate-arm time below 70 falls below
      the dial's bottom point, inside it, and above its top. The failing read was
      `inside 83, below 64, above 2`; after adding ×0.80–×0.95 it was `inside 146, below 1, above 2`
      of 149. A one-sided dial that happens to cover everyone and one that covers the half you want
      look identical in the output table.
    - The selection was not harmless: on the 83, whole-day time in range for flat-minus-deployed read
      **+0.948** and every band landed between +0.858 and +1.267. On the full two-sided dial and all
      146 matched people it is **+0.211** (95% CI −0.054 to +0.486, median +0.007, flat ahead for
      exactly 50% of people), and no band's interval excludes zero. Same data, same scorer; the half
      the dial reached was the whole result.
    - What survived: the deployed day shape earns nothing once whole-day lows are matched. The
      evening band, the one distinctive raw number, goes from −0.537 to −0.030 (CI −0.536 to +0.421).
    - A second check that the correction is real rather than noise: the per-person raw-to-matched
      shift correlates with the matched multiplier minus one at +0.64 to +0.85 across the five bands,
      so the dial is moving the bands, not the sampling.
