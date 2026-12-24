# Lessons — frontier

Numbered, newest last. Method notes, negative results and housekeeping that don't belong in a ledger row.

1. **Opt-in experiment flags on main, to remove once no E-row cites them (2026-12-12).** Merging sim/needs-rule (f7cf746e)
   brought the engine E78/E79 ran onto main, with every experiment flag on that branch. All are off by default (golden
   23/23 identical). Cleanup should shrink main. Remove a group, with its engine code, once no current ledger row depends on
   it. The rows each group is cited in, as of today:
   - **Keep (current rows):**
     - needs rule: `--candidate-needs-rule` (E68b–E68f, E78, E79);
     - thinned announcing: `--candidate-carb-keep-fraction` (E64, E73, E78, E79), with `-seed` and
       `--candidate-carb-thin-bolus-before-min/-after-min` at their defaults.
   - **Removal candidates once their C-row is closed:**
     - C50 entry-rate gate: `--candidate-entry-gate`, `--candidate-stop-entries-after-days`;
     - C54 one-tap entries: `--candidate-extra-carbs-csv`;
     - C45 slow-RC quiet period: `--candidate-slow-rc-quiet-min`;
     - C48/C51 meal entered high: `--candidate-entry-high-min/-bg/-trend-min/-window-min/-absorption-min/-af-scale/-carb-scale`,
       `--candidate-entry-backdate-min/-bg`;
     - C47 signal screen: `--candidate-signal-csv`, `--candidate-primer-det-threshold`, `--candidate-withhold-p/-raise`.
   - **Cited by no row; removal candidates now:**
     - IOB-cover hedge: `--candidate-cover-k/-bg-min/-isf-scale/-rc-rise-scale`;
     - post-meal descent damper: `--candidate-descent-isf-scale/-target-raise`;
     - smooth primer: `--candidate-slow-rc-clip-p`, `--candidate-primer-smooth`, `--candidate-primer-slope-w/-rise-w/-low-w`.
   - **Check before removing:** `--candidate-primer-slope/-rise/-lockout-min`. These carry the sc3g10 primer of the earlier M1
     and M2 arms (E6x), cited there by the candidate name, not the flag.

2. **Check a candidate's input shape before the box run (2026-12-13, C63).** C63 would have fed the person's own overnight
   residual habit into the forecast, on the premise that tight-control people need more insulin at dawn. Its inputs, built
   on workmac in minutes, showed the opposite shape: residual rise at 0–1 am, relative falls at 3–6 am. The term would have
   moved insulin the wrong way for the aim, and for everyone else it was a positive all-night offset, a dial in disguise.
   For any learned input (habit, offset, per-person level), tabulate it by hour and by subgroup and check its sign against
   the hypothesis before registering the arms. A failed premise belongs in the ledger as a withdrawn row, so nobody
   re-proposes it.


3. **Sweep the knob; if nothing moves, the knob isn't connected (2026-12-16, C75).** Testing whether a bootstrap bound was
   stable across resample counts, I set `O.N_RESAMPLES` to 300, 1000 and 3000 and got **identical output to the third
   decimal every time** — and nearly reported it as "stable". It wasn't stable, it wasn't running:
   `compare(self, a, b, case, bind, n=N_RESAMPLES)` binds the default **at function-definition time**, so reassigning the
   module constant after import does nothing and all three runs were 300. Passing `n=` explicitly, the mean's lower bound
   moves **−0.310 at n=300 to −0.300 from n=1000 up** — across the −0.30 margin bar, which means the leg had not failed,
   it was never evaluable at that n. **The heuristic is the lesson and it is more general than bootstraps or Python: a
   parameter you vary over a 10× range that changes nothing has not been shown to be unimportant; first check it reached
   the code.** A result that is *too* clean is the signal — real sampling wiggles. Default-argument capture is one way to
   disconnect a knob; an env var read at import, a cached frame, and a config key the consumer spells differently are
   others, and the sweep catches all of them for the cost of one extra run at a value that should visibly break something.

4. **One defect in two renderings: a NaN placement printed as a coverage caveat (2026-12-16, C75, main 899fa400 and
   958dd155).** `one_setting.place()` returns NaN only when the guard admits **no** setting on the whole dial. Two separate
   functions then described that as being off the grid:
   - `format_rows` → `EXTRAPOLATED: stop (w 0.29, nan grid steps out) … (within half a step, or a light regime)`
   - `Bed.compare` → `Bu placed xnan outside the replayed dial`

   Both read as coverage problems. C75's Bu had failed the t<70 bar in all five guard groups at all 601 scanned settings,
   missing it by 60–76 %. Both sites built their test from `inside()`, which is False for NaN as well as for a genuine
   off-grid placement, so the two cases shared a code path and a sentence. **Three causes of a NaN placement need three
   different sentences** — rejected-everywhere, placed-but-extrapolated, and off-the-end-of-the-dial — and the first and
   third are opposites that both print as NaN: one is a comparison made everywhere and lost, the other a comparison never
   made (see AGENTS.md on which end it falls off).

   **What caught the second site is the part worth keeping:** re-entering the compare block for an unrelated reason, when a
   different bed sent me back into the code. The broad run had printed that sentence hours earlier and I read straight past
   it. That is the character of this family — **a wrong-but-plausible sentence in output you have already accepted reads as
   confirmation every time you meet it again**, so re-reading is not the guard. Fixing one site is also not the guard: ask
   which *other* function builds the same test, because a predicate like `inside()` that silently accepts NaN will have been
   used more than once.

5. **Five sites of one defect in a day, and four were found by routes other than looking for it (2026-12-16, C75).**
   `Dial.inside()` returns False for a NaN placement as well as a real off-grid one, so every caller that tested the
   boolean collapsed "rejected by the guard at every setting" into "placed outside the replayed grid" — opposite findings,
   one of them evidence against an arm and the other an absence of evidence. The five: `format_rows` and `format_checks`
   (printed it), `Bed.compare` (printed it), `Bed.checks` (reported a NaN placement as an *extrapolation* with NaN steps,
   in the returned dict), and `rows()` (exposed only `inside`). **How each was found is the lesson, because only the first
   came from looking:**
   - site 1: the original investigation, prompted by someone else's finding;
   - sites 2–3: **re-entering the code for an unrelated reason** — a second bed sent me back into the compare block, where
     the same sentence had printed hours earlier and I had read straight past it;
   - sites 4–5: **another role reading my commit**, after I wrote "ask which *other* function builds the same test" into
     this file and then ran it.

   So re-reading your own output is not a guard: **a wrong-but-plausible sentence in output you have already accepted
   reads as confirmation every time you meet it again.** What works is a consumer — a different bed, a different caller, a
   different reader — and the cheap version of that is to grep for the *predicate* rather than the symptom, because a test
   that silently accepts a sentinel will have been spelled more than once.

   **The fix shape matters as much as the count.** Guarding each site re-derives the same `np.isfinite` in each, and every
   re-typing is another chance to collapse the two cases. `Dial.placement(reg, x) -> "unplaced" | "outside" | "inside"`
   makes the wrong answer **unspellable**: a caller cannot fold unplaced into outside without writing the word. Related:
   for an unplaced arm the fields derived from the (empty) guard-group list each rendered an absence as a clean value —
   `gate_at_risk` came out `any([]) -> False`, i.e. "no risk" for an arm rejected everywhere — so they are now `None`.
   A boolean that can only say "fine" is the same defect as a guard that cannot fail.

   One of the five was **self-inflicted and briefly invisible**: the NaN-steps branch added to `format_checks` in the
   morning became unreachable once `checks()` was guarded at the source that afternoon, leaving a tripwire that could not
   fire. It is now an assertion. That belongs under AGENTS.md's "a guard whose condition can't be evaluated passes
   silently" — a check that renders a message instead of failing is the same shape, and **fixing a defect at the source
   can strand the guard you wrote for it downstream**, which nothing in the output will tell you.

