# trio — lessons

Negative results, method notes and robustness checks for the trio role. Published findings live in
`docs/agents/trio.md`; this file is what did not earn a place there but should not be lost.

---

## 1. A power statement is only as good as the variance it names (2026-12-16)

Registering the replay leg of TIDEPOOL-324, the detectable bias was written as
`1.96·SD_d/√13 ≈ 0.54·SD_d` and then illustrated with ~1.7 TIR points — using the field's own
ΔTIR SD of 3.20. **That is the SD of the truth, not of the paired differences**, and the two
coincide only by accident: good tracking shrinks `SD_d` below 3.20, poor tracking inflates it toward
`√2 × 3.20 ≈ 4.5` when replay's spread is comparable and uncorrelated. The honest bound is therefore
somewhere between ~1.0 and ~2.4 points, decided by a result not yet in hand. Registered as the
formula with that range, not as a figure, because **a figure illustrating a formula hardens into a
bar nobody measured**, and the later reader compares an observed bias against a floor derived from
the wrong variance.

**The defect is the unnamed substitution, not the earliness.** The same slip with a properly cited
prior `SD_d` — the pilot's paired SD over 102 edits, say — would have been defensible and would have
looked identical on the page. So the guard is: **state the variance and where it came from, and
check it is the quantity the formula names, measured on a population the claim names.**

### The tell, and why it is a prompt rather than a verdict

There is a mechanical signal here that the rate-substitution cases of the same family do not have:
*could I have written this number before the run?* A substituted rate is invisible in the
arithmetic; a substituted variance shows up as a power bound computable before the data exists.
**It is the inverse of "a guard whose condition can't be evaluated passes silently" — a quantity
that can be evaluated when it shouldn't be yet.**

**But it flags legitimate practice, so it cannot carry a verdict** (project's counterexample, and
it is a good one): a power calculation done properly before a study takes its variance from a
*measured prior on a comparable population*, which is exactly the textbook thing to do and exactly
what the tell would flag. One instance plus a known exception is a lesson, not a rule — promote it
only if a second role hits it on a different statistic, with the false-positive case named beside it.

### What does travel: the two legs promise different things in advance

- **Ranking** (Pearson r) needs only `n` through Fisher z, so `r ≥ 0.55` at n = 13 is registrable
  as a **figure**.
- **Calibration** (signed error) needs a variance nobody has yet, so it is registrable only as a
  **formula**.

**Registering a formula is the stronger commitment**, because a registered number can be quietly
re-derived afterwards from whatever SD makes it pass.

## 2. Selection into a cohort can make the nearest prior unavailable, not merely imprecise (2026-12-16)

The 27 Loop→Trio switchers have **zero overlap with `rep_v33`, `rep_v33_v39` and `cycle_v32`**, so
the pilot's RC-mode screen (`runs/2026-10-15-replay-change/rc/rc_mode.csv`, 204 donors, 38 integral
RC) gives no rate for any of them. The disjointness is by construction: the pilot selects donors
with long Loop records, and these people are interesting precisely because they left Loop. So
"expect two or three of the 13 on integral RC" was an extrapolation across a selection boundary
rather than a count, and the right conclusion is that **there is no measured rate for this
population at all** — which makes the scan the only route rather than an optional confirmation.
Check for the free answer before spending the query; here it did not exist, and knowing that is
worth the ten minutes it took.

## 3. `therapy.json`'s `insulinType` is two states wearing one name (2026-12-16)

`rapidActingAdult` means either a rapid brand read from `insulinFormulation.simple.brand` or **no
brand record at all**, because `_insulin_type_from_data` returns `(default, None)` on an empty
lookup and the export records no flag separating them. The distinction survives only in the ETL run
log (`<alias>: insulin brand=X → --insulin-type Y`). Consequence: the rule "a donor whose config
cannot be settled from its own record is excluded and named, never approximated" **cannot be applied
from the export alone** — keep the log beside the data. On the 27 switchers all 27 had a brand read
and none defaulted, which is only knowable from the log.

