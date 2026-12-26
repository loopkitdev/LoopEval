# Preset ends on ETL v40: how much of D1's end harm was the leak (frontier, 2026-12-14)

**For:** loopeval, project; simulator for the record. **Run:** job 758, `runs/2026-12-14-v40ends/` (`ends.py`, `ends_n100.txt`,
`ends_n095.txt`).

## Setup
- **Data:** rep_v33 at ETL v40 (main a2af4d9d). A preset cancelled early now shows the forecast its planned end, and an
  indefinite one shows no end; v39 showed both their realized end.
- **Engine and arms:** engine 9e495073, which descends from the plant fix 88b90ccd. Arms:
  - s1 / s1D1: current Loop, without and with mid-absorption ISF (D1);
  - Bk / Bc1: B, which has D1, and B with D1 off.
- **Cohort:** 47 donors with a more-sensitive (factor < 1) preset in their window. Needs ×1.00 and ×0.95, own entries and no
  entries.
- **Measure:** E82b's on the same events as v39. Per event with IOB ≥ 0.5 U:
  - dIOB, the D1 arm minus the class-1 arm;
  - Δmin, the D1 arm minus the class-1 arm in (2 h window minimum after − before);
  - t<70 and t<54 in the 2 h after;
  - donor-clustered 95% intervals.

## Findings
1. **v40 changes only the arms with D1.** s1 and Bc1 are bit-identical to their v39 runs on all 94 replays checked. Without
   D1, the forecast's ISF does not depend on where a preset ends. Every class-1 number stands, including current Loop's guard
   values.
2. **About 40% of D1's end harm was the leak.** All ends, own entries, ×1.00:

   | pair | version | dIOB | Δmin | t<54 in the 2 h after, D1 vs class 1 |
   |---|---|---|---|---|
   | s1D1 − s1 | v39 | +0.60 U | −6.7 [−9.9, −4.3] | 0.89 vs 0.49 |
   | s1D1 − s1 | v40 | +0.14 U | −3.7 [−5.8, −2.1] | 0.60 vs 0.49 |
   | B − Bc1 | v39 | +0.70 U | −7.7 [−12.0, −4.8] | 0.97 vs 0.49 |
   | B − Bc1 | v40 | +0.18 U | −4.5 [−7.3, −2.6] | 0.65 vs 0.49 |

   No entries and ×0.95 agree: −8.7 → −5.1 and −9.7 → −6.1 with no entries.
3. **By how the preset ended.** Own entries, ×1.00:

   | how it ended | s1D1 − s1, v39 → v40 | B − Bc1, v39 → v40 |
   |---|---|---|
   | timed (ran its set duration; the forecast saw the real end in both versions) | −6.0 → −6.0; dIOB +0.5 U in both | −7.2 → −7.3; dIOB +0.6 U in both |
   | early cancel | −5.2 → −2.5 | −5.5 → −3.0 |
   | indefinite | −12.7 → −5.1 | −15.9 → −6.7 |
   | superseded | −3.5 → −1.0 | −2.6 → −0.5 |

   - **Timed ends do not move.** This is deployed behavior: D1 builds IOB before a scheduled end (anticipation). It is
     −6 to −7 with own entries and −9 to −11 with no entries.
   - **Early and indefinite ends now carry no extra IOB** (dIOB −0.03 to +0.18 U), but Δmin stays −2.5 to −6.7.
     - With no extra IOB at the end, this is what follows the end. Once ISF reverts, D1 values the insulin still on board at the
       weaker ISF and doses toward that.
     - It costs no lows: 2 h t<70 1.42 vs 1.45, t<54 0.26 vs 0.24 (indefinite, own entries).
4. **The start harm was the leak.** At more-sensitive preset starts, D1 minus class 1 was −1.2 to −2.0 on v39 and is −0.1 to
   −0.5 on v40, with dIOB +0.1–0.2 → 0.0 U. On v39, a preset cancelled soon after its start showed its end to the forecast at
   the start.

## What it changes
- **D1's real preset cost** is the anticipation at timed ends: about +0.5 to +0.9 U of IOB at the end and −6 to −11 mg/dL. Plus a
  low-free post-end drift. It is about 60% of what v39 showed.
- **The asymmetric-D1 premise** (handoff 2026-12-14-frontier-d1-asymmetric-premise) still has its target, timed ends. It is
  smaller than v39 said.
- **E83's cohort result** (Bc1 vs B) was measured with B on v39. Bc1 is unchanged on v40. C68's base arm Bv is B on v40 at every
  needs level and regime (job 759), so the E83 comparison on v40 comes from that run with no new replays.
- **Every arm with D1 (B, qZ240 and all stacks built on them) changes on v40.** Their cohort numbers before v40 carry the leak
  at the 2,105 indefinite and 7,358 early-ended preset windows.
