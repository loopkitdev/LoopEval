# AGENTS.md — LoopEval project context

LoopEval evaluates **insulin-dosing algorithms** (Loop's LoopAlgorithm, oref/OpenAPS via
OpenAPSSwift) and candidate changes to them, by replaying real CGM + insulin data, to estimate
the therapy impact of a change **before it is ever tried on a person**. It is safety-critical
work: dosing errors cause hypoglycemia, which can be immediately dangerous.

**What we are optimizing: time in range 70–180 up, AND time below 70 down.** A gain on one that
costs the other is not a gain. Time below 54 is a guard, not a target: report it beside every
result and treat an unusually large rise in it as disqualifying. Time below 70 is the low-side
measure because a change in it can be predicted; changes below 54 are too rare to rank on.

**Privacy.** The data is a real person's medical record. Never commit or publish a Nightscout URL,
hostname, token or anything that could identify someone — not in the repo, a report, a plot, a PR
or an issue. Use placeholders and aliases (`user1`, `i040`); real URLs, tokens and per-dataset
config live only in `PRIVATE.md`, git-ignored (`cp PRIVATE.example.md PRIVATE.md`). No exceptions.

**Be explicit; don't coin shorthand.** Describe the thing itself — which table, which people,
which mechanism, which number — not a short name you just made up for it. A new phrase reads as
settled terminology to anyone who wasn't there and hides what it refers to. Use a short name only
when it is terminology you and the user have both been using.

## Roles

Each agent works in its own worktree. This file is what they all share; the role's own context is
an overlay that `CLAUDE.md` imports through `ROLE.md`, a git-ignored one-line file naming it.

| Role | Overlay | Job |
|---|---|---|
| frontier | `docs/agents/frontier.md` | Does a candidate change actually help? Lift, scoring, the ledger. |
| simulator | `docs/agents/simulator.md` | The replay simulator (agent `loopeval-replay`): engine, dosing adapters, CLI, analysis package, replay fidelity, and the ETL fixes divergences lead to. |
| eda | `docs/agents/eda.md` | Observational analysis of the data; the live distribution study. |
| scenarios | `docs/agents/scenarios.md` | Synthetic scenarios: hand-built cycles with no donor record behind them. Overlay still a placeholder. |
| research | `docs/agents/research.md` | Literature review: how the field builds and evaluates AID algorithms, set against our work; proposes new paths. |
| ice | `docs/agents/ice.md` | Generative models of the insulin counteraction effect: learn realistic ICE, behavior included, from the donor pool and drive the simulator with it. |
| additive | `docs/agents/additive.md` | Forward patient simulator built from named, evidenced factors (physiology, meals, exercise, illness, cycle, sensor, pump, behavior), run closed-loop through the external plant. |
| trio | `docs/agents/trio.md` | Trio (oref) under LoopEval: oref fidelity on Trio donors, and Loop vs Trio on the same people. |
| myloop | `docs/agents/myloop.md` | CamAPS FX as a source of ideas: verified evidence base, CamAPS-inspired candidates for Loop and for simulation. |
| adaptive | `docs/agents/adaptive.md` | The Loop Adaptive Algorithm: dosing with far fewer inputs and no settings to manage, judged against LoopAlgorithm. |
| review | `docs/agents/review.md` | Independent check of other roles' results before they reach the user: claims, statistics, reproducibility, faithful replay; finds what to simplify, merge or remove. |
| project | `docs/agents/project.md` | The project as a whole: keeps roles on GOALS.md, moves findings between them, owns the representative cohort and shared compute order, reports to the user. |
| — | `docs/agents/verification.md` | Faithful replay and identity checks: the standard every role checks its own work against, run independently by review. |

**Keep to your own overlay.** One file, one owner, so merging between worktrees stays
conflict-free. What turns out to matter to every role moves into *this* file as its own commit.

**A `—` in the Role column means ownerless by design, not unsettled** — two roles have read it as an
open question and held back. `verification.md` is the shared standard, kept by **project**; review runs
its checks independently rather than holding the file. A clause a role wants in it, project places.

## Publishing to `main`

Tooling, the engine and the analysis package are common property: commit them to `main` and other
worktrees pick them up on their next merge. Findings stay in the role's own files; what goes back
is the finished thing — the module, the flag, the fix.

1. `git merge main` **in your own worktree first**, so conflicts get resolved where you can run
   your own checks, never on the trunk.
2. Re-run whatever the change invalidates *before* publishing — for the engine or the dose path,
   that is the identity check in `docs/agents/verification.md`.
3. `git -C <main worktree> merge --ff-only <your-branch>`, then push.

`--ff-only` succeeds only if step 1 was done against the current `main`; if it refuses, merge again
and retry. What it does **not** catch is a branch that merged `main` an hour ago publishing its
hour-old copy of every file it did not touch — it succeeds precisely then. So before pushing:

```bash
git fetch origin && git merge origin/main      # in your own worktree
git diff origin/main HEAD --stat               # read this twice
```

