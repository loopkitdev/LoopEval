# reduction lessons

The algorithm these lessons call "the surrogate" is named the **Loop Adaptive Algorithm** (Pete 2026-10-31); code
`analysis/reduction/adaptive.py` (was `surrogate.py`; frozen trees and run flags keep the old path).

1. **Loop's dose is roughly proportional to every schedule it reads, and its history beyond 3 h barely matters
   (ablation, 2026-10-30).** Shipped LoopAlgorithm (main e3f5e3c) on 3,765 exported decisions (6 pilot donors × 3
   days, simulator's fixture export), one channel perturbed at a time; insulin per 5 min = bolus + temp × 5/60, base
   mean 0.109 U (std) / 0.098 U (gr). Mean |Δ| relative to the base mean, gr: ISF ×0.8 46 %, basal ×1.2 47 %,
   target +10 24 %, CR ×1.2 19 %; carbs removed 28 %; momentum + RC off 54 %; glucose history cut to 60 min 52 %,
   to 180 min 9 %; doses older than 3 h dropped 24 %. A settings error passes almost one-for-one into the dose, so
   the settings are a large share of what the user is asked to get right; the glucose record that matters is the
   last ~3 h. Six donors and three days: a sizing, not a census. `runs/2026-10-30-reduction-ablation/`
   (`run_ablate.sh`, `summarize.py`, `summary.csv`).
2. **Per-decision imitation of Loop from reduced inputs is poor; that is not the bar (2026-10-30).** Same 3,765
   decisions (gr). Linear, leave-one-donor-out: Loop's eventual BG from glucose + 15-min slope R² 0.30, + insulin
   on board 0.38, + entered carbs 0.47 (TDD scales; the donor's own schedules do no better, 0.30–0.34). The dose
   itself, rectified fit: R² 0.22–0.24 for every set; even Loop's own eventual BG explains only 0.53 of it
   (0.4 × max(0, (eventual − target) / ISF)), the rest being guard/runway and the dose floors. Yet on one donor
   (i001, 28 d) a TDD-only controller on glucose, slope and automatic-insulin IOB came within 2 TIR points of gr in
   closed loop at the same daily insulin. Closed-loop outcomes, not dose fit, decide. `runs/2026-10-30-reduction-imitate/`.
3. **A fixed TDD scale fails across people: needs in the scored window are 0.1–4.6× the pre-window TDD (iteration 1,
   2026-10-30).** 35 pilot donors (fixed stratified subset, i202 dropped: no clean pre-window days), 28 days, dr
   harness. tdd_pd (glucose + 15-min slope + automatic-insulin IOB, every scale from pre-window TDD, meal-bolus IOB
   ignored) at TDD × 1.0 against gr: TIR 59.9 vs 70.0 (−10.1 [−15.3, −5.0]), t<70 8.9 vs 1.8 (+7.1 [+4.1, +10.6]),
   t<54 +3.3; no point of its TDD sweep (×0.8–1.25) or of the aggressive / half-meal-bolus / carbs variants reaches
   the needs-dial curve. Same total insulin as gr (feedback catches up), delivered late. The losses sit with the
   donors whose window need departs from their history (i018 31 → 64 U/day: −63 TIR; a broken-looking record,
   i050, 80 → 7: t<70 44 %). Loop survives these through RC and the person's own settings edits; a surrogate needs
   its own adaptation, keyed to glucose outcomes. Low announcers lose most (−20 TIR), high announcers least (−4).
   `runs/2026-10-30-reduction-ec/` (`batch.py`, `it1_cohort.txt`, `per_donor.csv`).
4. **An outcome-keyed scale fixes the high side; the lows are the control law's, not the settings' (iterations 2–5,
   2026-10-30).** Same 35 donors. A slow integral on glucose above a set point (faster down below 80) moves the
   TDD scale: at set point 140 TIR 69.2 vs gr 70.0 (−0.9 [−3.5, +1.9]), but t<70 8.5 vs 1.8 and t<54 +2.9. The
   set point is a dial (130 → 160: TIR 71.6 → 62.3, t<70 10.1 → 4.1); at 160 the arm sits 10.8 TIR below the needs
   dial at equal t<70. None of these moved t<70 off 5.7–8.6: entered carbs offsetting meal boluses, a fading
   meal-bolus discount, proportional basal, slope horizon 0/15/30, application factor 0.25, slope cap, bolus
   threshold, basal fraction 0.25/0.35, basal decoupled from the scale, 10× faster cut on lows. The excess is broad
   (28 of 35 donors), unrelated to manual-bolus share (r 0.04). Before a crossing of 70 the surrogate has given
   2.6 U automatic in the prior 1–3 h against gr's 1.75, and carries 0.54 U IOB at the crossing against 0.07.
   Case (i081, unannounced meal 100 → 249 mg/dL in 30 min): six consecutive 1.1–1.75 U boluses stack IOB from 3 to
   10.5 U, then 53 mg/dL two hours later; the adaptive scale had climbed to 1.5× and strengthened the correction ISF
   with it. Same daily insulin as gr, front-loaded. `it2..it5_cohort.txt`, `traces/i081_case7.*`.
5. **In replay, every settings-free form sits far above Loop's curve; the scale is not the cause (iterations 6–8,
   2026-10-30).** Same 35 donors. Oracle check (future data, diagnostic only): with each donor's true in-window TDD
   as a fixed scale the surrogate is 20–26 TIR below the needs dial at equal t<70 (×0.8: TIR 43.2 at t<70 1.7;
   gr ×1.0: 70.0 at 1.8). A net-IOB cap (2/3/4 h of average delivery) and a correction ISF held at TDD0 change
   nothing. Two real gaps found by case study (i018, Loop TIR 90): no retrospective correction (glucose held at
   220–240 for hours while the surrogate trusted its IOB) and a background rate set at 0.45 TDD/24 = 1.1 U/h against
   a person whose schedule is 1.7–2.4 U/h. Adding both (RC on the 30-min glucose change insulin did not explain;
   background rate = median pre-window hourly automatic delivery) moves the curve right: ×1.0 TIR 69.4, t<70 7.0;
   ×0.9 65.3 / 4.7 — still ~3× gr's t<70 at equal TIR. Across 55 arms, total insulin per arm stays within ±4 % of
   gr's: over days, any controller that keeps glucose bounded delivers what the person's ICE demands (mass
   balance), so arms differ only in timing. That every law, gain and cap leaves t<70 at 4–9 suggests a replay
   bias against controllers whose timing departs from the field's (myloop lesson 10); this is untested until the
   same arms run on a body with a known answer. `sweeps_t70.png`, `sweeps_t54.png`, `per_donor_all.csv`.
6. **Replay and the additive sim disagree by ~15 TIR points on the same settings-free surrogate (2026-10-30).**
   tdd_pd with background rate + RC (glucose, 15-min slope, own automatic IOB, 30-min unexplained glucose change,
   entered carbs at a TDD carb ratio; TDD and background rate learned, nothing user-set but limits). Replay, 35
   donors × 28 d: ~12 TIR below gr's needs dial at equal t<70. Additive sim (current reference, rc_own / gb_own /
   night_pro / uls / ex_sat 0.1; 112 people × 14 d, seed0 1000), at ×0.9: TIR 72.4, t<70 2.37, t<54 0.44, 44.7
   U/day; against gr's dial (σ-band k 1.0 flat: the twins have no σ5 baseline) **+3.4 TIR [+2.2, +4.9] at equal t<70,
   +2.4 [+1.5, +4.5] at equal t<54** (true glucose +3.1 / +2.3); against stock Loop +4.6 / +3.4. At the TDD of
   Loop ×1.1 it has more TIR and fewer lows. 20 % of people lose TIR, 49 % gain t<54; worst person +1.3 points t<54.
   The surrogate's ×1.0 and up, and both adaptive-scale forms, leave the dial's range on the lows side. Caveats:
   traits were read from Loop's delivery in the same 14 days (the simulated people are stationary, so this stands
   in for history, but it is not held out); the additive sim is known to reward added insulin more than the field
   (memory: response by control level) and the surrogate adds ~2.5 U/day. The ICE generator decides between them.
   `runs/2026-10-30-reduction-additive/` (`run_loop.sh`, `run_gr.sh`, `run_surr.sh`, `traits.py`, `score.py`,
   `score_gr.txt`).
7. **The ICE generator sides with the additive sim: the settings-free surrogate beats gr's needs dial at equal
   lows, on both trainings (2026-10-30).** Same surrogate as lesson 6 (TDD and background rate from the 14 days
   before each held-out window, ×0.9 / ×1.0), hands-off regime (no entries, no user boluses), 163 donors × 28 d,
   trainings v32oc{0,1}TcB2FGUCGLBGGSKaLK; gr dial = needs ×0.95–1.25 (the surrogate's lows lie past ×1.05, so the
   dial had to be extended to read the gap). At ×0.9: TIR +3.3 / +2.8 against gr ×1.0, t<70 +0.48 / +0.19, t<54
   +0.17 / +0.07 (training 0 / 1; gr t<54 baselines 0.54 / 0.38, guard lines ×1.26 / ×0.88), insulin within 1 %
   of gr's. **Against the dial: +1.4 TIR [+0.4, +2.3] / +1.9 [+0.9, +2.9] at equal t<70, +1.0 [−0.1, +2.2] / +1.4
   [+0.3, +2.5] at equal t<54**; true glucose identical. ×1.0, training 1: +2.4 [+1.6, +3.2] at equal t<70; on
   training 0 its t<70 (3.38) is just past ×1.25 (3.31). Per donor at ×0.9: 52–54 gain more than 5 TIR, 12–15
   lose more than 5; the losers are under-dosed, not over-dosed (i181: mean 181 vs 152 mg/dL, fewer lows, same
   insulin; i043 likewise) — the TDD-rule ISF is too weak for them. So two of three tools, including the one with
   the best record on change (memory: replay predicts change), say the surrogate is better than Loop at matched
   lows; replay's −12 is most likely its known bias against timing that departs from the field. Scale of the
   claim: ~+1.5–2 TIR on the generator, +3.4 on the additive sim. `runs/2026-10-30-reduction-gen/` (`spr.sh`,
   `r2/r2_run.py` arms sx_bh090/100, gr_pn095..125; jobs 57, 58), scored by `analysis/reduction/gen_score.py`. Engine: the run dir's `loop-eval-ec` (branch build before b06edb5e);
   reruns go through `scripts/gen/gen.py` with `arms.py` on frozen `~/frozen/a64013d`, which reproduces i090's scores
   exactly for gr_p0 and sx_bh090.
8. **The under-dosed people were a background-rate offset; an adaptive background rate fixes it (2026-10-30).**
   i181 (−21.6 TIR against gr on training 0) ran 30–40 mg/dL above gr around the clock, overnight included, on the
   same insulin: with the background rate b below the person's need, insulin that only covers that need counts as
   correction on board, and with no integral action glucose settles high. Fix: let the adaptive scale act on b only
   (ad_basal 1, ad_isf 0 — strengthening the ISF is what stacked IOB in replay, lesson 4), integrating glucose
   against a set point, 3× faster below 80, b clipped to [0.5, 2]× its pre-window value. Generator, 163 donors,
   both trainings (0 / 1): set point 150 lifts the gap against gr's needs dial to **+2.7 [+1.9, +3.7] / +2.1 [+1.1,
   +3.1] TIR at equal t<70 and +2.4 [+1.4, +3.5] / +1.4 [+0.4, +2.5] at equal t<54** (fixed b: +1.4 / +1.9 and
   +1.0 / +1.4); people losing more than 5 TIR 10 / 9 (fixed b 12 / 15), i181 −2.9. Set point 130: +6.8 / +7.1 TIR
   against gr ×1.0, nobody loses more than 5, but t<70 3.88 / 3.24 lies past gr ×1.25 (dial extension to ×1.5
   queued, job 62); half the gain changes nothing. `runs/2026-10-30-reduction-gen/g` (gen.py + `arms.py`, engine
   ~/frozen/a64013d; job 59).
9. **With the surrogate also sizing meal boluses, no step uses the person's settings, and the additive result
   holds (2026-10-30).** In both simulators a person's bolus is their ratio × the bolus calculator's
   recommendation, which was Loop's (schedules). own_manual answers the calculator from the surrogate's own need
   (carbs at 500/TDD + correction at the TDD ISF − net IOB, no application factor). Additive sim, same 112 people,
   ×0.9: TIR 72.0, t<70 2.34, t<54 0.41 (Loop's calculator: 72.4 / 2.37 / 0.44); against gr's dial **+3.1 [+1.8,
   +4.7] TIR at equal t<70, +2.4 [+1.4, +5.1] at equal t<54** (true glucose +3.3 / +2.2). Meal boluses get smaller
   (9.3 vs 11.0 U/day manual), automatic dosing covers the rest; worst person's t<54 rise +1.07 (was +1.34). The
   generator runs hands-off, so it does not test this. `runs/2026-10-30-reduction-additive/s_om090` (engine
   ~/frozen/9f6bb0c, `flags_s_om090.json`, `REF=gr score.py`; job 60).
10. **Loop's needs dial flattens out where the adaptive surrogate keeps gaining; every set point beats it (2026-10-30).**
   Generator, 163 donors, gr extended to insulin needs ×1.35 / ×1.5: Loop's TIR stops rising past ×1.25 (training 0:
   71.3 → 71.4 → 70.9 while t<70 climbs 3.3 → 4.4), so no needs setting reaches the surrogate's TIR. Gap at equal
   t<70 / equal t<54, trainings 0 / 1: set point 150 +2.7 / +2.1 and +2.4 / +1.4; **140 +2.5 [+1.8, +3.3] / +2.3
   [+1.5, +3.2] and +2.4 / +1.9**; 130 +3.5 [+2.8, +4.4] / +2.8 [+2.1, +3.5] and +3.5 / +2.8. People losing more
   than 5 TIR against gr ×1.0: 10 / 9, 4 / 2, 0 / 0. Set point 130 sits at Loop-×1.35 lows (t<54 1.07 / 0.74 vs
   0.54 / 0.38 at gr ×1.0), so the set point is an operating-point choice along a curve that lies above Loop's;
   140 is the default candidate (t<70 +0.9 / +0.8 vs gr ×1.0). Half gain (130h) changes nothing. `runs/2026-10-30-
   reduction-gen/g` (job 62; training 1 rescored by hand after `gen.py`'s `os.nice` raised EPERM under the queue).
11. **On the additive sim Loop's needs dial keeps rising, and the adaptive rate is movement along it, not lift (2026-10-30).**
   gr to ×1.5 on the additive sim (112 × 14 d, same binary as gr..gr110): TIR 72.5 / 73.6 / 74.5 at ×1.25 / 1.35 / 1.5,
   no plateau (the generator plateaus past ×1.25, lesson 10). Surrogate with own meal boluses, gap at equal t<70 /
   equal t<54: fixed rate ×0.9 +3.1 / +2.4; adaptive set point 150 +3.0 [+1.2, +4.7] / +0.6 [−1.0, +3.0]; 140 +3.0
   [+1.4, +4.6] / +2.0 [+0.8, +3.9]; 130 +2.5 / +2.3. So the beds agree the surrogate sits ~2–3 TIR above Loop at equal
   lows, but disagree on what adaptation adds: on the generator it raises the gap (+1.4/+1.9 → +2.5/+2.3 at 140), on
   the additive sim it does not, and at set point 150 its t<54 efficiency is no better than Loop's. v01041 is the
   worst t<54 rise in every adaptive arm (+1.8 to +2.1; true +3.1 to +3.6) — to look at. `runs/2026-10-30-reduction-
   additive` (job 64; `REF=gr score.py`).
12. **A low brake on the adaptive rate gives Loop's lows with ~4 more TIR on both simulators (2026-10-31).**
   The adaptive rate integrates mean glucose, so for a high-variability person (additive v01041: mean 190 under gr,
   yet t<54 0.73) it climbs to its 2× clip while lows keep coming (t<54 2.32 at set point 140); weighting lows 10×
   instead of 3× barely helps (1.65). `ad_brake_h`: the scale may not rise for N hours after any glucose < 70.
   Set point 140, own meal boluses on the additive sim; TIR / t<70 / t<54 against gr ×1.0, and gap at equal t<70 /
   equal t<54:
   additive (gr 68.7 / 2.30 / 0.38): brake 6 h 73.9 / 2.60 / 0.51, +3.8 / +2.7; **12 h 72.4 / 2.34 / 0.42, +3.5
   [+1.9, +5.4] / +2.6 [+1.1, +5.0]**; 24 h 70.9 / 2.04 / 0.37, +4.2 / +3.4 (61 % of draws inside the dial).
   generator, training 0 / 1: **12 h TIR +4.2 / +3.8, t<70 +0.22 / +0.28, gap +3.0 [+2.2, +4.0] / +2.5 [+1.5, +3.4] at
   equal t<70, +2.8 / +2.1 at equal t<54**; 24 h TIR +3.0 / +2.3 at Loop's t<70 (−0.08 / −0.01), gap +3.4 / +2.4.
   People losing more than 5 TIR rise with the brake (additive 2 → 5 → 10 for none / 12 h / 24 h; generator 4 / 2 →
   5 / 8 → 7 / 12), people with t<54 up more than 0.5 fall (additive 24 → 11 → 8); v01041 t<54 0.38 at 12 h. 12 h is
   the default candidate. Code 56da70b; `runs/2026-10-30-reduction-additive` (s_ab140b*, job 66),
   `runs/2026-10-30-reduction-gen/g` (sx_ab140b, b12, k; jobs 66; gen.py run with os.nice disabled — it raises EPERM
   under the queue).
13. **Replay still disagrees with the adaptive surrogate, and broadly, at Loop's own insulin (2026-10-31).**
   36-donor subset (35 scored; i202 fails on both new arms), ×0.9, set point 140 as on the generator: no brake TIR
   69.7 / t<70 6.9 / t<54 2.3, 12 h brake 66.2 / 4.6 / 1.28 (gr 70.0 / 1.77 / 0.41); TIR −0.4 and −3.8 against gr.
   With the brake, total insulin equals gr's (47.5 vs 47.2 U/day; automatic insulin within 1 % both in the 4 h after a
   meal event and outside it), yet both lows and highs rise: t<70 within 4 h of a meal event 0.73 → 1.94, outside
   1.04 → 2.66; >180 17.7 → 18.0 and 10.5 → 11.2. 30 of 35 donors get more lows; the top 5 carry 42 % of the excess.
   So replay penalizes how the surrogate times the same insulin, everywhere, not a few people or one context. That is
   the signature expected when the recorded glucose (shaped by Loop's timing) is kept and only dose differences are
   modelled, but it is not proven to be that. `runs/2026-10-30-reduction-ec/ab_cohort.txt` (batch.py arms
   tdd_pd_f090_bab140, _bab140b12; job 67; code 8545e57e).
14. **One set point serves either the tightly controlled or the variable people, not both (2026-10-31).** 12 h brake
   at set points 140 / 130 / 120. Generator, training 0 / 1: TIR +4.2 / +3.8, +5.5 / +5.5, +6.3 / +6.5 against gr ×1.0;
   gap at equal t<70 +3.0 / +2.5, +2.8 / +2.7, +3.1 / +2.5. Additive: 72.4 / 73.9 / 75.4 TIR (gr 68.7), gap +3.5 /
   +3.5 / +3.2. The gap holds; who pays moves. People running below 140 under gr: median dTIR −2.1 / −1.2 / +0.7
   (generator training 0; additive −1.5 / −0.7 / +0.1), and people losing more than 5 TIR fall (generator 5 / 0 / 0
   and 8 / 1 / 1; additive 5 / 2 / 1), while people with t<54 up more than 0.5 rise (generator 22 / 37 / 59 and 11 /
   23 / 39; additive 11 / 17 / 23) and the brake holds v01041 less well (t<54 0.38 / 0.62 / 1.12). A fixed set point
   pulls tight people up to it. Pre-window mean CGM predicts who they are (generator: r 0.5 with gr's mean; people with
   history below 140 have median dTIR −0.1 at set point 140, the rest +4.1), so the next arm takes a personal set point
   = pre-window mean clipped to [120, 140] (`tdd.bg_hat`; job 69). Runs: job 68.
15. **A personal set point from history improves on 140 everywhere, a little (2026-10-31).** 12 h brake, set point =
   pre-window 14-day mean CGM clipped to [120, 140]. Generator training 0 / 1 against set point 140: TIR +4.7 / +4.3
   vs +4.2 / +3.8 against gr ×1.0; t<70 +0.35 / +0.39 vs +0.22 / +0.28; gap at equal t<70 +3.1 [+2.3, +3.9] / +2.5
   [+1.6, +3.5], at equal t<54 +3.0 / +2.2; people losing more than 5 TIR 3 / 4 (was 5 / 8), people with t<54 up more
   than 0.5 unchanged (23 / 11 vs 22 / 11); tight people (gr mean < 140) median dTIR −1.0 / −1.0 (was −2.1 / −3.1).
   Additive (history = the same 14 days under stock Loop): 72.6 / 2.42 / 0.44, gap +3.3, losers 4 (was 5), tight
   people −1.0 (was −1.5). It needs no input beyond the history TDD already uses; it is the current default
   candidate. Tight people still lose about 1 TIR: the brake and the 40 % application factor, not the set point, now
   limit them. Jobs 69 (additive), 70 (generator; 3 donors without pre-window glucose left out).
16. **Under a per-person low budget the surrogate's lead shrinks to +1.3–1.7 TIR, and the t<54 line is what binds
   (2026-10-31).** Budget agreed with Pete: consensus targets per person (t<70 ≤ 4 %, t<54 ≤ 1 %), at most 5 % of people
   pushed over who were within them under gr ×1.0, generator as the deciding tool (its change predictions are
   field-sized; replay's low-side change would be scaled by its field coefficient, upper CI 0.41). Under gr ×1.0, 19 %
   / 10 % of people (training 0 / 1) are already over, almost all on t<54, so the rule is on people newly over.
   Generator, CGM, newly over (any / t<70 / t<54): best Loop setting inside 5 % is ×1.05 (TIR 69.4 / 69.8; 4.8 / 3.0 %);
   best surrogate inside is the 24 h brake at set point 140 (71.1 / 71.1; 4.3 / 1.8 %), so **+1.7 / +1.3**. The
   personal set point (72.8 / 73.1) has 8.0 / 5.5 % newly over, 3.7 / 4.3 % on t<70 alone, 7.4 / 4.3 % on t<54. With
   the budget on t<70 alone the best are personal set point / 130 + brake vs Loop ×1.05 / ×1.10: **+3.4 / +3.7**.
   Surrogates make people already over budget worse less often than Loop's dial at similar TIR (t<70 up > 1:
   1.8 / 0.6 % for the personal set point vs 12 / 7 % for gr ×1.25). Per-person 28-day t<54 is a few events and its
   change is not predictable per person (r ≈ 0.2), so the t<54 count carries much of the noise. `analysis/reduction/
   budget.py`; `runs/2026-10-31-reduction-budget/gen_budget.txt`.
17. **Under the agreed budget the personal set point is the candidate: +3.4 / +2.5 TIR over Loop's best setting
   (2026-10-31).** Pete: t<54 is a severity guard, individuals are not counted against it; the binding rule is t<70 ≤ 4 %
   per person with ≤ 5 % of people newly over. Generator, trainings 0 / 1: Loop's best inside is ×1.05 (69.4, 4.2 %
   newly over) / ×1.10 (70.6, 4.2 %); the only surrogate inside on both is the personal set point + 12 h brake (72.8,
   3.7 % / 73.1, 4.3 %), so **+3.4 / +2.5** (set point 130 + brake reaches 74.3 on training 1 but has 11 % newly over on
   training 0). Guards: population Δt<54 +0.12 / +0.10 against gr ×1.0 (Loop ×1.10: +0.14 / +0.09); people with t<54 up
   more than 1 point 6 / 1 (Loop ×1.10: 1 / 1), max +2.0 / +1.2. The six are high-mean people (gr mean 157–187) who
   take 1.0–1.4× the insulin and gain 2–14 TIR; i081 is the poor trade (t<54 0.44 → 2.47 for +3.4 TIR, and 2.29 under
   Loop ×1.25 too: a person whose lows answer strongly to any extra insulin).