`therapy.json` also carries the **modal** brand only. `doses.json` carries the real per-dose
`insulinType` and overrides the flag, so a mid-window brand change still replays faithfully — but
the single label hides it, and a change inside one arm's window is a confound per-dose fidelity does
not remove (sw16: fiasp → rapid 33 days into a 47-day Trio window). `bolus_other_brand` /
`basal_other_brand` in `_export_manifest.json` detect it; per-dose `insulinType` dates it.

## 4. A mask checked against another copy of itself is not checked (2026-12-16)

The switcher export's coverage check compared my explicit day list against replay's, day for day, and
returned 3,416 = 3,416 with zero discrepancy either way — while two donors contributed 253 of those
days and had **empty export directories**. Both lists were derived from the warehouse; neither was
ever compared against the exported files, which is the join that mattered and the one each side
assumed the other owned. **Two copies of one derivation agreeing is not corroboration.**

Guard, one line, before any day arithmetic:

```bash
for d in full/sw*; do echo "$(basename $d) $(ls $d | wc -l)"; done   # 12 = served, 0 = failed
wc -l */decision_times.csv                                           # thousands = served, 1 = header only
```

Passing and failing values both stated because neither makes the engine complain. See
`docs/agents/verification.md` and TIDEPOOL-329 for the engine half: a header-only
`decision_times.csv` is adopted, parses to zero instants, correctly falls back to CGM cadence, then
sets `decisionTimesAreAuthoritative = true` unconditionally, with the refusal guard above it unable
to fire because `!inWindow.isEmpty` is false.

## 5. A `~/` path is not a claim until you name the host (2026-12-16)

Reported that `archive_box.sh` did not exist, having looked on the simbox. It is a **workmac-side**
wrapper that reaches the box over `psync`/`ssh simbox-mux` — the NAS mount is on the Mac, which is
the problem it was written to solve, so "the box can't reach the NAS" was evidence *for* the tool
rather than against it. Cost: 23 G of per-person traces deleted where
`archive_box.sh <name>` would have put them on the NAS verified and restorable. It was documented
all along, in `docs/handoffs/2026-12-01-all-simbox-compute.md` step 6 — a handoff written by this
role. **The cheapest check was `grep -rn archive_box docs/`, ahead of the filesystem; the
second-cheapest is to say the host before the path**, which makes the claim either checkable or
visibly unsupported as it is written.

Corollary, costlier than the path error: a peer looking in the same place is **one observation
reported twice**. Independent confirmation requires the second check to be able to fail differently
from the first, and "ask another agent to look" usually produces a check that can only fail the
same way.

## 6. Quote an interval sum as a share of something it cannot exceed (2026-12-16)

Measuring temporary-override coverage across the 13 switchers, the first pass summed overlapping
windows and returned **103.0 % of sw27's Loop window** — impossible for a coverage fraction. Unioning
the intervals gives **1,681.2 h → 822.5 h, 858.7 h of double-count, 103.0 % → 50.4 %.** The detail
that makes it teachable: **only sw27 overlaps.** Every other donor's overlap is 0.0 h, so none of the
other twelve rows looked wrong, and four of sw27's windows share the single instant
2026-06-04T16:57. A free-floating hour total would have passed silently on all thirteen.

**The impossible value was the only disagreer, and it existed only because the denominator was a
window length.** So when summing intervals, divide by a span they cannot exceed and let the
arithmetic convict itself. Near neighbour already in AGENTS: "a measure's resolution is part of the
measure" — this is its other half, a measure whose *range* is part of the measure.

**Amended, and the amendment is the larger half (replay, 2026-12-16): the impossible value was telling
me about the data, not about my arithmetic.** The sum was *faithful* to eight overlapping windows; the
windows are what cannot exist. **Deployed Loop can hold one override at a time**, so an overlap is
never a real state of the app — it is independently reconstructed end times. `TemporaryOverrides
.windows(from:)` truncates each window at the next one's start on the Nightscout path (supersession);
the ETL's `overrideWindows` get no such treatment, so overlaps are `--data-dir`-only, and
`OverrideWindow.resolved()` returns the array untouched when no window carries a `revisionKey` — the
Tidepool case — so order is raw JSON order. `active()` then scales basal and ISF from the **first**
overlapping window (`TemporaryOverrides.swift:116`).