Every file listed must be one you own, **and nothing may be listed that you did not deliberately
change** — a swept-in submodule pointer appears only as `LoopAlgorithm | 2 +-`.

**Who approves.** A role publishes to `main` without waiting for the user, after writing the
exact summary on its board card. Three wait for the user's review: a push or PR to an upstream
repo, a Zulip or other public post, and anything else public.

**Cross-role findings go in `docs/handoffs/`** as a tracked file. `runs/` is a gitignored symlink
out of the repo, invisible to `git status` and not shared between worktrees, so a handoff left
there can be unreadable to the role it is for. Evidence stays there, cited.

**Committed code and docs have to run on any machine.** They name no host and no home-directory
path: a script finds its inputs through an environment variable defaulting under `~/.loop-eval/`,
or relative to its own checkout. Which machines exist is `PRIVATE.md`'s business; dated records
may say where a run was done.

## Writing things down

**Answer the question in the scratchpad; publish only when asked.** The work lives there or in a
named script under `analysis/`, and published documents change only when the user asks them to —
finding something is not a reason to publish it.

**A published document carries only what says something important about its subject**, and states
the current position, never the route to it. A negative answer, a methods note, a robustness check
or an account of what was tried and rejected belongs in the lessons file and the commit message.
Method earns a place only where it changes how a number has to be read.

**A lesson about a silent failure records the one-line check that would have caught it** — which
key, which check, what the passing and failing values looked like. The recurring failure here is
a lookup, join or filter that silently matches nothing, or the wrong thing, and returns output
that looks like a good result; a cheap check that could disagree catches it, care does not.

**Lessons and handoffs from before 2026-12-25 are in `docs/archive/2026-12-25/`.** A reference to
`docs/<role>/LESSONS.md` or a dated handoff written before then means the file of that name there. Do
not read the archive by default; open one file when a card or document cites it.

## Checking your own work

Every role checks its own work against `docs/agents/verification.md` before review sees it. Each
rule below came from several real failures here; the instances are in the role lessons files.

1. **Name what each side of a comparison counts, in what units, on which clock — and name the
   population beside any number you are about to take a ratio of.** The usual failure is two
   numbers of the right type and roughly the right size that are about different things: rows
   against 5-minute buckets, calendar days against days with data, two counts from two populations
   read as a rate. Put the unit in the comparison itself, as a column name.
2. **Check that what you measured is what the claim is about.** A check can be correct and pointed
   at the wrong file; it passes, and passing makes it feel settled. Re-run the consumer, not the
   thing you edited, and compute a figure for the group that actually bound.
3. **Empty, zero and "no difference" need proof the method could have returned something else.**
   Put an answer you can name into the input and confirm it comes back: a search that found nothing
   and one whose filter excluded the answer look identical, and a screen for sub-second duplicates
   reads exactly zero on data stored to the second. Two measurements agreeing likewise supports
   only what both measure, and only if they could have disagreed.
4. **Ask whether your test would also pass if the mechanism did nothing**, or if the change were
   just a uniform settings scale; if so, it shows nothing. Measure how often the pattern occurs by
   chance on the same data, and check each predicted outcome could have come out otherwise. Print
   the signed statistic, never a conclusion written before the number existed.
5. **To find out what code writes, read its output, not the code that reads it**; one grep of the
   written file settles what two careful readings of a consumer cannot. To learn what it does with
   a missing input, remove the input and run it.
6. **Evidence against your own result can be acted on fresh; evidence for it waits for someone
   else to re-derive it.** Which way it points matters more than how good it looks. Agreeing with
   your construction is not re-deriving it: did the second party produce a number, or assent?
   And when you are the second party, **the piece of someone's argument most worth re-deriving is
   the one that lets them stop worrying** — the fact that makes a known defect harmless, not the
   result itself. It is where the care runs out, on both sides: they found it and were relieved,
   you are being told the problem is already handled.
7. **Write the claim for someone who was not in the conversation, and enumerate the population a
   cut, weight, control, scope section or quoted statistic is specified on.** In a thread "without
   donor X" reads as a decision; beside the member list it is a claim that can be false.
8. **Report the worst case, not the average**, for forecast and dose fidelity both.
9. **Differences survive an error both arms share; nothing survives an error only one arm has.** A
   mistake in the simulated body cancels between arms, but a controller input differs between arms
   by construction, so the same mistake distorts the difference.
10. **Audit first the axis where a silently dropped row biases the answer, not where it costs n.**
    A control that fails to load narrows the null and makes the event look more extreme: reconcile
    a control pool per reason as you would the sample, and report its size per unit.
11. **An association that does not reproduce when you intervene on its own axis marks a trait; it
    is not a lever.** Before building on one, ask whether anyone has moved that axis and watched.