18. **Against stock Loop (no guard + runway) the generator gap is +5.6 / +4.9 TIR at equal t<70** (job 340, hands-off,
   163 people; CI [+4.5, +6.7] / [+3.8, +6.2]); ΔTIR +5.1 / +5.1, Δt<70 −0.11 / +0.05, Δt<54 −0.01 / +0.03 against
   stock ×1.0, +1.3–1.4 U/d. gr's own lift over stock here is +0.4 / +0.8 TIR with fewer lows; its October runs
   reproduced bit-exactly. 23–26 % of people lose TIR against stock (worst i089, −6.9 / −9.2, with fewer lows). Run dir
   runs/2026-11-12-adaptive-stock (vs_stock_oc*.csv through gen_score.py). Additive sim: +4.6 [+3.0, +6.3].

19. **A learned day/night needs factor does nothing on the generator** (dn_k 1, adaptive.py c002e2c4, job 341; paired
   against job 339's adPg, 163 people). ΔTIR −0.04 / +0.12 with entries, −0.28 / +0.28 without (the two trainings
   disagree in sign); Δt<70 within ±0.06; insulin +0.5–0.6 U/d without entries (meals learned as need). Per-person
   ΔTIR ±2–9 either way, uncorrelated with the offline profile skill (|r| ≤ 0.18). Offline, a 14-day clock profile
   predicts the next day's meal-free need only 1.5 % better than flat (median; 23 % of people > 5 %), irregular sleep
   timing no worse. Not established: whether the generator carries a person's clock-dependent sensitivity at all; if
   it does not, it cannot reward the term. Run dir runs/2026-11-17-adaptive-daynight. Motivated by ns3, whose
   generator gap is −1.1 (entries) / −2.0 (no entries) with lows at 00–08 and highs at 12–18.

20. **(Old generator base: v32oc checkpoints, plant tree ice-cobt, before ice's 2026-11-13 per-person fit; ice reports level
   fidelity on the current base at r 0.88 / 0.79, slope 0.90 / 0.88, so the level argument below is superseded; the
   per-person-dial result is to be re-measured there, job 347.)** **Most of the generator gap is insulin moved between people; on each person's own dial the median gain over gr is
   about zero, and ns3 is typical (2026-11-17).** The gap in lessons 15–18 compares the pooled mean against one
   needs multiplier shared by everyone, so the candidate scores for sending more insulin to people running high and less
   to people running tight. Scored per person instead (the person's own gr dial ×0.95–1.50, the best TIR it reaches at or
   below the candidate's t<70; job 70's G runs), trainings 0 / 1: median gap −0.01 / +0.09, mean +1.1 [+0.5, +1.8] /
   +0.6 [−0.2, +1.4], half the people below zero. It grows with how high the person runs under gr: by gr mean BG
   135–150 / 150–165 / 165–180 / > 180 the median is −0.2 / −0.4 / +1.1 / +3.5 (training 0; training 1 −1.2 / −0.5 /
   −0.1 / +3.7). 20–23 % of people end with fewer lows than their whole dial reaches (ΔTIR −0.1 / −0.7 at Δt<70
   −1.0 / −0.9); no gap is defined for them, and the dial's slope suggests it would be positive. Against stock Loop's
   own dial the per-person gap stays positive (median +2.5 / +2.0, mean +3.1 / +3.0). Without entries (announce study,
   dial ×0.95–1.10 only, mostly extrapolated) the pooled gap is +2.5 / +2.3, but the per-person result is no clearer.
   Schedule shape does not predict who gains: day/night basal ratio, ISF ratio and their product |ρ| ≤ 0.17 with ΔTIR
   or Δt<70. The bands are the generator's: its gr mean correlates only 0.47 with the person's own field mean over the
   same 28 days (difference SD 26 mg/dL). Binned by field control instead, the gap against gr barely moves with how high
   people really run (field mean ≤ 140 / 140–155 / 155–170 / 170–185 / > 185: +1.3 / −0.5 / −0.2 / −0.2 / +3.5, training 1
   −0.8 / +0.4 / −0.3 / −0.3 / +0.6); against stock it rises gently (+2.4 → +3.3, +1.7 → +3.7). So the candidate gains on
   people who run high on the bed, which is not the same people as those who run high in life. ns3: gr mean 152 on its
   bed (TIR 71), field 179 / TIR 54.5 over Aug–Oct and 159 / 65.3 over 10-27 → 11-17 (gr, then gr2 + slow RC), so its
   bed makes it look better controlled than it is; gap −1.1 against its own dial. In replay
   it is in the tail, not alone there: ΔTIR −14.1 / Δt<70 +7.2 against the 35-donor subset's median −5.4 / +1.9 (10th
   percentile −13.1, 90th +6.2; lesson 13). Its hourly insulin matches the deployed arm's (38.7 vs 38.0 U/d), but about
   1.3 U more goes in 21–01 local, after the evening rise, and less at 12–13; t<70 at 00–09 is 16–27 % against ≤ 4.5 %.
   ns3 enters almost no carbs (COB ≈ 0), so every meal arrives as an unexplained rise. Run dir
   runs/2026-11-17-adaptive-perperson (pp2.py, perperson.py, shape.py).

21. **On ns3's replay no change to Loop Adaptive's timing moves the result (2026-11-17).** Python reference
   controller, parity with the in-process arm (TIR 52.19 vs 52.44, t<54 3.05 vs 3.07). The adaptive scale swings within
   the day on ns3 (m 0.97 at 10–18 local, 1.25 by midnight after evening glucose of 200–245, back by mid-morning), and
   the background rate follows it. Changes tried, each against the default candidate (TIR 52.2 / t<70 9.3 / t<54 3.05;
   deployed ×1.0 66.5 / 2.1 / 0.11):
   - scale learning from the trailing 24 h / 72 h mean (ad_win_h, swing 1.00–1.13): 51.7 / 8.6 / 2.30, 51.7 / 8.6 / 2.30;
   - ad_k / 3: 55.5 / 8.8 / 2.67;
   - positive RC only while rising (rc_rise_gate): 51.3 / 9.3 / 3.11;
   - application factor 0.6 on rises ≥ 1 mg/dL/min (af_rise): 51.2 / 9.7 / 3.37;
   - both: 52.0 / 9.8 / 3.78; both + 24 h window: 50.6 / 9.0 / 2.35.
   Every arm gives the deployed arm's insulin (38.4–38.8 vs 38.0 U/d) and the same shape: night t<70 17.7–22.4 % against
   1.3 %, > 180 at 12–24 55–63 % against 42 %. Per meal, timing differs by tenths of a unit; with fixed ICE and a night ISF
   of 72, about 0.35 U more on board after the evening moves the whole night 20–28 mg/dL down. ns3's replay is
   insensitive to how Loop Adaptive is designed, as the population replay was to every law, gain and cap (lesson 5), so it
   cannot rank these changes; the generator has to. Run dir runs/2026-11-17-adaptive-unann (jobs 342–344; code 2365af82,
   530bc161, all new parameters off by default and Swift fixtures unchanged).

22. **The replay body ran at ns3's scheduled ISF; a population ISF removes about a quarter of the penalty, not the
   penalty (2026-11-17).** `--candidate-infer-sensitivity`, used on ns3 and on the tier-A population replays, runs the
   body at the person's scheduled ISF (ns3 51–90 over the export, 72 / 67 / 51 now) times an inferred m(t) (ns3:
   m > 1 at 23–25 % of steps, mean 1.65 there, cap 2). With the body at a flat 55.3 mg/dL/U instead (`--patient-isf`,
   the ISF yardstick's start rule 1870 / TDD), Loop Adaptive against deployed ×1.0 is:

   | Body ISF | ΔTIR | Δt<70 | Δt<54 |
   |---|---|---|---|
   | scheduled × m | −14.1 | +7.2 | +3.0 |
   | flat × m | −12.5 | +6.5 | +2.4 |
   | flat, no m | −10.3 | +5.8 | +2.1 |

   With ad_win_h 24 the last row is −10.4 / +4.7 / +1.4. The deployed dial barely moves (×1.0 66.4–66.5 TIR in all
   three; the identity holds). Night t<70 is still 16–19 % against 1.7 %. So the scheduled ISF is a part of ns3's replay
   loss, and the rest is not explained by the body's ISF. Job 345, runs/2026-11-17-adaptive-unann/pisf.

23. **With a calculated body ISF the population replay verdict barely moves (2026-11-17).** Lesson 13's 35-donor
   subset, the same binary and arms, with one change: `--patient-isf` = the yardstick start rule from pre-window TDD
   (per donor 30–81 mg/dL/U; calculated / scheduled median 0.98, 10–90 % 0.59–1.29), m(t) kept on top. The gr dial
   is nearly unchanged (×1.0 70.0 → 69.8 TIR, t<70 1.77 → 1.94). Loop Adaptive (set point 140, 12 h brake) against gr
   ×1.0: ΔTIR −3.77 [−6.5, −0.9] → −3.12 [−5.8, −0.3], Δt<70 +2.84 → +2.42, Δt<54 +0.87 → +0.67. The per-donor change
   has median −0.1 TIR and follows the ratio (Spearman −0.54): where the schedule is much weaker than the calculated ISF
   (i054, i165: 80–95 against 32–40) the penalty shrinks by about 6 TIR. Replay's penalty on timing that departs from the
   field remains; the body's ISF is a small part of it. Job 346, runs/2026-11-17-adaptive-replay-pisf
   (per_donor_sched_vs_calc.csv). i202 fails on every arm, as before.
   i195's calculated ISF (81) came from a TDD that averaged in pre-export days with basal and no boluses; the engine's
   default (simulator b0e300dd: gap-filled, days with ≥ 22 h of dose records) gives 42, near its schedule of 40. Without
   i195 the shift is −3.54 → −3.01 TIR, Δt<70 +3.01 → +2.72, so the conclusion stands.

24. **Every Loop Adaptive generator result from lessons 7–20 is on the old base (2026-11-18).** Jobs 70, 336–341 ran gen.py's
   defaults (GEN_DATA gen-v32, ICE_TREE ice-cobt, each donor's deployed regime). Ice's base since 2026-11-13 is the per-person
   fit (GEN_DATA gen-v32-ifit2, PLANT_BASE_IOB_OWN=1, PATIENT_INSULIN_GAIN=1.25, plant_pss); frontier rebuilt the gr2 dial on
   it (job 351, regime ab for everyone, entries off / on). On it, per-person mean BG tracks the field at r 0.88 / 0.79,
   slope 0.90 / 0.88 (ice, 268 edit-pool people; measured-ICE replay through the plant r 0.95, slope 1.04), against r 0.50 /
   0.63, slope 0.45 / 0.55 on the old base (lesson 20). Known costs of the new base: absolute t<70 reads high (median 2.5 /
   2.1 vs field 1.1) and Δt<70 is about 1.7× the field's in both directions. Rerun staged: runs/2026-11-18-adaptive-ifit2
   (job 347).

25. **On the current generator base Loop Adaptive beats the gr2 dial, and more so per person (2026-11-18).** Job 347:
   166 pilot donors, trainings oc0 / oc1, against frontier's gr2 dial (job 351, ×0.85–1.30), arms adPg (in-process,
   c48eaa05) and adPw (ad_win_h 24). Against gr2 ×1.0:

   | | ΔTIR | Δt<70 | Δt<54 | pooled gap @t<70 |
   |---|---|---|---|---|
   | no entries, oc0 / oc1 | +6.0 / +5.5 | +0.24 / +0.20 | +0.06 / +0.07 | +4.6 / +4.1 |
   | entries, oc0 / oc1 | +3.9 / +3.8 | −1.03 / −0.97 | −0.43 / −0.40 | below the dial's lowest t<70 |

   Per person, against the person's own dial at no more t<70: median +1.9 / +1.1 without entries (27 / 35 % below 0),
   +2.0 / +2.3 with entries (defined for half: the other half sit below their whole dial on t<70, at median ΔTIR +1.0).
   The gain follows how high the person runs under gr: median by gr mean ≤135 / 135–150 / 150–165 / 165–180 / >180 is
   +0.4 / −0.2 / +1.3 / +2.1 / +7.1 (oc0, no entries), and oc1 has −1.5 in the tightest band. The 24 h window (adPw)
   changes nothing that matters. Worst cases: i087 with entries −12 to −18.5 TIR (Δt<70 +2.8 to +5.0), i089 without
   −7 to −8.5. Lesson 20's "per-person gap about 0" was the old base. On this base the generator and replay disagree in
   sign for high runners (ns3's replay −14 TIR, lesson 22). The base reads Δt<70 about 1.7× the field (lesson 24), so
   the low-side deltas are likely overstated in both directions. runs/2026-11-18-adaptive-ifit2 (score_all.txt).

26. **On ns3's rebuilt bed Loop Adaptive falls short of the gr2 dial, but by little (2026-11-18).** Ice's ns3
   enrolment on the current base (fresh export, fit 09-22 → 10-20; held-out 10-20 → 11-17, where the bed reads mean
   161 / 152 and TIR 66 / 67 against the field's 157 / 66). Job 417: two trainings × 10 seeds. Gap at Loop Adaptive's t<70
   on the gr2 dial (paired seed bootstrap): −3.2 [−4.2, −2.1] without entries, −1.7 [−3.1, −0.4] with them. At ×1.0 the
   trainings split (ΔTIR +2.5 / −2.0 off, +2.6 / −2.8 on), and both put Loop Adaptive's t<70 higher (+1.0 / +0.6 on
   average). Their current setup (slow RC schedule feed, recorded settings) sits above the gr2 dial: +0.8 [+0.1, +1.5].
   In this window ns3 runs at 158–160 under gr2, not above 180: their Aug–Oct mean of 179 predates the 10-27 settings
   change. The pool's median for the 150–165 band is about +1, with about 30 % of people below 0, so ns3 is a low
   case but not an outlier. Replay gives the same sign at four times the size (−14, lesson 22), which fits replay's
   known overstatement of change. runs/2026-11-18-adaptive-ns3-ifit2 (summ.py).
   Lessons 25 and 26 are on plant_pss with a flat ×1.25 insulin gain. Since ice ee9ebdbb (ice LESSONS 225, 2026-11-20) the
   base ramps that gain to 1.0 between 160 and 90 mg/dL (plant_pss_glo), which brings Δt<70 from 1.7× to 1.4× the field;
   neither run has been repeated on it.

27. **On the glo base ns3's gap widens slightly (2026-11-20).** Lesson 26 rerun with ice's low-side gain ramp (plant_pss_glo,
   ×1.25 → 1.0 from 160 to 90 mg/dL), everything else equal (job 424). Gap at Loop Adaptive's t<70 on the gr2 dial:
   −3.7 [−5.0, −2.3] without entries, −2.8 [−4.2, −1.4] with them (was −3.2 / −1.7). Their current setup is now level with
   the dial: +0.1 [−0.6, +0.9] (was +0.8). Every arm's t<70 rose about 0.6 points on this bed (gr2 ×1.0: 2.89 → 3.50,
   entries off), the opposite of the drop ice expected; TIR fell by 0.5–1. Loop Adaptive's extra t<70 over gr2 ×1.0
   stays about +1.0 / +0.65. runs/2026-11-20-adaptive-ns3-glo.
   With PATIENT_INSULIN_GAIN_BG_POS=1 (the fade applies only to insulin above the typical rate; job 426: gr2 ×1.0, Loop
   Adaptive, current setup, entries off / on) the rise is gone: gr2 ×1.0 t<70 2.89 / 3.50 / 2.85 (plant_pss / glo /
   glo + pos), their current setup clean t<70 2.73 / 3.19 / 2.53 against the field's 0.89, and TIR back to the plant_pss
   values within 0.4. Loop Adaptive against gr2 ×1.0 on glo + pos: ΔTIR +0.2, Δt<70 +0.9, as on plant_pss (+0.25, +0.96).

28. **On ice's final base the pool result holds (2026-11-23).** Lesson 25 rerun on GloPos (plant_pss_glo, gain ×1.25 →
   1.0 from 160 to 90 mg/dL on above-typical insulin only, PATIENT_INSULIN_GAIN_BG_POS=1; ice's base from 2026-11-20).
   Job 433: 163 scored donors, trainings oc0 / oc1, adPg, against frontier's gr2 dial on the same base (job 432,
   ×0.85–1.30). Against gr2 ×1.0:

   | | ΔTIR | Δt<70 | Δt<54 | pooled gap @t<70 |
   |---|---|---|---|---|
   | no entries, oc0 / oc1 | +6.0 / +5.5 | +0.23 / +0.17 | +0.07 / +0.06 | +4.5 [+3.3, +5.9] / +4.1 [+2.9, +5.4] |
   | entries, oc0 / oc1 | +4.0 / +3.7 | −0.55 / −0.52 | −0.12 / −0.11 | +7.2 [+5.2, +8.8] / +7.7 [+5.9, +9.1] |

   The no-entry row matches lesson 25 within 0.5. With entries the dial now reaches Loop Adaptive's t<70, so the pooled
   gap is defined. Its t<70 lead over gr2 ×1.0 has halved (−1.0 → −0.5), because the base no longer lengthens lows
   under suspension. Per person, against the person's own dial at no more t<70: median +1.3 / +0.8 without entries
   (32 / 38 % below 0), +1.6 / +1.8 with entries (defined for 105 / 92; the rest sit below their whole dial on t<70).
   The gain still follows how high the person runs under gr: median by gr mean, no entries, oc0 is −0.5 / −0.4 / +1.1
   / +1.9 / +7.0 (≤135 … >180), so the tightest two bands are at or slightly below 0. Worst cases: i087 with entries
   −14.5 / −10.1 TIR (Δt<70 +5.2 / +4.4), and i089 without −7 to −8. runs/2026-11-20-adaptive-glopos (score_all.txt).

29. **gr's guard and runway, ported into Loop Adaptive, add +0.3 / +0.4 without entries and +0.9 / +1.2 with entries
   at equal t<70 (2026-12-01).** Ports in adaptive.py 632abacd, off by default (fixtures unchanged): the volatility band
   guard-only with gr's COB gate (its banded forecast feeds the stop at the suspend threshold, the 30-min stop of the
   temp and a cap on the automatic bolus; dose size reads the unbanded forecast), the post-low RC cut (×0.3 for 720
   min), and the runway (fraction 0.7, G ≥ 150, COB fade 20 g, lowered aim for need and the temp taper). Job 466:
   GloPos, 163 donors, the Python reference for every arm (its baseline reproduces job 433's in-process adPg: +4.48 /
   +7.18 on oc0). Pooled gap over the gr2 dial at equal t<70, oc0 / oc1:

   | | no entries | entries |
   |---|---|---|
   | Loop Adaptive | +4.5 / +4.1 | +7.2 / +7.7 |
   | + runway | +4.6 / +4.4 | +7.7 / +8.6 |
   | + guard | +4.8 / +4.2 | +7.5 / +7.7 |
   | + both | +4.8 / +4.5 | +8.1 / +8.9 |

   Paired against Loop Adaptive, both ports: ΔTIR +0.98 / +1.12 (Δt<70 +0.14 / +0.12) without entries, +0.62 / +0.75
   (Δt<70 −0.04 / −0.05) with. The runway carries the TIR: without entries it gives +1.3 U/d and buys its TIR with
   lows (mostly a move along the dial); with entries it adds +0.65 / +0.84 at no change in t<70. The guard alone moves
   TIR by ±0.1 and trims t<70 by 0.01–0.05. Per person, both ports: 34–53 % gain more than 1 TIR, 6–9 % lose more than
   1 (worst i129 −3.5 with entries), t<70 up more than 1 for ≤ 1 %. The differences are inside each gap's interval;
   they repeat on both trainings and in the pairing. With entries the GR arm sits partly below the dial's lowest t<70
   (gap in range in 66–91 % of draws). runs/2026-12-01-adaptive-gr (score_oc0.txt, score_oc1.txt).
   **Additive sim agrees, more strongly** (job 468, 112 people × 14 d, same per-person params as s_abPb12 plus guard 1;
   adaptive.py 632abacd through the external controller): TIR minus the gr dial's at the arm's own t<70 is +3.3
   [+1.6, +4.9] for Loop Adaptive, +3.3 with the runway, +3.5 with the guard and **+4.7 [+3.2, +6.1] with both**. Paired
   against Loop Adaptive, both ports give ΔTIR +1.20 (median +1.41) at Δt<70 −0.04, Δt<54 +0.02, +0.7 U/d; the runway
   alone +0.89 at Δt<70 +0.18. Here the two combine: the guard holds back the lows the runway alone adds. Per person
   59 % gain more than 1 TIR, 19 % lose more than 1 (worst −10.2; per-person noise on this bed is about 2.3 TIR SD),
   t<70 up more than 1 for 6 %. runs/2026-10-30-reduction-additive (score_gr_ports.txt, run_gr_ports.sh).
   **Swift port** (LoopAlgorithm 6ecbce0, LoopEval bf9e7038; params pl_rc / band_k / rw_f in --candidate-loop-adaptive):
   parity fixture guard_runway within 1e-15 of the reference; on the generator (i001–i003, oc0) in-process equals the
   Python reference to every digit with the ports on, and equals job 433's c48eaa05 with them off.