So one cause has two symptoms: a coverage fraction over 100 %, which looks like a coding error of
mine, and a dose path driven by an arbitrary one of eight concurrent overrides, which looks like
nothing at all. **I wrote the first up as a lesson about denominators and missed that my arithmetic
was right.** The guard still earns its place — the denominator is what made the impossibility visible
— but the question to ask of an impossible value is *which of my input and my arithmetic is lying*,
and the answer is not always the arithmetic.

## 7. A comparison has a resolution too, and it fails in both directions (2026-12-16)

Testing whether `--apply-overrides` does anything on the `--data-dir` path, two checks in a row were
at the wrong resolution, in opposite directions:

- **Too coarse to exist.** The first run passed the class-1 flags as a single quoted shell argument.
  All four arms died `rc=64` and wrote no trace. The comparison then hashed two non-existent files,
  found them equal, and printed **"IDENTICAL → flag is a no-op"** — a vacuous pass produced by the
  very check built to detect vacuous passes. `shasum` on a missing file errors to stderr and the
  pipeline carried on.
- **Too fine to mean anything.** The second run worked but compared **sha256 of whole trace files**,
  which differ in JSON byte layout, and printed "DIFFERENT → flag is honored" while every prediction
  field matched exactly.

What settled it was comparing the quantities the question was about and nothing else: per-prediction
`baselineEventualBG`, `baselineDose`, `isf`, `baselineRC`, `baselineMomentum`, `baselineIOB` —
bit-identical, max |Δ| 0.0000, over 649 predictions on sw27's densest override stretch (576
override-hours in three days). **Verdict: `--apply-overrides` is a no-op under `--data-dir`.** It is a
parameter of `NightscoutEvalDataSource`; `JSONFileDataSource(baseURL:)` takes none, and the engine
resolves `therapy.overrideWindows` unconditionally (`ClosedLoopSimulator.swift:3545`,
`EvaluationEngine.swift:563`).

**Guards:** assert the artifact exists before comparing it, and compare the fields the question names
rather than the file that contains them. Both are one line; neither was there.

**What it cost:** a diagnosis sent to two peers claiming sw27's forecast error came from overrides
being absent. They were present throughout. The date survived the correction — 69 of the worst 100
cycles on sw27's override days, anchor exact at t+0, monotone growth to 7.87 by t+360 — and the
mechanism did not. **A right date with a wrong mechanism is the shape to expect when the explanation
was reached for rather than measured** (this is the second mechanism offered for the same donor in one
session; the first was second-app control, killed at 0 of 1,860 decisions inside any no-decision
stretch, both stretches being in the Trio window entirely).

## 8. Override recording is asymmetric across an app switch (2026-12-16)

12 of the 13 replayable switchers use temporary overrides in their **Loop** windows — 0.1 % to 50.4 %
of window hours, sw17 at 682 h and sw27 at 822 h — and **every Trio window reads exactly 0.0 h.**

The zero is structural, not behavioral: Trio uploads each override as a Nightscout `Exercise` event
carrying preset name and duration, while `therapy.json`'s `overrideWindows` is built from Tidepool
`pumpSettingsOverride`, a Loop record. So a Trio period is override-blind in the same way it is
oref-settings-blind — **a third axis of the settings-blindness bound, and the first that reaches the
comparison rather than one arm's own faithfulness:** whatever overrides do to TIR lands entirely on
the Loop side of every switcher's delta.

`overrideWindows: []` on a Trio window is indistinguishable in the file from a person who used no
overrides, and the discriminator is which app wrote the period, not anything in the field. Reading the
zero as "they stopped using overrides after switching" is an absence of record read as an absence of
the thing — see entry 4.

## 9. The engine begins 16 h into the requested window, so a masked first day is a partial day (2026-12-16)

