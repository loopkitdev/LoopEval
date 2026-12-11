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
4. **Defending the representative estimate (2026-12-05).** GOALS.md reaches its population by
   reweighting a convenience sample (the broad local bed) to Forlenza 2024's split, with three
   estimators: engagement post-stratification, outcome raking within bolus halves, and model-based
   standardization. Review how other fields generalize from a non-random sample to a target
   population: transportability, raking and its failure modes, doubly robust estimators, effective
   sample size, and sensitivity analysis for an unmeasured selection variable. *Done when* a
   handoff to eda and frontier says which estimator the literature would lead with, what
   diagnostic each one owes, and how large a hidden selection effect would have to be to move
   M1's weighted TIR across 70%.
5. **Late and high-start meal boluses (2026-12-05).** The biggest recoverable loss on the broad
   bed is announced meals entered with glucose already above 180. How do commercial and academic
   systems handle a meal bolus given late or with glucose already high? Cover Control-IQ, Omnipod 5,
   780G, CamAPS FX and oref/Trio, plus "super-bolus" and the clinical guidance. Note what each does
   to the following automatic insulin and what it costs in lows. *Done when* a handoff to frontier
   maps each approach to C48.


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

- **frontier:** `docs/candidates/README.md` (the ledger), `docs/GOALS.md`, `docs/FRONTIERS.md`. The current ledger lives on the `algo` branch.
- **simulator:** `docs/simulator-guide/README.md`, `docs/loop-algo-classes.md`.
- **eda:** `docs/agents/eda.md` on the `eda` branch.
- **Shared:** the shared project memory index, `MEMORY.md`.

## Status (2026-12-05)

- The review is current to 2026-12-05 and pointed at the goal; Pete has it for review.
- Every §7 reference was checked against its source (Crossref, Europe PMC, publisher abstracts; full text where noted in the check). The one remaining † is a conference paper with no DOI.
- Goal items 2 and 3 are delivered: `docs/research/MEAL_DETECTION_BRIEF.md` with its frontier handoff (`docs/handoffs/2026-12-05-frontier-meal-detection-candidates.md`), and the predictability methods handoff to eda (`docs/handoffs/2026-12-05-eda-predictability-methods.md`).

- Goal item 4 is delivered: `docs/handoffs/2026-12-05-eda-frontier-population-estimators.md` (lead with estimator 2 plus an outcome model; per-estimator diagnostics; Hartman–Huang sensitivity, on field TIR the weighted median flips at a hidden effect 0.27× the outcome margin).
- Announcement mix delivered: `docs/handoffs/2026-12-05-frontier-eda-announcement-mix.md` (stop 5–20%, central ~12%; partial 25–35%; full 50–68%; low bolus frequency and high HbA1c predict stopping).
- Goal item 5 delivered: `docs/handoffs/2026-12-05-frontier-high-start-meal-bolus.md` (systems dose full carbs then hold automation back; the RCT-backed lever is crediting carbs eaten before a late entry, C48c; C48a/b only beside it, scored on 2–5 h lows). Frontier's test (job 592, 2026-12-05) found the Brown direction in Loop: a smaller bolus and fewer lows, but more TIR lost than the lows saved (lift −0.33 over the needs dial). C48c is closed for Loop.

## Conventions

- Label every claim as measured, published, or hypothesized.
- Give a DOI or URL for every literature claim.
- Never cite an [unverified] item externally without checking it first.
- Refer to donors only by alias (bddp01–11, ns3, user1, user2). No Nightscout URLs, tokens or other PHI in `docs/research/`.