30. **gr's guard + runway values are a flat optimum for Loop Adaptive; keep them (2026-12-02).** One-setting sweep
   around gr's values (runway fraction 0.4 / 1.0, runway start 130 / 170, band gain 0.5 / 1.5, post-low RC cut ×1 / ×0)
   on the generator, GloPos, training 0, 163 donors, engine bf9e7038 on pete-simbox (job 474; its baselines reproduce
   the Mac's job 466 within 0.05 of gap). Gap over the gr2 dial at equal t<70, no entries / entries: off +4.5 / +7.2, gr's
   values +4.8 / +8.1, every variant +4.6–4.8 / +7.8–8.6. Paired against gr's values every change is within ±0.3 TIR;
   weakening the runway (0.4, or from 130) or dropping the post-low cut costs 0.1–0.3, and the best variant (runway 1.0,
   entries: ΔTIR +0.04, Δt<70 −0.05, Δt<54 −0.03) is noise-sized on one training. Pete chose gr's values, so Loop
   Adaptive and LoopAlgorithm share one definition of guard + runway. runs/2026-12-02-adaptive-tune (score_oc0.txt).
31. **Per-person Loop Adaptive leads on the replay default body and holds the per-regime guard at g 1.20; the
   equal-lows point misses the guard by a hair (2026-12-08 … 12-14).**
   - **Per-person scale.** s_i = clip(g · m_i, 0.5, 1.6), with m_i = exp(0.2 (p_tir − 74.58)/13.78 − 0.2 (p_t70 −
     1.944)/3.071). p_* is the person's CGM over the 14 days before the window, and m = 1 without it. It was picked
     offline on donor half A (+1.5 vs slow RC on held-out half B) and confirmed by replay.
   - **Bodies.** On the v35 broad bed (1,018 scored, `weights_cal`), each arm is placed at stock's t<70. Per-person minus
     gr2 + slow RC B:
     - v3 curve body (job 706, engine 9cc8f7bf): +1.68 own entries, but 5.5 % newly over 4 %, which fails the guard.
     - Trigger body (job 707, 8dec4600; E77 481d7fa8): +5.83 [+5.05, +6.75] own, +4.55 [+3.63, +5.44] none.
     - ICE generator (job 720, ifit2 oc0/oc1): +2.3 to +3.7, guard passes.
     Replay's TIDEPOOL-299 judged the trigger body right-sized, so the replay figure is the headline.
   - **Strata** (job 707, `strata.py`). Every engagement stratum gains: own entries <4 boluses/day +7.0, ≥4 +4.5.
     Lows move: with own entries, per-person adds t<70 and t<54 for people who bolus less or have few settings, and takes
     them from bolusers with many settings. Settings=none (97) reaches 6–7 % newly over 4 %, against 2–3 % under slow RC.
   - **Settings=none diagnosis.** No scale rule helps, tested offline on the ad/adp curves: m = 1 gives 9.9 %; m ≤ 1, m cap
     and s cap give 7.2 %; a global g gives 5.8 %. All 5 people already have m < 1, and 2 of them cross 4 % under slow RC
     too. In x243 and x305, Loop Adaptive gives more automatic insulin while bringing down highs, 1–3 h before a low:
     x305 3.9 vs 2.3 U in 3 h, 38.4 vs 31.5 U/day. Nearly all of it goes in with no entered carbs on board. The guard
     withholds in the last hour, but the tail carries into longer lows: minutes < 70 are 2,000 vs 1,350.
   - **Stress case, per-regime guard** (E78's job 722, plus job 782 for the full group on 2026-12-14 inputs):
     - At equal t<70, the full group needs g 1.300: stress 73.63 vs current Loop 65.94 (+7.69; the stop and partial groups are on the trigger files as they stood on 2026-12-11, the full group on those rewritten 2026-12-14, lesson 60), but the full group has
       5.03 % newly over 4 % (32 of 612), a hair past the guard.
     - At g 1.20 every regime holds (stop / partial / full newly over 4 %: 1.1 / 0.2 / 2.7 %), for +7.16.
     - Burden condition not met: central +8.04 against +7.22 with no entries.
   - **C74, band horizon 60 → 120 min** (job 783; ledger 211a2748, 9862a946). Newly over 4 % 4.6 vs 5.03 % in the full
     group (3 people), [−1.03, +0.43]; TIR +0.12. Noise-sized, and settings=none is unchanged. Not adopted; lesson 30
     stands.
   - **Open.**
     - The IOB cap (`iob_cap_h`) is the remaining lever for the insulin tail. It is Python-only, clamps output, and needs
       a Swift port plus Pete's push. It is parked: the guard already holds at g 1.20 (project, 2026-12-14).
     - i149's timing problem is parked: TIR 59 vs 77 on the same daily insulin, mean BG 169 vs 140.
     - **Timing-only hedge (hypothesis, not tested).** On the ICE generator (half entries, job 784), the stress mix's
       partial group sets the one setting: g 0.872 / 0.824 in the two trainings. It binds because of who is in it:
       31 people who run high and are rarely low (prior TIR 67, t<70 0.81). An equal-mean t<70 guard is tight for them,
       and the same people would bind with no entries at g 0.74. Their extra lows fall within 4 h after meals with no
       entry. Per such meal, Loop Adaptive's insulin total is the same as current Loop's (3.86 vs 3.87 U); it puts about
       0.2 U more into the first 0.5–1.5 h, and lows rise 2–3.5 h after the meal.
       The idea: a forecast change that only delays the response to an unentered rise, without cutting the total, might
       lower those lows without being a dial in disguise.
       - On LoopAlgorithm, frontier's IOB-cover hedge (job 574, `runs/2026-12-05-cover/lift.txt`, gr2 replay) lost to
         the needs dial in every arm (lift −0.5 to −8.2).
       - On Loop Adaptive it needs a change in the LoopAdaptive module, or a test through the Python `adaptive.py`.
       - Not run (project, 2026-12-15). Evidence: `runs/2026-12-15-adaptive-partial/` (`who_binds.txt`, `scale_who.txt`,
         `ctx_lows.txt`, `ctx_partial.txt`, `unentered_timing.txt`).
   - runs/2026-12-11-adaptive-trigger-v35 (`score_main.txt`, `strata_main.txt`, `fix_main.txt`),
     runs/2026-12-14-adaptive-stress (`stress_v37.txt`, `stress_measured.txt`, `score_full.txt`, `traces/`),
     runs/2026-12-11-adaptive-gen-pp (`score_gen.txt`; on the NAS).

32. **Who loses TIR under one-setting Loop Adaptive is the same kind of person on all three bodies, and it is not the m rule
   (2026-12-15).** Loser = own-entry CGM TIR more than 2 points below current Loop's at each body's one setting: replay E78
   g 0.837, generator E84 g 0.872 / 0.824, additive E86 g 1.08.
   - **How many:** 19.9 % on replay (weighted, worst −31.8), 13.5 % / 21.5 % on the generator (worst −10.3 / −13.2),
     18.8 % on additive (worst −12.0).
   - **Who:** people current Loop already runs tight and somewhat low. Current Loop's TIR for losers is 77.7 / 85.4 / 83.4 /
     76.2, against 65.6 / 76.9 / 78.2 / 69.0 for the rest. Their t<70 is 4.1 / 2.5 / 2.3 / 3.3, against 1.2 / 1.7 / 1.3 /
     1.3. The share losing rises with current Loop's TIR: 3–9 % in the lowest tercile, 26–37 % in the highest. Spearman of
     the TIR change with current Loop's TIR is −0.51 to −0.63, and with its t<70 −0.40 to −0.67.
   - **What happens to them:** Loop Adaptive gives them about 11 % less insulin than current Loop (delivered ratio 0.88–0.89
     on the generator and additive; the rest get 0.97–1.07). Their t<70 falls by 1.0–1.5. Nearly all of them trade TIR for
     fewer lows: worse on both is 0.6–2.7 % of people.
   - **Not m:** losers' m (0.83–0.94) and scale s match the rest's, and the TIR change is uncorrelated with m (Spearman −0.22
     to +0.02). For these people the TIR and t<70 terms of m roughly cancel.
   - **The same donors:** replay and the generator share 146 i-donors. A replay loser is a generator loser with probability
     0.38 / 0.52, against a base rate of 0.13 / 0.21, and the per-donor TIR changes correlate at +0.61 / +0.66.
   - **Reading:** Loop Adaptive's level sits below current Loop's for people whose own settings run them tight. They gain
     safety and give up TIR. A fix would have to raise their level without giving back the lows; m as written does not
     separate them.
   - **At matched lows they are down about a point, not five.** Current Loop's needs dial read at each loser's Loop
     Adaptive t<70 gives a median of −0.6 on replay. Against gr2's dial on the generator it is −1.2 / −2.0. Most matched
     points lie below the dial's grid (×0.75–0.80) and are extrapolated. Everyone else is +2.3 to +4.5 at matched lows.
     Project, 2026-12-15: a trade the vision allows, left as is until an input separates these people.
   - **Unscaling the background (E87) removes the dial's lever on it.** The background rate was set to the history median
     without g or m. At matched lows that is a better curve on additive: losers −0.55 → +0.04 to +0.84, everyone else
     +3.1 → +3.4 to +3.9. But lowering g no longer lowers the insulin floor, so the stop and partial groups pick up lows that
     no setting removes. No one setting holds the guard, and the number of losers does not fall. A losers fix has to act
     through what the dial scales.
   - runs/2026-12-15-adaptive-losers (`losers.py` → `losers.txt`, `matched.txt`, `gap_shape.txt`), no new runs; E87 in
     runs/2026-12-15-adaptive-additive.


33. **"Partial binds" holds firmly only on the generator (2026-12-15).** Over one_setting's 300 resamples for one-setting
   Loop Adaptive, how often each group binds:
   - **Generator** (31 people in partial): partial binds in 86 % / 84 % of resamples.
   - **Replay E78:** a three-way tie. No entries 37 %, partial 37 % (its rows carry the thinning artifact), stop 25 %; their
     own placements lie within 0.02 of each other.
   - **Additive** (21 people in partial): partial fails at every g in 40 % of resamples, and no setting exists in 42 %.
   On replay a mechanism has to lift no entries and stop as well as partial. GOALS now asks for group size, counts and
   binding frequency wherever a small group binds (4f849c33). runs/2026-12-15-adaptive-partial (`bind_stability.txt`).


34. **A clean sub-second reading can mean two unrelated things; say which one you have (2026-12-16).** The two-phase
   decision write (TIDEPOOL-317) duplicates a cycle's row, so anything scored per cycle over-weights the affected
   periods. The screen for it is the share of sub-second decision steps, and on E89's two beds it reads near zero on
   both — for opposite reasons:
   - **The tester bed at v41: 0.00 % because the defect was fixed.** At v35 g039 carried **46.00 %** sub-second steps
     (median step 286.2 → 299.9 s at v41); g007 3.15 %, g031 1.03 %, g006 0.94 %. Scored per cycle on the v35 export,
     g039's affected periods would have carried close to double weight, inside a result whose whole claim is the
     per-person spread.
   - **ns3: 0.000 % because Nightscout cannot store one.** `created_at` has one-second resolution, so a sub-second pair
     is unrepresentable. The measure is not evidence about ns3's cadence; it is a statement about the field widths.
     ns3's duplication shows up a decimal place over instead — the minimum step is exactly 1.000 s, and **41.7 %** of
     steps in the deployed-B era are ≤ 5 s.
   A screen carried to a second bed states the resolution and the population it was calibrated on (GOALS b7b14875).
   The corollary here is narrower and worth keeping separate: **a pass and an inapplicable both print as a pass**, so
   two beds reading zero is not two beds corroborating each other. Measured by replay on the v35/v41 exports; ns3 side
   from runs/2026-12-16-adaptive-ns3-b (`subsec.py` → `subsec.txt`).


35. **To test the rescue-carb confound, match against the field's own severe lows — not its carb table (2026-12-16).**
   E89 part 1 found Loop Adaptive's severe lows on ns3 no more frequent than the dial's but longer (13.9 → 17.5 min
   mean at equal t<70). AGENTS.md's trap says that is also the exact signature of the inherited rescue: a
   counterfactual carries the person's real rescue carbs at the times they were eaten, so a candidate whose lows land
   away from the field's has nothing to end them. Two instrument errors on the way to measuring it:
   - **Carb entries cannot locate rescues on a person who does not log them.** ns3 has 16 carb entries in the 42-day
     window and 133 in the whole export; an unannounced rescue reaches the replay only through ICE, so there is nothing
     in the carb table to match against. Use the field's own episodes. This generalises to every donor who rescues
     without logging, which on this pool is most of them.
   - **The field's sub-70 episodes are too common to discriminate.** 55 of them over 42 days at a 30-minute tolerance
     matched *every* candidate episode — a screen whose floor exceeds the quantity cannot return a displacement, so a
     clean match is not evidence of one (same family as lesson 34). The field's **sub-54** episodes (19) at 15 minutes
     discriminate.
   **Result, as a bound and not an estimate:** of +85 min excess time below 54, **+55 min sits in candidate episodes
   displaced from every field sub-54 low and +30 min where the rescue is inherited** — on **2 displaced episodes
   against the dial's 1**. 65–82 % across pairings is the ratio two small integers produce; the claim is *most of the
   extra time is artifact, on a count too small to say how much*.
   **What survives every check: depth.** Within the rescue-present class the candidate's mean nadir is **43.3 against
   47.7 mg/dL**. Arm against arm, both counterfactual, so the CGM 40-floor and compression lows are common-mode and
   cancel; and the class is defined by the rescue being present, so displacement cannot produce it. One person,
   16 against 18 episodes. runs/2026-12-16-adaptive-ns3-b (`rescue.py` → `rescue.csv`).


36. **Caution about size is not caution about validity; write them as two sentences (2026-12-16).** Lesson 35's depth
   result — the candidate's severe lows run 43.3 against 47.7 mg/dL at the nadir — was first written as "the part I'd
   lead with on the low side". That hedge came from the sample (one person, 16 episodes against 18), but it reads
   downstream as doubt about whether the effect is real, which was the one thing not in doubt: the comparison is arm
   against arm with both arms counterfactual, so the CGM 40-floor and compression lows cancel, and the class is defined
   by the rescue being present, so displacement cannot reach it. **State validity flatly; state the sample as what
   bounds how far the result travels, not whether it holds.** The failure is general and it is cheap to make, because
   both sentences feel like the same caution while they are being written.

37. **An unplaceable arm is not a neutral arm, and a `None` guard does not catch a NaN (2026-12-16).** E89 part 2 places each
   Loop Adaptive arm on the person's deployed-needs dial at equal t<70; `place()` returns `None` when the arm's t<70 falls
   off the measured dial. Pandas stores that `None` as **NaN**, and the spread block guarded with `fv is not None` — which
   every NaN passes. The verdict then read `fv > 0`, false for NaN, so it fell through to the `gains` branch: **the first
   table printed "gain 0 / lose 5" with three unplaceable people silently counted as gains**, and the worst/best/median
   were NaN-poisoned beside them. One-line check: `x is not None and x == x`, the second clause being the whole point.
   The reporting half matters as much as the guard — **off the end of the dial has a direction, and here all of it was one
   way**: every unplaceable arm but g039's sat *above* the dial, meaning the candidate runs more lows than the reference's
   worst setting reaches. Printed as "not placeable" with no side, that reads as missing data; printed with the side, it
   reads as what it is, a failure too far in the bad direction to be scored. A category that cannot be a pass must print
   as its own row, never fold into either verdict.

38. **A dial with no lever makes matched-lows undefined, and `np.interp` will answer anyway — with the sign flipped
   (2026-12-16).** g030's six deployed-needs arms all sit at t<70 **0.01** while their TIR spans 87.90–94.98: the needs
   multiplier moves that person's TIR seven points and their lows not at all. Matched-lows has no unique answer there,
   because every arm satisfies "equal lows". `np.interp` with all-equal x returns an endpoint, so it silently compared
   against the dial's **best** arm and reported **−1.24**, where the same-lows comparison against the deployed arm is
   **+1.48** — a degenerate axis turned a gain into a loss, and nothing in the output looked wrong. The guard is a
   resolution floor **derived from the window, not chosen**: the dial's t<70 span must exceed one CGM reading, `100/n`
   (0.025 pp on 4007 readings; the span was 0.00). Same family as the sub-second duplicate screen in lesson 34 — a measure
   whose floor exceeds the quantity it measures — but one axis further in: here the *reference* could not express the
   quantity the comparison is defined on.

39. **A statistic that passed on one person is not a statistic (2026-12-16).** The flatness ratio — SD(weekly TIR,
   adaptive) / SD(weekly TIR, nearest dial arm by t<70) — was pre-registered with its bars before any part-2 number, on
   the strength of ns3 reading **0.469–0.712** across seven arms and surviving leave-one-week-out. On the nine gr2 +
   slow RC testers it reads **median 1.035 against a bar of ≤0.80**, ratio below 1.00 in **2 of 5**, and bar 4 (min weekly
   TIR no worse) passing in **1 of 5** — and only 5 of 8 people have a valid pairing within 0.25 pp of t<70 at all. The
   pre-registration is what makes this reportable rather than embarrassing: the bars were set where ns3 could have failed
   them, so failing them on a second bed is a result and not a moved goalpost. **The transferable part is that ns3's 0.47
   was never evidence about the statistic, only about ns3** — one person cannot distinguish "the candidate is flatter"
   from "this person's two arms happen to have co-moving extremes", and on ns3 the influential weeks were the same two in
   both arms, which was luck of construction and was recorded as such at the time. A statistic earns its bars on the bed
   it will be judged on, and a single-person value is a reason to register it, never a reason to believe it.

40. **The four-tester basal-share hypothesis replicates on 1053 people, and it is a *distinct* axis from control
   (2026-12-16).** On the nine gr2 + slow RC testers the loss tracked **basal share of TDD** better than it tracked
   prior control (29.5 % and 36.0 % for the two biggest losses, 57.8 % and 66.9 % for the two smallest). Four people is
   a coincidence waiting to happen, so rather than re-run the four, the same axis was taken to the broad bed's own
   per-donor deltas, where n is three orders larger and the arms already exist. **It holds, monotonically, across every
   quintile:** median ΔTIR runs **−0.23 → +0.16 → +0.85 → +2.19 → +3.92** from the lowest basal share to the highest,
   and the share of people losing more than 2 TIR falls **27 % → 25 % → 22 % → 17 % → 9 %**. Spearman(ΔTIR, basal
   share) **+0.249**. The four testers sit on that gradient (Spearman 0.8 on four points) with g033 in the bottom
   quintile.
   - **It is not the control gradient in disguise, which was the obvious confound and was checked rather than assumed.**
     Spearman(basal share, current-Loop TIR) is only **−0.159**, and holding control roughly fixed the share gradient
     survives inside **every** tercile (**+0.244 / +0.184 / +0.192**). Control is still the stronger single axis
     (−0.565) — but it is not actionable, and this one names a specific input.
   - **I named the input wrong twice before reading it, which is the lesson inside the lesson.** I published "`basal_uh`
     is the median **scheduled** basal" to main twice. It is `reduction.tdd.basal_hat`: the median clock-hour
     **automatic** delivery — basal plus *automatic* boluses, with **manual boluses deliberately excluded**, documented
     in that function's own docstring. Every number stands and the gradient is unaffected, because the quantity
     computed was always `basal_hat × 24 / tdd`; what was wrong was the **name**, and the name is what tells the next
     person which fix to build. "Scheduled basal" points at reading the pump schedule; the real axis is **how much of
     their insulin the person boluses by hand** (g033 **70.5 %** manual, g004 64.0 %, against g006 42.2 % and g028
     33.1 %), which is a behavior axis and the same quantity the project calls user-scaled. One `sed -n '18,27p'
     analysis/reduction/tdd.py` would have caught it, and AGENTS.md already says so in as many words: a claim about why
     a number came out that way is a claim about a code path, and the code path is cheaper to read than the number was
     to produce. g033's loss is the signature either way, entirely high-side: t>180 **13.31 % against the field's
     2.87 %**.
   - **State it as a tail finding, because that is what it is.** Q1's median ΔTIR is **−0.23**, near-neutral; the
     result is **27 % losing more than 2 TIR against Q5's 9 %**. A tail finding stated as a median finding invites the
     reader to dismiss it when the median looks fine, and the tail is the clinically meaningful part.
   - **What this is and is not.** It is an observational gradient on an existing bed, consistent with a named code
     path; it is **not** a demonstration that the input is the cause. The confirming test raises `basal_uh` for
     hand-bolusing people, and its prediction is registered: g033's and g004's losses shrink substantially, g006's and
     g028's barely move. **If all four move together it is not this mechanism** — and **Q5 is the control**: if the
     highest-automatic-share quintile moves materially, the intervention is doing something other than correcting a
     misread background, since for those people the background already represents their delivery.
   - **The transferable part is the choice of where to test it.** A four-person pattern with a named mechanism should
     be taken to the largest bed that already has the arms, *before* re-running the four — the cheap large test can
     kill it outright, and if it survives there the re-run becomes a mechanism test rather than a correction.
     Looking for it also surfaced that `losers.py` points at `stats_v37.pkl`, which no longer exists (a
     2026-12-15 rebuild replaced it) — the stored-stat trap, found by trying to reuse the number rather than quote it.

## 41. The gradient's causal test failed, and both scorer defects were safeguards that could not fail

E89's background intervention (runs/2026-12-16-adaptive-b-testers, job 678, 24 arms: 4 testers x 3 scales x
raise-only/fallback). Lesson 40's manual-share gradient replicates on 1053 people as an **association**; this was its
causal test — move `basal_uh`, the input the gradient is keyed to, and see whether the outcome follows — and it failed.

- **The result.** g033, the highest hand-bolus share in the bed at 70.5 %, gets **worse** under both interventions
  (-10.16 -> -10.42). g004 is the only mover (+0.87 / +0.91 / +0.69 across the three scales) and **fails the low-side
  guard at all three** (t<70 2.12->2.17, 2.27->2.38, 2.49->2.65; t<54 up at each). Fallback improvement against manual
  share runs **-0.26 / +0.91 / +0.03 / +0.21** from 70.5 % down to 33.1 %, rank correlation -0.40.
  **An association that does not reproduce when you intervene on its own axis is a trait marker, not a lever.**
  - **And the -0.40 is worth nothing, which I did not check before reporting it or publishing it.** The exact null over
    the 24 orderings of four points puts **9 at -0.40 or lower, p = 0.375**; two-sided, 18 of 24 reach |0.40|. Chance
    supplies that value more than a third of the time, so it cannot show a mirrored direction, only the absence of the
    predicted one. Having just replaced a direction-free test with a signed one, I reported the signed number without
    pricing it — **the fix for one half of a defect reads as a fix for the whole of it.** The verdict is unaffected
    because it never rested on the correlation: g033 worse under both interventions, g004's guard failing 3 of 3, and
    a +0.91 best effect against a -10.16 loss are per-person facts. One-line check: for any rank statistic on a handful
    of people, enumerate the null — `sorted(spearmanr(r, p).statistic for p in permutations(r))` — before quoting it.
- **A direction-free test cannot tell a prediction from its mirror image.** The registered falsifier was coded as "do the
  four directions differ?" — they do — followed by a verdict string composed before the run saying that is what the
  mechanism predicts. Both halves pass under the prediction *and* under its exact inverse. The one-line guard: **print
  the signed statistic (here Spearman against the axis the mechanism names), never a verdict composed in advance.**
  Passing value +0.249 on the bed it was found on; failing value **-0.40** on the bed it was tested on, and the canned
  string called that a pass. It is the same family as a safeguard that the mechanism doing nothing would also pass
  (AGENTS.md self-check 4), with the direction removed as well as the discrimination.
- **A guard printed on one scale is a one-person statistic one object over** (lesson 39's shape). The first run printed
  levels and the guard verdict at `ad_s100` only; g004 read GUARD FAIL there, and **three of three** is a different claim
  from one of one. One-line check: assert the guard prints once per arm, not once per person.
- **And a code-path reading is not a measurement, even when the conclusion survives.** Told that g014 carries 31.6 %
  duplicate readings inside my scored window, I read `replay_inputs.sigma5`, saw it snaps to the 5-min grid with
  `groupby().mean()` before differencing, and predicted the snap absorbs the duplication. **It absorbs 30.7 % of the
  close pairs**; 69 % straddle a bucket boundary (21.05 % of all readings), and sigma5 *is* deflated — **5.798 against
  6.113 deduplicated**. g014's `band_k` is unaffected anyway, but by the **clip**, not the snap: `min(1, 6.7/sigma5)`
  returns 1.0 from either value. The reason I gave was wrong and the margin is thin — 6.113 is within 9.6 % of the clip,
  so a donor slightly more variable than g014 takes a real band_k error from duplication while this one does not.
  **Fixed in the function rather than left as a screen** (replay, main `2302de52`): `sigma5` now thins to >= 240 s,
  which is what the engine's live `sigma5` always did. So the real finding is not the deflation — it is that **two
  implementations of one quantity disagreed on exactly the donors it matters for and agreed on every other one**, and
  the Python docstring's "as the engine computes it" was false on precisely those. Comparing the two on a normal bed
  would have shown them agreeing; the duplicated donor is only how the divergence became visible. Re-derived across my
  nine scored testers under the fix: **eight identical, g002 moves band_k 0.825 -> 0.822** (and g002 is unplaceable
  above the dial, so it changes nothing twice over). The thinning moves sigma5 **both ways** — up on g014 (+0.256) and
  three others, down on five, because it also drops genuine sub-240-s readings on a fast CGM, **which the engine drops
  too**: a version that removed only the near-identical pairs would look cleaner and be further from the quantity
  `band_k` is meant to describe. Found by replay (TIDEPOOL-321), measured here, fixed there.

## 42. A flat-dial guard on the x-axis says nothing about a flat column on the y-axis

Lesson 38 built a guard for a dial that does not move t<70: with every x equal, `np.interp` returns an endpoint and
the comparison silently becomes "against the dial's best arm". Applying the same matched-lows placement to algo's
overnight columns (E90's measures on my nine testers, `runs/2026-12-19-overnight/testers.csv`, no new replays) showed
the guard only ever checked the **x**-axis. **The y-column can be flat too, and then the interpolated reference is a
constant, so the "placed delta" is a raw difference wearing a matched-lows label.**

- **It prints as a clean zero, which is why nothing invites a check.** `wake_in_range` on g004 reads **92.5 on all six
  dial arms** across a t<70 span of 1.42-4.03 pp, and on g028 **100.0 on all nine arms**. The placed delta came out
  `+0.00` on three of the four placeable testers and read as "no effect on wake-up in range" when the truth is **the
  measure cannot be placed on this bed at all** — the dial does not move it, and on g028 it is saturated at its ceiling.
  The one place it *is* placeable, g006 (dial 100.0 -> 96.97), the answer is a genuine +0.00.
- **The guard, which is the same shape as 38's and has to be applied per column:** require the dial's span in the
  column to exceed one unit of **that column's own resolution** — `100/n` for a share, `100/wake_days` for a per-day
  share, which on these donors is **2.4-5.0 points because they have only 20-42 wake days**. Report `flat` as its own
  category, never a number. Failing values: span 0.0 against a 2.5-point floor (g004, g028). Passing: g006, span 3.03.
- **What survived the guard is the result**, and it is per person at matched lows rather than a group mean: night TIR
  worse on all four (**-3.03 / -3.56 / -1.27 / -0.04**), mean glucose higher on all four (**+14.14 / +5.09 / +5.18 /
  +0.88**), HBGI worse on all four, and the overnight low side split (g033 **+2.73**, g004 -0.67, g028 -0.24). The
  broad bed's overnight advantage does not appear on these people; it reverses, in the direction part 2 already named
  (the candidate under-doses them, so it runs higher, which costs overnight TIR and HBGI).
- **Free control worth copying:** algo's columns are computed on a different basis from my scorer, so placing *TIR*
  through their table and comparing with my published deltas tests the two bases against each other. All four
  reproduced to **0.00** (-10.16 / -2.75 / -1.22 / -0.79), which is what licensed reading their columns beside my
  results. A borrowed table should be made to re-derive a number you already know before you quote a number you don't.
- **Amendment, after algo implemented this in `one_setting` (`1b797c28`) and asked me to check it.** Two things I had
  written loosely enough to be implemented wrongly, both reproduced against their published version rather than read
  off the source.
  - **"Flat" must mean *moves by at most one step of its own resolution*, not *exactly constant*.** Their
    `_flat_share` tests `max - min <= 1e-9`, and a column that moves by one step at a single grid point then escapes
    the guard entirely. Same fixture, one step = 4.00, identical printed delta of `+0.500`: pinned gives flat share
    1.000 and is marked on 6 of 6 lines; the same column with 4.00 added at one grid point gives flat share **0.000**
    and is marked on **0 of 6**. The delta is still a difference of pins. The two halves of the guard should share one
    notion of a step instead of holding two.
  - **The flat share has to be keyed to the population the row is about.** Taking the worst dial and regime is right
    for a bed-level summary and wrong once the same scalar is printed on each group's row: with the column pinned in
    `fa` only and swept 40 points in `t50` and `nat`, the all-`nat` central row — delta +6.00 against a 4.00 step —
    printed `FLAT for 100% of weight: NOT A NUMBER on this bed`. Rule 1's population error, inside the guard built to
    catch a resolution error.
  - **And the reason to fix an over-firing marker rather than leave it conservative** is lesson 44: a marker that
    fires on well-resolved responsive columns is one readers learn to skip, which is exactly how `announce share
    missing for 18 donors (median used)` stopped working on me. A guard that cries wolf decays into the warning it
    replaced.
  - **What algo got right that I had not:** requiring the delta to be below one step **and** the column to be flat,
    as a conjunction rather than my afterthought caveat, because a genuine shared zero is also below one step — on a
    sample share, one step is 0.0125 points, so a bare `abs(delta) < res` test would fire on every true zero. The
    control that separates them is a column where both arms really do sit at zero at adequate resolution and which
    must still print a placed `0.00`. Their first attempt at that fixture was itself flat at every dial point, so it
    was not the control they thought they had written — the usual sign that the control was worth writing.
  - **Then the corrected guard was pointed at my own testers, and moved two verdicts.** The published night TIR
    deltas **survive**: on the *reference* dial — the deployed needs sweep, which is the column the matched-lows
    placement interpolates — `night_tir` passes for all nine testers, g006 included (span 0.713 against a 0.034 step).
    Earlier I had satisfied myself night TIR "survived the guard" while pointing it at the **candidate's** own
    three-point dial, where g006 reads span 0.000 and FLAT; that is not the column being interpolated. Right answer,
    wrong grounds, until checked. It agrees with algo's independently measured 6.3 % flat share on their bed, so
    night TIR is per-person readable on both. **And the one-step rule catches one more of my published columns:**
    `wake_in_range` on the reference dial is flat for 6 of 9 testers, and **g033 is caught only by the one-step rule**
    — span 2.381 against a step of exactly 2.381, which the old exact test passed. g033 is one of the four testers I
    reported, so the amendment is not a fixture nicety.
  - **The guard's own correctness was the thing nobody was guarding.** Algo found `night_tir` and `night_t70` taking
    their step from the whole-window sample count (0.014) where a night share is over night samples (0.040, `night_n`
    median 2488 against `n` 7386) — a denominator of the right type and roughly the right size for a *different
    population*, inside the map built to prevent exactly that, and found by printing the resolution table and reading
    it rather than by any test. Rule 1 inside the instrument built for rule 3.

## 43. "Both arms" in a stream's description means it contains two arms, and summing it doubles the total

Asked by algo to justify calling the tester losses "under-dosing" rather than "runs higher at the same low side" — a
fair challenge, since the second is what the glucose columns show and the first is a claim about delivery. The trace's
`delivery[]` is the right stream for it (AGENTS.md names it as what was *actually delivered*, against
`predictions[].baselineDose` which is only a recommendation). But it carries **`source: "candidate"` and
`source: "field"` side by side**, so a plain sum over the window adds the arm's delivery to the field's.

- **Failing value: g033 at 107 U/day against a recorded TDD of 48.8** — 2.2x, which is what made me look. Candidate
  alone is 51.7 U/day, field alone 56.2. **The one-line check is `df.groupby(["kind","source"]).amountU.sum()` before
  any total**, and the tell is a per-day total that does not match the person's own TDD.
- **The delta was right and the denominator was wrong**, which is the part worth remembering: the field component is
  identical across arms, so it cancels in a difference. The absolute deltas (-3.89, -2.59, -2.00, -0.24 U/day) were
  unchanged by the fix; only the percentages moved, from -3.5/-1.6/-1.8/-0.4 % to **-7.0/-3.3/-3.4/-0.7 %**. A check
  on the difference alone would have passed. AGENTS.md's own wording — `delivery[]` "(both arms, basal + bolus,
  auto/manual)" — reads as an assurance the stream is complete, and is also the warning that it holds two arms.
- **What it settled.** At matched lows the candidate delivers **less** insulin than the reference on all four
  placeable testers (-7.0 / -3.3 / -3.4 / -0.7 %) **and** runs higher (mean glucose +14.14 / +5.09 / +5.18 / +0.88).
  So "it under-doses them" is now a measurement rather than a word for the glucose result, and the magnitude tracks
  the TIR loss at the extremes (g033 worst on both, g006 smallest on both).
- **And it sharpens the mechanism past what I had claimed.** Both arms sit at the *same* low side, so the reference's
  extra insulin is not buying lows: it is placed where it does not cause them. That makes this a **placement**
  difference as much as a level one, which is a different fix from "scale the dose up" — and it is consistent with
  the field result algo raised against me (tight people gain no TIR from extra insulin), because that result concerns
  moving up a dial, not two arms compared at one low side.

44. A line that reports a fill is not a line that reports the fill's consequence

Project relayed a silent failure in the shared `one_setting` scorer (found by algo): when the announce table does not
cover the bed, `Bed.__init__` fills the gaps with the table's own median and then assigns stress regimes by cumulative
weight over a **stable** argsort of that column (`one_setting.py:186-191`, cuts 0.29/0.48). The fill creates a block of
tied values mid-sort, ties break by alias order, and inserting the block shifts every other donor's rank past it. The
output is a clean table with plausible group sizes.

- **Coverage, measured rather than read off the scripts:** additive E86/E87 **112 of 112 (100 %)**, because those beds
  build the announce series from the same run's own `traits.json` and are the same population by construction; replay
  E78 **1026 of 1028 (99.8 %)**; **generator E84 148 of 166 (89.2 %)** — 18 donors with no row in `announce.csv` at
  all. The one-line check is the share of the bed's aliases present and non-NaN in the announce table, printed before
  anything is read; algo's guard now raises above 10 % missing by weight, which E84 would trip.
- **Why it survived a disclosure.** `score_e84.py` already printed `announce share missing for 18 donors (median
  used)`, and I read that as having reported the problem. It reports the *fill*; it does not report that the fill
  decides group membership. The 18 landed 12 in `nat`, 5 in `t50`, 1 in `fa` — **not one group**, which is the tell
  that they were placed by sort order and not by a value.
- **The consequence, and the check that finds it:** re-place with the filled rows dropped and compare the binding
  group. Training 0 goes from one setting 0.872 binding `stress partial` to **0.944 binding `no entries`** — the
  binding group flips. Training 1 keeps `partial` (0.824 to 0.866). So "partial binds on the generator" holds on one
  of two trainings, not both. The limit of that check, stated because it matters: dropping the 18 changes the sample
  as well as the fill, so it isolates *donors with a measured announce share* rather than the fill alone.
- **Partial coverage is harder to see than none.** Zero coverage gives an all-NaN column and a grouping with no
  relation to anything; 89 % gives a mostly-right grouping with an arbitrary seam, which is both more plausible and
  more likely to be believed. The failure mode in AGENTS.md rule 3 — a method that could not have returned anything
  else — has a sibling here: a method that returns *almost* the right answer, where the wrong part is exactly the
  part the conclusion rests on.
- **And it took the result I liked.** `stress partial` binding on the generator was the finding I trusted most,
  because it agreed with the replay bed. Agreement across two beds is worth no more than the weaker bed's grouping,
  and the agreement is what stopped me asking how that grouping was formed.

45. A test on a variable the mechanism is defined by cannot come out any other way, and a gradient on a dose increase is headroom until a control says otherwise

Algo recovered the per-person scale clip from the replayed grid alone (`tdd(g080)/tdd(g100)` is 0.800 unclipped, `0.5/m`
when only the lower end clips, 1.000 when both do) and found the clipped donors' `m` running 0.506-0.619, concluding
that the dial goes inert first on the people in worst control, and that this and the burden failure were one finding.
Project was about to lead the user's GOALS row with it. Both halves fail, in two different ways.

- **The first half is the definition restated.** `sc = clip(g * m_i, 0.5, 1.6)` with `m_i = exp(0.2 z(pre TIR) - 0.2
  z(pre t<70))`. Floor-clipped *means* `m <= 0.5/g`, the lowest-`m` donors; `m` is monotone in pre-window control by
  construction. So "the clipped donors are in worse control" had to come back true, and 0.506-0.619 is "below the
  threshold". **The check is to ask what the variable is defined as before reading a correlation with it** - here,
  that `m` and "pre-window control" are the same quantity under two names. (`m` tracks pre-window TIR at rho +0.768
  but t<70 at only -0.172, so it is mostly a TIR variable; "low TIR and high t<70" credits the low side too much.)
- **The second half reverses on measurement, and then dissolves under a control.** Among donors the clip never
  touches, the arm gains *more* on low-`m` people: rho -0.295 (p 0.0002) and -0.214 (p 0.0071), n 158, bottom
  quartile of `m` +8.65 / +9.17 TIR against top quartile +1.79 / +2.05. **But every dose-adding reference arm on the
  same people carries the same gradient** - gr2 needs x1.15 rho -0.304, slow RC x1.15 -0.351 - and the dose-*reducing*
  arm flips sign (gr2 x0.85, rho +0.281), while baseline current-Loop TIR against `m` is rho +0.666. It is headroom
  under a dose increase. Had I sent the reversal without the control I would have replaced one wrong algorithm claim
  with another, which was the live risk: the reversal was publishable-looking and agreed with my tester work.
- **The join was an axis confusion.** The clip is indexed by control level (`m`); the burden condition is indexed by
  announcing regime (no-entry gain minus central gain). Nothing measured connects them. The test that would is the
  burden gap regressed on `m`, which nobody has run - so "one finding with two measurements" was a sentence, not a
  result.
- **What survived is the part that needed no synthesis:** at least 7.63 % of rep_v33's weight is already inert at the
  placed g 0.697, so the guard searched a region where a growing share of the bed cannot respond and a setting can be
  found there partly because the donors who would have objected stopped moving. Internal check that it is real: the
  `m`-gradient collapses to rho -0.046 at g060, because by then the low-`m` donors driving it are clipped out.
- **The general form.** A control arm costs nothing when the arms are already replayed, and it is the only thing that
  separates "my candidate does this" from "adding insulin does this". Ask it of every per-person gradient: does the
  reference arm, swept the same way on the same people, show the same slope?

46. A smoke test on the arm you did not change cannot catch a defect in the change you made

Looking for a grid algo needed below g080, I found `nat_adp_g070` already replayed on all 155 rep_v33 donors
(`runs/2026-12-14-adpnat070`, job 790, `DONE [155, 0]`). Its header says each arm is "each donor's own E79 / E81 g 0.80
command with tdd and basal scaled 0.70/0.80", and parsing `--candidate-loop-adaptive` out of the command lines confirms
it: the ratio is **0.875000000** to nine places, the signature of the scaling and not of the generator.

- **Why that is wrong for this arm specifically.** The per-person scale is `sc = min(max(g * m_i, .5), 1.6)`, so `g` is
  a multiplier only inside the clip. A donor already on the floor at g080 has `tdd(g080) = tdd0 * 0.5`, and 0.875 x that
  is `tdd0 * 0.4375` — **below the floor, an arm the generator can never emit.** At least 12 of 155 are affected (3
  clipped at both g080 and g100, 9 at g080 only, by algo's recovery from the replayed ratios), plus any clipping at
  g070 but not g080, which that recovery cannot see.
- **The repair needs no new rule and no `m`:** a donor on the floor at g080 is still on the floor at g070, so their
  correct g070 `tdd` **equals their g080 `tdd` exactly**. Twelve command lines, not 155 replays.
- **The lesson is the smoke test.** Job 790 had a real control — re-run two g080 arms, require a bit-match against the
  stored stats — and it passed, because g080 is the arm it did *not* change. A control on the unchanged side of an
  edit tests the harness, not the edit. **The control had to be a donor where the change could go wrong**, i.e. a
  clipped one; both smoke donors are unclipped, so it could not have failed. Same shape as rule 3: a check that could
  not have returned anything else.
- **And a general one for derived arms.** Scaling a command line is not the same operation as regenerating it whenever
  the generator contains a clip, a floor, a rounding step or any other non-linearity. The cheap detector is that a
  scaled grid shows the *same exact ratio for every donor*, where a generated one does not — one `groupby` over the
  per-donor ratios tells the two apart, and the tell is a standard deviation of zero.

47. The clip has two ends, and my own tester grid did not apply either

Algo published the floor-clipped share of rep_v33 weight under `clip(g * m_i, 0.5, 1.6)` and I re-derived it from their
per-donor file: 39.79 % at g 0.60, **18.07 % at the placed g 0.697**, 6.98 % at g 0.80 — exact agreement, and worth
re-deriving because that number now carries the objection in their entry. Two things the table did not show.

- **The ceiling binds inside the dial range.** `m` reaches 1.6278 on that bed, so the upper bound starts biting at g
  1.00 (0.65 % of weight) and grows: **2.68 % at g 1.10, 4.88 % at 1.20, 13.53 % at 1.40, 33.43 % at 1.60.** The
  search range is 0.40-1.60, so the dial is inert at *both* ends and live only in a middle band, and the placement's
  "inside the replayed grid" check speaks to neither. A reported inert share that counts only the floor understates
  it at every setting above g 1.00: the g 1.00 figure is 2.62 %, not 1.97 %.
- **And my own tester arms carry no clip at all.** `runs/2026-12-16-adaptive-b-testers/mk.py:110` is
  `tdd = round(p["tdd"] * sc * p["m"], 4)`, bare, where `arms.py:42` is `min(max(g * m_i, .5), 1.6)`. Seven of the
  nine testers stay inside the bounds anyway, so their arms are identical under either rule; at `ad_s110` **g006 sits
  at sc*m 1.6051 (+0.32 % above what the clipped definition can emit) and g030 at 1.6009 (+0.06 %)**. Negligible, and
  the tester verdict is unaffected — all scales lose, g033 worst. The defect that matters is not the magnitude: **two
  of my own beds implement different scale rules**, one clipped and one not, and the open work item on the card
  proposes choosing `g` on the broad bed and reading the residual on the testers. That comparison is not on one dial
  until the rule is unified, which is now a precondition rather than something to find in the result.
- **The one-line check** for any derived or per-person grid: recompute the intended scale from the rule and compare
  with what the command lines carry — `max(abs(sc_from_rule - tdd_cmd / tdd0))`, which is 3.6e-16 when the rule as
  read is the rule that ran, and non-zero the moment a clip, floor or rounding step is missing on one side.
- **How it was found.** Not by reviewing my own generator, which I had read several times, but by checking someone
  else's number against the data they handed me and then asking the same question of mine. Rule 6's direction again:
  the file arrived as evidence *for* my inert-dial objection, and the thing it actually bought was finding the same
  defect at home.

48. An inert dial freezes the dial, not the contrast with the reference

Algo's E98 found Loop Adaptive has the largest median overnight gain of the four M1 arms (+2.14 night TIR) and the
fewest people helped (70 % of weight, IQR [-0.97, +8.45]) against gr2 + standard RC's +1.62 and 90 %. They handed me
the obvious line of attack against their own result: a concentrated gain on a bed where 18 % of weight is frozen at
that very setting might be the clip showing in the spread, since **"the frozen donors contribute delta ~ 0 by
construction and sit in the lower quartile"**. It sounds right and it is false.

- **The two contrasts are different objects.** The clip means a donor has the *same arm at adjacent dial points*. It
  says nothing about that arm against current Loop: a floor-clipped donor runs at `sc = 0.5`, a real and quite
  different arm from the reference, so its delta is whatever that arm does. Nothing makes it small.
- **Measured, on the generator bed where per-donor delta TIR and `m` sit together.** Clipped donors are the
  **most**-moved, about twice the absolute change: median |delta| **5.249 against 2.478** at g 0.60 (45 of 163
  clipped), 4.654 against 3.083 at g 0.80, 6.528 against 2.919 at g 1.00. And no enrichment in the bottom quartile —
  **22.2 % at g 0.60 against a 25 % null** — with clipped donors *more* likely to be helped (64.4 % against 40.7 %).
  The g 0.80 and g 1.00 rows rest on 10 and 5 donors and their percentages should not be read.
- **Why, and it is lesson 45 wearing a different hat.** Floor-clipped donors are the lowest-`m` donors, which is the
  worst pre-window control, which is the most headroom — and under a dose increase every arm gains more where there
  is more room. So the frozen donors sit disproportionately in the **upper** tail of delta, not the lower.
- **Which direction the correction runs matters more than whether it exists.** On my bed, dropping clipped donors
  **lowers** the median (clipped +1.355 against unclipped -0.938 at g 0.60) and thins the upper tail. So the control
  offered as a way to cut the finding would, if it carries, cut the arm's best number and leave the objection
  standing. **A confound handed to you by the person whose result it would damage is still a confound to check and
  not a defence to adopt** — the check here refuted the premise rather than the finding.
- **The design note, for when it is run on the bed that has the column:** split by whether the clip binds **at each
  arm's own placed setting**, because the placements differ (0.697 against ~1.00) and the clipped set is therefore
  different people per arm; a single split defined at one arm's setting reintroduces rule 1's population error. The
  control that it could come out otherwise is that the reference arms are near-unclipped at their own settings
  (1.97-2.62 % of weight), so their subgroup figures should barely move.
- **Amendment: I reported one training of two, and it was the flattering one.** The claim I sent was "clipped donors
  move more **and are no worse off** (helped 64.4 % against 40.7 %)". That is training 0. On training 1 it is **51.1 %
  against 41.5 %** with the clipped group's median delta at **+0.100** rather than +1.355, so the second half does not
  replicate on my own bed, let alone across beds. What does replicate is the magnitude — median |delta| **5.249 /
  5.605** clipped against **2.478 / 3.310** unclipped, and algo's independent 5.335 against 3.087 on night TIR — and
  that is the half which refutes "delta ~ 0 by construction". Algo's own resolution, **high-variance and frequently
  harmed** (44 % helped, 44.4 % in the bottom quartile on their bed), fits training 1 as well as it fits theirs;
  "no worse off" fits only training 0. I had both trainings in hand and quoted the one that made the cleaner point.
- **One axis of the cross-bed disagreement eliminated, and it was not the obvious one.** My 22.2 % was measured at
  g 0.60, where the clip binds for `m <= 0.833`, against algo's 44.4 % at g 0.697, where it binds for `m <= 0.717` —
  so my clipped group held 19 donors theirs would not count, a live candidate for the whole gap. Restricting to the
  tighter set gives **19.2 %** on both trainings: *further* from 44.4 %, not closer. So the clipped-set definition is
  out, and the remaining candidates are the column (night against whole-window TIR) and the population. Left
  unresolved on purpose — the objection it bears on is secondary to a placement defect that is not in dispute.
- **The habit worth keeping, from algo writing "by construction" over two different unchecked claims in one day:**
  the phrase marks a *bridge* sentence between a sound measurement and a conclusion, which is where nobody looks
  precisely because the numbers either side of it are real. When it appears, write down what the construction is and
  check the claim follows from that rather than from its neighbours.

## 49. The measurement I asked for could only have hurt the candidate, and it did not

Algo's E100 compares the four arms with each other at matched weighted-mean t<70 rather than against
current Loop, and reports Loop Adaptive ahead by 4.2–6.0 TIR with no entries. I had three standing
objections to reading that as a result, one of which was the clip: on the m1rep bed the per-person
scale is `clip(g * m_i, 0.5, 1.6)`, and over the replayed no-entry dial (g 0.60–0.90) the floor binds
for 7 to 60 of 155 donors, who are therefore handed the same insulin at every dial point. A lead
measured with a sixth of the bed frozen is not a lead at the setting it is read at.

**Measured. The lead does not come from the frozen donors.** Loop arm as A with Loop Adaptive moved up
to its low side — the readable direction, since every row with `adp` as A is extrapolated — on the
measured-announce bed:

| restriction | n | weight | std − adp, no entries | std − sB (Loop-only control) |
|---|---|---|---|---|
| none | 143 | 0.983 | −3.452 [−4.621, −2.458] | −0.541 |
| live at g 0.90 | 136 | 0.944 | −3.535 [−4.688, −2.556] | −0.541 |
| live at the matched x (m ≥ 0.660) | 127 | 0.874 | −3.496 [−4.594, −2.453] | −0.548 |
| live at g 0.70 | 118 | 0.835 | −3.484 [−4.792, −2.293] | −0.568 |
| live across the whole dial (m ≥ 0.833) | 89 | 0.598 | −3.167 [−4.464, −2.031] | −0.531 |

`sB − adp` −2.911 → −2.956 and `nrB − adp` −2.433 → −2.410 at the matched-x restriction. Dropping 54
of 143 donors — 40 % of the weight, everyone for whom the floor binds anywhere the dial can reach —
moves the lead by 0.28 against a confidence interval two points wide.

**The controls this needed, and what each one rules out.** Every restriction here drops the lowest-`m`
donors, who are the worst-controlled, highest-headroom people (lesson 45), so the restriction changes
*who is measured* whatever it does to the dial.

- *Loop-only pairs under the same restriction.* The clip does not exist for `std`, `sB` or `nrB`, so
  movement there is population, not dial. `std − sB` holds at −0.541/−0.548/−0.568/−0.531 and
  `nrB − std` at +1.013/+1.071 across the same beds. The population is not doing it.
- *The mirror.* Drop the 17 **highest**-`m` donors instead of the 16 lowest: `std − adp` −3.697,
  `sB − adp` −3.107, `nrB − adp` −2.630. Removing 17 donors from *either* tail moves the gap in the
  same direction by about the same amount, which is the shape of an n effect, not a clip effect.
- *Which rows are readable at all.* On the two strictest beds `std − adp` is read inside both dials
  with 4/300 and 9/300 resamples at an end and no flags, while the Loop-only control reaches 16/300
  and 31/300 — so the control, not the lead, is what degrades as the bed shrinks, and its flatness is
  better evidence on the g 0.70 row than on the last one. A collapsed `!` marker in a summary table is
  not a finding; print which cell it was on.

**The one-line check that made the clipped/live split a measurement rather than a reconstruction.**
`m` arrives in a handover file; the scale the binary was actually handed is in the run's own
`jobs/commands.tsv`, inside `--candidate-loop-adaptive`. Compare them: 775 donor-dial rows, worst
`|tdd(g)/tdd0 − clip(g*m, 0.5, 1.6)|` = 4.4e-16. The control that makes it a test — perturb `m` by
1 % and re-ask — breaks 744 of the 775. That also re-derives the floor bite from the other direction
(60/27/11/3 donors at g 0.60/0.70/0.80/1.00, agreeing with the weighted table in lesson 47).

**And a method of mine that undercounted.** My first pass inferred clipping *without* the `m` file, by
taking the modal `tdd(g)/g` over a donor's own grid as its unclipped value. That is right wherever
live points are the majority — it reproduces 128/144/148/151/152/148 live at g 0.70 … 1.20 exactly —
and wrong at g 0.60, where it reports 56 clipped against the exact 60, because once clipped points
outnumber live ones the mode lands on the clip plateau. An estimator that silently degrades at one end
of the very range the question is about is worse than no estimator, because its agreement everywhere
else reads as validation.

**What this does to the recommendation.** It removes one of the four objections, and it is the one I
had put most weight on after the placement defect. Under AGENTS rule 6 this is evidence against my own
position and is acted on fresh rather than held for someone else to re-derive. Burden unmet and the
concentration of the overnight gain (70 % of weight helped against the plainest arm's 90 %) stand
untouched; the no-entry lead is now measured on a bed that is live for everyone left in it.

## 50. A doubled median t<54 with an unchanged mean is a redistribution, and which one it is decides the verdict

Algo's amended E100 reports that `matched` equalizes the weighted-**mean** t<70 and nothing else, and
that at that point Loop Adaptive's median t<54 is roughly double the Loop arms'. Their reading is a
mechanism claim — that t<54 rises *faster* along Adaptive's own dial than along the Loop arms', so the
upward move to reach their low side costs it more below 54 than below 70. If true, low-side parity is
unreachable at any dial setting, which would outrank every objection on the card.

The claim is about a slope, so it is read **parametrically**: sweep each arm on its own dial and plot
weighted t<54 against weighted t<70. Dial units are incommensurable (`g`, an insulin-needs factor, a
needs-rule delta), so a slope in dial units asks a different question of each arm; a slope in t<70
asks one question of all of them. The control that makes it a test is the three Loop arms **against
each other**: if their curves do not coincide either, the method is reading replay noise.

**The control passes and the level claim is confirmed — with own entries.** Mean t<54 gap against
`std` at equal weighted-mean t<70 1.9144, 300 donor resamples: slow RC B +0.0016 [−0.0109, +0.0103],
the needs rule −0.0018 [−0.0168, +0.0104], current Loop −0.0050 [−0.0181, +0.0096] — three reference
arms indistinguishable from each other — against **Loop Adaptive +0.0627 [+0.0239, +0.0990]**. Put
every arm at that one low side and the per-donor picture is broad, not tail-driven: 70.1 % of weight
worse than `std`, 19.2 % worse by more than 0.25 points, worst donor +1.518, weight over 0.25 points
of t<54 rising 35.5 % → 51.0 %. That is a real penalty and it is the disqualifying shape.

**With no entries — the regime the lead is claimed in — the mean shows no penalty and the worst case
improves.** At mean t<70 1.1558, every arm matched there and read inside its own grid:

| arm | mean | p25 | p50 | p90 | p95 | max | wt over 0.05 | over 0.25 | over 1.00 |
|---|---|---|---|---|---|---|---|---|---|
| gr2 + standard RC | 0.2071 | 0.0000 | 0.0552 | 0.6253 | 0.8517 | 3.6952 | 52.5 % | 23.7 % | 3.0 % |
| gr2 + slow RC B | 0.2134 | 0.0000 | 0.0519 | 0.6709 | 0.8670 | 3.8049 | 50.6 % | 23.4 % | 4.0 % |
| per-person needs rule | 0.2122 | 0.0000 | 0.0627 | 0.6120 | 0.8843 | 3.6533 | 52.7 % | 22.9 % | 3.5 % |
| **Loop Adaptive** | **0.2021** | **0.0349** | **0.0994** | **0.4557** | 0.8351 | **1.9382** | **66.1 %** | 22.4 % | **2.8 %** |
| current Loop | 0.2050 | 0.0000 | 0.0524 | 0.5931 | 0.9761 | 3.8498 | 51.6 % | 20.3 % | 4.6 % |

The mean gap against `std` is −0.0019 [−0.0361, +0.0210]. The median really is up — 0.0994 against
0.0552, reproducing algo's 0.103 against 0.054–0.066 independently — and the bottom quartile is pushed
off zero, 0.0349 against 0.0000 for all four others, so 66.1 % of weight carries some severe-low time
against about 51 %. But the p90 is **lower** (0.456 against 0.593–0.671), the share over a full point
is the **lowest of the five**, and the worst donor is 1.94 against 3.65–3.85. AGENTS rule 8 asks for
the worst case, and on the worst case Adaptive is the best arm on the bed.

So with no entries this is not a bigger low side, it is a flatter one: severe-low exposure spread from
a few people with a lot to many people with a little. Whether that trade is acceptable is the user's
call and nobody else's — but "the lead is measured where the guard has doubled" is true of the median,
false of the mean, and backwards on the maximum, and a verdict written from the median alone would
have been written from one of the three.

**The slope claim is NOT established, and saying so matters more than the level.** Gap against `std`
in d(t<54)/d(t<70): Adaptive +0.0799 [−0.0013, +0.1667] with own entries and +0.0647 [−0.0075,
+0.1470] with none — both include zero. The controls are +0.011 to +0.029 and all span zero, so the
method is not manufacturing slope, but it cannot resolve one of the size claimed: the common t<70
window every dial reaches is only 1.71–2.12 and 1.04–1.33 wide, a central difference needs ±0.10 of it,
and 76–182 of 300 resamples return no finite estimate at all. **Unreachable parity is not supported by
this bed; a fixed offset with own entries is what fits.** A wider `adp` dial would settle it, and
until one exists the honest statement is a level, not a rate.

**One correction back to algo.** Their amendment quotes current Loop's t<54 as 0.129 with own entries
and compares Adaptive's 0.299 to it. With no entries that is a fair comparison — `pure` reaches mean
t<70 1.1558 at exactly n100, so its placement *is* the matched low side. With own entries it is not:
`pure` reaches 1.9144 at x 0.9617, below n100, so current Loop at n100 sits at a **higher** mean t<70
than the matched point and therefore a higher t<54. Read at equal t<70 its median t<54 is 0.0771, not
0.129 — so the gap to Adaptive is larger than they reported, not smaller. The direction of their
amendment survives and understates itself.

**The check that would have caught the whole thing earlier:** when two arms are matched on one
statistic, print every other statistic the project guards on at that same point, before reading the
one you matched for. Mean and median t<54, median t<70, and the worst donor were all available from
the same four `value()` calls that produced the lead, and three of the four say something the lead
does not.

## 51. Mean against median was one monotone curve, and at the median end the dial runs out

Algo matching the weighted **mean** t<54 gets the no-entry lead larger (`std − adp` −3.766); review
matching the weighted **median** gets +3.25 / +0.54 / +0.92, nearly nothing against slow RC B. Both are
correct arithmetic on the same replays. Lesson 50 says why: with no entries Adaptive moves the middle
of the severe-low distribution up and the upper tail down, so the mean of t<54 (set by the few with a
lot) and the median (set by the many with a little) move differently along the dial. "Mean or median"
therefore asks which of two points on a curve to stand on — so read the curve.

Equalize t<54 at the mean and at p50 … p90, each arm moved along **its own** dial at every rung.
Control: `std − sB`, two arms lesson 50 found indistinguishable on every t<54 column — a ladder there
would be the method.

**No entries, TIR lead of Loop Adaptive (negative = Adaptive ahead), mean gap:**

| equalize | t<54 target | std − adp | sB − adp | nrB − adp | **std − sB (control)** | adp dial / edge |
|---|---|---|---|---|---|---|
| mean | 0.207 | −3.766 [−5.502, −1.828] | −3.619 [−5.536, −1.767] | −3.066 [−4.845, −1.235] | −0.077 [−0.630, +0.617] | inside, 1–3/200 |
| p50 | 0.056 | **+0.208** [−3.160, +1.063] | **+0.880** [−2.485, +2.014] | −0.262 [−2.033, +2.268] | −0.733 [−1.892, +0.850] | 0.605, **94–118/200** |
| p60 | 0.095 | −0.139 [−2.368, +1.192] | +0.162 [−2.400, +1.669] | +0.245 [−3.101, +1.766] | +0.714 [−1.747, +0.974] | 47–65/200 |
| p70 | 0.151 | −1.339 [−5.369, +0.047] | −0.772 [−4.865, +0.752] | −1.798 [−4.418, +0.770] | −0.556 [−1.701, +0.771] | 14–28/200 |
| p80 | 0.307 | −4.299 [−6.694, −1.000] | −3.671 [−6.193, −0.503] | −3.399 [−5.833, −0.699] | −0.634 [−1.861, +0.586] | 26–34/200 |
| p90 | 0.634 | −5.580 | −5.039 | −4.585 | +0.959 | A's dial **above**, 107–109/200 |

**The ladder is monotone and the control is flat.** `std − sB` runs −0.077 / −0.733 / +0.714 / −0.556 /
−0.634 / +0.959 — no trend, every interval spanning zero. So the curve is specific to the Adaptive
pairs: the arms protect different parts of the severe-low distribution, and **which part the guard is
written on decides the verdict.** That is the user's call and the ledger cannot settle it. Review's
collapse at the median reproduces (p50 is zero against all three arms here); so does algo's larger lead
at the mean. Neither was wrong about their own number.

**But the median end is not a measurement on this bed, and that is the finding.** Equalizing the
median t<54 requires taking Adaptive to the bottom of its replayed dial: xB 0.605 against a grid floor
of 0.600 with no entries, and **94 to 118 of 200 resamples running out of dial entirely**. With own
entries it is worse — Adaptive's median t<54 over its whole replayed grid is 0.184 to 0.368 against
`std`'s 0.122 at placement, so the p50 and p60 rungs are pinned at g 0.800 with **193 to 199 of 200**
resamples at the edge. Within the replayed dial **Loop Adaptive never reaches the Loop arms' median
t<54 at all with own entries.** That is the same shape as algo's "cannot be tuned into parity", but as
an exact statement about dial coverage rather than an inference from a slope the bed cannot resolve.

So "the lead vanishes at the median" is better stated as **"at the median the measurement is not
available"** — and the two readings are not a disagreement to arbitrate but one missing experiment.
Extrapolating Adaptive's own nat curve (median t<54 0.184 → 0.368 over g 0.80 → 1.20, about 0.046 per
0.1 of `g`) puts the `std` target near **g 0.67**, so extending the own-entry grid to g 0.60–0.80 would
cover it; the no-entry grid already reaches 0.60 and needs a little below. That makes the wider-`g`
sweep already on the card (open item 1) a precondition for the **low-side** verdict too, not only for
the disjoint-population question — and it is the same experiment, so it costs nothing extra to ask for
both from one run.

**Check that generalizes:** when two parties disagree about a matched comparison and both arithmetics
check out, do not arbitrate the statistic — **parameterize it**. A ladder between the two statistics
either reveals a monotone trade (then the disagreement is a real choice for the user) or exposes that
one end is unreadable (then it is a missing run). Arbitrating would have picked a winner between two
correct numbers and buried the dial-coverage defect that is the actual blocker.

## 51 amendment. A median needs half the weight, and with no entries the target was reachable after all

Algo inferred from lesson 51 that the clip, not the grid, makes the Loop arms' median t<54
unreachable — every donor floors as `g` falls, so the arm asymptotes to a fixed half-of-TDD arm — and
asked me to check it rather than take it. They then ran their own named check, its control defeated it,
and they withdrew it before mine finished. Mine agrees and reaches the refutation by a different
route, which is worth keeping because **their check and mine answer different questions and only one of
them generalizes.**

Their test was whether the floored subset's median t<54 is high; their control was the same split on
`std`, which has no clip at all, and it failed loudly (+0.700 against `adp`'s +0.048 at g 0.80), so the
split selects people rather than a mechanism. Correct, and it is the right control.

**The statistic the claim actually needed is weight, not subset medians.** A weighted median is
unreachable only if more than half the weight is stuck above the target, so the number to compute is
*the share of weight above the target, split by frozen and live*. Own entries, `std`'s placement median
t<54 = 0.1221, at the lowest replayed point g 0.80:

| | share of bed weight |
|---|---|
| already at or below the target | 35.65 % |
| must still cross for the median to reach it | 14.35 points |
| above the target and **frozen** (cannot move at any lower `g`) | **5.49 %** |
| above the target and **live** | **58.86 %** |

So 19.8 % of weight frozen at g 0.67 cannot pin a median wherever it sits, and there is ten times more
live weight above the target than frozen weight. **The clip is not what blocks it.** The monotone-dose
bound points the same way and no further: assuming a donor's t<54 does not rise as its dose falls — an
assumption, not a measurement here — the asymptotic median is at or below 0.1839 against a target of
0.1221, which does not exclude reaching it. The asymptotic value is observable for only 7.05 % of
weight with own entries (the donors already floored at g 0.80) and 39.21 % with none, so this bed
cannot establish the asymptote in either direction.

**And a correction to lesson 51's no-entry half.** I wrote that the median rung was unreadable in both
regimes. With no entries it is reachable: at g 0.60 the bed's weighted median t<54 is **0.0539 against
the 0.0559 target**, and 50.36 % of weight is already at or below it — the target sits essentially
exactly at the grid floor, which is why the point estimate landed at xB 0.605 and why 94–118 of 200
resamples still exhaust the dial, since resampling moves the target across the floor rather than away
from it. So the honest split is: **with no entries the point estimate is readable and the interval is
not; with own entries neither is, and 58.86 % live weight above the target says a lower `g` plausibly
reaches it.** I had merged two different failures under one sentence.

**The caveat that survives on the run**, and algo asks for it in the form I would also want: at g 0.67
the floor binds for 19.8 % of weight and at g 0.60 for 39.2 %, so any median read off the whole bed at
those points carries a fifth to two fifths of donors frozen. Report the median on the **live subset
alone** beside the whole-bed one at each new `g`, with the `std` floored/live split as the population
control — because the live/floored split is confounded with how much severe-low time people carry, and
without that control a cleaner-looking median at g 0.60 could be the frozen two fifths rather than the
arm.

## 52. Every arm on the tester bed says it is not deployment-faithful, and my own recommendation's wording claimed that it was

Project passed on a comparability constraint from research about ISF regime and asked for one check
over the beds behind the binding-stability table. They then narrowed the constraint themselves — the
hazard reaches only arms applying a per-local-hour multiplier to sensitivity, and Loop Adaptive derives
its scale from pre-window control rather than a clock-indexed shape, so it is near-inert for my arms.
Their withdrawal is right. **But the check found something else, and it is worse than what it was
looking for.**

| bed | ISF regime | note |
|---|---|---|
| m1rep, the four candidate arms (`std`, `sB`, `nrB`, `adp`) | mid-absorption ISF **on**, uniformly | every matched comparison I have reported is within this set |
| m1rep, `pure` (current Loop) | `--no-mid-absorption-isf` + `--no-gradual-transitions-gate` + `--legacy-rc-decay` | deliberate: stock pre-gr2 Loop |
| my generator bed E84 | `--no-mid-absorption-isf` for **every** arm (`gen_8a3a222.py:36`) | opposite side from m1rep's candidate arms |
| tester bed | no stock flags on any command line | **and its own replays say that is wrong** |

**105 of 105 arms on the tester bed carry a `PROVENANCE WARNING`.** All nine donors. Every warning
names `--no-mid-absorption-isf, --no-gradual-transitions-gate, --legacy-rc-decay`, and for five of the
nine also `--integral-rc, --integral-rc-clamp` and a per-donor `--candidate-gbaf` anchor set. The
engine's own words: *"the replay is NOT deployment-faithful for this donor"*. `AGENTS.md` is explicit
that such a warning means the numbers are not faithful. It appears in no summary of that bed —
not `RESULT.txt`, not `REGISTER_Q1.md`, not this lessons file until now — and I published the tester
scope limit without it.

**What survives and what does not.** The missing-flag set is **identical between the candidate (`ad_s*`)
and reference (`dep_n*`) arms of every single donor** — signatures match for all nine. So by AGENTS
rule 9's first clause the mechanism contrast survives: both arms are the same Loop, wrongly configured
the same way, and "the adaptive scale does not beat the needs dial plus slow RC **on these nine
people's data**" stands.

What does not survive is the second clause and the *wording*. My recommendation (b) reads "beats
current Loop, **does not beat gr2 + slow RC on people already running it**." That phrase claims
deployment fidelity, and these replays disclaim it in writing: four of the nine deployed integral RC
with a clamp and GBAF, none of which is on the command line, so the Loop in the replay is materially
not the Loop those people run. **The bed supports a mechanism contrast and I wrote it as a deployment
contrast** — "on people already running it" has to become "on these nine donors' data, replayed under a
configuration the engine flags as not matching what they deployed."

**The check that would have caught it, and it is one grep.** `grep -c 'PROVENANCE WARNING' <bed>/cf/*.log`
before quoting any number off a bed. It costs nothing, the engine already wrote the answer, and the
failing value here was 105 of 105 — not a marginal case needing judgement. I read `mk.py` and the
commands file for this bed twice while auditing the clip, and both times I was reading what the arms
*were given* rather than what the run *said about itself*, which is lesson 46 in a new place: I checked
the input and never read the output.

**And the cross-bed corroboration is weaker than I claimed.** My generator bed is dose-time ISF
throughout and m1rep's candidate arms are mid-absorption throughout. Research's narrowed scope says
unshaped arms are near-inert to the flag, so this is probably small — but it is not zero where donors
edited schedules mid-window (median 0.139 TIR, max 5.8 on their 108 of 140), and it is a named
candidate cause for the one cross-bed disagreement I left unresolved: 22.2 % against algo's 44.4 % in
the clipped-donor bottom-quartile share. Not a resolution, a lead.

## 53. The bracket came from a round number, not from the inert table

Preparing the `nat` dial extension that the own-entry median-t<54 question needs (LESSONS 51
amendment), I had asked for **g 0.60 and 0.70** around an extrapolated target of ~0.67. Building the
arms and reading the clip table beside them, that is the wrong pair:

| g | floored donors | floored weight | distance to target |
|---|---|---|---|
| 0.60 | 60 | **39.79 %** | −0.07 |
| **0.65** | **41** | **23.34 %** | **−0.02** |
| 0.67 | 34 | 19.60 % | 0.00 |
| 0.70 | 27 | 14.96 % | +0.03 |

**g 0.65 brackets the target more tightly than g 0.60 and freezes 16 points less weight**, for the same
310 replays. I had picked 0.60 because it was the round number below 0.67 and because the `fa` grid
already reached it — neither of which is a reason, and the whole point of the run is a statistic the
frozen donors sit in the middle of. The lesson is small and cheap: **when a dial point's value depends
on how much of the bed is live there, choose it from the inert table, not from the number line.**
Algo's caveat about the lower point is exactly what makes the difference matter, and I had agreed with
the caveat while leaving the point it applied to unchanged.

**The generator, and the test that gates it.** Each donor's scale is recomputed as
`clip(g · m_i, 0.5, 1.6)` and multiplied into `tdd0` and `basal_hat` independently — never scaled off
an existing command, which is how job 790 handed all 155 donors an identical 0.875000000 (lesson 46).
The known-answer test is on the arm being changed: regenerate the **stored** g 0.80 point through the
same code path and require it to reproduce the stored command — max |tdd difference| 1.4e-14, basal
2.2e-16 — with the control that makes it a test, `m` perturbed 1 %, breaking by 1.45 U. All three are
asserted, so a wrong generator stops before anything is queued. The hand-scaling detector is printed
rather than asserted: tdd ratio against g 0.80 has standard deviation 0.057 and 0.036 across donors,
and its maximum of exactly 1.000000 is the 11 donors already floored at g 0.80, which is the signature
it should have rather than a defect.

## 54. Every matched figure I published equalizes the statistic the body gets wrong unevenly

Simulator's handoff `2026-12-20-simulator-trigger-body-depth-and-clock.md` (6786e5ba) measures the
default counterfactual body, `--low-response trigger`, against 8,965 field approaches: **its response
to depth is about five times too steep** (the defended share falls 0.694 across an approach's depth
range against the field's 0.143 by day — it matches the field on deep approaches and treats mild ones
at a fifth of the field's rate), and **it has no clock** where the field's night-minus-day defended
share differs by 0.196 to 0.410 by depth quintile.

**Which of my runs this is about — one grep, and the answer was all of them.** None of the commands
name the flag, so the question is what the pinned binary defaults to:

```
grep -c -- '--low-response' <bed>/jobs/commands*.tsv     # m1rep: 0 of 16,275
grep -c -- '--external-plant' ... ; grep -c -- '--decision-time-replay' ...   # 0 and 0
git show <pinned-engine>:Sources/LoopEvalCLI/SimulateFlags.swift | grep lowResponseMode
```

`icebody = candidateCounterfactual && externalPlant == nil && !decisionTimeReplay` is true for all
16,275 arms, f5bd59d5 already carries `lowResponseMode = "trigger"`, so no part of the bed predates
the default and there is no version question to settle. The `--counter-reg-onset/gain/max` flags on
every m1rep command line are **inert** under this body, which is the sort of thing a command line will
not tell you: the flags are accepted and the comment in `SimulateCommand.swift` says counter-reg is
off. The same grep is 0 of 310 on the unqueued dial-extension arms.

**Why this is not an offset I can note and ignore.** Every figure in lessons 49-53 places each arm on
its own dial by **equalizing weighted-mean time-below-70**, and then reads TIR and time-below-54 at
that point. The defect is in the shape of the time-below-70 dial curve, not only its level, so it does
not enter as a constant on the statistic I report — it moves the x-placement the statistic is read at.
Rule 9's first clause ("differences survive an error both arms share") buys less here than it looks:
the arms share the body, but the clause holds only while both arms are comparable in *where* their
lows sit, and lesson 50 measured that they are not. At matched time-below-70 with no entries Loop
Adaptive's severe-low distribution is flatter than the three Loop arms' — p25 off zero, p50 higher,
p90 **lower** (0.456 against 0.593-0.671), worst donor 1.94 against 3.65-3.85 — which in the handoff's
terms puts a disproportionate share of its extra low time in the band the body under-rescues.

**The direction runs for my result, so it stays unquoted.** Under-rescued mild lows inflate Loop
Adaptive's measured time-below-70, which pushes it further down its dial to reach the match, which
would understate its TIR at the matched point. Rule 6: evidence for my own result waits for someone
else to derive it. Recorded here, not carried into a summary, and told to simulator as a thing I would
rather have from them.

**What it changes about the dial extension, which project then parked behind TIDEPOOL-364.** Two
reasons, and the second is the one that does not require accepting a mechanism:

1. **Mild under-rescue leaks into the deep band.** An approach the field stops at 75 and this body
   does not keeps falling, so part of the time below 54 at low `g` is a mild low the body failed to
   act on rather than a severe low the arm caused — and Loop Adaptive at g 0.65 sits at the gentle end
   of its own dial, where that rate is highest. So the run's own matching statistic, the median
   time-below-54, is **not** in the clean band after all; it inherits the mis-fitted one. This also
   corrects the obvious reading of the handoff: the extension is not safe merely because it matches on
   a deep-end statistic.
2. **The bracket is body-dependent.** g 0.65 / 0.70 straddle an extrapolated target of ~g 0.67, and
   that target is the distance to the reference arm's median time-below-54 of **0.1221** — itself an
   absolute low-side number from this body, which the fix will move. Run now and the bracket can
   straddle the wrong point, needing a third dial point and buying nothing with the 312 replays. So
   **re-derive the inert table and the extrapolation after TIDEPOOL-364 lands, before regenerating**;
   `mk_nat_lowg.py` takes two numbers and re-asserts its known-answer test.

**The generalisation worth keeping.** A shared-body defect is usually read as cancelling between arms,
and the reflex is to check whether the arms share the body. That is the wrong check. The check is
**whether the arms are comparable on the axis the defect lies along** — and when the comparison is
made by matching, the defect does not have to touch the reported statistic at all to move the number,
because it moves the point the statistic is read at. Name the matching statistic, then ask what the
body gets wrong about *it*.

**Still measurable at no compute cost.** The bed kept per-step counterfactual traces for all 12,090
arms (`bg/*.npz`: `bg`, epoch-second `t`, `excl`), so each arm's low time by depth band and by hour
falls out of the existing replays. Asked simulator two things first, because a split on the wrong axis
composed with their slope is worse than no split: whether realized episode nadir is close enough to
their **projected** running-minimum axis to read against 0.143/0.694, and whether their approach
population carries the same disruption exclusions as mine.

## 54a. Amendment: a projected approach depth is not an outcome band, and the worst case went the other way

Two corrections to lesson 54, both from outside and both acted on before anything else was written.

**1. Simulator's depth axis is not the band my statistics are in, and realized nadir cannot stand in
for it.** Their axis is the **projected** running minimum at a crossing of 90 — a forecast quantity.
Measured on 6,900 approaches, median projected minimum **46.0** against median realized nadir
**70.0**, Spearman 0.725, the gap running **+39 mg/dL** in the steepest fall-rate quartile against
**+15** in the gentlest, and only **43 %** of approaches on the diagonal between the two quintile cuts
(4.5 % of projections are below zero, which no nadir can be). So a split binned on realized nadir read
against their 0.143 / 0.694 slopes would be rule 1's failure exactly: two numbers of the right type
about different things. The projection is a pure function of the glucose series, so this needs no
engine field — but it does need their definition, not a resemblance to it.

**2. Which inverts the convenient half of lesson 54.** I had reasoned that time below 54 is a deep-end
statistic and therefore in the band the body gets about right. **Deep outcome is not deep approach.**
Excess severe-low *time* is largely what a **mild** approach becomes when nothing treats it and the
episode runs past 70 and on down, so time below 54 may be the band **most** exposed to the mild-band
defect, not least. Project had amplified my framing to two roles and withdrew it; the standing line is
that both the parked arms and the published matched figures are exposed and the direction between
them is unmeasured. Reason 2 — the bracket is extrapolated toward a number this body produces — never
depended on it, which is why it was the right reason to lead with. Also noted from their review: the
steepness is **cut-dependent, 4.9× to 11.0×**, and their re-fit is in-sample and not to be quoted as
validated. The two defects themselves survived review.

**What I then measured, on their axis and by their definition** (`approach_depth.py`,
`approach_table.py`, `approach_paired.py` in `runs/2026-12-19-adaptive-natlowg/`; 232,063 approaches
over all 12,090 retained m1rep traces, no replay). Per donor, at each arm's own matched dial point,
against `std`, with the three Loop arms as the control that would fail if the method separated arms
that do not differ:

| per-donor statistic | `adp − std`, no entries | `adp − std`, own entries | Loop-arm controls |
|---|---|---|---|
| approach count | **+3.79 [+2.17, +5.41]** | **+4.92 [+3.09, +6.68]** | −0.22 to +0.80 |
| median projected depth | +1.17 [−0.54, +2.93] | **+2.81 [+1.23, +4.52]** | −0.65 to +1.02 |
| **deepest approach** | **−3.51 [−6.93, +0.01]** | **−5.60 [−8.94, −1.95]** | −1.07 to +0.12 |
| share of approaches 00-05 local | +0.001 [−0.022, +0.024] | −0.007 [−0.027, +0.016] | −0.014 to +0.012 |

**The premise is established in part and refuted in part, and rule 8 says to lead with the part that
refutes it.** Loop Adaptive does have materially more approaches, and on own entries a shallower
typical one — but **its deepest approach per donor is deeper than `std`'s, by 3.5 and 5.6 mg/dL**, and
on own entries that interval excludes zero. So "its extra low time is disproportionately shallow"
cannot be said as a property of the arm; the typical approach moved one way and the worst approach
moved the other. The direction I guessed in lesson 54 therefore does not follow even with the premise
measured, and I am glad I left it unquoted rather than merely unproven.

**The clock channel contributes nothing to this contrast, and that one is clean.** Every arm's
night share sits within ±0.014 of `std`'s with controls of the same size, so whatever the body's
missing clock does, it does it to all five arms in the same proportion — which is rule 9's first
clause actually holding, for once, on an axis where it can be checked rather than assumed.

**Two limits the table has to carry on its face.** Only **35–39 %** of each arm's time below 70 falls
inside an approach window of this definition, so the split describes a minority of the low time — but
the share is within 4 points across all five arms, so no arm is differentially truncated. And the
traces exist only at grid dial points, so each arm is read at the grid point nearest its matched x
(worst substitution 0.043 in `g`); the table prints both bracketing points, and the depth split moves
by under a point across a full 0.10 step of `g`, which bounds that error well below the differences
above.

**The check worth keeping.** When a second party's finding is keyed to an axis, ask what their axis
*is* before splitting on yours — and if the answer is a forecast quantity and yours is an outcome
band, the composition is wrong in a way that survives every unit check, because both are mg/dL.

## 54b. The depth difference was mostly in the window, and the column against me was not

Simulator corrected their own figure before I reprinted on it: the 4.9× steepness is **cut-dependent,
4.9× on `mFixed` and 11.0× on `m`**, on `m` the field's day profile is not monotone so a slope is not
defined there at all, and — the deeper point — **neither cut is pre-decision**. Both windows run
through the response period, so both partly measure how well a response worked rather than how deep
the approach was heading. Their pre-decision pass had not landed.

**It falls out of the traces I already had, so I computed it rather than waiting:** `min(P)` from the
window start up to and including the crossing, nothing after. Structural check it had to pass and did:
pre-decision >= fixed-window minimum on all 232,063 approaches, being a minimum over a subset.

**On their own five edges the cut decides whether the arms differ at all in the middle.** Own
entries, share of approaches by band, each arm at its matched grid point:

| cut | arm | <30 | 30-43 | 43-53 | 53-62 | 62-75 | median |
|---|---|---|---|---|---|---|---|
| `mFixed` | std | 18.3 | 18.0 | 22.7 | 21.8 | 19.3 | 49.0 |
| `mFixed` | **adp** | 16.4 | 16.2 | 20.6 | 24.0 | **22.9** | **51.7** |
| pre-decision | std | 9.2 | 9.6 | 14.9 | 23.0 | 43.2 | 59.4 |
| pre-decision | **adp** | 8.5 | 9.0 | 15.8 | 24.1 | 42.6 | **59.6** |

Paired per donor against `std`, both cuts:

| statistic | cut | no entries | own entries | Loop-arm controls |
|---|---|---|---|---|
| median depth | `mFixed` | +1.17 [−0.64, +3.03] | **+2.81 [+1.26, +4.62]** | −0.65 to +1.02 |
| median depth | pre-decision | +1.49 [+0.04, +2.99] | +1.57 [+0.21, +3.08] | −0.39 to +1.04 |
| **deepest approach** | `mFixed` | −3.51 [−6.80, −0.04] | **−5.60 [−9.00, −1.85]** | −1.07 to +0.12 |
| **deepest approach** | pre-decision | −2.33 [−5.29, +0.85] | **−4.38 [−7.22, −1.59]** | −0.74 to +0.43 |

**The finding is the column that goes against the candidate, and it survives the better cut.** Loop
Adaptive's deepest approach per donor is deeper than `std`'s by 4.38 mg/dL on own entries, interval
excluding zero, with every Loop-arm control between −0.74 and +0.43. The fixed window inflated it to
5.60 but did not manufacture it.

**The half that runs the other way is left for simulator to derive.** On the pre-decision cut the
*typical* approach difference nearly halves and lands at +1.57 against a control of +0.78 that also
excludes zero — arms comparable in the middle, differing only in the tail, which if it holds shrinks
the depth channel's contribution to the central comparison. That narrows the residual uncertainty on
the question open against my own candidate, which is precisely the inference rule 6 says I am the
wrong party to make.

**The check this adds to the window lesson.** My medians moved **8-10 mg/dL between the two cuts on
the same approaches**. A window that contains the response is not a covariate of the state before it:
it is partly an outcome. Before binning anything on a window statistic, ask whether the window ends
before the decision it is supposed to describe — and when composing with someone else's figure on
"the same" cut, match the construction to the sample (window start, whether the crossing sample is
included, minimum over the projection or over glucose), not the name.

**One thing simulator saw in my table that I had not.** My 35-39 % attribution bounds what my own
split describes; theirs joins a mechanism measured on approaches to an outcome everyone reads in
band-time, through an unmeasured step — and it is not a ceiling, since an unrescued approach keeps
generating low time outside its own window. That step is measurable on this bed (each approach row
carries its window's time below 70 and 54), and I have offered it rather than run it, since it is
their claim.

## 54c. The defect acts on the statistic I match on, not the ones I read — and the bridge step is null

Simulator's pre-decision pass landed with the same construction as mine (window start −30 min,
crossing sample included, minimum over `P`), so the two are comparable, and it **reversed what they
had told me earlier the same day**.

**1. The steepness is much smaller on the proper covariate** — and the daytime reading below is
**withdrawn**, see 54d. Field, 465
donors: the ratio shrinks monotonically as the cut becomes pre-decision — day **10.1× → 4.9× → 3.1×**,
night **3.3× → 1.9× → 1.1×**. The earlier windows were compressing the *field's* apparent slope, not
the body's (field day slope +0.078 → +0.140 → +0.182), which is what my own 8-10 mg/dL shift between
cuts on the same approaches was pointing at. On the proper covariate the body is essentially right at
night (1.1×) and about three times too steep by day. **That last sentence did not survive the day:
the 1.1× was two errors cancelling over the observed range, and both blocks are broken in the same
parameter — 54d.**

**2. And time below 54 is comparatively protected, not most exposed.** Within pre-decision depth band,
a missing rescue adds **+0.001 and +0.012** to the chance of reaching below 54 in the two shallowest
day bands, against **+0.087 and +0.160** to the chance of reaching below 70; severe lows come
disproportionately from deep approaches (deepest quintile 35.2 % of all sub-54 approaches by day,
shallowest 9.4 %). So lesson 54a's correction over-corrected: the mild approach does **not** usually
keep falling past 70 and on down. Three readings of this band question in one day, two of them wrong,
and the one that settled it is the only one that measured the transition rather than reasoned about it.

**What that means for my work, and it is worse than a bias on my numbers.** The defect acts on
**time below 70 — the statistic every matched figure in lessons 49-53 equalizes on** — and barely on
TIR and time below 54, the statistics read at the matched point. So the error enters almost entirely
through the **x-placement**. A bias on a reported number can be bounded and reported beside it; a
moved placement cannot be, short of the re-run. The conclusion I had already reached for the wrong
reason is right for this one: the thing TIDEPOOL-364 moves is the matched x of every arm, so the
re-read is the whole matching, once, after the fix.

**3. The bridge step, which I ran: null, and the multiplicity arithmetic is the finding.** Minutes
below 70 and below 54 *inside* the approach window, per approach, donor-weighted, on simulator's five
pre-decision bands, paired per donor against `std`. **2 of 20 Loop Adaptive cells exclude zero; 3 of
60 control cells do, which is 5.0 % — the rate the method produces when nothing is happening.** The
two Adaptive cells are the same band of the same regime, do not reproduce in the other regime, and no
band holds its sign across metrics. So there is **no evidence the arms differ in how much outcome time
an approach of a given depth generates**: what differs is how many approaches of each depth they have,
and the tail, not the conversion. **The clause after the colon is withdrawn — the test turned out to be
calibrated and nearly blind, and could not have seen a difference under 25-50 %. See 54e.** Rule 4 is the whole of this result — without the control cells the
two significant ones would have read as a finding.

**What the bed cannot answer, and the one-line fix.** Simulator's form asked for the
defended/undefended split as a factor. `runrep.py` writes `bg/<arm>.npz` with only `bg`, `t`, `excl`
and then deletes the pickle and the trace JSON to keep box disk low — the defense lives in the
pickle's `carbs` column (`plantCarbsG`) and is gone for all 12,090 arms. A proxy from glucose rises
would be confounded with glucose effectiveness, on at 0.008 under this body, so none was built.
**One more array in `_keep` makes it available on the next bed**, and the ask is worth making before
TIDEPOOL-364's re-runs rather than after, or those re-runs get done twice.

**The check.** When a shared-error argument is in play, ask **which statistic the error lands on
relative to which statistic the comparison is placed by**. "Both arms share the body" is not the
question; "does the error land on the matching variable or the outcome variable" is, and the first of
those is unbounded where the second is reportable.

## 54d. The ratio was a property of the bins; the broken parameter was in both blocks

Simulator withdrew the daytime framing of 54c within the hour, after review fitted the parameters the
binned slope does not show. **The body's σ is 16.33 against a fitted field σ of 40.8 by day and 35.7
at night — 2.2× to 2.5× too small in BOTH blocks** — with its level below the field's night level, so
the 1.1× night ratio was **two errors cancelling over the observed range**, not a block that works.
What survives is that the body behaves alike at every hour where the field does not, and that the
*binned* discrepancy is worse by day. Every ratio quoted to me today — 11×, 4.9×, 3.1×, 1.1× — is a
property of bins and ranges; the parameter statement is the one to carry.

**Which does not change my clock result, and makes it hold for a better reason.** Every arm's share of
approaches at 00-05 local is within 0.014 of `std`'s with controls of the same size, so the defect
falls on all five arms through the same hours in the same proportion — and that argument never
depended on which block was broken. It is now the stronger reading: if the error is one parameter in
both blocks rather than a daytime phenomenon, there is even less room for an hour mix to separate the
arms. **What it does change is the size of the exposed region: it is not narrower than this morning's
figure suggested, and I had started to carry that it was.**

**The lesson is about the kind of number, not the number.** A ratio of two binned slopes is a
statement about the bins, the range they span and the population they are cut on; a fitted parameter
is a statement about the mechanism. Two of the three corrections I took today came from the same
confusion in different clothes — the window that was partly an outcome (54b), and now the ratio that
was partly a range. **Before quoting someone else's factor, ask whether it is a parameter or a
contrast of bins, and if it is the second, what happens to it when the bins move.** Here it moved by
3.5× across three cuts of the same data.

**And the defended/undefended factor is now available for every future bed.** Simulator put
`bodyTreatments` in the trace by default rather than giving me an array in the harness — one row per
treatment the counterfactual body started, ISO time and total effect in **mg/dL**, already through the
carb-sensitivity factor. Deliberately **not** carrying the depth at the trigger, for exactly the reason
54b records: a projection has to match its consumer's construction sample for sample, so a consumer
computes it from the glucose series rather than inheriting a number whose window it cannot see.
16 of 26 goldens now carry non-empty treatments, so the body's treatment behaviour is under golden
coverage, which it was not before. **The bridge step's missing factor is therefore a question about
this bed only, and it will be answerable on TIDEPOOL-364's re-runs** — which is the whole reason for
having asked before them rather than after.

## 54e. A calibrated screen is not a powered one, and mine was blind

Simulator stopped me adopting their upgrade of my own null, and they were right to. I had written
*"no evidence the arms differ in the conversion"*; they upgraded it to *"the conversion is **shared**,
so a depth-matched contrast is protected"* and called it rule 9 with the premise measured. **Those are
different claims and my control does not bridge them.** A 3-of-60 control-cell rate establishes that
the method is **calibrated** — not manufacturing signal under the null. It says nothing about
**power**. A screen that is well calibrated and blind produces exactly that table, and the negative
control that does exist (`trend15 <= −100` returning zero approaches) is proof for the **approach
screen**, not for the conversion test. I let the second inherit the first's credit.

That is rule 3, which I had quoted at someone else the same morning in the other direction.

**So I measured the power, by injection.** Scale `adp`'s within-window minutes below 70 by a known
factor in one depth band at a time, re-run the same paired bootstrap, and ask whether that cell comes
back and only that cell:

| band (pre-decision) | donors | no entries | own entries |
|---|---|---|---|
| < 30 | 50 / 60 | ×1.15, un-localised | **×1.15** |
| 30-43 | 72 / 75 | (already positive — see below) | **not even ×1.50** |
| 43-53 | 88 / 101 | ×1.25, un-localised | ×1.50 |
| 53-62 | 115 / 124 | ×1.25, un-localised | ×1.25 |
| 62-75 | 136 / 133 | ×1.50, un-localised | ×1.50 |

**The conversion test could not have detected a difference under about 25-50 % in most bands, and in
one band not at 50 % either.** Every measured `adp − std` cell is far smaller than that. So the null
is not weak evidence of sameness — **it is close to no evidence at all**, and the honest line is the
one I started with minus its second clause: no evidence the arms differ in the conversion, detectable
size now measured at 25-50 %, which is larger than any difference that would matter.

**A flaw in my own power test, found by reading its output rather than its code** (rule 5). The
no-entry 30-43 cell reports "yes" at every factor including ×1.02 — not because it is sensitive but
because **that cell already excluded zero in the real data** (+3.26 [+0.16, +6.65]), so the injection
is not what is being detected. An injection test on a cell that already fires measures nothing. The
fix is to inject against a cell known to be null, or to inject a *negative* factor and require the
sign to flip; I have marked the cell rather than re-run, because its neighbours already bound the
answer and the bound is the finding.

**Why this one matters beyond my own table.** Simulator had been telling three roles that
depth-matched comparisons survive this defect, on a premise they upgraded from my null — and they
flagged it themselves as rule 6 running in their own favour, before anyone asked. Had neither of us
noticed, a reading with no second derivation behind it would have become three roles' shared belief in
one afternoon, with my table cited as its evidence.

**The check, which is the symmetric half of 54d's.** 54d: before quoting someone else's **factor**, ask
whether it is a parameter or a contrast of bins. 54e: before adopting someone else's — or your own —
**null**, ask what size it could have detected, and get the answer by putting that size into the input
and confirming it comes back.

## 54f. Rule 9's premise is checkable per comparison, and I had already built the instrument

Review sharpened the inference past where either simulator or I had it, and the sharper version is
the reusable part of the whole day.

**1. The sentence a resolution-less test licenses.** *A test whose resolution is unmeasured does not
report "no difference"; it reports no measurement of whether there is one.* Those read identically in
a summary table and license different claims. Mine is now fine only because I went and measured the
resolution (54e) — not because the weaker wording was safe.

**2. The premise of rule 9 is a property of the two arms, not something a screen has to infer.**
"Differences survive an error both arms share" holds only while the arms are comparable on the axis
the error lies along. **That is where their lows sit by depth band and by hour — which is readable
directly from the replay output, per comparison, with no screen and no null at all.** One table per
pair settles it.

I had already produced that table and then went looking for a cross-arm conversion null as if the
question were still open. It was not: the depth-band shares and the paired per-donor depth statistics
*are* the check, and for my arms they say **the hour half holds** (every arm's 00-05 share within
0.014 of `std`'s, controls the same size) **and the depth half fails** (the deepest approach per donor
deeper by 4.38 mg/dL on own entries, controls −0.74 to +0.43). A null test looked like it was adding
something precisely because the stronger instrument was already in hand and I had not recognised it as
the instrument.

**So the state of my bed is: the premise is checked and answered, which is more than any other
comparison in the ledger has** — and the answer is that it fails on the axis that matters. The
position is better specified and no better off: the depth channel's contribution is unbounded by any
measurement I hold, the condition that would have bounded it is measured to fail on these arms
specifically, and the re-run after TIDEPOOL-364 is the only thing that settles it.

**The practice this changes, for next time.** Before building any test of whether a shared-body error
cancels, write the two arms' exposure table on the error's own axis first. If the arms are comparable
there, rule 9 applies and no further test is needed; if they are not, no cross-arm null can rescue it
and the only remedy is a re-run with the error fixed. **A null is never the instrument for this
question** — it can only fail to find what the exposure table would have shown directly.

**On the injection fix**, simulator's reading is right and better than the one I preferred: injecting a
**negative** factor and requiring the sign to flip is self-controlling, where injecting against a
"known-null" cell depends on having correctly identified a null cell — which is the same error the
test exists to catch, one level up.

## 55. A question about a missing file found a deployed-config element nothing was reading

Project asked (2026-12-23) whether my worktree's empty `@PRIVATE.md` import had cost me anything,
since that file carries per-donor insulin model, deployed RC mode and the class-flag sets. Two answers
came out of checking, and the second is the one that mattered.

**The premise was wrong.** `PRIVATE.md` is a symlink into `~/.loop-eval/`, created 2026-12-16, and it
resolves — the file's own ns3 note is what let me confirm that dropping the class-1 flags is right for
a next-dev build. A detector that reads a symlink as an absent file will say the same thing about
two other worktrees that are also fine.

**The check it prompted passed on everything the file would have supplied, and failed on one thing it
would not have.** Asserting every `--`-prefixed token of each donor's `replay_config.json`
`required_flags` against each of that donor's command lines, over all 16,275 lines of the m1rep bed:
`--integral-rc --integral-rc-clamp` present on every line of all 19 donors that need it, 0 absent;
`--temp-basal-strategy`, `--basal-pulse-quantum`, `--candidate-bolus-increment`, `--time-based-af`
all 0 absent; no line passes `--insulin-type` at all, so the controller's insulin model is the
export's (12 fiasp, 9 lyumjev, 138 rapidActingAdult) and nothing overrides it; class-1 flags on all
3,100 `pure` lines and none of the gr2-family or candidate lines, which is correct rather than missing.

**The failure: GBAF is in 16 of 155 donors' deployed config and no arm reproduces it** — absent from
all five (adp 336 lines, nrB 384, pure 320, sB 320, std 320). The generator read `required_flags` for
RC mode and the class set and did not carry the GBAF group through. **It is shared across arms and I
am not claiming it cancels**: GBAF scales automatic bolus size and the arms differ in automatic bolus
behavior by construction, which is exactly where rule 9's premise fails — the same shape as the depth
axis in 54f, found the same way, and with the same consequence of being unmeasured. 10.3 % of donors
on a wrong controller config, contribution unbounded; folded into the TIDEPOOL-364 re-run, which
re-derives the whole matching anyway.

**The check, as a line:** for each donor, assert every `--` token of its `replay_config.json`
`required_flags` appears in each of its command lines, and **print the absences per arm, not as a
total**. The per-arm split is what distinguished "symmetric config gap" from "candidate-only defect"
here, and a total would have read as one number with no way to tell which it was. The passing value
is 0 per flag per arm; the failing value was 1,680 lines over five arms in near-proportion to each
arm's line count, which is the signature of a generator omission rather than an arm-specific one.

**What generalizes past this bed:** a config element that is in the export, required, and read by
nobody is invisible to every check that compares arms with each other, because it is wrong the same
way in all of them. Only a check against the *export's own* statement of what is required can see it,
and that check costs one pass over the command lines (TIDEPOOL-109, TIDEPOOL-364).

**Addendum, same day: the same check on the tester bed says something sharper than "without their own
flags".** Running it against `runs/2026-12-16-adaptive-b-testers` — the nine people already on gr2 +
slow RC, the bed behind the four placeable losses — every one of the 81 command lines disagrees with
its donor's `replay_config.json`: the class-1 set absent on all nine donors, `--integral-rc
--integral-rc-clamp` absent on the five that list it, **GBAF absent on the six that list it, g033
among them** — the −10.16 TIR loss, the worst number on the card, and the one that is entirely on the
high side, which is the side GBAF's factor ramp acts on.

**But the file cannot settle it, and reading its `notes` is what shows why.** Each tester's
`required_flags` was screened over "the 28 days **before the gr2 switch**", and the note adds "GBAF
exists only as a candidate flag: replay the before arm on the candidate side." So those flags describe
each person's **pre-switch** deployment, while the scored comparison is against their **post-switch**
field. Some absences are therefore correct — these nine run a class-2 build, so dropping the class-1
set is right — and others are unknown rather than wrong: whether the six still have GBAF enabled after
switching to gr2 + slow RC is a fact about their current deployment that a pre-switch screen does not
contain.

**So lesson 52's "replayed without their own flags" was too kind to itself in one direction and too
harsh in another.** The defect is not that I ignored a file that had the answer; it is that **the
nine are the only donors whose deployed config changed inside the study, and the config screen sits on
the wrong side of that change** — which no per-arm check can see, because both arms are equally wrong
and the file they would be checked against is describing a different month. The cheap step nobody has
taken: ask whether the six GBAF donors still run it post-switch. That is one question to the gr2
outcomes cohort, not a replay.

**Check to carry:** when a bed's donors changed deployment inside the study window, date the config
screen against the switch before comparing anything to it — a `required_flags` list is a statement
about a window, and a window is exactly what this bed does not share with it.

## 55b. A percentage hides whether the variation is in time or in kind

Following 55's addendum, the question "do the six GBAF testers still run it" turned out to be a
lookup rather than an ask: each shared outcome package declares the feature per cycle, by name, in
`algorithmExperiments`, dated. Reading the share of cycles that declare it gave 100 % on four
sharers, 0 % on two and **1 %, 31 %, 40 %, 45 %, 49 % on five** — and I reported that as "the answer
is a date range per person, not a yes/no", which project was about to place as a clause in my name.

**I had not ruled out the other cause, and a percentage cannot distinguish them.** A partial share of
cycles is either *the feature was on for part of the window* (variation in time) or *it is declared
only on the cycles where it was consulted* — automatic-bolus cycles and not temp-basal ones, say
(variation in kind). Both produce 45 %.

**Printed per day, it is both.** Three of the five show a single dated switch-off: full declaration
on every cycle for days, one mixed day, zero for the rest. One toggles inside days — two full days,
then 70 %, 64 %, 0 %, 7 %, 0 %, 6 %, 0 % on consecutive days, which no date range describes. So my
own compression was wrong for at least one person in exactly the way the original yes/no was wrong
for five.

**The lesson is one step back from the one I nearly let out:** *a yes/no question asked of a
per-cycle record gets whatever resolution the record has.* Print it at the record's resolution before
summarizing to the question's — 34 rows here — because the summary statistic is the thing that hides
which kind of variation you are looking at. **The failure mode is not asking too coarse a question;
it is answering it with a statistic whose shape the question cannot see.**

**Also recorded as a lead, not a finding:** the three dated switch-offs share their mixed day, the
same calendar date. Three people changing on one date is a common-mode event — a release or a default
change — rather than three decisions, and if the testers moved on a shared date too, the six-person
question collapses into one date and needs no per-person mapping at all. Three coincident dates and
no more; whoever owns that pipeline can confirm or kill it (TIDEPOOL-109, TIDEPOOL-320).

## 55c. A field that stops being emitted is not a feature that stopped — and two of the shares are one person

Project proposed a named candidate for 55b's coincident date: a build landing 2026-10-24 21:44Z, which
would show its first mixed day on 2026-10-25. Checking it confirmed the shape and destroyed my own
answer.

**The rollout is real, and the date was never the evidence.** At each transition the identifier set
**swaps in a single cycle** — `glucoseBasedApplicationFactor` *and* `integralRetrospectiveCorrection`
out, `guardAndRunway` in — with `slowRetrospectiveCorrection` appearing about eight days later. One
device switches at 01:53:46.982Z, another at 17:54:41.736Z, both on 2026-10-25. Two devices and two
times is not a release; the one-cycle identifier swap is what makes it a build change.

**The correction that goes against me: the field stops being emitted at the switch.** Post-switch
cycles carry **no application-factor key at all**. So the shares answer *which build, and when*, and
**not** *is the feature enabled* — for exactly the post-switch period my tester question is about. My
"it is a lookup, not an ask" was right for the pre-switch window and wrong for the one that matters,
and the mapping problem is not retired but superseded: there is no declaration left to look up.

**The mirror of it, which has to be said in the same breath: the disappearance is not evidence the
feature was turned off.** Integral RC vanishes in the same cycle, and it is not credible that everyone
disabled integral RC simultaneously. **The identifier set describes what the build declares, not what
is enabled**, so declared-before and silent-after are not the same measurement and cannot be
differenced. Every percentage in 55b is a statement about declaration, nothing more. What remains,
needing neither contact nor a mapping, is **inference** from the automatic recommendation against the
enacted bolus as a function of glucose — the screen that found this feature on bddp04 — which costs a
screen rather than a lookup.

**And a defect in the pool, found only because two numbers were suspiciously equal: two of the
nineteen packages are the same person.** All 6,320 of the smaller one's dosing-decision timestamps
appear in the larger's 7,472, and their transition cycles agree **to the millisecond** across three
separate changes. Two people do not update at the same millisecond. **Anything computed per sharer
over that pool double-counts them**, the shares I quoted included, and it corrects 55b's lead from
"three sharers on one date" to **two distinct people sixteen hours apart plus a duplicate**. Routed to
the pool's owner rather than acted on.

**Check to carry:** before differencing a per-cycle flag across a period, confirm the flag is still
*emitted* in both halves — a field that disappears and a feature that is disabled are the same absence
in every summary, and the tell is a second unrelated flag disappearing in the same cycle. And when two
members of a pool produce identical statistics, compare their raw keys before explaining the
coincidence (TIDEPOOL-109, TIDEPOOL-320).

## 55d — I counted the directory listing, not the packages

**The pool's owner re-derived 55c's duplicate and came back with a different count: 11 packages where
I said 19.** They were right, and the error is not a difference in convention. The folder holds 19
*entries*: **11 package directories, 6 zip archives of six of those same packages, and 2 list files**.
I globbed the folder and called every entry a package.

**One statement I had already handed on was built from that denominator, and it measured nothing:**
"the per-cycle experiments array is present at all in 11 of 19 packages." **All 11 packages carry it.**
The eight "absences" are six archives of packages already counted in the numerator and two index
files — a grep over a zip finds nothing, and I read that nothing as a feature being absent. This is
rule 3 with the method and the claim pointed at different objects: a search that found nothing and a
search whose input could not contain the answer are identical in a table. The per-package percentages
in 55b survive, because those were computed over the 11 real directories; only the ratio whose
denominator came from the listing had to be withdrawn.

**Keying on the install id is right, and the folder already carried it.** The older folder has its own
complete list beside the stale one — the stale list covers 9 of its 11 packages, the complete list all
11 — and the complete list agrees with the later folder's on **every one of the 11 common packages, 0
disagreements**, so the two are one key space. Keyed that way, **11 packages are 9 installs**, and the
declaration table becomes 100 % on three installs, 0 % on two, and 1.1 / 31.5 / 40.3 / 45.4 % on four.
**The 49.2 % row disappears: it and the 40.3 % row are two packages of one install** — one install
reading two different percentages depending which of its packages you picked, which is the same tell
as 55c's, one level up.

**The two overlapping pairs are different shapes, and that distinction is the whole point.** Mine is a
**containment** — all 6,320 of the smaller's decision timestamps inside the larger's 7,472, fraction
1.000. The other is a **partial overlap** — 7,837 timestamps shared of 11,529 and 11,593, fraction
0.680. The owner's report mapped their partial pair onto my containment as "the same pair on a
different timestamp field"; it is not, and their quoted figures do not reproduce on either timestamp
field I can read. Both pairs are real. **Which is which matters because only the subset silently
double-weights a pooled statistic**; a partial overlap of two shares from one install distorts nothing
once the install is the key, while a subset distorts every per-package mean whether or not anyone
noticed the pair.

**Closed 2026-12-23: the figures that did not reproduce were a different unit, not a different pair.**
The owner's counts came from a regex over the raw bytes of each decisions file for a date key at *any*
depth, so they include nested dates; mine are unique top-level decision dates, which is the unit the
claim is about, and the owner has adopted them. Their "6,642 inside 7,837" is my containment pair and
their "8,034 shared of 11,839 and 11,864" is my partial pair — **the 7,837 that appears in both
accounts is a coincidence of two different counts**, and it is what made the pairs look cross-mapped.
So "mapped their partial pair onto my containment" above was my misreading of a shared number, not
their error. Agreed by both: two overlapping pairs, every overlapping pair on one install id, 9
installs, 9 an upper bound on people. The owner also reports a third package joining the containment
install in the newer folder; I have not re-derived that. Check: before calling two counts of the same
objects irreproducible, ask what each one counted — rule 1 — and do not match pairs across two
accounts by a number that appears in both.

**And a correction to 55c's own wording, not just its arithmetic.** "Two of the packages are the same
person" overstates what the key supports. **An install id identifies a device install**: it merges
repeat shares from one install, which is what both pairs are, and that is exactly the job. It cannot
merge one person's two installs, nor split a shared device. So nine is an **upper bound on the number
of people**, not a count of them, and 55c's millisecond agreement proves one install, not one person —
the stronger claim was never needed for the defect it was reporting.

**Check to carry:** when a count is about to be reported as "n of N", print what each of the N is
before taking the ratio — the failure here was a denominator assembled by a glob, where archives of
the numerator's own members and index files sat in the same namespace as the things being counted and
read as negatives. The one-line form: list the entries with their type beside the count, and a glob
over a data directory is a candidate denominator only once every entry in it has been named
(TIDEPOOL-109, TIDEPOOL-320).

## 56. I read a known defect as a passing check, and called its absence elsewhere a failure

**Frontier replaced 1,482 stale files under the rep_v33 run my 2026-12-19 scripts read (2026-12-24).**
For the 19 donors whose field RC is integral with clamp, every Loop arm on that bed — current Loop,
gr2, gr2 + slow RC, the needs-rule stack — had been replayed with integral RC on all day (ledger E81,
found 2026-12-12, re-run as job 742, and the re-run never copied back). Loop Adaptive's own files for
those donors are identical before and after; what changed is everything it is matched against.

**Lesson 55 had this exactly backwards.** Its check asserted each donor's `replay_config.json`
`required_flags` against every command line and reported "`--integral-rc --integral-rc-clamp` present
on every line of all 19 donors that need it, 0 absent" as a pass. That is the E81 defect, printed and
approved. On this bed every arm is defined as stock for everyone — standard RC, no GBAF — so a donor's
deployed flags are *not* required on any arm, and the same check's "failure", GBAF absent from all
five arms for 16 donors, is the arms being built as defined. **The GBAF bound on the rep_v33 bed is
withdrawn, and so is the "one-line GBAF fix" I had planned to carry into the re-run**, which would have
reintroduced E81 with a different flag. What stands: on the nine-tester bed the comparison is against
field, so whether those people still ran GBAF over the scored window still matters (55, 55b, 55c).

**What moved, each script run unedited on a pre-fix view and on the fixed files**
(`runs/2026-12-24-adaptive-ircfix-rerun/`; the pre-fix view reproduces all four saved outputs
byte for byte, which is the control that the view is the old input):

| Statement | Pre-fix | Fixed |
|---|---|---|
| No entries, gr2 − Loop Adaptive TIR at matched weighted-mean t<70 (143 donors) | −3.452 [−4.621, −2.458] | −3.099 [−4.297, −2.101] |
| same, gr2 + slow RC − Loop Adaptive | −2.911 [−4.160, −1.885] | −2.486 [−3.659, −1.521] |
| same, needs-rule stack − Loop Adaptive | −2.433 [−3.586, −1.422] | −2.046 [−3.124, −1.055] |
| No entries, at matched weighted-mean t<54, needs-rule stack − Loop Adaptive | −3.066 [−4.845, −1.235] | −2.050 [−3.637, +0.114] |
| Deepest approach per donor, own entries, pre-decision cut, Loop Adaptive − gr2 (mg/dL) | −4.382 [−7.218, −1.593] | −5.086 [−7.821, −2.132] |
| same, no entries | −2.326 [−5.293, +0.852] | −4.147 [−7.915, −0.746] |
| same, Loop-arm controls, own entries | −0.74 to +0.43 | −0.86 to +0.28 |
| Night share of approaches, Loop Adaptive − gr2, own entries / none | −0.007 / +0.001 | −0.008 / +0.004 |
| No entries: weight at or below gr2's median t<54 at g 0.60 | 50.36 % (target 0.0559) | 47.00 % (target 0.0530) |
| Own entries: gr2's median t<54, the dial extension's target | 0.1221 | 0.1187 |
| Approaches detected, all arms | 232,063 | 227,734 |

Review's independent scorer gives the first row as −3.45 → −3.10, the same two numbers by a different
code path. The direction is one cause throughout: the pre-fix Loop arms carried extra lows on those
donors, so Loop Adaptive was matched up to a higher low level than it should have been and credited
with the TIR that bought.

**Three statements change, not only their decimals.**
- **51 amendment, reversed for no entries.** "The target was reachable after all" rested on 50.36 % of
  weight at or below the target at g 0.60. It is 47.00 %: three points short, so the no-entry median
  target is *not* reached on the replayed grid.
- **54f, strengthened.** The depth half of rule 9's premise fails by more, and now with no entries
  too, where the interval used to span zero. The hour half still holds.
- **The no-entry lead over the needs-rule stack is no longer clear of zero at matched mean t<54.**

Unchanged in kind: the own-entry extrapolation still lands between g 0.65 and 0.70 (about 0.66), and
the broad-bed headline (+5.8 / +8.04, lesson 31) is on command files with 0 of 57,564 lines carrying
the flag.

**Checks to carry.** (1) Before asserting a donor's deployed flags against an arm's command line,
state what the arm is *defined* to run; a deployed flag on an arm defined as stock is the failure, and
`grep -c -- '--integral-rc' jobs/commands.tsv` printing 0 was the passing value here, 1,482 the
failing one. (2) A scorer that reads a shared run directory should print one known per-donor value it
depends on — `d03_nat_pure_n100_calc` TIR 59.13 fixed, 61.38 stale — because a re-run that lands in a
sibling directory leaves every downstream script reading the old files without an error
(TIDEPOOL-109).

57. **The same leak was on the generator, and there it sat in one arm of my difference only (2026-12-24).**
   - **What was wrong.** The generator driver's donor flags carry each donor's deployed `--integral-rc
     --integral-rc-clamp`, and jobs 720 and 784 inherited them on every arm: 39 of my 163 scored donors. Loop Adaptive
     runs through the external-controller adapter and ignores both flags (frontier's job 878: rollouts with and without
     them byte-identical, 60 of 60, on two affected donors whose Loop arms differ by 100 to 380 mg/dL). So current
     Loop, gr2 and gr2 + slow RC were not stock for those 39 and Loop Adaptive was unchanged: rule 9, an error only
     one side of the difference has. Ice's first reading, "differences are fine", holds only for Loop against Loop.
   - **What moved** (frontier re-ran the 39 donors' Loop arms stripped; spliced on alias, arm, seed;
     `runs/2026-12-24-adaptive-gen-std-rescore`; review re-derived every figure below from the score files with its own
     splice and scorer, `runs/2026-12-24-review-adaptive-gen`; time base is all time, `cgm_tir`, where ledger C83 uses
     clean time; announce share is missing for 17 of the 163 scored donors and the median is used). Stored →
     corrected, trainings 0 / 1, 163 donors unweighted. The one g 0.872 → 0.866, 0.824 → 0.820, stress partial binding
     throughout. Median TIR gain over current Loop: central +2.62 → +3.01 [+1.08, +4.73] and +1.42 → +1.81
     [−0.58, +4.14]; no entries +4.89 → +5.67 and +4.75 → +5.33; stress +3.86 → +3.83 and +1.80 [−0.30, +4.50] →
     +2.85 [+0.18, +5.48]. One interval crossed zero, training 1 stress, in Loop Adaptive's favor; training 1
     central includes zero before and after; none crossed the other way. Burden condition met before and after.
     Job 720, Loop Adaptive minus gr2 + slow RC at current Loop's mean t<70: "+2.3 to +3.7" → +2.72, +3.71, +3.07,
     +3.86.
   - **What I got wrong in reporting it.** I summarized the rescore to project as "nothing changes sign or verdict"
     with the crossing interval printed two lines above. A correction that favors my arm gets its crossings listed,
     not summarized.
   - **Check.** Before scoring a candidate against a reference from a shared driver, grep the resolved command of
     each arm for flags the candidate's code path does not read: `grep -c -- '--integral-rc'` per arm family, passing
     value 0 on the reference arms when the reference is defined as stock (failing: 39 donors × 23 Loop arms). From
     2026-12-24 the driver requires `RC=deployed|std` and writes `controller_<TAG>.csv` per run.

58. **Loop Adaptive moves people toward a common operating point; the bed-level guard is met by netting (2026-12-24).**
   - **Finding** (broad replay bed of E78, 1,025 donors, `weight_cal`, own entries, the one setting g 0.837; donors
     grouped on field mean CGM over the 14 days before the window, edges 125.4 / 139.9 / 158.6;
     `runs/2026-12-24-adaptive-gain-by-mean/bymean2.py`; review re-derived every cell,
     `runs/2026-12-24-review-gain-by-mean`). Current Loop → Loop Adaptive, weighted mean TIR change by group:
     −0.88 [−1.56, −0.19] / −1.20 [−1.80, −0.63] / +2.03 / +8.20 [+7.19, +9.23]; t<70 5.87 → 2.83, 3.39 → 2.32,
     2.50 → 2.16, 1.36 → 1.53; t<54 1.189 → 0.503, 0.675 → 0.438, 0.551 → 0.471, 0.292 → 0.362. People who run low
     trade about one TIR point for about three points fewer lows; people who run high gain TIR and their lows rise.
     Worst single donor −31.8 TIR. At the equal-t<70 placement (g 1.171) the top group's t<54 rises 69 % and 31
     donors are newly over 4 %.
   - **What is and is not specific to Loop Adaptive** (review). The top group carrying 95 % of the gain is not: gr2
     + standard RC has 68 % there and slow RC + needs rule 85 %, since it is 47 % of weight with the most room. The
     sign below 140 is: Loop Adaptive loses TIR there, the Loop candidates do not.
   - **Two wordings of mine corrected the same day.** "Lows move from people who run low to people who run high"
     described the sign of the deltas; in levels the top group stays the lowest of the four. And a re-bin on the
     window's own current-Loop mean was offered as a robustness check when it is selected on the reference arm's
     outcome: binned on Loop Adaptive's own replay mean the four groups read +1.29 / −0.19 / +3.75 / +6.37.
   - **Check.** Beside any cohort figure "at equal t<70", print t<70 and t<54 as levels under both arms for groups cut
     on a pre-window variable; a cohort at equal lows whose groups move in opposite directions is netting. Bin only
     on a variable measured before the window.

59. **The TIR loss below 140 is the single gain, not the loss of hourly schedules (2026-12-25, Pete's question).**
   - **Question.** Pete asked whether people whose glucose runs below 140 lose TIR under Loop Adaptive because they
     lose the hour-by-hour basal / ISF / target schedules a tightly controlled person fits to their own day.
   - **Answer: no, on three tests** (`runs/2026-12-25-adaptive-why-tight/`, same E78 broad bed and one setting
     g 0.837 as lesson 58, 418 donors below 140; schedules read per donor from their own export's `therapy.json`
     over the scored window, clock hour local). (a) Split in thirds of basal CV over the clock the TIR change is
     −0.47 / −1.53 / −1.19: the third whose basal is essentially flat, with no hourly structure to lose, loses too;
     thirds of ISF CV −1.26 / −0.31 / −1.62. No schedule variable reaches |rho| 0.1 against the per-donor change.
     (b) By local hour those donors **gain** TIR overnight (00–08, +0.2 to +1.1) and lose it in the afternoon and
     evening (13–23, −1.6 to −3.1), while their own basal profile is nearly flat (0.91 to 1.06 of its daily mean).
     (c) Per donor the rank correlation between the hourly TIR change and how far their own basal sits from its
     daily mean is +0.045 [+0.017, +0.073] — the wrong sign for the hypothesis.
   - **What it is.** The one setting puts low-running people below their own low budget. Solving each donor's own
     grid for the gain at which their t<70 is capped at 4 % and never worse than current Loop, the two groups below
     140 go from −0.89 / −1.20 TIR to **+0.06 / +0.33**, still with t<70 5.87 → 3.16 and 3.39 → 2.67 and t<54 nearly
     halved; those gains are 1.04 and 1.01 against the one setting's 0.837, and 572 of 1,025 donors (48 % of weight)
     want more insulin than the one setting gives. The loss is an upward shift of mean glucose (+12.9 mg/dL below
     125, time above 180 +3.9), not new instability.
   - **What is left over.** At their own budget the lowest group's mean still sits 10 mg/dL above current Loop's and
     8.6 above Loop Adaptive's own set point, so the aim point is not what pins them: the controller runs out of low
     budget before reaching it. And the per-person scale's low-side term is pointed the wrong way across the bed —
     `m_i` cuts insulin as prior t<70 rises, while prior t<70 correlates +0.411 with the gain the person's own low
     budget allows, because Loop Adaptive removes those lows; within the below-140 donors alone the term is
     uninformative rather than inverted (+0.158, and m_i −0.105).
   - **Check.** For "the mechanism is the loss of X", find the members who have no X to lose and measure them
     separately; if they show the same effect, X is not the mechanism. Here it was the donors whose basal and ISF
     schedules are flat over the clock. And before explaining a per-person effect at one shared setting, place each
     person on their own dial first: the effect here was the placement, and it disappeared.

59b. **The same day, at project's challenge: the placement was solved in sample, and what holds the one setting down is the
    no-entry regime (2026-12-25).**
   - **In sample.** 59's per-donor gain is solved using the scored window's own t<70, as both the bar and the solution, so
     +0.06 / +0.33 is a ceiling, not a deployable result. Project asked for this before I offered it.
   - **Out of sample it survives, weakly.** A ridge on prior-window features only (prior mean, TIR, t<70, t<54, CV, TDD,
     background rate, set point), scored on held-out fifths, gives the groups below 140 **+0.09 / −0.04** and still passes
     the bed guard (weighted t<70 2.12 against current Loop's 2.48, 0.9 % newly over 4 %). It correlates only r 0.434 with
     the solved gain (0.213 below 140).
   - **Most of that is more insulin, not per-person targeting.** The fitted rule's weighted mean gain is 0.924 against the
     deployed 0.740. Against a **uniform 0.924 for everyone** it is worth +0.54 / +0.42 / +0.04 / −1.19 by bin and −0.42 on
     the bed median: a redistribution toward people who run low, paid for by the top group. What the control does settle is
     that one higher gain for everyone does not fix them: at a uniform 0.924 they are still −0.45 / −0.46.
   - **What actually binds the one setting.** Largest g each regime allows on its own under the shared rule: own entries
     **1.170**, half 0.953, no entries **0.836**. So 0.837 is the no-entry regime's limit, and on own entries alone the same
     guard allows 1.170, where the two groups below 140 read +0.42 / +1.45. The fleet buys the no-entry case's safety margin
     with the TIR of people who run low and do enter their meals.
   - **My own error, caught by the control.** I wrote one rule as "0.837 times m_i" on top of the grid, applying the
     per-person factor twice: the arms are labelled by g and the scale inside arm g is already `clip(g*m_i, 0.5, 1.6)`, so a
     uniform g of 0.837 on the grid **is** the deployed rule. It was in no published text. The check that caught it is now
     the control in `bind.py`: a uniform 0.837 reproduces the published split to the digit.
   - **Check.** Before reading a per-person placement as a result, name which window its bar and its solution are measured
     in; and put a uniform change of the same average size beside it, because a per-person rule whose average moved is a
     dial until proven otherwise. When a shared setting looks wrong for a subgroup, compute what each regime allows on its
     own: the binding one may hold no members of that subgroup.

59c. **Withdrawn: "the per-person scale's low-side term is pointed the wrong way." Review found the bar was producing it
    (2026-12-25).**
   - **The claim.** 59 and 59b said that across the bed prior t<70 correlates +0.41 with the gain a person's own low budget
     allows, while `m_i` cuts insulin as prior t<70 rises, so the term is inverted. I had already found the strong version
     (+0.63) was mostly a laxer-bar artifact and thought the 4 % cap removed it. It does not.
   - **Why it fails** (review, re-derived with their own code; I then reproduced their figures with mine, `withdraw.py`).
     The capped bar is min(own current-Loop t<70, 4), and 780 of 1,025 donors (76 %) sit under 4 %, so for them the bar is
     still their own current lows — which correlate +0.821 with prior t<70. Give every donor the **same** bar and the sign
     reverses: flat 4 % −0.454, flat 3 % −0.541, flat 2 % −0.611 (below 140: −0.433, −0.475, −0.526). Prior t<70 also
     correlates +0.679 with Loop Adaptive's own t<70 at a fixed gain: people with more lows before have more lows under it
     too. Against a common low budget the term points the right way, and the arm I had proposed (that term removed or
     reversed) would give more insulin to the people who reach any fixed budget soonest. Withdrawn from the card.
   - **Other corrections from the same review, all accepted.** "At least break-even, size unknown", never "a lower bound":
     the censoring is 92 at the top of the grid and 48 at the bottom below 125, 71 and 70 in 125–140, and the
     bottom-censored donors are still over their bar at the lowest gain, so the true figure is lower, not higher; 87 of 173
     and 114 of 245 donors still lose TIR, worst −13.7 and −15.4. "Not schedules on three tests" is too strong for the
     thirds, which are underpowered (flattest third −0.47 [−1.38, +0.43]; the other two minus it −0.91 [−1.94, +0.15], in
     the hypothesis's direction) — the answer rests on the hour-of-day shape and on the dial, not on the thirds. And the
     trace and stats routes are not the same mask (stats n over trace n 0.990–1.021), so they do not "agree to rounding".
   - **Review's better lead, which needs no bar at all.** The same gain for everyone, TIR change against current Loop with
     t<70 as a level: below 125 −1.07 / −0.54 / −0.15 / +0.20 / +0.51 at g 0.80 to 1.20, and 125–140 −1.52 / −0.66 / +0.18
     / +0.96 / +1.65, with t<70 below current Loop's at every grid point in both groups (5.87 → 2.77 to 3.51; 3.39 → 2.25
     to 3.14). At g 1.00 the loss is gone in both with their lows still down.
   - **Check.** When a per-person allowance is solved against a bar derived from that person's own record, the allowance
     inherits the bar's correlations: re-solve against a bar that is identical for everyone before reading any correlation
     between the allowance and a personal trait as a property of the rule under test.

59d. **What the one setting is really buying, at project's challenge (2026-12-25).** Each regime's allowance under the
    identical rule (weighted t<70 no worse than that regime's own current Loop, at most 5 % of weight newly over 4 %, same
    bed, same weights, no per-person cap — printed clause by clause in `regime.py`): **own entries 1.170, half the entries
    0.953, no entries 0.836**. So the one setting is the no-entry regime's limit, and the people who lose TIR under it are
    not the ones holding it down. Dosing each announce group at its own regime's allowance passes the stress mix: weighted
    t<70 2.177 against current Loop's 2.279, newly over 4 % 1.7 % of weight, median TIR 72.91 against 65.93 (+6.98).
   - **But the failure mode is not measured.** A person set at 1.170 because they enter their meals, on a day they enter
     nothing, is off the grid: the no-entry arms stop at g 0.90, where that regime's guard already fails by a little
     (weighted t<70 1.539 against current Loop's 1.442). On a straight line from the grid's top slope (1.53 points of t<70
     per 1.0 of gain) 1.170 would land near 1.95, about a third more lows than their current Loop — an extrapolation, not a
     measurement. So the no-entry binding prices a real risk rather than being fleet timidity, and the arm worth running is
     the no-entry regime at g 1.00–1.20 (about 1,025 donors times three gains), not the withdrawn `m_i` arm of 59c.
   - **Check.** Before calling a shared setting too conservative for a subgroup, name the case that sets it and ask what
     the subgroup's own setting does in that case; if the arms do not cover it, say it is unmeasured and run them.

59e. **The thin-entry failure mode was already measured and I had called it unmeasured (2026-12-25, review).**
   - I said a full announcer dialed to their own case's allowance (g 1.171) on a day they enter nothing was off the grid,
     and proposed running the no-entry arms. Review pointed out the **half-entry arms run to g 1.20**, so the intermediate
     day is inside the grid already. Confirmed with my own code (`halfday.py`; agrees with review to 0.005): the 610 full
     announcers at g 1.171, entering half their meals, run **t<70 2.38 against their current Loop's 2.11** (+0.27 [+0.14,
     +0.38]), t<54 0.51 against 0.40, 4.0 % newly over 4 %. Entering nothing, at that grid's top of 0.90, they are already
     +0.11 [+0.01, +0.19]; 1.171 extrapolates near 2.04. So dialing a full announcer up to what their own case allows is
     measured unsafe on their own thinner days, and the no-entry arms are now a question of size, not direction.
   - **And the stress-mix pass was by netting, which I reported as a pass.** Review: allowances are fitted per regime on all
     donors and applied to one announce group, so it is not circular, but per group at its regime's allowance the change in
     t<70 against current Loop is stop −0.027 [−0.158, +0.089], partial **+0.170 [−0.018, +0.329]**, full −0.242 [−0.421,
     −0.076]. GOALS holds each group, not the mix, so the partial group is over at 0.955. Wording on the card is now
     "passes in aggregate but by netting; the partial group is over on its own".
   - Review also measured each announce group's own allowance, which is not the same as its regime's: full 1.286, partial
     0.846, stop 0.858. People who announce little cannot take much gain even in their own regime, so the binding is about
     which people as much as which case.
   - **The allowances are in sample, and the margin is 0.10 points of time below 70 in the aggregate stress mix** (2.177
     against current Loop's 2.278) — not 0.10 of gain. I passed "about 0.10 of slack" to the project lead without the unit,
     which reads as gain and would be about eight times the real margin in dial terms; review pinned it. AGENTS.md rule 1
     applies to a margin as much as to a comparison: put the unit in the phrase, every time.
   - **Check.** Before calling a case unmeasured and proposing an arm for it, list the arms that already exist at that
     gain for the neighboring cases: the grid for one regime may reach further than the grid for the one being asked about.

59f. **The published placement's guard has no margin by construction, and that is structural, not a sampling artifact
    (2026-12-25, project's question).** The one setting is chosen as the largest g satisfying the guard on the same donors
    whose outcomes are then reported, so it is selected in sample. What that costs splits in two, and only one half matters.
   - **The gain owes no correction** (`insample.py`): placing on a random half of the donors and reading the central median
     TIR gain on the other half, 400 splits, gives **+4.43 held out against +4.44 in sample, optimism +0.004 TIR**. One
     scalar fitted against a bed-level constraint over a thousand donors barely overfits.
   - **The guard has no margin, and "holds half the time" is an identity, not a finding** (project's correction, same
     day). At g 0.836 the binding regime has exactly zero margin: no entries, weighted t<70 1.4418 against current Loop's
     1.4418 (own entries +0.52, half +0.17). I reported that the guard holds on a held-out half in 50.7 % of splits as if it
     were measured about this bed. It is one half by symmetry for any arm and any size: the rule is monotone in the dial,
     so the guard holds on half B at half A's placement exactly when A's placement is no larger than B's, and the halves
     are exchangeable. What carries information is how far the setting must back off: over 4,000 halves of the bed
     (`refdial.py`), g 0.80 holds in 93.6 % (standard error 0.4) and g 0.78 in 99.3 % (0.13), at central median gains +4.18
     and +3.98 against 0.836's +4.62, so 0.44 and 0.64 TIR. Those are rates over resamples of this bed; on a new bed of the
     same size the rate at 0.80 is lower, about 86 % if the margin is roughly normal (project's arithmetic, not measured).
   - **Three labels of mine corrected.** `sens.py` table A tests the whole-bed placement on subsets of the bed that set
     it, so its zero mean margin could not have come out otherwise and it is not "held out". The two 400-split figures I
     sent to two people (93.2 / 99.8 and 93.8 / 98.8) were Monte Carlo draws of one quantity, about 2.5 points of noise
     each. And "at full-bed size the placement is nearer 0.81 to 0.82, by a square root of two" was my reasoning and is
     wrong: a half drawn without replacement has the same sampling variance as a full-size bootstrap (the finite-population
     factor cancels the halving), which the two margin spreads show ([−0.059, +0.055] against [−0.060, +0.057]).
   - **Reference arms, same test** (`refdial.py`, for the ledger). gr2 + slow RC B + needs rule and gr2 standard RC placed
     by the identical rule: binding margin zero for both, gain optimism −0.036 and −0.004 TIR on halves, and +0.010 and
     −0.002 when the placement is chosen on only 145 donors (rep_v33's size, the broad bed subsampled); Loop Adaptive
     −0.002 and +0.006. So one scalar does not overfit the gain even at 145 donors. A first run of this truncated Loop
     Adaptive's placement search at the own-entries grid floor and printed 33.8 % and not-a-number; the search bounds now
     span every regime's grid.
   - **It is not a property of this candidate.** Any "largest dial satisfying the guard" figure reported without a margin
     has it, reference-arm dials included. Sent to the ledger's owner in that form so it does not read as a fault of the
     candidate; project put it in GOALS M2 on main (PeteSchwamb/LoopEval@a85c2281).
   - **Check.** For any figure reported at a maximum-subject-to-a-constraint placement, print the binding constraint's
     margin at that placement. If it is zero, say that the guard holds at the boundary on this sample and give the
     placement that holds out of sample beside it; a guard with no margin is not a guard that passes.

59g. **The stress case split by glucose level (project, 2026-12-25; `stress_split.py`).** Stress mix as E78, each person's
    own current Loop in their own regime, g 0.837, 1,025 donors. Pooled by prior 14-day mean: **−1.21 [−2.04, −0.39] /
    −0.48 [−1.13, +0.30] / +2.85 / +8.75**, whole case +4.61, t<70 2.28 → 1.84, t<54 0.459 → 0.375, 4 donors newly over
    4 %. Kept separate rather than netted, which is this thread's whole lesson, **the TIR loss below 140 lives in the
    people who do enter their meals**: own meals (n 610) −0.84 [−1.57, −0.05] and −1.32 [−1.96, −0.72] in the two low bins;
    enters half (166) −0.82 (n 7) and −0.63 [−1.74, +0.60]; enters nothing (249) −5.65 [−13.04, +0.77] (n 16) and **+3.06**.
    Every announce group holds its own t<70 against its own current Loop here (1.48 → 1.45, 1.61 → 1.60, 2.97 → 2.15), so
    unlike the per-regime allowances of 59d this case does not pass by netting. Read only the own-meals rows as carrying
    the finding: the other groups' low bins hold 16, 7, 7 and 33 donors.

59h. **Review's re-derivation of 59f and 59g (2026-12-25, `runs/2026-12-25-review-why-tight/sel.txt`): figures hold, three
    wordings of mine do not.**
   - **Gain optimism is a resolution, not a point value.** Review's own 600 splits give +0.043 (standard error 0.042),
     +0.011 and +0.006 where I printed −0.002, −0.036 and −0.004; one split scatters by 1.0 TIR (1.9 at 145 donors). The
     statement is "under about 0.1 TIR on halves, under about 0.2 at 145 donors". I quoted three decimals of a quantity
     whose standard error I had not printed. Back-off reproduces: 94.0 % and 99.2 % against my 93.6 and 99.3. The rates
     say how the placement transfers to another draw of the same replay, not to the field.
   - **"The loss below 140 lives in the people who enter their meals" is accounting, not a difference.** They carry 112 %
     of that loss at 76 % of the below-140 weight; own meals minus the other two groups is −1.49 [−3.32, +0.35]. Most
     people below 140 enter their meals; nothing shows entering causes the loss. The enters-half cell under 125 moves from
     −0.82 to −0.09 on one donor.
   - **"Does not pass by netting" is true across announce groups and false across glucose levels.** Inside every announce
     group the 159-and-over bin's t<70 rises clear of zero (+0.18, +0.23, +0.25; t<54 +0.07 to +0.09), covered by the
     low-running people's falls, the same shape as the central case. The no-entry and half groups hold by only 0.02 to 0.03.
   - **Check.** Before saying an effect "lives in" a subgroup, print that subgroup's share of the weight beside its share
     of the effect, and the difference between subgroups with its interval. Before saying a guard holds without netting,
     name the axis, and check the other axis.

60. **A replay that does not reproduce a stored trace: check every file the engine reads by name before blaming the host
    (2026-12-25, caught by project).** The identity check for the hour-of-day shape binary matched stored E78 traces bit
    for bit on 3 of 6 donors and differed on 3 (up to 18.0 mg/dL per step on x314, outcome statistics within 0.1 TIR). I
    reported it as a Mac-against-simbox difference, twice, with a rising size. It was neither host nor patch: the engine
    reads `low_response_trigger.json` from the data dir by name, the command line does not carry it, and the broad pools'
    copies were rewritten on 2026-12-14, three days after the stored run (the earlier content kept as
    `low_response_trigger_v35.json`). x314 replayed against the earlier file is bit-identical to the stored trace. Of the
    1,066 donors, 305 have a changed file (project's count), so the stored E78 table is on the earlier body for those and
    nothing fresh sits beside it unqualified.
   - **Check.** Before a fresh replay is compared with a stored one, list the data dir's files newer than the stored
     run: `find <data-dir> -newer <stored trace> -type f`. Passing value: no output. Failing value here:
     `low_response_trigger.json`, dated Dec 14 against a Dec 11 trace. I looked at four file dates in a sorted listing and
     read "unchanged"; the one that had changed was not among the four printed.
   - **And** run every compared arm fresh in one job, the flat arm included, which is what protected this experiment.
   - **Corrected the same day: the check is the content, not the time.** Hours later I used the time comparison above on
     the representative export, saw all 159 trigger files dated 2026-12-13 against runs of 2026-12-11, and reported
     that the published representative row mixed trigger-file versions. It does not: the files are byte-identical to
     the 2026-12-11 copies (an in-place re-export wrote the same bytes again). Project found it by hashing. The check
     that is right in both directions: `cmp <live file> <the copy the stored run read>` (or md5 of both), per donor;
     passing value here "159 pairs, 0 differ". A newer time only says where to look.

61. **On the generator, Loop Adaptive's gain over current Loop moves with where the training places the person's glucose,
   and a Loop arm's gain does not (2026-12-25, project's question after docs/ice/LESSONS.md 368; review re-derived it, `runs/2026-12-25-review-gen-training/`).**
   163 donors, own entries, grid point g 1.00 in both trainings (no placement), one seed per training, job 878's
   corrected rows. x = current Loop mean glucose on training 0 minus training 1 (SD 6.7 mg/dL, cohort mean -0.09).
   - **Slope of (arm minus current Loop TIR, training 0 minus 1) on x:** Loop Adaptive +0.246 TIR per mg/dL
     [+0.153, +0.344], r +0.48; gr2 + slow RC at needs 1.00 +0.048 [-0.008, +0.111]; gr2 +0.015. Loop Adaptive minus
     gr2 + slow RC: +0.199 [+0.117, +0.286]. The Loop arms are the control for current Loop's noise sitting on both axes.
   - **Why, and it is not the misfit I guessed.** I expected the fixed field-record scale to fit one training's body
     worse. What the rows show is that Loop Adaptive holds its own level: its mean glucose follows 23 % of the
     difference between trainings [15, 30], gr2 + slow RC 85 %, gr2 93 %. So the Loop arms carry the training's level
     error on both sides of a difference and Loop Adaptive carries it on one.
   - **t<70:** Loop Adaptive's own t<70 does not move with x (-0.0025 per mg/dL [-0.020, +0.015]); current Loop's does
     (-0.080). The guard compares the two, so the largest g that holds it is set by current Loop's level on that
     training (0.866 against 0.820).
   - **The published +3.01 against +1.81 is not resolved, under either statistic (review's correction; I had written
     "mostly the statistic" from one grid point).** At g 1.00 the median of per-person gains is +2.58 on both
     trainings while the difference of cohort medians is +3.71 / +2.62. But at the placed g (0.866 / 0.820) the
     per-person median is +2.34 / +1.52, so +0.82 [-0.14, +1.36] of the +1.20 [-0.64, +2.79] remains, and +0.60 at a
     common g 0.80. Paired across people every training-0-minus-1 interval contains zero; the cohort-median form is
     the noisier (interval width 3.4 against 1.5). What holds at every g: current Loop's cohort median carries the
     cohort-median spread (-1.07 [-2.5, +0.4]), Loop Adaptive's moves +0.13 or less.
     **Check: a statement about a statistic made at one dial setting is repeated at the setting the published figure
     uses before it is written down** (here: g 1.00 gave +0.00, the placed g +0.82).
   - **Review re-derived the mechanism (own code):** slope +0.230 reproduces; with the regressor taken from another
     arm +0.258, instrumented +0.278 [+0.185, +0.382]; SD across people of the between-training level difference
     3.18 for Loop Adaptive against 6.72 / 6.29 / 6.67, so at most 0.47. Worst person: Loop Adaptive's TIR gain
     changes between trainings by -11.0 to +13.9 (SD 3.48) against a cohort gain near 2.5.
   - **Thirds by |x|:** mean gain +3.96 (agree most) / +5.97 / +6.25 (agree least); least minus most +2.30
     [-0.36, +5.04], includes zero. I had written "least-agreeing gain less" beforehand; wrong direction.
   - **Not separated:** one seed per training, so x is training plus seed.
   - `runs/2026-12-25-adaptive-gen-training-fit/` (`EXPECTED.md` written first, `fit.py`, `fit.txt`).

62. **The person's own hour-by-hour schedule shape, given to Loop Adaptive, is real and worth about a tenth of a TIR point
   (2026-12-25, the user's question; simbox job 883; review re-derived).** Broad bed, own entries, 1,025 weighted people; flat,
   own shape (basal shape on the basal rate, geometric mean of the ISF-need and carb-ratio-need shapes on the total daily
   dose, by local hour, mean 1), and the same shape 12 hours off, all fresh in one job on f5bd59d5 plus bf675bbf (branch
   adaptive/hour-shape, not merged; no shape = unpatched engine bit for bit on 3 people).
   - g 0.837: own minus flat +0.06 TIR [+0.01, +0.12] for everyone, +0.12 [+0.04, +0.20] below 140 (of a 1.08 loss
     against current Loop there), +0.04 at 140 and over; own minus wrong hours +0.29 [+0.19, +0.39]; wrong minus flat
     -0.23. g 1.00: +0.04, +0.24. Lows unchanged. A larger shape does more (Spearman +0.13).
   - **The control pair is what made it readable:** own against flat alone would have read "a schedule helps a little";
     own against wrong hours shows the hours are real, and wrong against flat shows an arbitrary shape costs twice what
     the right one gains.
   - Lower bound: the replay body has no daily need pattern beyond the recorded glucose.
   - **A job check that demands zero failures stops on the bed's known failures.** 18 replays of 6 people who fail in
     every stored run stopped the job after its first part. Check: failing people must be a subset of the stored run's
     failing people (`grep FAILED <stored log>`), not zero.
   - **Refit size, clean:** flat g 1.00 fresh against stored E78 under one mask: TIR +0.0000 [-0.0030, +0.0032], 291 of
     1,025 people differ at any step, worst -1.14. My earlier +0.012 to +0.016 was a mask difference.
   - **Review re-derived all of it (own code, `runs/` under its name) and changed the reading three ways.**
     (a) The hours effect is not special to people below 140: own minus wrong is +0.27 at 140 and over, below minus
     over +0.065 [-0.110, +0.246]; a lever that works equally in the group that gains does not explain why the other
     loses. (b) The 12-hour shift is no control for a shape that is nearly symmetric across 12 hours: by how far the
     shift moves the shape, own minus wrong is +0.006 / +0.159 / +0.734 across thirds, so for the top third the hours
     are worth about 0.7. (c) **I wrote "lows unchanged" for everyone having read the below-140 row only.** At 140 and
     over own hours raise t<70 +0.030 [+0.019, +0.041] and t<54 +0.009 [+0.003, +0.014]; it was in my own output.
     Check: before a summary says "unchanged" for a population, read that population's row, not a subgroup's.
   - `runs/2026-12-25-adaptive-hour-shape/`.

63. **Loop Adaptive's representative-cohort row, measured rather than extrapolated (2026-12-25, simbox job 886; review
   re-derived).** Every arm fresh on pin 8f705f36, current Loop in all three cases inside the job (own and no entries equal
   replay's job 881, 310 pairs, 0 differ). Setting 0.675, inside every grid. Median TIR against current Loop: own entries
   70.23 / 68.07 (+2.17 [-3.98, +5.70]), stress 68.06 / 64.75, no entries 64.55 / 60.44 (+4.10 [-1.09, +7.28]). The
   extrapolated row had 71.74 own entries. Every median interval includes zero; without the two people lacking an
   announce share the setting is 0.621. Review placed it with its own code and got 0.675 and 0.621; it adds: 43 % of weight
   loses TIR with own entries, worst person -23.5 (p41); mean central gain +1.71 is [-0.93, +3.28] with placement
   redone in each resample and [+0.06, +3.12] with the setting fixed. `runs/2026-12-25-adaptive-rep-measured/`.

64. **The bottom tenth of Loop Adaptive's per-person gain is people it runs at a higher glucose level, and for
   low-TIR people the cause is the per-person scale's floor (2026-12-25, job 886 rows; mine, not re-derived).** Own
   entries, setting 0.675, 145 people: mean +1.71, 10th percentile -5.28 [-11.83, -2.75] (setting fixed), 15 % of
   weight loses more than 3 TIR points. All 24 such people have a higher mean glucose under Loop Adaptive (weighted
   +19.7 mg/dL); per-person TIR change against mean-glucose change correlates -0.92. Of 47 people under 60 TIR on
   current Loop, 31 gain more than 3, 6 lose more than 3 (3.2 % of cohort weight). Four of those six give the identical
   result from g 0.60 up to 0.75 or 0.90: `clip(g*m_i, 0.5, 1.6)` holds them at half their prior total daily dose,
   because m_i falls with prior TIR. The scale cannot tell a low-TIR person who runs high (mean 182, t<70 0.1 %) from
   one with many lows; prior TIR enters with one sign for both.
   - **I called all six "under-dosed, not trading" from the group's mean t<70 change (+0.01).** Three of them start at
     5.8 to 7.8 % below 70 and cut it by 1.5 to 2.6. Check: before saying a named set of people gets nothing on the low
     side, print each person's row; a group mean near zero does not describe the six inside it.
   - Check for a clipped dial: print the dose parameter (`tdd` in the command JSON) across the grid per person; an
     identical value at several g means that person is on a clip and the dial is not acting on them.
   - `runs/2026-12-25-adaptive-rep-measured/` tenth.txt, losers.txt, under60.txt.

65. **The prior-TIR term of the per-person scale moves insulin from low-TIR people to high-TIR people, and on the
   representative cohort that is a net loss (2026-12-25, job 894; diagnostic at fixed g 0.675, not placed; mine, sent to
   review).** Term removed with one common factor (0.916) holding the cohort's weighted geometric-mean scale: cohort mean
   TIR gain +1.72 -> +3.15 (paired +1.43 [+0.62, +2.22]), t<70 +0.022 [-0.032, +0.075]; people under 60 TIR on current
   Loop +5.73 -> +11.06; people at 80 and over -2.82 -> -4.21; weight losing more than 3 points 15 -> 23 %; 10th
   percentile -5.17 -> -4.91. Without the common factor (8.6 % more insulin): +4.42, t<70 +0.128 [+0.069, +0.192].
   Under the rule as it is, 30 people (19 % of weight) sit on the 0.5 clip at the placed setting.
   - Predicted beforehand (EXPECTED.md): under-60 group up 1 to 3; it rose 5.3 to 7.2. Named as the surprise: equal-dose
     variant above base by more than 1; it is.
   - Not separated: the term from the 0.5 floor. Not known: the same on the broad bed, where the term was fit.
   - The worst person (-23.7) has no prior record: scale 1, set point falls back to 140 against a person at 122 on current
     Loop. Check before attributing a worst case to the scale: print that person's prior row; an empty one means fallback.
   - Removing a term from a multiplicative scale changes the cohort's mean dose; a fixed-setting comparison needs the
     variant renormalized to the same mean, or it measures "more insulin".
   - `runs/2026-12-25-adaptive-scale-term/`.
   - **After review (interim, 2026-12-26; figures reproduce):** say "at equal cohort scale (geometric mean)", not "equal
     dose": commanded units are 1.3 % higher under the renormalized variant and delivered insulin was not stored. About
     half of the +1.43 comes from the 30 floor people; the other 115 are +0.87 [-0.06, +1.82]. Lesson 64's -0.92 is
     near-automatic (shifting each current-Loop trace by its mean change alone gives -0.87) and is not separate evidence.
     Check: before quoting a correlation between two summaries of one trace, compute it for a pure shift.
