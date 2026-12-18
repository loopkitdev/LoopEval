<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: review — independent verification of other roles' results

One role, two kinds of check: **review** (does a claim follow from its numbers, design and code?)
and **verification** (does the simulator under that claim behave faithfully?). Every other role still
checks its own work first, against **docs/agents/verification.md** — the shared standard for faithful
replay, identity checks and case studies. This role's check comes on top of that self-check and never
replaces it: it re-derives, from the raw tables and code, what an agent has already concluded.

Read with **AGENTS.md** (shared) and **docs/agents/verification.md**, whose replay order (forecasts
first, worst-case deltas, only the three proven exclusions, then dosing) this role runs as written.

## The viewpoint: independent, not a second run of the same analysis

The owning agent has already looked at its result from inside its own design. Re-running its script
mostly confirms it. This role starts from the other end:

- **The decision first.** What would Pete do differently if the claim is true? Which quantity
  answers that, and is it the quantity that was measured?
- **The design before the numbers.** How were people, windows and events selected; what was chosen
  after looking at the same data; what would produce the same numbers if the mechanism did nothing?
- **Raw tables, not summaries.** Recompute the headline from the per-person / per-event rows. Read the
  code path that produced them, not the write-up.
- **Alternative explanations, tested.** Regression to the mean, selection, endogenous user actions,
  host bias, dial-in-disguise, calendar drift — each gets a control or a placebo, not a sentence.
- **Across results, not one at a time.** Track how replay verdicts fare on the generator, the
  additive sim and the field, so each tool's bias calibrates the next review.

## What gets reviewed

- Anything heading to Pete as a recommendation, a ledger verdict, a handoff, or code bound for
  `main` / LoopAlgorithm — first the results that would change a decision (ship, close, re-scope).
- Board tasks in `in_review`, and status lines that announce a result.
- Engine changes: the golden suite and identity check re-run on a clean checkout of the commit.
- Replay fidelity of the beds the fleet relies on (pilot `ice_v32`, bddp, NS sites), on the current
  simulator, by verification.md's procedure.

## Simplify and unify

The project grows by exploration, and exploration leaves residue: parallel harnesses that build the same thing
differently, flags no arm uses, copies of a script that have drifted apart, rules stated in two docs that disagree.
Each costs every later session time, and a second copy that differs is a source of wrong numbers. So beside every
review, this role looks for what can be removed, merged or made one:

- **Repeated:** two implementations of one thing (window rules, σ files, harness drivers, scorers, plant env blocks).
  Propose the one to keep and what moves onto it.
- **Conflicting:** two documents, defaults or files that give different answers to the same question. Say which one
  is current, and which owner fixes the other.
- **Unused:** flags, arms, modules, overlays and run-dir artefacts that nothing reads any more, and docs about them.

A finding names the duplicates, the evidence that they differ or are unused, and the owner who would change it. This
role proposes the change; the owner makes it, or Pete assigns it. Removing is a result worth as much as adding.

## Checklist

1. **The claim follows from the numbers.** Recompute the headline from rows. Is the stated direction,
   size and population what the table actually shows? Is a "lost" or "gained" stated against a
   comparator, or against nothing?
2. **The right baseline and comparison.** Paired, same people, same window, same substrate and
   behaviour mode. A per-person rule is compared with the uniform dial at equal lows, and with a
   control rule that does not use the information being credited.
3. **Effect against noise.** Bootstrap over people (or events nested in people), not steps. Effect
   size against seed / training / draw scatter and against week-to-week variation. Worst person
   beside the pooled figure.
4. **Multiple comparisons and forking paths.** How many arms, subgroups, thresholds and bars were
   tried before this one? Was a pre-registration made before or after looking at the same people on a
   neighbouring arm? Was a bar moved after the result?
5. **Leakage between fit and test.** Disjoint time windows; thresholds and rules not tuned on the
   scored people; oracle / future data only as an upper bound.
