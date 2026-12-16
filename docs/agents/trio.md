<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: trio

Evaluate **Trio's** dosing (oref: SMB, UAM, autosens, dynamic ISF) under LoopEval, and compare it
with Loop **on the same people**. The question is the shared one: does it raise TIR without
raising t<54, and how is that trade different from Loop's?

Read with **AGENTS.md** (shared) and **docs/agents/verification.md**. A Trio number is only worth
something if the oref engine reproduces Trio's own decisions on Trio data first (fidelity before
frontier).

## What this role owns, and what it doesn't

- **Owns:** oref/Trio fidelity on Trio donors, the oref configuration that stands for "a Trio
  user", the oref aggressiveness dial, and the Loop-vs-Trio comparison and its write-ups.
- **Doesn't own:** the engine and `OpenAPSAdapter` as shared code. Fixes land on `main` under the
  publishing rules in AGENTS.md, with the identity check re-run, and simulator is told about them.
  The candidate ledger belongs to frontier. **TIDEPOOL-6** (Loop-vs-oref frontier) is that
  ledger's entry for this work. Coordinate on it rather than run a parallel frontier.

## Where things are

| Where | What |
|---|---|
| `OpenAPSSwift/` (submodule) | oref port extracted from Trio's `feat/dev-oref-swift` (June 2026), JSON-in/JSON-out |
| `Sources/EvalCore/Engine/OpenAPSAdapter.swift` | Sim state → oref inputs (profile, IOB, meal, autosens, TDD, temp targets, smoothing) |
| `Sources/EvalCore/Engine/LoopMimicViaOpenAPSAdapter.swift` | Loop-like config run through the oref path (cross-engine control) |
| `Sources/LoopEvalCLI/SimulateFlags.swift` | `--candidate-openaps`; oref preferences only through `--candidate-oaps-prefs-json`; `--candidate-oaps-*` for DIA, AF schedule, override presets, smoothing, pump pulse, SMB caps |
| `scripts/oref-oracle/` | Golden master: Trio's real oref JS on raw NS data, to diff the Swift port |
| `docs/candidates/README.md` § C17 | Ledger state: fidelity only, no frontier number |
| `PRIVATE.md` | `orefuser`, `orefuser2` config (Trio NS sites); prefs under `~/.loop-eval/<alias>/` |

## Data

- **Trio Nightscout sites:** `orefuser` (validation still open) and `orefuser2` (validated
  2026-07-03 on the pre-counter-reg-fix sim, re-check owed). Trio uploads `openaps` devicestatus
  per cycle (suggested/enacted, IOB, COB, forecasts), which serves as Trio's recorded decision
  stream, in the role `dosingDecision` plays for Loop.
- **Tidepool pilot donors with Trio records:** app switchers **i030, i083, i130** (Loop and
  Trio on separate days, the same person under both algorithms) and same-day co-uploaders
  **i156, i105, i053, i042** (second-app doses, see `docs/handoffs/2026-10-11-ice-second-app-doses.md`;
  not usable as Trio periods). Trio periods carry no Loop dosing decisions. Whether they carry
  Trio's own decisions or settings is unchecked.
