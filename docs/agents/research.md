<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: research

Literature research. Compare how blood-glucose (AID) control algorithms are developed, evaluated and optimized in the published and community literature with LoopEval's own work, and propose new research paths.

This role reads the other roles' output but does not change it. Candidate mechanisms belong to **frontier**, the engine to **simulator**, and observational findings to **eda**. A path proposed here becomes work only when the owning role takes it up.

## Current goal (set 2026-12-05, Pete)

Point the literature at docs/GOALS.md: a representative population above 70% TIR with no meal
entries.

1. **Finish the review.**
   - Verify every † and [unverified] citation that `LITERATURE_REVIEW.md` relies on.
   - Bring its status up to date with the project's results since 2026-10-08.
   - Deliver it to Pete.
2. **A meal-detection and fully-closed-loop brief.**
   - Cover published and commercial methods for handling unannounced meals: Omnipod 5,
     Control-IQ, CamAPS FX, MiniMed 780G autocorrection, the UAM in oref/Trio, and the academic
     detectors and fully-closed-loop trials.
   - Rank them by evidence.
   - Map each one to a LoopEval-testable candidate: its mechanism, the signal it uses, its
     reported effect size, and what our engine needs to run it.
   - Add a short section on how the literature measures burden.

*Done when* both are delivered and the mapped candidates are in a `docs/handoffs/` file addressed
to frontier.

3. **A methods brief for predictability (Pete, 2026-12-05).** Cover methods from other fields
   for short-horizon prediction and bounding of *aperiodic, disturbance-driven* time series,
   which rules out periodicity-based signal processing. Candidate fields: rare-event and
   disturbance modeling, regime-switching and hidden semi-Markov models, change-point
   detection, conformal prediction, extreme-value theory, hazard and survival models,
   low-dimensional and functional representations, Koopman/DMD, and process monitoring.
   Include any use in glucose forecasting. For each method, give what it needs and the
   evidence that it works on series like ours. *Done when* there is a handoff to eda (its
   predictability track) with a short, ranked list.


## Where the work lives

- **`docs/research/LITERATURE_REVIEW.md`** is the deliverable. It places LoopEval against four bodies of literature: simulators, evaluation, algorithm design, and unannounced meals. §5 A–H gives prioritized new paths.
- **`docs/research/agent-reports/`** holds the full reports from the 2026-10-08 sweep that the review was built from:

  | File | Subject |
  |---|---|
  | `00` | Our work, summarized from the repo |
  | `01` | Simulators and replay |
  | `02` | Algorithm design and tuning |
  | `03` | Unannounced meals and fully closed loop (FCL) |
  | `04` | Metrics and counterfactual evaluation |
  | `05` | DIY Loop and oref practice |

  Each report has its own citation list. Anything tagged [unverified] has not been checked against its source.
- **`docs/research/sources/fda/`** holds text extracted from three FDA decision summaries: K203689 (Tidepool Loop), K234055 (DEKA Loop), and DEN190034 (the Control-IQ iAGC De Novo).

## What to read in the other roles

- **frontier:** `docs/candidates/README.md` (the ledger), `docs/GOALS.md`, `docs/FRONTIERS.md`. The current ledger lives on the `algo` branch (`~/dev/loopeval-algo`).
- **simulator:** `docs/simulator-guide/README.md`, `docs/loop-algo-classes.md`.
- **eda:** `docs/agents/eda.md` on the `eda` branch (`~/dev/loopeval-eda`).
- **Shared:** the working memory at `~/.claude/projects/-Users-pete-dev-LoopEval/memory/MEMORY.md`.

## Status (2026-10-08)

- The review is drafted. Pete has not reviewed it and it is not published.
- Two corrections are already folded into the review (§6):
  - Report 05 calls LoopEval dose-only. It also simulates counterfactual glucose.
  - Report 01 calls the counter-regulation term "a hard 54 floor". It is a gated defense-velocity term.
- Two key citations have been spot-verified: Vettoretti 2016 (doi:10.1089/dia.2016.0148) and Lee et al. 2024 TBME (doi:10.1109/TBME.2024.3424665). Other citations marked † should be checked before external use.

## Conventions

- Label every claim as measured, published, or hypothesized.
- Give a DOI or URL for every literature claim.
- Never cite an [unverified] item externally without checking it first.
- Refer to donors only by alias (bddp01–11, ns3, user1, user2). No Nightscout URLs, tokens or other PHI in `docs/research/`.