12. **Ask what a statistic is invariant to, and what it borrows from the data it is measuring.** The
    recurring shape is **a measurement taken at a point the data itself chose**, invisible because the
    output has the right type and size: a matched-lows delta read at the arm's own time below 70 lets
    an arm buying range with lows be merely re-placed, so its delta improves while the person is worse
    off. Askable *before* the check is written, which "is this answer suspiciously clean" is not. Three
    instances and the variant that walked through both a written rule and an implementation built to
    enforce it are in `verification.md`.

## Design principle: change the controller's inputs, not its output

Loop is a feedback controller. A rule that overrides its *output* ("cut the basal Loop wanted")
gets compensated on later cycles: its inputs still say glucose is heading high, so it adds the
insulin back. Change what the controller decides *from* instead: **what it believes** (the
forecast — ISF, a glucose offset, a model term) or **what it aims for** (the correction target).
The first question for any candidate is *is the model wrong here, or the goal for this state?*

**Loop's forecast leaves out future disturbances on purpose**, so it under-predicts on
average: insulin aimed at a meal that never comes causes lows. Read a raw "beats Loop's forecast"
result with that in mind. Candidates that anticipate meals are open to explore if scored over the
whole window, so skipped, late and smaller meals appear at their real frequency, and held to the
same low-side guard.

## Metrics and conventions

- **Primary:** time in range 70–180, time below 70. Guard: time below 54. Secondary: time above
  180 and 250, AUC below 70, AUC above 180, mean glucose, dose deltas, `kept_frac`. `bench`
  linearized TIR, `evaluate` forecast metrics and anything computed from future data are
  diagnostics or upper bounds, never therapy evidence. A single-window win usually disappears
  over the full date range: re-run wide first.
- **IOB at the crossing of 54** (`iob_cross54_*`): insulin committed when a severe low begins,
  which its duration cannot show, since rescue carbs (field) and counter-regulation (sim) cut it.
- **Plots:** x = time in range, y = time below 54, **up is worse** — never `invert_yaxis()`; use
  `plotting.tir_t54_axes` and `frontier.plot_sweeps`. **Dose panels say whether bars are
  recommendations or delivered doses**: bars recommendations, black ▼ markers delivered.

## Data traps

- `predictions[].baselineDose` is a **recommendation**; `delivery[]` or real dose history is what
  was delivered. Nightscout `devicestatus` is a **post-dose** snapshot, so dose fidelity compares
  against dose history, never devicestatus.
- `rate_uhr` NaN in a basal timeline means *scheduled basal running*, not suspend, so `.fillna(0)`
  fabricates suspends: use `effective_delivery_rate()`.
- Counterfactuals inherit the rescue carbs the person really ate, biasing against hypo-prevention
  candidates and making the field's time below 54 read low.
- The CGM rails at 40 and 400 distort anything computed from recent glucose change for hours
  while looking flawless. Check `(glucose >= 400).mean()` first.
- **A flag can silently move an input you were not changing.** `--data-dir` adopts the export's
  `decision_times.csv`, changing the decision cadence too, and only warns when the donor's
  `replay_config.json` flags are missing, so such a warning means the numbers are not faithful.
  Under `--external-plant` the engine does not own glucose at all: counter-regulation, glucose
  effectiveness and body ISF do not apply, a candidate reading the field trace's ICE is reading the
  wrong body, and `--plant-behavior` puts carbs where the controller doses off them.

## Repo map

| Path | What |
|---|---|
| `Sources/EvalCore/Engine/ClosedLoopSimulator.swift` | The core sim: substrate, counterfactual, closed loop, fidelity, disruption clamps, patient IOB |
| `Sources/EvalCore/Engine/DosingEngine.swift` | Pluggable controller: `LoopAdapter` / `OpenAPSAdapter` |
| `analysis/loopeval_analysis/` | Python: scoring, frontier, case_study, iob, disruption CSVs, carb reconstruction |
| `docs/OVERVIEW.md` | Newcomer's map, and the index to the walkthroughs (`FRONTIERS.md`, `CASE_STUDIES.md`, `simulator-guide/`) and `loop-algo-classes.md` |
| `runs/` → `~/.loop-eval/runs/` | Experiment outputs. A **symlink**: >100 GB across the project, outside every checkout so worktrees share one copy. Python resolves it through `dist_views.style.OUT` (honors `LOOPEVAL_RUNS`) — never hardcode a checkout path. |

## Build & smoke

`swift build -c release` puts the binary at `.build/release/loop-eval`; smoke it with
`simulate --help`. `swift test` needs the Swift `Testing` module; without it, use identity sims.

**Run `git submodule update` after merging `main`.** A worktree that has not needs a newer
`LoopAlgorithm` than it has checked out, and **the build fails naming symbols in whichever source
file uses the new API** — `value of type 'X' has no member 'y'`, a dozen times, in one role's file.
**It reads as that role's broken code and is not.** ` M LoopAlgorithm` in `git status` is the normal
state for a role that never commits pointer changes, so the modified-submodule line is not the
signal either; the signal is that the named symbols are new. Found 2026-12-23, after a build-less
role hit it and passed it on rather than updating.