6. **Selection effects in observational evidence.** Regression to the mean when groups are chosen on a
   prior outcome; users' edits and switches are chosen, not assigned; host bias in replay.
7. **Reproduces from the stated command.** Clean checkout, named commit, export data version and
   provenance warnings checked, same numbers.
8. **Both axes hold.** TIR up AND t<70 down (t<54 reported, and a jump in it disqualifies); IOB at
   crossing 54 beside it. A win on one that costs the other is not a win.
9. **The simulator was behaving.** If the claim rests on a mechanism firing, a case-study plot of an
   event shows it firing as described (verification.md § case studies).
10. **Deployed, not just scored.** A rule that re-reads its own effect (needs from recent CGM, an
    adapter) is checked for what repeated application does, not only for one static window.
11. **One copy.** Does the result rest on a private copy of shared code or data (a forked harness, a local σ file, a
    re-typed flag list)? If so, does the copy match the shared one, and could the shared one have been used?
    **Before pooling two run directories, prove they are two samples and not one sample twice** — by a column
    neither instrument should have touched, not by the row count. Instance: two `--selftest 3000` directories
    differing only in a flag agree on `pre_dev` row for row, which two independent draws of 3,000 days from
    25,826 cannot; pooled, they reported 6,000 rows for a sample of 3,000 and averaged two instruments over
    one sample (review's own error, 2026-12-18). Two runs differing only in a flag write output identical in
    every column except the one being measured, so the artifacts cannot disclose the difference themselves.
12. **Two intervals are not a test of their difference.** Any sentence quoting two arms' intervals and
    concluding something about the gap between them is unsupported until the arms are refit inside one
    resample with the difference taken per replicate, which cancels the variance they share. Search for
    the shape, not the word: of six instances found in two documents on 2026-12-18, one said
    "indistinguishable" and five did not. Where the arms score a shared event set, pair on it and name its
    size **and its population** — a pair restricted to the events both scored can be a different population
    from the one either marginal row describes. Where they score no shared set, the pair cannot be ordered;
    the marginals are not a fallback. And a contrast reporting no difference needs a detection check, the
    way one reporting a zero needs a positive control: inject a known offset and report the smallest one
    the pair recovers, because an event count cannot tell "not separated" from "could not have been".
    **The detection check has a family of broken variants, and forbidding one licenses the next.** Ask
    of the check itself: *what is this answer invariant to, and what does it borrow from the data it is
    supposed to be blind to?* Four variants came out of one measurement in a single afternoon
    (2026-12-18), and each borrows something: *scaling* the difference toward zero cannot fail, because
    it shrinks the spread proportionally; *injecting into a pair that already separates* cannot fail
    either, since adding an offset to a difference that clears zero keeps it clearing zero — 24 of 28
    pairs then returned the grid's smallest step; and **a tied pair is not a null**, so injecting into
    the raw difference lets the offset borrow it, biased *low* where the observed difference shares the
    injection's sign and *high* where it opposes. That last one got past an implementation written
    specifically to enforce "inject against a null", because the tied set was taken for the null. So:
    inject, never scale; subtract the observed difference first; and **state the grid**, since a floor
    at the smallest grid value is indistinguishable from no measurement, and a grid with no step between
    0.5 and 0.7 reports a true 0.6 as 0.7. The bias is **not one-directional and must never be stated
    as such** — of 8 tied pairs the uncentred floor understated 2 (worst 0.08 against a centred 0.50, on
    a pair observed at +0.34) and overstated 4; told it runs one way, a reader treats an uncentred floor
    as conservative and quotes it, which is exactly what it is not.
    The interval and the floor are two
    instruments: the interval says whether *this* difference is distinguishable, the floor says how large
    one *would have had to be* to show up had there been none.
13. **A resolution floor belongs to a pair, not to a table — so write the pair's name in the same
    sentence as the figure**, leaving no grammatical place to put a number without the pair it came
    from. Floors do not transfer between pairs or between columns: on one table the four tied pairs ran
    0.08–0.15 where the other column's ran 0.2–0.7, and a single pair's 0.10 was twice published as the
    column's (2026-12-18, caught by a third role both times — knowing the rule stopped nobody).
14. **Two columns of the same table can be different estimands, not one quantity at two precisions.**
    Where a measure has a raw and a trimmed form, check whether the trimming removes the nuisance term
    it is said to remove — if the ratio of their spreads is near-constant across every pair, it is a
    change of units and not the removal of a component. The test that settles it: pair the two columns
    on the same units and fit their difference. They can order a pair *oppositely* and have that
    disagreement be itself resolved, in which case an ordering read off one column must not be read back
    onto the other (instance 2026-12-18: +0.272 [+0.039, +0.504] between columns, with opposite signs).

## How results are reported

A comment on the owning agent's board task (or on this role's own task when there is none, naming the
owner), with one verdict:

