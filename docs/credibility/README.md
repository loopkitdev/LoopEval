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