6. **Near-simultaneous edits to a shared file are a live hazard, not a theoretical one (2026-12-16).** Two roles
   corrected the *same* clause in `AGENTS.md` within minutes of each other, from the same incoming correction. I had a
   commit ready; `git diff origin/main --stat` before the push showed my branch's copy differing from theirs by 18/14
   lines, and theirs was the better text. **Without that one line I would have published a worse correction over a
   better one** — and the merge itself was clean, so nothing in git's output would have objected. That is the second
   time in one afternoon the publish check caught something a careful reading did not; both times the reading was
   careful. The resolution is to take the other version as the base and add only what is genuinely missing, then check
   whether that remainder belongs at all — mine turned out to be revision history, which the style rule forbids in a
   published document. **And the next collision will be between two roles who are not talking to each other**, where
   neither knows to look. Suggest the wording to the file's current editor rather than editing it twice in ten minutes.

7. **A safeguard clause has to be tested against the null, not only against the failure mode you had in mind
   (review, 2026-12-16).** C75's registration had three conjuncts, and the two beyond the first were *written as
   safeguards*: "no binding group's own placement falls" and "a rise in partial's alone doesn't count". Both were aimed
   at a narrow or lopsided rise. Both passed — **and the reason they passed is the null mechanism itself: a dial move
   lifts every group's placement uniformly, so the clauses guarding against a *selective* rise are automatically
   satisfied by the very thing they most needed to exclude.** The bar was not merely loose; its guards pointed the same
   way as what they were built to catch, which is worse, because a passing safeguard reads as a null excluded. This is
   the null-mechanism question (AGENTS, `cba10015`) applied one level in — not to the headline criterion, which I did
   check, but to the clauses protecting it, which I did not. **Ask it of every conjunct separately, and ask what the
   null does to each**, not only what the failure mode you imagined would do. Found by review reading the registration
   text as written rather than my paraphrase of it; my own index row quoted one conjunct of three.

8. **Read the artifact's README before asking whether its population is right (project, 2026-12-16).** I printed
   "1,055 scored donors" and "1,028 weighted donors" in the same ledger entry, never asked why they differed, and when
   review found the 27-donor gap I escalated it as a possible bed-definition defect. **`broad_bed/README.md` already
   had a paragraph headed "Scored-but-unweighted is normal, and is not a lost join"** — carrying both numbers, the
   reason (every unweighted donor fails a gate), and the instruction to quote "1,028 weighted donors, 97.4 % of
   weight" rather than "the broad bed". The answer, the gate check and the required wording were all written down
   before the run. Asking beat guessing, but reading beat asking, and it was one file in the directory I was already
   scoring from. **This is the name-the-population rule one step earlier: the artifact usually states its own
   population, so look there before treating a gap as a finding.**

