# AGENTS.md — LoopEval project context

LoopEval evaluates **insulin-dosing algorithms** (Loop's LoopAlgorithm, oref/OpenAPS via
OpenAPSSwift) and candidate changes to them, by replaying real-world CGM + insulin data.
The goal is to estimate the therapy impact of an algorithm or settings change **before it
is ever tried on a person**. It is safety-critical work: insulin dosing errors cause
hypoglycemia, which can be immediately dangerous.

**Optimization target: TIR ↑ (70–180 mg/dL) AND time-below-70 ↓.** A win on one metric
that costs the other is not a win. Time below 54 is a guard, not a target: report it beside
every result, and treat an unusually large rise in it as disqualifying. Time below 70 is the
low-side measure because change in it can be predicted; change in t<54 is too rare to rank
candidates on (ice LESSONS 147).

**Privacy:** Nightscout data is a real person's medical data. Never commit or publish a
Nightscout URL, hostname, token, or anything identifying. Use placeholders
(`https://YOUR-NS.example.com`) and anonymous aliases (`user1`, `user2`, …) in anything
written to the repo. Keep real URLs, tokens, and per-dataset config in the git-ignored
**`PRIVATE.md`** — see *Private site config* below.

---

## Roles

This repo is worked by several agents with different jobs, each in its own worktree. This
file is the part they all share; the role-specific context lives in an overlay that
`CLAUDE.md` imports through **`ROLE.md`** — a git-ignored one-line file naming the overlay
for that checkout (copy `ROLE.example.md`, exactly like `PRIVATE.md`).

| Role | Overlay | Job |
|---|---|---|
| frontier | `docs/agents/frontier.md` | Does a candidate change actually help? Lift, scoring, the ledger. |
| simulator | `docs/agents/simulator.md` | The replay simulator, owned by agent `loopeval-replay`: engine, dosing adapters, CLI, analysis package, replay fidelity and the ETL fixes that divergences lead to. |
| eda | `docs/agents/eda.md` | Observational analysis of the data; the live distribution study. |
| scenarios | `docs/agents/scenarios.md` | Synthetic scenarios: hand-built cycles with no donor record behind them. Overlay still a placeholder. |
| research | `docs/agents/research.md` | Literature review: how the field builds and evaluates AID algorithms, set against our work; proposes new paths. |
| ice | `docs/agents/ice.md` | Generative models of the insulin counteraction effect: learn realistic ICE, behavior included, from the donor pool and drive the simulator with it. |
| additive | `docs/agents/additive.md` | Forward patient simulator composed from named, evidenced factors (physiology, meals, exercise, illness, cycle, sensor, pump, behavior traits), run closed-loop through the external plant. |
| trio | `docs/agents/trio.md` | Trio (oref) under LoopEval: oref fidelity on Trio donors, and Loop vs Trio on the same people. |
| myloop | `docs/agents/myloop.md` | CamAPS FX (Cambridge adaptive MPC, mylife myLoop) as a source of ideas: verified evidence base, CamAPS-inspired candidates for Loop and for simulation. |
| adaptive | `docs/agents/adaptive.md` | The Loop Adaptive Algorithm: dosing with far fewer inputs and no settings to manage, judged on closed-loop outcomes against LoopAlgorithm. |
| earned | `docs/agents/earned.md` | Earned complexity: the simplest body model and dosing function that reproduce outcomes, each mechanism added only when a decision-relevant statistic fails. |
| review | `docs/agents/review.md` | Independent check of the other roles' results before they reach Pete: claims, statistics, reproducibility, and faithful replay; finds what to simplify, merge or remove. |
| project | `docs/agents/project.md` | The project as a whole: keeps the roles on GOALS.md, moves findings between them, owns the representative cohort and shared compute order, reports to Pete. |
| — | `docs/agents/verification.md` | Faithful replay and identity checks: the standard every role self-checks against; run independently by review. |

**Keep to your own overlay.** One file, one owner: roles never edit each other's overlay, so
merging between worktrees stays conflict-free. Anything that turns out to matter to every
role gets promoted into *this* file deliberately, as its own commit.

**Shared work lands on `main`.** Tooling, the engine and the analysis package are common
property; commit them to `main` and the other worktrees pick them up on their next merge.
Findings stay in the role's own files.

**Publishing back to `main`.** Merges run both ways. When a role branch grows something the
others need — a new analysis module, a CLI flag, a fix in shared code — publish it:

1. `git merge main` **in your own worktree first**, so conflicts get resolved where you can
   run your own checks, never on the trunk.
2. Re-run what your change invalidates *before* publishing, not after. For anything touching
   the engine or the dose path that means the identity check (`docs/agents/verification.md`).
3. `git -C <main worktree> merge --ff-only <your-branch>`, then push.

`--ff-only` is the enforcement, not a nicety: it can only succeed if step 1 was done against
the current `main`. If it refuses, `main` moved while you worked — merge it again and retry.
The invariant it buys is that `main` is a strict superset of every role branch, which is what
makes "pick it up on the next merge" mean anything.

**What `--ff-only` does *not* catch: carrying someone else's file back a version.** A branch
that merged `main` an hour ago, then fast-forwards, publishes its hour-old copy of every file
it didn't touch. `--ff-only` succeeds precisely then, because the stale content is on top. So
check what you are actually about to publish, not just that the merge is clean:

```bash
git fetch origin && git merge origin/main      # in your own worktree
git diff origin/main HEAD --stat               # every file listed must be one you own
```

Read that `--stat` twice: every file listed must be one you own, **and nothing may be listed
that you did not deliberately change**. A submodule pointer swept in by `git commit -a` appears
only as `LoopAlgorithm | 2 +-`, and a deletion of someone else's new code appears as a line
count beside a file you do own — both pass a casual reading of the first test and fail the
second.

Found the honest way, by review, three times in one day (2026-12-15): a stale merge that would
have reverted a GOALS edit made an hour earlier, a `commit -a` that swept a dirty submodule
pointer, and a stale merge that would have deleted 38 lines of `scoring.py` landed while review
was writing the standard describing them. A fourth the next day (trio, 2026-12-16): a dirty
`LoopAlgorithm` pointer in the worktree, on the very push that was correcting a different error.
**Three of the four were caught by the one-line check and none by a reading of the status** —
which is the argument for running it rather than looking carefully, since in each case the author
was already looking carefully, at something else.

**Who approves a publish (Pete, 2026-12-05).** A role publishes its own work to LoopEval's
`main` without waiting for Pete (board review mode self_approve). It still writes the exact
summary on its card first. Three kinds of publishing still wait for Pete's review on the board:
- pushes or PRs to LoopKit/LoopAlgorithm or any other upstream repository;
- Zulip or any other public post;
- anything public, including a public artifact.

The privacy rules below apply to every publish.

**Cross-role findings go in `docs/handoffs/`.** When one role measures something another role
needs to act on, write it as a tracked file there (see `docs/handoffs/README.md`) — not in the run
directory. `runs/` is a gitignored symlink out of the repo: nothing in it appears in `git status`,
in a diff view or on GitHub, and it does not travel between worktrees, so a handoff left there can
be unreadable to the very role it is addressed to. On `main` it reaches every checkout on the next
merge. The evidence stays in the run dir; the handoff cites it. If the peer's session is live, send
a one-line message pointing at the file.

**Publish the finished piece, not the work in progress.** Everything on `main` reaches every
other checkout, so what goes back is the reusable thing — the module, the flag, the fix. A
half-built experiment stays on its role branch until it is worth someone else's merge. The
failure this prevents is the split one: a rule written into `main` whose code never left the
role branch (`AGENTS.md` pointed every role at `dist_views.style.OUT` while the module
existed only on `eda`, so no other worktree could import it).

**Committed code and docs run on any machine.** LoopEval is built for whatever hardware its
user has. Code and live docs (overlays, guides, docstrings) name no host and no home-directory
path: a script finds its inputs through an environment variable with a default under
`~/.loop-eval/`, or relative to its own checkout. Which machines you have, what each one runs
and how to reach them goes in `PRIVATE.md`. Dated records (lessons, handoffs, the ledger) may
say where a run was done.

## Working style

**Answer questions in the scratchpad; publish only when asked.** A question gets its
answer in the session, with the work living in the scratchpad or in a named script under
`analysis/`. Published documents and artifacts — the distribution study above all — change
only when the user explicitly asks for them to change. Finding something is not a reason
to publish it.