`simulate --start D --end E` does not start scoring at `D`. Measured on sw26, three runs differing
only in the start date:

| requested start | trace `intervalStart` | first scored day complete? |
|---|---|---|
| 2026-05-15 | 2026-05-15**T16:00** | **no** — 96 counter points, 8 h of 24 |
| 2026-05-14 | 2026-05-14T16:00 | yes |
| 2026-05-13 | 2026-05-13T16:00 | yes |

**The failure it causes is a unit mismatch inside a comparison, not a missing arm.** Score a replay
against a day mask and the first masked day is 8 h of replay against 24 h of field — a TIR computed
on a third of a day, differenced against a whole one, with nothing in either number saying so. On a
36-day window it is 1 day in 36 and invisible; the arm runs, the trace is well-formed, the day count
matches, and the only tell is `intervalStart` carrying a time nobody asked for.

**Guard: pass lead days before the first day you intend to score, and check `intervalStart` against
the first mask day rather than against `--start`.** The run now takes `LEAD = 2` with scoring still
masked to the window. **This is the same defect as the sw04 therapy gap** — a partial first day scored
as a whole one — reached by a different route: there the record started late, here the engine does.
**So "does the first scored day have 24 hours of everything it needs" is the question, and the record
is only one of the things that can be short.**

## 10. A patch applied to a running job does nothing, and the job's log looks healthy (2026-12-16)

The replay leg was submitted, the queue runner picked it up, and the burn-in fix above was then
patched into `run.py` while that job was executing. Python imports once at start, so **the running
process held the old code in memory and kept emitting arms with no lead** — `pgrep` showed
`--start 2026-06-20T00:00:00Z` on a live arm whose patched job list says `2026-06-18`. The log read
`rc=0 trace=True` for every arm, because the arms were fine; they were answering the old question.

Two things to do, in this order:

- **Smoke-test before submitting, not after.** Three one-day arms at 1.7–6.0 s each caught the cadence
  question and would have caught this one; I ran them after the job was already queued.
- **When a patch lands under a running job, the job is stale, not merely behind.** Kill it and
  resubmit — and kill the **wrapper**, not only the worker: killing `python run.py` left the zsh
  script and its `tee` alive, so the runner's slot never freed and the next job sat in `pending/` for
  three minutes looking like a scheduling problem.

This is the frozen-code-per-batch rule arriving from the other direction: that rule stops a *shared
checkout* changing under a batch, and says nothing about the author changing the runner's own script
under it. Cost here was ~70 s, because the patch happened to be two arms in.

## 11. A column named `tir` that holds a count, and the delta that hides it (2026-12-16)

The switcher scorer read per-person field TIR from `per_user_day.csv`, whose producer writes
`SUM(CASE WHEN bg BETWEEN 70 AND 180 THEN 1 ELSE 0 END) tir` — **counts of 5-minute CGM buckets, in
columns named `tir`, `t70`, `t54` as though they were percentages.** The scorer averaged them as
percentages and differenced them against the replay's genuine percentages.

**The level convicted it and the delta would not have.** `field_loop` printed 145–268, impossible for
a TIR, which is what prompted the check. The per-person **deltas** from the same wrong numbers were
+15.68, −13.20, +11.03, −14.83 — an entirely ordinary-looking spread of TIR changes. A per-person
agreement table naturally prints deltas; had it printed only those, there was nothing to notice.

**This is not a new shape: it is the common-mode clause doing exactly what it says** (project's
correction, and it is the better reading). The error was **asymmetric** — counts on the field side,
genuine percentages on the replay side — so it was never going to cancel in the difference, and
*"deltas are safe against common-mode error and nothing is safe against an error the arms do not hold
in common"* already covers it. **The remedy is also already written**, in the matched-lows clause:
*emit each arm's own levels beside every delta.* Had the per-person table done that from the first
run, 145–268 would have been sitting in it. I had reached for "mirror of the matched-lows clause",
which made it sound novel; it is that clause's own guard, unapplied.

