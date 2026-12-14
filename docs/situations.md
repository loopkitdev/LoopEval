# Situations where people reliably go low

The catalog for GOALS.md's second track. Each entry is one recognizable situation in which lows
follow, together with what Loop can see of it, whether replay represents it, and the fix under
test. eda finds and sizes situations; frontier designs and scores fixes; project keeps this file.

| # | Situation | Relative risk · reach · severity | Loop sees it coming? | Replay represents it? | Fix | Status |
|---|---|---|---|---|---|---|
| S1 | More-sensitive preset (needs < 100%) starts with high IOB, e.g. a meal bolus then a walk | not yet sized | Yes: the preset start and the IOB | Partly: the preset changes the controller, but the replay body does not become more sensitive, so replay understates the harm | Revalue IOB at the stronger ISF (mid-absorption ISF does this; "more cautious ISF" keeps it) | Premise: D1's benefit grows with IOB, +2.4 to +6.2 mg/dL at ≥ 3 U (`docs/handoffs/2026-12-14-frontier-d1-asymmetric-premise.md`) |
| S2 | Timed more-sensitive preset nears its set end | not yet sized | Yes, for a preset with a set duration | Yes, once the ETL carries the set duration (v40, in progress) | "More cautious ISF": never revalue IOB toward a weaker ISF, so no build-up before the end | Premise: −6 to −10 mg/dL at the window minimum under D1, built in the last hour; re-score on v40 |