**A published document carries only what says something important about the subject.**
Not every true result earns a place on the page: a negative answer, a methods note or a
robustness check belongs in the role's own lessons file, and in the commit message. If a
section has to explain what a thing is *not*, it probably belongs there instead.

**State the current position and why, never the route to it.** No revision history, no
"an earlier version measured X", no account of what was tried and rejected — that is what
the lessons file and the commit log are for. Method earns a place only where it changes
how a number must be READ: a definition the reader needs ("a settings change is an
editing session, hour-collapsed"), or a limit that bounds the claim. The reader wants the
cohort, not the story of measuring it.

**A lesson about a silent failure records the one-line check that would have caught it.**
The recurring failure in this project is not a wrong number, it is a *key that looks like the
key and isn't*: a join, index, sort or lookup that silently matches nothing, or matches the
wrong thing, and returns output that reads as a good result — so nothing in the output invites
a check. Vigilance does not fix that, because the failure's whole character is that it looks
fine. A cheap independent disagreer does: correlating a substituted series against the column
it was supposed to come from (0.9973 when it worked, 0.22 when it silently missed); `ls -1tr`
against `ls -1` when a runner's order is mtime and the names are numbers; a screen's own floor
checked against the quantity it screens for. Each is one line. **So when a lessons entry records
one of these, it names the guard beside the defect** — which key, which check, what the passing
and failing values looked like. The reason the family keeps recurring is less that people skip
the check than that nobody writes down which one-line check guards which silent key (ice's
observation, 2026-12-16, after seven instances across five authors in one day).

**A check has two quantities in it, and the recurring failure is that they are not the same one.** This is the
key-that-looks-like-the-key family moved from the join to the **check**: the comparison runs and returns a number of the
right type and roughly the right size, and that number is about something else than the expected value is. Four
instances in one day from three authors (2026-12-16, TIDEPOOL-324/327):
- **An expected value counted under a different rule.** A slice guard required per-window day counts to sum to the
  field analysis's **3,416**, which counts days *with closed-loop data*. The windows' calendar span is **3,602**, so a
  correct slice fails on **30 of 54 windows**. The author had been filing this family all day.
- **A column true by construction.** "Is there a `pumpSettings` record inside the Trio window" read from `therapy.json`,
  which stores schedules already expanded across the whole window with no upload time, answers **yes for all 27**. The
  quantity that answers it is a content-changing settings era, and even that needs two exclusions: on one donor the
  naive version found four changes, **two of them a DST pump-clock shift and one a window-truncated first day**.
  **That rule was withdrawn, and what replaced it draws the line worth keeping: an unobserved *change* is ambiguous,
  an unobserved *period* is not.** "No settings-era change inside the window" has two causes the record cannot
  separate — didn't retune, or retuned without uploading — so it cannot carry an exclusion. "No settings era covers
  this window at all" has one meaning and is decidable from the export, and on the same cohort it excluded **10 of 12
  donors with zero days of therapy coverage over the window their Loop arm is the baseline for** (0/96, 0/38, 0/39,
  0/84, 0/72 …), where all 13 of the replayable donors cover theirs. Same file, same cohort, opposite epistemic
  status. **Before resting an exclusion on an absence, say whether the thing absent is a change or a record** (trio,
  2026-12-16).
- **An expected value nobody can re-derive.** A recomputed day count was to be compared with the same 3,416, which also
  requires **≥ 20 dosing records of one app with the other absent and ≥ 202 of 288 CGM buckets**. No export reproduces
  that rule. The fix is to check against the **explicit list**, day for day.
- **One side mismeasured, the other verified.** A coverage screen compared per-day CGM **rows** against a mask's `n`,
  which counts **5-minute buckets**. On one donor a 288-bucket day carried **391 rows**, so a short day with a
  double-uploaded sensor read **136 % of `n`** and never flagged. **The sign is the trap: it hides the defect rather than
  inventing one.**

**The guard is not "look harder."** Before running a check that has an expected value, **name the quantity on both
sides**: what is counted, under whose rule, on which clock. If the expected value came from someone else's rule, use
their explicit list rather than re-deriving it, or state the check as a disagreer with bands instead of an equality.
**In a two-party comparison, each side verifying its own half leaves the join unverified**, and the join is where a unit
mismatch lives: in the fourth instance neither party was wrong about its own half. So **state the unit in the
comparison itself** (a column name such as `cgm_buckets`, not a belief in each author's head). **And the direction of a
silent failure is a property of the units, not luck:** rows against buckets fails upward and reports health, while the
inverse would have thrown false alarms and been fixed in a minute (trio). All four surfaced while the quantity was being written down for someone who had not been in the thread; none would
have surfaced from re-reading the output (replay, trio and project, 2026-12-16).

**A check can be correct and aimed at the wrong object, and passing is what makes it feel finished.** The near
neighbour of the trap above, and not the same thing: there the expected value belongs to a different quantity, here the
**check itself** is pointed at a different artifact than the claim. It runs, it passes, and its passing is read as the
claim being settled — so unlike a check that fails, nothing invites a second look. Two instances in one afternoon from
one author (frontier, 2026-12-16):
- **A fix verified against the artifact that was changed rather than the one the consumer reads.** 1,431 stale oref
  stats were moved out of `stats/` and the per-donor counts came back clean — but `score.py` globs `stats_v37/`, the
  masked output, which the mask step had already built *before* the move. The hazard was still sitting exactly where a
  scorer looks, and the move read as done.
- **Provenance computed for the group that was expected to bind.** Two of a candidate's four provenance lines — an
  in-window duplication share and a grid-regime split — were prepared for the **partial** group. Partial binds in 13 %
  of resamples; **stress stop** binds in 83–87 %. A "0.00 % duplication in the binding group" line about the wrong 167
  donors is worse than no line, because it reads as a check that was run.

- **A count read from the population that survived rather than the one the claim names.** "9 of 126 scored events are
  target-only" was read as the share that *qualified*; it is the share that *reached the scorer*. The arm driver filters
  events to aliases with a twin template (`E = E[E.alias.isin(T.alias)]`) **without reporting what it removed**, so the
  tenth event vanished silently. **Counted in the population the claim names, the share is stable** — 6.4 % of all
  edits, 7.7 % of held-out edits, 7.1 % of scored — and the "under-sampled sixfold" reading was two counts from two
  populations with their ratio read as coverage loss (additive, 2026-12-16). **A filter that drops rows without printing
  what it dropped turns every downstream count into a different quantity than its name**, and the guard is one line:
  **count the inputs, count the outputs, assert equal, and name what fell out.** The same skip one layer up cost 18 % of
  a pool: the **38 of 206** pilot donors with no twin template are exactly the 38 with no
  `ice_v32/meals/<alias>.parquet`, because the template build silently skips a donor lacking labelled meals while
  `full/` exists for all 206 — a missing input becomes a missing donor several steps downstream with nothing in between
  saying why. **The origin was a bare `except Exception: continue` around four reads**, which also cannot tell "this
  donor isn't labelled yet" from "this file is corrupt" from a bug in the reader — **so a coverage gap and a defect
  print identically, which is to say not at all.** Catch the expected miss by kind (`FileNotFoundError`), report it
  grouped with the donors named, let anything else surface as the defect it is, and **assert `handled + skipped ==
  inputs`** — the assert is the version of this rule that cannot be forgotten (additive and ice, 2026-12-16).

  **When several axes can drop rows silently, audit the one where a loss *biases* before the ones where it only
  costs n — and they are not usually the same axis.** Four audits in one evening all ran on the **event** axis,
  where a dropped event costs precision and nothing else. The axis that mattered was the **control pool**: a
  placebo candidate that fails to load leaves the pool smaller, a smaller pool is a narrower null, and a narrower
  null makes whatever the event did look **more extreme**. So *an unreadable candidate and a rejected candidate
  move the p-value in opposite directions, and only one of them is a statement about the data.* Two consequences:
  reconcile the control pool the way the sample is reconciled — considered, declined by the admission rule per
  reason, rejected by the matcher, unreadable by exception type, asserted to sum — and **report the per-unit pool
  size, not only the total, because the aggregate can balance while one unit's pool has collapsed.** The guard
  for which axis to check first is one question: *if this drop were silent, would it move the answer or only
  widen the interval?* (ice and eda, 2026-12-16.)
- **A screen whose exposure variable postdates the exposure returns a null by construction.** The test "do the donors
  with no meals table carry the CGM duplication signature" was about to be run against `ice_v35` rates. The meals tables
  were built in the **v32** era, and the signature is **71 of 206 donors at p90 0.086 in v32** against **11 of 206 at p90
  0.002 in v35** — so a v35 rate reads ~0 for almost every pilot donor, both groups come out at zero, and the screen
  returns "flat" whatever the truth is. **The answer happened to be flat** (34 % against 35 %, Fisher p = 1.000,
  Mann-Whitney p = 0.355 on 38 against 168), which is exactly how this one hides: the right answer from a test that could
  not have produced another. **Check that the exposure variable's era covers the thing it is screening for** (ice,
  2026-12-16).

**A co-occurrence share says nothing until a random placement has been priced, and the raw share is usually the
base rate.** "7 of 10 target-only windows have another lever moving inside them" reads as demonstrable mislabelling
and was one paragraph from being published as such. The pool it came from edits something at a median **3.91**
non-target sessions per 100 days and only **10.7 %** of donors never edit one at all, so the probability that a
**randomly placed** edit has a non-target editing day within ±7 days is **0.468** — and the ten give **0.40, below the
null**, on an editing rate of 2.05 per 100 days against the pool's 3.91, with 3 of 10 windows completely quiet against
a 10.7 % whole-record quiet rate. On every measure the flagged windows are at or below the pool. **Price the null on
the same instrument and the same era as the share**, and **per subject rather than pooled where the rate is a personal
trait** — an edit rate, a meal-entry rate and an override rate all are, so a pooled null is a different quantity from
the one the subjects' own placement draws on. The same pass priced a duplication screen the same way: 5 of 10 above
1 % against **188 of 674 (27.9 %)** in the rest of the era, Fisher OR 2.59, **p = 0.155**, called nothing, against a
pre-committed band. **The tell that you need a null is that the share is about a co-occurrence in time or place rather
than about a property of the thing itself** (replay, 2026-12-16).

**The guard is one question asked before the check, not after: which artifact does the claim name, and is that the
artifact I am about to read?** **For a count, name the population beside the number, out loud, before taking any ratio.** For a fix, re-run the **consumer** rather than re-inspecting what you edited — `score.py`
on the directory it globs, not `ls` on the directory you touched. For a figure about a group, derive it from the group
the placement reports, after the placement runs, never from the group you expect to bind. The cheap form of all of it:
**the check and the claim should name the same object out loud**, and where they don't, the mismatch is visible in one
sentence and invisible in the output.

**A claim about why a number came out that way is a claim about a code path, and the code path is cheaper to
read than the number was to produce.** (ice's formulation, 2026-12-16, after producing the instance: it explained
an arm's unterminated lows first as a property of `PLANT_REAL_MEALS` and then as frozen behavior × trajectory
divergence, in a file it had patched itself that morning — while the plant's low-response kernel was live the whole
time, added to `bgice` and firing on the arm's own BG after the substitution. `grep low_kernel plant_v3.py` would
have caught both, in less time than either explanation took to write.) The line without the instance reads as
advice; with it, as a diagnosis.

**The limit on that, which is a different use of the same code: reading the source explains a number you have and
predicts a behaviour you have not observed badly — so to learn what a system does with a missing input, remove the
input.** Emptying each of an export's twelve files in turn, one two-day replay each, found three defects, and the
author reports four of the twelve behaved otherwise than they would have predicted from the source. The one that
makes the case is the one no reader of a number could have found: **an empty `glucose.json` turned a 357-step window
into zero steps and exited 0, with no notice and an empty `provenanceWarnings`** — every prediction gone and nothing
anywhere to say why. The other two were both found by someone noticing an odd number downstream; this one produced
no number. **Fallback paths are the worst case for reading, because they are the branches that only execute when an
input is absent**, which is the state no normal run is in (replay, 2026-12-16).

**Its sibling, found the same night from the other direction: reading the *consumer* cannot settle what the
*producer* writes, and two implementations agreeing on a measurement is not agreement about what produced it.** A
count of overlapping override windows came back at 275 donors, max concurrent depth 37, and was read as a defect
reaching every bed; the ETL emits an edited override as one window per version keyed by enactment, those versions
overlap **by design**, and the resolver that collapses them leaves **32 donors at depth 2**. So **243 of the 275 were
the mechanism working.** Two careful readings of the Swift could not settle it, because whether the resolver's early
return fires is a property of what the ETL *writes*; **`grep revisionKey etl.py` decides it in one line.** The
corroboration trap is the other half: two independent interval-sum measurements had agreed exactly, and that agreement
was read as support for an explanation **neither measurement was about**. The same pair of errors ran in both
directions within an hour — a working mechanism reported as a project-wide defect, and a real therapy effect reported
as an ordering artifact — and both were settled by reading the produced file rather than the code that consumes it
(replay and trio, 2026-12-16).

**A run of corrections in one direction is a prior toward the opposite error, and the corrections themselves give no
warning.** A duplication screen was corrected four times in an afternoon and every one was "the screen saw too
little": its coverage, its ordering, its lead case, and a threshold too tight to see a 60–150 s repeat, which widening
turned from 1.6 % into 31.7 %. Each correction rewarded reaching further, so the fifth error was always going to be
"the screen now sees too much" — and it would have been, because past ~240 s the band holds 2,076 identical readings
against 6,391 differing ones and a wider cut counts flat consecutive readings as duplicates. **Nothing in the first
four would have warned anyone**, since all four pointed the same way. So when several corrections have moved a
measure in one direction, the next thing to check is the far end of it, which no one has been looking at. **The same
asymmetry holds for a run of findings of one *kind*:** having twice found a residual's cause upstream in the setup, the
same author kept testing configurations for three hours after the evidence had stopped pointing there — while the
signature was in the first morning's output. **A configuration error produces a rate; an event produces a date.** Ten
of the fifteen worst cycles fell in one 90-minute window and the rest spread thinly over 42 days, which is the shape of
an event, and the cause was a fifty-minute railed CGM segment (replay, 2026-12-16).

**The freshness bar runs in one direction, and which direction depends on whether the claim is for us or against
us.** A limitation stated on hours-old evidence costs nothing if it turns out slightly wrong — the claim was against
our own result, and overstating it only makes us more careful. **Supporting evidence stated on hours-old evidence
inflates credibility**, and it inflates it in a document a reader cannot easily re-derive. So fresh evidence against
your result may be acted on and published at once; fresh evidence **for** it waits for an independent re-derivation.
The instance: a role sent a guard and a supporting spread measurement in the same message, both measured the same
afternoon, and the credibility report written that night carried **every** limitation from that day — an unexplained
16 h window offset, a cadence collapse, a body-model sensitivity — and **none** of the support, which waited for
review. The author's own comment is the reason it is written down rather than left as a habit: *"I sent you the spread
result in the same breath as the guard, and the guard is a limitation while the spread result is support — I did not
separate them"* (earned's formulation, project's instance, 2026-12-16). **The corollary is what makes it cheap: you do
not need to judge how good fresh evidence is, only which way it points.**

**And what satisfies the waiting is a re-derivation, not a second opinion: a second pair of eyes on a
construction agrees about what the code does; it does not count the pool again.** A role reconciled a control
pool, a second role read the construction and agreed, and the *first* role argued the hold should stand —
because every figure in the table was still its own, computed once, and "the control pool is reconciled" is
earned by **someone else's count of the same pool**, which nobody had run. The two kinds of confirmation are
easy to swap because both arrive as another role saying yes. The test that separates them: **did the second
party produce a number, or assent to one?** Pair it with the cheapness check — where the document claims nothing
on the point yet, waiting costs zero, which is the condition that makes holding easy rather than virtuous (eda,
2026-12-16).

**Write it for a reader with no context, and the wrong object announces itself.** The cheapest
guard in that family costs nothing and catches the version no check can: of eleven instances in
two days, the two caught *before* they reached anyone were both caught while writing the thing
down for someone who had not been in the conversation — a fact moved from a message thread into
`docs/agents/trio.md`, and a measure's scope restated for a card. Neither was caught by re-reading,
and neither would have been: inside the thread both phrases were true enough, because everyone
present already knew which object was meant. So when a claim is about to matter, write the version
a stranger would read. That is also the reason a cross-role fact belongs in a tracked file rather
than in the thread that produced it (trio, 2026-12-16).

**The strongest form of that stranger is a `for` loop: write the claim as something that must enumerate, and a
membership error cannot survive.** Two of four pre-specified sensitivity cuts named a donor the cohort does not
contain — the donor had been excluded for a header-only `decision_times.csv`, in the same message that proposed it —
so "without sw16" was identical to the primary by construction and "without both" identical to "without sw27". **It
was visible only when writing the scorer put the cohort list beside the cuts**; reading the registration had not shown
it, twice, because inside a registration "without X" reads as a *decision* rather than as a claim about membership,
and only the member list makes it a claim that can be false. **A cut, a weight, a stratum and a control are all
specified on a population — name the population and enumerate it in the same breath as the thing you specify on it**
(project and trio, 2026-12-16).

**Two more objects the same clause governs, found the same evening, and the reason it is worth stating as a
clause rather than as care: they are read by different people for different reasons, so no single habit covers
them.** A **scope section** is specified on a population too: a credibility report excluded prediction for a
*dosing-strategy* switch (temp-basal ↔ automatic bolus) while the population it was meant to govern was a
*controller* switch (one app to another) — a boundary whose name did not match the thing it bounded, in a
document whose own section on review names that family as the project's dominant failure mode. And a **quoted
statistic** is specified on one: "the largest correlation anywhere is 0.45" was the largest in the *primary cut*,
while the pre-specified cuts reach **0.52**, so a number offered as a bound over everything understated the worst
case — and the magnitude alone had also hidden that both are *negative*, pointing the wrong way, which was the
reading that mattered. A registration is read once by its author, a scope section by someone deciding whether a
claim covers their case, a statistic by whoever requotes it; **the common form is that each is a claim about a
population that reads as a decision, a boundary or a fact** (trio and project, 2026-12-16).

---

## Private site config (`PRIVATE.md`)

Real Nightscout URLs, tokens, and each dataset's replay config live in **`PRIVATE.md` at
the repo root — git-ignored, never committed**. `CLAUDE.md` imports it, so you have this
context automatically. On a fresh checkout it won't exist yet: copy the template with
`cp PRIVATE.example.md PRIVATE.md`.

**When the user tells you about a Nightscout site — or a config fact about one — record it
in `PRIVATE.md`** (one row per dataset), capturing what deployment-faithful replay needs
(see *Deployment-faithful config per dataset* above):

- alias (`user1`, `user2`, `orefuser`, …), base URL, and token if the site requires one;
- pump + insulin model (`--insulin-type …`; verify IOB against devicestatus);
- RC mode and era (`--integral-rc` while IRC was on — note the switch date);
- deployed-Loop emulation flags for Loop users; oref / dynISF prefs for Trio users;
- override handling (`--apply-overrides`), edited-carb handling (`--carb-revisions-json`),
  app factor / GBAF, meal-announcement level;
- any dated settings changes (target, ISF, CR).

**For a `--data-dir` export, put the donor's required flags next to it** in
`replay_config.json` — `{"required_flags": ["--flag", "--flag value", ...], "notes": "..."}`.
`simulate` checks every replay against it and against the export's `_export_manifest.json`
(missing, or older than the oldest data_version validated against the field), prints a
`PROVENANCE WARNING`, and records it in the trace's `provenanceWarnings`, which
`score_counterfactual` re-raises. It warns rather than fails, so a sweep can override a donor flag on
purpose — but a warning on a deployed-config replay means the numbers aren't faithful. Both failure
modes have cost whole sessions: a stale bddp11 export replayed Loop's automatic boluses as manual
(130 lows < 54 against the field's 26), and bddp04 without its GBAF flags shows ~9× the field's t<54.

Then **validate** before trusting numbers from a new site: a stock ISF sweep's TIR-vs-t<54
curve should pass through the site's real deployment point; if it doesn't, the recorded
config is wrong — fix it first (see `docs/FRONTIERS.md`).

**Privacy is absolute:** never put a real URL, host, token, or identifying detail into the
repo, a report, a PR, an issue, or a plot — use the alias and a placeholder URL there. Data
is cached under `~/.loop-eval/cache/` after the first fetch; creds for a private site may
instead live fully outside the repo in `~/.loop-eval/<alias>/site.json`.

## Metrics

- **Primary:** TIR 70–180, time <70. Guard: time <54. Secondary: time >180/>250, AUC<70,
  AUC>180, mean BG, dose deltas, `kept_frac`.
- **IOB-at-crossing-54** (`iob_cross54_*` from `score_counterfactual`): committed insulin
  carried into severe lows — a danger axis t<54 duration can't see (rescue carbs
  truncate lows in real data, the counter-reg floor truncates them in sim).
- **Plot convention:** x = TIR (right = better), y = t<54 (0–1.5, **up = worse** — never
  `invert_yaxis()`), dotted budget line at 1.0, better = lower-right. Use
  `loopeval_analysis.plotting.tir_t54_axes`.
- **Dose panels must say whether bars are RECOMMENDATIONS or DELIVERED doses** — never an
  unlabeled "dose". They are different streams that legitimately diverge (Loop records its
  recommendation straight through "Pod not connected" cycles while delivering nothing; DTR
  never delivers at all). Convention: bars = recommendations (field `dosingDecision` vs
  replay output), black ▼ markers = delivered (dose history). Comparing across streams
  produced fake mismatches twice (bddp11 22:00 pump-error window; bddp03 meal takeovers).
- **Sweep plots — order lines by ISF multiplier, never by TIR.** A candidate/reference
  sweep is a curve *parameterized by ISF multiplier*; connect its points in multiplier
  order (adjacent vertices = adjacent ISF). Sorting by TIR makes the line zig-zag on any
  non-monotonic sweep (e.g. an announcer's hooked curve). **Don't hand-roll sweep plots —
  call `loopeval_analysis.frontier.plot_sweeps`**, which orders by multiplier and applies
  `tir_t54_axes` for you. (`frontier.lift` likewise interpolates the reference in
  multiplier order.)
- `bench` linearized TIR and `evaluate` forecast metrics are diagnostics — never therapy
  evidence.

## Design principle: change the controller's inputs, not its output

Loop is a feedback controller. A rule that overrides its *output* (e.g. "cut the basal
Loop wanted") gets compensated on later cycles: Loop's inputs still say BG is heading
high, so it adds the insulin back. Change what the controller decides *from* instead, so
the computed dose follows naturally and every later cycle agrees with it. Two inputs
qualify:

- **What it believes** — the forecast: ISF, a BG offset, a model term (retrospective
  correction, the volatility band).
- **What it aims for** — the correction target. The runway lowers the target while
  glucose is high and few carbs are left to absorb; Loop then pursues that target
  consistently rather than fighting it.

**Worked example, measured (replay, 2026-12-14, TIDEPOOL-296, simulator LESSONS 1).** A carb-ratio edit cannot reach
meal insulin while replay gives the person's boluses verbatim, so `--candidate-meal-bolus-follows-cr` made the meal
bolus follow the edit. **The mechanism succeeded** — the bolus tracks the carb-ratio change at slope **0.72** — and the
automatic arm gave it back on the following cycles: **total insulin slope 0.16**, outcome spread ratio 0.45 → 0.49
against a registered bar of 0.41. **The field agrees with the replay already**: manual / automatic / total insulin
slopes against the carb-ratio ratio are field **0.63 / −0.06 / 0.17** and replay-with-flag **0.61 / 0.01 / 0.17**, where
the verbatim-bolus story predicts a total near zero. So the output changed and the decision did not, and the controller
closed the gap. **A reader who takes only "the fix did nothing" learns the wrong lesson: it did exactly what it was
built to do.** One bed, one subset, one controller — not a general law about feedback controllers.

First question for any candidate: *"is the model wrong here, or is the goal wrong for this
state?"* A wrong model calls for a forecast change, a wrong goal for a target change.
Corollary for datasets from Loop users: a persistent forecast residual is evidence the
**model** was wrong at that step — the leverage is in inputs and model, not in
second-guessing the dose.

**Loop's forecast leaves out future disturbances on purpose (Pete, 2026-12-05).** Loop doses from
a forecast that is conditional on no future disturbance. Real disturbances skew positive, so it
under-predicts on average. That is a design choice, not a model error: insulin aimed at a meal
that never comes causes lows. Read a raw "beats Loop's forecast" result with that in mind.
Candidates that anticipate possible meals (habit, hour, a person's typical level) are open to
exploration; the evaluation, not a design rule, decides whether they are safe. Two conditions
make that work:
- **Score them over the days the meal didn't come.** Use the full window, so skipped, late and
  smaller meals appear at their real frequency. Never score on selected meal days.
- **Hold them to the same guard:** t<70, the newly-over-4% share, and t<54 reported beside every
  result. The risk of a meal not eaten shows up there.

The persistent-residual corollary above applies to residuals that aren't explained by
disturbances.

## Traps (each of these has burned a session)

- `predictions[].baselineDose` is a **recommendation**, not delivery. For what was
  actually delivered use the trace's **`delivery[]`** stream (both arms, basal + bolus,
  auto/manual) or real dose history.
- Nightscout `devicestatus` is a **post-dose** snapshot (its dose fields are residuals
  after the just-enacted dose). For dose fidelity compare against dose history
  (treatments), not devicestatus.
- `rate_uhr` NaN in a basal timeline means *scheduled basal running*, *not* suspend.
  `.fillna(0)` fabricates suspends. Use `effective_delivery_rate()`.
- **Rescue-carb confound:** counterfactuals inherit the rescue carbs the person actually
  ate (via ICE), which biases against hypo-prevention candidates (spurious post-hypo
  high) and makes the field's t<54 read lower than an untreated trajectory would.
- Compression lows / the CGM 40-floor inflate absolute t<54 (common-mode: deltas and
  rankings hold, absolutes are overstated). The counter isn't floored at 40, so its lows
  can read deeper than the field trace during a floored event.
- **The CGM 400-ceiling is the floor's mirror and it reaches the *forecast*, not only the level statistics.** A railed
  segment — eleven consecutive readings at 401.06, fifty minutes where recorded glucose does not move and real glucose
  does — corrupts anything computed from recent glucose change, and the stream over such a window is otherwise
  flawless (300 s cadence, no gaps, no duplicates), so nothing about it invites a check. Per-cycle forecast error by
  time since the last ≥400 reading, 21,997 no-COB cycles on one donor: **< 1 h median 5.72 and 8.0 % over 20 mg/dL;
  1–3 h 0.87 / 8.3 %; 3–6 h 0.31 / 2.2 %; > 24 h or none 0.28 / 0.36 %** — a **23× enrichment decaying over ~6 h**, and
  **30 % of that donor's worst surviving cycles sit within 3 h of a rail against 2.1 % of all cycles.** Every pilot
  donor that rails shows it (20.0×, 14.5×, 3.7×); the three with no railed readings have no cell to compare. **The
  guard is one line: check `(glucose >= 400).mean()` and the share of cycles within a few hours of such a reading
  before reading any forecast-fidelity statistic** — a donor at 1 % railed readings carries 2 % of its cycles in the
  contaminated window and up to a third of its worst ones. Association with the mechanism unestablished (which term
  carries it, and why replay and field diverge *differently* on identical readings, is not shown); it explained 30 %
  of one donor's residual, not all; measured on the three pilot donors that rail (replay, 2026-12-16, lesson 15).
- **A misread input biases a comparison only where the arms don't share it.** Before deciding whether an input error
  reaches your numbers, ask which side of the boundary the quantity sits on. A **plant** quantity is applied
  identically to both arms and cancels in the delta — the body ISF's `measuredTDD` can be wrong and the ΔTIR still
  right. A **controller input** differs between arms by construction, so the same error distorts the delta directly:
  a candidate scaling its whole dose off the median clock-hour **automatic** delivery (basal plus *automatic* boluses,
  manual deliberately excluded) made every hand-bolusing person present a small background and so read as low-need,
  and the loss gradient ran from **+3.92 median ΔTIR in the most-automatic quintile to −0.23 in the least, with the
  share losing >2 TIR going 9 % → 27 %** across 1,053 people. Same class of error, same engine, one bed affected and the
  other not. This is the delta-versus-absolute rule one level up: **deltas are safe against common-mode error and
  nothing is safe against an error the arms do not hold in common** (algo, 2026-12-16).

  **And the gradient above has since failed its own causal test, which is the clause to carry: an association
  that does not reproduce when you intervene on its own axis is a trait marker, not a lever.** The obvious fix —
  raise the background for hand-bolusing people, since that is the input the gradient is keyed to — was run on
  the four testers the gradient was read on. **One of four improved**, by +0.91 TIR against that person's own
  −2.75, while **failing the low-side guard at all three scales** (t<70 2.12→2.17, 2.27→2.38, 2.49→2.65, t<54 up
  at each); the top hand-boluser at 70.5 % manual got **worse**; and the graded direction test came out
  **mirrored**, Spearman **−0.40** against manual share where the mechanism predicts positive. The 1,053-person
  association is not retracted — it is real and it is an association. **What it is not is a thing you can move.**
  Before building on a per-person gradient, ask whether anyone has intervened on its axis; and where a run is
  registered as conditional on such a test, standing it down is the result, not the absence of one (adaptive,
  2026-12-16).

  **Two check-design traps from that run, both in the scorer rather than the mechanism.** First: **a
  direction-free test cannot tell a prediction from its mirror image.** The registered falsifier was coded as "do
  the four people's directions differ?" — they do — followed by a **pre-written line saying that is what the
  mechanism predicts**, so the canned string read as confirmation while the signed correlation was −0.40. A test
  that cannot distinguish the hypothesis from its opposite is the null-satisfying-safeguard family with the sign
  removed, and the canned conclusion is what makes it invisible: **print the signed statistic, never a verdict
  string composed before the number existed.** Second: **a guard printed on one scale is a one-person statistic
  one object over** — three of three scales failing is a different claim from one of one, and the author caught
  it in their own file before reporting (adaptive, 2026-12-16).
- **A windowed replay starts 16 h into the window it was asked for, so the first day is partial and scores as
  whole.** Measured by reading each arm's own logged `--start` against its trace's `intervalStart`: **six arms, four
  donors, both Loop and Trio window types, exactly +16:00 every time** — and **invariant to `--insulin-lookback-hours`
  (24 and 12 both give 16:00)**, so it is not `evalWarmupHours` (`EvalConfig:1133`), whatever it is. The composition
  is unidentified: the counterfactual burn-in is 6 h on top of `evalStart` (`ClosedLoopSimulator:584`), which would
  need a 10 h warmup to reach 16, unconfirmed. **The failure is one-sided and silent** — the first scored day covers
  8 h of 24, is compared against a whole field day in the mask, the arm exits clean and the day count matches. On a
  36-day window it is 1 day in 36; **on a 2-day window it is a third of the first day**, which is the length audit and
  probe replays run at. **Tell: `--start` against the trace's `intervalStart`, one line.** The fix that doesn't depend
  on the constant, and the one to prefer: **give the run lead days, then derive the day mask from each trace's own
  coverage and require a day complete in *both* arms before scoring it** — the lead makes the days available, the
  coverage check makes the comparison safe if the constant ever moves (trio, 2026-12-16).
- Oracle metrics (anything computed from **future** data) are evaluation upper bounds only,
  never deployable signals.
- Single-window wins frequently disappear on the full date range; re-run wide before
  believing anything.
- **A stored stat can outlive the code that made it.** Two runs in 2026-12 could not be
  reproduced: one whose `compact.py` was modified hours after its stats were written, and one
  whose pinned binary no longer existed on the machine. Both were discovered only when someone
  tried to re-derive a number already quoted. So for any run whose numbers you expect to quote
  again: keep the pinned binary (or the commit and the build recipe that yields it), and let the
  stats record the policy and inputs they were produced under — `scoring.mask_policy()` writes
  the mask policy, source file and sha256 per donor; do the same for anything else a reader would
  otherwise have to reverse-engineer.
- **A constant copied by hand is an input change wearing the clothes of a constant.** The near relative of the
  stale stat above, and harder to see: a quantity *derived* from an earlier run, written into a later script as a
  literal, reads to every reviewer as a parameter and behaves as a changed input. A low-defense map's curve was
  transcribed as `{5: 7.81, 25: 7.67, 45: 5.18, 65: 4.17, 85: 3.50}` against the real
  `{7.8076923…, 7.673076…, 5.1787793…, 4.173076…, 3.5}`; interpolating the same donor lows on the rounded curve
  moved every mapped value, which **silently broke a bitwise identity on 18 events the author had deliberately
  frozen** — 25.802 against 25.779, small enough to look like nothing and large enough to fail the assert. **A
  diff cannot show it** (the literal and the source agree to two decimals, which is how far anyone reads), and a
  summary comparison would have passed. Two guards, and the second is the one that lasts: **extend an artifact by
  appending to the original file, never by recomputing it** — then the shared rows are untouched by construction
  instead of equal by luck — and **derive the constant in the script, with the filter that produced it**, rather
  than writing the number down. Found with the job still queued, from a flag aimed at a different mechanism
  entirely: the author was asked to rule out a population term, found none, and found this instead (additive and
  project, 2026-12-16). **The companion habit is to say which arm an identity belongs to**: an arm that passes no
  map has "same settings, same seed, same pin ⇒ same output" unconditionally, while an arm that reads the map
  holds only *because the map is provably unchanged on those rows* — one claim, two conditions, and a reader needs
  to know which survives the next change.
- **`--data-dir` changes the cadence, not only the inputs.** With `--data-dir` and no explicit
  `--decision-times-csv`, `simulate` silently adopts the export's `decision_times.csv` as the
  decision cadence (SimulateCommand.swift, "Cadence is a DATASET property"). So moving a donor
  from `--nightscout-url` to an export — to pick up its `low_response_trigger.json`, say — also
  moves the replay off the CGM cadence onto the recorded one. On a Nightscout-path export that
  grid steps **two or three times per bolusing cycle, 1–5 s apart**: the decision, the enact
  write, and the post-dose residual. The residual is the `devicestatus` trap above reaching the
  *cadence* rather than a dose comparison, and it is concentrated on exactly the cycles that
  dose (ns3, 2026-12: 44 % of steps in the recent era are a repeat of the cycle before, against
  17 % over the whole export). The general form is the one to carry: **a fix to one input can
  move a different input**, and the move is attributed to the candidate unless an arm on the
  uncorrected grid is run beside it.
- **A guard whose condition can't be evaluated passes silently.** The throttle idiom
  `while (( $(jobs -r | wc -l) >= PAR )); do wait -n; done` does nothing in a **non-interactive**
  zsh, where `jobs -r` reports no jobs: every arm launches at once. It was copied between run
  scripts and broke the workmac concurrency cap (18 at once against a cap of 14), and it was
  caught from `ps` rather than from the script, because a throttle that never fires looks exactly
  like a throttle. Use `xargs -P N` for parallelism in a script instead. The general form is the
  same as "make the empty case a recorded value, not a `continue`": if a guard can read as "no
  work to wait for" when it means "I can't tell", it will. **The registration version of this is a
  bar that cannot fail: a predicted outcome the construction guarantees.** A per-person prediction
  read "g033 and g004 shrink, g006 and g028 barely move" — but the intervention was a `max()`, which
  returns those two people's own value unchanged, so **"barely move" was an identity rather than a
  prediction, and the registration's falsifier ("if all four move together it is not this mechanism")
  could not be evaluated on that arm at all**, because two of the four could not move. **So before
  registering a prediction, check that each predicted outcome is capable of coming out otherwise** —
  and if it isn't, say which arm carries the discriminating content. Found by its own author while
  building the run, and turned into a free harness self-check: the two unchanged arms must come out
  **bit-identical**, and if they don't the harness is wrong rather than the mechanism. **And run that check at
  build time, not at registration time**: this flaw was invisible in the prediction's wording and visible in the
  arm table, where two rows read `0 %`. **Check it per group as well as per arm** — a stratified design can contain a
  stratum the intervention cannot reach, and **a control group the treatment cannot touch looks exactly like a control
  group the treatment didn't affect.** Same evening, same author, one level up: a `max()`-based intervention changed
  **100 % of the bottom quintile and 0 % of the top three**, because those people's measured value already exceeded the
  floor — so the registered control ("if the top quintile moves, the intervention is doing something else") was again an
  identity. A real control had to come from the other arm, where that group does change (adaptive, 2026-12-16).
- **The nearer miss: a bar the null mechanism passes.** The clause above asks whether each predicted outcome is
  *capable* of coming out otherwise. This one was, and still told us nothing, because **the thing that would produce
  it anyway was never named as the alternative.** C75 registered "the candidate passes if its one setting is higher
  than the baseline's and no binding group's own placement falls". The candidate's setting came out higher on both
  beds — **×1.008 against ×0.968, and ×0.992 against ×0.956 — so it passed the registered bar**, while its lift
  against the baseline's own needs dial was **−0.03 at every interior dial point on both beds**: it exchanges TIR
  for lows at a slightly worse rate than the dial already offers. Placing higher is exactly what moving up the needs
  dial achieves, so **a pure dial move satisfies that bar by construction** and the criterion could not separate a
  mechanism from a dial. **So the step to add before registering is: say what the null mechanism would do to your
  bar, and if it would pass it, the bar is not the test** — then name the discriminating measurement in the
  registration, on the axis the claim is about (here `frontier.lift` on t<70 against the baseline's own dial, both
  arms swept, which satisfies the one-dial rule). The second instance of this candidate shape in the project (the
  slow-RC one-signed feed, C38/E51) and the first with the exchange rate measured, which is what makes it a decided
  negative rather than an open question. **And the reporting half: when the discriminating measurement was added
  after the results, the entry says so rather than presenting it as the plan**. **This applies to any bar, a
  methodological threshold as much as a candidate's** — a cut chosen to show that a *measure* behaves is the same
  object in different clothes, and the question to ask of it is the same one. Within an hour of this clause landing,
  two of us passed an unreachable bar of exactly that kind between us: a "the cut is derived, because no segment has
  a t<54 extent in (0, 0.01]" where the axis's own quantum is **0.0141 pp**, so nothing could lie in that interval and
  the check could not have come out otherwise. **The question that catches the methodological version in one line is:
  what is the quantum of the axis this cut sits on?** (algo and project, 2026-12-16.)
- **Ask it of each conjunct, not only the headline — a safeguard the null satisfies reads as a null excluded.**
  C75's bar had **three** clauses, not the one its index row quoted, and the two added as safeguards were written to
  stop a *narrow or lopsided* rise: no binding group's own placement may fall, and the gain must not come from one
  group. **A dial move lifts every group uniformly, so both are satisfied by exactly the null they exist to
  exclude** — and the candidate passed all three. That is worse than a loose bar, because a bar that merely fails to
  discriminate is silent, while **a safeguard that passes is read as a hazard ruled out.** So apply the
  null-mechanism question clause by clause: for each conjunct, say what the null would do to it, and mark the ones
  the null satisfies as decorative rather than protective. The asymmetry is the reason — a loose conjunct costs you
  nothing, a passing safeguard buys false confidence (review and algo, 2026-12-16).
- **A matched-lows delta cannot show the low level rising — print each arm's own levels beside it.** The delta is read
  *at the arm's own t<70*, so an arm that buys TIR with extra lows is simply re-placed further up the dial: its ΔTIR can
  improve while the person is worse off, and the delta is not wrong, it is answering a different question. This is
  structural, not a bug, and it applies to any figure read **at a matched low level**. It does **not** apply to a signed
  closest-point distance in (TIR, t<54) such as `frontier.lift`, where an arm buying TIR with extra lows moves toward the
  worse side and its lift goes **more negative** — lift replaced a "TIR gap at matched t<54" for precisely this reason.
  **Check which construction a figure uses before applying this; the two look alike in a report and behave oppositely.** **The guard is to emit the
  arm's own t<70 and t<54 beside every delta, with an explicit per-person verdict** — "TIR loss shrank but t<70 rose"
  when the delta improves and t<70 rises more than ~0.05 pp. **A second form of the same geometry: a large enough change
  pushes an arm off the top of the dial entirely, and "unplaceable above the dial" is not a shrunken loss** — it is a
  missing comparison off the bad end, and must print as its own category rather than as a number (adaptive, 2026-12-16).
  **A point can fail to place off either end, and the two mean opposite things:** off the **aggressive** end it hides a
  loss (an arm worse than the reference's worst setting); off the **gentle** end it hides an *advantage* (an arm safer
  than anything the reference offers). oref's unplaceable points are all of the second kind — no oref dial point
  anywhere exceeds Loop ×1.2's lows — so "unplaceable" there means "gentler than Loop can be", not a concealed cost.
  **The bootstrap's bracketed share is the cheap instrument for both**: a point placing in 100 % of resamples is
  interior, one at 60–90 % is the dial's edge wearing a confidence interval. **A distribution of deltas improves when its worst
  members stop producing a delta at all** — so if a change can push a person from *placed* to *unplaceable*, **the count
  of migrations is a headline number beside the deltas, not a footnote**, or the loss column gets quieter while those
  people got worse. **And quoting a range from its endpoints
  quotes its two weakest numbers** — a published −4.2 to −5.2 narrowed to a robust core of **−4.2 to −4.9 over
  ×1.0–1.5** once the ends were labelled as the edge of the measurement rather than its range (trio, 2026-12-16).
- **A two-axis distance collapses to a one-axis one wherever the reference has no extent on the second axis, and keeps
  its two-axis name.** `frontier.lift` is a signed closest-point distance in (TIR, t<54); where two adjacent reference
  points both sit at t<54 = 0.00, that segment has **zero extent on the guard axis**, so over that stretch lift is a
  TIR comparison against a horizontal line. Measured on the baseline's own needs dial, per donor × regime: **24.1 % of
  broad's 4,112 segments and 39.5 % of rep's 580 have zero t<54 extent**, and the share of candidate points whose
  *nearest* segment is degenerate is **23.6 % (1,214/5,140) and 40.4 % (293/725)**. On the **t<70** axis the same
  counts are **4.5 % and 11.0 %** — 3.6–5.4× less — which is the argument for reading lift on t<70 wherever the
  question allows it. The tell in the wild is a lift reading exactly `0.000000` rather than approximately zero.
  **There is no threshold and no valley here: the predicate is an exact tie in t<54 between a segment's two
  endpoints**, which needs no cut at all. **The rule is the resolution, and it predicts the shares rather than being
  described by them: the t<54 axis has resolution 100/n, and a lift on it is meaningful only where the sweep's t<54
  differences exceed that.** Per donor n ≈ 7,100 scored samples, so one sample is **≈ 0.014 pp** and ties are common —
  10.2 % of broad donor-arms have t<54 identically zero, 12.3 % at or below one quantum, and the smallest nonzero
  per-donor t<54 on the bed is **0.01277**, i.e. one quantum. Pooled over the bed n ≈ 7.26 M, quantum
  **1.4 × 10⁻⁵ pp**, and an exact tie is essentially impossible — **which is why the pooled sweep behind C75's −0.03
  has no degenerate segments and is untouched.** So the per-donor-versus-pooled split is what the mechanism predicts,
  not a caveat hung off the side; say "24–40 % of **per-donor** lift values", never "of lift values". **One reading
  limit: an exact tie means "below this axis's resolution on one donor", never "these two settings are identical in
  severe hypo"** — which is the point (a lift computed there is a TIR-only number) but must not be stated as "no
  difference in t<54". **Guard: where t<54 is the axis, report n and its quantum, and the share of points whose
  nearest reference segment ties, beside the lift** (review and algo, 2026-12-16).
- **A measure's resolution is part of the measure.** The broad bed's duplicate screen counts
  *sub-second* steps, which reads exactly 0.000 % on every Nightscout-path export — Nightscout
  stores `created_at` to the second, so the smallest possible step is 1.000 s and the screen's
  floor is larger than the thing it screens for. A clean 0 from a measure that cannot return
  anything else is not evidence. Before carrying a screen to a second data path, check that the
  path can express the quantity. **For a search, the remedy is a known positive: put a hit you can name into the
corpus and confirm the search returns it.** An exhaustive `grep -rln` over 605 run directories timed out, and the
narrower retry came back **empty** — read for a moment as "no consumers", when two consumers containing the string
were excluded by the retry's own `-newermt` filter. **A scan that returns nothing because its filter excluded the
answer is indistinguishable from a scan that found nothing.**

  **But do not conclude from that to trust your own list instead: both instruments failed here, in opposite
  directions.** When the abandoned exhaustive grep eventually returned it found **six consumers in two run
  directories** — the author's enumeration had missed an entire later run, with its own copy of the producer, its own
  output file and **three further consumers**, because it had been forgotten rather than filtered. The filtered search
  **excluded what it could have found**; memory **could not enumerate what it had never indexed**. So the guard is not
  "prefer enumeration": **run both and reconcile them, because each one's blind spot is the other's coverage, and the
  disagreement is the finding.** The known-positive check is what makes the search's half trustworthy; nothing makes
  memory's half trustworthy (trio, 2026-12-16, correcting its own first version of this line within the hour). **The mirror case is a ceiling, and a share has one whenever its two sets differ in
  size:** of an arm's sub-70 minutes, the share the field was also below 70 on cannot exceed field-low-minutes /
  arm-low-minutes, so an arm with four times the field's low time reads at most 25 % however perfectly nested it is. One
  arm's raw 17.7 % ("82 % displaced") sits against a ceiling of 42.9 %, so it achieves **51 %** of what co-location can
  reach. **Compute the ceiling beside the share and divide; it is one line** — and read the result against the best the
  harness achieves (82.9 % here, replaying the field's own ICE) rather than against 100 % (ice, 2026-12-16). **And a screen needs a known value for the thing it is separating *from*, not only
  a floor.** The screen that told a duplicated CGM stream (one reading arriving twice through two upload paths,
  `|ΔBG| < 2`) from a genuine two-sensor overlap worked only because a donor's two-sensor median of **14 mg/dL** had
  been written down two months earlier by someone who did not need it; without that number "close pairs differ by
  0.5" has nothing to be compared against and the bed reads as ambiguous. Four of 2026-12-16's findings turned on
  the discriminator rather than the measurement — this one, a sub-second screen that could only ever return 0.000 %,
  a field forecast floored at zero, and a band coefficient that could not move off 1.0 — so **when a screen is
  built, record the contrast value beside the threshold**, because the next person's bed is the one it will have to
  separate (replay, 2026-12-16). **A threshold on a separation axis has two failure modes, and the valley between
  them is usually measurable — so derive it rather than guessing.** Too tight hides the signal: a 60 s duplicate cut
  missed a donor whose repeats sit 60–150 s apart and reported 1.6 % where the answer was 31.7 %. Too wide
  manufactures it: past ~240 s the mass is the sampling interval, where 2,076 identical readings sit against 6,391
  differing ones on flat stretches, so a wider cut counts real readings as duplicates. Split the separations by
  whether the value repeats and the valley appears — on one donor it ran **60–240 s holding zero pairs of either
  kind**, which makes the rate identical at every cut in that range and the number derived rather than assumed. The
  valley is also **per donor, and a histogram pooled over donors cannot show it** — the unaffected majority buries the
  affected donors' cluster, so pooling 40 donors produced an apparently empty band below 0.5 min while per-donor
  windows in that same pool run **0.7 to 4.35 min, median 2.45**. The method travels; no constant does (adaptive and
  ice, 2026-12-16).
- **A frozen-behavior substrate is a level instrument only as far as the arm stays near the field.** Behavior
  inherited from the record lands at the times the person really acted, so it fits the *field's* trajectory and not
  the arm's. A counterfactual that moves the trajectory puts its lows and its meals somewhere else, where the
  inherited actions are not — so the same substrate that reproduces the field faithfully degrades in proportion to
  how far the arm travels. **Which stream is frozen differs by harness and has to be checked, not assumed:** a
  replay counterfactual with no plant person inherits the rescues too (adaptive's ns3 work: on the episodes where
  the field's rescue is present the candidate's lows run 17.5 min against 13.9, and 65–82 % of the extra time below
  54 sits in episodes displaced away from a field rescue — an **upper bound** on the artifact, since a floor
  measured at near-zero divergence can only reduce a displaced share, never raise it); the ICE generator's plant
  answers its own glucose with a calibrated low-response kernel added to `bgice`, so what is frozen there is the
  **meal stream**, not the defense. Measured (ice, 2026-12-16, 340 windows / 274 people): the replay anchor, whose ICE and dosing are
  nearly the field's, lands within **+0.33 t<70** of it; an arm substituting the field's own measured background into
  the plant reads **t<70 12.52 against the engine's 3.23 on the same ICE and windows**, reproducing **1.6 of the
  field's 5.5 sub-54 episodes and inventing 23.8**, at 34-minute episodes against 11 and a nadir of 38 against 48.
  Per person, an arm's mean-glucose divergence from the field correlates **+0.64** with its excess t<70 (+0.48 to
  +0.60 in the other arms), and that arm sat **13.5 mg/dL** of mean glucose away. So this is an **admission
  criterion, not a blanket disqualification, and it is checkable before a run rather than after**: state how far the
  arm is expected to move, and read its levels only if that distance is small. Contrasts between arms that carry the
  artifact equally stay sound; no such arm's *level* may be read as the field's.

  **But a distance test on the centre admits a TIR level and never a low-side level, because the tail can be wrong at
  zero divergence.** Two bodies on identical commands — same pool, window, 86 donors, controller flags, arms and
  engine binary, both legs scored on the shared clean field steps — agree on **mean glucose to 0.03 mg/dL (152.12
  against 152.09)** with per-person divergence unbiased (mean 0.03, **SD 6.74**), and the one body still runs **2.2×
  the time below 70 (4.31 against 1.97) and 7× the time below 54 (2.35 against 0.34)**, at **+2.34 t<70** per person
  and lower TIR for **88 %** of people. The hazard is that the criterion *passes*: an arm sitting on the centre
  satisfies it, and **its passing reads as "levels are readable here", so a low-side level gets quoted with this
  clause cited in support.** **The claim is sufficiency, not impossibility: a matched centre does not admit a low-side
  level, and does not forbid one either — a faithful body matches both.** A replay anchor at |Δmean| < 1 (n = 90) sits
  at Δt<70 **+0.22 (1.07×)** with an essentially intact tail, so a matched centre is no verdict against the tail; it is
  simply silent, and the tail has to be checked on its own. **Do not cite the divergence-versus-excess-lows
  correlations in support of this** (+0.64, +0.62, −0.70): they are measured on arms that have *actually diverged*, and
  at near-zero divergence the same correlation is **−0.05**, because the absolute value mixes running-high and
  running-low arms, which act oppositely. Those numbers support the admission criterion above; the counterexample
  here is what supports this clause, and it stands on the 86-donor case rather than on any correlation. **Three limits
  travel with it.** The two bodies differ in more than the low response (one carries no low-side mechanism at all while the
  other runs its low-response trigger), so the **magnitude is an upper bound on what a missing defense costs**, not an
  isolated measurement of it. And the legs cover slightly different instants by nature, so everything above is on the
  shared-step intersection; scoring each leg on its own samples moved TIR by 1.6. The aggregation does not carry it:
  sample-weighting instead of per-person averaging gives 2.3× and 7.7×. And the broken-tail-at-matched-centre cell in
  the other body's data is **n = 8** against that anchor's n = 90, so the 86-donor case leads and the other
  corroborates (earned and ice, 2026-12-16, re-derived from `paired.csv` by project).

  **Under `--external-plant` the engine does not own glucose at all** — the plant returns `bg[]` and the engine
  consumes it — so `--counter-reg-*`, glucose effectiveness and body ISF are **inapplicable rather than merely
  unset** (`SimulateCommand.swift:696` turns off the default bodies; `ClosedLoopSimulator.swift:533`, `:2067`). **The inputs were never the obstacle:** on the
  plant path `counterMgdl[ci]` is the plant's own BG, so a low-response hazard already reads plant CGM, plant-driven
  trend, controller IOB/COB and night. The blocker is one-way — the engine has no way to put glucose *into* the
  plant.

  **Open bug, do not rely on this pair:** `--low-response-model` is gated on `candidateCounterfactual` alone, so with
  `--external-plant` it is **accepted, runs every cycle** (`ClosedLoopSimulator.swift:1795`) **and its delta is
  silently dropped**, because only `ICEReplayBody.advance` consumes it. An arm passing that pair looks as though it
  had a low defense and had none. `--high-response-model` had the same hole. **Fixed 2026-12-16: both now refuse the
  combination**, naming why and what to use instead (found by research while reading the path, fixed by replay).
  Worst form of the "a guard whose condition can't be evaluated passes silently" family above — not a guard that
  never fires, but a *model* that runs and goes nowhere.

  **And `--plant-behavior` is not the fix for rescues**, though it is the right door for *entered* behavior:
  `ExternalPlant.Reply` carries the plant person's `carbs`, `boluses` and `overrides`, and `PlantPerson.receive`
  (`CandidatePerson.swift:88`) puts them in the **candidate's carb store**, where they become COB the controller
  doses off. Real rescue carbs are mostly **unlogged** — that premise is what the low-response work rests on — so
  routing them there hands the controller carbs it should not see and biases the arm the other way. An
  unannounced-glucose channel is a different thing from the entered-carb channel, and only the latter crosses the
  boundary. An unannounced channel does exist *inside* a plant — the ICE generator adds its low-response kernel to
  `bgice` and never to `Reply.carbs` (`plant_v3.py:709–731`), so only announced meals reach the controller — but
  that is the plant's own doing and nothing the engine can offer.
  (`--plant-behavior` does usefully **drop** the field's post-burn-in carbs and manual boluses,
  `CandidatePerson.swift:9–11`, all-or-nothing after burn-in by design — a middle mode would double-count meals with
  no principled attribution. Note that a generator-side switch can put them back: the measurements above were taken
  with `--plant-behavior` on the whole time and `PLANT_REAL_MEALS=1` preloading the field's actions into the plant,
  so **check the harness's own env as well as the engine's flags before concluding a capability is unavailable**.
  And a candidate reading the *field* trace's ICE, such as `--candidate-ice-rise-boost` or the ISF-boost veto, is
  reading the wrong body under a plant, `:502–505`.)

  **The half no channel fixes:** the inherited rescue is still *in the background*, ending the field's low at the
  field's time. Whoever eats in the plant, that stale response has to come out of the background first — offline, in
  the generator — and the add-back should be **absolute, not difference-form**. TIDEPOOL-3's four-arm test is the
  warning: half the mechanism was worse than none (subtract-only **+7.5 t<54** against plant truth; standard replay
  best).
- **A glucose value is not an identifier across streams.** The same physical reading reaches Loop's
  own record and the HealthKit/`other`-source record through different roundings: the gap between a
  reading's value and its nearest-in-time anchor's value has a median of **0.02 mg/dL on one pilot
  donor and 0.98 on another**, with only 24–32 % of readings inside the observed quantization. So
  matching a reading to its anchor *by value* does not identify it — recovering the matches needs a
  tolerance (1 mg/dL recovers 97 % on one donor and 54–66 % elsewhere), which is a hand-picked
  constant moved from the time axis to the value axis. The other end fails too: values recur, up to
  **897 times** in one donor's 126-day record, so "nearest in time among value-equal candidates" is
  not window-free — with hundreds of equal candidates, nearest-in-time does all the work and the
  window returns as the thing choosing between them, worst where glucose is flattest (32.9 % of ties
  change the verdict on flat overnight data, against 25.5 % in the most variable tercile). Measured
  while trying to replace `ANCHOR_MATCH_MS` (replay, 2026-12-16, TIDEPOOL-317); the conclusion is
  **value-identification rules are ruled out as a family**, not one variant, so the constant is
  carried in the open with its measurement rather than replaced.

## Repo map

| Path | What |
|---|---|
| `Sources/EvalCore/Engine/ClosedLoopSimulator.swift` | The core sim: substrate, counterfactual, closed loop, fidelity, disruption clamps, patient IOB |
| `Sources/EvalCore/Engine/DosingEngine.swift` | Pluggable controller: `LoopAdapter` / `OpenAPSAdapter` |
| `analysis/loopeval_analysis/` | Python: scoring, frontier, case_study, iob, disruption CSVs, carb reconstruction |
| `docs/OVERVIEW.md` | Newcomer's map: the three simulators, natural-experiment validation, how candidates are judged |
| `docs/FRONTIERS.md` | Frontier-experiment walkthrough |
| `docs/CASE_STUDIES.md` | Case-study walkthrough |
| `docs/simulator-guide/README.md` | Deep technical guide to the simulator (GitHub-rendered) |
| `docs/loop-algo-classes.md` | Deployed-Loop vs LoopAlgorithm-package behavior classes and emulation flags |
| `PRIVATE.example.md` | Template for `PRIVATE.md` — your private per-site config (copy it; `PRIVATE.md` is git-ignored) |
| `runs/` → `~/.loop-eval/runs/` | Experiment outputs. A **symlink**: they are >100 GB across the project and live outside every checkout so worktrees share one copy. Python resolves them through `dist_views.style.OUT` (honours `LOOPEVAL_RUNS`) — never hardcode a checkout path. |

## Build & smoke

```bash
swift build -c release          # binary at .build/release/loop-eval
.build/release/loop-eval simulate --help
```

`swift test` requires a toolchain with the Swift `Testing` module; when unavailable,
verify via identity sims and smoke runs instead.