**The part that does generalize past units: a VARYING rescale corrupts a correlation in a way a
constant one cannot.** `n` varies 202–288 per day, so count → percent is a per-day factor. A constant
factor would have left `r` untouched and only broken the bias leg. Here the bias leg fails **loudly**,
on units, and `r` fails **quietly** — and `r` is the leg that looks robust, so it is the one a reader
trusts. **When checking whether a rescale matters, ask whether it is constant across the units being
correlated, not merely whether it is a rescale.**

**It is not a constant rescale, which is why it reaches `r` and not only the bias.** `n` varies
202–288 per day, so count → percent is a per-day factor: the calibration leg would have been wrong
outright, and the ranking leg **subtly** wrong, which is worse. Fix: `tir_pct = 100 * tir / n`
computed once, with the unit in the name.

**Guard, and it is the cheap one: in a per-day CGM table, say in the column name whether a column is
a count or a percentage.** `tir` is the name of a percentage everywhere else in this project.

**The practice, which is the headline over this entry and over entry 10: a scorer run against 8 arms
costs nothing and tells you what a scorer run against 78 would have told you two hours later.** The
812 kill is only the occasion that taught it — *smoke-test before submitting, not after* — and this
entry is the payoff, three hours later, on the first run where it could have paid. A scorer run on 8 arms costs seconds
and tells you what a run on 78 would tell you two hours later. **The previously published field
number was checked rather than assumed**: corrected per-person deltas mean **+1.14** against the
**+1.28 [−0.39, +2.92]** reported earlier from the same CSV, the gap being the day mask — so the bug
was fresh in the scorer and had not reached the registration or any card.

Fourth unit mismatch in the project in one day and the second in this file family, after a coverage
screen comparing CGM **rows** against a mask's **buckets**. Both in per-day CGM tables, both counts
meeting percentages, both failing in the direction that reports health.

## 12. A search whose own filter excluded the answer reads exactly like a search that found nothing (2026-12-16)

Auditing which scripts consume `per_user_day.csv` before renaming its columns, the first attempt —
`grep -rln per_user_day ~/.loop-eval/runs/` across 605 run directories and >100 GB — timed out. The
narrower retry, `find . -maxdepth 2 -name '*.py' -newermt 2026-10-01 | xargs grep -ln`, returned
**nothing**, and for a moment that read as *no consumers*. Both `did.py` and `tdd.py` contain the
string on their line 5 and 6; the `-newermt` filter excluded them.

**Nothing in the output distinguishes "the filter removed the answer" from "the answer does not
exist."** Same family as the throttle that can read as "no work to wait for" when it means "I cannot
tell", and as the sub-second duplicate screen whose floor exceeded the quantity it screened for — a
search is a measurement and its filters are its resolution.

**Guard: put a known positive in the scan.** I caught it only because I could name two consumers and
they were absent from the result. A scan over a corpus you cannot enumerate needs a case you know it
must return; if it comes back without that case, the scan is broken rather than the corpus empty.

**Amended an hour later by the same episode, which falsified the line I first wrote here.** I had
concluded *"for a rename, the enumerable list beats the search — the consumers were the three I could
name, not the three a grep found."* **Then the abandoned exhaustive grep finished and returned six, in
two run directories.** My enumeration had missed an entire later field run
(`runs/2026-11-24-trio-vs-loop-field`, with its own `pull_days.py`, its own `per_user_day.csv` and
three more consumers) because I had forgotten it existed. **Both instruments failed, in opposite
directions and for opposite reasons** — the filtered search excluded what it could have found, and my
memory could not enumerate what it had never indexed. So the guard is not "prefer enumeration": it is
**use both and reconcile them, because each one's blind spot is the other's coverage**, and the
disagreement is the finding. The known-positive check is what makes the search's half trustworthy;
nothing makes memory's half trustworthy, which is the stronger half of the lesson and the opposite of
what I first wrote.

(Outcome: all six consumers convert correctly — `did.py:6`, `behavior.py:10`, `compare.py:8`,
`switchers.py:7`, with `tdd.py` joining on the column and never reading it — so no published number
was ever affected, and the scorer was the only offender.)