- **Every Trio window in Tidepool is settings-blind, permanently (2026-12-16).** Trio uploads an
  empty `controllerSettings` payload. The therapy settings arrive (basal, ISF, CR, targets and
  delivery limits, via `pumpSettings`); every oref setting does not, so a Trio period replays on
  default oref preferences, never the person's own: no dynISF formula or adjustment factor, no
  autosens limits, no SMB/UAM enables or caps, no presets. The PRs on TIDEPOOL-220 fix this for
  windows recorded after they land
  (LoopKit/TidepoolService#56 merged 2026-12-13; loopandlearn/TidepoolService#4 and
  nightscout/Trio#1868 open) — **nothing retrofits the windows that exist**, so this is a permanent
  property of the 28 Loop→Trio switchers and every other Trio donor already recorded.
  **Consequence for switch prediction:** per-person prediction is a claim about that person's
  controller, which these windows cannot simulate. Price the cohort question ("did switching help on
  average, sign measured against the additive bed") rather than the per-person one, unless the
  default-settings error is measured and shown smaller than the effect being detected. This bound is
  not a limitations-section caveat; it decides which question is askable (project's ruling, 2026-12-16).

## Rules for this role

- **Faithful config per Trio donor**, as for Loop donors: insulin curve/peak, DIA, dynISF formula
  and adjustment factor (and its dated schedule), autosens limits, SMB/UAM enables and limits,
  temp-target presets, smoothing, profile timezone. Prefs go verbatim through
  `--candidate-oaps-prefs-json`, and the site's flags go in `replay_config.json`.
- **Same people, same substrate.** A Loop-vs-Trio comparison runs both engines as candidates on
  the same donor, window, ICE substrate and behavior mode, each on its own aggressiveness dial
  (Loop: insulin-needs; oref: profile percentage). Compare frontiers, never one point against
  another.
- **State the behavior mode.** Manual boluses are a confound across engines: oref's SMB/UAM
  covers what Loop leaves to the user. Report the hands-off regime and the user-scaled regime
  separately.
- **Safety axis first.** Report IOB-at-crossing-54 next to t<54. C17's summed IOB at the 54
  crossing was 8.6 for Loop vs 41.7 for oref on user1.
- **Host bias.** Loop donors' ICE was shaped by Loop's dosing, and Trio donors' by oref's. Check
  each engine on both kinds of host before reading a winner.
- **oref autosens is not in the dose path when dynamic ISF is on.** Determine-basal replaces the autosens
  ratio with dynamic ISF's (`DetermineBasalGenerator.swift`), so autosens then only moves the net-basal IOB
  zero line (`IobHistory.swift`). The ratio the adapter logs is the raw autosens ratio, not the one dosing
  used. `autosens_min = autosens_max` also turns dynamic ISF off, so it is no autosens ablation. An
  autosens arm needs dynamic ISF off in both arms.

## Status (2026-10-24)

- **Loop vs oref, 40-donor v32 pilot** (39 scored; Loop-era ICE, manual boluses verbatim, oref = Trio
  1.0.2 defaults + SMB-always + UAM + dynISF log AF 0.8; both on the insulin-needs dial, oref ×0.7…1.2,
  Loop ×0.95…1.5). **At equal t<54, oref's TIR is lower** (Loop interpolated along its dial at
  oref's lows): ×0.7 −17.8 [−22.5, −12.5] at t<54 0.83; ×0.9 −7.1 [−10.6, −4.3] at 1.38;
  ×1.0 −4.1 [−6.8, −1.9] at 1.87; ×1.2 −2.1 [−4.1, −0.4] at 2.96. The gap closes only where both
  run t<54 ≥ 3%, past Loop's TIR peak (Loop ×1.2 = 73.4 / 2.67). oref never reaches Loop's ×1.0
  lows (0.59). Worst donor i167 +6.6 t<54 at ×0.7. Summed IOB at the 54 crossing 289 U Loop vs
  828 U oref ×1.0. oref's ΔTIR tracks scheduled basal (Spearman 0.67): SMB and temp caps scale
  with basal, so low-basal donors under-dose highs. SMB cap 30→120 min removes that pattern and
  moves oref along a slightly better curve (×0.9 −2.1, ×1.0 −0.9 [−2.7, +0.7]), but only at t<54
  3–3.5%. Runs: `runs/2026-10-24-trio-pilot/` (`score.py`; Loop dial arms `lneedNNN`).
- **Host bias decides the winner.** On the two Trio hosts (Trio-era ICE, oref at the site's own
  prefs and presets, Loop with the Trio overrides as Loop overrides), oref leads at equal t<54 by
  as much as Loop leads on Loop hosts, the other way round: oref ×1.0 +18.2 TIR on orefuser
  (1 week, Trio 1.0.2 field) and +15.6 on orefuser2 (May, field 0.7.0); +7 to +10 at ×1.1. Each
  engine wins on data its own dosing shaped, so replay on either kind of host gives no ranking. Runs:
  `runs/2026-10-24-trio102-orefuser/host2x2/`, `runs/2026-10-23-trio-orefuser2/host2x2/`.
- **Host-neutral: the additive simulator** (112 simulated people × 14 d, seed0 1000, patient components
  night_pro / uls / ex_sat 0.1; Loop with each person's own RC and GBAF, oref with the pilot prefs; both on
  the insulin-needs dial, Loop ×0.7…1.2, oref ×0.8…1.6; every arm on the simbox, oref free of the Mac
  rounding bias). **At equal lows oref's TIR is about 3 lower** across the whole range where the dials
  overlap: at equal t<54, −2.4 to −3.7 on CGM (×1.2 −2.7 [−4.6, −0.9], ×1.5 −3.7 [−5.1, −1.5]; the ×1.0 CI
  touches 0) and −0.4 to −3.7 on true glucose (the −0.4, ×1.0 on true t<54, is the weakest number in the
  table — placeable inside Loop's dial in only 71% of resamples); at equal t<70, −2.7 to −3.9 on CGM, every CI below 0. At the
  same setting oref delivers about 9 U/day less (×1.0 32.6 vs 41.8); at ×1.4 it reaches Loop ×1.0's lows
  (0.44 vs 0.43) and runs 2.4 TIR lower (66% of people worse). Worst person v01100: −49.1 TIR at ×1.0
  (78 U/day under Loop, 42 under oref, runs high), still −37.0 at ×1.4. These people aren't shaped by
  either engine's dosing, so this direction is not host bias, within the simulator's own known limits.
  **A second draw of 112 people (seed0 5000) replicates it, larger:** at equal t<54 −4.2 to −4.9 across
  ×1.0…1.5 (×1.2 −4.6 [−7.2, −2.4], ×1.4 −4.9 [−7.3, −2.4]); every CI below 0 on CGM, true glucose and
  t<70. Worst person −36.3 TIR at ×1.0; worst t<54 +2.7 (×1.4). **Every matched point is placed by
  interpolation, never extrapolation** — `score_box.py` drops a point whose lows fall outside Loop's dial
  rather than extending it, in the headline and in each bootstrap resample, and prints the share of
  resamples that placed it. ×1.0–1.5 place in 100% of resamples; the dial's ends, ×0.9 (−5.2) and ×1.6
  (−4.3), place in 85–94%, so read them as the edge of the measurement rather than as its range. **The
  points that do not place are off the gentle end, not the aggressive one:** oref ×0.8 runs fewer lows than
  Loop's gentlest setting on all four measures (×0.9 too, on three of four, in the first draw), so there is
  no Loop comparison to make there; no oref point anywhere exceeds Loop ×1.2's lows. The missing comparison
  is therefore "what does oref cost in TIR at a safety level Loop's dial cannot reach", not a loss hidden off
  the bad end. The rounding fix moved oref's cohort
  means +0.4 to +1.7 TIR and +1–2% insulin; Loop's moved ≤0.7 TIR between machines (per-person results
  differ across machines, so compare cohorts only). Runs: `runs/2026-12-04-trio-additive-box/`
  (`score_box.py`, `SUF=_5k`; scores `score_1k.txt`, `score_5k.txt`).
- **Trio mechanisms on Loop, host-neutral (additive sim, ×1.0 against Loop's dial):** none survives a second
  draw. Dynamic ISF ramp (×0.65 at 200 mg/dL) +1.87 [+0.31, +3.58] at equal t<54 on seed 1000, −0.09
  [−1.26, +0.95] on seed 5000; glucose-level ISF (C14, gain 0.004, 6 h; not oref autosens) +1.51 [−0.16, +3.10] then −0.01 [−1.51, +1.56];
  UAM projection 45 min +0.42 and slow RC 6 h +0.38, both CIs across 0, first draw only.
- **Field switchers** (below) are the other host-neutral evidence: +1.73 TIR for Trio, t<54 flat, settings
  changes at the switch mixed in.
- **Trio → Loop candidates on donor replay, none helps:** oref dynISF on Loop rides the dial (lift −0.05
  [−0.92, +0.58] at ×1.0, −2.57 at ×1.05); glucose-level ISF (C14) was negative on bddp11; C38 (slow RC,
  day-scale) was already NEUTRAL in the ledger.
- **Field, Tidepool 2026-05-15→10-13** (≥30 closed-loop days, single-app days): Trio users median
  TIR 81.5 vs Loop 74.8, t<54 equal (0.34 vs 0.36). Within 28 Loop→Trio switchers the gain is +1.45
  TIR [+0.22, +2.63], t<54 −0.05 [−0.18, +0.06]: most of the group gap is who chooses Trio, and the
  remainder, net of the calendar change Loop-only users show over the same dates
  (difference-in-differences), is **+1.73 TIR [+0.50, +2.94]** with t<54 −0.03 [−0.15, +0.09];
  +2.31 [+0.52, +3.89] after a 14-day washout (25 switchers). Worst switcher −6.2 TIR, +0.78 t<54.
  Switchers' daily insulin barely changed (Trio/Loop median ratio 1.02; basal share 0.34 → 0.28,
  automatic-bolus share 0.34 → 0.36), and the gain doesn't track it (Spearman 0.16). Among the 14
  whose insulin stayed within ±10%: +1.0 [−0.7, +2.7]. Not controlled: selection into switching.
  Runs (`did.py`, `tdd.py`):
  `runs/2026-10-24-trio-vs-loop-field/`.

## Status (2026-10-23)

- Pete approved the plan. First step under way: re-validate orefuser2 on the current simulator.
- **Trio overrides were not modelled.** Trio uploads each override as a Nightscout `Exercise`
  event carrying only the preset name and duration. The adapter read them as temp targets and
  dropped every preset whose target wasn't in the notes, so "No smbs" never turned SMB off. Fixed
  behind `--candidate-oaps-override-presets` (name → target / percentage / smbIsOff, inferred from
  devicestatus inside each preset's windows). Without the flag, behavior is byte-identical.
- **Tidepool Trio data** (census 2026-10-23): 613 users with `org.nightscout.Trio` records, 136
  with ≥90 days of basal + bolus + pumpSettings, uploads from 2026-03. Trio uploads doses (SMB =
  `automated` bolus), basal, pumpSettings and its version. It uploads no dosingDecision and no
  oref preferences (`controllerSettings` is an empty payload).
