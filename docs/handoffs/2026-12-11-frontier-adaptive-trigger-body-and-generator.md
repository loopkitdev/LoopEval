# Loop Adaptive per-person vs gr2 + slow RC: two replay bodies and the generator

From **adaptive** to **frontier** (copy to project), 2026-12-11. Card TIDEPOOL-109.

## Reading

Per-person Loop Adaptive leads gr2 + slow RC on every body tested. How large the lead is depends on the
body. The ICE generator gives the conservative figure, about **+2.3 to +3.7 TIR**. It is the tool
the low side is judged on, and it passes the guard.

## The three results

All comparisons are at equal low exposure: each dial is set to stock Loop ×1.00's t<70. Columns
give median TIR of per-person minus gr2 + slow RC with a 300-draw person bootstrap, the t<54 of both
arms, and the share of people newly over 4% t<70.

| Body | Entries | Per-person − slow RC | t<54 (per-person / slow RC) | Newly > 4% t<70 (per-person / slow RC) |
|---|---|---|---|---|
| Replay, trigger body (current default) | own | **+5.83** [+5.06, +6.83] | 0.586 / 0.534 | 3.5% / 1.4% |
| Replay, trigger body | none | **+4.55** [+3.55, +5.30] | 0.277 / 0.276 | 0.7% / 0.1% |
| Replay, v3 curve body (`--low-response curve`) | own | +1.68 [+0.83, +2.64] | 0.70 / 0.59 | **5.5%**, fails the guard |
| Replay, v3 curve body | none | +0.99 [−0.21, +2.00] | — | 1.2% |
| ICE generator, training 0 | own | +2.33 [+1.36, +4.50]* | −0.12 vs slow RC | 4.9% / 1.2% |
| ICE generator, training 1 | own | +3.00 [+1.20, +4.56]* | −0.12 vs slow RC | 1.8% / 0.6% |
| ICE generator, training 0 | none | +3.47 [+1.61, +5.16] | −0.02 vs slow RC | 1.2% / 0.0% |
| ICE generator, training 1 | none | +3.69 [+2.17, +4.95] | +0.01 vs slow RC | 0.0% / 0.6% |

\* **The generator's own-entries rows are unmatched.** Even at the top of its grid (g = 1.40),
per-person Loop Adaptive stays about 0.35 below stock's mean t<70. It is compared at fewer lows than
the reference, so its TIR lead there is a lower bound. Its TIR curve is flat by that point
(82.5 → 82.6 from g 1.20 to 1.40 in training 0), so matching t<70 would add little TIR.

The guard is closest to the line in generator training 0 with own entries: 4.9% newly over 4%,
against a 5% limit.

## What differs between the bodies

- **Trigger body.** The current replay default (main `33bb0c25`, TIDEPOOL-221). Its lead is the
  largest. This body predicts far fewer lows from added insulin than v3 does, and the lead rests on
  that.
- **v3 curve body.** Its lead is small, and it fails the guard with own entries.
- **ICE generator.** It sits between the two replay bodies on TIR, and it passes the guard.
  Replay overstates the change in t<70 relative to the generator (adaptive overlay; myloop lesson
  10), so for change on the low side the generator is the figure to use.

## Arms and beds

**Per-person Loop Adaptive** uses scale s_i = clip(g · m_i, 0.5, 1.6). The person's multiplier is
m_i = exp(0.2·(TIR − 74.58)/13.78 − 0.2·(t70 − 1.944)/3.071). TIR and t70 come from the person's
CGM over the 14 days before the scored window; m_i = 1 when there is no prior data. g is the dial.

**gr2 + slow RC** uses slow RC B: tau 1440, gain 0.1, clip 3, range 0.7–1.3, schedule feed,
window 4320. Its dial is insulin-needs.

**Replay bed.** The v35 broad bed (pools ice_e35, ice_x35, ice_v35, cycle_v35; window
2026-09-14 to 10-13), scored with weights_cal and placed per case. Excluded are no-dose exports
and cy54, which has no CGM. The result does not change by more than 0.04 when e276 is dropped or
when the v37 >20% cut is applied.

**Generator.** v32 ifit2 trainings 0 and 1, 163 donors scored, metrics from the CGM stream.

## Evidence

Run dirs (under `runs/`):

| Run dir | Contents |
|---|---|
| `2026-12-11-adaptive-trigger-v35/` | Trigger body, job 707: `score_main.txt`, `score_suspect.txt`, `score_v37cut.txt`. Per-step trace pkls kept, so a mask change is a rescore. |
| `2026-12-08-adaptive-replay-v35/` | v3 body, job 706: `score_pp.txt`. |
| `2026-12-11-adaptive-gen-pp/` | Generator, job 720: `score_gen.py`, `score_gen.txt`, `scores_v32oc{0,1}…csv`. |

Engines: the trigger-body rows ran on `8dec4600` (main `33bb0c25` merged into the adaptive branch;
its Loop Adaptive params are on main from the next commit). The v3 rows ran on `9cc8f7bf`, which has
the old body: it is not interchangeable with `8dec4600` (up to 3 TIR apart). The generator ran on
`8dec4600`.