**And a cost that showed up immediately: editing working historical code is not free.** A purely
cosmetic comment appended to `tdd.py` ran past the end of a continued line and left a `SyntaxError`,
caught only because the rename made me re-run it. I had re-run `did.py` after patching and not
`tdd.py` — the same rule applied to one of two consumers. That is why the November run was **annotated
rather than renamed** (`COLUMN_UNITS.md` in both directories, recording that the corpus is knowingly
inconsistent): where every consumer is already correct, the scripts are the record of how a published
number was produced, and a rename buys nothing a note cannot.

Corollary on the rename itself: **rename the artifact the consumer reads, not only the producer.** The
column names were fixed in `pull_days.py` *and* in the existing CSV's header, because fixing only the
producer leaves the hazard in the file everyone reads until somebody pays for a 104 GB re-pull — the
"verified against the artifact that was changed rather than the one the consumer reads" trap. Then
re-run the consumer: `did.py` reproduced **DiD +1.73 [+0.50, +2.94]**, t<54 **−0.03 [−0.15, +0.09]**,
washout **+2.31 [+0.52, +3.89]** — identical to the published figures, which is the evidence that the
rename changed names and not results.

## 13. A Trio window has no decision cadence, and the arm runs anyway (2026-12-16)

`decision_times.csv` in a Tidepool export is built from Loop `dosingDecision` records. **Trio uploads
none.** Measured across the 13 replayable switchers:

| window | decision rows per donor |
|---|---|
| Loop window | 9,796 – 37,019 |
| **Trio window** | **0 for eleven, 1 for sw04, 271 for sw27** |

With `--data-dir` and no explicit `--decision-times-csv`, `simulate` adopts the export's file and
treats it as authoritative, so a Trio-window arm **stepped 187 times across 97 days**. Every arm
printed `rc=0 trace=True`, wrote a well-formed trace, and reported the right date range.

**The only tell in the entire output was an oref arm finishing in 15 s**, and I was reading wall times
only because I was chasing an unrelated defect. Nothing about a near-empty grid announces itself: the
trace has a `counter` series, a `predictions` array and an interval, all internally consistent.

**This is the AGENTS cadence trap arriving at precisely the case it describes — and the fact that
should have prevented it is a sentence in this role's own overlay**: *"Trio uploads no
dosingDecision."* I wrote that line, and then built a Trio-window arm on recorded cadence. **Knowing a
fact and applying it at the moment it bears are different events**, and nothing in the build step
asked the question the overlay already answered.

**Guard, one line, before any windowed replay: count the decision rows inside the window you are about
to replay, not in the export.** `sum(1 for r in dt if start <= r.day <= end)` — an export with 37,019
rows can hold 0 inside the window that matters.

**Fix and the design decision it forced.** An empty `--decision-times-csv` (header only) makes the
engine fall back to CGM cadence — the same path the 12 header-only donors take. **Both legs were moved
to CGM cadence, not only the broken one.** A bracket built from two hosts exists to isolate host-ICE
bias; if one leg keeps recorded cadence and the other uses CGM, the two deltas differ in clock as well
as host and the bracket no longer measures the thing it is for. The recorded Loop-window cadence is a
separate sensitivity, not mixed in. **When a defect forces one arm of a comparison to change, check
whether the comparison requires the other arm to change with it.**

## 14. `pkill -f` missed the interpreter's real name, and `pgrep -c` reports nothing and zero alike (2026-12-16)

Killing a superseded job, `pkill -f "python run.py"` matched nothing: the process is **`Python run.py`**
— capital P, the Xcode framework interpreter. The liveness check immediately after was
`pgrep -fc 'run.py|loop-eval simulate' || echo 0`, and **`pgrep -c` exits non-zero when it finds
nothing, so a true count of zero and a pattern that matched nothing print the same `0`.** I read it as
dead.

It was not. The old job ran **ninety minutes beside its replacement, two pools of four writing
identical filenames into one output directory** — the superseded code's arms and the fixed code's
arms, last writer winning. They were separable after the fact only because the fix changed
`intervalStart`, which is luck, not design.

