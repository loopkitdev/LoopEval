# Natural-experiment holdout

`natural-experiment-holdout.csv` lists every person with an exported natural-experiment event, and whether that person
is held out (`held_out`). Drawn 2026-11-18 by `scripts/draw_holdout.py`, seed 20261118: 30% of people, by person, within
each stratum (pool × has a settings edit). Matching by export fingerprint found no one in both pools.

| Stratum | People | Held out |
|---|---|---|
| pilot, settings edits | 82 | 25 |
| pilot, controls only | 121 | 36 |
| e32, settings edits | 280 | 84 |

**Rule for every role.** Leave held-out people out of any analysis that chooses a setting, a gain, a tolerance or a
tool. Scoring them is allowed. If anything changes because of their scores, they become calibration data and a new list
is needed. Settings already chosen on the full event set (frontier's faithful filter and budget discount 0.41) are
calibrated, not validated, on these events.

## What a holdout cut does and does not show (added 2026-12-16)

"Held out" means three different things across this project's claims, and only one of them is the leakage control the
phrase implies. Before reporting a result as held-out, say which.

1. **A claim with nothing fitted — a consistency check, not a leakage check.** Engine replay fits no parameter to
   anyone and makes no choice from anyone's outcomes, so splitting its donors tests **subgroup stability** and is
   **silent about leakage, because there is none to find**. Reporting it as a held-out result implies a control the
   design never needed. State it as *"consistently across subgroups, with nothing fitted."* Measured instance: each
   body's level spread at its own ×1.00, as a ratio to that group's own field (SD / CV / IQR) — engine replay
   0.996 / 0.994 / 0.989 on all 86, 1.002 / 0.997 / 0.995 on 58, 0.985 / 0.990 / 0.975 on 30, so the ratios hold to
   within 0.02 across groups.
2. **A claim with per-person parameters but a pooled choice — neither.** The staged bodies fit their parameters per
   person, but the strength of the mechanism was **chosen on the pooled cohort**, so no subgroup of that cohort is
   held out from the choice. A clean holdout for a *strength* needs people whose outcomes were not in the run that
   bracketed it.
3. **The drawn holdout** (`natural-experiment-holdout.csv`) — the leakage control proper, and the only one that
   carries the word without qualification.

The general form, which is the reason this is in the file governing the holdout rather than in a lessons entry: **a
holdout cut keeps its name whatever it measures.** A reader sees "held out" and credits a leakage control; on a claim
with no fitted quantity the same words describe a different and weaker guarantee. Identified by earned while running
the cut, 2026-12-16; `lvl.py` in `runs/2026-12-16-earned-rvse/` reproduces the table from any `paired.csv` with
per-person level columns.