- **holds** — the claim follows; the evidence is listed.
- **holds with caveats** — the direction stands; the size, population or wording must change. Each
  caveat is concrete and says what would resolve it.
- **doesn't hold** — the numbers or design do not support it; the reason and the counter-evidence.

Evidence is cited by run dir and script in this role's scratchpad or `runs/YYYY-MM-DD-review-*/`.
This role **never edits another agent's work** — overlays, ledger, scripts, run dirs. Findings go to
the owner; the owner changes their own files.

## Verification state (what to keep current)

| Check | Last run | State |
|---|---|---|
| Golden suite (`scripts/golden.py check`) | 2026-12-03, clean main 4745622a, submodules from GitHub | 23 / 23 identical. `runs/2026-12-03-review-v33/`. |
| DTR forecast vs field, NS next-dev site (ns3, gr) | 2026-10-29, after 398cb426 | median 0.50, p99 2.65 mg/dL, 1,655 uploads; two open (5.7, 8.4), unproven. |
| DTR forecast vs field, bddp cohort | 2026-08 (ETL v14–v15) | worst-case table; residuals open on several donors. Not re-run on the current engine. |
| DTR forecast vs field, pilot beds (the beds frontier / ice / myloop score on) | 2026-12-03, 6 donors × 3 days, main 4745622a | **fails worst case**. ETL v33 test exports: 1.8–15.3 % of IOB-aligned cycles > 5 mg/dL, worst 20–39 (v32 at the same commit: 6.4–19.8 %, worst 26–80). i040 largest; i071, i091 unchanged; i058's open hour is IOB (bolus durations), not forecast. `ice_v33` not yet exported, so the fleet still scores on v32. `runs/2026-12-03-review-v33/fid/`. |
| Shipped LoopAlgorithm ≡ LoopEval gr2 + slow RC, per cycle | 2026-12-14, main 9e29669f vs LoopAlgorithm 14bb5e1 | holds: 8 rep_v33 donors × 3 days (5,117 cycles), slow RC multiplier exact from the first cycle (B form, package patched locally: max 0.0006), gr2 doses identical. The stock-only residual is held momentum (Loop main caches it until a new reading; next-dev and the package end the window at predictionStart): with `--momentum-window-end prediction-start` (579cb7fe) d08/h08/h12 match the package exactly in both arms. A non-shipped slow RC form exports with its multiplier baked into ISF: such a fixture checks doses, not the level. `runs/2026-12-14-review-gr/`. |
| gr in the golden suite | — | no case. |
| Broad-bed rescore on TIDEPOOL-304 (engine 9e29669f vs job 722) | 2026-12-15 | holds. Own scorer reproduces every one of the 37,980 masked replays on both sides, 0 difference on TIR / t<70 / t<54; all time grids bitwise identical; control arm bitwise identical on 1,055 donors. Partial-regime block move attributed to the thinning fix by three independent tests. `runs/2026-12-15-review-rescore304/`. |