**Guards, both one line:** kill by **PID** when it matters, and verify with a positive assertion that
can fail — `pgrep -f run.py | wc -l` must print exactly `1` after a relaunch, and the count of
`loop-eval simulate` must be at most the intended parallelism. Printing those two numbers after
launching 814 is what makes "one pool, four workers" a checked fact instead of an intention.

Same family as the remote-check exit-status memory (a no-match `grep` exit 1 read as "ssh failed")
and the throttle whose condition could not be evaluated. **Three instances now of a shell check whose
failure mode is indistinguishable from its success value**, which is the argument for making the
assertion positive rather than reading a count.

## 15. Late-received CGM silently thins a replay window, and the arm reports clean

The engine's visibility gate is deliberate and correct: a decision at `t` sees only samples with
`receivedDate ?? startDate <= t` (`InputWindowBuilder.swift:93`), because a controller cannot dose
off a reading it did not hold. Several donors' Trio-era uploads **backfill overnight**. On sw26,
**94–96 % of readings timestamped 00:00–04:00 UTC arrived more than an hour late** — overall median
lag ~1 min but p90 **725 min** and max **1436 min**. The replay therefore cannot step overnight at
all: the counter stopped around 22:00–23:50 every night and
resumed 05:00–06:30 every morning, for **666 hole-hours of which 479 had CGM readings sitting
inside them**.

**Nothing in the output says so.** The arm exits 0, writes a well-formed trace over the right date
range, prints no warning, and the export's own `glucose.json` shows a healthy 284 buckets/day. The
median counter coverage was **186 points/day against the export's 284** — and because the readings
and the buckets matched exactly, there was no duplication tell either. Across 13 donors the Trio
legs ran **0–95 % late** against the Loop legs' **0–18 %**, costing one donor every scored day
(sw26: 46 export days → 1), another all but five (sw12: 88 → 5), a third all but thirteen
(sw08: 95 → 13).

**The surviving days are selected, not a random subsample** — which is the part that reaches the
numbers rather than only the n. sw12's field Trio TIR is 74.58 over its 81 complete field days and
**65.81** over the 4 days its arm could score: the days whose uploads behaved are not the days whose
glucose behaved. That 8.8-point gap flips the cohort's field mean from **+1.14 to −0.34** between a
field delta measured over all of each period's own complete field days and one measured only over
the days the replay arms could actually score.

Which forces the construction, and the reason this is not a cut: **the field side of a correlation
must name the same days as the replay side**, or the join is between two populations — AGENTS.md's
two-party rule, reached from the mask rather than from the units. Report both, because they answer
different questions. The field delta over all of the person's complete field days is the better
estimate of what actually happened to them; the one restricted to the days the replay could score
is the only one comparable with a thinned replay leg, and it is noisier because it rests on fewer
days. Neither is the honest one alone.

**Corrected 2026-12-16 — which gate stops the step, because the wrong answer implies the wrong
fix.** This entry first said `--cgm-stale-guard-min 5` was what blocked the overnight cycles. It is
not, and the two gates are **nested rather than two settings of one threshold** (replay's
resolution, verified here against the source). `DecisionTiming.skip` compares
`substrate[...].startDate` and **never consults `receivedDate`**; on a backfilled night the
timestamps are perfectly regular, so the stale guard sees a neighbour ~150 s away and passes.
Visibility binds *afterwards*, and the step actually dies at `InputWindowBuilder.swift:98` — the
30-minute minimum-data check applied to the already-filtered slice. So **an arm's lost steps are
the union of two causes**, a sparse-timestamp one and an upload one, and lowering the stale guard
would not have recovered a single overnight cycle. The dead window also runs 30 min past the last
visible reading, not 5.

**The agreement that nearly hid this is worth more than the mechanism.** Replay's upload-only
screen and my arms' missing-step counts matched on my window (222 / 119 / 12 steps per day), and
that agreement is a **property of these donors** — whose timestamps are regular, so only the
upload gate ever binds — not an identity between the two quantities. Two measures agreeing is not
evidence they measure the same thing; it is the corroboration trap arriving through a check that
happened to work.

