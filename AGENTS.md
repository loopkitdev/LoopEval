# AGENTS.md — LoopEval project context

LoopEval evaluates **insulin-dosing algorithms** (Loop's LoopAlgorithm, oref/OpenAPS via OpenAPSSwift) and candidate
changes to them, by replaying real CGM and insulin data, to estimate the therapy impact of a change **before it is
ever tried on a person**. What the project is after now is in `docs/GOALS.md`.

**What we optimize: time in range 70–180 up AND time below 70 down.** A gain on one that costs the other is not a
gain. Time below 54 is a guard, not a target: report it beside every result and treat an unusually large rise as
disqualifying. Changes below 54 are too rare to rank on.

**Privacy.** The data is a real person's medical record. Never commit or publish a Nightscout URL, hostname, token or
anything that could identify someone — not in the repo, a report, a plot, a PR or an issue. Use placeholders and
aliases (`user1`, `i040`); real URLs, tokens and per-dataset config live only in `PRIVATE.md`, git-ignored
(`cp PRIVATE.example.md PRIVATE.md`). No exceptions.

**Be explicit; don't coin shorthand.** Describe the thing itself — which table, which people, which mechanism, which
number. Use a short name only when it is terminology you and the user have both been using.

## Roles

Each role works in its own worktree; `ROLE.md` (git-ignored, one line) names the overlay `CLAUDE.md` imports. One file,
one owner. Every role also reads `docs/agents/verification.md`, the shared replay standard, kept by project.

| Role | Overlay in `docs/agents/` | Job |
|---|---|---|
| project | `project.md` | The project as a whole: goals, the representative cohort, shared compute, reports to the user |
| frontier | `frontier.md` | Does a candidate change help? Scoring and the candidate ledger |
| simulator | `simulator.md` | The replay engine, dosing adapters, CLI, analysis package and replay fidelity |
| eda | `eda.md` | Observational analysis of the data |
| ice | `ice.md` | Generative models of the insulin counteraction effect (ICE), driven through the simulator |
| additive | `additive.md` | A forward patient simulator built from named, evidenced factors |
| adaptive | `adaptive.md` | Loop Adaptive: dosing with far fewer inputs and no settings to manage |
| trio | `trio.md` | Trio (oref) under LoopEval, and Loop against Trio on the same people |
| myloop | `myloop.md` | CamAPS FX as a source of ideas (parked) |
| research | `research.md` | Literature review set against our work |
| review | `review.md` | Independent check of other roles' results before they reach the user |
| scenarios | `scenarios.md` | Hand-built synthetic scenarios (placeholder) |

## Publishing to `main`

Tooling, the engine and the analysis package are common property and go to `main`. Findings stay in the role's files.

1. `git merge main` in your own worktree, then `git submodule update`. Without it a build fails naming new
   `LoopAlgorithm` symbols in some role's source file, which reads as that role's broken code and is not.
2. Re-run what the change invalidates. For the engine or the dose path that is the identity check.
3. `git fetch origin && git merge origin/main`, then read `git diff origin/main HEAD --stat`: every file listed must be
   one you deliberately changed. A swept-in submodule pointer shows only as `LoopAlgorithm | 2 +-`.
4. `git -C <main worktree> merge --ff-only <your-branch>`, then push.

A role publishes to `main` after writing the exact summary on its board card. Three things wait for the user: a push
or PR to an upstream repo, a public post, and anything else public.

**Committed code and docs run on any machine.** They name no host and no home-directory path: inputs come from an
environment variable defaulting under `~/.loop-eval/`, or relative to the checkout. `runs/` is a git-ignored symlink
to `~/.loop-eval/runs/`, so a finding for another role goes in `docs/handoffs/`, with the evidence in `runs/` cited.

## Writing things down

- **Publish only when asked.** Work lives in the scratchpad or a named script under `analysis/`.
- **A published document states the current position, not the route to it,** and carries only what matters about its
  subject. Negative results, method notes and rejected attempts go in a lessons file or the commit message.
- **A lesson about a silent failure records the one-line check that would have caught it.** The recurring failure is
  a lookup, join or filter that matches nothing, or the wrong thing, and returns output that looks like a result.
- Lessons and handoffs from before 2026-12-25 are in `docs/archive/2026-12-25/`. Open one only when something cites it.

## Checking your own work

1. **Name what each side of a comparison counts, in what units, on which clock, for which population.**
2. **Check that what you measured is what the claim is about.** Re-run the consumer, not the thing you edited.
3. **Empty, zero and "no difference" need proof the method could have returned something else.** Plant a known
   answer and confirm it comes back.
4. **Ask whether the test would also pass if the mechanism did nothing,** or were a uniform settings scale. Print the
   signed statistic, never a conclusion written before the number existed.
5. **To learn what code writes, read its output.** To learn what it does with a missing input, remove the input.
6. **Evidence against your own result can be acted on at once; evidence for it waits for someone else to re-derive
   it.** Agreeing is not re-deriving. The part most worth re-deriving is the fact that makes a known defect harmless.
7. **Write the claim for someone who was not there,** and list the population a cut, weight or statistic applies to.
8. **Report the worst case beside the average.**
9. **A paired difference cancels only an error both arms share.** A controller input differs between arms by
   construction.
10. **Audit first where a silently dropped row biases the answer,** such as a control pool, not where it costs n.
11. **An association that does not reproduce when you intervene on its axis is a trait, not a lever.**
12. **Ask what a statistic borrows from the data it measures.** A delta read at a point the arm itself chose (its own
    time below 70) lets an arm that buys range with lows look better.

## Design principle: change the controller's inputs, not its output

Loop is a feedback controller: a rule that overrides its output is compensated on later cycles. Change what it
**believes** (the forecast: ISF, a glucose offset, a model term) or what it **aims for** (the correction target).
Loop's forecast leaves out future meals on purpose, so "beats Loop's forecast" alone is not evidence; a candidate that
anticipates meals is scored over the whole window, where skipped and late meals occur at their real rate.

## Metrics and conventions

- **Primary:** time in range 70–180 and time below 70. **Guard:** time below 54, with insulin on board at the
  crossing of 54 (`iob_cross54_*`). `bench`, `evaluate` and anything computed from future data are diagnostics.
- A single-window win usually disappears over the full date range: run wide first.
- **Plots:** x = time in range, y = time below 54, up is worse (`plotting.tir_t54_axes`, never `invert_yaxis()`).
  Dose panels say whether bars are recommendations or delivered doses.

## Data traps

- `predictions[].baselineDose` is a recommendation; `delivery[]` or dose history is what was delivered. Nightscout
  `devicestatus` is a post-dose snapshot.
- `rate_uhr` NaN in a basal timeline means scheduled basal is running. Use `effective_delivery_rate()`, not `.fillna(0)`.
- Counterfactuals inherit the rescue carbs the person really ate, which biases against low-prevention candidates.
- CGM rails at 40 and 400 distort anything computed from recent glucose change. Check `(glucose >= 400).mean()`.
- `--data-dir` adopts the export's `decision_times.csv` and so changes the decision cadence. A warning that a donor's
  `replay_config.json` flags are missing means the numbers are not faithful.
- Under `--external-plant` the engine does not own glucose: counter-regulation and body ISF do not apply.

## Repo map

| Path | What |
|---|---|
| `Sources/EvalCore/Engine/ClosedLoopSimulator.swift` | The simulator: counterfactual, closed loop, fidelity, disruptions |
| `Sources/EvalCore/Engine/DosingEngine.swift` | Pluggable controller: `LoopAdapter`, `OpenAPSAdapter` |
| `analysis/loopeval_analysis/` | Python: scoring, frontier, case studies, patient simulator, ICE generator |
| `docs/OVERVIEW.md` | Newcomer's map and index to the guides |
| `docs/candidates/README.md` | The candidate ledger: every mechanism tried, with runs, numbers and verdict |
| `runs/` → `~/.loop-eval/runs/` | Experiment outputs, shared by all worktrees (`dist_views.style.OUT`, `LOOPEVAL_RUNS`) |

Build with `swift build -c release` (binary at `.build/release/loop-eval`; smoke with `simulate --help`).