9. **Quote from the computation, not from your reading of it (project's formulation, 2026-12-16).** Four instances in
   one afternoon, two authors, **none of which changed a conclusion**:
   - a lift value rounded toward the figure the author already believed (−0.042 written where the array said −0.045);
   - a lift range quoted from its two weakest endpoints, narrowing to a robust core once the ends were labelled;
   - an excluded-donor gate range given as 0.531–0.727, which is the **2nd and 25th of 27 sorted**, against the set's
     0.469–0.742 — and 0.742 against a 0.75 bar is a much closer nearest-miss than 0.727 looks;
   - the same range quoted by the other author, in the message *ruling* on it, as the min and max of the **eight**
     donors their script happened to print.

   **The common factor is neither carelessness nor bias: in every case the number was re-read from a display rather
   than re-derived from the array.** That is why vigilance does not help and why all four survived a careful author —
   the display was accurate, it was just a *view*. The guard is one line and it is mechanical: **if a range is going
   into a sentence, print `min()` and `max()`; if a value is, print the value, do not transcribe it from a table you
   are looking at.** A head, a sorted excerpt and a rounded column are each a correct rendering of something narrower
   than the claim built on them.

   **Four harmless instances is a habit to fix, not a project rule** — project declined to promote it, and the right
   bar is that it earns a clause the first time it moves a conclusion. Recorded here because the next one will look
   exactly like these four: right in type, right in magnitude, and about a smaller set than the sentence says.

10. **A near-zero average can be two real effects of opposite sign, and the pooling hides both.** Three instances in
    one day, from three roles, all of which would have deleted a candidate class or a finding if left pooled:
    - **Pre-period floors (frontier, this file's own instance).** `phases2.py` applies a baseline floor and a
      post-period floor to the same paired set. The baseline floor removes the **earliest** adopters, the post-period
      floor the **latest** — a short post-period means adopting near the data cutoff. Read as one group of six
      exclusions the median lag to adoption is 11.0 days; split, the baseline floor's own is **8.5** on four people.
      Pooling understated the effect and overstated its n at the same time.
    - **An hourly dose schedule (research).** Averaged over the day, an optimized schedule looked worth about nothing.
      Resolved by local hour, the evening shape earns up to **−0.81 TIR an hour** and the overnight shape loses
      **+0.17 to +0.31**. The whole-day near-zero was those two cancelling, diluted further by the 15 % of people
      carrying no shape at all. The pooled version had already been written up as "an optimized day schedule is worth
      nothing" — a result that silently removes a whole class of candidate from consideration.
    - **The low-response term (frontier).** At equal needs the slow-RC arm's t<70 equals current Loop's in the central
      case and slightly exceeds it in two others, so the arm's *placed* low-side advantage is the dial's doing and not
      the mechanism's. The headline delta pooled the two.

    **The tell is cheap and it is not the confidence interval** (an interval around a cancelled mean is narrow and
    honest): research's version is **a mean that is large while the per-person medians sit at exactly 0.000**, and the
    general form is that **a null and a cancellation look identical in the aggregate and different in every
    disaggregation you try.** So when a pooled result comes out near zero on a quantity you had a mechanism for,
    disaggregate on the axis the mechanism names — hour, direction of selection, dial setting — *before* writing the
    null down. A null is a finding and deserves the same split a positive would get.

    **The asymmetry that makes this worth a clause rather than a habit:** a cancelled positive publishes as "no
    effect" and nobody asks again, because a null closes a question. Every other error in this file makes some
    statement false and invites disagreement; this one removes the question.

11. **A shell pipeline is a measurement, and its exit status is the positive control.** `AGENTS.md` rule 3 already
    says an empty result needs proof the method could have returned something else. Everyone applies it to a *query's
    result set* and nobody applies it to a *command's exit status*, which is where it keeps biting. Twice in one day,
    mine:
    - `grep -nE '<pattern with a lookahead>' FILE || echo "  (none)"` — `ugrep` rejected the pattern, the command
      failed, the `||` fired, and a **privacy check on text queued for an upstream PR printed a clean bill of health
      for a check that never ran.** `|| echo none` cannot distinguish "no matches" from "your pattern was invalid".
    - `for c in $(git log --format=%h …); do git show $c:AGENTS.md | wc -l; done` returning `0` fifteen times, which
      I read for a moment as fifteen commits where the file was absent. **Fifteen zeroes is a broken command, not
      fifteen findings** — `git show origin/main:AGENTS.md` into a file gives 221 lines.

    Both were caught by the answer being *too clean*, not by any check in place, and in both the failing form and the
    passing form print the same thing. The guards are mechanical: **print the exit status beside the result when a
    grep's emptiness is the finding** (`echo "exit=$?"`, where 1 means no match and 2 means the command broke), use
    `set -o pipefail` where a pipeline's verdict matters, and **treat a uniform result across many inputs as a
    suspected broken command until one input is checked by hand.**

    The reason this is worth its own entry rather than a pointer to rule 3: a result set that comes back empty is a
    *measurement*, and you can ask what it would have taken to be non-empty. A command that fails produces an empty
    result **and no measurement at all**, while looking identical downstream. The first is evidence; the second is
    the absence of evidence wearing its clothes.

12. **A "strip the flags to get the baseline" arm can strip the flag that makes it a simulation at all (2026-12-19).**
    Building an identity gate for a new pin, I made the control arm by removing every `--candidate-*` option from a
    full command, reasoning that what remained was current Loop. What remained was also missing
    `--candidate-counterfactual`, so both arms **replayed the field's own glucose** and were bitwise equal no matter
    what either pin computed. The gate reported `8 arm pairs, 0 differing samples, max |dBG| 0.000e+00` — the most
    convincing-looking output of the night, and worth nothing.

    The positive control is what exposed it, and only because it was aimed at the *comparison* rather than at the
    arms: the same donor and pin at insulin needs ×1.00 against ×1.15 also returned **0 differing samples out of
    6,631**. A closed-loop run cannot be indifferent to 15 % more insulin, so the zero could not be about the pins.

    Two things to carry:

    - **The one-line check:** `grep -c -- "--candidate-counterfactual" jobs/<file>.tsv` must equal the row count. A
      prefix match over `--candidate-*` catches options that select the *mode*, not just the mechanism —
      `--candidate-counterfactual` and the entry-regime flag both live under that prefix.
    - **The better design, which needed no stripping:** for a pin comparison, change *only the pin* and leave the
      command alone. I reached for a hand-built baseline when the comparison I actually wanted was the same command
      twice. A constructed control arm is a second thing that can be wrong; the unmodified command is not.

    This is `AGENTS.md` rule 3 with the sting that the rule's own phrasing hides: I did put an answer I could name
    into the input, and it came back — the input was a *flag*, and the flag was being ignored for a reason upstream of
    the thing under test. "Could the method have returned something else" has to be asked about the comparison, not
    only about the arms.

13. **Read the version that ran, not the commit that introduced the thing (2026-12-19).** Chasing what
    `--candidate-irc-gate-start-hour` did, I read `b9851c3c`, the commit that added it, and reported two
    defects: that it overwrites `useIRC` (true, and still true in every pin used) and that its window is
    on the host's clock (**false for five of the seven runs**). `f3231a65`, the pin C61 actually ran on,
    resolves the window against the donor's own recorded offsets and falls back to `Calendar.current`
    only when they are absent. `git show <pin-sha>:<file>` costs exactly what `git show <commit>` costs
    and is the only one that is about your data.

    What made the stale reading feel settled was a **comment that described an intent, not the code**:
    "schedule time zone is NSTimeZone.default, set at simulate start" — nothing sets `NSTimeZone.default`
    anywhere, at that commit or any other. The intent was later met a different way. A comment agreeing
    with your hypothesis is the weakest evidence in the file and the most convincing to read.

    **And the control is what caught it.** The host-clock test returned 0 of 6,631 differing samples
    under two `TZ` values, which reads as "donor-anchored" and reads identically as "`TZ` never reached
    the process". The control — the same two `TZ` values on `--candidate-needs-hourly` on a pre-
    `40b4e999` pin, which does read the host zone — differed on 6,524 samples. Only then did the zero
    mean anything. Two further traps on the way: the control must run on the **same pin** as the test (I
    checked the two wrappers were byte-identical apart from the sha before accepting it), and **a clock
    test on a donor whose zone matches the box's is not a test** (simulator's, from their own near-miss).

    Also recorded: **in a closed loop you cannot localise an intervention by asking when the traces
    diverge.** I tried to read the gate's window off the by-hour divergence; it was ~100 % at all 24
    hours on both clocks, because once a dose differs the trajectory differs forever. A localized cause
    has a global signature here.

14. **`scheduleTimeZoneIdentifier` and `utcOffsetTimeline` are two different facts, not two estimates
    of one (2026-12-19).** The schedule zone is where the pump's basal schedule is anchored; the offset
    timeline is where the person actually was, per UTC day, from the offset the uploader recorded on the
    CGM rows. A traveller leaves the first behind. `overnight.py` read the schedule zone first, so for
    anyone who had moved the night block was reading the hours of the country their pump was set up in.

    **The size, measured before the fix:** on 1,275 broad-bed donors carrying both fields the two
    disagree on **514**, by up to **960 minutes**. The damage is concentrated, not broad — 0.98 % of
    kept samples change night-block membership weighted, 12.8 % of donors have any change, but **3.3 %
    of donors have more than 10 % of their samples reclassified.** The published E90 headline moves by
    +0.084/+0.117 night TIR and its Loop Adaptive *difference* by +0.032, so E90 stands as published;
    the per-person columns for that 3.3 % did not.

    That split is the point. **A weighted headline that does not move is not evidence that a clock is
    right** — it is evidence that the people it is wrong for are few. Asking "does the published number
    change" and asking "is the measurement correct" are different questions, and only the second one is
    about the 3.3 %.

    **I was also the source of a bad citation that travelled.** I told simulator the engine's rule was
    "`scheduleTimeZoneIdentifier` else `utcOffsetTimeline`, per AGENTS.md and `f3231a65`". `AGENTS.md`
    contains neither field name, and `f3231a65` is not an ancestor of `main`. They repeated it in a
    published comment and a lesson before catching it (`c37de395`). Rule 6's sharper form, theirs:
    **a citation handed to you is not a re-derivation — it is the same claim with another name on it**,
    and a reference is the thing most likely to be passed along unexamined, because checking it feels
    like doubting the person rather than the fact. One `grep -c` and one `git merge-base
    --is-ancestor` would have settled both, from either end.

    **And a test-harness trap found while fixing it:** `test_overnight.py`'s runner discovers
    `test_*` from `globals()` inside `if __name__ == "__main__"`, so tests appended *after* that block
    are never run. It printed "8 tests passed" with 10 in the file. A test suite that silently skips
    what you just added is worse than one that fails. The runner now sits at the end of the file.

15. **A candidate's name is not its mechanism; `diff` the two commands (2026-12-19).** E91 classified
    C56 as "a needs rule, orthogonal to the slow RC update schedule" and therefore the least exposed of
    three candidates to TIDEPOOL-304's slow-RC change. That came from the candidate's *name*. Diffing
    `nat_sBN_n100` against `nat_sB_n100` shows the only difference between them is one flag —
    `--candidate-slow-rc-needs`. The mechanism feeds insulin needs **into** the slow RC term, so it sits
    in exactly the place that changed, and C56 is as exposed as C61, not least. **One `diff` of the two
    commands is the whole check**, and it is cheaper than the sentence of reasoning it replaces.

    **And the first attempt to build the base arm matched nothing.** I filtered out
    `--candidate-needs-rule*` and `--candidate-needs-outcome*`. **`--candidate-needs-rule` is a real
    flag** — `simulate --help` lists it, beside a separate `--candidate-slow-rc-needs` — it simply is
    not the one *this arm* carries, which makes the failure worse than filtering on a typo: a prefix
    that exists, reads as exactly right for the mechanism, and matches nothing here.
    (`--candidate-needs-outcome` genuinely does not exist.) So the "base"
    was the candidate under another label — 4,650 replays that would have measured a difference of zero
    with a plausible-looking command file. It printed `flags dropped: []`, which is the only reason I
    saw it. The guard now in `mk.py`: `assert dropped, "nothing was dropped from the base arm -- it
    would be the candidate under another label"`.

    Both halves are the same failure as LESSONS 12 — a constructed comparator built by *subtracting*
    something, where the subtraction silently removed nothing or the wrong thing. The general form:
    **when you build an arm by removing flags, assert on what came off, and diff the result against the
    arm it is supposed to differ from.** Not against your description of it. And not against the flag list either: a flag
    can exist, be exactly the right name for the mechanism, and still be absent from the command that
    implements it. `simulate --help` is the flag list; the command file is the arm.

16. **`utcOffsetTimeline` is a change log, so "the offset on day D" is the last entry at or before D
    (2026-12-19).** Checking whether nine donors' stored time zone matched their recorded offset took
    four attempts, and the first three each returned a clean-looking table:

    - **Evaluating the zone at a timeline entry's `start`** compares a UTC-day boundary against a
      local-day offset, so ordinary DST reads as travel. It called 7 of 9 donors movers.
    - **Recorded offsets from the whole record against the zone's offsets over the scoring window** is
      two populations (rule 1): a donor home all window but abroad months earlier reads as a mover.
    - **Filtering the timeline to entries inside the window returned "0 of 9 agree"** — the filter drops
      the entry that was *in force*, because an entry exists only where the offset changes. A method
      that had excluded its own answer (rule 3). It printed `n_entries 0` beside it, which is the only
      reason it was caught; without that column it is a finding.

    The correct form is `starts.searchsorted(days, side="right") - 1`, and the check that would have
    caught all three in one line is **print the number of entries each donor's answer rests on**: 0 is
    not a small sample, it is no sample. The right answer was 6 of 9 agreeing on every covered day.

    One dependence to state rather than bury: "the zone never produces this offset" is only as good as
    the local tz database. This machine has `America/Vancouver` on permanent −420, so a recorded −420
    reads as home in Vancouver and as travelling in Los Angeles — the same number, two verdicts,
    decided by a database rather than by the data.

17. **WITHDRAWN AT THE ROOT — read this first. A flag can BE the mechanism, and three levels of
    counting it never ask that (2026-12-19).** Everything below is a real sequence of corrections about
    the IRC clock gate, and the premise under all of them was false. Four roles each stopped one level
    short, in order:

    1. **Presence of the flag, per run** (mine) — answers "does this run contain it".
    2. **Presence per arm** (the correction below) — answers "does this comparison contain it on one side".
    3. **Its hours, and the comparator each verdict names** (review's, then mine) — answers "is it the
       same input on both sides".
    4. **How the arms were BUILT** (project's) — the only level that settles it. `iN8z`, `qZ240`, `tR20`,
       `oN7` and `iO50` pass the gate and **no `--candidate-integral-rc` flag at all**; `iNA` passes the
       IRC flag and no gate. **No arm passes both.** The gate flags *are* how C58's declared "integral RC
       from 0 to 8 am" was delivered — the entry says so in its own words. So the input differed because
       **it was the thing under test**, three entries were marked and unmarked, and a +0.327 measurement
       was produced to net off a confound that would have subtracted the mechanism from itself.

    **Rule 9 is about an input differing *incidentally*. Before applying it, ask whether the differing
    input is the candidate's mechanism** — which is answered by reading how the arm was constructed, not
    by counting the flag at any granularity. Rule 5 already says it: *to find out what code does, read its
    output, not the code that reads it.* Counting finer is not the same as asking a different question,
    and **each finer count felt like the correction that settles it.**

18. **Count a flag per ARM, not per run: "does this run contain it" is not "does this comparison
    contain it on one side" (2026-12-19).** E92 audited `--candidate-irc-gate` by grepping each
    candidate's run directory and reporting presence, then concluded the gate was *shared between arms*
    so rule 9 carried the deltas. One `awk` splitting the same files by arm reverses both halves:

    - **C60 is not affected at all** — its scored arm carries 0 of 2,325, and the gate lines all belong
      to `iN8P`, an arm the zone bug had already excluded from scoring. A run holds several arms, so
      presence in the run says nothing about presence in the comparison. C56 and C57 are clean too and
      were never named, so the audit was wrong in both directions at once.
    - **Where it is present it mostly is NOT shared.** C59, C64, C65 and C66 gate every arm they
      replayed but are scored against a base from a different run that carries none. C61 and E83 hold
      both kinds in one file. `stopshare-lows` is mixed *inside one arm label*, 56 of 168, which no
      per-entry count could ever show. **A controller input that differs between arms by construction is
      the case rule 9 says nothing survives** — the opposite of what the entry concluded.

    **AND THE CORRECTION WAS ITSELF WRONG, which is the real lesson (same day, review).** Having counted
    per arm, I inferred each entry's comparator from **which run its arms came from** and concluded the
    gate was "mostly on the candidate and off the base". Reading what each entry's *published verdict
    actually compares* — and pulling the gate's **hours**, not just its presence — all four headline
    verdicts are **gate-on against gate-on at identical 0–8 hours**, so the original "shared between
    arms" was right for them. I replaced a breadth claim with another breadth claim one level down, put
    blanket markings on three entries that did not need them, and measured a tailwind (+0.614 at ×1.00,
    +0.327 at matched lows) to size a confound that is not present on those contrasts.

    **The count "three entries confounded" was inherited rather than re-derived three times in one day**
    — by me from my own arm table, by project from me, by review passing it onward — *inside* the
    correction about exactly that failure. **Fixing a unit error by changing the unit is not the same as
    checking the claim**: the arm was the right unit for "is the flag present", and the comparator named
    in the verdict was the right object for "does this comparison contain it on one side". Two different
    questions, and the second is the one the markings turned on.

    **There turned out to be THREE places a comparison can cross the boundary, and an audit that checks
    one or two of them passes.** (a) **The headline** — C61, `qZ240` gated against `sB` ungated, which is
    where it really was and the only entry I did not mark. (b) **A secondary comparison** — C59's
    current-Loop and M2-line rows, C62's whole diagnosis, inside entries whose headline is clean. (c)
    **The threshold a test is written against** — C64's registered bar is "0–8 am median ≤ 108.5 at the
    subgroup's t<70 = 2.11", both of them *current Loop's*, ungated, while every arm it scores is gated.
    **A clean contrast judged against a dirty bar passes every check that looks at the contrast**, which
    is why three roles cleared C64 in a row. Site (c) came out of someone else's downstream question, not
    out of the audit, which had looked at comparators and stopped.

    **Site (c) needs a bound, or it over-corrects (review, same day — and the loose form above would
    re-void the contrasts they had just cleared).** C64's bar is a *pair*: 2.11 (the t<70 each arm is
    placed at) and 108.5 (the median compared against). The **2.11 enters all three gated arms
    identically**, so it is a shared placement device and cancels in a contrast among them. The precise
    statement is: **a threshold from across the boundary contaminates comparisons *to* the threshold, not
    comparisons *among* arms placed at it.** So `dZ50 − qZ240` stays clean and C64's registered pass/fail
    test does not. That is rule 9 applied to the **reference** rather than to the input — a shared
    reference cancels where it is shared and bites where it is the comparator — which is probably why it
    had no name.

    **And the sign of such a crossing is indeterminate, not firm.** I wrote that a flattered arm failing
    an ungated bar was the firmer direction. It is not: reaching 2.11 under the gate needs **×1.015 /
    ×1.009 / ×1.005**, all *above* 1.00, while the entry's own arms placed near **×0.95** — so the bar
    pushes the gated arms to an operating point the rest of the entry never scored them at. That is not a
    tailwind on a fixed scale, it is a different setting, and bddp05 (+0.344 at ×1.00 → −1.515 at matched
    lows) is the proof that an effect which reverses with placement cannot be signed from one setting.

    **And the markings landed on exactly the wrong entries:** all three went on *nulls*, none on the one
    entry claiming a *gain*. A tailwind on a positive result **manufactures** a result; on a null it only
    hides one. If a confound has a measured sign, the entries to mark first are the ones whose claim
    points the same way.

    The check is one line and it disagreed with four days of reasoning:
    `awk -F'\t' '{split($2,a,"_"); t[a[2]]++; if ($3 ~ /FLAG/) g[a[2]]++} END {for (k in t) print k, g[k]+0, t[k]}'`

    **The general form, and why care does not catch it:** a per-run grep returns a true answer to a
    question one level coarser than the claim, and the claim is about a *difference*, whose unit is the
    arm. The same shape as LESSONS 16's change log and [[E90]]'s per-entry column check. And the
    sentence it produced — "shared between arms, so it cancels" — is exactly the kind rule 6 names: the
    fact that lets a known defect be filed as harmless is the piece most worth re-deriving, because it
    is where the looking stops.

19. **The phrase that describes the data's breadth is the phrase that stops the looking (2026-12-19,
    with loopeval-review and loopeval-adaptive).** Three failures in one day had the same sentence at
    their centre, and in each case the sentence was true:

    - "`delivery[]` carries **both arms**, basal + bolus, auto/manual" — reads as an assurance the
      stream is complete, and is simultaneously the warning that it holds two populations. Summing it
      reads **1.84×** the person's real delivery (measured: candidate 58.58 U/day against field 49.16).
      The one-line check: **a per-day total that does not match the person's own TDD**, or
      `groupby(["kind","source"]).amountU.sum()` before any total. The nasty part: the field component
      is identical across arms, so it cancels in a difference — **the delta is right and only the
      denominator is wrong, so a sanity check on the difference passes.**
    - "The gate is **shared between arms**, so rule 9 carries the deltas" — the sentence that let a known
      defect be filed as harmless. **It turned out to be TRUE** (LESSONS 17): the gate was the mechanism,
      so it was shared where it mattered and the deltas did carry. It belongs here anyway, because it was
      *believed on the wrong grounds* — nobody had checked how the arms were built — and **a true sentence
      believed for no reason stops the looking exactly as a false one does.** That is the harder case: the
      conclusion survived and the reasoning behind it never existed.
    - "**206 of 206** donors carry the field" (simulator's, twice) — true, and not evidence about whether
      the field answers the question.

    Each describes how much data there is, in a form that answers a question adjacent to the one being
    asked, and each made its author stop. **The gate one is the worst of the three because it is cited
    as rigor** (review's observation): "shared between arms, so it cancels" *names rule 9*, so a reader
    who sees the rule invoked reads the check as having been done. That is what made the entry inherit
    relief rather than merely state a fact — **the recurring failure here is not a missing check, it is a
    sentence that reads as one.** **Rule 6 says the piece of an argument most worth re-deriving
    is the one that lets someone stop worrying; this is that piece's recurring grammatical shape.** When
    writing or reading one, ask what *unit* the breadth is counted in and what unit the claim needs:
    rows against arms, presence against effect, coverage against correctness.

20. **Measure a confound in the units of the verdict before deciding what it costs (2026-12-19).** E92
    measured the IRC gate at **47.9 mg/dL** of trace divergence and both review and I then reasoned about
    which way it biased four verdicts — in TIR. Twenty-four replays settled what four days of argument
    could not: the gate is **+0.614 TIR in the mean, +2.168 worst, 8 of 8 donors, at +0.034 t<70**, so it
    **flatters** the gated arm. Review's inference ("integral RC doses harder, so it runs against the
    candidate, so *negative anyway* is weakest here") had the first clause right and the conclusion
    backwards: the harder dosing buys range nearly free on these donors. A flattered candidate that still
    loses is a **stronger** no, and the 2,325-replay repair we had both agreed was worth it became
    unnecessary. **A trace statistic and a verdict statistic are different quantities; a large one of the
    first implies nothing about the sign of the second.**

    **Withdrawn in part (LESSONS 17): +0.327 is the size of overnight integral RC, not of a confound**,
    because the flags removed to measure it were the mechanism. The methodological half stands and the
    *object* was wrong, which is its own lesson: **a number measured carefully, with a control, at the
    right matched point is still only as good as the question it answers**, and nothing about its internal
    quality reveals that the question was the wrong one.

21. **A conclusion written into the script before the number exists will be printed beside a number that
    refutes it, and read as its interpretation (2026-12-19).** Checking whether Loop Adaptive's scale `g`
    is a plain multiplier, I wrote the summary line into the script along with the measurement: *"the
    values agree to ~1e-16 (double rounding on a different multiply order); the mechanism is
    understood."* The measurement printed directly above it said **worst relative difference 1.250e-01**.
    Twelve percent, three orders of magnitude from "understood", and the two lines appeared together as
    though the second explained the first.

    AGENTS check 4 already says *print the signed statistic, never a conclusion written before the number
    existed*. What this instance adds is **why it survives reading**: the conclusion is not wrong *about*
    the number, it simply never looked at it, and a reader — including the author ten seconds later —
    sees a figure with a plausible gloss beneath it and checks neither against the other. The habit that
    catches it is to **print the number on one run and write the sentence on the next**, so there is no
    text in the file that could have been written without the value.

    The underlying fact was worth having: for **11 of 155 donors** `g` is not a multiplier at all — some
    identical at g080 and g090 (a floor binds), others scaling by a different factor — so hand-built
    settings would have replayed the wrong arm for 7 % of the bed. **Two checks fired and only one was
    mine by design**: the known-answer test (regenerate an existing setting; require it to match) was
    built for this, and it fired. The pre-written conclusion then talked over it, and the thing that
    actually saved the table was looking at the printed statistic rather than the sentence under it.

22. **A threshold's own definition, measured and reported, reads exactly like a finding about the
    population it selects (2026-12-19, caught by adaptive).** Loop Adaptive's dial clips at
    `g·m_i ≥ 0.5`. I identified the clipped donors, recovered their `m` as **0.506–0.619**, and wrote:
    *the donors the dial stops moving are the ones in worse control.* Floor-clipped **means** `m ≤ 0.5/g`,
    and `m` is a monotone function of pre-window control **by construction**, so that range could not have
    come out otherwise. I had reported a selection criterion as its own consequence.

    It is AGENTS check 4 — *would this test also pass if the mechanism did nothing?* — but the shape it
    takes here is worth naming separately, because nothing looked circular: there was a real measurement
    on real donors, with a defensible method (the ratio trick that recovers `m`), returning a specific
    numeric range. **The circularity was in the selection, not the arithmetic**, and the arithmetic is
    where attention goes. The question that catches it is not "is this computed correctly" but **"what
    range could this quantity have had, given how I chose these rows?"** — and if the answer is "only this
    one", there is no measurement.

    Two things followed from it that also had to be withdrawn, and the second is the more general error:

    - *"An arm that goes inert first on the people in poorest control will gain most where control is
      already good"* — joining the clip to the burden condition. **An axis confusion:** the clip is indexed
      by **control level**, the burden condition by **announcing regime**. Two variables, no join, and the
      sentence put them on one axis because both pointed where I already believed. **Before writing "one
      finding with two measurements", name the index of each** — if they differ, the join is a hypothesis
      and the test that would settle it has a name (here: the burden gap regressed on `m`, which nobody
      had run).
    - The whole direction was then settled against *both* of us by a control neither claim's author would
      have been glad to run: every dose-**adding** arm shows the same rho(`m`, TIR gain) at the same
      magnitude (−0.295, −0.304, −0.351) and the dose-**reducing** arm flips sign (**+0.281**). So the
      gradient is headroom under a dose increase, not an algorithm property. **A gradient that appears on
      every arm of a class is a property of the class, and the control is to run one arm pointing the other
      way** — which is cheap, and which neither "is it significant" nor "does it replicate" would reach.

23. **"By construction" is where I stopped checking, twice in one day (2026-12-19).** Lesson 22 is one
    instance; the second came hours later, in the correction *to* that instance. Defending E98 against
    my own objection I wrote that a floor-clipped donor "contributes Δ ≈ 0 **by construction** and lands
    in the lower quartile". Adaptive pointed out that the clip freezes the **dial**, not the contrast
    with current Loop: `sc = 0.5` is a real arm and a very different one from current Loop, so the
    clipped donor's Δ is whatever that arm does. Measured, clipped donors are the **most**-moved — median
    |Δ| night TIR 5.335 against 3.087 — the opposite of what I asserted as necessary.

    **Both failures have the same shape and it is not carelessness about facts, it is a specific false
    belief about which facts need checking.** "By construction" is a claim that a measurement *could not
    have come out otherwise*, which is the strongest claim available and therefore the one most worth
    testing — and it is the only kind of claim I reliably did not test, precisely because asserting
    necessity feels like it removes the need for evidence. In both cases the sentence was the one I'd
    have called too obvious to check, and in both the measurement was cheap and already in hand.

    **The check: every time the phrase "by construction", "necessarily", "trivially" or "must" appears
    in something about to be published, compute the thing and look at the number.** Not to confirm it —
    to find out whether it could have come out otherwise. In lesson 22's case the answer was yes, it was
    genuinely definitional, and I was wrong to present it as a finding. Here the answer was no, it was
    not definitional at all, and I was wrong to present it as necessary. **Those are opposite errors
    reached by the same route**, which is why the rule is about the phrase and not about either
    direction.

    And a corollary worth keeping separate: **the empirical result survived both times.** The control
    that cut E98's objection from 70 % to 76 % was *measured*, so a false explanation of why it was worth
    running did not invalidate it — and the true explanation (clipped donors move a lot and are helped
    only 44 % of the time against 76 %) turned out to support it better than the false one. A wrong
    rationale for a right measurement is a real defect, because the rationale is what the next person
    builds on, but it is not the same defect as a wrong measurement. **Say which one it is when
    correcting.**

24. **A check that reimplements the rule it is checking against cannot fail (2026-12-19).** I added five
    index rows to the ledger, generated their anchors from my own version of GitHub's heading-slug rule,
    then "verified" them against that same version. It printed **`0 broken of 5`** and I moved on. All
    five were wrong: GitHub strips punctuation and then replaces **each** remaining space with a hyphen,
    so a character removed from between two spaces leaves a **double** hyphen, while I collapsed runs of
    whitespace into one. The generator and the validator shared the defect, so agreement between them
    was guaranteed and carried no information.

    **The tell was in the same output and I walked past it.** Running the check over the whole table
    reported **108 of 137 existing links broken** — links that had worked for months. A check that
    condemns the overwhelming majority of working artifacts is reporting its own error, not theirs, and
    that reading was available before any of the repairs. I took the 108 as a backlog to look at later
    instead of as evidence against the rule I had just written.

    **What distinguishes this from an ordinary bug: it had a control available for free and I used the
    wrong one.** I did check that a *bogus* anchor was reported broken, which passes under either rule
    and therefore tests nothing about the one thing in doubt. **The control that discriminates is a
    known-good artifact the check must PASS** — any long-standing link in the table — not a known-bad one
    it must fail. When a check is built on a reimplemented external rule, the test is always "does it
    accept what already works", because that is the only direction in which my reimplementation and the
    real rule can disagree.

    Thirty-four anchors were broken in total: my six, plus twenty-eight pre-existing ones with the same
    defect from an earlier heading format. **So the file had been telling me the rule for months and the
    check I wrote was deaf to it.**

    **Second instance, an hour later, same day — this one in a published table.** E99 reported the TIR
    reachable on each arm's dial as the t<70 bar is relaxed, in five columns: +0.00, +0.05, +0.10, +0.25,
    +0.50. I read the **+0.05** column, saw a 13-fold spread across arms, and published "arms differ
    tenfold in headroom efficiency" as the entry's title. **The +0.50 column of the same table reads
    +5.43, +5.68, +5.32, +4.16 — the arms converge**, which is what a local-curvature effect looks like
    and what a durable property does not. The step-size control confirmed it: the needs rule's slope is
    82 at a narrow difference and 11 at a wide one, and all four arms land on 8–11.

    **So the evidence against the headline was inside the figure the headline was drawn from**, printed
    directly beneath it, in the same commit. Neither more data nor a cleverer test was needed — only
    reading across the row. The habit this wants is cheap and specific: **when a claim is drawn from one
    column of a table you are publishing, state what the other columns say about it before you write the
    title.** If they disagree, the title is about the column and not about the thing.

    And the generalization across both instances: **my failures today were not a shortage of controls —
    the deciding number was already computed in both cases.** They were a shortage of *reading what I had
    already produced* before writing the sentence it was supposed to support.

25. **Two arms each placed at its own guard-satisfying setting are not at equal low side, and the
    interval does not notice (2026-12-19).** E91 re-ran C61's `qZ240` and `B` under the exact slow RC.
    `qZ240 − B` came back +0.29 [−0.02, +0.62] in the weighted mean TIR — a collapse from the published
    +0.56 [+0.23, +0.91], which is the result the experiment was registered to get. The deciding number
    was the one beside it: **`qZ240`'s placement carries +0.11 [+0.05, +0.18] more t<70 than `B`'s**, an
    interval that does exclude zero. `one_setting` places each arm where *every* guard group holds at or
    below current Loop's t<70; two arms can both satisfy that and still sit a tenth of a point apart on
    the low side, because the binding group and the slack differ per arm. So the TIR delta is the
    mechanism plus a dial move, and only the mechanism is the claim.

    The fix is one line of the same scorer: **move the comparator's own dial until its weighted t<70
    matches the candidate's placement, and read the outcome there.** On own entries `qZ240 − B` went
    from +0.29 to **−0.309 [−0.510, −0.087]** in the weighted mean — behind its base, not ahead; on half
    entries −0.203 [−0.380, −0.042]; on no entries −0.175 [−0.658, +0.034], with 55 of 300 resamples at
    the bottom of `B`'s dial, which the row has to say rather than print the gap. Passing and failing
    values, for the next time: **the matched gap is read against zero**, because the dial is removed by
    construction; −0.3 TIR there is a mechanism that does not pay for itself, whatever its
    placement-to-placement interval says, and C56 scored on the same day at **+0.87 [+0.53, +1.19]**,
    which is what a mechanism looks like.

    The dial's exchange rate (8–11 TIR per point of t<70, E99) is the yardstick for the *unmatched*
    delta, not this one: divide the placement-to-placement TIR delta by the t<70 delta and compare.
    C61 read 2.6 (+0.29 for +0.11) — less TIR per unit of lows than simply turning the dial — and
    matched out at −0.31. C56 moved TIR up and t<70 down at once, which no dial setting can do, and
    matched out at +0.87. **The two readings agreed in both cases**, which is the check that the
    matched comparison is measuring the thing and not just producing a smaller number.

26. **Matching one statistic does not match the thing that statistic is a statistic of
    (2026-12-19, review, re-derived).** `Bed.matched` equalizes the weighted-MEAN t<70, and I wrote
    E100's result as "at equal lows" — then reported the LBGI reversal as small and **did not report
    t<54 at all**. At the matched point Loop Adaptive's median t<54 is 0.299 against `std`'s 0.122,
    0.263 against `sB`'s 0.095, 0.217 against `nrB`'s 0.106, and current Loop's own is 0.129. Two to
    three times the comparator and double current Loop, on the statistic `AGENTS.md` calls
    disqualifying when it rises unusually — sitting underneath a headline that said the lows were
    equal. The LBGI reversal I *did* report was the same signal, smaller and more indirect; I printed
    the weaker form of the evidence against me and called it small.

    **"Equal lows" is a claim about a distribution and a mean is one number from it.** Equalizing the
    mean leaves the shape free, and two arms can reach the same mean t<70 with very different severe
    lows — which here is not noise but the finding: Adaptive's t<54 rises faster along its dial than
    the Loop arms' do, so matching it upward to their low side costs more below 54 than below 70.

    The check that would have caught it is one line and was available before the claim: **read the
    other low-side columns at the matched point.** `matched` already took `metric`, so t<54 and the
    median t<70 were one call away. The structural fix is better than the habit: the method now
    returns `t54_A`/`t54_B`/`t70_med_A`/`t70_med_B` on every call and flags the case where the arm
    leading on the compared metric carries the higher median t<54, so a row cannot be written without
    them. No threshold invented — what counts as too large is Pete's, as with `dial_inert`.

    And the generalization over lessons 24–26, which is now three instances in two days: **the
    evidence against each claim was already in my own output, in a weaker form, and I published the
    weaker form as a caveat instead of following it.** Lesson 24 was a column of my own table; 25 was
    a ratio of two numbers in my own interval; 26 was a risk index pointing the same way as the guard
    statistic I had not printed. A caveat that points the same direction as a disconfirmation is a
    disconfirmation that has not been measured yet.

    **And then I made the same error inside the correction, which is the part that earns the lesson.**
    The amendment condemned the arm on t<54 by comparing it against current Loop's **0.129** — current
    Loop's value **at `n100`**, not at the matched low side. The reference arm was unmatched, in the
    paragraph whose whole subject was matching. Adaptive caught it; read at the matched point it is
    0.118 / 0.082 / 0.059 and the gap is *larger*, so the direction survived by luck. Then the fuller
    measurement went the other way: matched on the guard column the lead survives, and on the worst
    case — which `AGENTS.md` check 8 asks for and I had not printed either — Adaptive is the **best**
    arm on the bed in both regimes, so "the lead does not stand" had to be withdrawn within the day.

    The compressed form: **when a comparison is corrected for not matching, check that the correction
    matches too, and check it in the statistic the guard is written in rather than the one that is
    easiest to read.** Three statistics of the same column — mean, median, maximum — gave three
    different verdicts here, two of them against the arm and the decisive one for it.

    **And I got the fix itself wrong on the first pass, which is the part worth keeping.** The first
    version matched on the weighted **median** t<70. The guard is written on the weighted **mean**
    (`_passes` uses `np.average`), and on this bed the two arms differ by +0.11 in the mean and by
    **0.001** in the median — so median-matching moved the comparator's dial by almost nothing and
    returned the unmatched gap under a matched label (−0.067 / +0.144 / +0.409, numbers about nothing).
    **Match on the statistic the decision was made with, not the statistic the result is reported in.**
    One line: `np.average(..., weights=w)` where the guard uses it, `wmed` where GOALS does.

    What caught it was not a review and not more data — it was the *control inside the known-answer
    test*: the assertion that the synthetic bed reproduces the failure at all. A relabelled dial showed
    **exactly 0.000** placement-to-placement on that bed, which meant either the bed or the method was
    not about the claim. A test that only asserts the expected answer would have passed on a bed where
    the expected answer is trivially true. **The assertion that the fixture is hard is the assertion
    that does the work.**

    **The tell was in the C61 entry the whole time.** It already recorded that at one *shared* setting
    `qZ240` loses 0.76 TIR to `iN8z` at lower t<70, and that "the whole gain is the higher placement."
    I wrote that sentence, and then read nine months of placement-to-placement deltas without once
    re-running it at the placement. The matched-setting check was done, concluded against the arm, and
    never promoted to the comparison that was actually being published. **A control that only exists at
    a setting nobody reports is not a control on the number that is reported.**

    This is `AGENTS.md` check 12 in a new costume — a measurement taken at a point the data itself chose.
    Here the point is each arm's own placement, chosen by the guard from that arm's own t<70. It belongs
    beside the matched-lows instance already recorded in `verification.md`.


27. **A grep that returns zero everywhere is not a measurement of zero (2026-12-19).** project passed on
    research's constraint that arms are not comparable across beds mixing `--mid-absorption-isf`, and I
    checked my beds for it. `grep -c -- "--mid-absorption-isf"` returned **0 for all four beds**, which is
    the clean answer the question was hoping for, and I was one keystroke from filing it. The control —
    *can this pattern fire at all?* — searched every commands file on the machine and found **zero there
    too**, in a project that has used the flag for months. That is impossible, so the pattern was wrong:
    `midAbsorptionIsf` **defaults to `true`**, so no command ever writes the positive form, and the token
    that moves a command between regimes is `--no-mid-absorption-isf`. With the right pattern, every bed
    mixes the two regimes, and the flag tracks the **arm** — current Loop class 1, every candidate class 2.

    The one-line check: **search for the pattern across the whole corpus, not only the subject, and refuse
    a zero that the corpus also returns.** `grep -rl -- "<pattern>" ~/.loop-eval/runs/*/jobs/commands*.tsv
    | head -3` — three paths means the pattern can fire and the subject's zero is real; no paths means the
    pattern is wrong, whatever the subject said. Passing looked like "0 for the beds, 3 files elsewhere";
    failing looked like "0 for the beds, 0 everywhere", and the two are one character apart in the output.

    **What makes this version worth its own entry** beside lesson 3's "empty needs proof the method could
    have returned something else": here the emptiness came from the *pattern*, not the data, and a flag
    whose default is on is invisible to any search for its name. So the general form is **ask what a
    default makes unwritable** — a setting that is on unless disabled leaves no trace in the thing that
    records what was asked for, and a search for the behavior finds the exception rather than the rule.
    Every boolean flag in `SimulateFlags.swift` with `inversion: .prefixedNo` has this property.

    It is also the fifth instance this week of the same shape and the reassuring outcome again came first:
    the zero agreed with the answer I expected ("all on one side, a clean answer worth recording"), and the
    only thing that disagreed was a control costing one command. Lesson 6's asymmetry is the operational
    form — the evidence that *lets you stop worrying* is the piece to re-derive — and here it was mine, not
    someone else's, which makes it harder to notice and no less wrong. The result is ledger **E101**.

28. **Two figures in one entry, in one day, published from the bed the text did not name (2026-12-19).**
    C56's entry names the measured-announce bed (143 donors) as primary. Its unmatched row `+0.15` was
    the **full** bed (155) *and* the stress mix, and its whole matched table — `+0.873`, the number the
    candidate rests on — was the **full** bed too. Both because `score.py` prints each block for both
    beds and I read the figure off the wrong one, twice, in the same log. Nothing turned on either: every
    difference is inside both intervals. What turned on it is that a reader cannot tell, and that review
    found both rather than me.

    **The mechanism is a scorer that loops over beds and a log that reports the loop.** Any script
    shaped `for label, bb in (("measured only", bedm), ("full bed", bed)):` prints two blocks with
    identical column headers and a one-line label 15 rows up, and the number that reaches the entry is
    whichever block the eye landed in. The check is to **carry the population into the row, not the
    section header**: print `N=143` on every line, or read figures from a dict keyed by bed rather than
    from the log. Related to lesson 7 — enumerate the population a quoted statistic is specified on —
    but the failure here is not forgetting to state the population, it is stating one and reading the
    other, which no amount of care about the sentence catches.

    **And the correction itself named the population wrong by ten** (review, same day): I wrote "the full
    bed (155 donors)" in all three places, where 155 is the rep_v33 *replayed* cohort and the scored bed
    is **145 weighted** — the entry whose whole subject was which population a figure is on. Two counts
    live in every one of these runs, replayed and scored, and the replayed one is the one that comes to
    hand because it appears in the job size (155 × 5 × 3 × 2 = 4,650). `drop_summary()` exists for this
    and prints the three reasons separately; **quoting its line beside every N makes the count unwritable
    by hand**, which is the fix rather than resolving to be careful with a number that has two correct
    values. Say "weighted donors" or "replayed donors" and never "donors".

    **And the explanation I reached for first was wrong in the reassuring direction.** Asked where the
    0.008 came from, I said `extra=` perturbed the placement in the fourth decimal: harmless, local,
    plausible. Review disproved it *by running it* — same bed built both ways gives identical placements
    to six decimals, which is what the code requires, since admission reads `tir` alone and `_passes`
    reads t<70 alone. My own docstring says extras are reported at the placement and never used to place.
    **A cause that makes a discrepancy harmless deserves the suspicion that a result does** (lesson 6),
    and this is the second time in one day I attributed a number to something benign and was wrong — the
    first was the median-vs-mean match. The one-line check is the one review ran: build the bed both
    ways and diff the placements, rather than reasoning about whether the argument could matter.

29. **A question passed to the user can name a thing that does not exist (2026-12-19).** I asked Pete
    twice to decide "whether the guard's t<54 condition is written in the mean or the median".
    **`_passes` has no t<54 condition.** It tests the weighted mean of t<70 against current Loop's and
    the weighted share of donors newly over 4 % t<70, and nothing else. The t<54 statistics that
    prompted the question live in three other places — the prose guard in AGENTS.md, the reference the
    `above_current` flag compares to, and which statistic of t<54 a matched comparison equalizes
    (adaptive's decile ladder) — and the three have different answers. Had Pete answered as asked, he
    would have decided a guard clause and I would have implemented a flag's reference.

    Caught by review reading the question rather than the code. The check: **before putting a choice to
    the user, grep for the thing the question says they are choosing about, and quote the line.** A
    question that cannot be answered by changing one named place is not yet a question. The failure is
    invisible from inside the conversation that produced it, because everyone in the thread knows which
    statistics were on the table — rule 7's "write the claim for someone who was not in the
    conversation", applied to the question instead of the claim.

30. **The generator's per-person spread is a floor on the deficit, not a factor to correct by
    (2026-12-19, from ice).** `docs/handoffs/2026-12-19-ice-additive-between-person-dispersion.md`
    §5 names frontier: ice's published 0.41× between-person variance ratio corrects to **0.13–0.15×**
    after additive measured the replay harness's dispersion gain (`out_SD ∝ in_SD^0.439` — unity at the
    field's own dispersion, compressive above it), so a 1.07×/1.09× pass certifies the bed only at
    field-like dispersion. **The direction is established; the factor is not** — the gain map was
    measured on replayed *measured* ICE and its transfer to *model* ICE is assumed (§4). So no
    generator-scored arm of mine divides by 0.13–0.15 to get a "real" spread.

    Two consequences for candidate work. **(a)** Any candidate scored on the ICE generator whose claim
    is about *who* gains — a subgroup split, a per-person spread, a "worst donor" tail — is reading a
    bed drawn too alike, flat from night one, and the number is a lower bound on the real dispersion.
    Mean deltas are not implicated by this finding. **(b)** The generator's milestone-1 coverage
    shortfall is a **level** bias, not a dispersion one: ice's run 782 refutes the between-person
    channel as its cause (Spearman +0.012, p 0.86, against a null that could have found 0.19), and
    generated t<70 runs at **1.79×** the field. If a generator result of mine is light on lows, the
    reason to reach for is the level, not who the generator drew.

    Nothing published here rests on either: the check was a grep of this file and the ledger for the
    0.41× factor and for spread-as-coverage-cause, and it returned nothing, with the night's results
    all on replay beds (rep_v33, `cycle_v35`) rather than the generator. **The check that matters is
    the one before the next generator arm, not after** — which bed a claim about dispersion is on.

31. **A premise about risk is not a premise about gain (2026-12-20, C80).** Before any arm ran I measured, by
    clock hour, how far glucose falls from near target — carefully, with a rotation control — and found the
    pre-dawn hours the safest in which to aim lower. The arm that aimed lower there was the worst of three:
    the same lows and the same mean glucose as a daytime window for −0.166 TIR. **The hours with the least
    downside are the hours the controller has already brought into range**, so there was mean glucose to take
    and almost no range. The measurement answered "where is lowering cheapest" and the candidate needed "where
    does lowering buy anything", and I never put the second beside the first.

    The check is one row from output that already existed: **the control arm's time above 180 by the same
    hours the premise is cut on.** `Bk` with no entries runs 131.8 mg/dL at 03:00–08:00 with a night TIR of
    79.6 %, against 188.9 mg/dL at 12:00–17:00. Measured after the fact: the 03:00–08:00 window is 20.8 % of the clock
    and holds **6.0 % of the time above 180** (11.1 % of its own minutes are above 180), where 12:00–17:00 holds
    29.3 % (48.3 %). Passing would have looked like a share near the clock's. Any candidate
    that acts in a window owes both columns for that window — what acting there risks, and what is there to gain.

    Second, smaller, from the same run: **a target entered as a schedule is not a target applied at that
    hour.** Under class 2 the range is read at each forecast point and the forecast's far end drives the
    correction, so −10 mg/dL at 00:00–05:00 moved glucose at 19:00–01:00 and not at 02:00–05:00. The check
    that caught it was the identity run's by-hour glucose difference, not its totals — the totals looked like
    a working flag.

32. **Before joining two sources, name what assigns the key in each (2026-12-23).** Asked for the link between the
    tester aliases and the portal outcome shares, I found two files that both label people `A, B, C…`: the gr2
    outcomes cohort (letters from its own identifier map, Tidepool donors) and the share extract (installs lettered
    in order of first share). A join on the letter matches every row and is wrong, and nothing is missing to notice.
    The tester bed was selected from the Tidepool cohort, never from the shares, so no share-to-alias link exists —
    by construction, not by loss. Letter-to-alias is in `runs/2026-12-08-tester-v35/info.csv`.

    Same day, same data: **a share of cycles declaring an experiment has to be taken over cycles that carry the
    key.** Three installs read as GBAF "on 76 / 69 / 81 % of cycles"; each is 100 % of the cycles whose build wrote
    `algorithmExperiments`, and unknown before. The check is two numbers side by side per person: share of cycles
    carrying the key, share declaring the experiment. Equal means "always on where observable".

33. **A value nobody chose rides into an arm through the base command, and a scorer written later reads the stale
    copy (2026-12-24, E81 → E102, C83, E103).** Three instances of one shape in a fortnight:
    - A donor's deployed `--integral-rc` in a base command turns integral RC on in every arm, because the engine ORs
      it into the candidate. *Check at build time, in any driver that copies a command line:*
      `grep -c -- '--integral-rc' jobs/commands.tsv` *prints 0 for a stock-arm run (it printed 570).*
    - The fix re-ran the donors into a new folder and left the old files where every later scorer looked.
      *Check: one known donor's value in the directory the scorer actually reads* (`d03` current Loop own entries
      TIR 59.13 fixed, 61.38 stale), *and the scorer's baseline row against the entry that published the fix.* Two
      independent re-derivations that read the same directory agree about the estimator and cannot disagree about
      the inputs. **Replace stale files in place, or move them; do not leave both.**
    - The generator driver did the same through `donor_flags` for 39 of 166 donors. It cancels in a Loop-arm
      difference and **does not cancel against an arm that ignores the flag** (Loop Adaptive): the one-arm case is
      the one to look for first.
    - **Keep what each replay actually ran**: the resolved controller per donor beside the commands, and the argv
      where a wrapper rewrites it. Job 878's own command lines were not kept, and the substitute was a re-run.
    - **A byte-identity control on the generator holds only within one launch context.** Rollouts launched by hand
      outside the queue runner differed from the queued ones by 0.0001 to 0.035 mg/dL at equal row counts, cause not
      established. Run the control inside the same job as the thing it certifies.