**Guard, one line, before reading anything from an arm:** the share of the window's readings whose
`receivedDate` lags `startDate` by more than an hour, or equivalently the arm's counter buckets per
day against the export's glucose buckets per day. Both are cheap; the second needs no knowledge of
why. Deriving the day mask from each trace's own coverage — written for the 16 h start offset,
lesson 9 — is what surfaced it, which is the second time that one mask has caught a defect it was
not built for.

The near relative of lesson 13: there a Trio window had no decision cadence and an arm stepped 187
times across 97 days. Both are **an input absent in the second app's window only**, both produce a
clean exit, and both are invisible to a reader of the trace. **A window's cadence and a window's
visibility are separate inputs, and a second-app window can lose either.** Whether the cause here is
Trio's uploader or simply the later calendar period is **not identified** by a switcher design: the
Trio period always follows the Loop period, so app and era are confounded by construction.

## 16. "Four of four" needed a cohort counted as one case and a person counted twice (2026-12-18)

The reverse-direction check (Trio→Loop, TIDEPOOL-348) answered its registered question cleanly: no
consistent sign across the three switchers, per-person spread ±13 to ±19 TIR against a disputed
effect of about 2. **The negative is not the lesson.** The lesson is the claim I built beside it and
reported twice before it was taken apart.

I wrote that **both switch directions favor whichever app the person moved to** — "four of four" —
and called it independently corroborated. It took three separate errors to say that, found by three
separate recomputations:

1. **The arm.** The figure carrying it (+6.93 toward Loop) came from the Loop arm that *includes*
   days after each person adopted guard+runway — N 2026-11-12, P 2026-11-17, W 2026-10-25.
   Including those days moves P from −13.53 to −0.59 and W from −3.83 to +2.87. On adoption-free
   days the mean is **+0.67 and the tally is 1 of 3, not 2 of 3**. I had called the contaminated arm
   "the comparable construction"; it is the opposite, because these adoptions fall *after* the
   switch while the forward study's Loop arm is *before* its switch, so the contamination has no
   mirror there.
2. **The fourth case was the first case.** The single Trio→Loop person inside the forward cohort is
   `5e5305ffca`, letter N of the reverse cohort — the same human on two windows under two screens,
   and the most extreme value in both. Established by joining the two day tables: 49 overlapping
   days, app label agreeing on all 49. Two donors cannot agree on 49 days of app history.
3. **The forward "case" was a cohort of 27.** Of those, 19 favor the destination and 8 do not
   (washout 0, mean +2.03, range −4.34…+6.40; 18 of 24 at washout 14). Collapsing 27 people into
   one case is what made a four-item tally expressible at all, and it is the error I did not find
   myself.

**A confound that turns out to be one of the project's own measured changes is a term to subtract,
not a limitation to declare.** Guard+runway has a date and a measured effect, so the adoption days
come out of the arm; a generic confound ("more attention after any platform move") is exactly the
one you cannot remove, which is why filing a measured change under it is the costly mistake. Here
subtracting it turned a 2-of-3 pattern into 1-of-3 — the difference between a finding and one
person.

**Guard, one line, for a cross-cohort tally:** join the two cohorts on their identifier and count
overlapping days before adding their cases together; passing is an empty intersection, failing is
one id in both. And state n as people, never as "cases" — a tally whose items are a cohort and three
individuals is not a tally.

**What actually worked, across all three.** Not scepticism and not care: arithmetic. Each error died
to someone recomputing something — a re-derivation of 19-of-27, a join on 49 days, an independent
bootstrap — and none of us argued another out of anything. Every claim that nearly survived was
phrased as corroboration: "a fourth case", "the comparable construction", "independently produced".
Self-check rule 6 relaxes the standard for evidence *for* a result when someone else produces it,
which makes "someone else produced it" the one phrasing that buys credence cheaply. It is worth
asking of any such claim whether the second party produced a number, and then whether their number
and yours are about the same people.
