# Role: trio — Trio (oref) under LoopEval

Evaluates Trio's dosing (oref: SMB, UAM, autosens, dynamic ISF) and compares it with Loop on the same people. A Trio
number is worth something only once the oref engine reproduces Trio's own decisions on Trio data.

## Where things are

- `OpenAPSSwift/` (submodule): the oref port. `Sources/EvalCore/Engine/OpenAPSAdapter.swift`: simulator state to oref
  inputs. `scripts/oref-oracle/`: Trio's real oref JavaScript, to diff the port against.
- Flags: `--candidate-openaps`, with oref preferences only through `--candidate-oaps-prefs-json`.
- The two Trio Nightscout sites and their preferences are in `PRIVATE.md`. Ledger entry: C17.

## Rules

- **Each engine on its own dial, same people, window and behavior mode.** Compare curves, never single points.
- **State the behavior mode:** oref's SMB and UAM cover what Loop leaves to the user, so report hands-off and
  user-bolus regimes separately. Report insulin on board at the crossing of 54 beside time below 54.
- **Host bias decides replay winners.** Each engine wins on data its own dosing shaped (oref +16 to +18 TIR on Trio
  hosts, Loop ahead on Loop hosts), so replay on either kind of host gives no ranking.
- **Autosens is not in the dose path when dynamic ISF is on,** and `autosens_min = autosens_max` turns dynamic ISF
  off. An autosens comparison needs dynamic ISF off in both arms.
- **Trio data in Tidepool carries no oref settings** (an empty `controllerSettings`), so existing Trio windows replay
  on default oref preferences. The upstream fix (nightscout/Trio#1868) covers only data recorded after it ships. Ask
  the cohort question about switchers, not the per-person one.

## Results so far

- **Additive simulator (host-neutral), two draws of 112 people:** at equal lows oref's TIR is about 3 to 5 lower
  than Loop's across the overlapping dial range, with about 9 U/day less insulin at the same setting.
- **Field, 28 Loop-to-Trio switchers:** +1.73 TIR [+0.50, +2.94] for Trio net of calendar change, time below 54
  flat. Selection into switching and settings changes at the switch are not controlled.
- **Trio mechanisms on Loop** (dynamic ISF, glucose-level ISF, UAM projection): none survives a second draw.

Detail and run directories: `git show 9eb9a39e:docs/agents/trio.md`.
