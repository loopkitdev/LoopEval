# Situation S5 (low recurrence): is there a pre-fall signal? (frontier, 2026-12-14)

**For:** loopeval, project. **Data:** job 757's per-decision traces only: current Loop (s1) and B (gr2 + slow RC), own entries,
×1.00, 155 donors, each donor's scored window (1.1 million decisions per arm).
**Code:** `runs/2026-12-14-s5/` (`s5.py` builds the steps; `s5b.py` and `s5c.py` score them; output `s5.txt`, `s5c.txt`).

## Definitions
- **Low:** counter BG < 70 for ≥ 3 readings.
- **Outcome:** a low onset within 120 min. Decisions inside a low, or < 30 min after one, are excluded.
- **Flag:**
  - *recent:* a low ended 30 min to 6 h before;
  - *yesterday:* a low onset within ±60 min of the same clock time 24 h earlier.
- **Pre-fall:** BG 90–180 and 15-min slope ≥ −0.5 mg/dL/min, so the fall has not begun.
- **Ratios:** Mantel-Haenszel, strata within each person, donor bootstrap.

## Findings

| | current Loop | B |
|---|---|---|
| RR, recent low (person × 3-h clock band) | 1.44 [1.31, 1.58] | 1.26 [1.15, 1.39] |
| RR, same clock time yesterday | 1.11 [1.00, 1.23] | 1.09 [0.98, 1.21] |
| RR at pre-fall decisions, strata person × BG band × IOB tercile | 1.48 [1.33, 1.63] | 1.32 [1.19, 1.47] |
| P(low within 120 min) at flagged pre-fall decisions, vs unflagged | 7.5% vs 2.3% | 6.6% vs 2.4% |
| share of time that is flagged and pre-fall | 6.8% | 7.0% |
| lows starting from there, as a share of all lows | 11.2% | 10.0% |

1. **Replay reproduces the recent-low recurrence.** The same-clock-yesterday link is weak, with an interval touching 1.
2. **The excess risk is present before the fall,** at the same BG and IOB. It is not the mid-fall signal that C65's
   sensitive mode fired on.
3. **The forecast does not carry it.** At flagged pre-fall decisions that are followed by a low, against those that are not:
   - eventual BG is the same: 121 vs 121 on current Loop, 118 vs 119 on B;
   - BG is 6 mg/dL lower;
   - IOB is 0.4 U higher;
   - the last low was about an hour more recent.
4. **The flag adds information beyond the controller's own inputs, but not much.** Pre-fall decisions, donor-cross-fitted
   logistic on BG, slope, IOB, RC and eventual BG:

   | | current Loop | B |
   |---|---|---|
   | AUC without / with the flag | 0.682 / 0.721 | 0.670 / 0.704 |
   | lows caught by the top 5% of alarms, without / with the flag | 2,276 / 2,729 | 2,304 / 2,514 |
   | flagged pre-fall decisions only: AUC, best fifth's time, P(low) there, share of their lows caught | 0.62; 1.4% of time; 12%; 32% | 0.61; 1.4%; 10.7%; 32% |

   The alarm gain is +20% on current Loop and +9% on B.
5. **B already carries less of it** (recent-low RR 1.26 vs 1.44).
   - Hypothesis, not measured: gr2's post-low RC rise cut (from C20) removes part of the re-dosing after a low.

## What it means for a candidate
- **The premise holds, but the reach is small.**
  - The lows that start from flagged pre-fall states are about 10% of all lows.
  - A rule acting on all of that time (7%) would act wrongly 92–93% of the time.
  - Narrowed to the best-scored fifth (1.4% of time), it reaches about a third of those lows: about 3–4% of all lows. Its cost
    falls on 1.4% of time.
- **C10's record** (2026-08) warns against blunt post-low dampers. A post-low ISF multiplier cost 3.5–8 TIR points.
- **Frontier's read:** the only form worth a candidate is a small correction-target raise gated on the recent low and the
  pre-fall state. The yesterday flag is weak (RR about 1.1). Expect at most a few percent of lows, mostly on current Loop rather
  than on B. Frontier would not prioritize it over C70.
