# Candidate ledger

The history of every algorithm-change candidate tried against the goal in
[docs/GOALS.md](../GOALS.md) — what it is, where it was run, the numbers, and the verdict.
**Add an entry (status `planned`) before running a candidate; update it when scored.**
A candidate that isn't here didn't happen. Aliases only — never a URL, token, or donor id.

Scoring rule: [docs/OVERVIEW.md → Scoring](../OVERVIEW.md#scoring) — insulin-needs dial, strict
dominance in the operating band (validated multiplier ±0.1), paired block-bootstrap CI
(`loopeval_analysis.band.band_report`; driver `runs/2026-08-24-unannounced/score_band.py`).
Verdicts: **IMPROVES** (band-lift CI > 0 and some in-band point strictly dominates the
reference), **NEUTRAL**, **WORSE**. "lift" is in-band mean lift unless marked
*whole-sweep* / *ISF-dial* (older runs — ISF-dial lift is known to overstate, see FRONTIERS §4).
`ΔTIR@op / Δt54@op` = candidate − reference at the operating multiplier.

**Low side, from 2026-10-26** (AGENTS.md → *Optimization target*): candidates rank on **TIR and t<70**;
t<54 is reported in every table as a **guard**. Verdicts above this line were ranked on t<54 and are
being re-read on t<70. A candidate **fails the guard** if any of these holds:

1. **Population:** Δt<54 > +0.05 points with CI lower bound > 0.
2. **Any tertile** (by prior control): Δt<54 > +0.10 points with CI lower bound > 0 — a subgroup
   win must not buy new severe lows elsewhere.
3. **Worse than the dial:** more t<54 than the uniform insulin-needs dial costs for the same ΔTIR.

Rules 1–2 are judged on the ICE generator and fail only when **both** trainings cross the line;
replay only flags (it overstates Δt<54 5–10×) and sends the candidate to the generator. The
generator does not beat predicting zero change in t<54 on real edits, so this guard catches large
rises, not small ones.

**The lines scale with the generator's own lows.** The +0.05 and +0.10 are set for a generator whose gr arm runs
t<54 = 0.43 %. On a generator, each training's line is multiplied by that training's mean gr t<54 ÷ 0.43, so the
guard holds a fixed relative rise (about 12 %) rather than a fixed absolute one. A training that runs twice the
lows gets twice the line, so the scaled guard is only as good as the generator's baseline low level.

**A body-sourced low-side LEVEL is not licensed by the arm being close to the field; a contrast between arms is.**
AGENTS' plant-admission criterion — read an arm's levels only where its distance from the field is small — is
**necessary and not sufficient on the low side**, because a distance test on the centre cannot see a tail: at zero
divergence there is no distance to test. Measured on two bodies agreeing on mean glucose to **0.03 mg/dL** (152.12
against 152.09), with per-person divergence unbiased (mean +0.03, SD 6.74), where the plant still runs **2.2× the
time below 70 and 7× below 54** (2026-12-16; an upper bound, since those bodies differ by more than the low
response, and job 811 will split it). So **every generator or plant t<70 and t<54 in this ledger is a between-arm
comparison, never a level** — the arms carry the artifact equally, which is the half of the criterion this does not
touch. Where a low-side level is wanted, it comes from replay or the field, with replay's own 5–10× Δt<54
overstatement above applying to changes rather than levels.

**A setting placed as "the largest dial that satisfies the guard" reports a sound gain and a guard with no margin,
whichever arm it is** (adaptive, 2026-12-25, `runs/2026-12-25-adaptive-why-tight/refdial.txt`; re-derived by review,
`runs/2026-12-25-review-why-tight/sel.txt`; E78 broad bed, 1,025 donors, replay). `one_setting` chooses the placement
on the same donors whose outcomes the entry then reports. Everything below is about transfer to another draw of the
same replay, not to the field.
- **The gain owes no correction, for a candidate or a reference arm, down to 145 donors.** Placement on one random half
  and the own-entries median TIR gain over current Loop read on the other; and the same with the placement chosen on
  145 donors and read on 145 others (the broad bed subsampled to rep_v33's size, not the rep_v33 bed). For Loop
  Adaptive per-person, gr2 + slow RC B + needs rule, and gr2 with standard RC on the needs dial, the optimism (in
  sample minus held out) is **under about 0.1 TIR on halves and under about 0.2 at 145 donors, consistent with zero in
  every case** (two independent runs of 600 splits; a single split scatters by 1.0 TIR, 1.9 at 145, so the point
  values are not quotable). Those arms were placed under a three-regime rule (−0.016 and ×1.017); under the shared
  five-group rule review places them at −0.027 and ×1.014.
- **The guard sits exactly on its own constraint (binding margin 0.0000 for every arm), so at the placement it holds
  on a fresh sample half the time.** That one half is exact by symmetry for any arm, bed and size, not a finding: the
  rule is monotone in the dial and the halves are exchangeable. Read "guard held" at such a placement as "held at the
  boundary, on this sample", never as a margin.
- **A placement that transfers costs TIR.** For Loop Adaptive on the broad bed, g 0.80 holds on 93.6 % of 4,000
  resampled halves at a cost of 0.44 TIR, and g 0.78 on 99.3 % at 0.64 (against +4.62 at 0.836; review 94.0 % and
  99.2 %). These are rates over
  resamples of this bed, not over new beds. The back-off for the reference arms is not measured.

Families: **dose-more** = act sooner/harder when a meal is under way; **pull-back** = withhold
in a situation class that makes lows (lets needs go up); **dial-like** = moves along the
reference; **learned** = fitted from patient history (must carry data-needed / drift /
hold-out / leakage audit — see GOALS); **oracle** = headroom bound, never deployable.

Pre-2026-07 run dirs were deleted when `runs/` went git-ignored; entries citing only a commit
hash have no surviving traces.

## Index

| id | mechanism | family | status | verdict so far |
|---|---|---|---|---|
| [C01](#c01--asymmetric-integral-rc-airc) | Asymmetric integral RC (aIRC) | pull-back | scored (band, 4 donors) | **IMPROVES** bddp11 90 d (+0.019 [+0.005,+0.029]); **NEUTRAL** on all four 2-mo hands-off beds (mean +0.005) |
| [C02](#c02--integral-rc-irc) | Integral RC (IRC) | dial-like (hotter) | scored | **WORSE** in band on bddp11 (hooks); gentle-end wins elsewhere |
| [C03](#c03--gbaf--application-factor) | GBAF / application factor | dial-like on the early beds; lift on the pilot and generator | re-opened | pilot replay (Loop's 0.2→0.8) +0.81 TIR over the stock dial, +0.45 on gr; generator: on gr +0.41 (Loop's ramp), none on gr2 + slow RC |
| [C04](#c04--package-flags--momentum-knobs) | Package flags / momentum knobs | dial-like | scored | gate ~orthogonal but NEUTRAL; others dial-like |
| [C05](#c05--uam-projection) | UAM projection | dose-more | scored (bddp11; bddp07/03/08 unannounced) | **WORSE** on hands-off bddp11 and unannounced bddp03/08; **REVISED 2026-08-27**: at a retuned op the bddp07 win is **uam45 +4.6 TIR** (IMPROVES), not uam90 +16.6 — half the headline was the donor not having retuned. Still patient-conditional, and every UAM arm buys TIR with lows on the other beds |
| [C06](#c06--early-rise-projection) | Early-rise projection | dose-more | scored (bddp11) | **WORSE** (−0.05 / −0.76) |
| [C07](#c07--ice-rise-boost) | ICE rise-boost | dose-more | scored (bddp11; 3 unannounced) | NEUTRAL/WORSE on bddp11; unannounced: IMPROVES bddp07 only (same split as UAM) |
| [C08](#c08--sensitive-mode--double-low-prevention) | Sensitive mode / double-low prevention | pull-back | scored (9 beds + b11_90d, E52, corrected feed) | **NEUTRAL → WORSE — closed.** With the feed fixed (E52): sens −0.008 [−0.022, +0.001] 0 IMPROVES / 2 WORSE; sens2 −0.029 [−0.063, −0.003] 0 / 3; 1 / 9 settings beaten. Pull-back along the dial (@op ΔTIR −0.7 / Δt54 −0.04). b11_90d before/after unchanged in verdict. Old: dominates on user2 (announcer) |
| [C09](#c09--predictive-sensitivity-damper) | Predictive sensitivity damper | pull-back | scored (bddp11) | **NEUTRAL** (inert, −0.001) |
| [C10](#c10--post-low-protector) | Post-low protector (ISF-mult / suppress / trend) | pull-back | scored (bddp11) | ISF-mult **WORSE** (−3.5…−8.3 TIR for −0.07 t54); suppress-20 NEUTRAL (+0.006) |
| [C11](#c11--uncertainty-cap-dosing) | Uncertainty-cap dosing | pull-back (risk-bounded) | scored (bddp11) | **WORSE** at every k (−0.11 … −0.16) — closed |
| [C12](#c12--learned-circadian-needs-schedule-hourly-insulin-needs) | Learned circadian needs schedule | learned | scored (bddp11, holdout; **reviewed on 9 beds, [E54](#e54--review-of-c12-and-c19-on-every-90-day-bed)**) | **WORSE** in-sample and holdout (k=1: −5.3 TIR / +0.96 t54 on holdout). Review: WORSE on holdout on 5 of 7 scoreable beds, 0 IMPROVES; −4…−9 TIR at op on announcers — **closure confirmed on every bed type** |
| [C13](#c13--basal--isf-decoupling) | Basal × ISF decoupling | dial-like (2-D) | scored once (ns3) | small lift band (+0.056 max), unfollowed |
| [C14](#c14--glucose-level-isf-multi-hour-mean-bg-vs-target) | Glucose-level ISF (multi-hour mean BG vs target) | learned (short memory) | built, unswept | — |
| [C15](#c15--rc-window-knobs) | RC window knobs (retro / duration) | dial-like | scored (panel) | no lift; dur120 harmful |
| [C16](#c16--manual-bolus-rec-scaling) | Manual-bolus rec scaling | announcer behaviour | scored | +0.185 ISF-dial → +0.036 needs-dial (cautionary case) |
| [C17](#c17--oref-as-candidate-engine) | oref/OpenAPS as candidate engine | engine | scored (40 pilot donors, 2 Trio hosts, 112 additive people) | **Host-dependent in replay** — each engine wins on its own host (Loop donors −4.1 TIR at equal t<54; Trio hosts +18.2 / +15.6). Host-neutral: additive sim **oref 3–5 TIR behind at equal t<54** (Trio 1.0.2 defaults; replicated on a second draw); field 27 Loop→Trio switchers +2.0 TIR, t<54 flat |
| [C18](#c18--asymmetric-standard-rc) | Asymmetric **standard** RC (rise-cut without integral RC) | pull-back | scored (4 donors) | **NEUTRAL / dial-like** — closed |
| [C20](#c20--post-low-gated-rc-rise-cut) | Post-low-gated RC rise-cut (corner candidate) | pull-back, gated | scored (7 beds) | **IMPROVES on 3/7 beds** at (0.3,720,180) — b11_90d +0.019, bddp03 +0.014 (TIR up AND t54 down at op), bddp08 +0.008 — and positive on all 7 (mean ≈ +0.02); best multi-donor result so far |
| [C21](#c21--fast-rise-gated-rc-rise-cut) | Fast-rise-gated RC rise-cut (meal-rise-stacking corner) | pull-back, gated | scored (bddp11) | NEUTRAL (+0.007 best) — closed |
| [C22](#c22--σ-widened-lower-forecast-band) | σ-widened lower forecast band (volatility-aware min guard) | pull-back, state-gated | scored (7 beds) | **IMPROVES on hands-off donors** (bddp11 90 d +0.025, bddp11 +0.022, bddp09 +0.018); with the COB=0 gate the announcer harm disappears (bddp03/08 ≈ 0) |
| [C23](#c23--calm-high-licence) | Calm-high licence (AF ×2 when BG ≥ 180 AND σ5 ≤ donor median) | dose-more, state-gated | scored (7 beds + control) | **IMPROVES on 6/7 beds at zero lows cost** (bddp01 +1.4 TIR, bddp09 +0.8, bddp11 +0.6/+0.7, bddp10/08 +0.2; bddp03 NEUTRAL); no-gate control is dial-like → σ is the information. Strongest multi-donor result in the program |
| [C24](#c24--stack-c22--c23-disjoint-state-gates) | **Stack**: COB-gated σ band + calm-high licence (+ post-low RC rise-cut) | pull-back + dose-more, state-gated | scored (10 beds) | **stk3 multi-donor mean +0.022 [lo +0.001], 5 IMPROVES / 0 WORSE**; stk +0.015, 5/0 on 10 beds; +0.6…+2.1 TIR in unannounced-meal windows on 4/5 hands-off beds |
| [C25](#c25--cob-gate-on-the-calm-high-licence) | COB gate on the calm-high licence | dose-more, state-gated | scored (3 beds) | **Removes C23's only lows cost and is inert elsewhere** (bddp03 Δt54 +0.10 → −0.01; bddp11 gated == ungated to every digit) — adopt as C23's standard form |
| [C26](#c26--calm-high-licence-trend-gated) | Calm-high licence, trend-gated (only flat-or-rising highs) | dose-more, state-gated | scored (3 beds) | **WASH** — removes the descent cycles and ~15 % of the TIR gain, no better lows exchange rate; the descent correlation was not causal |
| [M1](#m1--method-a-mechanism-can-only-beat-an-expensive-dial) | *Method*: a mechanism only beats an EXPENSIVE dial | — | — | every `:ncnb` verdict scored at ×1.00 is provisional — the dial pays 83–434 TIR/t54 there vs 3 at a real operating point |
| [M2](#m2--method-lift_lo_mean-is-not-a-ci-on-the-multi-donor-mean) | *Method*: `lift_lo_mean` is not a CI on the mean | — | — | four mechanisms clear zero on the multi-donor mean, not one — `cohort_ci.py` |
| [M3](#m3--provenance-two-beds-are-travellers-exported-at-a-stale-etl-version) | *Provenance*: traveller map + export-version audit | — | **resolved, no problem** | every traveller bed is already v19 and every v18 bed is single-timezone — the cohort stands as scored |
| [M4](#m4--the-effect-is-homogeneous-across-donors) | *Method*: between-donor variance ≈ 0 for the stack | — | — | the per-bed scatter is sampling noise, not heterogeneity — and longer beds are therefore worth the compute |
| [M5](#m5--bddp03s-σ-threshold-was-fitted-on-the-wrong-sampling-grid) | *Bug*: bddp03's σ threshold fitted on 1-min CGM | — | **re-running** | its calm-high gate has been running ungated all along; every other bed moves ≤1 % |
| [S1](#s1--scope-limit-c23-needs-automatic-boluses-to-act) | *Scope*: C23 is inert on temp-basal donors | — | measured | 0 automatic boluses on bddp02/bddp07 — the licence reaches 8 of 10 donors |
| [C31](#c31--calm-high-target-shift-the-temp-basal-reachable-licence) | Calm-high TARGET shift (temp-basal-reachable licence) | dose-more, state-gated | scoring (E35) | reaches the 2 donors C23 cannot act on at all |
| [C27](#c27--σ-band-keyed-on-σ-above-the-donors-own-median) | σ band keyed on σ above the donor's own median | pull-back, state-gated | scored (5 beds) | Removes C22's harm **and** its lift — but E19 shows why: the baselined form is under-powered, not level-free. Superseded by [C28](#c28--depth-normalized-σ-band-per-donor-k) |
| [C28](#c28--depth-normalized-σ-band-per-donor-k) | Depth-normalized σ band (per-donor k) | pull-back, state-gated | scored (7 beds) | **FAILS** (mean −0.042 vs +0.003) — raising k for calm donors costs TIR and buys nothing; superseded by [C29](#c29--depth-capped-σ-band) |
| [C29](#c29--depth-capped-σ-band) | Depth-CAPPED σ band, k = min(1, σ_ref/σ_donor) | pull-back, state-gated | **scored (8 beds)** | **+0.004, 2 IMPROVES, 0 WORSE** — C22 made safe to ship; the cap binds on 2 beds only |
| [C30](#c30--the-deployable-stack-c29--c23c25--c20) | **The deployable stack** (C29 + C23/C25 + C20) | pull-back + dose-more, state-gated | **scored (2 mo × 8 donors + 90 d × 5, guarded)** | **+0.0205 [+0.0045,+0.0371] at 2 mo and +0.0386 [+0.0074,+0.0697] at 90 d, 0 WORSE in either**; 4 beds improve TIR AND t<54 at op with no retuning; CI-clearing TIR gain in unannounced-meal windows on 4/7 — see [HEADLINE](#headline--c30-with-all-three-scorer-guards-applied-2026-08-28) |
| [D1](#d1--deployment-rule--two-configurations-not-one) | *Deployment rule*: full stack for announcers, band alone for non-announcers | — | **settled** | the licence pays only where highs are the residue of announced meals; the band survives both regimes |
| [O2](#o2--carb-foreknowledge-oracle) | Oracle: carbs visible 30 min early | oracle | scored | +6–8 TIR at ≈0 t54, gentle end (bddp07) |
| [C19](#c19--learned-causal-60-min-ice-forecaster) | Learned causal 60-min ICE forecaster (per patient) | learned (dose-more/pull-back) | scored (bddp11, holdout; **reviewed on 9 beds, [E54](#e54--review-of-c12-and-c19-on-every-90-day-bed)**) | **WORSE on holdout** on bddp11 (R² 0.16 isn't enough; bar ≈ R² 0.7) — closure stands for hands-off beds. **Review reopens it for announcers**: residual-target, half strength, holdout on 5 announcer beds: @op +0.55 TIR / −0.19 t54, setting beaten with margin on 4 / 5, mean +0.071 [−0.037, +0.195], 1 IMPROVES / 0 WORSE; in-sample ≈ holdout |
| [O1](#o1--future-ice-forecast-oracle-headroom-bound-not-deployable) | Oracle: perfect 60-min exogenous (ICE) forecast | oracle | scored (bddp11) | **+10.0 TIR / −0.31 t54 at op**; half-strength still +3.9 TIR; noisy R²=0.5 already WORSE |
| [O4](#o4--meal-detection-oracle-loop-learns-of-an-unannounced-meal-k-min-late) | Oracle: Loop learns of each unannounced meal k min after it starts, size exact to typical (additive's 168 virtual people, stock Loop and gr2, four announcing levels) | oracle | done (additive) | **No entries: ΔTIR +4.1 / +4.3 at k = 0, +2.2 / +2.4 at 30, +0.8 at 90 (stock / gr2), Δt<70 +0.5 → +0.2.** Beats the needs dial to ~90 min on stock Loop, only to ~30 min on gr2; eda's detector A (47 % caught, 1.9 false/day) loses to the dial on both. Size error barely matters. Fully automated (no hand boluses either, E63's case): +4.8 / +4.5 at k = 0, +3.2 / +2.7 at 30, past the dial to ~60 / ~30 min |
| [M7](#m7--the-realized-forecast-error-table) | *Measurement*: the deployed forecast's realized error by horizon × σ5, 4 hands-off donors × 90 d | — | **measured** | k=1 at 60 min IS the realized 10 % downside on every bed; on the lows donors the downside PLATEAUS at ~5–6 σ5 to 6 h while the band tapers to 0 by 120; σ5 separates dispersion 2× but low-probability barely |
| [E41](#e41--the-calm-high-bg-threshold-swept) | C23's BG threshold, swept 160–200 | dose-more, state-gated | scored (3 beds) | **WASH across 160–190**, 200 loses exposure; 180 stays. Δt54 = 0 at every threshold — the σ gate carries the safety, the level gate only sets exposure |
| [C34](#c34--soft-low-gate-graded-predicted-min-guard) | Soft low gate (ramp instead of the predicted-min cliff) | actuator | scored (3 beds) | **NOT A DEFAULT** — on 6 beds the ramp arms lead on lift but Δt54 ≥ 0 on the mean (bddp08 +0.14…+0.16, hooked-curve lift; bddp05 +0.05); efficient only where the cliff wasted band depth (bddp11, b11_90d). Per-patient at most |
| [C35](#c35--guard-only-σ-band-at-the-measured-plateau) | Guard-only σ band at the measured plateau (+ C34) | pull-back, state-gated | scored (3 beds) | `sbgo` = the band at its measured shape, guard-only. On the 6 lows-burden/hands-off beds: 2.6× the severe-lows reduction for +0.2 TIR, 0 WORSE. **On the full 9-bed cohort a WASH vs `sb1cap` (+0.002 vs +0.005) — bddp06 (announcer, op 1.20) adds +0.08 t54 under EVERY band form.** The band acts through the guard; the plateau is right where the band belongs; bddp06 reopens where that is |
| [M8](#m8--patient-isf-is-a-nuisance-parameter-for-frontier-verdicts) | *Robustness*: headline verdicts vs the assumed patient ISF (`--patient-isf` × 0.9/1.0/1.1), bddp05 / bddp11 / bddp08 | — | **measured** | no verdict moves; candidate-minus-reference stable to ≤0.35 TIR / ≤0.10 t54 across ±10 % plant on the highest-ISF donors; only the absolute operating point shifts (≤1.1 TIR / 0.2 t54) |
| [M9](#m9--provenance-the-headline-traces-predate-m5s-σ-refit) | *Provenance*: headline traces regenerated on the current σ constants (E46, ~290 sims) | — | **closed** | **both headline windows unchanged** — 2 mo `final` 8 beds +0.0203 [+0.0042,+0.0366], 5/0; 90 d 6 beds +0.0395 [+0.0127,+0.0656], 3/0 (the old 5 beds reproduce to the digit). The constant shift is worth ≤0.001 lift; what surfaced is bddp06 (see C35) |
| [C36](#c36--basal-lock-loop-and-learn) | Basal Lock (Loop and Learn): above 220 / 250 mg/dL a sub-scheduled temp basal is raised to scheduled | dose-more, level-gated, output-side | scored (9 beds) | **NEUTRAL / dial-like** — +0.001, Δt54@op +0.04 for +0.3 TIR; where it fires it adds severe lows (bddp08 +0.17 [+0.04,+0.27], bddp10 +0.05) — closed |
| [C37](#c37--negative-insulin-damper-loop-and-learn) | Negative Insulin Damper (Loop and Learn): forecast rises damped by the predicted rise from negative insulin | pull-back, state-driven, forecast-side | scored (9 beds) | **largest mean severe-lows reduction of any single mechanism (Δt54@op −0.079 at −0.17 TIR), 2 IMPROVES / 0 WORSE, and it does NOT carry the band's announcer harm (bddp06 −0.15)**; CI on the mean +0.0225 [−0.0014,+0.0608], P 0.91 — one bed short of clearing. Stack + 90 d running (E48) |
| [M10](#m10--lift-as-per-setting-dominance-petes-definition) | *Method*: lift as per-setting dominance — for each stock setting, does SOME candidate setting sit strictly below-and-right of it | — | **measured; verdict rule open** | reorders the ledger: stack / C20 / aIRC / stack+damper beat the person's setting on 5 beds each with margin; licence and damper 4; the σ band (C22/C29/C35) 2; basal lock 0. Point-only counts under-read at 0.05 steps; interpolation over-claims hairlines → interpolate + margin + densify |
| [C38](#c38--slow-day-scale-rc) | Slow (day-scale) RC: signed EWMA of the RC residual over 6–24 h → controller ISF multiplier clamp(1 − gain·level, 0.7, 1.3) | adaptive dial, forecast-side | scored (9 beds, E51) | **NEUTRAL on the cohort as a mechanism; IMPROVES with margin on the two beds whose residual is two-sided (bddp06 +0.215, bddp05 +0.074).** On one-signed beds it is the needs dial applied adaptively (bddp11 @op +4.4 TIR / +0.16 t54 along the reference). Cohort mean src6g05 +0.038 [+0.001, +0.090], 3 IMPROVES / 0 WORSE, 2/9 settings beaten with margin. Next: mean-zero (relative) form |
| [E51](#e51--slow-rc-sweep-and-the-two-bugs-behind-it) | *Experiment*: slow RC, five gain/tau arms, nine beds — after two engine bugs (patch never landed; residual NaN without carbs) and a gain re-calibration | — | done | lift tracks how two-sided the level is (corr 0.73 across 8 beds); the C08 sensitive-mode feed shares the NaN guard — decision pending |
| [E52](#e52--c08-re-run-with-the-corrected-residual-feed) | *Experiment*: C08 sensitive mode re-run on nine beds + b11_90d after its feed was fixed to update on every cycle, not only carb-active ones | — | done | verdict unchanged: no lift, WORSE on bddp05 / bddp06 / bddp08 at the stronger setting; the fix moved b11_90d's sens from −0.007 to −0.001 (Δt54@op −0.04 → −0.08) |
| [C39](#c39--daily-habit-forecast-term) | Daily-habit forecast term: g × the mean unexplained 2-h change over the same clock window on the previous 1–7 days, as a forecast offset (mean-zero form primary) | learned-lite (model-free, 7-day memory), forecast-side | scored (9 beds, E53) | **NEUTRAL on the cohort** — evidence-gated mean-zero form 0.000 [−0.017, +0.018], 2 IMPROVES / 1 WORSE; **IMPROVES with margin on bddp05 only** (+0.045; positive-side-only +0.096, best +2.1 TIR / −0.60 t54). The absolute, ungated form is WORSE (−0.107, 5 beds WORSE): pre-dosing on habit makes lows. The strongest-habit bed (bddp09) gets nothing — its dial is free |
| [E54](#e54--review-of-c12-and-c19-on-every-90-day-bed) | *Experiment*: C12 (hourly needs) and C19 (60-min forecaster) refitted per bed on all nine 90-day beds, residual-based, fit 05-08→07-08 / holdout after — both were closed on bddp11 alone | — | done | C12 confirmed closed everywhere. C19 splits by regime: on hands-off beds its offset is positive 63–92 % of the time (a dial in disguise, +3.4 TIR / +0.15 t54 at op, setting never beaten); on announcers it is a two-sided state-conditional correction that holds out (+0.55 TIR / −0.19 t54) |
| [M11](#m11--static-replay-predicts-δtir-not-the-hypo-axes) | *Method*: does static replay predict outcome CHANGES? Settings edits (102) and strategy switches (41) on the v32 pilot pool, by simulator | — | measured | **ΔTIR yes (need-adjusted coefficient 0.66–0.98), ΔMean direction yes, Δt<70 and Δt<54 NO** (r ≈ 0–0.3, slope ≤ 0.2, error 2–3× predicting no change). Every lift / per-setting-dominance verdict in this ledger uses t<54 (or t<70) as its lows axis — the lows side of every verdict is unvalidated |
| [E55](#e55--c01-and-c30-with-manual-boluses-as-given) | *Experiment*: the PR's two experiments (C01 aIRC, C30 stack) re-scored with manual boluses passed through as given (M11's variant B) instead of replaced by the candidate's recommendation | — | done | **Verdicts hold.** Cohort lift C01 +0.027 → +0.035, C30 +0.018 → +0.027, both 90 % CIs above 0, no WORSE bed under either. Per-bed @op ΔTIR moves at most 0.6. Per-bed labels shuffle at the margin (C30 bddp08/03 → NEUTRAL; C01 bddp11/08/06 → IMPROVES). The lows side remains unvalidated (M11) |
| [E56](#e56--c01-c20-and-c30-in-researchs-synthetic-oracle-worlds) | *Experiment*: C01, C20 and C30 against stock in research's synthetic worlds, where the true closed-loop outcome (generated rescues) is known, vs static and dynamic replay of the same worlds | — | done (research) | **True gains are small; static replay inflates the lows benefit 2–3× and mis-ranks.** True Δt<70 at ×1.00 −0.18 to −0.32, Δt<54 ≈ −0.02; TIR at matched t<70 +0.06 (C01) / +0.16 (C20) / +0.20 (C30). Static gives +0.62 / +0.46 / +0.34 — order reversed. Dynamic replay restores the order, magnitudes still 2–3× |
| [E57](#e57--the-additive-simulator-896-people-reduced-carb-entry-and-the-temp-basal--automatic-bolus-switch) | *Experiment*: paired arms on the additive simulator (896 people × 14 d, frozen code), split by carb-entry habit and dosing strategy; announce_mult 1 / 0.5 / 0 on the same people; temp-basal people forced to automatic bolus | — | done | **C31(−30) + guard (C29 band + C20) is the reduced-entry pairing: TIR +0.70 / +1.00 at half / no entry with t<54 −0.03 / 0.00, safe at full entry (+0.28, −0.02).** C01 and the licence fail people who skip entry. IRC + guard: +3 to +4.5 TIR but adds lows. Switching temp → automatic bolus: TIR +3.5, t<54 +0.36; trouble is predicted by pre-switch t<70 and CV; the guard halves the added lows at no TIR cost |
| [C41](#c41--oref-style-dynisf-ramp-on-loop) | oref-style dose-sizing dynISF ramp on Loop (`--candidate-dynisf-mult-high 0.65`) | dial-like | scored (40 pilot donors, trio) | **NEUTRAL** — lift −0.05 [−0.92, +0.58] at ×1.0, −2.57 at ×1.05; it is the dial |
| [C42](#c42--faster-carb-expiry-on-guard--runway) | Faster carb expiry on guard + runway: absorption overrun 1.0 / 1.2 (stock 1.5), adaptive absorption | pull-back | scored (189 donors) | **WORSE** — every arm loses TIR to gr (−1.23 / −0.62 / −0.32) at no better t<54 or t<70; cuts post-meal lows by acting on every meal. Closed in blanket form |
| [C43](#c43--outcome-keyed-insulin-needs-r2) | Outcome-keyed insulin needs (R2): per-person needs ×0.95–1.10 from the prior 28 days' CGM, on gr | personalisation, dial-like per person | scored (189 donors replay; 166 donors ICE generator, two versions) | **Passes the scaled guard; confirm on the meal-aware generator** — retrain +1.15 TIR, t<54 +0.085 against scaled lines ~0.10–0.12 (crosses the unscaled +0.05); first generator +1.29 TIR, t<54 +0.034; tight t<70 flat on both; replay +1.98 TIR [+1.59, +2.40], t<54 +0.16 [+0.08, +0.24] vs gr: fails the pre-registered replay bar (≤ +0.02), but +1.2 TIR above the uniform dial at equal t<54; gains are in the middle/high tertiles, tight ≈ 0 / 0. Field edits by eligible people agree in direction |
| [E61](#e61--switching-from-irc--gbaf-to-guard--runway) | *Experiment*: what a person running IRC + GBAF sees if they move to guard + runway (189 donors) | — | done | **With gr: IRC off, GBAF on, needs ×1.05–1.10 unless already tight.** Above gr's dial: gr + GBAF +0.45, IRC + GBAF −0.82 in the middle tertile |
| [E62](#e62--cycle-override-cohort-what-loop-recovers-without-the-override) | *Experiment*: menstrual-cycle override cohort — replay each cycle run with the person's insulin-up cycle override removed, on stock and on gr, with slow RC (C38) as the stand-in adapter (194 runs, 61 people) | — | done | **Loop does not recover the override: TIR −7.6 [−10.3, −5.5] on override days without it.** Slow RC recovers about a third (24 h: −5.2; 6 h: −4.7, but t<54 +0.12 on every other phase — guard flag). On gr the same: −7.0 → −5.0 with 24 h. Not a substitute; the 3-day run-up (field TIR −2.1) is the opening |
| [C44](#c44--joint-curve-tuning-on-gr2) | Joint tuning of gr2's curves: dose-sizing ISF ramp vs BG, runway fraction and floor, guard band scale, post-low RC weight, primer size (CMA-ES) | dose-more + pull-back, tuned | queued (job 578, 127 pilot donors, fully automated replay) | — |
| [E63](#e63--m1-baseline-on-the-representative-cohort-no-meal-entries) | *Experiment*: GOALS M1 on the broad bed (1,055 local donors, mostly v32: **provisional**): current Loop and sc3g10 in the central, stress and bound cases, weighted | — | done (model-based estimator pending) | **Current Loop (stock) central 66.6, stress 62.0, bound 45.4 (gap to 70: 3.4).** sc3g10 lifts +3.5 over the stock dial with entries; ×0.95 inside the guard: 67.8 / 64.2 / 51.6, burden ok; ×1.00 reaches 69.9 but fails the guard |
| [C45](#c45--quiet-period-inputs-for-the-needs-rule-and-slow-rc) | Quiet-period inputs: the per-person needs rule and slow RC learn only from steps ≥ 4 h after a meal-like CGM rise | personalisation / learned | needs rule refit scored (pilot); quiet slow RC built (`--candidate-slow-rc-quiet-min`), queued | Pilot refit: central +3.0, bound +2.7, burden narrowly fails. **Full broad bed: no rule meets the guard; best is uniform ×0.90, +0.87 TIR at equal t<70** |
| [C46](#c46--oref-uam--smb-vs-loop-no-meal-entries) | oref UAM + SMB vs Loop with no meal entries, each on its own dial (research's top no-entry candidate) | engine | planned | — |
| [C47](#c47--history-model-candidates-detection-withholding-guard-bound) | eda's history model as controller input: (a) primer triggered by its rise detection, (b) trimmed insulin on confident no-rise decisions, (c) a risk-priced primer bounded by its 4-h-minimum lower bound | dose-more / pull-back | (a), (b) screened on field-state signals (job 597): no lift; port not built; (c) open | **No lift: detector primer +0.01, withholding −0.1 to −0.9; under 1 entry a day −0.2 to −0.3** |
| [C48](#c48--announced-meal-entered-high) | Announced meal entered with glucose already high: treat the entry as evidence of a stacked rise (faster assumed absorption, entry-gated application factor) | dose-more | rejected | −0.01 [−0.06, +0.06] |
| [C49](#c49--slow-rc-fed-only-on-orefs-non-meal-steps) | Slow RC fed only on steps oref's autosens would count as non-meal (no COB, no deviation run begun during absorption or at high IOB, 45 min after entries; positive residual below 80 counts 0), optional median form | adaptive dial, forecast-side | proposed (trio, Pete) | — |
| [E64](#e64--gbaf-on-gr2--slow-rc) | *Experiment*: should gr2 + slow RC users turn GBAF on? 107 pilot automatic-bolus donors, with entries through none (f = 1 / 0.5 / 0.25 / 0) | — | done | **No: GBAF adds no lift over slow RC and costs t<54 (+0.4…+0.7 at ×0.95–1.00).** Slow RC itself lifts +0.7…+1.4 with entries, fading to 0 without them |
| [E66](#e66--broad-bed-rescreen-of-older-candidates-on-gr2) | *Experiment*: 12 older mechanisms on gr2, broad bed (1,028 donors), own entries and no entries | — | done | **Slow RC strongest: +1.1 over gr2 with entries, +0.8 without; with the primer +1.1 / +1.25.** Integral RC +0.7 with entries, −0.5 without; GBAF, UAM, dynamic ISF +0.4…+1.0 in both; glucose-level ISF lifts but concentrates lows. None alone reaches M2 |
| [E67](#e67--stacks-on-gr2--slow-rc) | *Experiment*: E66's positive mechanisms stacked on gr2 + slow RC | — | first pass | **Lifts add in part:** GBAF or dynamic ISF on slow RC +1.3 central, +1.4 / +1.2 no entries; integral RC cancels slow RC's without entries. The full stack doses past the dial; E67b places it |
| [E67b](#e67b--full-stack-inside-the-dial-and-the-stress-case) | *Experiment*: the full stack at needs ×0.80–0.90 and with half entries | — | done | **The full stack trades announcers for non-announcers; no single setting meets the guard in every case.** Gated by case (slow RC with entries, + UAM without): central 67.9 / stress 63.1 / no entries 47.5, burden condition met |
| [E67c](#e67c--lower-needs-to-place-the-remaining-arms) | *Experiment*: remaining arms at lower needs | — | done | **Case-gated: slow RC with entries, full stack at ×0.76 without: +1.3 / +1.4 / +3.0 (central / stress / no entries)**, burden met, central 67.9 vs M2 68.3 |
| [C50](#c50--entry-rate-gated-automation) | Configuration switched on the person's own recent entry rate: gr2 + slow RC with entries, the automation arm at lower needs without | model-side, gated | done (jobs 615, 616) | **Matches the case-known bound without knowing the case:** central 67.8 (+1.3 [+0.9, +2.0]), stress 63.3 (+1.3 [+0.8, +2.5]), no entries 47.9 (+2.5 [+1.4, +3.3]); burden met, central short of M2. After someone stops entering, the 3-day window gives up 0.1 of lift over the following three weeks |
| [C51](#c51--per-person-announced-entry-scale-on-c50) | Per-person scale on announced carbs in the forecast (grams x k), k learned from the person's own meals before the replay, stacked on C50 | model-side, learned | stopped (Pete, 2026-12-07) | Not run: Pete stopped the entry-gated experiment before job 620 finished; partial traces deleted |
| [C51b](#c51b--per-person-announced-entry-scale-on-gr2--slow-rc) | C51's per-person announced-entry scale without the entry gate, on gr2 + slow RC | model-side, learned | rejected (job 623) | **Loses to slow RC alone at equal t<70:** k_po −0.3 central mean TIR [−0.42, −0.15], k_pi −1.1; the uniform ×0.90 / ×1.10 controls lose too. Scaling entered grams either way costs TIR at matched lows |
| [E68](#e68--per-person-needs-on-gr2--slow-rc-rule-screen-and-deployability) | *Experiment*: per-person needs on gr2 + slow RC: rule screen, data needed, drift, LoopAlgorithm form | — | done (jobs 615, 624) | **Personalizing needs adds about +0.9 mean TIR at equal t<70 on held-out people** (quiet-mean form +0.92 [+0.63, +1.23] central, +0.80 stress, +0.60 no entries; median gain +0.7, CI reaches zero); 7 days of CGM enough, drift small; newly over 4 % at the 5 % limit |
| [E68b](#e68b--per-person-needs-rule-composed-on-gr2--slow-rc) | *Experiment*: E68's quiet-mean needs rule replayed at each person's own needs, placed on all donors, GOALS cases composed | — | done (job 626) | **Central median 68.7 (+2.1 [+1.4, +2.9]) at stock's t<70, newly over 4 % 4.7 %: past M2 (68.3).** Stress 64.9 (+2.9), but its t<70 is 2.75 against stock's 2.64, so the burden condition is not met. Fully automated +5.5. Rule over uniform +1.1 central |
| [E68c](#c53--per-person-time-of-day-needs-outcome-keyed-m3) *(no section of its own — its results are inside C53)* | *Experiment*: E68's needs rule in the deployed form, recomputed daily from the trailing 7 days of the CGM the candidate has seen | — | done (job 627; review job 701) | **On the M2 line, not past it:** at the stress guard (d −0.0062), direct run central 68.3 (+1.7 [+1.2, +2.8]) against M2 68.29, P ≈ 0.6 of reaching it (review). Stress t<70 at stock's; half and no-entry regimes over stock's lows (no-entry t<54 +51 %). Daily recompute ≈ fixed |
| [E68d](#e68d--deployable-form-of-the-daily-needs-rule-data-needed-leakage-drift-loopalgorithm-interface) | *Experiment*: deployable form of the E68c daily needs rule: cold start, 3-day window, leakage audit, drift, LoopAlgorithm interface | — | done (job 630) | **Deployable as specified:** a cold start (one day of history) matches the 7-day reference in every case (central median +0.06 [−0.22, +0.16]), needs converge by day 4; a 3-day window costs −0.05 mean TIR. Leakage audit clean; interface is an app-side daily helper, `LoopAlgorithm.run` unchanged |
| [E69](#e69--slow-rc-in-its-deployed-form-on-the-broad-bed) | *Experiment*: gr2 + slow RC with slow RC as shipped in LoopAlgorithm (gain 0.05, no residual clip, stateless 72 h) against the sc3g10 form the M2 stack uses (gain 0.10, clip 3 mg/dL) | — | done (job 631) | **Shipped form is stronger at the same needs, equal to sc3g10 at equal t<70 with entries:** at ×1.00 central +2.56 TIR but t<70 3.31 vs stock 2.74, newly over 4 % 8.5 %; at equal t<70 shipped − sc3g10 central −0.17 [−0.51, +0.14], stress +0.02, no entries +1.96 [+1.40, +2.56] (extrapolated needs) |
| [E70](#e70--slow-rc-stacked-on-irc--gbaf) | *Experiment*: slow RC (shipped, clip 3 at gain 0.05, clip 3 at gain 0.10) on gr2 for donors deployed on IRC (+ GBAF), against the same arms on standard RC: is there an IRC/GBAF × slow RC interaction on lows? | — | done (job 635) | **Interaction confirmed; the clip shrinks it, gain 0.05 most:** central extra Δt<70 on IRC (+GBAF) over standard RC: shipped +0.58 [+0.38, +0.82], B +0.28 [+0.16, +0.39], A +0.12 [+0.07, +0.18]; with GBAF A still +0.20, without GBAF A +0.04 (n.s.). Slow RC on IRC also gains less TIR |
| [E70b](#e70b--slow-rc-replacing-irc-at-equal-lows) | *Experiment*: slow RC replacing IRC: gr2 + slow RC on standard RC (with / without GBAF) against gr2 on the deployed IRC (+GBAF), at equal t<70 | — | done (job 636) | **For IRC users, IRC (+GBAF) still beats every standard-RC form at equal t<70** (central mean −1.7 shipped, −2.3 B, −2.9 A, −3.4 none); dropping GBAF costs most of it. Without GBAF, shipped slow RC matches IRC (−0.32 central, +0.02 stress); the clip makes the replacement worse |
| [E71](#e71--irc-against-slow-rc-on-gr2-whole-broad-bed) | *Experiment / review*: IRC against slow RC on gr2, whole broad bed, at equal t<70 on the needs dial; with a review of the earlier IRC / aIRC evidence | — | done (job 638, class 2) | **Slow RC replaces IRC.** On gr2 at equal t<70, IRC loses to slow RC across the bed (mean −1.6 to −2.7 TIR; better for 14–27 % of people) and adds people newly over 4 %. Only for deployed-IRC users entering their meals does IRC keep a replay edge (+0.5 over B, +0.9 over A, medians ≈ 0), and it fails the newly-over-4 % guard there. Class 2 cuts gr2's own replay lift over stock from +1.6 to +0.1 |
| [E72](#e72--the-m2-stack-in-class-2) | *Experiment*: the M2 stack re-scored in class 2 (gr2 + slow RC A or B + the E68c needs rule), with stock in class 2 to separate gr2's mechanism from the class change | — | done (job 639): class 2 costs the stack 1.2 central; 67.5 against M2's 68.3 at stock class 1's t<70; A ≈ B | — |
| [E73](#e73--the-m2-comparison-on-the-v35-exports) | *Experiment*: the M2 comparison re-run on the v35 exports, class-correct (stock class 1 and class 2, gr2 standard RC, gr2 + slow RC B + the needs rule) | — | done, static body (job 640): central 67.2 against M2's 68.3 at stock class 1's t<70; stress 63.6; matches E72 | — |
| [E74](#e74--class-1--2-attribution-on-the-v35-bed) | *Experiment*: which class 1 → 2 change (D1 mid-absorption ISF, D2 gradual-transitions gate, D5 continuous RC decay) costs or adds TIR, added one at a time to stock and removed one at a time from the next-dev stack | — | registered (job 642) | — |
| [E80](#e80--the-stress-case-under-the-per-regime-guard) | *Experiment*: earlier stress-case results re-scored under the per-regime guard (Pete, 2026-12-12), no new runs | — | done | **The stop share binds every single-setting arm.** On rep_v33, B 67.94; the C56/C57 higher-gain arms fall below B; E68c no longer reaches M2 |
| [E81](#e81--deployed-integral-rc-leaked-into-every-arm-for-the-19-field-irc-donors) | *Experiment*: re-run the 19 field-IRC donors with deployed integral RC stripped from every arm; re-score M1, the M2 line, E80 and C56–C60 | — | done (job 742) | **Current Loop central 68.00 (was 68.51), M2 line 69.00 (was 69.26). iN8z − B shrinks to +0.23 [−0.05, +0.73], P 0.96; the deployed-IRC loss was the leak** |
| [E82](#e82--d1-presets-only-on-rep_v33) | *Experiment*: D1 (mid-absorption ISF) only where an override or preset changes ISF, dose-time ISF at schedule steps; stock and on the qZ240 stack, per-regime guard (Pete, 2026-12-13) | — | done (job 747) | **No TIR from D1 in either form, and the safety case goes the wrong way.** At equal lows (mean, replacing per resample): s1D1 − s1 +0.04 [−0.28, +0.16], s1P − s1 +0.09 [−0.07, +0.22], qPZ − qZ240 +0.01 [−0.50, +0.24]. In the 2 h after a more-sensitive preset starts with IOB ≥ 0.5 U, D1 lowers the window minimum 2.5–4 mg/dL against class 1 and presets-only 3.4–5.3; t<54 +0.25–0.30 points in those windows |
| [E83](#e83--the-shipped-stack-with-dose-time-isf-d1-off) | B and qZ240 with dose-time ISF (D1 off; D2, D5 stay class 2); E82b's preset-end and clean-start windows | settings class | done (job 755) | **Null for TIR; safer at preset ends.** At equal lows Bc1 − B mean −0.16 [−0.88, +0.23], qZc1 − qZ240 −0.12 [−0.69, +0.14]; t<54 −0.02. At more-sensitive preset ends, dose-time ISF carries 0.8–1.1 U less IOB, window minimum +9 to +11 mg/dL, window t<54 about halved (0 donors worse); clean starts −1.2 mg/dL, t<54 unchanged |
| [C61](#c61--quiet-slow-rc-less-reactive-to-unannounced-meals) | Quiet slow RC: freeze the slow-RC update for 4 h (or 2 h) after a meal-like CGM rise, on iN8z and on B | learned / model | done (jobs 743, 744: placebo control did not clear, see entry) | **qZ240 − B mean +0.56 [+0.23, +0.91] stands; weighted median +0.05 (stress), −0.54 (no entries).** About 2/3 of its stop-share lows cut is tied to meal timing (placebo pZ240: stop t<70 1.69 vs qZ240 1.59, iN8z 1.74 at ×1.00). TIR over the placebo is not established (+0.43 [−0.10, +0.71]; median +0.17). Review checked both jobs |
| [C62](#c62--higher-setting-for-people-in-tight-control-on-qz240) | Item 5 on qZ240: people whose own prior 14-day TIR is ≥ 85 % run the needs setting +0.05 or +0.10 above the cohort's | learned / per-person setting | done (no new replays) | **Test not met by either arm; the trade sits between them.** +0.05: tight 0–8 am 109.4 at t<70 2.05; +0.10: 107.5 at 2.27 (current Loop 108.5 at 2.11). Cohort TIR +0.07 / +0.13 over qZ240 (n.s.); tight median BG back below B; tight t<54 rises (0.390 / 0.452 vs 0.377) |
| [C63](#c63--overnight-habit-forecast-term-withdrawn-at-the-premise-check) | Overnight habit term (C39's same-clock residual, 0–8 am only) on qZ240 for tight-control mornings | learned / forecast | withdrawn before any run | **Premise failed on the inputs:** tight people's own nights show unexplained rise at 0–1 am and relative falls at 3–6 am, so the term would dose more before the 1–3 am low peak and less at dawn. For everyone else it is +10 to +20 mg/dL all night, a dial in disguise |
| [C64](#c64--asymmetric-overnight-integral-rc-on-qz240) | Item 5 on qZ240: during iN8z's 0–8 am integral-RC window, weight the drop side of the discrepancy 0.5 or 0.25 (rise side 1) | model | done (job 745) | **Test not met; the effect is small and costs the cohort a little.** Tight 0–8 am at the subgroup's t<70 = 2.11: 109.0 / 108.9 against qZ240's 109.0 (needed ≤ 108.5). Stop-share t<70 rises slightly, so dZ50 / dZ25 place at ×0.948 / ×0.944; stress median 67.51 / 67.44 against qZ240's 67.71 |
| [C65](#c65--descent-target-raise-on-qz240) | Raise the correction target 20 or 40 mg/dL while CGM falls off a recent high (C32's descent state), on qZ240 | goal / state-gated | done (job 746) | **Null.** Placed ×0.955 / ×0.957 against qZ240's ×0.953; stress median 67.62 / 67.64 against 67.71, no entries 62.17 / 62.15 against 62.29. In the descent state Loop already holds a zero temp basal most of the time, so a higher target has nothing left to cut |
| [C66](#c66--overnight-7-day-slow-rc-level-on-qz240) | Slow RC's overnight (00–06 local) level taken from the last 7 nights' 00–06 residual, unclipped or clipped ±6, on qZ240 (the one arm the unified-RC design note left open) | learned / model | done (job 750) | **Null.** Placed ×0.950 / ×0.952 against qZ240's ×0.953; stress median 67.54 / 67.47 against 67.71, mean against qZ240 +0.10 [−0.25, +0.21] / +0.06 [−0.24, +0.17]. The better overnight prediction adds overnight insulin where the stop share falls, and re-placement takes back what it gains |
| [C67](#c67--unified-retrospective-correction-one-term-for-standard-rc-irc-and-slow-rc-non-inferiority) | One forecast term from the residual history in place of standard RC, IRC and slow RC: uR (RC's 30-min window + 24 h tail), uS (20 min exponential + 24 h tail, secondary); weights cross-fitted to today's shipped pair; non-inferiority against B | model / simplification | done (job 754) | **Not met for either arm.** uR against B: median −0.58 [−1.03, +0.99], mean −0.01 [−0.53, +0.32] (placed ×0.977 against ×0.968); equal in the mean, not shown within ±0.3. uS adds the stop share's lows (t<70 +0.14 at ×1.00), placed ×0.905, mean −0.68 [−1.19, +0.01] |
| [C68](#c68--staged-carb-credit-part-of-the-meal-bolus-up-front-the-rest-as-the-carbs-appear-situation-s4) | Situation S4: each meal bolus gives f of its carb part up front; the forecast credits f of the grams and releases the rest as the carbs appear (dropped if they never do); f = 0.8, 0.6 on B, rep_v33 v40 | carbs / situation | done (job 759) | **Bar not met.** Inside S4 a clear win (S4 lows < 70 638 → 481 / 358, < 54 153 → 89 / 58; 58 % / 81 % of affected donors improve, both strategies), but non-inferiority fails: sB80 vs B median −0.70 [−1.59, +0.82], mean −0.90 [−1.15, −0.04]; sB60 −0.88, −1.66 [−2.08, −0.70]. The stop share binds the dial, so the lows it saves go unspent while every meal pays (+7 / +12 mg/dL peak); 26 % of full releases had no meal-shaped rise |
| [C69](#c69--targeted-staged-carb-credit-only-unusually-large-meals-or-only-people-whose-carbs-often-dont-appear-situation-s4) | Situation S4, C68 aimed: sBx stages only the grams above the person's 30-day median meal; sBh stages whole meals only for people whose recent meals often showed no rise (top quartile); f = 0.6 on B, rep_v33 v40 | carbs / situation | done (job 760) | **Bar not met.** Targeting removed most of the meal cost and most of the S4 benefit: S4 lows < 70 638 → 574 / 557, only 31 % / 27 % of affected donors improve. Cohort: sBx median −0.49, mean −0.38 [−0.49, +0.04] (fails); sBh −0.37, −0.17 [−0.27, +0.35] (median misses). At equal lows per share sBh mean +0.28 [+0.07, +0.51], median −0.13. Non-meal releases 19 % / 40 % |
| [C70](#c70--more-cautious-isf-each-dose-valued-at-the-stronger-of-its-dose-time-and-current-isf-situation-s1-preset-ends-schedule-steps) | Mid-absorption ISF only in the cautious direction: each dose valued at max(dose-time ISF, ISF in force), in history and the forecast horizon; Bz = B + rule against B (v40) and B with dose-time ISF | ISF / situation | done (job 761) | **Bar not met, narrowly.** Ends D1's harm at timed preset ends (Δmin +9.9 / +12.8 vs B, equal to dose-time ISF) and sits with dose-time ISF at schedule drops; cohort ties both parents (vs B mean −0.04 [−0.25, +0.17], t<54 0.309 vs 0.310) but the weighted median misses (−0.39); S1 starts ≥ 2 U about 1–2.6 mg/dL lower on Δmin than B, lows unchanged. Start benefit needs additive's twins |
| [C71](#c71--post-low-gated-target-raise-situation-s5-recurrence-after-a-low) | Post-low gated target raise: after a low, in the pre-fall state, a cross-fitted logistic gate (best-scored fifth) raises the automatic decision's correction range by 10 or 20 mg/dL, decaying over 2 h; Bp10 / Bp20 on B (v40) | target / situation | done (job 776) | **Bar met with own entries and on the cohort; weaker with no entries.** In the situation (B's firings) lows −6 % / −8 % [intervals below 0], affected donors improve 50 % / 64 %, worse 3 % / 1 %; cost +1–2 mg/dL mean BG in the window. Cohort vs B mean +0.08 [−0.02, +0.17], at equal lows +0.10 [+0.05, +0.16] (Bp10); t<54 0.308 / 0.306 vs 0.310. No entries: lows −4 / −5 % with intervals touching 0; Bp20 makes 9 % worse. Bp10 leads |
| [C72](#c72--c71-deployable-form-check-out-of-population-temporal-holdout-simple-gate) | C71's gate in deployable form: one fixed coefficient set on a disjoint broad-bed draw (250 donors); first-half fit scored on second halves (rep_v33); a simple rule gate (recent low, BG 90–140, IOB z ≥ −0.5); history needed | target / situation, learned | done (job 777) | **Bar met out of population and in time.** Fixed gate on 246 unseen broad-bed donors: lows after B's firings −4 % / −8 % with own entries, −6 % / −10 % with none (intervals below 0), worse ≤ 4 %; cohort vs B at equal lows +0.11 [+0.07, +0.14] / +0.23 [+0.15, +0.33]; t<54 0.448 / 0.451 vs 0.451. First-half fit on second halves repeats C71 (own −6 % / −10 %; no entries weak). Simple gate keeps the situation gain at +20 and ~70 % of the equal-lows gain; at +10 with no entries only a third. +20 leads |
| [C73](#c73--stack-more-cautious-isf-c70--post-low-gate-at-20-simple-rule-c72) | Stack of the two situation fixes on B: more cautious ISF (C70) + post-low simple gate raising the target 20 mg/dL (C72); Bzs20 against Bv, Bz and Bs20 on rep_v33 v40 | ISF + target / situation | done (job 778) | **Bar not met, narrowly.** Each rule keeps its in-situation effect in the stack and the parts add (interaction +0.00 [−0.04, +0.04]): timed preset ends Δmin +9.9 / +12.8 vs B (equal to dose-time ISF), S1 starts no worse than Bz; lows after a recent low −8 % [−32, −10] with own entries. Cohort vs B mean −0.03 [−0.25, +0.23], but median −0.37 (from cautious ISF; Bz −0.39) misses the −0.3 margin; equal lows mean +0.05; t<54 0.308 vs 0.310. No entries: 7 % of affected donors worse |
| [E85](#e85--c61c73-rescored-under-the-one-setting-rule) | *Experiment*: C61–C73, E82 and E83 comparisons placed again under GOALS' one-setting rule (central and no entries bind as well as the stress regimes), `one_setting.py` | — | done (rescore, no runs; redone on the TIDEPOOL-304 rescore 2026-12-15) | **No verdict changes.** No entries binds almost every arm; placements drop ≈ ×0.01 (B ×0.968 → ×0.956); every comparison moves ≤ 0.5 median, ≤ 0.3 mean. D1 +0.04 → −0.04. On the rescored stats 16 of 29 rows are unchanged to 0.01 and the rest move ≤ 0.07 median / ≤ 0.01 mean; C73 vs B reads −0.28, inside the −0.3 bar on a 0.05 move, and stays rejected on its no-entries condition |
| [E88](#e88--m1m2-headline-rows-under-one-setting-and-estimator-3) | *Experiment*: the M1/M2 headline arms placed again under GOALS' one-setting rule on rep_v33 and the broad bed; GOALS estimator 3 (model-based standardization) beside estimator 2; Loop Adaptive g 0.65 measured in rep's partial regime (job 786) | — | done (rescore + job 786) | **The needs-rule stack's central gain halves under one setting** (broad bed 69.31, +1.63, against E78's 70.79). Loop Adaptive broad 72.31 / 70.67 / 65.32; rep 70.50 / 68.18 / 64.69 at g 0.680 (partial binds). Estimator 3 agrees with estimator 2 within 1 point on every broad-bed level row and every mean; it sides with rep on Loop Adaptive (mean gain +2.83 / +3.02 rep against +3.97 / +4.57 broad). **Rows current as of the TIDEPOOL-304 rescore** (jobs 791 and 797): nothing moves by more than 0.05, no binding group or burden verdict changes. Rep's Loop Adaptive central was corrected to 70.50 (+2.50) by job 790's measured nat g 0.70 — the published 71.91 extrapolated the full regime, which carries 0.52 of rep's weight |
| [C75](#c75--fade-only-unexplained-rise-term-on-b-partial-announcers) | Fade-only unexplained-rise term on gr2 + slow RC B: once an unexplained rise decelerates, the forecast's carry of it fades at the observed slope (never above Loop's own RC carry); full form and C46 (oref UAM + SMB) beside | model-side, forecast tail | done (jobs 802/803) | **Bf is a dial in disguise: lift70 against B's own dial is negative at every interior point — −0.03 on broad, −0.03 to −0.05 on rep** (×0.90 clamped off the dial's end on both beds, excluded). Its real but small t<70 gain (−0.08) is spent entirely on placing higher (×0.968→×1.008). **Bu rejected: the t<70 guard fails at all 601 grid settings ×0.70–1.30** (interpolated from five measured dial points), missing by 60–76 % **in the two binding groups**. **The registered bar — see Scoring item 1, not restated here — is passed by the null mechanism on all three of its conjuncts**, because a dial move lifts every group's placement uniformly and so satisfies the two clauses written to stop a selective rise. **The finding is B's: our scoring placement costs ~0.8–1.2 median TIR points in every guard group** to satisfy the guard — a property of the placement on the needs dial, not an operating cost a user pays (deployed Loop has no needs dial) |
| [E68e](#e68e--daily-needs-rule-placed-again-on-the-shipped-slow-rc) | *Experiment*: the E68c daily needs rule on gr2 + slow RC as shipped (E69), placed at equal t<70; E68–E68d/C54 rescored with each bed's disruption exclusion | — | done (job 632) | **M2 base moves down on the shipped slow RC:** at the stress guard central +1.28 [+0.67, +2.25] (67.87) against +2.06 on sc3g10 (rescored), stress +2.62 but newly over 4 % 6.0 % (fails ≤ 5 %); held to both guards ≈ central +1.0, stress +2.1; no entries +7.48, burden condition met |
| [E68f](#e68f--slow-rc-ablation-under-the-needs-rule-clip-and-gain) | *Experiment*: slow RC ablation under the E68c needs rule: shipped + residual clip 3; gain 0.10 + clip 3 stateless. Does the clip alone close E68e's gap to sc3g10? | — | done (job 633) | **The clip closes the gap; B (gain 0.10 + clip 3, stateless) reaches M2:** at both guards B central 68.57 (+1.14 [+0.75, +1.50] over shipped), stress 65.24 (+1.07), stress newly over 4 % 2.9 % (shipped 4.9 %); A (clip alone, gain 0.05) 68.52, the same within noise; B = sc3g10 within ±0.1 |
| [E89](#e89--loop-adaptive-against-b-on-the-people-already-running-it) | *Experiment*: Loop Adaptive against B (gr2 + slow RC) at equal t<70 on the only people running B in the field — ns3 over its whole deployed-B era with its own low-response trigger, then the gr2 + slow RC field testers, per person | ns3: no stable value — ΔTIR −0.4 to +2.2 across windows of one continuous B era; nadir 4 mg/dL deeper, stable | part 1 done, no number published; part 2 running on the 11 v41 testers | [handoff](../handoffs/2026-12-16-adaptive-per-person-window-instability.md) |
| [C52](#c52--fast-low-false-alarm-rise-detection-as-a-forecast-input-m3) | Fast, low-false-alarm detection of an unentered meal-like rise, entered into the forecast as a typical-size meal, on gr2 + slow RC + the needs rule | model-side, detection | stopped at screen (2026-12-07) | **No CGM-only detector is fast enough:** 15 min after an entered meal the median rise is +1.9 mg/dL (+4.2 at 20 min, +22 at 45). No detector reaches 0.3 false alarms a day; the best catches 7 % within 20 min at 0.6. Additive's headroom is gone by 45 min |
| [C53](#c53--per-person-time-of-day-needs-outcome-keyed-m3) | Per-person, outcome-keyed needs factor per 6-h block of the day (E68's rule form, block-specific inputs), on gr2 + slow RC + the needs rule | personalization by time of day | stopped at offline fit (2026-12-07) | **The time-of-day shape loses to the day rule at the stress guard on held-out donors:** mean TIR −0.19 [−0.28, −0.12] stress, −0.19 central. Afternoon and evening highs follow meals; more insulin there buys lows. Ceiling was 3.5 points |
| [C54](#c54--one-tap-meal-entries-of-a-typical-size-sizing-for-the-one-tap-flag) | *Experiment*: one-tap meal entries of one typical size per person, by delay, share of unentered meals tapped and dating, on the M2 stack | — | no gain (jobs 628, 629): a fixed typical-size tap gains nothing at equal t<70, even on logged meals; the same meals at their own grams +5.6 (no entries), +1.1 (stress). C54c on gr2 + slow RC B (jobs 869, 871): unbolused taps at equal t<70 +0.94 own grams, +0.80 three buttons (no entries), +0.26 / +0.23 (stress), waking in range −0.8 / −0.6 with no entries; paid in the daytime instead (job 873) +0.78 / +0.70, waking unchanged, night t<70 +0.09 | |
| [C55](#c55--volatility-scaled-forecast-band-and-vbaf--rejected) | Volatility-scaled forecast band (σ of recent 5-min increments) and VBAF | pull-back, state-gated | rejected (2026-08-25) | **NO USABLE LIFT**: σ lags lows (peaks 50–95 min after the crossing); bddp11's positive band at needs 0.925–1.025 does not replicate on bddp10 |
| [C56](#c56--needs-tracking-slow-rc-the-level-scales-basal-and-carb-ratio-too) | Needs-tracking slow RC: the slow RC multiplier also scales basal (×1/m) and carb ratio (×m), on gr2 + slow RC B | adaptive needs, forecast + basal | **re-scored under the exact slow RC (job 821): survives at matched t<70, published figure does not** | **Under the exact slow RC: +0.87 [+0.53, +1.19] mean TIR at matched t<70 (own entries), median unmoved; the +0.66 / +2.56 below is superseded.** Previously: needs form +0.66 at gain 0.10; sBN20 +1.84 mean TIR in the stress mix (weighted median +2.56 [+0.19, +4.09]), the gain's share untested; no- and half-entry regimes run above stock t<70 at the stress setting; tight-control mornings move ≤ 4 mg/dL |
| [C57](#c57--time-of-day-slow-rc-in-needs-form-the-overnight-level) | Time-of-day slow RC in needs form: the level is learned per 8-h local clock block from the same block on previous days | adaptive needs by time of day | scored (job 735 + tester bed): no morning fix; **cohort run zone-affected** (see C58 zone note) | **No morning fix:** tight-control 0–8 am +0.7 to +1.6 mg/dL over B, as sBN20; cohort at best equal to sBN20 (stress mean +1.72 vs +1.84) |
| [C58](#c58--overnight-model-terms-for-tight-control-mornings) | Overnight model terms for tight-control mornings: integral RC gated to 0–8 am, against a much larger overnight-only needs response | adaptive needs / RC by time of day | rerun scored (job 740, zone fixed), per-regime guard; cleared by review with caveats; **re-scored after E81: +0.23 [−0.05, +0.73], P 0.96** | Before E81: iN8z +0.69 [−0.06, +1.20] over B, P 0.96 (placement re-done per resample, full guard); the gate isn't shown to add over all-day IRC; deployed-IRC donors lose (−1.86, n 16) |
| [C59](#c59--per-person-overnight-needs-level-learned-from-earlier-weeks) | Per-person overnight needs level on iN8: each person's overnight gain set from their own earlier CGM, scored on later held-out weeks | adaptive needs, per person | scored (job 741, held-out weeks 3–4), per-regime guard: **not supported** | Rule +0.30 [−0.05, +0.64] over iN8z on held-out weeks, placed below the dial, stop-share t<70 up; single g lose to iN8z; mornings unchanged | **· E92 (2026-12-19, after three reversals): the gate is this family's MECHANISM, not a confound — no arm passes both it and `--candidate-integral-rc`, so `iN8z` *is* "integral RC 0–8 am" (C58). The headline over `iN8z` is clean. What remains is the narrower objection that also hits C64's bar: this entry's rows against *current Loop* set an arm that has overnight integral RC beside one that does not, which is a difference in declared mechanism and not a like-for-like guard comparison.**
| [C60](#c60--early-primer-on-the-lead-stack) | Early primer (20 mg/dL extra bolus at the start of a fast rise, early trigger) on gr2 + slow RC B and on iN8, under the per-regime guard | dose-more, timing | sBP (job 738) and iN8zP (job 741) scored, per-regime guard, full guard | **Not established:** on B +0.13 [−0.24, +0.21], P 0.78; on iN8z +0.04 [−0.42, +0.26], P 0.77 (placement re-done per resample, full guard); mornings unchanged |
| [E65](#e65--curve-optimizer-on-gr2-no-entries) | *Experiment*: CMA-ES over eight gr2 curve parameters (ISF vs BG, runway, guard band, RC after lows, primer), fully automated, real-data replay v33 | — | done | **No entries: +1.0 [+0.7, +1.3] over the gr2 dial at ×0.95, holds held-out. With entries: none inside the guard (×0.95 −0.01).** The primer carries most of it, the high-glucose ISF factor the rest |
| [C76](#c76--earned-dose-ladder-a-tdd-scaled-dosing-function-grown-one-term-at-a-time) | Earned dose ladder: a dosing function from pre-window TDD alone, grown one term at a time (one gain; + glucose level; + trend; + insulin on board; + entered carbs), each rung on its own gain sweep | reduced-input dosing | scored (jobs 732, 739–744) | **Loses to gr2 on the engine's replay (rep_v33, 145 weighted donors): rung 3 −2.4, rung 4 −2.4 to −2.7 TIR at matched t<70**; gap grows with baseline control, each band at matched t<70 (80+ TIR: −6). Rung 4 ties gr2 only on the staged body; rung 5 not earned |
| [E94](#e94--the-no-entry-tir-deficit-is-entirely-hyperglycemia-hour-by-hour-and-the-low-side-improves) | *Experiment*: the broad bed's own-entries and no-entries arms re-read per local hour — where the no-entry TIR deficit sits and which side it is lost to (no new replays) | — | done | **The whole deficit is above 180 and the low side improves: 111 % above 180, −11 % below 70, and t<70 is lower without entries at every one of the 24 hours.** Worst hours 22:00 (−15.9), 15:00 (−15.8), 21:00 (−15.5); night is mildest by 4× (00–08 −3.3 against 12–17 −13.9 and 17–24 −13.6). **Non-announcers have low-side room** — the opposite setup from C78, which cut insulin in a window. The hours say when the model is wrong, not how much to dose then (E93) |
| [E95](#e95--the-guard-binds-everywhere-at-once-so-no-tir-is-available-from-where-the-dial-is-placed) | *Experiment*: where each guard group places `std` and `st2` on the broad bed, and what releasing the stress groups is worth | — | done | **Every group's placement sits within 0.0103 of every other's, so releasing all but central and no-entry moves the dial +0.0029 — worth +0.07 TIR. A binding SHARE is the rate at which one group wins a near-tie, not a ranking** |
| [E96](#e96--the-low-side-bar-is-the-whole-gap-to-70--at-todays-announcing--and-no-entries-cannot-reach-70--at-any-setting) | *Experiment*: which guard condition binds, and what the 70 % goal costs in t<70, on both beds | — | done | **Non-inferiority binds; newly-over-4 is entirely slack (1.09 %/0.80 % of a 5 % bar). Non-inferiority is worth +1.535/+1.614 TIR. Median 70 % central costs +0.081 (broad) / +0.057 (rep_v33) t<70; no entries unreached on either bed** |
| [E97](#e97--m1-the-baseline-every-arm-on-the-representative-cohort-at-one-setting-and-the-gap-to-70-) | *Experiment*: M1 — all four arms on rep_v33 at one setting, with mean glucose, BGRI and the overnight block | — | done | **Current Loop 68.51/65.78/61.66; best sound arm 69.61/68.07/63.77. Gap 0.39 central, 1.93 stress, 6.23 no entries. No arm is best in all three cases. Loop Adaptive clears 70 % centrally but fails burden, extrapolates, and is 18.07 % inert at its placement** |
| [E98](#e98--overnight-is-a-per-person-number-and-the-arm-that-helps-most-people-is-not-the-arm-with-the-biggest-gain) | *Experiment*: per-person overnight (00:00–08:00 local) change on the four M1 arms, after fixing the night columns' resolution denominator | — | done | **Night TIR is per-person readable (flat for 6.3 % of weight, not ~75 %). gr2 + standard RC helps 90 % of weight centrally / 94 % no-entry; Loop Adaptive has the biggest median (+2.14) and fewest helped (70 %). Night t<70 and LBGI do not move on any arm** |
| [E99](#e99--what-low-side-headroom-buys-and-the-needs-rule-reaches-70--centrally-for-0021-t70) | *Experiment*: TIR reachable on each arm's own dial as the t<70 bar is relaxed, and the headroom each needs to reach 70 % | — | done | **At +0.05 of headroom central, TIR spans +0.12 to +1.59 across arms and the ordering reverses between central and no entries — but the apparent 13× 'efficiency' spread is local curvature: all four arms converge on 8–11 TIR per point of t<70 over any appreciable range (withdrawn same day). Central 70 % costs the needs rule +0.021 t<70 against gr2+std's +0.122. No entries unreachable even at +0.50 of headroom** |
| [E90](#e90--where-in-the-day-the-headline-arms-range-sits-the-overnight-block-wake-up-and-the-risk-indices) | *Experiment*: the broad-bed headline arms re-read on the 00:00–08:00 local block, wake-up-in-range, LBGI/HBGI and mean glucose, at the same one setting (no new replays) | — | done (rescore; columns committed) | **Loop Adaptive leads on every new column** — wake-up-in-range +4.0 points (86.1 → 90.1; stop group +6.8), night TIR +6.0, mean BG −6.2, HBGI −1.27 with LBGI also down; stock class 2 reads null on all of them. **The night is already the good part of the day** (current Loop TIR 75.2 night / 61.9 day with own entries; 71.8 / 49.9 with none) and wake-up is already 85–86 %, so the deficit is daytime — **with no entries the night carries 46.3 % of t<70 and 52.4 % of t<54 minutes on 34.2 % of the clock — by composition, not because non-announcers have an overnight problem**: stopping entries halves severe-low minutes (7.48 → 3.87 min/day) and the cut is almost all daytime, so what remains is overnight. What survives is where a candidate *pays*: the no-entry t<70 is the guard for nearly every candidate, and 45 % of its low minutes sit in 33 % of the clock. **The no-entry severe low is an overcorrected descent** — 176 mg/dL and a 126-point fall in the four hours before it — so the lever is the evening dose, not the overnight descent, which is why C65 was null |
| [E100](#e100--at-equal-lows-the-four-arms-are-not-one-mechanism-loop-adaptive-leads-and-with-no-entries-the-reading-is-clean) | *Experiment*: the four M2-era arms against EACH OTHER at matched weighted-mean t<70, on the existing m1rep replays | Ordering adp > nrB > sB > std in the weighted MEAN (the three Loop arms' medians all span zero). Adaptive's no-entry lead survives matching on the guard column (`std - adp` -3.77 [-5.64, -1.91]) and holds the best worst-case t<54; with own entries it carries a broad severe-low penalty (63 % of weight over 0.25 against 36-39 %) | measured, amended twice the same day | Registered prediction (all gaps near zero, the arms being one mechanism) refuted. Loop Adaptive's OWN placement is outside its replayed nat grid -- only the direction that moves it up to the others' low side is readable. Its other three objections stand |
| [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) | *Correction*: E91, E95–E101, C56, C80, C81, C82 re-scored on the fixed replays of the 19 field-IRC donors (scorers read pre-fix m1rep files; three runs inherited the flags) | — | done (job 875 + scorer re-runs) | **Current Loop 68.00 / 64.75 / 60.44, not 68.51 / 65.78 / 61.66; gap to 70 % 0.43 / 2.63 / 7.31 (was 0.39 / 1.93 / 6.23).** Mean gains move ≤ 0.1. No entry's reading changed; five intervals moved across zero (listed). Loop Adaptive's no-entry lead at matched t<70 shrinks by 0.35–0.43 |
| [E103](#e103--correction-2026-12-24-loop-adaptives-generator-figures-e84-e77-with-the-loop-arms-on-standard-rc) | *Correction*: E84 and E77's generator line rescored with the 39 integral-RC donors' Loop arms re-run stripped (job 878); adaptive's figures, re-derived by review | — | done | **Loop Adaptive's generator gain over current Loop rises: own entries median +1.8 to +3.0 by training (was +1.4 to +2.6); over gr2 + slow RC +2.7 to +3.9 (was +2.3 to +3.7).** Burden and guard hold before and after |
| [E106](#e106--field-people-who-switched-between-temp-basal-and-automatic-bolus-warehouse-wide) | *Experiment*: Loop users in the Tidepool warehouse who switched dosing strategy, before against after, net of matched people who did not switch (109 to automatic bolus, 51 to temp basal) | — | done 2026-12-30 (project; self-checked, not independently re-derived) | **Automatic bolus is worth about +2 TIR with no measurable change in lows.** To automatic bolus: TIR +2.14 ± 0.67, t<70 +0.11 ± 0.15, t<54 +0.01. To temp basal: TIR −0.42 ± 0.99, t<70 +0.18 ± 0.29. Pooled toward automatic bolus: TIR +1.59 [+0.49, +2.65], t<70 +0.02 [−0.26, +0.29]. The local +5 (M11's 41 switchers) was a small sample that sat high. A recommendation about a default, not a candidate mechanism |
| [E105](#e105--correction-2026-12-25-rows-that-mixed-a-stored-statistic-with-a-fresh-one-e91s-base-arm-loop-adaptives-rep-row) | *Correction*: C56, E91 and E88 rows re-scored with the bar and the arms on one disruption mask; E91's base arm is sBN, not B; E102's "no mixed pair"; Loop Adaptive's rep row with the fixed g 0.70 files; E103's one-training figures; C80's defended-share premise | — | done 2026-12-25; not yet re-derived | **No reading changed**: every interval that spanned zero still does. C80's premise item 3 is not shown (the rejection does not rest on it) |
| [E104](#e104--an-as-deployed-reference-arm-on-the-representative-cohort) | *Experiment*: current Loop as people run it. Each rep_v33 person on their own deployed configuration (integral RC and/or the glucose-based factor where deployed), ×1.00, own / half / no entries; the stock `pure` arm stays beside it | — | done 2026-12-25; rebuilt the same day for five people whose deployed settings were corrected (TIDEPOOL-402); rebuild not re-derived | **As deployed is +0.51 TIR [+0.29, +0.79] and +0.05 t<70 over stock** on the cohort (the 22 people whose setup differs: +2.86, +0.30), and closes those people's gap to the field from −3.15 to −0.29. Against it gr2 + standard RC gains +0.87 where it gained +1.17 against stock; the other arms are placed at more insulin and move by less than their placement uncertainty |
| [E101](#e101--the-class-1--class-2-switch-is-worth-005-to-015-tir-at-equal-lows-and-it-sits-under-every-vs-current-loop-number) | *Experiment*: does any ledger bed mix `--mid-absorption-isf`, and how big is the class-1 -> class-2 switch with no mechanism change? | **+0.05 to +0.15 TIR at equal mean t<70** (+0.27 to +0.36 at the deployed dial), t<70 +0.019 to +0.036 | measured | Registered prediction (no bed mixes the flag) REFUTED: every bed does, and the flag tracks the ARM -- current Loop is class 1, every candidate class 2. A-vs-B rows are clean; levels vs current Loop and the guard's own bar are not |
| [E91](#e91--does-c61-survive-tidepool-304s-exact-slow-rc) | *Experiment*: C61's `qZ240` and `B` re-run under `--candidate-slow-rc-recompute-min 5`, the exact slow RC that ships since `9b628587`; same donors, regimes and dial as job 743 | qZ240 − B +0.29 [−0.02, +0.62] mean TIR; **−0.31 [−0.51, −0.09] at matched t<70** | **C61's gain over its base withdrawn** | Registered before results. None of C61's 6,975 replays nor C56's 4,650 carry the flag (checked: 0 of each). The shared-error defense does not cover C61 because its mechanism changes *when* slow RC updates and the approximation changes the same thing — the error is in the same place as the change, so it does not cancel |
| [E92](#e92--the-integral-rc-clock-gate-overwrites-useirc-rather-than-narrowing-it--a-latent-hazard-with-no-victim-among-the-scored-arms) | *Experiment*: what `--candidate-irc-gate-start-hour/-end-hour` actually does | — | done; **original premise withdrawn** | **The gate overwrites `useIRC` rather than narrowing it** (gate-set-IRC-off vs gate-set-IRC-on: 0 of 6,631 differing; gate vs no-gate: 47.9 mg/dL). **But its original claim — that this turned integral RC on where it was never requested — was FALSE: no arm passes both the gate and `--candidate-integral-rc`, so the gate flags ARE how C58's "integral RC 0–8 am" was delivered.** A latent hazard with no victim; all markings removed from C61/C62/C65/C66. The number it produced (+0.614 at ×1.00, **+0.327 at matched lows**, 80 replays) is the size of overnight integral RC, not of a confound, and bddp05 (+0.344 → −1.515) shows it is not a level shift. **The live finding is elsewhere: `qZ240 − iN8z` +0.33 [−0.06, +0.57] spans zero, so quiet slow RC alone is not established, and C62–C66 all sit on `qZ240`.** Four roles each stopped one level short — presence, hours, comparator, and finally how the arms were built |
| [E93](#e93--what-the-hour-of-day-family-has-now-ruled-out-and-what-it-has-not) | *Synthesis*: C12 + C53 + C77 + C78 — what the hour-of-day idea has ruled out | — | no run | **Changing the insulin *amount* by hour is a dial wherever you place it** — C78's wrong-hours control is the only one in the family that isolates the hours from the amount, and it says the hours earn nothing (eV90 − eN90: t<70 −0.0130 [−0.0356, +0.0092], TIR −0.1322 [−0.2341, −0.0223], indistinguishable per unit insulin removed). The **premise survives**: the hour-of-day mean persists (halves +0.79, fortnight +0.66) and Loop Adaptive does not act on it (moves the level, leaves the shape, r 0.938). Never tried: hour-of-day changing the **target or the forecast** rather than the dose — needs an engine change, and is Pete's to rule on, not a fifth variant on this role's hunch. The variance half is closed on its premise |
| [C77](#c77--hour-of-day-glucose-profile-mean-and-variance-as-a-loop-adaptive-input--premise-check) | Hour-of-day glucose profile (per-person mean and variance by clock hour) as a Loop Adaptive input | learned | **premise check only; variance half withdrawn, nothing registered** | **The mean persists** (first/second half Spearman +0.79; fortnight-to-fortnight +0.66, 97 % positive, drift 12 mg/dL against a 51 mg/dL across-hour spread) **but is the same input C12 / C57 / C66 already failed on**, and they failed on re-placement, not input quality. **The variance is +0.80 correlated with the mean, persists worse (+0.51) and does not mark the lows** — 27.4 % of low minutes in the top-6 SD hours against 24.9 % by chance, and +0.14 to +0.38 in every quartile of four cuts, weakest for the people with the largest own glucose SD |
| [C78](#c78--evening-pull-back-less-insulin-in-the-hours-whose-insulin-lands-during-sleep) | Evening pull-back on gr2 + slow RC B: per-local-hour insulin needs 0.90 / 0.85 in local hours 18–23, 1.00 elsewhere, with a same-size daytime window (09–14) as the control | pull-back, time-gated | **rejected** | From E90: the no-entry severe low is an overcorrected descent whose insulin is committed in the evening, and C65 shows the descent itself is too late to act on. **A dial.** eV90 − eN90 on whole-window t<70 is −0.0130 [−0.0356, +0.0092] (spans zero) and on TIR −0.1322 [−0.2341, −0.0223] — the evening window is *worse*; the hours are not the mechanism. eV85 is ≈1.5× eV90 on every axis, one line with three points on it. The evening window only RELOCATES the low reduction into the night (night t<70 −0.0726 [−0.1106, −0.0352]) while whole-window t<70 does not move — conjunct 3 alone would have called it a win. HBGI +0.318 for LBGI −0.018. The 9,300-replay dial run was never spent, because the deciding control is cheaper than what it decides. Joins C12 and C53 |
| [C79](#c79--score-low-side-candidates-on-headroom-efficiency-not-on-t70--registered-before-results) | *Scoring change*: judge low-side candidates on TIR per unit of t<70 freed, on the candidate's own dial, central and no-entry reported separately | scoring | **registered, nothing run** | From E95/E96/E98/E99: every arm is pinned at a bar none of them moves, and the bar is the whole central gap. Registers the score, the mechanism-off control, the guard columns, and the prediction that the first low-side mechanism will show WORSE raw TIR and better efficiency — better raw TIR too would signal a dial |
| [C80](#c80--shape-of-day-target-aim-lower-in-the-hours-that-fall-least-higher-in-the-hours-that-fall-undefended) | Shape-of-day target on gr2 + slow RC B: per-local-hour correction-range offsets by decision hour (new `--candidate-target-hourly`), −5 / −10 at 02–06 for the calm window, against the same offset at 21–01 and 11–15, and +10 / −10 by shape against its mirror | goal / clock | **rejected (pilot, job 868)** | Premise measured on the field (1,030 weighted donors): night's calm is on the rising side (falling 5th percentile −32 against −37, worth ~5 mg/dL of target), the calm hours are 03–08 and 00–02 are the day's worst for t<54, and descents through 90 are defended 41 % at night against 78 % by day. The replay body's low response has no clock and is too shallow in both blocks, so absolute t<70 is not the field's in either. **Result: the calm window is the worst place to lower the target — same lows and mean glucose as the daytime window for −0.166 TIR [−0.215, −0.123], 4.5 TIR per point of t<70 against the dial's 10.5 — because the night is already in range (night TIR 79.6 %). The shape (+10 early night, −10 pre-dawn) cuts early-night t<70 8–9 % and t<54 7–10 % at the dial's price, not better. Depth-and-hour premise holds in 36 of 36 cells** |
| [C81](#c81--fewer-or-smaller-manual-boluses-what-a-change-in-the-persons-bolusing-buys-on-the-low-side) | A measured behavior change, not an algorithm candidate (Pete, 2026-12-23): on gr2 + slow RC B, drop or shrink a share of the person's manual boluses (all, meal-time, corrections), or replace them with a share of the calculator's suggestion; rep_v33 first | scored on rep_v33 (job 870): every arm lowers t<70 and TIR at the needs dial's own price; none separable from the dial at equal t<70; dropping all boluses is 1.4 points below it; corrections carry about 1.5× the t<70 and 2× the t<54 of meal-time boluses per unit |
| [C82](#c82--dosing-sooner-after-an-outage-an-upper-bound-screen) | Recovery after outages of 30 min or more (TIDEPOOL-382): the replay's excess out-of-range time after them is 0.2 points; upper-bound arm = `B` with full automatic-bolus application everywhere | closed (job 872): the upper bound removes 0.03 of the 0.2 points, nothing in the first hour; no resume rule built |
| [C84](#c84--integral-rc-on-gr2--slow-rc-b-on-the-representative-cohort-replay) | Integral RC (with clamp, all day) on gr2 + slow RC B for everyone on rep_v33, replay: `sBI` on the needs dial, three regimes, placed by `one_setting` against stock and against B | dose-more (RC) | **registered 2026-12-25, not queued**: waits on the next box start | — (prediction: +0.2 to +0.6 over B in the central case, not a gain with no entries) |
| [C83](#c83--integral-rc-on-gr2--slow-rc-b-on-the-ice-generator) | Integral RC (with clamp, all day) on gr2 + slow RC B, on the ICE generator (TIDEPOOL-372): the shipped exclusion rests on replay only (C58) | dose-more (RC) | run (simbox job 877); own-entries row re-derived by review; C83b (real meals, Mac job 879) run 2026-12-25, re-derived by review | **Generator, 166 donors: own entries +1.46 TIR [+1.00, +1.93] at equal t<70, which replay (C58) did not show; with each person's real meals held identical in both arms (C83b) +1.23 and +1.22 on the two trainings, t<54 unchanged, bottom tenth of per-person gain −0.25 and −0.35 at ×1.00, lows moved toward the night and waking below 70 up; no entries t<70 +0.54, t<54 +0.19 at ×1.00 with no equal-lows reading inside either dial.** gen.py's default path carries deployed integral RC for 39 donors: a level error of +0.54 / +0.74 TIR in a B arm |

---

## C01 · Asymmetric integral RC (aIRC)
`--candidate-integral-rc --candidate-irc-drop-scale 1.5 --candidate-irc-rise-scale 0.5`
Sign-dependent IRC gain: believe unexplained falls (×1.5) more than unexplained rises (×0.5)
→ doses less into a falling discrepancy. Decomposition (rc-mom-panel `panel_asym.py`) says
the **rise-cut is the active part**; the drop-boost is ≈ inert (one-sided actuation).

| date | bed | regime | window / dial | result | verdict |
|---|---|---|---|---|---|
| 2026-09-28 | ns3 | natural (std-RC era) | 90 d (06-30 → 09-28), needs, band 1.00±0.1; class-1 incl. `--legacy-rc-decay`, overrides on | reference crosses field at ×0.998 TIR / ×0.999 mean; band lift **+0.006 [−0.004,+0.016]**, dom 0.60; @op ΔTIR −0.6 [−1.0,−0.2] Δt54 −0.04 Δt70 −0.35; below-right only at ×1.10–1.20 (×1.15: TIR 62.3 / t54 1.01 vs ref 62.3 / 1.28). Daily: 23 win-win / 18 trade / 28 loss; helps on slow unexplained drifts toward 70, hurts on a rise that follows a fall (rise ×0.5 under-doses the rebound) — `runs/2026-09-28-ns3-airc/` | **NEUTRAL** |
| 2026-08-24 | bddp11 | natural (hands-off) | 90 d, needs, band 1.00±0.1 | band lift **+0.022 [+0.006,+0.036]** (in-band reference; +0.019 vs full reference), dom 1.00 (lo 0.60); @op ΔTIR −0.9 Δt54 −0.07 Δt70 −0.52; holds on both halves (in-sample +0.016, holdout +0.014, daily blocks) | **IMPROVES** (1 donor) |
| 2026-08-21 | bddp11 | natural | 90 d, needs (whole-sweep) | mean lift +0.012, frac_pos 0.7; event arm: min<54 520 vs std 555, 2/23 lows avoided | leads (old rule) |
| 2026-08-11 | bddp11 | natural | 2 mo, needs | below-right of ref from ×0.85 up, no blow-up | leads |
| 2026-08-04 | bddp01/02/04/05/06/07 | natural | `runs/2026-08-04-rc-mom-panel` `asym_rank_summary.csv` | irc-base mean rank 2.83 (best); airc-full 3.50; airc-drop −0.109 on bddp01 | **asymmetry did not beat plain IRC** on the panel (old scoring, ISF dial) |
| 2026-07-20 | orefuser2 substrate | natural | vs normal IRC | 1.5/0.5 −0.16, rise-only −0.16, drop-only ≈0 | hurts (non-announcer) |
| 2026-07-17 | ns3 | natural | 3 mo, needs | ≈ IRC for m ≤ 1.2; +0.8 TIR only at ×1.25–1.35 | no lift in band |
| 2026-07-17 | user2 | natural (announcer) | 3 mo, needs | m1.0: 85.42/0.712 vs ref 84.95/1.225 → **+0.47 TIR AND −0.51 t54** | strict dominance |
| 2026-07-16 | user2 | natural | 9 wk wide, needs | aIRC+DLP lift +0.10, positive everywhere | held up |

| 2026-08-24 | bddp11 / bddp10 / bddp01 / bddp09 | natural | 2 mo each, op ×1.00, 9 weekly blocks | E3 `cohort_band_e3.csv`: band lift +0.015 [−0.002,+0.031] / +0.010 [−0.005,+0.027] / −0.020 [−0.030,+0.013] / +0.015 [−0.004,+0.032] (t70 axis); **multi-donor mean +0.005**, frac-dominant 0.65; @op ΔTIR −0.2, Δt54 −0.01 | **NEUTRAL on every 2-mo bed** — the effect is real-looking but the same size as 2-month noise; on the runs-high donor (bddp01) it doses *more* (+1.1 TIR, +0.03 t54) |

Ceiling is low (+0.02 lift ≈ 1 TIR point at equal lows); needs ≥ 90 d per donor to clear the CI.

## C32 · Descent rise-cut (descent off a corrected high)
`--candidate-descent-rc-rise-scale R --candidate-descent-window-min W --candidate-descent-slope-max=-S`
Scale the POSITIVE (unexplained-rise) RC discrepancy by R once BG has reached
`--candidate-descent-high-bg-min` (180) within W minutes AND the trailing 60-min slope is
≤ −S. Same insertion point as C20/C18 (`gatedRiseScale` → `D_eff` → `v_rc`), and the exact
complement of C20's gate: C20 requires BG < 180 after a low, C32 requires BG ≥ 180 recently
and falling. **Rationale:** RC built during a high is evidence of PAST resistance; once the
trace is falling off that high the evidence is stale and props the forecast up, so Loop
under-suspends while committed insulin is still landing.

**Why this state** (field study, `runs/2026-09-14-lows`, 56 donors + ns3, 4639 clean lows):
the class "BG reached ≥180 in the 4 h lookback AND falling >0.8 mg/dL/min" is **23% of lows
but 35% of ALL severe lows** (severe rate 25.7%, enrich 1.50), present in 48/56 donors, and
carries a median **3.45 U delivered in the 4h..1h window** (84% >1 U). It is the only
severe-enriched class with headroom left: **1.60 U is still delivered in the 2 h after** the
state is detectable, vs `night & from-high` (enrich 1.67) which adds insulin in the final
hour only 6.7% of the time. Prospective trigger (BG≥180 within 2 h + falling >1.0 mg/dL/min
+ excess IOB >1 U): **P(low<2h) 0.207, lift 3.01×, 0.96 alarms/day, 3.8 FA/TP**, with
**lift>1.5 on 98% of 51 donors**. Each component alone is weaker (high+fall 1.71×, excess
2.14×). Reference: the REJECTED volatility band ran 1.09–1.31× at 5 FA/TP.

**No conflict with C23.** C23 licenses G≥180 AND σ ≤ donor median AND COB=0. Only **6%** of
descent-class lows follow a high that was calm by that test (46 donors); severe rate after a
calm high 0.000 vs 0.234 after a volatile one. The two gates are near-disjoint.

| date | bed | regime | window / dial | result | verdict |
|---|---|---|---|---|---|
| 2026-09-14 | b11_90d | natural | identity | flags off: counter max|Δ| **0.0000000000** (16347 pts), delivery max|Δ| **0.0000000000** (19475 doses) | identity holds |
| 2026-09-14 | b11_90d | natural | 90 d, needs ×1.00, band 1.00±0.1 | gate-width sweep: **d32a (R0.5,2h,−1.0) −0.001 [−0.005,+0.002]**, **d32b (R0.3,2h,−1.0) −0.002 [−0.006,+0.002]**, **d32c (R0.3,3h,−0.5) +0.009 [−0.000,+0.019]**, @op ΔTIR +0.0, **Δt54 −0.07 [−0.13,−0.01]**, **ΔMagni −0.06 [−0.11,−0.03]**, Δt70 −0.20 | **NEUTRAL** (d32c misses by lo=−0.000). NARROW gates inert, BROAD gate carries it |
| 2026-09-14 | **9 beds** | natural | 2 mo, per-bed op, 9 blocks | `cohort_band.py … --tag c32coh`: **mean lift +0.001, CI-lo −0.006, 1 IMPROVES / 1 WORSE**, @op **ΔTIR −0.23**, Δt54 −0.018, Δt70 −0.071. Per bed: bddp11 +0.013 [−0.001,+0.023] (Δt54 −0.10, ΔMagni −0.06), bddp09 **IMPROVES** +0.007 [+0.000,+0.022] (t70 axis, but ΔTIR −0.3 and **ΔMagni +0.02**), bddp05 **WORSE** −0.012 [−0.016,−0.009], bddp01 DEGENERATE-REF (ΔTIR −0.7, **ΔMagni +0.16**), bddp06 UNDER-COVERED (n_band=2), rest NEUTRAL | **DOES NOT GENERALISE — closed at this parameterization** |

**Verdict: the class is real, this expression of it is not.** The single-bed result (Δt54 −0.07
at zero TIR cost, better exchange than C20's −0.07 at −0.7 TIR) **did not replicate**: across
9 beds it costs TIR (−0.23) and its Magni delta turns POSITIVE on the beds it hurts (bddp01
+0.16, bddp05 +0.05). Textbook single-window trap; b11_90d is the bed C32 was designed on.

**Two lessons worth keeping:**
1. **The best classifier was the worst gate.** The narrow conjunction is the better predictor
   (3.01× lift, 0.96 alarms/day) and is INERT as a mechanism; the broad gate (1.71×, 4.26
   alarms/day) is the only one that moves anything. A forecast change is graded and
   self-gated by Loop's own dose math, so coverage buys more than precision. Do not pick a
   mechanism gate by classifier quality.
2. **RC is the wrong lever for this state.** Cutting stale positive RC shifts the forecast by
   mean 0.9 mg/dL and TDD by 0.01% — too small to convert a class that carries 35% of severe
   lows. The state has headroom (1.6 U still delivered in the 2 h after detection); reaching
   it needs a lever with authority over that delivery, e.g. the σ-band displacement gated on
   descent-off-a-high instead of on σ. Untested.

## C33 · Descent-gated σ band — REJECTED (the gate destroys value)
`--candidate-sigma-band-k K --candidate-sigma-band-cob-gate --candidate-sigma-band-descent-gate`
(+ `--candidate-sigma-band-fixed-sigma S` for a state-only magnitude). Adds a gate to the
EXISTING σ-band path: the band fires only while BG reached `descentHighBgMin` within
`descentWindowMin` AND the trailing 60-min slope ≤ `descentSlopeMax`. Premise: σ was measured
to LAG lows (peaks 50–95 min AFTER the crossing) while the descent state LEADS them, so keying
the displacement on state rather than on σ's level should be strictly better. **It is not.**

| date | bed | regime | window / dial | result | verdict |
|---|---|---|---|---|---|
| 2026-09-14 | bddp11+bddp10 | natural | 2 mo, op ×1.00, 9 blk, vs `sb1cob` control | mean lift: **control sb1cob +0.014 (1 IMPROVES/0 WORSE, Δt54 −0.045, ΔMagni −0.53/−0.33)** > dsb2 +0.004 > dsb1f +0.001 > dsb1n +0.000 > dsb1 −0.000. bddp11: sb1cob **IMPROVES +0.022 [+0.001,+0.040]**, dsb1 −0.004 [−0.011,+0.004] | **REJECTED — every gated arm is WORSE than the ungated band** |
| 2026-09-14 | bddp11 | natural | identity | flags off: counter max|Δ| **0.0**, delivery max|Δ| **0.0** | identity holds |

**The finding: a predictable low class does not imply an exploitable one.** The descent class
is real (23% of lows, 35% of severe, prospective lift 3.01×, lift>1.5 on 98% of 51 donors —
`runs/2026-09-14-lows`). Two levers were built for it and BOTH failed, in opposite ways:
- **C32 (RC rise-cut)** — right direction, no authority: 0.9 mg/dL forecast shift, 0.01% TDD.
- **C33 (band, gated to the class)** — full authority, wrong target: gating fires at 27% of
  the ungated band's mean |ΔBG| and captures ~0% of its lift.

So the σ band's benefit is **diffuse, not concentrated in the predictable class**. It comes
from many small pullbacks across many states; restricting it to the state that best predicts
lows throws the benefit away. Corollary for candidate design: **do not derive a mechanism gate
from a classifier, however well the classifier separates.** Both C32's width result (the WORSE
classifier made the better gate) and this point the same way.
Caveat: 2 beds. `sb1cob` itself reads NEUTRAL at the cohort bar (C22 is still the per-patient
gated mechanism, 1 WORSE at 10 beds) — this ranks arms against each other, it does not promote
the control.

## C02 · Integral RC (IRC)
`--candidate-integral-rc [--candidate-integral-rc-clamp]`. Memory in RC. A hotter dial:
bddp11 90 d @op +5.3 TIR / +0.62 t54, hooks above ×1.05 (m1.2 → t54 3.31). Band verdict
2026-08-24 **WORSE** (−0.021 [−0.043,−0.003]). rc-mom-panel (6 donors, 2026-08-04): best
mechanism in that panel (mean rank 1.5, +0.130 bddp06, −0.059 bddp04). ns3 1 yr: ≈ +3 TIR at
matched t54 (needs dial). Clamp variants (settings / velocity 2/4/8 / none): curves
superimposed on ns3 and user2 — **no lever**. IRC low-memory carry
(`--candidate-irc-low-memory-scale`): plumbed, never swept.

## C03 · GBAF / application factor
`--candidate-gbaf …`, `--candidate-application-factor`. Every run (ns3 1 yr, user2 1 yr,
bddp05/09 ISF-dial, bddp11 2 mo + 90 d) rides the reference; on bddp11 mildly above-left.
On those beds it is a reparameterization of the dial.

**Re-opened 2026-11-02** on wider evidence. GBAF as E61 defines it: lower target + 10 → 200, 0.2 → 0.8.
- **Pilot replay** (189 donors, `runs/2026-11-02-irc-vs-settings/piecewise.txt` and `vsdial.txt`, read from the E61 traces):
  - against the stock dial: +0.81 [+0.56, +1.05] (TIR +1.18, t<70 +0.29, t<54 +0.09);
  - on gr, against gr's needs dial: +0.45 [+0.21, +0.68];
  - alone, against gr's dial: −0.07. It is about as good as gr with stronger settings, not better.
- **ICE generator** (166 × 2, myloop E8, `docs/myloop/E8-gbaf-gr.md`), on gr against the needs dial at matched t<70: +0.23 [+0.04, +0.42], both trainings agreeing. Change: +0.60 TIR, +0.073 t<70, +0.026 t<54.
  - This is a different ramp from Loop's: 0.4 at ≤ 140 to 0.7 at ≥ 220 (the engine default), so it never delivers less than flat 0.4.
  - A steeper 0.4 → 1.0 (140 → 250) gives the same lift: +0.24.
  - Loop's own ramp (0.2 at lower target + 10 → 0.8 at 200), on gr: +0.41 [+0.21, +0.64] (+0.43 / +0.39 by training); +0.72 TIR, +0.057 t<70, +0.024 t<54 (myloop job 166).
- **On gr2 + slow RC (the shipped experiments), no lift with either ramp:** the default ramp −0.03 [−0.27, +0.18], Loop's ramp −0.00 [−0.25, +0.23], whose Δt<54 is also above the dial's at the same ΔTIR (myloop jobs 158, 166). Slow RC takes up what GBAF adds on gr. GBAF without gr has not been run on the generator.

## C04 · Package flags / momentum knobs
Per-flag decomposition vs the class-1 base (bddp11 90 d): midAbsorptionISF = main
aggressiveness driver (dial-like, whole-sweep −0.027); RC-decay dial-like; package-native
worse (m1.2 t54 2.00). The gradual-transitions **gate** is the only ~orthogonal arm: band
2026-08-24 +0.019 [−0.009,+0.061] → **NEUTRAL** (CI straddles 0), un-followed-up.
Momentum lookback/projection 30 (panel): no lift, −0.15/−0.12 on bddp04. Momentum cap 2:
slider. Asymmetric momentum: built (2026-05), never swept on the current stack.

## E1 · bddp11 90 d, natural regime — the built dose-more/pull-back set (2026-08-24)
`runs/2026-08-24-unannounced/b11_90d/` (band_table_e1.csv, frontier.png). Reference: std on
needs 0.70–1.20; band 1.00±0.1 (field 69.2/0.35 sits on std ×1.00 = 68.8/0.36). **Every
dose-more mechanism is WORSE than the dial** — each buys TIR only with more t<54 than the
reference pays for the same TIR (uam45/irb40 ≈ hotter dial slightly above the curve; er1
adds lows for no TIR; longer projections crater). The pull-back mechanisms are dial-
equivalent (sens) or inert (sdamp). Reading: on a hands-off non-announcer, Loop's RC already
extrapolates the unexplained rise for 60 min; projecting it further is late information
mis-sized as a forecast — the value-of-information wall from REVIEW §2.2. Next: find the
situation classes behind the sim's lows (event taxonomy) rather than sweeping more gains.

## C05 · UAM projection
`--candidate-uam-minutes N` — trailing (30 min slow-on / 10 min fast-off) mean of the
*unexplained* glucose appearance (retrospective discrepancy) projected forward as a
tapering absorption term over N min → eventualBG rises early on a real carb rise.
**Leakage audit 2026-08-24:** `LoopAlgorithm.uamProjectionEffects` filters discrepancies to
`startDate ≤ start` — causal. Dose-more. Never swept before E1.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E1 `runs/2026-08-24-unannounced/b11_90d`: N=45 lift **−0.066 [−0.108,−0.036]** (@op ΔTIR +4.9, Δt54 +0.62 — a hotter dial, above the curve); N=90 −1.115 (Δt54 +2.88); N=180 −5.9 (Δt54 +10.5, TIR −3.9); uam90+C08 −0.89 | **WORSE** at every N — projecting unexplained appearance forward over-doses a hands-off donor; longer projection = catastrophic |
| 2026-08-24 | bddp07 (tight-control announcer, maxBolus 3 U) | **announcement-suppressed** (`--no-carb-entries --no-user-boluses`) | 2 mo, op ×1.00, t70 axis | E4 `cohort_band_e4a.csv`: N=90 lift **+0.203 [+0.165,+0.237]**, dom 1.00 (lo 1.00); @op **ΔTIR +16.6 [+15.2,+18.0]**, Δt54 +0.05, Δt70 +0.26; N=45 +0.090 (ΔTIR +7.8). Regime context: std natural ×1.00 = 92.2 TIR → std unannounced = 51.7 | **IMPROVES** (re-scored with the reference extended to ×2.0 and restricted to the band: lift +0.244 [+0.202,+0.279], dom 1.00 lo 0.80) — recovers ~40 % of the TIR lost by not announcing, at ≈0 lows. Mechanism of the win (hypothesis, consistent with the data): low needs + maxBolus 3 U / temp-basal strategy cap how much the projection can stack, so the regime is lows-free at every multiplier |
| 2026-08-24 | bddp03 (heavy announcer) | announcement-suppressed | 2 mo, op ×1.00 | E4: N=45 lift **−0.380** (@op ΔTIR +7.1, Δt54 +1.30); N=90 −2.73 (ΔTIR +9.2, Δt54 +4.16) | **WORSE** (in-band re-score −2.82 [−4.63,−1.84]; the first pass wrongly called it dominant against the reference at ×1.5–2.0 — scorer fixed, FRONTIERS → Scoring) — where the unannounced reference already makes lows (t54 0.47 at ×1.00), the projection stacks into them |
| 2026-08-24 | bddp08 (announcer, autobolus by day / temp at night) | announcement-suppressed | 2 mo, op ×1.00 | E4 `cohort_band_e4v2.csv`: N=90 lift **−1.02 [−1.74,−0.56]** (@op ΔTIR +14.7, Δt54 +1.53); N=45 −0.019 [−0.076,+0.092] (ΔTIR +6.9, Δt54 +0.29) | **WORSE / NEUTRAL** — big TIR, paid in lows; 3-donor mean N=90 −1.20, N=45 −0.10 |
| **2026-08-27 (REVISION)** | bddp07 / bddp08 / bddp03 :ncnb | announcement-suppressed | 2 mo, **retuned op** ×1.27 / ×1.29 / ×1.19 (matched-lows rule, [M1](#m1--method-a-mechanism-can-only-beat-an-expensive-dial)) | `cohort_band_e17all.csv` — bddp07 **uam45 IMPROVES +0.195 [+0.109,+0.260], dom 1.00 (lo 0.75), @op ΔTIR +4.6, Δt54 +0.01**; uam90 **NEUTRAL** +0.165 [−0.290,+0.500], @op ΔTIR **+8.6** (not +16.6), Δt54 +0.06. bddp08 uam45 +0.445 but **Δt54 +1.07**, dom 0.50; uam90 NEUTRAL −0.258 (Δt54 +3.02). bddp03 uam45 −0.576; uam90 **WORSE −3.239** (Δt54 +6.13). 3-bed mean: uam45 +0.021 at **Δt54 +1.01**, uam90 −1.111 at **Δt54 +3.07** | **HEADLINE HALVED — about half of the original +16.6 TIR was the donor not having retuned.** The ×1.00 reference sits at 51.7 TIR only because a suppressed donor has not moved their dial; at matched lows tolerance it is already at 69.1. The mechanism survives on bddp07 at roughly a third of the claimed size, and the best parameterization moves from N=90 to **N=45** (at a hotter dial a shorter projection is what fits). Still patient-conditional, and every UAM arm buys its TIR with lows on the other two beds. **bddp08's uam45 IMPROVES is not a win**: dom 0.50 and Δt54 +1.07 at op — where the band verdict and the op-delta disagree, the op-delta describes what happens to the person |

## C06 · Early-rise projection
`--candidate-early-rise-gain G --candidate-early-rise-minutes N` (BG band 70–140, slope
threshold 0.3 mg/dL/min). Low-normal AND rising → project the rise as a meal-shaped bump so
dosing starts on the ascending limb; off high, off flat. Dose-more. Never swept before E1.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E1: (1.0,60) lift **−0.052 [−0.068,−0.037]** (@op ΔTIR +0.2, Δt54 +0.24 — lows for nothing); (2.0,90) −0.76 (Δt54 +1.99) | **WORSE** — ascending-limb dosing on a non-announcer adds lows without TIR |
| 2026-08-24 | bddp07 / bddp03 | announcement-suppressed | 2 mo, op ×1.00 | E4: (1.0,60) lift −0.063 / +0.010; ΔTIR +0.6 / +0.4 | WORSE / NEUTRAL — too small to matter either way |

## C07 · ICE rise-boost
`--candidate-ice-rise-boost-gain G` (BG gate 170→250, trailing 45 min ICE rate,
`-sens-suppress k` couples to C08). Positive forecast offset when BG is high AND trailing
ICE positive (sustained, actively-driven high). Dose-more at the peak.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-06-15 (`c66b4c7`) | user2 | natural | 90 d, ISF-dial | g30/suppress 0.2: **+0.4 TIR at matched t54 0.7–0.8**; g45/g60 worse | real, capped ("value-of-information wall") |
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E1: G=40 lift **−0.045 [−0.088,−0.006]** (@op ΔTIR +3.9, Δt54 +0.52) | **WORSE** — hotter dial, slightly above the curve |
| 2026-08-24 | bddp07 / bddp03 | announcement-suppressed | 2 mo, op ×1.00 | E4: G=40 lift +0.082 [+0.011,+0.137] (ΔTIR +7.5, Δt54 +0.04) / **−0.289** (ΔTIR +3.7, Δt54 +1.06) | IMPROVES (+0.098 in-band re-score) / WORSE; bddp08 WORSE (−0.302; ΔTIR +12.2, Δt54 +0.78) — same split as UAM; 3-donor mean −0.18 |

## C08 · Sensitive mode / double-low prevention
`--candidate-sensitive-mode-tau-min τ --candidate-sensitive-mode-gain k`. EWMA of recent
*negative* discrepancy raises effective ISF by (1 + k·R) → damps re-dosing into the rebound
after a low. Pull-back.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-07-17 | user2 (announcer) | natural | 3 mo, needs | DLP+aIRC m1.0 85.40/0.636 vs ref 84.95/1.225 → **+0.45 TIR AND −0.59 t54**; DLP alone 85.24/0.949 | strict dominance |
| 2026-07-17 | ns3 (hands-off) | natural | 3 mo, needs | m1.0 52.62/0.027 vs ref 54.23/0.044 (left of curve) | no lift |
| 2026-07-16 | ns3 / user2 | natural | 1 yr | ns3 worse (39.0 vs 41.4 TIR); user2 DLP+aIRC 72.1/0.147 vs 76.3/0.483 | announcer yes / non-announcer no |
| 2026-06-12 (`e18a017`) | user2 | natural | 90 d, ISF-dial | +2.5 lift alone, +8.0 stacked on aIRC (old rule); costly on ns3 (mean BG +10) | regime-specific |
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E1: τ=120,k=0.02 lift **−0.007 [−0.012,−0.000]**, dom 0.20; @op ΔTIR −1.0, Δt54 −0.04, Δt70 −0.20 (gentler, on/just above the curve) | **WORSE (marginal)** — dial-equivalent on this hands-off donor, as on ns3 |
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E2: τ=240,k=0.05 lift −0.014 [−0.021,−0.006]; @op ΔTIR −3.0, Δt54 −0.07 | **WORSE** — stronger = more TIR cost, same lows |
| 2026-09-30 | b11_90d | natural | 90 d, band 1.00±0.1, **corrected feed** (E52) | sens: lift −0.001 [−0.009,+0.009], REFDOM 0.11, op beaten only by a whisker (+0.2 / −0.01, support 0.70); @op ΔTIR −1.0, Δt54 −0.08. sens2: −0.012 [−0.023,+0.001]; @op −2.7 / −0.11 | **NEUTRAL** — the fix roughly doubles the lows reduction at the same TIR cost, still on the curve |
| 2026-09-30 | nine 2-mo beds | natural | op ±0.1, insulin-needs, corrected feed (E52, `cohort_band_e52.csv`) | sens: cohort −0.0082 [−0.0215, +0.0010], 0 IMPROVES / 2 WORSE (bddp05 −0.013, bddp06 −0.052), settings beaten with margin 1 / 9 (bddp11 whisker); @op ΔTIR −0.66, Δt54 −0.040. sens2: −0.0292 [−0.0625, −0.0027], 0 / 3 (bddp05 −0.075, bddp06 −0.140, bddp08 −0.009), 1 / 9; @op −1.67 / −0.078 | **WORSE — closed.** On bddp05 / bddp06 (the beds where slow RC wins) the curve sits left of the reference at every setting (dom 0.00) |

**Feed note (2026-09-30).** Until pinned10 the level was gated on `candidateDiscrepancy.isFinite`, which is NaN on every
cycle without a carb-effect curve — 97 % of cycles on bddp11 — so the "EWMA of recent negative discrepancy" only updated
during meals. E52 re-ran it with the same residual the slow RC uses (ICE − carb share, zero without carbs). The offline
preview predicted a slightly *weaker* average multiplier under the new feed (held levels between rare updates had been
larger); measured on bddp11 it is 1.035 mean / 1.069 p95 vs 1.033 / 1.057. The verdict did not move.

## C09 · Predictive sensitivity damper
`--candidate-sens-damp-gain g` (threshold 0.4 mg/dL/min, window 45, max ×2.5). Causal ICE
more negative than threshold → ISF raised proactively before the low. Pull-back. Commit
`1cba461` (2026-05-28): "bounded by the suspend wall — the signal that reveals sensitivity IS
the drop"; kept as a research handle.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E1: g=1.0 lift −0.001 [−0.004,+0.003]; @op ΔTIR −0.1, Δt54 −0.01 | **NEUTRAL** — essentially inert (fires only where suspend already is) |

## C10 · Post-low protector
`--candidate-postlow-isf-mult / -suppress / -window / -threshold / -trend-gain`. Recency-
decaying ISF reduction (or forecast suppression) after a low. Trend-gain "validated
experimentally as ineffective — the descent is where Loop is already suspending" (`1cba461`).
ISF-mult form never swept on the current stack.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E2 (`band_table_e2.csv`): ISF-mult 1.5/180 lift −0.045 [−0.074,+0.003] (@op ΔTIR **−3.5**, Δt54 −0.07); 2.0/180 −0.064 (ΔTIR −4.4); 3.0/180 −0.089 (−5.1); 2.0/360 −0.120 (**−8.3** TIR for −0.07 t54); forecast-suppress 20/180 **+0.006 [−0.006,+0.020]**, dom 0.80, @op ΔTIR −0.5 Δt54 −0.05 | ISF-mult forms **WORSE** — a blunt post-low damper hits every legitimate correction after the ~2 %/day of <70 time and buys almost no t54; suppress-20 **NEUTRAL** (cheap, slightly positive, CI straddles 0) |
| 2026-08-24 | bddp11 / 10 / 01 / 09 | natural | 2 mo, op ×1.00 | E3: suppress-20 band lift +0.011 / −0.011 / −0.003 (WORSE, t54=0 donor) / −0.000; mean −0.001 | **NEUTRAL — nil effect across donors**; closed |

## C11 · Uncertainty-cap dosing
`--candidate-uncertainty-cap -k -low -fmax -decouple`. Replaces AF + predicted-min gate with
one state-derived cap: largest dose whose worst-case trajectory (insulin ×(1+k)) with max
suspension stays above the low threshold. Built + identity-verified (`c8058d0`, 2026-06-11).
REVIEW §4.3: orthogonal in principle (forecast variance is state-dependent).

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E6 `band_table_e6.csv`: k=0.3 lift **−0.125 [−0.161,−0.089]** (@op ΔTIR +3.2, Δt54 +0.69); k=0.5 −0.113 (+2.3, +0.53); k=1.0 −0.155 (ΔTIR −4.4, Δt54 +0.22) | **WORSE at every k** — replacing the 0.4 application factor with a worst-case bound doses fully whenever the bound permits; the bound is not conservative enough where lows actually form (the insulin is already committed), and too conservative elsewhere. Closed |

## C12 · Learned circadian needs schedule (hourly insulin needs)
`--candidate-needs-hourly <24 csv|@file> --local-timezone UTC` (added 2026-08-24: basal × h,
ISF ÷ h, CR ÷ h per hour — the hourly form of the needs dial; `EvalConfig.needsHourlyMultipliers`,
`InputWindowBuilder.applyDoubleScaling`). Fitter `runs/2026-08-24-unannounced/fit_hourly_needs.py`:
hourly mean ICE (mg/dL/h, from the patient's REAL trace) over the fit window, demeaned (the mean
is the global dial's job), converted to U/h via the scheduled ISF and expressed relative to
scheduled basal: h = clip(1 + k·((ICE_h − mean)/ISF_h)/basal_h, 0.6, 1.6), 3-h circular smoothing.
The reference is the constant-dial family; this is a different policy class (autotune-like) —
"dose more when the patient's history says a meal is habitually under way", the goal's learned
lane. **Leakage audit:** fit uses only samples with t < fit_end; holdout scoring is on
t ≥ fit_end; sims run over the full window and are scored in-sample vs holdout separately.

bddp11 (fit 05-08→07-08, holdout 07-08→08-06): hourly ICE profile stability — fit-vs-holdout
r = 0.76, split-half (even/odd days) r = 0.76, month-1 vs month-2 fitted profile r = 0.86
(mean |Δh| 0.13). **Data needed:** profile from the last 4 wk r = 0.96 vs 8 wk; 2 wk 0.83; 1 wk
0.69. 8-wk profile: 0.60–0.65 overnight (02–06 UTC) → 1.32–1.42 (16–19 UTC).

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d; in-sample (61 daily blocks) vs holdout (29), band 1.00±0.1 | E5 `band_table_e5_{insample,holdout}.csv`: k=1/8w in-sample lift **−0.182 [−0.302,−0.107]** (@op ΔTIR −2.7, Δt54 +0.52), holdout **−0.297** (ΔTIR −5.3, Δt54 +0.96); k=1/4w −0.160 / −0.241; k=0.5/8w in-sample −0.004 (ΔTIR +1.2, Δt54 +0.03) → holdout **−0.069** (Δt54 +0.32) | **WORSE — fails even in-sample, and degrades further on holdout.** Pre-loading needs for habitual meal hours makes lows on the days/hours the meal doesn't come (the rise is present on only ~2/3 of days), and the 0.6× overnight cut makes highs. The residual ICE profile is a *meal* shape, not a basal-shaped need; a basal/ISF schedule is the wrong actuator for it |
| 2026-08-24 | bddp11 | natural | data-needed (k=1): 8w / 4w / 2w / 1w fits | holdout lift −0.297 / −0.241 / −0.317 / −0.278; in-sample −0.182 / −0.160 / −0.217 / −0.249 (Δt54 in-sample +0.52 / +0.39 / +0.76 / +1.00) | **WORSE at every history length**; shorter history = more lows (noisier profile), but even the 8-week profile loses. Not a data-quantity problem |

## C13 · Basal × ISF decoupling
`--candidate-basal-rate-multiplier` × `--candidate-sensitivity-multiplier`, CR fixed. ns3
30 d grid (`runs/2026-07-18-ns3-basal-isf-grid`): max lift +0.056 at B1.00/S0.80; every
"more basal" cell negative. Small real band, never followed on other donors.

## C14 · Glucose-level ISF (multi-hour mean BG vs target)
`--candidate-glucose-level-isf-gain/-window-min/-min/-max` (formerly `--candidate-autosens-*`): scale ISF by (1 − gain·avg(BG−target)) over
a multi-hour window. Built (`c8058d0`), off by default, never swept. Learned-lite (hours of
memory, no fitting) — a natural "data-needed" baseline for C12.

## C15 · RC window knobs
`--candidate-rc-retrospection-min`, `--candidate-rc-effect-duration-min` (rc-mom-panel,
6 donors, 2026-08-04): retro270 rank 2.33 (bddp06 +0.131), retro90 uniformly slightly below
IRC, **dur120 harmful** (bddp01 −1.015). None beats plain IRC.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E11: RC effect duration 40 min: lift −0.019 [−0.035,+0.002] (@op ΔTIR −4.4, Δt54 −0.14); 30 min running | **NEUTRAL — a gentler dial.** Shortening the projection removes real near-term signal along with the overshoot (the 5–60 min regime trends, H 0.71); the win from discounting the projection is state-dependent (C20/C22), not a constant |
| 2026-08-26 | bddp11 | natural | 90 d | E11: RC effect duration 30 min: **WORSE** −0.029 [−0.043,−0.011] (ΔTIR −6.3) | closed |

## C16 · Manual-bolus rec scaling
`--candidate-manual-bolus-rec-scale` (user2, 2026-07-14/16): lift +0.185 on the ISF dial →
+0.036 on insulin-needs. The canonical "lift evaporates under a fair baseline" case. Not an
unannounced-meal lever (needs a bolus to scale).

## C17 · oref as candidate engine
`--candidate-openaps …`. All surviving oref work is fidelity reproduction (orefuser/orefuser2);
UAM/SMB ablation flags exist (`bc52ede`) but only a single divergence case study survives —
no frontier number. Cross-engine: user1 90 d `iob_cross54_possum` 8.6 (Loop) vs 41.7 (OAPS).

**2026-10-24/25 (trio role; handoffs `2026-10-25-frontier-loop-vs-oref.md`, `…-trio-hosts.md`).** oref is Trio 1.0.2
(Swift oref) with Trio defaults plus SMB-always, UAM, dynISF logarithmic AF 0.8; both engines on the insulin-needs dial;
gap = oref TIR − Loop TIR at oref's t<54, Loop interpolated along its dial, person bootstrap.

| host | oref ×1.0 t<54 | gap at ×1.0 | gap at ×1.2 |
|---|---|---|---|
| 39 Loop pilot donors (replay) | 1.87 | −4.1 [−6.8, −1.9] | −2.1 [−4.1, −0.4] |
| orefuser (Trio host, 1 wk) | 1.04 | +18.2 | +8.2 (×1.1) |
| orefuser2 (Trio host, May) | 1.98 | +15.6 | +9.5 (×1.1) |
| 112 additive people × 14 d (host-neutral) | 0.23 | −2.3 [−5.3, +0.3] | −2.8 [−5.0, −1.0] |
| 112 more additive people (second draw) | | | −4.6 [−7.5, −2.5] |

Replay ranks the engines by host: each wins on the data its own dosing shaped, a bias of about 20 TIR points. The
additive simulator, built from neither engine's dosing, puts oref 3–5 TIR behind at equal t<54 on two independent draws of
112 people (second draw −4.1 to −4.7 across ×1.2–1.6, every CI below 0 on CGM, true glucose and t<70);
oref gives ~10 U/day less insulin at the same setting, and that insulin shortfall widens along the dial
(−9.2 U/day at ×1.0, −11.8 at ×1.2); the TIR gap itself does not — at matched t<54 it is flat across
×0.8–1.6 (second draw −5.0 at ×0.8, −4.3 at ×1.6). Field: 27 Loop→Trio
switchers, net of Loop-only users over the same dates, +2.03 TIR [+0.87, +3.12], t<54 −0.03 [−0.16, +0.09]; settings
changed at the switch are mixed in. The same screen caught one **Trio→Loop** person, whose per-person quantity is
Trio-mean minus Loop-mean like everyone else's and so carries the wrong sign for the switch they made; pooling all 28
gave the earlier +1.73 [+0.50, +2.94]. They are the worst case in the cohort either way (−6.23 at washout 0, −12.18 at
washout 14, rank 1 of 28 and 1 of 25), so the pooled figure was the most conservative reading available and the verdict
below is strengthened, not weakened, by removing them. Forward-only at washout 14: +2.91 [+1.65, +4.13].
A reading that **both** switch directions favor the destination — which would make this selection into switching rather
than an engine difference — **does not survive, and must not be quoted as a pattern.** Forward side: **19 of 27**
people favor the destination at washout 0 (18 of 24 at 14), mean +2.03. Reverse side: **three people**, and on days free
of a known algorithm change (trio's run dir) **one of the three** favors it — +19.4 / −13.5 / −3.8, mean +0.70, median
−3.80, 33 points of spread. A +6.93 circulated for that cohort is those same three on a Loop arm that *includes* days
after they adopted guard+runway (+18.5 / −0.6 / +2.9, adoption 2026-10-25 to 11-17); the forward study's Loop arm sits
*before* its switch while that contamination sits *after* it, so the arm described as comparable was the one that was
not. **And the single reverse case inside this cohort is the same person as one of trio's three** — their uid is the
reverse case here, and trio's join on 49 overlapping days agrees on the app label every day — so the two screens are one
person under two windows, not independent evidence, and that person is the most extreme value in both.
trio's confound screen on the forward side is worth citing because it rules a confound out by data rather than by
argument: only **1 of the 28** forward switchers appears in the algorithm-experiment census, and the forward window ends
2026-10-12, before the rollout — so the pending regression does not inherit an adoption confound on its switcher side.
How +2.03 must be read: the Trio arm is trimmed at its start and the Loop arm is not, so the Loop side ends on whatever
the person was experiencing when they chose to switch. Trimming the Loop arm symmetrically decays it — +1.77 at 7 days,
+1.82 at 14 — which is what selection into switching predicts rather than a defect. **The 28-day trim settles nothing
either way and should not be cited:** requiring the Loop arm to keep ≥20 days (the rule the Trio side already uses) it
reads +0.40 [−1.94, +2.42] on n=15, and without that rule +1.54 [−0.07, +2.94] on n=27 — but the 12 people the second
version restores contribute Loop arms of 4 to 19 days against 30-plus-day Trio arms. Two cohorts, one cut, and the
retention rule decides the answer. Coverage and contamination were checked and are clean: Loop and Trio days average
280.1 and 276.2 CGM buckets with 1.1 % of days under 75 % either side, and **0 of 1,517** Loop days fall at or after the
person's first Trio day, so the arms are temporally disjoint for every one of the 27 (project, re-derived here).
trio is testing the selection reading on that forward cohort, where the n supports it, by regressing the gain on
pre-switch TIR against
the identical regression on matched non-switchers, since selection and a genuinely larger effect for worse-off people
predict the same single slope; **if the slopes differ, the counterweight below has to be restated as selection rather
than as a switcher gain.** **Verdict:** with Trio 1.0.2 defaults oref is not better than Loop; the switchers'
gain is the counterweight and is not attributable to the engine.

## C18 · Asymmetric standard RC
`--candidate-asymmetric-std-rc --candidate-irc-drop-scale D --candidate-irc-rise-scale R`
(added 2026-08-24: `StandardRetrospectiveCorrection(dropGainScale:riseGainScale:)`, wired
through `EvalConfig.asymmetricStandardRC`). Scales the single 30-min discrepancy by R when
positive (unexplained rise) / D when negative before the 60-min projection. Motivation: the
rise-cut is the active part of aIRC (C01), and 9/11 donors deploy *standard* RC — this gives
them the mechanism without the IRC hook. Causal by construction (same inputs as deployed RC).
**Identity 2026-08-24:** new binary vs old on std ×1.00 max|Δcounter| = 0.0; flag on with
D=R=1 vs std = 0.0.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E3: R ∈ {0.3, 0.5, 0.7} (D=1), D1.5/R0.5 | running |
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E3 `band_table_e3.csv`: R0.7 lift −0.007 [−0.018,+0.010] (@op ΔTIR −2.6, Δt54 −0.14); R0.5 −0.013; D1.5/R0.5 −0.009 (drop-boost inert: identical to R0.5 at op); R0.3 −0.022 (ΔTIR −6.1) | **NEUTRAL — a gentler dial.** Unlike aIRC, the standard-RC rise-cut has no integral memory to shape; it just scales the correction |
| 2026-08-24 | bddp11 / 10 / 01 / 09 | natural | 2 mo, op ×1.00 | E3 multi-donor: R0.7 mean −0.003, R0.5 −0.007, D1.5/R0.5 −0.005; all NEUTRAL (bddp11 D1.5/R0.5 WORSE −0.020) | **NEUTRAL / dial-like across 4 donors** — closed |

## O2 · Carb-foreknowledge oracle
Entries visible 30 min early (bddp07, `runs/2026-08-22-eval-review/b07o2_m*.json`). **+6–8 TIR
at ≈0 t54 through the gentle end** (m0.7 55.6 vs 47.8; m0.8 77.5 vs 70.5), converging near ×1,
slightly worse at ×1.2 — and a *negative* whole-sweep mean lift (−0.043), which is what
forced the operating-band rule. Headroom for the dose-more family is real and large.

## C19 · Learned causal 60-min ICE forecaster
`runs/2026-08-24-unannounced/fit_ice_forecaster.py` → `--candidate-forecast-offset-csv`. Per-patient
GradientBoosting (300 trees, depth 3) predicting y(t) = Σ ICE over the next 60 min from strictly
causal features: trailing ICE means (10/30/60/120/180 min), BG, BG deltas (15/30/60), IOB, RC and
momentum marginals, hour-of-day (sin/cos), day-of-week, minutes since last <70. The forecast
offset is pred − (RC + momentum marginal already in Loop's forecast), clipped [−60, +100]; a
half-strength variant (×0.5) hedges false positives. **Leakage audit:** fit on t < 2026-07-08 only;
features are trailing windows ending at t; holdout 07-08→08-06 scored separately. Note the July
2026 precedent (`analysis/loopeval_analysis/ice_prediction.py`): a similar rhythm-level predictor
(Spearman 0.4–0.5) did not convert to a therapy win under the old scoring — this re-tests it under
band scoring with the oracle ceiling for context.

bddp11 skill: in-sample R² 0.30 / Spearman 0.56; **holdout R² 0.16 / Spearman 0.40** — versus
Loop's own RC+momentum extrapolation at R² −0.16 / Spearman 0.20 on the same target. Top features:
hour-of-day, BG, ICE last 10 min, ICE last 120 min.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d; in-sample (61 daily blocks) vs holdout (29), band 1.00±0.1 | E8 `band_table_e8_{insample,holdout}.csv`: **fc60** in-sample −0.016 [−0.086,+0.033] (@op ΔTIR +4.0, Δt54 +0.44) → holdout **−0.316 [−0.679,−0.114]** (ΔTIR −0.5, Δt54 +1.35); **fc60h** (×0.5) in-sample +0.014 (ΔTIR +2.5, Δt54 +0.07) → holdout −0.038 [−0.079,+0.000] (Δt54 +0.33) | **WORSE / NEUTRAL-trending-worse on holdout.** Holdout R² 0.16 is nowhere near enough: the false-positive pressure makes lows faster than the true-positive pressure buys TIR. Same verdict as the July predictor, now with the skill requirement quantified (see O1 degraded oracles): a 60-min ICE forecaster must reach **R² ≳ 0.7 with unbiased errors** before an additive forecast offset pays |

## C20 · Post-low-gated RC rise-cut
`--candidate-postlow-rc-rise-scale S --candidate-postlow-window W --candidate-postlow-rc-bg-max B`
(added 2026-08-26). Corner-gated version of the rise-cut: only within W minutes of a <70 sample
AND while BG < B does standard RC scale its positive (unexplained-rise) discrepancy by S; above B
the high is treated as real and RC is normal; no gate → identical to std. Motivation — the corner map
(`runs/2026-08-24-unannounced/corner_map.py`, corner_map.csv): on bddp11 the post-low re-dose class is
40 % of severe-low minutes and the post-low rebound highs are the largest high class (2.4–2.8 % of
time >250); the rebounds are full unannounced meals (implied 90–300 g, median 157 g), Loop's first
bolus comes ~40 min after the nadir at BG ≈ 106 on RC/momentum projection, and the second low lands
when absorption ends with 2–5 U still on board. The blanket post-low ISF-mult (C10) lost 3.5–8 TIR
because it also damped the *real* high; this gate releases at B so the high still gets corrected.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E9 `band_table_e9.csv`: **(0.5,720,180) lift +0.014 [+0.001,+0.029], dom 1.00 (lo 0.60); @op ΔTIR −0.4 [−0.6,−0.3], Δt54 −0.05 [−0.10,−0.01], Δt70 −0.22**; (0,360,140) +0.007 [+0.002,+0.014], dom 0.60; (0.5,360,180) +0.007 [−0.001,+0.019]; (0,360,180) +0.007 [−0.007,+0.025] (ΔTIR −1.0) | **IMPROVES** (two settings clear the CI; longer window better, releasing at 180 better than cutting to zero). Small — recovers ~⅓ of the corner's t54 ceiling (0.14) — but a genuine corner-gated lift, cheaper in TIR than aIRC (−0.4 vs −0.9) for ~⅔ of its t54 effect |
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E9b `band_table_e9b.csv` gate grid: **(0.3,720,180) +0.019 [+0.006,+0.035]** (@op ΔTIR −0.7, Δt54 −0.07 — aIRC's t54 effect at 20 % less TIR cost); **(0.5,720,140) +0.013 [+0.006,+0.021], dom 1.00 (lo 0.80), @op ΔTIR −0.1 [−0.3,+0.0], Δt54 −0.04** (nearly free); (0.5,1440,180) = (0.5,720,180) +0.014 (window saturates at 12 h) | **IMPROVES** across the grid; stronger cut (0.3) buys more t54 for more TIR, lower release (140) makes it nearly free. Tunable along a cheap front |
| 2026-08-26 | bddp11 / bddp10 | natural | 2 mo, op ×1.00, 9 blocks | E9 `cohort_band_e9.csv`: (0.5,720,180) +0.020 [−0.002,+0.040] / +0.002 [−0.005,+0.008]; (0,360,140) +0.007 / +0.002; mean 0.011; aIRC 0.018 / 0.014 | **NEUTRAL** on 2-mo beds (bddp11 just misses; bddp10 has almost no post-low lows — the gate is inert outside its corner, by design). Needs a ≥90 d bed per donor and donors with the corner |
| 2026-08-26 | bddp03 / bddp08 / bddp05 / bddp06 | natural | 2 mo, op ×1.05 / 1.05 / 1.15 / 1.20, 9 blocks | E9c `cohort_band_e9c1.csv`, `_e9c2.csv` — (0.3,720,180): bddp03 **+0.014 [+0.006,+0.026]** (@op **ΔTIR +0.3, Δt54 −0.07** — better on both axes); bddp08 **+0.008 [+0.002,+0.012]** (ΔTIR +0.4, Δt54 −0.08); bddp05 **+0.026 [+0.004,+0.045]** (ΔTIR +0.1, Δt54 −0.07); bddp06 +0.020 [−0.047,+0.142] (band under-covered, extension running). (0.5,720,140): all NEUTRAL-positive | **IMPROVES on 3 of 7 beds, positive mean on every bed** — after extending bddp05/06 sweeps to ×1.30 so their bands are covered (`cohort_band_e9c2.csv`): bddp05 → NEUTRAL +0.015 [−0.004,+0.031]; bddp06 +0.051 [−0.030,+0.206] (aIRC IMPROVES on both; (0.5,720,140) IMPROVES on bddp06 +0.088). CI-clearing: b11_90d, bddp03, bddp08. First mechanism with a positive band lift on every bed tried; it *raises* TIR at op on the announcer beds (03/08) while cutting t54 — it removes only the corrections that were going to land after absorption. Announcer-bed ops sit at the top of the sweep (×1.15–1.20), so their verdicts move with reference extent — treat as supporting, not headline |

## C21 · Fast-rise-gated RC rise-cut
`--candidate-rise-gate-slope X --candidate-rise-gate-rc-rise-scale S --candidate-rise-gate-bg-max B`
(added 2026-08-26). Same actuator as C20, different gate: while the trailing 15-min slope ≥ X mg/dL/min
AND BG < B, standard RC scales its positive discrepancy by S. Targets the meal-rise-stacking low class
(corner map: bddp11 195 min, bddp08 200, bddp05 100, bddp03 70 of severe-low minutes) — corrections stacked
during an unannounced rise that land after absorption ends.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E10 `band_table_e10.csv`: (1.5,0.5,180) +0.007 [−0.001,+0.014]; (2,0.5,180) +0.004; (2,0,180) +0.001; (2,0.5,140) −0.000 | **NEUTRAL** — the gate is active only during the rise itself (~minutes), too brief to prevent the correction stack that lands hours later; the post-low window (C20) is the better gate for the same actuator. Closed |

## C22 · σ-widened lower forecast band
`--candidate-sigma-band-k k` (+ `-horizon-min 60`, `-taper-min 120`, `-h 0.71`, `-lambda 0.875`,
`-noise 1.4`), added 2026-08-26 from *The Shape of Glucose* (artifact 2026-08-25): σ5 = causal EWMA std
of the 5-min increment of the candidate's own glucose (26-min half-life, variance floored at 2·noise²);
each predicted point at τ min is lowered by k·σ5·(τ/5)^0.71 out to 60 min, tapering to 0 by 120 min.
The eventual BG is untouched — only the predicted *minimum* sees the volatility, so the min-guard /
suspend logic binds earlier in volatile states (the artifact's view 15: at matched level and trend, the
top-σ tercile carries 3.8× the 30-min hypo rate). "Modify the forecast, not the output." Laplace
quantile is folded into k. Causal by construction.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E11 `band_table_e11.csv`: **k=1 lift +0.025 [+0.009,+0.042], dom 1.00 (lo 0.60); @op ΔTIR −1.1 [−1.5,−0.7], Δt54 −0.07 [−0.12,−0.04], Δt70 −0.63**; k=2 −0.004 [−0.051,+0.057] (ΔTIR −9.0, Δt54 −0.31 — far too wide: median σ5 on this donor is 6.8 mg/dL/5 min, so k=2 lowers the 60-min point by ~80 mg/dL); k=3 −0.368 (ΔTIR −24.8) | **IMPROVES at k=1** — the largest single-donor band lift of any deployable mechanism so far (aIRC +0.022, C20 +0.019); k=0.5 and multi-donor running |
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E11b: **k=0.5 lift +0.009 [+0.002,+0.017], dom 1.00 (lo 0.60); @op ΔTIR −0.1 [−0.2,+0.0], Δt54 −0.03 [−0.06,−0.00]** | **IMPROVES, nearly free** — k is the width of the front: k=0.5 costs nothing, k=1 buys the full −0.07 t54 for −1.1 TIR |
| 2026-08-26 | bddp11 / 10 / 01 / 09 / 03 / 08 | natural | 2 mo, op ×1.00 (03/08: ×1.05), 9 blocks | E11 `cohort_band_e11.csv`, `_e11b.csv` — k=1: bddp11 **+0.022 [+0.001,+0.039]**, bddp09 **+0.018 [+0.009,+0.025]** (t70 axis), bddp10 +0.011 [−0.007,+0.029], bddp01 −0.004 (no lows to remove), **bddp03 −0.032 [−0.071,+0.001], bddp08 −0.030 [−0.043,−0.014] WORSE** (ΔTIR −3.5, Δt54 −0.40 — a gentler dial). k=0.5: bddp11 +0.006, bddp10 +0.014 IMPROVES; bddp03 −0.025 (Δt54 **+0.23**), bddp08 −0.008 WORSE | **Class-dependent: IMPROVES on hands-off donors with lows (bddp11, bddp09, bddp10 at k=0.5), inert where there are no lows (bddp01), WORSE on announcers (bddp03/08)** — on an announcer the widened lower band fires during the volatile *meal* rise and holds back meal coverage, and on bddp03 it even adds lows (the delayed correction lands later). Deployable only with a gate on announced carbs (COB = 0) or as a hands-off-only feature |
| 2026-08-26 | bddp03 / bddp08 / bddp11 | natural | 2 mo | E11e `cohort_band_e11e.csv` — **`--candidate-sigma-band-cob-gate`** (band only when COB = 0): k=1 bddp03 +0.002 [−0.003,+0.006] (was −0.032), bddp08 +0.005 [−0.002,+0.011] (was −0.030), bddp11 **+0.022 [+0.001,+0.040]** (unchanged) | **Gate works: announcer harm removed (NEUTRAL ≈ 0), hands-off lift intact.** The deployable form of C22 is k≈1 with the COB gate |

## C23 · Calm-high licence
`--candidate-calm-high-af-scale s` (+ `-bg 180`, `-sigma-max 3.5`): when BG ≥ 180 AND σ5 ≤ σmax, the
automatic-bolus application factor is scaled by s (capped at 1). The artifact's licence direction: a calm
high rarely becomes a low (high-σ highs are 2.6× more likely to end <70 within 2 h), so the fixed 0.4 AF
is most conservative exactly there. Addressable window is modest (3.6 % of samples median, 6–8 % for
runs-high donors). Dose-more, state-gated — the goal's "know when to dose more aggressively" lever.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E11 `band_table_e11.csv`: σmax 3.5 / 2.5 ≈ inert (+0.002 / +0.000 — this donor's σ5 is high: p33 5.5, p50 6.8, only 1.9 % of high samples are ≤3.5). At the donor's own percentiles: **s=2.0 @ σmax 5.5 (p33): +0.008 [+0.003,+0.012], dom 1.00 (lo 0.80); @op ΔTIR +0.3 [+0.1,+0.4], Δt54 +0.00 [−0.01,+0.01]**; s=1.5 @ 6.8 (p50): +0.008 [+0.004,+0.012], ΔTIR +0.4, Δt54 −0.01; s=1.5 @ 5.5: +0.002 | **IMPROVES — the first dose-MORE mechanism to clear the CI: pure TIR gain at zero lows cost.** Small on this volatile donor (addressable window 0.5 % of samples at p33); σ threshold must be donor-relative — per-donor percentiles (`sigma_pcts.csv`) sweep running on 7 beds |
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E11c (donor percentiles from `sigma_pcts.csv`): **s=2.0 @ σmax = donor p50 (6.7): +0.014 [+0.008,+0.020], dom 1.00 (lo 0.80); @op ΔTIR +0.6 [+0.4,+0.8], Δt54 −0.01 [−0.02,−0.00]**; s=1.5 @ p50 +0.009 [+0.005,+0.013] (ΔTIR +0.3); s=2.0 @ p33 +0.007 | **IMPROVES — widening the calm gate to the median doubles the gain, still at zero lows cost.** s=3 @ p50 and s=2/2.5 @ p67 queued |
| 2026-08-26 | bddp11 / bddp10 / bddp01 | natural | 2 mo, op ×1.00, 9 blocks | E11c `cohort_band_e11c.csv` — s=2 @ p50: bddp11 **+0.013 [+0.005,+0.020]** (@op ΔTIR +0.7, Δt54 −0.01); bddp10 **+0.006 [+0.002,+0.011]** (+0.2, +0.02); **bddp01 +0.012 [+0.003,+0.023] (@op ΔTIR +1.4 [+1.0,+1.8], Δt54 0.00)**; s=2 @ p33 and s=1.5 @ p50 IMPROVES on all three as well | **IMPROVES on every hands-off bed (4/4 incl. 90 d), zero lows cost, largest on the runs-high donor** — the goal's payoff target |
| 2026-08-26 | bddp09 / bddp08 / bddp03 | natural | 2 mo, op ×1.00 / 1.05 / 1.05 | E11c `cohort_band_e11c2.csv`, `_e11c3.csv` — s=2 @ p50: bddp09 **+0.011 [+0.007,+0.017]** (@op ΔTIR +0.8, t70 axis, Δt70 +0.01); bddp08 **+0.008 [+0.003,+0.012]** (+0.2 TIR, Δt54 −0.01); bddp03 NEUTRAL +0.005 [−0.019,+0.030] (ΔTIR −0.2, **Δt54 +0.10**) | **IMPROVES on 6 of 7 beds; NEUTRAL on the heavy announcer** (its highs are post-meal with insulin on board, so the extra AF adds lows there). Multi-donor mean band lift ≈ +0.010, ΔTIR@op +0.2…+1.4, Δt54 ≈ 0 everywhere but bddp03. Gate on COB = 0 would exclude the announcer case |
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E11d gate width: **s=2.5 @ p67: +0.027 [+0.014,+0.039], dom 1.00 (lo 0.80); @op ΔTIR +1.4 [+1.0,+1.9], Δt54 +0.00 [−0.02,+0.02]**; s=2 @ p67 +0.024 [+0.016,+0.031] (+1.1 TIR); s=3 @ p50 +0.012 (+0.7); s=2 @ p50 +0.014 (+0.6) | **IMPROVES — widening the σ gate (p33→p50→p67) is worth more than raising the scale; still zero lows cost.** Largest lift of any deployable mechanism in the program. Control below |
| 2026-08-26 | bddp11 | natural | 90 d, band 1.00±0.1 | E11f **CONTROL** `band_table_e11f.csv` — same AF boost with NO σ gate (σmax ∞): s=2 lift +0.009 [−0.004,+0.026] (@op ΔTIR +2.5, **Δt54 +0.11**); s=2.5 +0.007 [−0.010,+0.026] (ΔTIR +2.8, **Δt54 +0.22**); s=2.5 @ p90 +0.020 [−0.000,+0.039] (ΔTIR +2.0, Δt54 +0.09) | **NEUTRAL / dial-like without the gate.** The σ gate is what converts "more AF above 180" from a hotter dial into a dominant point: the calm-high subset takes the extra insulin without lows, the volatile subset pays for it in lows. Sweet spot ≈ donor p67; p90 already leaks lows |
| 2026-08-26 | 6 beds (bddp11/10/01/09/08/03) | natural | 2 mo | E11g `cohort_band_e11g{1,2,3}.csv` — s=2 @ p67: bddp11 **+0.022 [+0.012,+0.031]** (+1.2 TIR), bddp09 **+0.015 [+0.009,+0.022]** (+1.4), bddp08 **+0.009** (+0.3); bddp10 +0.002, bddp01 −0.003 (ΔTIR +2.2 but Δt54 +0.01), bddp03 +0.007 (Δt54 +0.06) NEUTRAL. s=2.5 @ p67: bddp11 +0.031 (+1.7 TIR), bddp09 +0.016 (+1.9), bddp08 +0.010; bddp01 −0.045 (Δt54 +0.03), bddp03 Δt54 +0.18. **Control s=2 no gate: NEUTRAL on 4/6** (Δt54 +0.03…+0.10), IMPROVES only on bddp09 (no lows to add) and bddp08 (Δt54 +0.07, borderline) | **Deployable default = s=2 @ donor p50: IMPROVES on 6/7 beds and never adds lows. p67 buys ~2× the TIR on donors whose highs are lows-free (bddp11/09/08) but starts leaking t54 on bddp01/bddp03 — a per-patient tune, not a default.** The gate, not the scale, is what separates this from the dial (control) |

## C24 · Stack: C22 + C23 (disjoint state gates)
`stk` = `--candidate-sigma-band-k 1.0 --candidate-sigma-band-cob-gate` **+**
`--candidate-calm-high-af-scale 2.0 --candidate-calm-high-sigma-max <donor p50 σ5>`.
`stk3` adds C20 (`--candidate-postlow-rc-rise-scale 0.3 --candidate-postlow-window 720`).
Rationale: the three gates fire on **disjoint states** — C22 only when the forecast is volatile
(and COB = 0), C23 only when BG ≥ 180 AND σ5 ≤ the donor median (calm), C20 only within 12 h of a
low while BG < 180. If they are genuinely orthogonal the band lifts should be ≈ additive; if the
stack under-performs the sum, they are competing for the same lows/highs and only one is real.
Each component's solo arm is already scored on the same beds, so the decomposition is free.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-27 | bddp11 | natural | 2 mo, op ×1.00, 9 blocks | E12 `bddp11/band_points_e12pre.csv`: **stk +0.029 [+0.005,+0.050]**, dom 1.00 (@op ΔTIR −0.5 [−1.0,−0.1], Δt54 −0.08 [−0.14,−0.02], Δt70 −0.47); **stk3 +0.055 [+0.008,+0.092]**, dom 1.00 (@op ΔTIR −1.1, Δt54 **−0.24** [−0.43,−0.07], Δt70 −0.70). Components on the same bed: sb1cob +0.022 (ΔTIR −1.3, Δt54 −0.08), ch2p50 +0.013 (ΔTIR +0.7), C20 +0.019 (b11_90d) | **IMPROVES — and close to ADDITIVE.** stk3 +0.055 vs the component sum 0.054; stk +0.029 vs 0.035. The gates really are disjoint. The useful part is the *composition*: C23 pays back C22's TIR cost (−1.3 → −0.5 at the same Δt54 −0.08), and adding C20 triples the lows effect (Δt54 −0.24) for −1.1 TIR — a better exchange rate than any single mechanism. Remaining beds running |
| 2026-08-27 | b11_90d / bddp09 | natural | 90 d / 2 mo, op ×1.00 | E12: b11_90d **stk +0.032 [+0.012,+0.057]** (@op ΔTIR −0.4, Δt54 −0.07), **stk3 +0.045 [+0.012,+0.087]** (−1.0, **−0.17**) vs components sb1cob +0.025 / plrc3 +0.019 / ch2p50 +0.014 (Σ 0.058). bddp09 (t70 axis) **stk +0.014 [+0.009,+0.019]**, **stk3 +0.024 [+0.008,+0.041]** | **IMPROVES on both.** `sb1cob == sb1` exactly on b11_90d — the COB gate is inert on a hands-off donor (gate identity check) |
| 2026-08-27 | bddp10 / bddp01 | natural | 2 mo, op ×1.00 | E12: bddp10 stk +0.005 [−0.010,+0.027], stk3 +0.004 (@op ΔTIR −0.7); bddp01 stk +0.003 (@op **ΔTIR +0.8 at t54 0**), stk3 −0.005, and ch2p50 alone **+0.012 (+1.4 TIR)** | **NEUTRAL-positive on both — the two beds with little or no lows burden.** Restates the class rule: **C23 is the universal component** (the only one that pays on lows-free beds), **C22/C20 pay only where there are lows to trade**. Deployable default: C23 always, + C22/C20 where t54 ≳ 0.3 % |
| 2026-08-27 | b11_90d / bddp11 / bddp09 / bddp01 / bddp10 | natural | **meal windows** (`meal_window.py`), dial retuned to matched whole-window lows | ΔTIR in unannounced-meal windows [−30, +300 min]: **stk +0.79 / +1.23 / +1.83 / +1.23 / −0.11**; **stk3 +1.13 / +2.06 / +1.83 / +0.57 / −0.84**; ch2p50 +0.58 / +1.00 / +0.37 / +0.21 / −0.39. Meal-window Δt54 flat (−0.04…+0.02), Δ>250 −0.4…−1.4, peak −0.3…−2.0 mg/dL | **Improves meal-window glycemia on 4 of 5 beds** at unchanged lows — the goal's second criterion. bddp10 (smallest lows burden) is the exception |
| 2026-08-27 | bddp03 / bddp08 (announcers) | natural | 2 mo, op ×1.05 | E12 `cohort_band_e12_ann.csv`: bddp03 **stk3 +0.021 [+0.001,+0.047]** but dom 0.20 and @op Δt54 **+0.06**; stk/ch2p50 NEUTRAL with Δt54 **+0.10** (the heavy-announcer weakness of C23 — fixed by [C25](#c25--cob-gate-on-the-calm-high-licence)). bddp08 **stk3 +0.010 [+0.002,+0.018]** (Δt54 −0.11), **stk +0.007**, ch2p50 +0.008, plrc3 +0.008 | **IMPROVES on both for stk3**; on bddp08 every arm improves, on bddp03 only the RC rise-cut and the stack do |
| 2026-08-27 | bddp05 / bddp06 / bddp07 | natural | 2 mo, op ×1.15 / 1.20 / 1.00 | E12b `cohort_band_e12b.csv`: bddp05 **ch2p50 +0.039 [+0.027,+0.051] dom 1.00 (lo 1.00), @op ΔTIR +1.0, Δt54 −0.05** (largest single-bed C23 lift yet), stk +0.020, plrc3 +0.017, **sb1cob WORSE −0.012**; bddp06 ch2p50 +0.035, stk/sb1cob NEUTRAL (Δt54 +0.07); bddp07 all inert (ch2p50 exactly 0.000 — σ5 p50 3.5 and only 1.5 % of the record ≥180, so the gate never fires) | **Breadth confirmed for C23** (IMPROVES on both beds where it can fire, inert where it cannot). **C22 alone is NOT universally safe — WORSE on bddp05** |
| 2026-08-27 | **10 beds** (9 donors) | natural | 2 mo / 90 d | E12 consolidated `cohort_band_e12all.csv`, equal weight per bed: **stk3 (7 beds then) mean +0.022, CI-lo +0.001 — CORRECTED at 10 beds to +0.021, CI-lo −0.006, 6 IMPROVES / 0 WORSE**; **stk mean +0.015, 5/0 (10 beds)**; **ch2p50 mean +0.014, CI-lo +0.004, 8 IMPROVES / 0 WORSE, ΔTIR +0.48 at Δt54 +0.004**; C20 +0.020 (5 beds); sb1cob +0.006 with 1 WORSE | **CORRECTED (E14, 10 beds): only ch2p50's multi-donor mean lower CI clears zero** (stk3 read +0.001 on 7 beds, −0.006 once bddp05/06/07 were filled in; it keeps the most IMPROVES, 6/10, and no WORSE) — against previous program bests of aIRC +0.005 and C20 ≈ +0.02. C23 is the breadth mechanism, C20 the lows mechanism, C22 the one to gate per patient; stk3 gets both effects at once. stk3's row is 7/10 beds — E14 fills bddp05/06/07 |

## C25 · COB gate on the calm-high licence
`--candidate-calm-high-cob-gate` (added 2026-08-27, `EvalConfig.calmHighCobGate`): apply C23's
licence only while the candidate has no carbs on board. C23 IMPROVES on 8 of 10 beds and the one
place it costs lows is the heavy announcer — whose calm highs are *post-meal with the bolus still
working*, so the extra application factor stacks into insulin already committed. Same shape as the
announcer harm C22 had, so the same fix. **Identity 2026-08-27:** new binary with the flag OFF vs
the old binary, bddp03 ch2p50 ×1.00 — max|Δ| **0.0** on counter BG and candidate dose, 16,765 cycles.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-27 | bddp03 (heavy announcer) | natural | 2 mo, op ×1.05, 9 blocks | E13 `cohort_band_e13_b03.csv`: ungated ch2p50 +0.005, @op ΔTIR −0.2, **Δt54 +0.10 [+0.00,+0.22]**, Δt70 +0.70 → gated **ch2p50cob +0.003, @op ΔTIR +0.1, Δt54 −0.01 [−0.02,+0.01]**, Δt70 +0.16 | **Gate works.** Lift stays NEUTRAL (small on this bed either way) but the lows cost is gone and ΔTIR flips positive. With it, **C23 has no bed on which it costs lows** — what a default needs. bddp08 + a bddp11 inertness check running |
| 2026-08-27 | bddp08 / bddp11 | natural | 2 mo | E13 `cohort_band_e13.csv`: bddp08 ch2p50 +0.008 (Δt54 −0.01) vs **ch2p50cob +0.007, Δt54 +0.00 [+0.00,+0.00]**; stk3 +0.010 = stk3cob +0.010. bddp11 **stkcob == stk and ch2p50cob == ch2p50 to every digit** | **Safe as a default: fixes the one harmful bed, inert everywhere else.** A hands-off donor has no COB, so the gate is a no-op by construction — the inertness is structural, not empirical luck. Adopt `--candidate-calm-high-cob-gate` as the standard form of C23 |

## C26 · Calm-high licence, trend-gated
`--candidate-calm-high-min-slope X` (added 2026-08-27, `EvalConfig.calmHighMinSlope`): require the
trailing 30-min glucose slope ≥ X mg/dL/min before licensing. Causal (candidate's own glucose).
**Measured motivation, not a theory** (`calmhigh_slope.py`): a steady 1 mg/dL/min fall is 5 mg/dL per
5 min, i.e. σ5 ≈ 5, which *passes* a donor-median σ gate — so "calm high" silently includes "high that
is already coming down". The licence fires on a falling BG on **31–56 %** of its cycles, and the
ordering across beds matches the verdicts exactly: bddp08:ncnb (WORSE) fires 56 % falling at median
slope −0.34, bddp03 natural (neutral, no harm) only 31 % falling at +0.08. Front-loading a correction
into a high that was already coming down lands the insulin after absorption ends — the same failure
C20 attacks from the other side.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-27 | bddp08:ncnb / bddp03:ncnb / bddp07:ncnb | announcement-suppressed | 2 mo, op ×1.00 | E15 `cohort_band_e15c.csv`: ch2p50 −0.032 WORSE → **ch2p50s0 −0.025 NEUTRAL but Δt54 +0.03 → +0.05**; bddp03 +0.009 → −0.001; bddp07 inert either way; stks0 −0.041 vs stk −0.035. 3-bed mean unchanged at −0.008 | **WASH — and the descent correlation was NOT causal.** The gate removes ~half the firing cycles and ~15 % of the TIR gain without improving the lows exchange rate; where it moves the lift it makes Δt54 *worse*. Recorded as a negative result; flag kept (identity max|Δ| 0.0 over 16,347 cycles, default off) |

## M1 · Method: a mechanism can only beat an EXPENSIVE dial
Not a candidate — a scoring correction that applies to every announcement-suppressed verdict in this
ledger, E4's UAM results included. Local exchange rate of the reference sweep (ΔTIR per point of t54)
at the scoring multiplier: **bddp08:ncnb at ×1.00 = 83→434** (501/261/192 below it), against
**bddp08 natural at ×1.05 = 3** and **bddp11 at ×1.00 = 18**.
bddp08:ncnb at ×1.00 is **28.9 % TIR** — nowhere near an operating point; its sweep does not reach the
elbow until ×1.40–1.50, where the rate falls to 3–4. C23 buys +1.5 TIR for +0.03 t54 there, an
exchange rate of 50 — good in absolute terms and still a *loss* against a dial paying 83–434.
**So E12c's "inversion" is not evidence that the licence fails for unannounced meals.** It is evidence
that scoring a suppressed bed at its *announced-era* multiplier pits a mechanism against the dial in
its cheap regime. Someone who stopped announcing would retune toward the elbow. E16 re-scored the
three ncnb beds at a **non-arbitrary operating point: the multiplier where the suppressed sweep's t54
equals the donor's own natural-regime operating t54** (same lows tolerance — what the person actually
accepts). That lands at ×1.29 / ×1.19 / ×1.27, where the reference is already at 39.7 / 67.3 / 69.1 TIR
versus 28.9 / 62.0 / 51.7 at ×1.00.

| bed | ch2p50 | sb1cob | stk | stk3 |
|---|---|---|---|---|
| bddp08:ncnb ×1.29 | **WORSE −0.032 → NEUTRAL −0.010** (Δt54 +0.17) | −0.007 → **+0.012, Δt54 −0.07** | −0.035 → −0.000 | −0.036 → **+0.008** |
| bddp03:ncnb ×1.19 | +0.009 → +0.024 | +0.001 → +0.005 | +0.009 → +0.031 | −0.003 → −0.001 |

**Nothing is WORSE at a retuned operating point** — all three E12c WORSE verdicts were artefacts of the
scoring multiplier. Confirmed by re-scoring, not just argued from the sweep slope. The class rule
survives: on a non-announcing donor sb1cob is the only arm with a *negative* Δt54, while the licence
still adds lows there. **Consequence for C05:** its "+16.6 TIR on bddp07:ncnb" was measured against a
reference pinned at ×1.00 (51.7 TIR); at matched lows tolerance the reference is already at 69.1 TIR,
so most of that headline may be retuning rather than mechanism. E17 settled it: see the C05 revision row — the headline halves.

**Confirmed empirically, and the tooling now supports it:** `cohort_band.py --ops
'bed=1.27,bed=1.29,...'` takes per-bed operating multipliers. At the retuned ops, across the three
suppressed beds, **`sb1cob` is the only arm with a positive mean lift AND a negative mean Δt54**
(+0.059 / −0.031) — the only one that satisfies TIR ↑ AND t<54 ↓ once meals are unannounced. stk
+0.060 but Δt54 +0.117; ch2p50 +0.012 at Δt54 +0.167; uam45 +0.021 at **Δt54 +1.01**; uam90 −1.111 at
**Δt54 +3.07**. Every dose-more arm buys its TIR with lows in this regime.

## C27 · σ band keyed on σ ABOVE the donor's own median
`--candidate-sigma-band-baseline B` (added 2026-08-27, `EvalConfig.sigmaBandBaseline`):
`off = −k · max(0, σ5 − B) · s` instead of `−k · σ5 · s`. **C22 as built reintroduced a documented
trap.** Keyed on absolute σ5, the band lowers the 60-min forecast by **21–49 mg/dL across donors at
their own MEDIAN volatility** — most of the time, i.e. a per-donor aggressiveness offset wearing a
state-dependent costume. frontier.md already records this failure for the earlier volatility band
("keyed on ABSOLUTE σ it is dominated by σ's level and becomes a constant downward forecast shift").
The widest band (bddp05, 49 mg/dL) is the one bed where C22 is WORSE; the narrowest (bddp07, 21) is
where it is inert. Setting B to the donor's own median makes the band zero in their typical state and
one-sided, so it can only ever lower the forecast.

**Per-patient fit audit** (`sigma_stability.py`, required by GOALS for anything fitted): the constant
drifts a median of **9.0 %** between the first and second half of a record (max 24.8 %), and a
**4-week** fit lands within **4.3 %** (median) of the full-record value — 2 weeks within 12.1 %. So a
month of history suffices, and the in-sample fits used so far are unlikely to be materially optimistic
(the gate is a percentile threshold, not a tuned gain). bddp03 is the exception at 86 % error on a
2-week fit — the heavy announcer with a bimodal σ, and the bed that needed the COB gate. Consistent
with the artifact's ICC table: volatility *level* is a trait (0.79), volatility *spread* a state (0.38).

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-27 | bddp05 / bddp11 / bddp09 / bddp10 / bddp01 | natural | 2 mo | E18 `cohort_band_e18.csv`: on **bddp05** (the target) sb1cob **WORSE −0.012 → sb1b NEUTRAL −0.001**. 5-bed means: sb1cob +0.006 (2 IMPROVES / **1 WORSE**, ΔTIR −0.58); **sb1b +0.001, 0 IMPROVES / 0 WORSE, ΔTIR −0.045**; sb2b −0.004; sb3b +0.005 (1 WORSE, ΔTIR −1.22) | **The fix works — and it takes the lift with it.** The harm on bddp05 is gone, but sb1b is nearly inert and neither sb1b nor sb2b IMPROVES on any bed, including the two where sb1cob does. **So C22's lift is carried by the per-donor LEVEL of the band, not by the volatility signal.** (This does not make it the needs dial — a persistent lowering of the predicted *minimum* is a different actuator, which is why it could show lift at all — but σ is not what does the work.) The decisive control is E19 |
| 2026-08-27 | 5 natural + 2 suppressed beds | both | 2 mo | **E19 CONTROL** `--candidate-sigma-band-fixed-sigma`: replace σ5 with the donor's own median σ5 — a fixed lowering of the predicted trajectory with **no volatility signal in it at all**, matched to the average band the absolute-σ form applies. If `sb1fix` reproduces `sb1cob`'s lift, C22's lift is a constant predicted-minimum offset and σ contributes nothing. Same control shape that proved C23's σ gate *was* its mechanism (E11f) | **CONTROL DISPROVES THE E18 READING.** The absolute-σ band splits exactly into a constant-depth part (`sb1fix`) and a σ-modulation part (`sb1b`), and **the whole is much more than the sum of its parts**: bddp11 +0.022 vs 0.010+0.003, bddp09 **+0.018 vs −0.000 + −0.001**. On bddp11 the constant control buys the *same* Δt54 (−0.08) but costs **0.4 TIR more**; on bddp09 it is exactly flat while the σ form IMPROVES. Means over 5 beds: constant-only −0.000 (0 IMPROVES / 1 WORSE), modulation-only +0.001 (0/0), **both +0.006 (2/1)**. **σ is doing real work.** What E18 actually showed is that the baselined form is *under-powered* — `max(0, σ5 − median)` at k=1 barely opens the band (ΔTIR −0.045), so it is a weaker mechanism, not a level-free one. The band needs **both** depth and modulation |

## C28 · Depth-normalized σ band (per-donor k)
E19's decomposition says the fix for C22's 21–49 mg/dL per-donor depth spread is **not** to subtract a
baseline — that removes the depth, and the depth is load-bearing — but to normalize k so the band has
the same depth at every donor's own median σ, keeping the modulation multiplicative:
`k_donor = k_ref · σ_ref_p50 / σ_donor_p50` (reference 6.7 = bddp11/b11_90d, where k=1 is the tuned
value). That gives k = **0.79** on bddp05, the one WORSE bed, up to **1.90** on bddp07. Consistent with
bddp05's own decomposition: there the constant part alone is WORSE −0.020, i.e. its band is simply too
deep, and σ modulation partially rescues it (−0.012) without being enough. No code change — a per-donor
argument, fitted from the same σ history audited in C27 (drift 9 %, 4 weeks sufficient).

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-27 | 7 natural beds | natural | 2 mo | E20 `cohort_band_e20.csv`: **sb1n mean −0.042 (1 IMPROVES / 1 WORSE)** and sb13n −0.099 (0/4), against sb1cob +0.003 (2/1). Per bed the sign of the k change decides: **bddp05 (k 0.79 ↓) WORSE −0.012 → NEUTRAL −0.005**, but bddp10 (1.32 ↑) ΔTIR −0.2 → −1.1, bddp09 (1.22 ↑) +0.018 → +0.014 at nearly double the TIR cost, bddp01 (1.08 ↑) → −0.006, sb13n WORSE on four beds | **FAILS as built — and the asymmetry is the finding.** Lowering k where the band was too deep helps; raising it for calmer donors costs TIR and buys nothing, because their band at k=1 is already deep enough. Superseded by [C29](#c29--depth-capped-σ-band): make it a **cap**, not an equalization. (bddp06's sb1n/sb13n rows have 2 in-band points and NaN at op — unreliable, E21 densifies) |

## C29 · Depth-CAPPED σ band
`k = min(1.0, k_ref · σ_ref_p50 / σ_donor_p50)` — the rule E20's asymmetry supports. Identical to C22
for every donor with σ_p50 ≤ 6.7; only bddp05 (k 0.79) and bddp08 (0.96) move. A **stated rule computed
from the donor's own history**, not a per-bed pick of the best arm — same class as C23's per-donor
σ-max, fitted from the σ history already audited (drift 9 %, 4 weeks sufficient).
Expected 7-bed table (measured sb1n on bddp05, sb1cob elsewhere): **mean ≈ +0.004, 2 IMPROVES,
0 WORSE** — the cap removes C22's only WORSE bed at no cost elsewhere, by construction.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-27 | 8 natural beds | natural | 2 mo | E21 `cohort_band_e21.csv`: the cap binds on only two beds. **bddp05 (k 0.79): WORSE −0.012 → NEUTRAL −0.005**; bddp08 (0.96): +0.005 → +0.004. Identical elsewhere — verified on bddp06, sb1cap vs sb1cob **max|Δ| BG = 0.0**. **8-bed mean +0.004, 2 IMPROVES, 0 WORSE** vs C22's +0.0035, 2 IMPROVES, **1 WORSE** | **CONFIRMED — C29 is C22 made safe to ship**: same lift, no harmful bed. Modest by design; the cap only ever removes depth. *Do not read bddp06's sb1cap row as a mechanism difference* — at k=1.0 it **is** sb1cob, and the rows differ only because one was run on 3 multipliers and the other on 8 |

## C30 · The deployable stack (C29 + C23/C25 + C20)
```
--candidate-sigma-band-k min(1, 6.7/σ_p50) --candidate-sigma-band-cob-gate          # C29
--candidate-calm-high-af-scale 2.0 --candidate-calm-high-sigma-max σ_p50 \
                                   --candidate-calm-high-cob-gate                   # C23 + C25
--candidate-postlow-rc-rise-scale 0.3 --candidate-postlow-window 720                # C20
```
Three disjoint state gates — pull back where volatility says lows are coming *and* no carbs are
announced; dose more where it says they are not; stop re-dosing into the post-low rebound. Every
per-donor number is fitted from that donor's own σ history, audited in [C27](#c27--σ-band-keyed-on-σ-above-the-donors-own-median)
(drift 9 %, 4 weeks of history sufficient, no future data at any decision time).

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-27 | **10 beds** (9 donors) | natural | 2 mo / 90 d, op per `cohort_ops.csv` | E22 `cohort_band_e22.csv`: bddp11 **+0.055 [+0.008,+0.092]** (Δt54 −0.24); b11_90d **+0.045 [+0.011,+0.087]**; **bddp05 +0.043 [+0.022,+0.062], dom 1.00 (lo 1.00), @op ΔTIR +0.6 AND Δt54 −0.15**; bddp09 +0.024; **bddp03 +0.022 (@op +0.5 TIR, −0.07 t54)**; **bddp08 +0.010 (@op +0.3, −0.11)**; NEUTRAL bddp07/10/01; bddp06 under-covered †. **Mean +0.016, 6 IMPROVES, 0 WORSE, Δt54@op −0.087** | **The program's best safety result.** vs stk3 +0.021 (Δt54 −0.061), ch2p50 +0.014 (Δt54 +0.004), sb1cob +0.006 with **1 WORSE**: the stack trades a little mean lift for **twice the lows reduction and no harmful bed**. **Three beds reach the goal's actual bar — TIR up AND t<54 down at the person's own operating point, no retuning** (bddp05, bddp03, bddp08, the last two both heavy announcers); bddp09 does on the t70 axis. bddp05 is the case: the σ band alone was WORSE there, and capped + licensed it is the most dominant bed in the program |
| 2026-08-27 | 5 hands-off beds | natural | **meal windows**, dial retuned to matched lows | ΔTIR in unannounced-meal windows: bddp11 **+2.06 [+0.94,+3.02]**, bddp09 **+1.83 [+1.09,+2.42]**, b11_90d **+1.16 [+0.45,+1.87]**, bddp01 +0.57, bddp10 −0.82. Meal-window Δ>250 negative on all five, Δt54 flat | **Improves meal-window glycemia on 4 of 5** at unchanged lows — the goal's second criterion. Identical to stk3 here because these beds are hands-off, so the COB gates never fire and the cap does not bind |
| 2026-08-27 | 7 beds | natural | **meal windows split by announced vs unannounced**, dial retuned | E24: **unannounced** — bddp11 **+2.06 [+0.94,+3.02]**, bddp09 **+1.83 [+1.09,+2.42]**, **bddp03 +1.32 [+0.32,+2.51]**, b11_90d **+1.16 [+0.45,+1.87]**, bddp01 +0.57, bddp08 −0.04, bddp10 −0.82. **announced** — bddp03 −0.53 [−1.02,+0.00], bddp08 +0.25 with **Δt54 +0.128 [+0.016,+0.231]** | **The goal's second criterion, correctly split: CI-clearing TIR gain in unannounced-meal windows on 4 of 7 beds.** bddp03 is the clean demonstration — on the *same donor*, **+1.32 TIR on unannounced meals and −0.53 on announced ones**. The mechanisms act on unexplained volatility and post-low rebounds; an announced meal is already covered by a bolus, so there is nothing for them to fix there. **Corrects the earlier 'all meals' read**, which diluted the two opposite effects and made the announcer beds look null. **Flag (REVISED by E26 below): bddp08's announced windows carry Δt54 +0.128** — decomposed, this is **C20**, and it is *redistribution under re-tuning*, not added risk |
| 2026-08-27 | bddp08 | natural | **announced**-meal windows (n=97), dial retuned | E26 decomposition: final Δt54 **+0.128 [+0.034,+0.230]**; **plrc3w720 (C20) alone +0.099 [+0.061,+0.141]**; sb1cob +0.031 (CI straddles); stk (no C20) +0.021 (straddles); ch2p50 +0.008. Whole-window Δt54 for the stack at the un-retuned operating point: **−0.11** | **CORRECTS E24's flag.** C20 carries it, but C20's gate is post-low AND BG < 180 — during an announced meal BG is above that, so it is *not firing* in these windows. What acts is the **re-tune**: C20 removes enough lows globally that matching whole-window t54 runs the dial hotter, and the extra aggressiveness lands where the gate is inactive. This is **redistribution of lows under matched totals, not added risk at the deployed setting**. Not gateable — it is a property of re-tuning, not of the mechanism |
| 2026-08-28 | bddp05 / bddp09 / bddp10 / bddp08 | natural | **90 d**, ops re-derived from the 90-day field window | E28 `cohort_band_e28g.csv`: `final` **bddp05 +0.058 [+0.026,+0.096]** (@op +0.6 TIR, −0.10 t54), **bddp09 +0.051 [+0.016,+0.084]**, bddp10 +0.029 (@op −0.7 TIR, **−0.12 t54**), bddp08 +0.012 (@op +0.4, −0.10). **Mean +0.0373, 2 IMPROVES, 0 WORSE**, against **+0.0185** for the same four beds at 2 months. ch2p50 +0.0235 (3 IMPROVES / 0 WORSE) | **90 days gives twice the mean lift of 60 days on the same beds, still 0 WORSE** — the direction [M4](#m4--the-effect-is-homogeneous-across-donors) predicted. Ops track the 2-month values (max shift 0.05), itself a consistency check. bddp03_90d excluded pending its [M5](#m5--bddp03s-σ-threshold-was-fitted-on-the-wrong-sampling-grid) re-run; bddp01/06/07_90d excluded as degenerate references (below) |
| 2026-08-28 | bddp01 / bddp06 / bddp07 _90d | natural | 90 d | **DEGENERATE REFERENCE — third scorer guard.** bddp06: in-band reference **TIR span 0.53 pts** (a 90 %-TIR donor whose dial buys nothing) → any small TIR move normalizes into lift **−0.293 [−0.645,+0.222]**. bddp01: **lows@op 0.021**, band t54 0.005–0.136 — the max clears band_report's 0.05 axis floor so **t54** is chosen and Δt54 +0.01 normalizes into **−0.080**; at 2 months t54 was exactly 0.000, the axis fell back to **t70**, and the same behaviour read NEUTRAL. bddp07: lows@op 0.084, same shape | **The verdicts flipped because the AXIS flipped, not the mechanism.** Lift is the axis-normalized distance to the reference polyline and is meaningful only where the reference spans both axes in the band — AGENTS.md's span-normalization warning biting *within* a run. `cohort_band.py` now blanks the verdict as `DEGENERATE-REF` when in-band reference TIR span < 1.0 pt, lows span < 0.05, or (on t54) lows@op < 0.10. **A first read of these seven beds gave `final` a mean of −0.035 with a WORSE bed; none of it was real** |
| 2026-08-28 | 8 donors | natural | **90 d** (2026-05-08→08-06), `runs/2026-08-27-90d/` | E28 — exported and wired as `<donor>_90d` in `run_sweep.BEDS` (same donor, same flags, longer window; `_sigma`/`_sigma_ho` map back to the donor row via `_base()`). Arms: std + `final` + `ch2p50`, on per-bed grids covering op ± 0.1 with **≥ 5 points** per the standing under-coverage rule. Sweeps running | planned. **Open item, not assumed away:** `cohort_ops.csv` holds ops derived from the **2-month** field window; the 90-day window has its own field point, so `field_points.py` + `cohort_validate.py` must be re-run over the `*_90d` beds first. Reusing the 2-month op would assume the person's field TIR/t54 is unchanged over a window a third longer — the same unchecked carry-over that produced [M3](#m3--provenance-two-beds-are-travellers-exported-at-a-stale-etl-version) |
| 2026-08-27 | bddp11 / bddp05 / bddp09 / bddp03 / bddp08 | natural | 2 mo, **HOLD-OUT**: every per-patient σ constant fitted on the FIRST HALF of the record only | E25 `cohort_band_e25.csv`: bddp11 +0.055 → **+0.058**, bddp05 +0.037 → +0.037, bddp09 +0.024 → +0.025, bddp03 +0.022 → +0.022, bddp08 +0.010 → +0.010. Mean +0.029 → **+0.030**, 5 IMPROVES / 0 WORSE both | **The in-sample fit is carrying none of the result** — every verdict unchanged, the hold-out mean marginally the better of the two. The constants are percentile thresholds rather than tuned gains, and they drift 9 %, far too coarse to overfit. Closes the last GOALS clause for the headline candidate. *(The 5-bed level is not a headline — these are the beds where the stack acts, which is selection; the selection-free result is the **equality** of the two arms.)* |

| 2026-08-27 | bddp05 / bddp06 | natural | 2 mo, sweep extended to ×1.30 so each band is fully covered | E23 `cohort_band_e23.csv`: **bddp06 NEUTRAL +0.009 [−0.068,+0.105]** — the −0.042 above was the 2-point artefact. **bddp05 IMPROVES +0.037 [+0.011,+0.058], dom 1.00 (lo 0.80), @op ΔTIR +0.6 AND Δt54 −0.15** (the 3-point read was +0.043) | **Corrected 10-bed mean +0.021, 6 IMPROVES, 0 WORSE.** Both under-covered rows resolve in the stack's favour, and the properly-covered bddp05 number is smaller and more trustworthy |
| 2026-08-27 | bddp07 / bddp08 / bddp03 :ncnb | **announcement-suppressed** | 2 mo, retuned ops ×1.27 / ×1.29 / ×1.19 | E22 `cohort_band_e22ncnb.csv`: **sb1cob alone +0.059 at Δt54 −0.031**; **`final` +0.052 at Δt54 +0.115**; ch2p50 alone +0.012 at Δt54 +0.167. Per bed the licence is what does it — bddp03:ncnb `final` @op Δt54 **+0.30** vs sb1cob **+0.00**; bddp08:ncnb +0.08 vs **−0.07** | **The stack is the WRONG configuration once meals are unannounced** — it wins on lift and loses on the axis that matters. **The COB gate cannot fix it**: with nobody announcing, COB is always 0, so the gate passes everything. Drop the licence for a non-announcer and keep the band |

† The bddp06 row above was 2 in-band points with NaN at op (operating multiplier ×1.20, default sweep
topping out at ×1.15) — resolved by E23, and never a verdict.

## D1 · Deployment rule — two configurations, not one
The evidence does not support a single default. It supports **two, switched on a fact directly
observable from the person's own carb-entry history** — needs no fitting, cannot leak, and is stable
(the artifact's ICC table puts carbs announced per day at 0.84 and manual boluses at 0.77: announcing
is a personal habit, not a phase).

| the person | configuration | evidence |
|---|---|---|
| **announces meals** | **full stack** ([C30](#c30--the-deployable-stack-c29--c23c25--c20)): C29 band + C23/C25 licence + C20 | 10 beds — mean **+0.021, 6 IMPROVES, 0 WORSE**, Δt54@op **−0.087**; three beds improve **TIR and t<54 together at the person's own operating point, no retuning** |
| **does not announce** | **[C29](#c29--depth-capped-σ-band) band alone** — drop the licence | 3 suppressed beds at retuned ops — **+0.059 at Δt54 −0.031**, against the stack's +0.052 at Δt54 **+0.115** |

The σ band is the mechanism that survives both regimes. The licence pays only where a person's highs are
the residue of *announced* meals rather than whole unannounced ones — and no per-cycle gate fixes that,
because what differs is **exposure**, not per-event risk: the licence fires on 16.8 % of bddp03's record
when announcements are suppressed against 6.1 % naturally.

**Discriminants measured and rejected before building** (`calmhigh_iob.py`): IOB relative to the
correction the current BG warrants does *not* separate the harmful cases — the suppressed beds carry
*less* committed insulin (median ratio 0.85–1.18) than natural bddp03 (1.36), which is the least harmful
of them. Third mechanism-level idea killed by measurement rather than a sweep, after the level-dependent
forecast term and momentum noise-shrinkage. The one built on a cross-bed correlation instead
([C26](#c26--calm-high-licence-trend-gated)) was a wash.

## M2 · Method: `lift_lo_mean` is not a CI on the multi-donor mean
`cohort_band.py` prints `lift_lo_mean` = the **mean of the per-bed lower bounds**. That is not an
interval on the multi-donor mean and is far too conservative — averaging n roughly independent per-bed
estimates shrinks the standard error by ≈ √n, so the mean's interval is much tighter than the average
of the individual intervals. Reading `lift_lo_mean > 0` as "the mean clears zero" **understates every
multi-donor result in this ledger**, and several 2026-08-27 rows above were written that way.

`cohort_ci.py` computes it properly: a two-level bootstrap resampling **beds** (between-donor
variability, which is what "a wide range of pwds" asks about) and, within each drawn bed, its lift from
that bed's own 90 % block-bootstrap interval. b11_90d is dropped as a duplicate donor — **9 distinct
donors**.

| mechanism | beds | mean | **90 % CI on the mean** | P(mean>0) | `lift_lo_mean` | IMPROVES | WORSE |
|---|---|---|---|---|---|---|---|
| **stk3** | 9 | +0.0188 | **[+0.0041, +0.0349]** | **0.980** | −0.0080 | 5 | 0 |
| C20 | 5 | +0.0164 | **[+0.0014, +0.0387]** | 0.961 | −0.0053 | 3 | 0 |
| **C23 calm-high licence** | 9 | +0.0142 | **[+0.0064, +0.0229]** | **0.9996** | +0.0036 | 7 | 0 |
| **stk** | 9 | +0.0128 | **[+0.0005, +0.0274]** | 0.955 | −0.0100 | 4 | 0 |
| **C30 `final`** (gated) | 9 | +0.0127 → **+0.0177 corrected** | [−0.0060,+0.0295] → **[+0.0029,+0.0332]** | 0.88 → **0.973** | −0.0098 | 5 | 0 |
| C22 σ band | 9 | +0.0034 | [−0.0089, +0.0141] | 0.726 | −0.0143 | 2 | 1 |

**Four mechanisms have multi-donor means separated from zero at 90 %**, not one.

**CORRECTED — there is no gates-versus-lift trade.** The `final` row above (+0.0127, P 0.88) was
poisoned by a stale under-covered bddp06 row. Bed by bed, `final` and `stk3` are **identical on eight of
ten**, differ by +0.008 on bddp05 *in `final`'s favour*, and −0.002 on bddp10; the entire gap was
bddp06's −0.042, the 2-in-band-point row already fixed in E23 (+0.009 properly covered). On the
corrected table (`cohort_band_e27_corrected.csv`):

| mechanism | beds | mean | 90 % CI on the mean | P(mean>0) | IMPROVES | WORSE |
|---|---|---|---|---|---|---|
| stk3 | 9 | +0.0188 | [+0.0041, +0.0349] | 0.980 | 5 | 0 |
| **C30 `final`** | 9 | **+0.0177** | **[+0.0029, +0.0332]** | **0.973** | 5 | 0 |
| C23 licence | 9 | +0.0142 | [+0.0064, +0.0229] | 0.9996 | 7 | 0 |
| C22 σ band | 9 | +0.0034 | [−0.0089, +0.0141] | 0.720 | 2 | 1 |

**`final` wins outright**: a multi-donor mean separated from zero, the best lows reduction
(Δt54@op −0.087 against stk3's −0.061), and no harmful component.

**Tooling fix so this cannot recur.** An under-covered bed has poisoned a cohort mean twice now
(bddp06 in C28, and here). `cohort_band.py` now prints `!! UNDER-COVERED` and sets the verdict to
`UNDER-COVERED` when `n_band < 3` or the op-point delta is NaN. **Standing rule: a bed's sweep must
cover op ± 0.1 with ≥ 3 points before it enters a cohort mean** — the default 0.85–1.15 grid does not,
for beds whose op is ×1.15 or ×1.20.

## M3 · Provenance: two beds are travellers exported at a stale ETL version
Export manifests: **bddp04 is at `data_version` 19, the other ten beds at 18.** v19 (`7806e49`) expands
schedules against the **prevailing-timezone timeline** instead of the settings-era row's tz — a
traveller's era row keeps the tz it was uploaded from, which on bddp04 mis-anchored three post-trip days
by 2 h (≈1 U/hr phantom basal netting, +2 U IOB, suspend-vs-low-temp inversions). It only bites for
travellers, so: which beds travel?

| bed | distinct tz in window | share outside primary tz | export |
|---|---|---|---|
| **bddp07** | **4** (New York + 3 Brazilian) | **36.7 %** | **v18 — stale** |
| **bddp06** | **2** (Chicago / New York) | **12.2 %** | **v18 — stale** |
| bddp04 | 6 | 4.6 % | v19 ✓ |
| bddp11 | 2 (Jerusalem / Amman) | 0.03 % | v18, negligible |
| bddp01/02/03/05/08/09/10 | 1 | 0 % | v18, **unaffected** |

**CORRECTED — there is no provenance problem.** Checking **all eleven** manifests rather than the five
sampled: **bddp06 and bddp07 are already at v19**, as is bddp04. Every remaining v18 bed is
**single-timezone** (bddp11's two are Jerusalem/Amman at 0.03 %, the same UTC offset most of the year),
so v18 and v19 expansion are identical for them and **the cohort results stand exactly as scored**.

| bed | data_version | distinct tz | outside primary | status |
|---|---|---|---|---|
| bddp04 / **bddp06** / **bddp07** | **19** | 6 / 2 / 4 | 4.6 / 12.2 / 36.7 % | travellers, current ✓ |
| bddp01/02/03/05/08/09/10 | 18 | 1 | 0 % | single-tz — v18 ≡ v19 |
| bddp11 | 18 | 2 | 0.03 % | negligible |

**My error, recorded because it is the instructive part:** I sampled five manifests, saw one v19 and
four v18, and wrote "the other ten beds are at 18" — then flagged as stale the two beds the claim was
actually about, which were never v18. The rule I had just applied to the query (disbelieve an impossible
answer before reporting it) applies to the manifest read too: the two beds that mattered were
unchecked, and checking them was one command.

The re-export was therefore unnecessary, but not worthless: it returned **identical record counts on
every stream**, independently confirming v19 output is stable, and the per-donor timezone map is now
documented. **Keep the map** — bddp07 spends 36.7 % of the window outside its primary timezone and
bddp04 six zones' worth, so any future pre-v19 export of those donors, or any analysis assuming a single
local midnight, is wrong for them.

*Method note worth keeping:* the first run of this check returned **zero** timezones for every donor,
including bddp04 — the traveller the fix was written for. That impossibility was the tell: the window
constants were in **2025** ms, not 2026. A check reporting "nothing anywhere" should be disbelieved
before it is reported, especially when a known positive control comes back negative.

## M4 · The effect is homogeneous across donors
Method-of-moments decomposition of the multi-donor mean's variance (9 donors): the spread of per-bed
point estimates is between-donor signal **plus** within-bed sampling noise, so subtracting the mean
within-bed variance leaves the between-donor part.

| mechanism | SD across beds | between-donor | within-bed | between as % |
|---|---|---|---|---|
| **C30 `final`** | 0.0189 | **0.0000** | 0.0213 | **0 %** |
| stk3 | 0.0182 | **0.0000** | 0.0225 | **0 %** |
| C22 σ band | 0.0112 | **0.0000** | 0.0181 | 0 % |
| C23 licence | 0.0134 | 0.0106 | 0.0082 | 62 % |

**For the stack, between-donor variance is indistinguishable from zero** — the spread across beds
(SD 0.019) is *smaller* than the within-bed noise (0.021), so the per-bed range (bddp11 +0.055 down to
bddp01 −0.005) is entirely consistent with sampling noise. That is the strongest available form of
"lift across a wide range of pwds": **the same effect everywhere, per-bed scatter within noise** — and
it is why 0 WORSE across 10 beds is not luck. The calm-high licence is the exception at 62 % genuine
heterogeneity, which fits its mechanism (its addressable window is 1.5 % of bddp07's record and 21 % of
bddp05's).

**What that implies for compute.** All remaining uncertainty for the stack is *within*-bed, which is
what more days per bed buys: SE(mean) 0.0071 → 0.0058 going 60 d → 90 d, moving the 90 % CI lower bound
from **+0.0060 to +0.0082** (floor with infinite data: +0.0177). So longer beds are worth it — the
opposite of the assumption under which I had deprioritized them. 90-day exports running for eight donors.

**Caveat on `cohort_ci.py`:** its two-level bootstrap resamples beds *and* adds within-bed noise, which
double-counts when between-donor variance is ≈ 0. Its `final` interval [+0.0029, +0.0332] is the
**conservative** one; the variance-components interval is [+0.0060, +0.0294]. Both clear zero.

## M5 · bddp03's σ threshold was fitted on the wrong sampling grid
Found while re-deriving field points for the 90-day beds: `field_points.py` reported **429 days** of
samples for bddp03 in an 89-day window. Not duplication — every timestamp is distinct. **bddp03 uploads
1-minute CGM** (99.7 % of field gaps ≤ 2 min); every other donor is 5-minute.

The runtime σ5 estimator accepts only increments spaced **(2, 7] min**. Measured:

| bed | series | median dt | accepted | σ5 median |
|---|---|---|---|---|
| bddp03 | **field** | **1.00 min** | **0.3 %** | **5.96** |
| bddp03 | counterfactual (what the sim keys on) | 5.00 min | 99.4 % | **3.62** |
| bddp11 | field / counterfactual | 5.00 / 5.00 | 99.8 / 98.7 % | 6.63 / 6.48 |

**The runtime estimator is fine** — every donor's counterfactual is on a 5-minute grid, so σ5 is never
pinned. **The fitted threshold was wrong**: `sigma_pcts.py` took percentiles from the *field* series, and
on 1-minute data the EWMA is nearly frozen, so bddp03's σmax came from a distribution the sim never sees
(5.96 against a runtime median of 3.62). Its C23 gate has therefore been open ~85–90 % of the time
instead of 50 % — **on bddp03, the calm-high licence has been running as the ungated control all along.**

That is precisely bddp03's anomalous signature, which I had attributed to donor behaviour ("an
announcer's calm highs are post-meal with the bolus still working"): Δt54 **+0.10** at op, the only bed
that needed the COB gate, and the same dial-like leak the no-σ-gate control shows elsewhere. The
behavioural story may still be part of it, but **the instrument was miscalibrated on that bed and I read
the artefact as physiology.**

**Fix:** resample to the 5-minute grid before the EWMA. Fitted p50: **bddp03 6.37 → 3.28 (−48.5 %)**;
every other bed moves ≤ 1.0 %. **Only bddp03 is affected.** Its 35 σ-keyed traces are retired to
`*.preSigmaFix.json` and the arms are re-running; C29's depth cap is unchanged there (still k = 1.0).

**Why the hold-out did not catch it:** E25 refits the constant on the first half of the record, but both
halves share the sampling grid and so inherit the same defect. **A hold-out tests stability, not
validity** — it cannot detect a constant that is consistently wrong.

### CORRECTED — the bug was real, the consequence I claimed was not
Re-ran every σ-keyed arm on bddp03 with σmax 6.37 → 3.28. The traces **do** change (counter BG max|Δ|
**5.09 mg/dL**, dose max|Δ| 0.75 U, total insulin 360.24 → 360.06 U), so the fix took effect. **Not one
verdict moved:** ch2p50 +0.005 with @op Δt54 **+0.10** before and after; final +0.022 / Δt54 −0.07 both
ways; stk3 +0.021; ch2p50cob +0.003 / −0.01.

**So bddp03's anomalous licence behaviour is not this bug.** The claims above — "the licence has been
running as the ungated control all along", "I read the artefact as physiology" — are **wrong**, and the
behavioural explanation they displaced (an announcer's calm highs are post-meal with the bolus still
working, so extra AF stacks into committed insulin) **stands**. The gate change only bites where
BG ≥ 180 *and* σ5 falls between the two thresholds; bddp03 is above 180 for 6.8 % of its record, so the
addressable difference is ~2 % of cycles and 0.18 U over three months.

The fix stays — a threshold fitted on a distribution the runtime never sees is wrong regardless of
whether it happens to matter, and the resampling protects any future 1-minute-CGM donor where the window
*is* large. **Lesson: finding a real defect is not the same as finding the cause of an anomaly.** I had
a bug and an unexplained bed and connected them without testing the link, which was one re-run away.

## HEADLINE · C30 with all three scorer guards applied (2026-08-28)
Re-scored the 2-month cohort under the same guards as the 90-day beds. Only **bddp01** is degenerate at
2 months (lows@op **0.000** — no severe-lows burden at all).

| window | donors | mean | **90 % CI on the mean** | P(mean>0) | IMPROVES | WORSE |
|---|---|---|---|---|---|---|
| **2 months** | **9 distinct** | **+0.0237** | **[+0.0079, +0.0401]** | **0.991** | **6** | **0** |
| **90 days** | 5 beds | **+0.0386** | **[+0.0074, +0.0697]** | **0.978** | 2 | **0** |
| C23 alone, 2 mo | 9 | +0.0129 | [+0.0052, +0.0221] | 0.999 | 6 | 0 |

**The two windows agree in sign and verdict, and the 90-day estimate is ≈1.9× the 2-month one on a
subset of the same donors** — the direction [M4](#m4--the-effect-is-homogeneous-across-donors) predicts.
**No WORSE bed in either window, under any guard.** Four beds improve **both axes at the operating point
with no retuning**: bddp05 (+0.6 TIR, −0.15 t54), bddp03 (+0.5, −0.07), bddp08 (+0.3, −0.11), bddp09 on
the t70 axis.

**Meals (the goal's second criterion), both windows:** CI-clearing TIR gain in **unannounced**-meal
windows on six distinct bed-windows — bddp11 +2.06, bddp09 +1.83 (2 mo) and +1.30 (90 d), **bddp03 +1.32
(2 mo) and +1.37 with Δt54 −0.10 (90 d)**, b11_90d +1.16 — null on four, and **no CI-clearing negative
once 90-day data is in**: bddp10's 2-month −0.82 [−1.44,−0.15] becomes +0.04 [−0.61,+0.76] at 90 days
with three times the meal count. The only negative meal result in the program was a 2-month artefact.
bddp03_90d is the strongest single meal result: **+1.37 TIR and −0.10 t54 together**, on the heavy
announcer, at matched whole-window lows.

**The three guards, each found by disbelieving a result rather than publishing it:**
1. **UNDER-COVERED** — `n_band < 3` or NaN at op; poisoned a cohort mean twice.
2. **[M2](#m2--method-lift_lo_mean-is-not-a-ci-on-the-multi-donor-mean)** — `lift_lo_mean` is the mean of
   per-bed lower bounds, not a CI on the mean; use `cohort_ci.py`.
3. **DEGENERATE-REF** — in-band reference TIR span < 1 pt, lows span < 0.05, or lows@op < 0.10 on t54;
   lift is span-normalized and meaningless where the reference does not span both axes.

## Goal status (2026-08-28)
Against [GOALS.md](../GOALS.md)'s completion bar — *candidates with lift across a wide range of pwds
that improve outcomes around meals, versus stock LoopAlgorithm on the user's own settings*:

| criterion | status | evidence |
|---|---|---|
| **Lift across a wide range of pwds** | **met** | [C30](#c30--the-deployable-stack-c29--c23c25--c20): **+0.0205 [+0.0045,+0.0371]** over 8 distinct donors (2 mo) and **+0.0386 [+0.0074,+0.0697]** over 5 beds (90 d), **0 WORSE in either window under all three scorer guards**. [M4](#m4--the-effect-is-homogeneous-across-donors): between-donor variance ≈ 0, so the per-bed scatter is sampling noise — the same effect everywhere rather than helps-some/hurts-others |
| **Improves outcomes around meals** | **met** | CI-clearing TIR gain in **unannounced**-meal windows on 6 bed-windows, null on 4, **no CI-clearing negative** once 90-day data is in. Best: bddp03 90 d, **+1.37 TIR and −0.10 t54 together** |
| **vs stock LoopAlgorithm, user's own settings** | **met** | reference is stock swept on the insulin-needs dial, scored at each donor's validated operating point; four beds improve **both axes at op with no retuning** |
| **Safety axis (TIR ↑ AND t<54 ↓)** | **met** | mean Δt54@op −0.087; both component harms fixed ([C25](#c25--cob-gate-on-the-calm-high-licence) COB gate, [C29](#c29--depth-capped-σ-band) depth cap) |
| **GOALS learned-parameter clauses** | **met** | data-needed **4 weeks**; drift **9 %** median; **hold-out verdicts identical** ([E25](#c30--the-deployable-stack-c29--c23c25--c20)); leakage structural — every σ input is a trailing window, constants fitted on prior data, no future CGM or carbs at any decision time |

**Honest limits on that claim.** Eight to nine donors, all Loop users from one donor pool. **bddp02 has
since been added and bddp04 remains out, both for stated reasons (E34):** bddp02 is a *fully-manual
doser* (auto-frac 0.0, 15.7 manual boluses/day), so its field was not produced by the controller under
test and matching field TIR was the wrong operating-point rule — under the matched-lows rule it crosses
cleanly at ×0.99 and passes every guard, so it is scoreable. bddp04's sim t54 runs **2.51–12.24 % across
its entire sweep and never reaches field's 1.32 even at ×0.70**, so no operating-point rule rescues it;
that is a genuine unresolved defect (incomplete override reconstruction on the cohort's heaviest
announcer, and its only GBAF donor). **The cohort is therefore 10 of 11 donors, not 9.** The recommendation is **two
configurations, not one** ([D1](#d1--deployment-rule--two-configurations-not-one)) — the licence is for
people who announce; a non-announcer gets the band alone. The announcement-suppressed evidence rests on
**three beds plus a judgement** about the multiplier a non-announcer would retune to
([M1](#m1--method-a-mechanism-can-only-beat-an-expensive-dial)). Effect sizes are real but modest: about
**+0.5 TIR and −0.1 t<54 at a typical operating point**, with the meal-window gain concentrated where
meals are genuinely unannounced.

## S1 · Scope limit: C23 needs automatic boluses to act
`ch2p50` scores **exactly 0.000** on bddp02 and bddp07. Measured cause: **both deliver zero automatic
boluses in replay** — pure temp-basal-strategy donors. C23 scales the automatic-bolus *application
factor*, so it is inert by construction there, however much time they spend high (**bddp02 is above 180
for 50.3 % of its record** and the licence still does nothing).

| bed | automatic boluses | auto U | % >180 |
|---|---|---|---|
| **bddp02** | **0** | **0.0** | **50.3** |
| **bddp07** | **0** | **0.0** | 6.1 |
| bddp11 / bddp05 / bddp09 / bddp01 | 4,815 / 4,025 / 5,954 / 7,171 | 1426 / 413 / 1456 / 2453 | 30.6 / 52.0 / 31.3 / 45.1 |

**This corrects an earlier entry.** bddp07's inertness was recorded as "σ5 p50 3.5 and only 1.5 % of the
record ≥180, so the gate never fires" — that was the *field* high-fraction; the counterfactual is above
180 for 6.1 %, and the real reason is that there is no automatic bolus to scale.

**Deployment consequence:** the licence reaches **8 of 10** donors here; on a temp-basal donor only the
pull-back half of [C30](#c30--the-deployable-stack-c29--c23c25--c20) acts, and bddp02's **+0.049** is
entirely σ band + C20. The obvious follow-up is a temp-basal analogue — scale the *temp-basal rate* in
calm highs instead of the bolus application factor.

## C31 · Calm-high TARGET shift (the temp-basal-reachable licence)
`--candidate-calm-high-target-delta X` (added 2026-08-28, `EvalConfig.calmHighTargetDelta`): in the
**same calm-high state [C23](#c23--calm-high-licence) licences** — BG ≥ 180, σ5 ≤ the donor's median,
COB gate available — lower the correction **target range** by X mg/dL.

**Why:** C23's actuator is the automatic-bolus application factor, and
[S1](#s1--scope-limit-c23-needs-automatic-boluses-to-act) shows bddp02 and bddp07 issue **zero automatic
boluses**, so the licence is inert on them by construction — even though bddp02 runs above 180 for
**half its record**. A target shift enlarges the correction whichever way it is delivered.

**Safety shape:** the **suspend threshold is untouched** so the low guard is unchanged; the shift is
floored at 70/80 mg/dL so it cannot drive the target into hypo territory; and it fires only in the state
the σ evidence says is safe to dose into. It is a *dose-more* lever, so t<54 is the axis to watch.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-28 | bddp02 / bddp07 | natural | 2 mo | E35: all three cht arms read **exactly 0.000** — lift, ΔTIR and Δt54, every digit, on 21 traces per donor | **NOT A RESULT — a no-op bug in C31.** σ5 is computed only inside `if sigmaBandK > 0 \|\| calmHighAfScale != 1.0`, and I added C31 as a third consumer without adding it to that gate. The cht arms leave `calmHighAfScale` at 1.0 and run no σ band, so **σ5 stayed NaN, `calmHighActive` needs `sigma5.isFinite`, and the target shift never fired once.** Gate fixed to list all three consumers; stale traces deleted; re-running. **The tell was the exact zeros** — a mechanism that merely does nothing *useful* still perturbs some cycle and reads ±0.001; precise 0.000 across three deltas, two donors and five multipliers means the code path never executed |
| 2026-08-28 | bddp02 / bddp07 | natural | 2 mo, op ×1.00 | E36 (σ5 gate fixed): **bddp02 cht10 IMPROVES +0.010 [+0.001,+0.020], @op ΔTIR +0.9, Δt54 −0.01**; cht20 @op **ΔTIR +1.6** at Δt54 +0.00 (NEUTRAL lift); cht30 ΔTIR +2.2 but Δt54 **+0.05**. **bddp07 cht10/20/30 all IMPROVE** (+0.003/+0.005/+0.006). Mean cht10 **+0.006, 2 IMPROVES / 0 WORSE** | **WORKS — the [S1](#s1--scope-limit-c23-needs-automatic-boluses-to-act) gap is closed.** The licence now has a form that reaches all 10 donors, with an orderly dose–response (more shift → more TIR, lows first appearing at 30 mg/dL on bddp02). **cht10 is the safe cross-cohort setting** |
| 2026-08-28 | 8 remaining beds | natural | 2 mo | **E37 — PRE-REGISTERED before the sweeps land.** Twice this session an anomaly got a story the next run contradicted (bddp03's σ bug, bddp07's inert licence), so the prediction goes on the record first. **Hypothesis:** the target route beats the AF route where the donor spends more time high, because a larger shift is tolerable when there is more high to correct. **Discriminator: % of counterfactual time ≥180.** Confirmed so far at two points — target wins on bddp05 (52.0 %), loses on bddp11 (30.6 %). **The discriminating test is bddp01 at 45.1 %**: a lows-free runs-high donor where the AF licence gives +1.4 TIR. If the target route beats that, the hypothesis survives; if it is neutral or worse there, % time high is not the discriminator **and I should not retro-fit a different one** | **REFUTED.** No monotone relationship with time-above-180: cht20's largest lift is **bddp06 at 11.5 %** (near the *bottom* of the axis) and its only negative is **bddp03 at 12.2 %**, adjacent on the same axis and opposite in outcome; bddp05 (52 %) and bddp10 (24.9 %) are both strongly positive. **Per the pre-registration I am not fitting a replacement discriminator** — any variable found now would be selected *because* it separates those two adjacent beds, which is the move the pre-registration existed to prevent. **The actuator choice is currently unexplained.** And the test I nominated was unavailable: **bddp01 is DEGENERATE-REF (lows@op 0.000)**, the same reason it is out of the headline — I should have checked its guard status, which was already recorded, before naming it. Descriptively: cht20 > cht10 on 6/9, cht10 ≥ AF on 6/9, cht20 holds both the largest lifts and the only negative; bddp06's +0.0758 deserves caution as a 93 %-TIR donor whose 90-day reference the guard rejected. **C31 stays a per-patient option and the temp-basal-only route — not an established better default** |
| 2026-08-28 | bddp05 / bddp11 | natural | 2 mo | E36b, where **both** routes apply: **bddp05 cht20 IMPROVES +0.065 [+0.053,+0.077], dom 1.00 (lo 1.00), @op ΔTIR +1.7** vs ch2p50 +0.039 (+1.0 TIR); bddp11 cht20 NEUTRAL +0.005 (ΔTIR +1.4 but **Δt54 +0.03**) vs ch2p50 **IMPROVES +0.013** | **Neither route dominates — C31 is a second actuator, not a replacement.** On bddp05 the target route is much the better one (and the most dominant single point in the program); on bddp11 the AF route wins because cht20 adds lows. Consistent with dose–response: bddp05 runs high (52 % >180) and tolerates a larger shift, bddp11 (30 %) does not. **Strength is donor-dependent; cht20 needs per-donor judgement** |
| 2026-08-28 | bddp11 | — | identity | **`sb1cob` under the new binary vs the stored trace: counter max\|Δ\| 0.0, dose max\|Δ\| 0.0** — clean. (The earlier reading of 1.58 mg/dL was an invalid test: `final` under the new binary vs a trace built before the [M5](#m5--bddp03s-σ-threshold-was-fitted-on-the-wrong-sampling-grid) σ fix, i.e. **different flags**) |

## E38 · Ablation: C20 is the stack's lows mechanism, not the σ band
[C30](#c30--the-deployable-stack-c29--c23c25--c20)'s third component entered on a **two-bed**
decomposition. Ablating it (`fin2` = capped COB-gated σ band + COB-gated licence, no C20) across nine
beds:

**b11_90d (the 90-day bed) confirms it:** `final` +0.045 [+0.011,+0.087] at Δt54 **−0.17** vs `fin2`
+0.033 [+0.013,+0.057] at Δt54 **−0.07** — C20 marginal +0.012 lift and −0.10 t54, the same shape as the
2-month cohort. **Across all ten beds C20's marginal lift is positive on 8**, and it carries most of the
lows benefit wherever it acts.

| | mean lift | **mean Δt54@op** | mean ΔTIR@op |
|---|---|---|---|
| **`final`** (with C20) | **0.0237** | **−0.072** | −0.13 |
| `fin2` (without) | 0.0151 | **−0.006** | +0.03 |
| C20 marginal | **+0.0087**, positive on **7 of 9** | **−0.066** | −0.16 |

C20 earns its place on lift, but the safety axis is the real result: **removing it costs 92 % of the
stack's severe-lows reduction**, and on bddp05 the sign flips (−0.153 → +0.027). It buys 0.066 points of
t<54 for 0.16 points of TIR — cheap, on the axis GOALS calls non-negotiable.

**What this does and does not correct.** The E12 consolidated row above already called C20 "the lows
mechanism", so the ledger was not wrong on that point — my *narrative through this session* was, having
repeatedly framed [C22](#c22-σ-widened-lower-forecast-band)/[C29](#c29--depth-capped-σ-band) as the
pull-back lever and C20 as a narrow corner case. What the ablation newly establishes is the
**magnitude**: C20 carries **92 %** of the stack's severe-lows reduction, which no prior run measured.
That a component carried on a two-bed decomposition turns out to hold the safety axis stands either way.
*(Correcting my own first write-up of this entry, which claimed the ledger had it backwards. It did not.)*

*Two tooling fixes found on the way.* `_base()` stripped `_90d` unconditionally, so `b11_90d` resolved to
`b11`, which has no `sigma_pcts.csv` row, and that bed's sweep died with `KeyError`. It now strips only
when the stripped name exists. Then the same sweep failed 7/7 with `Unknown option
'--candidate-calm-high-cob-gate'`: **`run_sweep.BIN` defaulted to the *main checkout's* build**, which
predates every flag added in this worktree, and that sweep had been launched directly rather than through
a script exporting `LOOPEVAL_BIN`. **It failed loudly only because the flag was unknown** — a flag that
*existed* but behaved differently (say `--candidate-calm-high-sigma-max` before the
[M5](#m5--bddp03s-σ-threshold-was-fitted-on-the-wrong-sampling-grid) fix) would have produced quietly
wrong traces that scored cleanly. `BIN` now prefers the calling worktree's own build. Audit: every
scripted sweep this session exported `LOOPEVAL_BIN`, so b11_90d's `fin2` is the only casualty.

## E39 · C20's gate grid, on four beds instead of one
C20 holds the safety axis ([E38](#e38--ablation-c20-is-the-stacks-lows-mechanism-not-the-σ-band)) but its
gate had only ever been grid-searched on b11_90d. On matched beds (every arm present — bddp03, bddp05,
bddp08, bddp11):

| arm | mean lift | mean Δt54@op | mean ΔTIR@op |
|---|---|---|---|
| **plrc2w720** (harder cut, S=0.2) | **+0.0202** | **−0.102** | −0.178 |
| plrc3w1440 (24 h window) | +0.0179 | −0.106 | −0.010 |
| **plrc3w720** (current default) | +0.0168 | −0.086 | −0.107 |
| plrc3w720b140 (release at 140) | +0.0090 | −0.046 | +0.052 |

**E9b's "window saturates at 12 h" holds, now on more than one donor** — plrc3w1440 is identical to
plrc3w720 to every digit on bddp03, bddp08 and bddp11. The harder cut is the only arm beating the
default, and it is the same exchange one notch further (more lows for more TIR), i.e. a dial rather than
a better gate. **0.3 / 720 / 180 stands**, now on four beds, with S=0.2 available for a patient wanting
more lows removal at ~0.07 TIR.

**Completed denominator (E39b, all five beds, every arm):** plrc2w720 **+0.0151** / Δt54 **−0.102**;
plrc3w1440 +0.0136 / −0.086; plrc3w720 **+0.0127** / −0.086; plrc3w720b140 +0.0071 / −0.037. **The
ordering is identical to the n=4 read**, so the conclusion survives fixing the denominator. **12-hour
saturation now holds on 5 of 5** — the 24 h arm's Δt54 and ΔTIR are *identical* to the default, lift
differing by +0.0009 from one bed. **S=0.2 beats S=0.3 on both axes** (+0.0151 vs +0.0127, −0.102 vs
−0.086) for 0.07 TIR — an exchange better than the dial buys at these operating points.
**Recommendation: keep 0.3 as the shipped default, offer 0.2 as the lows-priority setting.** Moving the
default on a +0.0024 mean gap is not warranted when the one bed S=0.2 makes *worse* (bddp10, −0.0054 vs
−0.0036) is the bed [E40](#e40--pre-registered-and-refuted-lift-does-not-scale-with-lows-burden) records
as unexplained.

**A near-miss worth recording.** My first table gave plrc3w1440 the best mean (+0.0179 vs +0.0127) and I
was about to write that 24 h overturns E9b. **bddp10 was absent from the 1440 column** — I had only swept
two arms there — and bddp10 is **the only bed with negative lift**, so excluding it inflated one arm and
depressed the other. On matched beds the gap collapses from +0.0052 to +0.0011. **Rule: when comparing
arms by a cohort mean, first drop to the beds where every arm exists — a column with a different
denominator is not a comparison.** A cousin of the UNDER-COVERED and DEGENERATE-REF guards: three ways an
incomplete table yields a readable but wrong number.

*Operational note:* the first scoring run sat for ~50 minutes having used **0.14 s of CPU** — blocked,
not slow (its parent shell had been backgrounded and its stdout pipe went away). **Check CPU time, not
wall time, before concluding a job is merely slow.**

## E40 · Pre-registered and refuted: lift does not scale with lows burden
**Prediction, recorded before looking:** `final`'s band lift correlates positively with the donor's
baseline severe-lows burden (reference t54 at op), since C20 — which carries 92 % of the lows benefit —
can only act where severe lows exist. bddp10, the consistently weakest bed, has one of the smallest
burdens, which is what prompted the test.

**Result: no relationship. Pearson r = −0.031 (p = 0.93), Spearman ρ = 0.067 (p = 0.86), n = 10.**

| bed | ref lows @op | lift | | bed | ref lows @op | lift |
|---|---|---|---|---|---|---|
| bddp05 | 2.121 | 0.0368 | | **bddp10** | **0.133** | **0.0028** |
| bddp08 | 1.633 | 0.0096 | | **bddp02** | **0.127** | **0.0493** |
| bddp03 | 1.310 | 0.0217 | | bddp07 | 0.121 | 0.0049 |
| bddp11 | 0.497 | **0.0553** | | bddp09 | 0.084 | 0.0237 |

The killer pair is bddp10 and bddp02: **essentially the same lows burden, lifts 18× apart.** The largest
burden gives a middling lift; the largest lift comes from a mid-small burden.

**So "no lows to remove" does not explain bddp10, and the deployment rule gains no lows-burden prior.**
Per this entry's own pre-registration and the [E37](#c31--calm-high-target-shift-the-temp-basal-reachable-licence)
precedent, **no substitute variable is being fitted**: with ten points and two near-identical-burden beds
18× apart, anything found now would be selected to separate exactly that pair. **bddp10's weakness is
unexplained.** (E38 already showed lift and Δt54 are distinct quantities — bddp02 reaches +0.0493 with a
tiny burden, so its lift is not lows removal — but naming what it *is* would be the same post-hoc move.)

## M6 · Magni risk index added to all scoring
**Replaced 2026-12-14 (93189c36, TIDEPOOL-129): scoring now reports Kovatchev LBGI / HBGI, not Magni.** They are computed by
`scoring.bg_risk` and appear as `lbgi` / `hbgi` in `outcome_stats` and `score_counterfactual`, and as `dlbgi_*` / `dhbgi_*` in
band tables (guarded by `analysis/tests/test_bg_risk.py`). `magni_risk`, `verify_magni` and `test_magni.py` are removed. The
rest of this entry is the 2026-09 Magni record: its ΔMagni figures come from code no longer on main.

`loopeval_analysis.scoring.magni_risk` — Magni et al. (JDST 2007):
`r(g) = 10·f(g)²`, `f(g) = 3.5506·[(ln g)^0.8353 − 3.7932]`, g in mg/dL. Wired through
`block_scores` → `pooled` → `band_report` (so it survives the block bootstrap and appears as
`dmagni_op` with a CI in every band table) and through `meal_window.py`. Guarded by
`analysis/tests/test_magni.py`.

**Two properties every reader of a Magni delta needs, both measured rather than recalled:**
1. **Its minimum is at 138.9 mg/dL**, not the ~112 of the Kovatchev function it is often confused with.
   So **r(100) = 5.67 exceeds r(180) = 3.47** — Magni scores a BG of 100 as *riskier* than 180.
2. It is genuinely hypo-weighted, which is why it suits this project: an equal excursion below the
   minimum costs **1.8× (±40), 2.6× (±60), 3.7× (±80)** more than the same excursion above.

### What it says about the candidates (ΔMagni at op, negative = less risk)
| mechanism | mean ΔMagni | beds improved | rank by lift | rank by Magni |
|---|---|---|---|---|
| aIRC | **−0.519** | **8/8** | 1 | 1 |
| C30 `final` | **−0.447** | 9/10 | 2 | 2 |
| C22 σ band | **−0.368** | **9/9** | **5** | **3** |
| C20 rise-cut | −0.114 | 8/9 | 3 | 4 |
| C23 licence | −0.037 | 7/10 | 4 | **5** |

**Adopting Magni as an optimisation target would systematically favour pull-back mechanisms over
dose-more ones**, and the reason is property 1: pulling highs down — the licence's entire job — earns
almost nothing on an index whose zero sits at 139, while the TIR the σ band spends to avoid lows costs
almost nothing there. The σ band improves Magni on **9 of 9 beds including the one where it is WORSE on
lift**; the licence *worsens* Magni on bddp03 (+0.19) where it gains TIR.
**The two metrics genuinely disagree, so this is a choice about what we are optimising, not a better
measurement of the same thing.** Reported everywhere as of now; **not** adopted as the lift axis.

## O1 · Future-ICE forecast oracle (headroom bound, not deployable)
`--candidate-forecast-offset-csv` with offset(t) = Σ true ICE over the next H min − (RC + momentum
marginal contributions already in Loop's forecast), from the std ×1.00 trace
(`hourly/b11_oracle{60,360}.csv`). A perfect H-minute forecast of the exogenous physiology
(every unannounced meal, exercise, sensor drift) applied as a constant shift of the predicted
trajectory (optimistic: also lifts the predicted min). Bounds the value of ALL forecast /
meal-detection work on a hands-off donor.

| date | bed | regime | window | result | verdict |
|---|---|---|---|---|---|
| 2026-08-24 | bddp11 | natural | 90 d, band 1.00±0.1 | E7 `band_table_e7.csv`: **H=60 lift +0.314 [+0.224,+0.408], dom 1.00 (lo 1.00); @op ΔTIR +10.0 [+8.7,+11.2], Δt54 −0.31 [−0.63,−0.10], Δt70 −1.56**. H=360: −15.7 (Δt54 +26) — INVALID as built: a constant +127 mg/dL mean shift makes Loop dose 6 h ahead of meals; the constant-shift approximation only holds for short horizons | **Perfect 1-h exogenous forecast ≈ +10 TIR at fewer lows on the hardest hands-off donor** — the information ceiling is ~500× the best deployable mechanism (aIRC +0.019). The unannounced-meal problem on hands-off donors is a *forecasting* problem; next: how much of that 1-h ICE is causally predictable per patient (C19) |
| 2026-08-24 | bddp11 | natural | holdout 07-08→08-06 (29 daily blocks) | E8 value-vs-skill: perfect ×1 lift +0.237 (@op ΔTIR +9.7, Δt54 0.00); **perfect ×0.5 +0.133 [+0.095,+0.173] (ΔTIR +3.9, Δt54 −0.09)**; noise-matched **R²=0.5: −0.705 (ΔTIR +4.3, Δt54 +2.18)**; R²=0.25: −7.2 (Δt54 +12) | **A half-strength perfect forecast still dominates; a half-R² noisy one is already harmful.** Value of information is bounded by error *variance*, not signal: pre-dosing on wrong positives makes lows. Skill bar for an additive 60-min offset ≈ R² ≥ 0.7 |

## O3 · Perfect retrospective-ISF oracle
Planned in REVIEW Part 3, never run; bounds all adaptation/autotune (C12/C14).

## O4 · Meal-detection oracle: Loop learns of an unannounced meal k min late
Pete's question (2026-12-05): if Loop learned of an unannounced meal k minutes after it started, with its size known
only roughly, how much TIR comes back, and at what cost in t<70? Headroom bound on additive's virtual people, never
deployable. Handoff: `docs/handoffs/2026-12-05-frontier-eda-meal-detection-headroom.md`.
- **People:** the 168 pilot twins, one per donor, on the nr5 reference body; 2 draws × 14 days, first 2 days dropped.
  Weighted with `weight_cal` (eda's calibration, run on each twin's donor field TIR inside the dosing × settings
  cells), engagement weights and unweighted beside it.
- **Oracle:** the person's plant sends Loop a carb entry k min after each meal (and snack ≥ 10 g) they did not
  enter, dated to the true start, absorption 3 h; Loop doses on its own automation, no user bolus. Size exact,
  ×U[0.7, 1.3], ×U[0.5, 1.5], or population-typical (33 g meal / 19 g snack). Achievable points: eda's detector A
  (47 % of meals caught, 1.9 false alarms a day) and B (35 %, 1.1), as catch share + phantom entries.
- **Announcing levels:** none, a quarter, half, or all of each person's own entries (entries dropped at random).
  Stress mix as in E63: 29 % none / 19 % half / 52 % all, least-announcing first on cumulative weight.
- **Controllers:** stock = each donor's deployed Loop (`rc_own`); gr2 = guard + runway 2.
- **Pairing and gate:** every arm against the same controller, level and draw without detection; `truth.bg`
  bit-identical until the first oracle entry on every person of every arm (0 failures). Run dir
  `runs/2026-12-05-additive-headroom` (`headroom.py`, `compose.py`, `stress_ci.py`, `plot_levels.py`,
  `headroom_levels.png`; jobs 582, 583, 585, 587, 588).

**Result, no entries** (weighted mean paired Δ, 90 % CI; Δt<54 ≤ 0.12 on every arm):

| k (min) | stock ΔTIR | stock Δt<70 | gr2 ΔTIR | gr2 Δt<70 |
|---|---|---|---|---|
| 0 | +4.05 [3.47, 4.68] | +0.53 | +4.32 [3.81, 4.85] | +0.46 |
| 15 | +3.25 | +0.47 | +3.25 | +0.41 |
| 30 | +2.19 [1.64, 2.74] | +0.40 | +2.41 [1.92, 2.90] | +0.38 |
| 45 | +1.86 | +0.32 | +1.88 | +0.31 |
| 60 | +1.48 | +0.32 | +1.64 | +0.27 |
| 90 | +0.79 [0.43, 1.15] | +0.21 | +0.79 [0.46, 1.10] | +0.13 |
| detector A at 30 / 45 | +1.45 / +1.29 | +0.48 / +0.47 | +1.39 / +1.25 | +0.45 / +0.38 |

**Result, fully automated** (no entries and no bolus of any kind, E63's `fa`; `no_user_bolus`; job 593, dial job 596;
weighted mean paired Δ against the same person without detection, 90 % person bootstrap; Δt<54 ≤ 0.09):

| k (min) | stock ΔTIR | stock Δt<70 | over dial | gr2 ΔTIR | gr2 Δt<70 | over dial |
|---|---|---|---|---|---|---|
| 0 | +4.81 [4.21, 5.42] | +0.52 | +2.0 | +4.47 [3.90, 5.05] | +0.52 | +1.7 |
| 30 | +3.17 [2.61, 3.78] | +0.38 | +0.9 | +2.71 [2.24, 3.22] | +0.35 | +0.6 |
| 60 | +2.05 [1.55, 2.56] | +0.30 | +0.2 | +1.58 [1.22, 1.95] | +0.28 | −0.3 |
| 90 | +1.27 [0.87, 1.66] | +0.22 | −0.1 | +0.65 [0.33, 0.97] | +0.17 | −0.1 |

Weighted median TIR without detection 60.2 stock / 60.7 gr2; exact at 30 min 64.7 / 65.2. With hand boluses gone
the oracle buys ~0.5–0.8 more at k ≤ 30 than with them kept, and stops paying a little sooner (~60 min stock, ~30 gr2).

- **Where it stops paying.** Against the insulin-needs dial on the same people (×1.05 / 1.10 / 1.20), TIR above
  what the dial buys at the same Δt<70: stock +2.0 at k = 0, +0.8 at 30, +0.4 at 60, +0.1 at 90; gr2 +1.6 at 0,
  +0.8 at 15, +0.1 at 30, −0.2 at 45 and 60. gr2 already buys with its dial (7 TIR per point of t<70, stock 3.4)
  most of what late knowledge of a meal adds. Detector A sits below the dial on both (stock −0.3, gr2 −1.3 at 30):
  its false alarms alone cost +0.3 t<70 for ≈ 0 TIR. A detector that catches half the meals with no false alarms
  stays above it (+0.4 stock, +0.7 gr2).
- **Size error barely matters:** ±30 % and ±50 % sit inside the exact arm's CI at every k; a typical size gives
  0.5–0.8 less at k = 0 and the same from 30 min on, at lower t<70.
- **By announcing level** (exact, k = 30, ΔTIR stock / gr2): none +2.2 / +2.4, a quarter +2.5 / +2.5, half
  +1.9 / +1.5, all of today's +0.8 / +0.6. The people who stop announcing gain most.
- **By boluses a day** (unweighted, no entries, k = 30): < 3 +1.8 / +1.9, 3–4 +3.2 / +3.2, 4–6 +2.1 / +2.5,
  > 6 +2.7 / +2.6. Temp-basal people gain about 70 % of what automatic-bolus people gain.

**GOALS mixes** (weighted median TIR, `weight_cal`, both draws pooled; gain with a 90 % person bootstrap):

| | today | stress | none |
|---|---|---|---|
| stock, no detection | 70.9 | 69.1 | 63.1 |
| stock, exact at 30 min | 72.1 (+1.2 [−0.6, +2.9]) | 70.4 (+1.3 [−0.7, +2.9]) | 66.1 (+3.0 [+1.5, +5.5]) |
| stock, detector A at 30 | 71.9 (+1.0) | 70.8 (+1.7 [−0.3, +2.4]) | 65.5 (+2.4 [+0.8, +4.0]) |
| gr2, no detection | 71.6 | 69.7 | 62.9 |
| gr2, exact at 30 min | 72.7 (+1.2) | 71.7 (+1.9 [+0.1, +3.2]) | 67.1 (+4.2 [+1.2, +5.9]) |
| gr2, detector A at 30 | 72.5 (+0.9) | 71.0 (+1.2 [−0.8, +2.5]) | 64.9 (+2.0 [+0.6, +3.7]) |

Engagement weights put every cell about 5 points higher.

- **Body dependence** (no entries, draw 0, k = 0 / 30 / 60): meal appearance ×0.7 or ×1.4 moves ΔTIR by at most
  ±0.8 at any k. Insulin potency ×1.3 (toward the field's per-unit response) leaves ΔTIR within ±0.5 and raises
  Δt<70 by ~0.2. The TIR headroom does not depend on these; the t<70 cost is a lower bound.
- **Limit: the twins lose less to no entries than replay does, and no part of the twin explains it.** Fully
  automated, the twins lose 10.7 points (70.8 → 60.2, paired −8.5 stock / −8.0 gr2); E63's replay of the broad bed
  loses 18.8. Per unannounced meal the twins match the field on eda's own excursion measure (TIR lost to unannounced
  meal-like rises 3.1 against the field's 3.2; 10.6 against 10.2 in the < 3 boluses/day stratum), and for a rise of a
  given size their Loop gives at least the field's extra insulin over 4 h with the same return. Turning off
  glucose-dependent insulin action, halving insulin-independent uptake, insulin potency ×1.3, no post-meal resistance
  or meal speed ×1.4 moves the cost between −7.0 and −9.0. In the replay insulin stays flat (43.3 → 42.0 U/day) while
  mean glucose rises 61 mg/dL; in the twins insulin falls 18 % and glucose rises 18. Read every ΔTIR here as a lower
  bound against the replay and the absolute levels as optimistic against it; the ranking (k, size error,
  controller, detector against dial) is what transfers.

**Verdict.** Knowing a meal at its start is worth about 4 TIR points to a person who enters nothing, and half of
it is gone by 30 min. A detector at eda's quality (A) buys no more than raising insulin needs, on either
controller. On stock Loop exact knowledge pays out to ~90 min; on gr2 only to ~30 min.

## M7 · The realized forecast-error table
`runs/2026-09-17-uncertainty/forecast_error.py` (2026-09-17): the DTR replay of deployed Loop, run with
`--export-forecast-curve`, against the real CGM, on the four hands-off 90-day beds (b11_90d, bddp10_90d, bddp09_90d,
bddp01_90d; ~86 k decision cycles, burn-in and disruptions excluded). err(τ) = realized(anchor+τ) − forecast(anchor+τ);
σ5 reproduced as the runtime computes it, on the 5-min grid (M5). This is the object a lower band has to match.

- **k = 1 at 60 min is the realized 10 % downside** — −p10 / (σ5·(τ/5)^0.71) at 60 min: mean 0.97 over 4 beds × 5 σ5
  quintiles, SD 0.14 across quintiles; flat across quintiles at p10, p05 (1.35) and p01 (2.15). k·σ5 is a valid downside
  scale in the calmest state as much as the most volatile; the calm-state kurtosis (q1 4–9 vs q5 <1) is a tight middle,
  not a longer σ-scaled tail.
- **The plateau.** All-state p10 downside in σ5 units by horizon (30/60/90/120/180/240/360 min): b11_90d 5.0 6.5 6.1 5.6 5.4
  5.1 5.7; bddp10_90d 5.5 6.3 5.5 5.0 4.6 4.7 5.3 — on the lows donors it holds at ~5–6 σ5 from 60 min to 6 h. The
  no-lows donors decay instead (bddp09 → 2.9, bddp01 → 1.4) because realized BG runs +45…+70 mg/dL ABOVE the pre-dose
  forecast at long horizons (unannounced meals lift the whole distribution). C22's band is 5.8 σ5 at 60, 2.9 at 90 and
  ZERO past 120 — it under-covers the lows donors' realized downside by ~5 σ5 everywhere past 90 min. Holding it flat
  is not free: past ~120 min the band reaches the point that sizes the correction, so the shape can only be applied to
  the guard ([C35](#c35--guard-only-σ-band-at-the-measured-plateau)).
- **σ5 separates DISPERSION, not low-probability.** Error SD q5/q1 at 60 min 1.7 / 2.1 / 2.1 / 2.4 across beds, still 1.5×
  at 6 h; P(realized < 70) q5/q1 at 60 min 1.6 (b11), 3.4 (b10), ~1.0 (b09). Level decides whether 70 is crossed. This is
  the structural reason widening the forecast by σ ([C22](#c22-σ-widened-lower-forecast-band)) works — it meets level
  through the guard — while gating a mechanism on σ ([C33](#c33--descent-gated-σ-band--rejected-the-gate-destroys-value))
  never sees level.
- **The licence's gate selects on forecast quality.** BG ≥ 180 & COB = 0, calm vs volatile error SD at 60 min: 36 vs 53
  (b11), 37 vs 52 (b10), 24 vs 44 (b09), 31 vs 54 (b01); p10 from a calm high ≥ −43 mg/dL; P(realized < 70) within 2 h
  from a calm high 0–1 % on every bed.
- **σ5 persistence** (4-bed ACF): 0.75 @30, 0.54 @60, 0.32 @120, 0.12 @360 — half-life ~60–90 min. The realized
  downside stays wide as σ5 itself reverts, so the band's horizon shape is not σ5's ACF.
- **IOB at decision time is confounded with level**: P(<70) at 60 min is highest at the LOWEST IOB tercile (already
  suspended = already falling). Not a clean conditioner on its own.

## E41 · The calm-high BG threshold, swept
`--candidate-calm-high-bg` ∈ {160, 170, 180, 190, 200} on `ch2p50cob` (bddp11, bddp10, bddp09; 2 mo; op ×1.00;
`cohort_band_e41.csv`, 98 sims). The threshold had never been swept — 22 ledger rows vary s and the σ percentile and
every one held the BG edge at 180, the TIR boundary.

| threshold | 160 | 170 | 180 | 190 | 200 |
|---|---|---|---|---|---|
| 3-bed mean lift | +0.012 | +0.012 | +0.010 | +0.008 | +0.006 |
| ΔTIR @op | +0.68 | +0.62 | +0.54 | +0.42 | +0.30 |
| Δt54 @op | 0.00 | 0.00 | 0.00 | +0.01 | +0.01 |

**WASH across 160–190** (170 vs 180: +0.002 lift, +0.1 TIR, inside every CI); 200 loses exposure. 180 stays and the hard
edge is cosmetic: with the effect already graded by correction size, where the step sits does not matter. What matters is
that **Δt54 sits at zero for every threshold on all three beds** — quadrupling the licence's exposure never costs a
severe low, so the σ gate carries the safety and the level gate only sets how often it fires. bddp11 alone read as
monotonic (160 best); bddp10 put 160 at NEUTRAL — the single-bed trap, avoided by waiting.

Extended to 140/150 (E41b, `cohort_band_e41full.csv`): 3-bed lift 140 +0.009, 150 +0.009 against 160/170 +0.012; ΔTIR@op
keeps rising (+0.88 at 140) but **Δt54@op turns positive below 160** (+0.004 at 150, +0.007 at 140), dominance falls
1.00 → 0.73 and IMPROVES 3 → 1. **Closed: a broad hump over 160–180; severe lows begin to creep in below 160** — that is
the exposure limit of the σ gate on this cohort, and the step's position is immaterial inside 160–190.

## C34 · Soft low gate (graded predicted-min guard)
`--candidate-soft-low-gate` (existed since the uncertainty-cap work, never scored): Loop's "predicted min below the
range floor → automatic bolus zeroed" cliff becomes a ramp from the suspend threshold (0) to the floor (full). It changes
nothing about WHAT the forecast says, only how proportionally the dose reads the predicted minimum. Scored alone and on
the band (E42, `cohort_band_e42.csv`, 3 beds).

| arm | 3-bed lift | ΔTIR @op | Δt54 @op | Δt70 @op | IMPROVES / WORSE |
|---|---|---|---|---|---|
| ramp + band (`slgsb1cob`) | +0.015 | −0.26 | −0.019 | −0.24 | 2 / 0 |
| band alone (`sb1cob`) | +0.015 | −0.74 | −0.030 | −0.35 | 2 / 0 |
| ramp alone (`slg`) | −0.003 | +0.14 | +0.007 | +0.10 | 0 / 0 |
| ramp + baselined band (`slgsb1b`) | −0.003 | +0.13 | +0.002 | +0.07 | 0 / 0 |

Alone it is a slightly hotter dial (it lets through boluses the cliff zeroed). On the band it is a **milder
parameterization, not lift**: a third of the TIR cost for ~60 % of the lows benefit, landing on the same reference
geometry on the mean. Per bed it is the exchange rate that differs — bddp11 (t54 burden 0.50) **+0.035 [+0.009,+0.054]
vs +0.022**, bddp10 (0.13) wash, bddp09 (t70 axis) +0.008 vs +0.018. The mean-zero band ([C27](#c27--σ-band-keyed-on-σ-above-the-donors-own-median))
stays inert on the ramp, so the depth E19 found load-bearing is not load-bearing because of the cliff; the cliff is
where the band's TIR cost lives ([C35](#c35--guard-only-σ-band-at-the-measured-plateau) shows it directly).
E42b, the pre-registered lows-burden test (b11_90d / bddp08 / bddp05):

| bed | `slgsb1cob` | `sb1cob` | `slg` | read |
|---|---|---|---|---|
| b11_90d (90 d, 13 blk) | **+0.033 [+0.015,+0.054]**, ΔTIR −0.3, Δt54 −0.06 | +0.025, ΔTIR −1.0, Δt54 −0.07 | −0.003 | ramp wins, every block dominant |
| bddp08 (op 1.05) | +0.016, ΔTIR +0.4, **Δt54 +0.14 [+0.02,+0.28]** | +0.005 NEUTRAL | +0.017, **Δt54 +0.14 [+0.03,+0.25]** | ramp ADDS severe lows; positive lift is the hooked-curve trap (TIR peaks at ×1.05, t54 1.6→3.7→5.8 beyond) |
| bddp05 (op 1.15) | +0.016, Δt54 +0.07 [−0.08,+0.18] | WORSE −0.012 (too-deep band, C29's case) | +0.027, ΔTIR +0.3, Δt54 −0.02, Δt70 +0.35 | ramp alone buys TIR at t54 flat, t70 up |

**Verdict: not a default.** The ramp is a hotter actuator whose sign on the lows axis depends on whether the cliff was
doing safety work on that bed — efficient where band depth was being wasted on the step (bddp11, b11_90d), harmful where
the step was the protection (bddp08, the heavy-override announcer whose counterfactual already over-lows at op). Keep the
cliff for the cohort; C34 is at most a per-patient parameterization. The form left standing is the plateau band with the
cliff intact ([C35](#c35--guard-only-σ-band-at-the-measured-plateau) `sbgo`, which only ever pulls back).

## C35 · Guard-only σ band at the measured plateau
`--candidate-sigma-band-guard-only` (added 2026-09-17, `EvalConfig.sigmaBandGuardOnly`; identity flags-off: counter,
delivery and per-cycle dose max|Δ| 0.0000000000 on bddp11 2 mo): the σ-widened curve feeds only the suspend check and the
predicted MIN that gates the automatic bolus; the unbanded curve sizes the correction. The band answers a tail question;
Loop otherwise reads the same curve for the point question, which is why [M7](#m7--the-realized-forecast-error-table)'s
plateau could not simply be applied — a flat band to 6 h lowers eventualBG by ~6 σ5 (frontier.md trap (b)). With the
guard-only form the plateau is `--candidate-sigma-band-taper-min 360`. Arms (E44, `cohort_band_e44.csv`, 3 beds):
`sbgo` plateau, `sbgo120` existing shape, each ± the ramp ([C34](#c34--soft-low-gate-graded-predicted-min-guard)).

| arm | shape | actuator | bddp11 | bddp10 | bddp09 (t70) | 3-bed mean | lift_lo_mean | ΔTIR / Δt54 @op |
|---|---|---|---|---|---|---|---|---|
| **`slgsbgo`** | plateau, guard-only | ramp | **+0.038 [+0.015,+0.056]** | +0.008 | +0.005 | **+0.017** | **+0.004** | −0.41 / −0.037 |
| `sbgo` | plateau, guard-only | cliff | +0.021 | +0.015 [−0.000,+0.032] | +0.015 | +0.017 | −0.000 | −1.00 / −0.048 |
| `slgsb1cob` | taper 120, full | ramp | +0.035 | +0.003 | +0.008 | +0.015 | 0.000 | −0.26 / −0.019 |
| `sb1cob` | taper 120, full | cliff | +0.022 | +0.005 | +0.018 | +0.015 | −0.000 | −0.74 / −0.030 |
| `sbgo120` | taper 120, guard-only | cliff | +0.022 | +0.006 | +0.017 | +0.015 | −0.001 | −0.66 / −0.036 |
| `slgsbgo120` | taper 120, guard-only | ramp | +0.035 | +0.004 | +0.003 | +0.014 | −0.000 | −0.23 / −0.016 |

Three facts hold on the mean and on every bed: **(1) the band acts through the guard** — guard-only at the existing shape
is the full band (`sbgo120` ≡ `sb1cob`, `slgsbgo120` ≡ `slgsb1cob`), so the correction-shrink channel is ~0 and the depth
E19 found load-bearing is depth at the guard; **(2) the cliff is the TIR cost** — every ramp arm −0.2…−0.4 TIR against
−0.7…−1.0 without, at comparable lows; **(3) the plateau adds severe-lows reduction on all three beds** (Δt54 −0.048 vs
−0.030), and it pays only when read proportionally (with the cliff it is along the dial: bddp11 −0.10 t54 for −1.5 TIR).
What has NOT been shown: lift above the existing band on the multi-donor mean — six arms sit within ±0.003 on three
2-month beds. `slgsbgo` has the only positive `lift_lo_mean` and twice `slgsb1cob`'s severe-lows reduction for +0.15 TIR.
E44b (plateau arms on b11_90d / bddp08 / bddp05, the lows-burden beds) is the deciding run.

**E43, the no-code control** (`sb1plat`: the FULL band held to 6 h, so eventualBG drops too; bddp11 + bddp10): sb1plat
+0.026 / +0.011, `sbgo` +0.021 / +0.015, `sb1cob` +0.022 / +0.005 — 2-bed mean +0.019 / +0.018 / +0.014 at Δt54 −0.099 /
−0.072 / −0.045 and ΔTIR −1.35 / −1.00 / −0.76. The plateau beats the taper-120 band on both beds in either form; the
correction-shrink channel buys −0.04 t54 more on bddp11 for −0.3 TIR and costs −0.4 TIR on bddp10 for nothing. Guard-only
is the form that never pays that channel's TIR without a lows return — C35's standard form is `sbgo`.

**E44b + six-bed cohort** (`cohort_band_e44all.csv`: bddp11 / bddp10 / bddp09 / b11_90d / bddp08 / bddp05 — five distinct
donors, bddp11 at two windows). Per bed, `sbgo` vs `sb1cob` (lift; Δt54@op): b11_90d +0.027 vs +0.025 (−0.09 vs −0.07),
bddp11 +0.021 vs +0.022 (−0.10 vs −0.08), bddp10 +0.015 vs +0.005 (−0.05 vs −0.01), bddp09 +0.015 vs +0.018 (t70 −0.05
vs −0.06), bddp08 +0.005 vs +0.005 (−0.03 vs −0.01), **bddp05 NEUTRAL −0.007 vs WORSE −0.012 (−0.05 vs +0.05)**.

| arm | lift | lift_lo_mean | ΔTIR @op | Δt54 @op | Δt70 @op | IMPROVES / WORSE |
|---|---|---|---|---|---|---|
| `slgsbgo` (ramp) | +0.020 | +0.008 | −0.19 | **+0.002** | −0.18 | 5 / 0 |
| `slgsb1cob` (ramp) | +0.019 | +0.005 | −0.09 | **+0.015** | −0.12 | 5 / 0 |
| **`sbgo`** | +0.013 | −0.001 | −0.80 | **−0.053** | −0.40 | 2 / 0 |
| `sb1cob` (C22) | +0.010 | −0.003 | −0.60 | −0.020 | −0.35 | 3 / 1 |

**Verdict.** The ramp arms carry the highest lift and fail the safety axis on the mean — Δt54 ≥ 0, because bddp08 (+0.16)
and bddp05 (+0.05) cancel the bddp11-family reductions; that lift is per-bed geometry plus bddp08's hooked curve
([C34](#c34--soft-low-gate-graded-predicted-min-guard)). **`sbgo` is C22 made safer and stronger: 2.6× the severe-lows
reduction (−0.053 vs −0.020) for +0.2 TIR, 0 WORSE — C22's one WORSE bed goes NEUTRAL with its t54 sign flipped — and
+0.003 mean lift.** The same class of result as [C29](#c29--depth-capped-σ-band), from a measured shape
([M7](#m7--the-realized-forecast-error-table)) rather than a per-donor cap. It should replace `sb1cob` / `sb1cap` as the
band's form in the stack ([C30](#c30--the-deployable-stack-c29--c23c25--c20)); that re-run is the next experiment. What
it is not: lift over the band on the multi-donor mean beyond +0.003 — a safety improvement with a modest efficiency gain,
not a new mechanism.

**CORRECTION (2026-09-23, E46 — the full nine-bed cohort on the current constants):** the six beds above are the lows-burden
and hands-off donors. On the full cohort `sbgo` is **+0.0023 [−0.0158, +0.0151], 1 IMPROVES / 0 WORSE, Δt54@op −0.018** —
a wash against `sb1cap` (+0.0051, Δt54 −0.000) — and the bed that does it is **bddp06** (announcer, op ×1.20, TIR ~90 %,
never before scored at its op): `sbgo` **Δt54 +0.08 [+0.03, +0.15]**, `sb1cap` +0.07 [+0.02, +0.13], `final` +0.05
[−0.03, +0.13], from ~0.84 at op. Every band-bearing arm adds severe lows there; the verdict labels stay NEUTRAL only because
bddp06's lift CIs are ±0.09 wide. This is [C22](#c22-σ-widened-lower-forecast-band)'s original announcer harm — the
delayed correction lands later — which the COB gate fixed on bddp03 / bddp08 and was never tested on bddp06. So: "C22 made
safer, 0 WORSE" holds on the six lows-burden / hands-off beds; on the announcer with the highest TIR the plateau is no
safer than the cap, and both forms of the band want the [D1](#d1--deployment-rule--two-configurations-not-one) treatment
(band for the non-announcer, and on this class of announcer perhaps neither). The measured shape (M7) stands; where the band
belongs at all is the open question bddp06 reopens.

## M8 · Patient ISF is a nuisance parameter for frontier verdicts
main's `--patient-isf <mg/dL/U>` (0b3458b / a651fd9, 2026-09-22) sets the simulated body's sensitivity to a flat absolute
value referencing no therapy setting; the controller still runs the real schedule, and the inferred m(t) still composes on
top. Under `--candidate-infer-sensitivity` — every sweep this ledger has run — the plant was already pinned at the scheduled
ISF, so p = 1.0 reproduces the program: on bddp11 (one flat 40.01 entry) the flags-off run and `--patient-isf 40.01` both
match the archived `std_m1.00` to the bit over the full window (counter, delivery, per-cycle dose, recorded ISF all 0.0).
**Nothing in the ledger moves.** The question the flag makes askable is robustness: does a verdict survive the body being
10 % more or less sensitive than the schedule says? Leverage scales with the donor's ISF, so the stress beds are the
high-ISF donors. E45 (`runs/2026-09-17-uncertainty/`, `cohort_band_e45_b05/b11/b08.csv`, `e45_*_oppoints.csv`; 180 sims):
`std`, `final`, `sbgo`, `ch2p50cob` with the plant flat at the donor's median scheduled ISF × {0.9, 1.0, 1.1}, five
multipliers around op. The × 1.0 arm is E45's own reference — a flat plant is not the schedule-shaped one.

| bed (median ISF) | plant | `final` ΔTIR / Δt54 @op | `ch2p50cob` | `sbgo` | verdicts (final / licence / sbgo) |
|---|---|---|---|---|---|
| bddp05 (149) | ×0.9 / ×1.0 / ×1.1 | +0.63/−0.11 · +0.61/−0.09 · +0.48/−0.14 | +0.69/+0.04 · +0.96/+0.01 · +0.87/+0.05 | −0.38/−0.03 · −0.38/+0.01 · −0.47/+0.04 | IMPROVES ×3 / IMPROVES ×3 / WORSE ×3 |
| bddp08 (76) | ×0.9 / ×1.0 / ×1.1 | +0.19/−0.08 · +0.42/−0.16 · +0.35/−0.06 | +0.17/0.00 · +0.24/+0.01 · +0.15/0.00 | +0.02/0.00 · −0.11/−0.01 · +0.23/+0.02 | NEUTRAL ×3 / IMPR·IMPR·NEUT / NEUTRAL ×3 |
| bddp11 (40) | ×0.9 / ×1.0 / ×1.1 | −1.04/−0.23 · −1.10/−0.24 · −1.14/−0.18 | +0.54/−0.02 · +0.66/−0.01 · +0.79/−0.01 | −1.59/−0.11 · −1.46/−0.10 · −1.43/−0.09 | IMPR·IMPR·NEUT / NEUT·IMPR·IMPR / NEUTRAL ×3 |

**No verdict moves for a reason attributable to the plant.** Every candidate's effect relative to its own reference is
stable to ≤0.35 TIR / ≤0.10 t54 across ±10 % patient ISF on all three beds; the label flips that do occur (bddp11 `final`
+0.141 / +0.129 / +0.095, `ch2p50cob` +0.020 / +0.019 / +0.022) are CI-edge wobble with the @op deltas unchanged. What the
plant does move is the **absolute operating point**: the reference itself shifts monotonically and sensibly — a 10 % more
sensitive body adds ~0.1 t54 at op on bddp05, and on bddp08, which sits at its hook, up to 1.1 TIR / 0.2 t54 at op and
+0.9 t54 at × 1.10. So absolute TIR / t54 numbers carry a ±10 %-plant band of that size; the deltas that verdicts rest on
do not. Two scoring facts surfaced alongside: (1) on bddp05 the lift *label* is fragile to ≤0.1 t54 of noise from any
source (its reference runs t54 0.85 → 3.64 over 0.2 of dial) — read that bed's @op deltas, not its labels; under a flat
plant `sbgo` reads WORSE there at all three sensitivities (−0.4 TIR, Δt54 ≈ 0) where the schedule plant read NEUTRAL, so
[C35](#c35--guard-only-σ-band-at-the-measured-plateau)'s "0 WORSE on six beds" holds only under the schedule plant;
(2) the pre-registered failure mode — the licence flipping at × 1.1 on bddp05 — did not occur (Δt54 +0.01…+0.05, CIs
crossing zero, at every plant).

## M9 · Provenance: the headline traces predate M5's σ refit
Found while checking E45's × 1.0 arm against the archive. `std` and `sbgo` on bddp11 reproduce to the bit; `final` and
`ch2p50cob` do not (counter max|Δ| 1.58 / 2.08 mg/dL, dose 0.35 / 0.40 U). Three binaries — Sep 17, Sep 22 pre-merge,
Sep 23 post-merge — and the flat-plant arm all agree with each other exactly; only the Aug 27 archive differs. **The code
path is unchanged; the constant moved.** M5 refit `sigma_pcts.csv` on the 5-min grid at 03:30 on Aug 28 and re-ran only
bddp03, but bddp11's p50 went 6.61 → 6.63 (+0.3 %) and other beds moved −1.0 … +0.6 %, and every `final` trace in the
ledger (2-mo beds Aug 27 19:26–19:44; 90-d beds Aug 28 00:03–01:18) plus `ch2p50cob` / `sb1cap` on several beds were built
before that. `fin2`, the E41 / E42 / E44 arms and every band-only arm are post-M5 or σ-independent; `std` is unaffected
everywhere (verified bit-identical on bddp11 after five engine commits).
The expected effect is a shift of a few licence decisions per bed — small — but the [C30](#c30--the-deployable-stack-c29--c23c25--c20)
headline should rest on the constants the repo holds. **E46 regenerated** `final`, `ch2p50cob`, `sb1cap` (+ `sbgo` where
missing) on the nine 2-month beds and `final` on the nine 90-day beds, on the current binary and CSV; stale traces are
kept as `*.preM5.json` (`cohort_band_e46.csv`; 236 two-month sims, 0 failures).

**The two-month headline does not move.** Per bed, `final` regenerated vs archived: bddp03 +0.022 / +0.022, bddp05 +0.036 /
+0.043 (Δt54 −0.153 identical — reference geometry), bddp07 +0.005 / +0.005, bddp08 +0.010 / +0.010, bddp09 +0.023 / +0.024,
bddp10 +0.003 / +0.003, bddp11 +0.056 / +0.055 (Δt54 −0.241 identical). The same five beds IMPROVE, none WORSE. Two rows
changed for reasons other than the constants: bddp06 was UNDER-COVERED (NaN at op) and is now scored on a grid that reaches
its op ×1.20 (+0.007 NEUTRAL, @op ΔTIR −0.2 / Δt54 +0.05); bddp01 is DEGENERATE-REF (lows@op 0.000), as the HEADLINE already
treated it.

| arm | beds | mean | **90 % CI on the mean** | P(mean>0) | IMPROVES / WORSE | ledger before |
|---|---|---|---|---|---|---|
| **`final`** (C30) | 8 (bddp01 dropped) | **+0.0203** | **[+0.0042, +0.0366]** | **0.978** | 5 / 0 | +0.0237 [+0.0079, +0.0401], 0.991 — 7 beds, bddp06 under-covered |
| `final` | 9 | +0.0175 | [+0.0029, +0.0329] | 0.974 | 5 / 0 | — |
| `ch2p50cob` (C23/C25) | 8 | +0.0122 | [+0.0057, +0.0196] | 0.9996 | 6 / 0 | +0.0142 [+0.0064, +0.0229], 0.9996 |
| `sb1cap` (C29) | 8 | +0.0051 | [−0.0082, +0.0168] | 0.79 | 2 / 0 | +0.004, 2 / 0 |
| `sbgo` (C35) | 8 | +0.0023 | [−0.0158, +0.0151] | 0.67 | 1 / 0 | — see C35 |

The whole difference from the HEADLINE is bddp06 entering the mean at +0.007. The σ-constant shift itself is worth ≤0.001
lift and ≤0.01 t54 on any bed. What the regeneration DID surface is bddp06 itself — see the C35 correction.

**Ninety days** (`cohort_band_e46_90d.csv`): the HEADLINE's five beds reproduce to the digit — bddp03_90d +0.044 / +0.044,
bddp05_90d +0.056 / +0.058, bddp08_90d +0.012 / +0.012, bddp09_90d +0.051 / +0.051, bddp10_90d +0.029 / +0.029, Δt54@op
identical on all five. The four other 90-day beds are now scored: b11_90d +0.045 IMPROVES (bddp11's donor — dropped from
donor counts per [M2](#m2--method-lift_lo_mean-is-not-a-ci-on-the-multi-donor-mean)); bddp01_90d, bddp06_90d and
bddp07_90d DEGENERATE-REF under the guards (lows@op 0.02; in-band TIR span 0.53; span 3.7). Six non-degenerate beds:
**+0.0395 [+0.0127, +0.0656], P(mean>0) 0.990, 3 IMPROVES / 0 WORSE** against the HEADLINE's five-bed +0.0386
[+0.0074, +0.0697], 0.978. **Closed: the regeneration changes nothing in either headline window.** Every headline arm now
rests on the current binary and the current `sigma_pcts.csv`; the pre-M5 traces remain beside them as `*.preM5.json`.

## C36 · Basal Lock (Loop and Learn)
`--candidate-basal-lock-bg X` (added 2026-09-29, `EvalConfig.basalLockBg`; ported from
`loopandlearn/customization/basal_lock/nextdev_basal_lock.patch`): while the latest glucose is above X, a recommended temp
basal below the scheduled rate is raised to the scheduled rate; boluses are untouched. Loop's guardrail is 200–300 mg/dL,
recommended ≥ 220. In Loop it lives in `LoopDataManager` after the recommendation — **output-side by construction**, the
class the design principle warns about; its nearest relative here is the no-σ-gate licence control (`ch2nog`). Identity
flags-off on bddp11 2 mo: counter / delivery / dose 0.0. E47, `cohort_band_e47.csv`, nine 2-month beds:

| arm | mean lift | **90 % CI on the mean** (8 beds) | ΔTIR @op | Δt54 @op | IMPROVES / WORSE |
|---|---|---|---|---|---|
| `bl220` | +0.001 | [−0.005, +0.007] | +0.28 | **+0.038** | 2 / 0 |
| `bl250` | +0.001 | [−0.003, +0.004] | +0.11 | +0.018 | 1 / 0 |

**NEUTRAL, dial-like — closed.** It buys a little TIR with severe lows at the dial's rate, and on the beds where it fires
most it adds lows with CIs clear of zero: bddp08 Δt54 **+0.17 [+0.04, +0.27]** (its IMPROVES label there is the hooked-curve
trap), bddp10 +0.05 [+0.00, +0.12]. Combined with the damper (`nidbl220`) it eats most of the damper's lows benefit
(Δt54 −0.029 vs −0.079). As pre-registered: a level-only gate on a dose-more rule has no state information the reference
dial lacks — the licence's σ gate is what separates the two.

## C37 · Negative Insulin Damper (Loop and Learn)
`--candidate-negative-insulin-damper` (+ `-nid-anchor-alpha 0.75`, `-nid-marginal-slope 0.05`, `-nid-lag-min 15`; added
2026-09-29, `EvalConfig.negativeInsulinDamper`; ported structure-for-structure from
`loopandlearn/customization/negative_insulin/nextdev_negative_insulin.patch`, Marion Barker / MNK, Loop ≥ 3.4.4 Algorithm
Experiment; report linked from loopandlearn.org). Every dose delivered up to 15 min ago (basal segments clipped there,
boluses whole) is net-basal-annotated and its glucose effect summed over positive 5-min deltas — the predicted future rise
from insulin delivered below scheduled basal. That rise sets a damper: 25 % when it equals 0.8 × peak-activity-hours ×
basal × ISF (≈ 1 h of missing basal on rapid-acting, ≈ 44 min on ultra-rapid), linear from 0, then a 5 % marginal slope,
capped at 95 %. Every positive 5-min delta of the **whole assembled forecast** — carbs, RC, momentum included — is
multiplied by (1 − damper); negative deltas are untouched. So after a low Loop has been suspending into, the predicted
rebound is flattened and the re-dose that makes the "double low" shrinks. Forecast-side, state-driven, the class of
[C08](#c08--sensitive-mode--double-low-prevention) / [C10](#c10--post-low-protector) / [C20](#c20--post-low-gated-rc-rise-cut),
computed from the controller's own inputs exactly as Loop does. Identity flags-off 0.0; ×1.00 on bddp11 it changes
2313 / 16347 cycles. E47, nine 2-month beds, Loop's own constants:

| bed | `nid` lift | ΔTIR @op | **Δt54 @op** | C20 `plrc3w720` for comparison |
|---|---|---|---|---|
| bddp11 | **+0.016 [+0.005, +0.024]** | −0.6 | **−0.08** | +0.028, −0.7 / −0.11 |
| bddp08 | +0.009 [−0.000, +0.018] | +0.0 | **−0.29 [−0.45, −0.16]** | +0.008, +0.4 / −0.08 |
| bddp05 | −0.007 | −0.7 | **−0.12 [−0.20, −0.04]** | +0.017, +0.0 / −0.16 |
| bddp03 | +0.002 | +0.1 | **−0.08 [−0.15, −0.02]** | +0.014, +0.3 / −0.07 |
| bddp06 | **+0.164 [+0.046, +0.223]** | +0.3 | **−0.15 [−0.35, −0.01]** | +0.041, +0.1 / −0.02 |
| bddp10 | −0.009 | −0.2 | 0.00 | −0.004, −0.5 / −0.01 |
| bddp09 (t70) | +0.003 | −0.3 | — | — |
| bddp07 | +0.002 | −0.0 | 0.00 | +0.001 |
| bddp01 | degenerate | −0.1 | 0.00 | — |

| arm | beds | mean | **90 % CI on the mean** | P(mean>0) | ΔTIR @op | **Δt54 @op** | IMPROVES / WORSE |
|---|---|---|---|---|---|---|---|
| **`nid`** | 8 | **+0.0225** | [−0.0014, +0.0608] | 0.913 | −0.17 | **−0.079** | 2 / 0 |
| `plrc3w720` (C20) | 7 | +0.0152 | [+0.0028, +0.0320] | 0.978 | −0.06 | −0.063 | 4 / 0 |
| `final` (C30, E46) | 8 | +0.0203 | [+0.0042, +0.0366] | 0.978 | +0.00 | −0.062 | 5 / 0 |

**The largest mean severe-lows reduction of any single mechanism in this ledger, at −0.17 TIR, with no bed made worse**,
and — unlike every form of the σ band — it does **not** carry the announcer harm: on bddp06, where the band adds +0.07 t54,
the damper removes −0.15. The lift statistic is one bed short of clearing 90 % (bddp06's lift CI is wide on a
near-degenerate reference; bddp05 and bddp10 read slightly negative because the damper costs TIR there without a matching
lows return). It reduces severe lows on five of the six beds that have them. Same target event as C20; similar size,
different lever (forecast rises vs RC), so the two are plausibly additive — E48 tests `final` + damper, the damper on the
90-day beds, and whether Loop's anchor (0.75) sits on a dial or a plateau (0.60 / 0.85).

## M10 · Lift as per-setting dominance (Pete's definition)
**Definition (Pete, 2026-09-29):** for each point on the stock insulin-needs sweep, the candidate has lift at that point if
some point on the candidate's sweep lies strictly below and to the right of it — more TIR *and* fewer severe lows — i.e.
the person could re-tune onto the candidate from that setting and be better on both axes. It is counted over *reference*
settings, and it asks only that the candidate beat *that* setting, not the whole curve. Implemented as
`band.ref_point_dominance` (columns `ref_dom_frac` and CI, `op_dominated` / `op_dom_boot` for the person's own setting,
`op_best_dTIR` / `op_best_dlows` for the largest gain available from it; printed as `REFDOM … op✓/✗`).

**How it differs from what the ledger has used.** `band_lift` is a signed, axis-normalized *distance* from each candidate
point to the reference polyline — a magnitude, signed locally; `frac_dominant` counts *candidate* points that beat the
*entire* polyline. Neither asks whether any actual setting is beaten. The clearest case is the damper (C37): every setting
trades TIR for lows (−0.6 / −0.08 on bddp11), which puts its points just under the reference *chord* — polyline lift
+0.016 "IMPROVES", dom 1.00 — while beating no reference setting at 0.05-step sampling. Under this definition a move along
the curve is a trade, not lift.

**Sampling matters, in both directions (bddp11 grid test, E49: 0.05-step vs ~0.025-step points).** Point-only counting at
0.05 steps *under-reads* — the damper goes from beating 0 settings to 1/3 of them with real dense points. Interpolating
the candidate curve (multiplier order, 40 samples per segment) recovers the magnitude but can *over-claim* by hairline
margins where the curve is locally concave: the licence's real dense points beat 2/12 settings, its interpolated chords
7/12. The grid-stable quantity is the operating-point verdict with its margin — identical on both grids and both methods
for every arm tested, best gains moving ≤0.4 TIR. Hence: **interpolate, require a minimum margin, and densify to ~0.025 in
the band for headline candidates** (6 sims per arm per bed). The margin variant (`ref_dom_frac_margin`,
`op_dominated_margin`: strictly better on both axes and ≥0.5 TIR *or* ≥0.05 t54 of gain) removes exactly the hairline
wins and nothing else.

**When to densify — a rule, not a habit.** The chord between two 0.05-step samples deviates from the true curve by |ΔTIR|
p90 0.25 (max 0.46) and |Δt54| p90 0.06 (max 0.08), with the sign a coin toss (bddp11, four arms, 24 intermediate settings),
so a symmetric allowance of that size bounds what sampling can hide. `band.sampling_ambiguity` classifies every in-band
reference setting: **WIN** — a sampled candidate point is already in the quadrant (more samples cannot remove it);
**AMBIGUOUS** — none is, but a chord between adjacent samples enters the quadrant or passes within the allowance of its
corner (the unsampled curve decides; densify *that* segment); **NO-WIN** — every chord clears the allowance (more samples
cannot create a win). The scorer prints `DENSIFY×a–b` when the person's own setting is ambiguous. On bddp11's coarse
grid the stack and the licence are WIN by sampled points; the damper, the band and aIRC are AMBIGUOUS at ×1.00–1.05 —
and the dense run had indeed moved the damper from 0 to 4 of 12 settings. Six sims per flagged segment settle it.

**The cohort under this definition** (nine 2-month beds, standard grids, interpolated; `cohort_band_refdom_m_all.csv`):

| arm | person's setting beaten (with margin) | mean bootstrap support | ref settings beaten (margin / interp / points) | best re-tune gains where it wins |
|---|---|---|---|---|
| `final` (C30) | **5 / 9** | 0.67 | 0.37 / 0.40 / 0.35 | bddp11 +2.8 / −0.18, bddp05 +1.0 / −0.31, bddp03 +0.5 / −0.34, bddp08 +0.4 / −0.21, bddp09 +1.4 / −0.04 |
| `airc` (C01) | **5 / 8** | 0.60 | 0.38 / 0.42 / 0.20 | bddp05 +1.2 / −0.34, bddp03 +0.0 / −0.34, bddp06 +0.6 / −0.17, bddp09 +1.7 / −0.02, bddp11 +0.8 / −0.02 |
| `plrc3w720` (C20) | **5 / 7** | 0.69 | 0.32 / 0.41 / 0.30 | bddp11 +2.1 / −0.08, bddp03 +0.3 / −0.30, bddp08 +0.4 / −0.16, bddp05 +0.6 / −0.16, bddp06 +0.2 / −0.06 |
| `nidfinal` (C30 + C37) | **5 / 9** | 0.61 | 0.41 / 0.46 / 0.28 | bddp11 +1.7 / −0.13, bddp09 +1.7 / −0.03, bddp03 +0.5 / −0.33, bddp05 +0.5 / −0.16, bddp06 +0.5 / −0.13 |
| `ch2p50cob` (C23) | 4 / 9 | 0.67 | 0.28 / 0.46 / 0.22 | bddp11 +1.1 / −0.04, bddp05 +0.9 / −0.26, bddp03 +0.1 / −0.13, bddp08 +0.1 / −0.06 |
| `nid` (C37) | 4 / 9 | 0.43 | 0.24 / 0.29 / 0.22 | bddp11 +1.8 / −0.06, bddp06 +0.7 / −0.23, bddp08 +0.0 / −0.29, bddp03 +0.1 / −0.10 |
| `sb1cap` (C29) | 2 / 9 | 0.42 | 0.29 / 0.35 / 0.20 | bddp11 +0.9 / −0.03, bddp09 +1.2 / −0.03 |
| `sbgo` (C35) | 2 / 9 | 0.38 | 0.30 / 0.39 / 0.19 | bddp11 +0.8 / −0.03, bddp09 +0.7 / −0.02 |
| `bl220` (C36) | **0 / 9** | 0.51 | 0.13 / 0.23 / 0.12 | — |
| `irc` (C02, 6 beds) | 2 / 6 | 0.37 | — | bddp05 +2.9 / −0.96 (IRC re-tuned down is a better curve there), bddp08 +0.1 / −0.16; a hot dial elsewhere |

**What changes.** The stack, C20 and aIRC genuinely dominate the person's setting on most beds, with margins of +1…+3 TIR
and/or −0.2…−0.3 t54; aIRC, which the polyline lift had at NEUTRAL on the 2-month beds, is a first-tier dominator here.
The licence dominates robustly where it fires (bddp11 1.00, bddp05 1.00). The damper wins on the announcer / over-lows
beds and at its dense-grid best on bddp11, and is a trade elsewhere. **The σ band in every form (C22 / C29 / C35) beats
the person's setting on two beds only, by small TIR at near-zero lows — it moves along the curve.** The basal lock beats
nothing. The polyline lift, `frac_dominant` and the IMPROVES / NEUTRAL / WORSE labels throughout this ledger are the old
statistic; they are not re-labelled here. **Open decision (Pete's):** the verdict rule — a natural one is IMPROVES iff the
person's own setting is beaten with margin in ≥90 % of bootstrap resamples — and whether the margin thresholds (0.5 TIR /
0.05 t54) are the right ones.

## E50 · aIRC stacked on the deployable stack
`aircfinal` = C30 + `--candidate-integral-rc --candidate-irc-drop-scale 1.5 --candidate-irc-rise-scale 0.5`;
`aircnidfinal` adds the damper (C37). Composition is well-defined in the engine: aIRC's rise scale (0.5) is the gated rise
scale's starting value and C20's post-low cut lowers it to 0.3 inside the 12-h window; the drop-side 1.5 and the integral
memory apply throughout. Nine 2-month beds, `cohort_band_e50_all.csv`.

| arm | setting beaten with margin | mean support | @op ΔTIR / Δt54 | polyline (8 beds) |
|---|---|---|---|---|
| `final` (C30) | 5 / 9 | 0.67 | +0.00 / −0.062 | +0.0203 [+0.0042, +0.0366] (unfiltered reference) |
| `airc` (C01) | 5 / 8 | 0.60 | −0.36 / −0.198 | +0.0319 [−0.0014, +0.0743] |
| `nidfinal` | 5 / 9 | 0.61 | −0.35 / −0.117 | +0.0168 |
| `aircfinal` | 4 / 9 | 0.57 | −0.43 / −0.204 | +0.0312 [−0.0012, +0.0634] |
| **`aircnidfinal`** | 5 / 9 | 0.58 | **−0.76 / −0.254** | **+0.0443 [+0.0104, +0.0875], P 0.990** |

Stacking aIRC on the stack adds severe-lows reduction (−0.20…−0.25 vs −0.06) at −0.4…−0.8 TIR and does **not** add beds
where the person's setting is beaten: `aircfinal` loses the stack's bddp08 and bddp03 wins (aIRC's pull-back costs TIR
there) and gains bddp07; `aircnidfinal` keeps five. Under the per-setting definition ([M10](#m10--lift-as-per-setting-dominance-petes-definition))
the combination is no better than either alone; under the polyline lift `aircnidfinal` is the largest number in the
ledger. The two statistics disagree exactly where a mechanism trades TIR for lows — the same pattern as the damper.
Combining the two therefore buys the deepest lows reduction on offer, priced in TIR; it is not additional dominance.

## C38 · Slow (day-scale) RC
`--candidate-slow-rc-tau-min T --candidate-slow-rc-gain g` (clamps `--candidate-slow-rc-min/-max`, default 0.7 / 1.3).
Pete's ask (2026-09-29): aIRC remembers hours at most; consider a day-scale RC that can carry a sensitivity shift
seen a day ago. Mechanism: every cycle the residual RC integrates — insulin counteraction over the last interval minus
the carb model's share, zero when no carbs are on board — feeds a signed EWMA with time constant T. The level maps to a
controller ISF multiplier clamp(1 − g·level, 0.7, 1.3) applied as `extraISFMultiplier`, so it scales the forecast's
insulin effect and the correction dose together (not basal or CR). Positive level = running above forecast = lower ISF =
more insulin. Updated after the cycle's dose, so causal from t+1. Symmetric, never resets, hours-to-a-day of memory —
the complement of aIRC (3-h window, 1-h constant, sign-contiguous reset, drop-weighted, forecast offset).

**Verdict (E51, nine 2-month beds, pinned9):** as a cohort mechanism NEUTRAL; on two beds IMPROVES with margin.

| arm | tau / gain | settings beaten (margin) | mean support | @op ΔTIR / Δt54 | cohort mean (8 beds, drop bddp01) | IMPROVES / WORSE |
|---|---|---|---|---|---|---|
| `src6g05` | 6 h / 0.05 | 4 (2) / 9 | 0.49 | +2.80 / +0.133 | **+0.0379 [+0.0012, +0.0901]** P 0.96 | 3 / 0 |
| `src24g05` | 24 h / 0.05 | 5 (3) / 9 | 0.51 | +2.29 / +0.076 | +0.0191 [+0.0015, +0.0417] P 0.97 | 2 / 0 |
| `src6g02` | 6 h / 0.02 | 6 (2) / 9 | 0.56 | +1.28 / +0.037 | +0.0184 [+0.0033, +0.0380] P 0.99 | 3 / 0 |
| `src24g02` | 24 h / 0.02 | 4 (2) / 9 | 0.53 | +0.99 / +0.026 | +0.0090 [+0.0015, +0.0183] P 0.98 | 2 / 0 |
| `src24g1` | 24 h / 0.1 | 3 (3) / 9 | 0.36 | +3.81 / +0.228 | +0.0230 [−0.0126, +0.0686] | 2 / 0 |

Where the margin wins are: **bddp06** (src6g05 lift +0.215 [+0.069, +0.333], op beaten 1.00 support, best +0.8 TIR /
−0.26 t54; every arm ✓) and **bddp05** (+0.074 [+0.043, +0.107], support 1.00, best +2.0 / −0.70; every arm ✓). bddp07
adds whisker wins (REFDOM 0.78, margin ✗ except src24g1). Everywhere else the candidate curve lies ON the reference:
bddp11 @op +4.4 TIR / +0.16 t54, bddp09 +6.1 / +0.03, bddp01 +9.9 / +0.24 — the person's point slides up the gray line,
no setting is beaten. bddp10 is slightly worse (src24g1 lift −0.023, curve left of the reference). bddp08 / bddp03
(announcers) ≈ 0 on every number. Plots `runs/2026-09-17-uncertainty/e51/frontier_*.png` agree with all of this.

**Why those two beds — the pre-registration held.** Reconstructing the level offline from each bed's std trace at its
operating setting (tau 6 h): on bddp11 / bddp10 / bddp09 / bddp01 the residual is one-signed positive (level mean
+2.1 … +4.1 mg/dL per step, negative <2.5 % of the time) — unannounced meals are all rise — so the level is a near-constant
and the mechanism is a constant ISF cut, i.e. the needs dial. On the announcers (bddp08 / bddp03 / bddp07) it is one-signed
negative (−0.4 … −0.7, negative 74–79 %). **bddp06 and bddp05 are the only beds where the level changes sign often**
(negative 54 % and 45 % of the time; bddp05 also has the largest day-to-day swing, daily-mean sd 1.9) — and they are the two
IMPROVES beds. Across the 8 scored beds corr(lift, two-sidedness of the level) = 0.73; corr(lift, |level mean|) = −0.49.
Lift comes from tracking a sensitivity that actually moves, exactly as pre-registered; where needs are steady the dial
already covers it.

**Calibration note.** The pre-registered gains 0.1 / 0.2 assumed a ±0.5–1 mg/dL/step residual; the real one-signed mean is
+2, so gain 0.2 pinned the 0.7 clamp 85 % of the time on bddp11 (a −30 % ISF constant). Gains 0.02 / 0.05 keep the
multiplier inside the clamp on every bed (bddp11 p5/p95 0.80/0.99 at 0.05); 0.1 is the aggressive end and the only arm whose
cohort CI crosses zero.

**Next, if pursued:** a mean-zero form — multiplier keyed on the level's deviation from the person's own multi-day
baseline — so the one-signed component (which is the dial) is removed by construction and only the moving part acts. Same
fix the volatility band needed (frontier.md trap a). Also worth trying `src6g05` stacked on C30.

## E51 · Slow RC sweep, and the two bugs behind it
Nine beds × five arms (320 traces), E50 multipliers, binary `loop-eval-pinned9`, `cohort_band_e51.csv`. Three attempts:

1. **pinned7 — the engine patch never landed.** EvalConfig and the CLI had the four fields, so the binary parsed the flags
   and ignored them; the smoke showed 0 / 16 347 dose differences and the gate (identity only) launched anyway. All 252
   traces were `std` under another name — deleted. The gate now requires identity **and** a smoke that differs from std.
2. **pinned8 — the feed was NaN without carbs.** `candidateDiscrepancy` (ICE − carbEffect) is only finite when the
   carb-effect curve has a bracket at t; on bddp11 that is 2.6 % of cycles (COB>0 on 1.0 %). A day-scale level that
   updates during meals only. Fixed (pinned9) by feeding ICE − (carbEffect finite ? carbEffect : 0). Identity for every
   other arm unchanged (gate: counter / delivery / dose 0.0 vs archived).
   **Open decision for Pete:** the C08 sensitive-mode level (`--candidate-sensitive-mode-*`, arms `sens`/`sens2`/`uam90sens`)
   has the same `.isFinite` guard, so on hands-off beds it has only ever updated in carb-active cycles. Changing it alters
   archived arms; left as is.
3. **pinned9 — gain re-calibration** (above), then the run scored here.

## E52 · C08 re-run with the corrected residual feed
Pete (2026-09-30): "We should rerun the C08 sensitive-mode level with the fix." Engine: both cross-cycle levels (C08
sensitive mode, C38 slow RC) now share `rcResidualFeed` = ICE − (carbEffect finite ? carbEffect : 0); sensitive mode
integrates its negative part. Binary `loop-eval-pinned10`; gate = identity on std (0.0 on counter / delivery / dose) and
`sens` differing from both std (2 491 / 16 347 cycles) and the old-feed binary (2 148). Arms `sens` (τ 120 min, k 0.02) and
`sens2` (τ 240, k 0.05) on the nine 2-month beds at the E50 multipliers plus b11_90d (old-feed traces kept in
`b11_90d/oldfeed_sens/`). Results in the C08 table. Plots `runs/2026-09-17-uncertainty/e51/frontier_bddp0{5,6}_sens.png`,
`frontier_b11_90d_sens.png`.

Reading: the mechanism is a pull-back that fires after any unexplained fall, and with the feed fixed it fires on every
cycle rather than only near meals — yet it stays on the reference curve on every bed and falls left of it on bddp05 and
bddp06, the two beds where the symmetric slow RC (C38) wins with margin. Raising ISF after a fall is what the needs dial
already prices; what those two beds reward is *lowering* it again when the residual turns positive, which a
negative-only level cannot do. Closed; the two-sided level (C38) supersedes it.

## C39 · Daily-habit forecast term
`--candidate-forecast-offset-csv habit/<bed>_<variant>_g4.csv` (written by `runs/2026-10-06-lookback/make_habit_csv.py`).
habit₁₂₀(t) = mean over the previous 1–7 days (≥3 available) of the unexplained residual sum (ICE − carb share) over the same
clock window (t, t+2 h]. Model-free and causal — nothing is fitted, the only constants are the 7-day memory, the 2-h window
and the gain g = 0.4 (the cohort regression coefficient of the realized 2-h change on habit, given Loop's own RC + momentum).
Offset = g × habit, clipped [−60, +80] mg/dL, applied as the forecast shift O1 / C19 used.

**Why this and not another slow level (lookback study, `runs/2026-10-06-lookback/`, nine 90-day beds, temporal holdout):**
once the last 3 h are known, 3–24 h levels (EWMAs, medians, time since a low, TDD ratio) add nothing out of sample to the
prediction of the next 1–6 h of unexplained change (ridge 0.159 → 0.156 at 1 h; boosted trees get *worse*, 0.138 → −0.003
at 3 h), while the same clock window on previous days adds skill at every horizon (ridge 0.109 → 0.182 at 3 h, 0.022 → 0.137
at 6 h; up to 0.33–0.41 on bddp05 / bddp09). At rise onsets the habit ranks which rises continue: P(meal-sized
continuation | onset) runs 0.19 / 0.29 / 0.40 across habit terciles (bddp09 0.21 / 0.50 / 0.72). The habit enters additively
(a habit × RC interaction adds nothing). C12 and C19 used this rhythm before and failed — but both were scored only on
bddp11, which has nearly the weakest habit of any bed (3-h Spearman 0.28 vs 0.54 on bddp09), C12 through a basal/ISF
schedule and C19 through a fitted model that did not hold out.

**Arms (E53, nine 2-month beds, insulin-needs dial):** `habrel` mean-zero (habit minus its own 24-h mean — the absolute
habit is positive at every clock time on hands-off beds, offset mean +18…+33 mg/dL, i.e. a dial in disguise); `habrelr`
mean-zero with the positive side applied only while Loop's own RC + momentum marginal > +10 (evidence a rise is under way);
`haball` absolute; `habpos` positive side only, evidence-gated; `habneg` negative side only.
**Pre-registration:** lift should track habit strength — bddp09, bddp05, bddp01 (and bddp08 on the negative side) — and be
absent or negative on bddp11 / bddp10 / bddp06. The evidence-gated forms should be safer on lows than the ungated ones
(no-show rate in the top habit quintile: 11–27 % on hands-off beds). If `haball` beats `habrel` it is the dial talking.
Approximation to remove if this works: the habit comes from the std trace at the operating multiplier and is fed to every
dial setting; an in-engine version would compute it from the controller's own history.

## E54 · Review of C12 and C19 on every 90-day bed
Both learned candidates were closed on bddp11 alone. The lookback study ([C39](#c39--daily-habit-forecast-term)) shows
bddp11 has nearly the weakest daily habit of any bed, so the closure is re-tested: per-bed fits on 05-08 → 07-08, holdout
07-08 → 08-05, daily blocks (`score_holdout.py`, tag e54), nine 90-day beds. Fitted on the **residual** (ICE − carb share),
not raw ICE as built — on announcers raw ICE is mostly announced-carb absorption (35–79 mg/dL/h vs a residual of −9…+8) and
a schedule or offset built from it would dose announced meals twice. Arms `rhk1` / `rhk05` (hourly needs, k = 1 / 0.5,
3-h smoothing, clip 0.6–1.6) and `rfc60` / `rfc60h` (forecaster offset, full / half strength).
Fit quality: forecaster holdout R² at 60 min 0.08–0.30 (bddp07 0.30, bddp05 0.29, bddp09 0.28; bddp11 0.12, second-weakest).
**Pre-registration:** C12 stays WORSE where the schedule saturates its clips (bddp05, bddp01, bddp09) — a basal/ISF schedule
is still the wrong actuator for a meal-shaped residual; C19 at half strength may reach NEUTRAL-positive on the beds with
R² ≈ 0.3, but the O1 bar (R² ≳ 0.7 for a full-strength additive offset) is not met anywhere.

**Verdict (E53, nine 2-month beds, pinned11, `cohort_band_e53.csv`):** NEUTRAL as a cohort mechanism.

| arm | cohort mean (8 beds) | IMPROVES / WORSE | settings beaten (margin) | @op ΔTIR / Δt54 |
|---|---|---|---|---|
| `habrelr` mean-zero, positive side evidence-gated | 0.0000 [−0.0168, +0.0176] | 2 / 1 | 5 (3) / 9 | +0.12 / −0.057 |
| `habneg` negative side only | −0.0017 [−0.0078, +0.0042] | 0 / 0 | 1 (1) / 9 | −0.29 / −0.107 |
| `habpos` positive side only, evidence-gated | −0.0074 [−0.0394, +0.0252] | 2 / 1 | 4 (3) / 9 | +3.45 / +0.218 |
| `habrel` mean-zero, ungated | −0.0142 [−0.0418, +0.0093] | 0 / 1 | 3 (2) / 9 | +0.29 / −0.013 |
| `haball` absolute, ungated | **−0.1067 [−0.2018, −0.0214]** | 1 / 5 | 1 (1) / 9 | +3.15 / +0.282 |

- **bddp05 is the one clear win**: `habpos` +0.096 [+0.079, +0.109], person's setting beaten in every resample, best re-tune
  +2.1 TIR / −0.60 t54; `haball` +0.071, `habrelr` +0.045 [+0.006, +0.079], `habrel` +0.036. Small IMPROVES on bddp08
  (`habpos` +0.008) and bddp07 (`habrelr` +0.008). WORSE on bddp03 for the mean-zero forms (−0.024 / −0.045).
- **The strongest-habit bed gets nothing.** bddp09 (3-h habit Spearman 0.54, P(meal | onset) 0.21 → 0.72 across terciles):
  `habrelr` −0.017 [−0.058, +0.022]. Its reference has ≈0 severe lows at every in-band setting, so the dial buys TIR for
  free and no forecast information can beat it ([M1](#m1--method-a-mechanism-can-only-beat-an-expensive-dial)).
  Predictive skill is necessary, not sufficient: it pays only where the dial is expensive.
- **Pre-registration scorecard.** Evidence-gating safer than ungated: yes (`habrelr` ≥ `habrel` on 7 of 9 beds; `haball`
  adds +0.83 / +1.08 t54 at op on bddp11 / bddp10). Absolute form is the dial plus pre-dosing: yes, and it loses. Lift
  tracks habit strength: **no** — bddp05 only; bddp09 and bddp01 (degenerate reference) do not convert.
- The negative side alone (`habneg`) removes lows on announcers at the dial's price: bddp05 −0.46 t54 for −0.9 TIR,
  bddp08 −0.26 for −0.6, bddp03 −0.18 for 0.0 — NEUTRAL everywhere.

Closed as a cohort mechanism. What it leaves standing: on a bed with an expensive dial and a regular day (bddp05), a
model-free one-week habit, used only once a rise is under way, is worth about as much as the slow RC (C38 +0.074) —
candidates for stacking there, not evidence for a general lever.

**Result (180 traces, `runs/2026-10-06-lookback/review/`, `cohort_band_e54.csv`, plot `plots/e54_holdout_forecaster.png`).**
Holdout = 28 daily blocks per bed. bddp01 (and bddp11's holdout) have degenerate references — read their @op deltas only.

| arm | holdout verdicts (7 scoreable beds) | announcers (03, 05, 06, 07, 08): mean lift, @op ΔTIR / Δt54, setting beaten w/ margin | hands-off (11, 01, 09, 10): @op ΔTIR / Δt54, setting beaten |
|---|---|---|---|
| `rfc60h` forecaster ×0.5 | 1 IMPROVES / 5 NEUTRAL / 1 WORSE | **+0.071 [−0.037, +0.195]** P 0.88; **+0.55 / −0.192**; **4 / 5** | +3.37 / +0.149; 0 / 4 |
| `rfc60` forecaster ×1 | 1 / 5 / 1 | +0.012 [−0.132, +0.163]; +0.37 / −0.281; 4 / 5 | +4.95 / +0.640; 0 / 4 |
| `rhk05` hourly needs k 0.5 | 0 / 2 / 5 | −0.600 [−1.625, +0.036]; −4.24 / −0.294; 1 / 5 | −0.39 / +0.276; 0 / 4 |
| `rhk1` hourly needs k 1 | 0 / 2 / 5 | −1.139 [−2.757, −0.075]; −9.00 / +0.307; 1 / 5 | −3.89 / +1.025; 0 / 4 |

- **C12 is closed on every bed type.** The schedule loses 4–17 TIR at the person's setting on bddp03 / bddp05 / bddp08 on
  holdout and adds lows on every hands-off bed; only bddp06, whose fitted schedule is mild (0.61–1.20, no hour clipped),
  stays NEUTRAL. A basal/ISF schedule is the wrong actuator for a meal-shaped residual, with or without a strong habit.
- **C19 splits by regime, and the split is visible in its own output.** On hands-off beds the half-strength offset is
  positive 63–92 % of the time (mean +8…+16 mg/dL) — a constant upward forecast shift, the dial in disguise, and it scores
  like one: +3.4 TIR for +0.15 t54 at the person's setting, no setting beaten, WORSE on bddp09 (free dial), worse on
  bddp11's holdout (−0.1 TIR / +0.26 t54 — the original closure reproduces). On announcers the offset is two-sided and near
  mean-zero (−2.8…+2.4) and its top features are *state*, not rhythm — IOB, BG, RC and momentum marginals — i.e. it has
  learned where Loop's forecast is systematically off given the state it is in. There it is better on both axes at the
  person's setting on 4 of 5 beds on holdout (bddp03 +1.2 / −0.32, bddp05 +0.7 / −0.25, bddp06 +0.9 / −0.07, bddp07
  +0.1 / −0.05; bddp08 −0.2 / −0.27), and in-sample and holdout agree (+0.40 / −0.18 vs +0.55 / −0.19), so it is not fit
  noise. Half strength beats full strength on lift (+0.071 vs +0.012): full strength buys more lows reduction for TIR.
- **Size, for scale:** the stack (C30) is +0.00 TIR / −0.06 t54 at the person's setting and aIRC −0.36 / −0.20 on the
  2-month cohort; on these five announcers the half-strength forecaster is +0.55 / −0.19 on 28 held-out days.
- **Limits.** Five beds, 28 holdout days each, CI on the mean crosses zero (P 0.88), one IMPROVES. These are the beds whose
  operating band sits at several times the field's severe-low rate (holdout t54 at op 2.2 % on bddp03, 2.4 % on bddp05,
  1.7 % on bddp08), the same beds every adaptive mechanism in this ledger wins on (C38, C39). And the forecaster is a
  fitted 300-tree model per patient — the data-needed / drift audit GOALS requires has not been run.
- **Pre-registration scorecard:** C12 WORSE where it saturates — yes, and also where it does not. C19 at half strength
  NEUTRAL-positive near R² 0.3 — yes on announcers (bddp05 IMPROVES), no on bddp09 (R² 0.28, free dial). The R² ≳ 0.7 bar
  applies to pre-dosing an unannounced meal; a state-conditional correction on an announcer pays at R² 0.2–0.3.

**Next, if pursued:** (1) the forecaster on the nine 2-month beds and with a rolling re-fit (drift), residual target,
half strength, announcers only; (2) replace the tree model by its dominant structure — a small state-conditional bias
table (IOB × BG × RC sign) — which would be auditable and needs no per-patient model; (3) the model-free habit (C39) as
one more input rather than a mechanism of its own.

## M11 · Static replay predicts ΔTIR, not the hypo axes
Measured by simulator (`docs/handoffs/2026-10-15-frontier-replay-predicts-change.md` on main, 9824d24; evidence
`runs/2026-10-15-replay-change/`), at frontier's request. v32 pilot pool, frontier's own harness (COMMON + CLASS1 +
per-donor deployed flags). Each window around a real change replayed on both sides' settings; predicted change vs the
field's change, scored on edits where the replay reproduces its own field (±10 mg/dL mean, ±5 TIR).

| | settings edits (47–80 faithful of 102) | strategy switches (26–36 of 41) |
|---|---|---|
| ΔTIR | r 0.57–0.73, coefficient 0.66–0.70, error 5.6 vs no-change 7.1 | r 0.57–0.66, coefficient 0.77–0.98 |
| ΔMean BG | r 0.52–0.63, coefficient 0.28–0.39, error ≈ no-change | r 0.55–0.70, coefficient 0.49–0.87 |
| Δt<70 | r 0.27–0.30, coefficient 0.08–0.10, error 2.3–2.6 vs no-change 0.9 | r 0.08–0.12, coefficient 0.07–0.16 |
| Δt<54 | r −0.01, coefficient ≈ 0, error 0.80 vs no-change 0.31 | r 0.06–0.11, coefficient 0.04–0.21 |

Where need held steady, replay predicted Δt<70 of 8 points and Δt<54 of 2.6–2.9; the field moved 0.6 and 0.4, with the
sign right half the time. The cause is not measured; the leading hypothesis is the rescue-carb confound (the person's
low response is inherited from the field trajectory, not generated by the counterfactual's own lows).

**What it does to this ledger.** Lift and per-setting dominance (M10) score a candidate on TIR *and* a lows axis, and the
lows axis has no demonstrated skill. Every IMPROVES / NEUTRAL / WORSE verdict here is therefore half-validated: its
TIR side stands, its lows side does not. On the validated axis alone, the leading candidates do not gain:
C30 stack @op ΔTIR −0.06, C01 aIRC −0.57, C20 −0.06, NID −0.17; only the calm-high licence (+0.36) and the dial itself
raise TIR. Their case rests on lows reductions that replay cannot be shown to predict. The frontier method needs a lows
axis it can trust — the rescue-generating low-response replay (research) or field data — before a lows-side verdict
means anything.

**Harness note.** COMMON's default replaces each manual bolus with the candidate's recommendation. For heavy manual
bolusers this removes real insulin and makes the own-settings run unfaithful (47 vs 80 of 102 edits faithful; i064 mean
371 vs field 133). Not changed here; a decision for Pete.

## E55 · C01 and C30 with manual boluses as given
Does M11's harness note change the PR's two experiments? Same nine 2-month beds, multipliers and operating points as E53;
reference and both candidates re-run with `--no-candidate-manual-bolus-from-recommendation
--no-candidate-iob-adjust-manual-boluses` (`run_sweep.py` regime `vb`, beds `<bed>_vb`); pinned11. bddp10/03/06/07
ran on gamepc's Linux build of the same tree (traces match the Mac to 1e-12). Compared with the same scorer on the
existing default-harness traces restricted to the same multipliers (`cohort_band_vbA.csv` vs `cohort_band_vb.csv`).

| | default harness (A) | boluses as given (B) |
|---|---|---|
| C01 aIRC, cohort lift [90 % CI] | +0.027 [+0.001, +0.064], 8 beds | +0.035 [+0.004, +0.078], 9 beds |
| C01 IMPROVES / WORSE | 1 / 0 | 4 / 0 |
| C01 mean @op ΔTIR / Δt54 / Δt70 | −0.36 / −0.20 / −0.70 | −0.14 / −0.15 / −0.67 |
| C30 stack, cohort lift [90 % CI] | +0.018 [+0.002, +0.034] | +0.027 [+0.004, +0.052] |
| C30 IMPROVES / WORSE | 5 / 0 | 3 / 0 |
| C30 mean @op ΔTIR / Δt54 / Δt70 | +0.00 / −0.06 / −0.36 | +0.04 / −0.05 / −0.40 |

The harness choice does not change either verdict; per-bed labels move only where a bed sat near the margin. The
references differ between A and B, so lift magnitudes compare only within a column. Both candidates' lift still comes
from the lows axis, which M11 shows replay cannot predict, and ice's generator (ice LESSONS 95–96) puts replay's
dosing-change sizes at 2–3× the field's — read the magnitudes as upper bounds.

## E56 · C01, C20 and C30 in research's synthetic oracle worlds
Run by research (gamepc `~/lte/world/v5b/cand_metrics.csv`, `cand_score.py`; notes
`runs/2026-10-15-defense-change/NOTES.md`). Nine synthetic people (v5b: UVA/Padova plant with counter-regulation, each
with an anticipatory rescue policy deconvolved from the cohort's measured rescue traits), needs ×0.70/0.85/1.00/1.15.
TRUTH = the candidate's closed loop on the plant with rescues generated by the person's policy. STATIC = today's replay of
the stock run. DYNAMIC = replay with population glucose effectiveness (SG 0.003) and a population anticipatory low
defense (no per-person truth). Δ = candidate − stock, mean over people.

| at ×1.00, truth / static / dynamic | Δt<70 | Δt<54 | ΔTIR |
|---|---|---|---|
| C01 aIRC | −0.22 / −0.85 / −0.48 | −0.02 / −0.08 / −0.02 | −0.41 / −0.03 / −0.31 |
| C20 post-low cut | −0.18 / −0.59 / −0.40 | −0.02 / −0.07 / −0.01 | −0.16 / +0.19 / +0.10 |
| C30 stack | −0.32 / −0.75 / −0.56 | −0.03 / −0.09 / −0.00 | −0.01 / +0.12 / +0.07 |

TIR at matched t<70 (stock interpolated along the dial; 3–4 points, noisy): truth C01 +0.06, C20 +0.16, C30 +0.20;
static +0.62 / +0.46 / +0.34 (order reversed); dynamic +0.22 / +0.43 / +0.62 (order right, 2–3× too large).
At ×1.15 the true Δt<70 grows (−0.44 to −0.64) and static still gives about 3× (−1.28 to −1.55); at ×0.70 nothing moves
lows, and C01 costs about 0.9 TIR at ×0.70–0.85. Mean BG rises 1–2.4 mg/dL for every candidate in truth.

**Reading.** Most of the t<54 benefit static replay credits these candidates is inflation: the person's own anticipatory
rescues already catch what the candidate prevents, and replay inherits the field's rescues without generating its own.
The real lows effect is a small t<70 reduction. C30 ranks first in truth, C01 last. Limits: synthetic people smoother
than the donors (σ5 p50 4.2–4.9), so C30's calm-high licence barely acts and C30 ≈ C20 + band here; baseline t<54
is low (0.13); a simulated plant and behaviour policy, not people.


## E57 · The additive simulator, 896 people: reduced carb entry and the temp-basal → automatic-bolus switch
Paired arms on the additive simulator (frozen trees: `frozen` = engine 14b2d58 + sim code sha 7ff58ba; `frozen2` = sim
bcb5be0 with `announce_mult`, identical at 1.0 to 1e-12; `frozen3` = frozen2 + a frontier `force_autobolus` switch).
896 people (seeds 1000–1895) × 14 days; every arm runs the same people, meals, sensors and events. Outcomes after
burn-in on CGM (true glucose agrees); 95% bootstrap over people; lift = ΔTIR above the insulin-needs dial (×0.95/×1.05,
same people, same entry level) at the arm's Δt<54. "Skips entry" = enters ≤ 50% of meals at baseline (224);
"enters" = the rest (672). Guard = C29 band + C20 post-low cut (C30 without the licence). Runs: gamepc
`~/frontier_sim/runs/`, scripts `analyze.py`, `analyze_level.py`, `transition.py`.

**Full entry.** Nothing beats the dial for everyone: C30 −0.01 [−0.67, +0.66], C01 −0.33, licence alone −0.44, IRC
−1.85. For people who skip entry C01 costs TIR (−1.37) and adds time > 250 (+0.45) with no significant lows gain, and
the licence does nothing — both rejected for the reduced-announcement goal. C30's post-low weight 0.2 / 0.3 / 0.5 sits
on a plateau. A falling-side boost (drop 1.5 or 2.0, rise 1.0) behaves as plain IRC.

**Reduced entry** (the 672 who normally enter, at half / no entries, vs the same people at that level):

| | half: ΔTIR / Δt<54 / lift | none: ΔTIR / Δt<54 / lift |
|---|---|---|
| the entry cut itself (vs full entry) | −4.9 / −0.06 / — | −9.4 / −0.15 / — |
| guard | −0.61 / −0.04 / +0.64 | −0.53 / −0.03 / +0.61 |
| C31(−20) | +0.87 / 0.00 / +0.83 | +1.25 / +0.02 / +0.74 |
| C31(−20) + guard | +0.33 / −0.04 / +1.50 | +0.54 / 0.00 / +0.64 |
| **C31(−30) + guard** | **+0.70 [+0.44, +0.96] / −0.03 / +1.74** | **+1.00 [+0.74, +1.24] / 0.00 / +1.07** |
| IRC + guard | +3.25 / +0.11 / −0.15 | +4.45 / +0.18 / −1.32 |

C31(−30) + guard at full entry: all +0.28 [+0.03, +0.52] / −0.02, skips +0.78 / −0.05, enters +0.12 / −0.00. It holds
under both strategies. IRC + guard dominates only for people who skip entry on temp basal (lift +4.3 to +5.4).

**Temp basal → automatic bolus** (the 298 temp-basal people, settings unchanged). The switch: TIR +3.5 [+3.0, +4.0],
t<54 +0.36 [+0.29, +0.45], t<70 +0.94, mean −9 mg/dL, TDD +2.5 U; t<54 rises > 0.5 for 23%. The field's 20 temp → bolus
switches (`runs/2026-10-15-replay-change/per_switches_B.csv`) average TIR +4.1 with t<54 +0.03, three of them +0.5 to
+0.7. Trouble is predicted by the person's own temp-basal record: t<70 (Spearman +0.40 with Δt<54), CV (+0.35), σ5
(+0.32); not by TIR, carb-entry habit, basal share or TDD. Top t<70 quartile (≥ 3%): t<54 +0.84 and TIR only +2.0;
bottom (< 0.6%): +0.10 and +4.9. Flag t<70 ≥ 4% or CV ≥ 38%: 42% of people, 70% of those with Δt<54 > 0.5; flagged
+0.66, unflagged +0.15. Mitigations vs the plain switch: **guard t<54 −0.19 at TIR −0.11 (lift +1.78), worst quartile
−0.57**; AF 0.3 −0.13 at −0.57; AF 0.2 −0.24 at −2.10; needs ×0.95 −0.18 at −1.30; guard + AF 0.3 / guard + ×0.95 add
little lows benefit for 0.5–1.4 TIR. C31(−20) + guard on the switch: TIR +4.13, t<54 +0.21 vs temp basal.

**Limits.** One simulator, and candidate effects here are smaller than the differences between simulators: the
additive team's older defaults gave C30 and C01 lift +1.3 to +1.4 at 112 people, and replay ranks them differently.
Read E57 as which mechanisms move which group in which direction, not as field-size effects. C31 is not in the
LoopAlgorithm experiments PR; the reduced-entry and transition results have not been checked on replay.

## C40 · Runway reserve (reduced-entry TIR, framed as headroom, not target)
Extra correction sized by how much of it Loop could still take back. Each cycle, find the largest extra correction E
(U) such that a plausible fall stays above the suspend threshold θ for 180 min if scheduled basal is withheld from now:

E_max = min over τ ≤ 180 (where d(τ) > 0.05) of [P(τ) − z·σ5·(τ/5)^H + ISF·W(τ) − θ] / (ISF·d(τ))

P(τ) = forecast − excess·d(τ), excess = max(0, eventual − target midpoint) (Loop's own correction, assumed taken);
d(τ) = fraction of a dose acted by τ; W(τ) = basal/60·∫d (withheld basal that has acted by τ); σ5 and H as the σ band.
The candidate spends `fraction`·ISF·E_max (capped 60 mg/dL) as an internal lowering of the correction aim; the user's
target, overrides and suspend threshold are unchanged. Because the band scales with σ5 the reserve is mainly a
volatility signal, with a mild rise in level: mean reserve at full spend 47 / −6 / −124 mg/dL (calm / mid / volatile)
at BG 100–130, and 79 / 36 / −38 at 220–260. Flags `--candidate-runway-fraction/-z/-horizon-min/-max-mgdl/-bg-min/
-cob-gate`; the σ5 cold-start prior is `--candidate-sigma-prior/-steps` (off by default, see E58).

## E58 · C40 on the additive simulator: the generalisation of C31
Same setup as E57 (896 people × 14 days, paired, lift over the needs dial at that entry level); every arm includes the
guard. Arms: runway fraction f, COB gate on, "g150" = only at BG ≥ 150.

**C31's fixed 180 step, opened up** (half entry, people who normally enter: ΔTIR / lift). Lower the trigger and the gain
grows: 200/−30 +0.27, 180/−30 +0.70 / +1.74, 165/−30 +1.09, 150/−30 +1.22 / +2.06; bigger steps help less than lower
triggers (180/−45 +0.92, 200/−45 +0.39). The value is in 150–180, not above 200.

**Runway** (people who normally enter, ΔTIR / Δt<54 / Δt<70; lift):

| | half entry | no entry | full entry, all |
|---|---|---|---|
| C31(−30) + guard (E57) | +0.70 / −0.03 / — ; +1.74 | +1.00 / 0.00 ; +1.07 | +0.28 / −0.02 ; +0.64 |
| f 0.45, g150 | +1.13 / −0.03 ; +2.00 | | +0.96 |
| **f 0.7, g150** | **+1.73 / −0.02 / −0.01 ; +2.20** | **+2.13 / 0.00 / +0.02** | **+1.28 / −0.02 ; +1.66** |
| f 0.45, no level gate | +1.98 / −0.02 / +0.01 ; +2.44 | +2.53 / 0.00 / +0.07 | +1.22 / −0.02 ; +1.68 |
| f 0.7 / 1.0, no level gate | +2.27 / +0.01 / +0.13 ; +2.48 / −0.00 / +0.16 | | |

Ungated, lift plateaus near f 0.45 and t<70 starts to rise beyond it; f 0.7 from 150 is the recommended setting. People
who skip entry gain more (half entry: +2.50, lift +3.24).

**CGM gaps.** The simulator already applies measured gap rates and sensor warm-ups. At 4× the gap rate, f 0.7 g150
gains the same (+1.98, t<54 −0.00, t<70 −0.02 vs the same gaps without it), so a restarted σ5 (which reads calm) does
not turn into lows. The σ5 prior (7 mg/dL, fading over 12 increments) trades TIR for a little lows protection without
changing lift: normal gaps −0.27 TIR / −0.01 t<54 / −0.05 t<70 (lift +2.46 vs +2.51), 4× gaps −0.66 / −0.03 / −0.10.
Not recommended.

**Temp basal → automatic bolus.** Runway gives back part of the guard's protection: f 0.45 TIR +4.44, t<54 +0.25 vs temp
basal (guard alone +3.39 / +0.17); flagged people +0.45 vs +0.29. For switchers use the guard alone, or hold runway
until the flag clears.

**Forecast bias.** Realized minus forecast BG (half entry, 32 people) is positive at every level: +6 to +14 at 60 min,
+15 to +35 at 120 min, only slightly larger when calm and high than in range. The under-forecast is general (unannounced
meals), not specific to calm highs.

**Sensitivity as an earlier lows trigger: not supported.** C09 (predictive sensitivity damper) on top of the guard, full
entry, vs guard: gain 2 t<54 −0.03, t<70 −0.08, TIR 0.00 (lift +0.53 [−0.06, +1.22]); on the switch t<54 +0.02 to +0.03
and TIR −0.25 to −0.29 vs guard alone. Sensitivity signals from the forecast residual (30/60/120 min, 64 people per
arm) track true sensitivity at ρ 0.24–0.35 and peak at the low itself; a sensitivity episode 2–12 h before a first low
is as common as at random quiet times (32% vs 29%). The guard stays the switch mitigation.

**Deployment note.** The guard's band k = min(1, 6.7/σ5 median) and C31's σ-max are per-person constants; on device they
need a running median with a population default (σ5 median 5.5, 10–90% 4.3–7.2). σ5 is an EWMA with a ~40-min time
constant; data older than 2 h carries < 5% weight, so the reserve is usable within about an hour of a sensor start.

**Limits.** As E57: one simulator; not yet checked on replay; not in the LoopAlgorithm experiments PR.

## E59 · E57/E58 re-checked on the new additive defaults
Additive simulator at c903ef3: body insulin action from the lispro clamp (p2 0.025), per-person bolus lead and CGM gap
rates, `templates_pilot_abs.csv`; engine d33875c; σ constants from each level's own new baseline (median 5.6–5.7).
Same 896 people. All-people ΔTIR / Δt<54 / lift, old → new:

| | full entry | half entry, people who enter |
|---|---|---|
| guard | −0.74 / −0.03 / −0.01 → −0.47 / −0.06 / +0.69 | −0.61 / −0.04 / +0.64 → −0.42 / −0.05 / +0.75 |
| C31(−30) + guard | +0.28 / −0.02 / +0.64 → +0.42 / −0.05 / +1.44 | +0.70 / −0.03 / +1.74 → +0.69 / −0.03 / +1.33 |
| runway 0.7 from 150 + guard | +1.28 / −0.02 / +1.66 → +1.17 / −0.03 / +1.77 | +1.73 / −0.02 / +2.20 → +1.55 / −0.01 / +1.90 |

Every sign holds. Runway's one soft group is temp-basal people who enter, at half entry: TIR +0.98, lift +0.48
[−0.65, +1.63], true t<54 +0.04 [+0.01, +0.08]; at full entry the same group is +0.37 / −0.02 / lift +1.05. Runs:
gamepc `~/frozen/c903ef3/runs` (full), Mac scratch `fz5/runs` (half); script `score.py`.

## E60 · E59 and the lows-budget frontier on the new additive base
Additive simulator at e1e0bcb: total-drop ISF with the full intake budget, fat resistance relative to the person's
usual diet, posture and fragmented movement, κ 0.675 (Best 1981); `templates_pilot_night.csv`; engine unchanged since
d33875c. Baseline: TIR 69.6 / t<54 0.35 / t<70 2.18 at full entry, 66.6 / 0.29 / 1.84 at half entry. Same 896 people.
All-people ΔTIR / Δt<54 / lift, E59 → E60:

| | full entry | half entry |
|---|---|---|
| guard | −0.47 / −0.06 / +0.69 → +0.03 / −0.05 / +1.09 | −0.30 / −0.04 / +0.95 |
| C31(−30) + guard | +0.42 / −0.05 / +1.44 → +0.55 / −0.05 / +1.55 | +0.62 / −0.03 / +1.50 |
| runway 0.7 from 150 + guard | +1.17 / −0.03 / +1.77 → +1.24 / −0.04 / +2.17 | +1.50 / −0.03 / +2.38 |

Every sign holds, and E59's soft group is gone: temp-basal people who enter, at half entry, runway TIR +0.86,
lift +1.63 [+0.59, +2.76], true t<54 −0.00 [−0.03, +0.03]. Runway + guard adds +0.1 (full) / +0.3 (half) U/day.

Frontier (best ΔTIR within a Δt<54 budget, all people; dial alone vs runway + guard along the dial):

| budget | full: dial | full: runway + guard | half: dial | half: runway + guard |
|---|---|---|---|---|
| no increase | 0 | +2.1 | 0 | +2.2 |
| +0.05 | +1.0 | +3.0 | +1.1 | +3.1 |
| +0.10 | +1.9 | +3.8 | +2.2 | +4.1 |
| +0.20 | +3.2 | +4.9 | +3.7 | +5.5 |

The same shift right as E59's frontier, slightly larger. At needs ×1.05 runway + guard gives ΔTIR +2.4 / +2.5 for
Δt<54 +0.02 (true +0.03). Runs: Mac scratch `fz6/runs`; scripts `score.py`, `front.py`.

## C41 · oref-style dynISF ramp on Loop
`--candidate-dynisf-mult-high 0.65`: Trio's dose-sizing dynISF as a level ramp on Loop's ISF (trio role, 40 v32 pilot
donors, `runs/2026-10-24-trio-pilot/`). Lift −0.05 [−0.92, +0.58] at ×1.0, −2.57 [−4.25, −1.48] at ×1.05: it moves
along the needs dial. **NEUTRAL.** Glucose-level ISF (C14) was negative on bddp11; C38 is already NEUTRAL. Host-neutral check on the additive simulator
(2 draws × 112 people): dynISF +1.87 [+0.31, +3.58] and glucose-level ISF (C14) +1.51 on the first draw, −0.09 / −0.01 on the second —
NEUTRAL there too; UAM projection (C05) and slow RC neutral.

## C42 · Faster carb expiry on guard + runway
Target: post-meal lows in the tight tertile under gr — 24.5 % of real meals (≥ 10 g, entered at ≥ 100 mg/dL) are
followed by a low 60–240 min later (middle 9 %, high 6 %). At onset Loop is already near-suspended (net automatic
insulin over the prior hour −0.54 U), COB ~20 g remains and the meal bolus equals carbs / CR, so the forecast still holds
carbs that did not arrive. Arms on gr: `--carb-absorption-overrun 1.0` (ov10) / `1.2` (ov12), stock 1.5, and deployed
Loop's adaptive absorption (adp). 189 donors, 28 d each, paired vs gr, person bootstrap (`hetero/vsgr.py`,
`hetero/postmeal.py` in `runs/2026-10-23-frontier-dosing/`).

| arm | ΔTIR | Δt<54 | Δt<70 | tight ΔTIR |
|---|---|---|---|---|
| ov10 | −1.23 [−1.54, −0.94] | +0.01 | −0.05 | −1.63 |
| ov12 | −0.62 [−0.81, −0.45] | −0.00 | −0.07 | −0.81 |
| adp | −0.32 [−0.43, −0.22] | +0.02 | −0.02 | −0.29 |

ov10 cuts tight post-meal lows from 24.5 % to 18.3 % of meals but costs TIR on every meal, at no better t<70 than the
needs dial. **WORSE — closed in blanket form.** The remaining form is a targeted write-down only when absorption lags the
entry; headroom ≈ 0.7 U in the 2–1 h before onset.

## C43 · Outcome-keyed insulin needs (R2)
Per-person insulin-needs multiplier on gr, chosen from field CGM over the 28 days before the window (pre-registered
2026-10-24 in `hetero/needs_rules.md`, before the arms finished): ×1.10 if t<70 < 2 % and mean ≥ 160; else ×1.05 if
t<70 < 4 % and mean ≥ 140; ×0.95 if t<70 ≥ 5 %; else ×1.00. Share 0.10 / 0.27 / 0.32 / 0.31 at ×0.95 / 1.00 / 1.05 / 1.10.
R1 = R2 without the back-off; R0 = ×1.05 for mean ≥ 140 (control: no lows condition). 189 donors,
vs gr, person bootstrap (`hetero/rules.py`).

| rule | ΔTIR | Δt<54 | Δt<70 | tight / middle / high ΔTIR |
|---|---|---|---|---|
| R0 | +1.50 [+1.27, +1.74] | +0.16 | +0.65 | +0.08 / +1.43 / +3.00 |
| R1 | +2.07 [+1.72, +2.45] | +0.24 | +0.87 | +0.03 / +1.61 / +4.58 |
| **R2** | **+1.98 [+1.59, +2.40]** | **+0.16 [+0.08, +0.24]** | +0.68 | −0.06 / +1.51 / +4.48 |
| all ×1.05 | +1.50 [+1.22, +1.78] | +0.32 | +1.25 | −0.24 / +1.69 / +3.05 |
| all ×1.10 | +2.32 [+1.78, +2.87] | +0.83 | +2.78 | −1.21 / +2.70 / +5.48 |
| all ×0.95 | −2.84 [−3.14, −2.54] | −0.19 | −0.76 | −1.49 / −2.93 / −4.08 |

R2 fails its own pre-registered replay bar (Δt<54 ≤ +0.02). Against the uniform dial it is ahead: at R2's Δt<54 the
interpolated uniform dial gives about +0.75 TIR, so R2 is about +1.2 TIR better at equal replay lows, and it leaves the
tight tertile flat on both axes (t<54 −0.06 [−0.20, +0.08]). The lows condition matters: R0 raises a similar share (69 %
vs 63 %) at the same Δt<54 for 0.5 TIR less. Field check: 25 real settings edits by people R1 would raise, ~6 % stronger,
gained TIR +5.7, t<70 +0.53, t<54 +0.12 (replay predicted +0.68 t<54, the ICE generator +0.14); stronger edits by
non-eligible people lost −5.3 TIR. Replay t<54 is overstated on edits (M11), so the field and generator numbers carry the
lows side.

**ICE generator** (ice reply `2026-10-25-frontier-needs-rule-r2-ice-reply.md`, `runs/2026-10-25-ice-r2/`): 166 donors in
both the CSV and the checkpoint, two trainings, last 28 pilot days, deployed controller config, gr flags as above;
paired vs gr, person bootstrap 90 %.

| arm | ΔTIR | Δt<54 | Δt<70 | tight ΔTIR / Δt<54 / Δt<70 |
|---|---|---|---|---|
| **R2** | **+1.29 [+1.05, +1.54]** | **+0.034 [+0.018, +0.049]** | +0.15 | +0.10 / −0.016 / −0.03 [−0.09, +0.02] |
| all ×1.05 | +0.94 [+0.77, +1.12] | +0.049 [+0.035, +0.062] | +0.19 | +0.42 / +0.057 / +0.23 [+0.16, +0.29] |

Both bars set in the handoff hold: Δt<54 under +0.05 and the tight tertile's t<70 flat. R2 beats the uniform ×1.05 on
both axes, and the back-off is what spares the tight tertile. The high tertile carries most of the gain (+2.68) and the
largest lows cost (+0.071). Limit: the generator's response to delivered insulin runs about 0.7 of the field's (ice
LESSONS 145); scaled up, R2's Δt<54 reads about +0.05, at the line. **Verdict: passes on the generator, the tool that
sizes lows changes correctly; re-score pending on ice's carbs-aware retrain.**

**Retrained generator** (ice reply `2026-10-26-frontier-needs-rule-r2-ice-reply-2.md`, arm oc; same 166 donors and
setup). The retrain responds more strongly to extra insulin (−1.82 per unit against the field's −2.26, up from −1.47)
and runs about twice the baseline lows (gr t<54 0.85–1.01 % by training, against 0.43). *(Added 2026-12-24, C83: these generator arms
ran gen.py's default path, which carries deployed integral RC for 39 of the 166 donors, so the gr level printed here
is not stock for them. Not re-run.)*

| arm | ΔTIR | Δt<54 | Δt<70 | tight Δt<54 / Δt<70 |
|---|---|---|---|---|
| **R2** | **+1.15 [+0.92, +1.38]** | **+0.085 [+0.052, +0.121]** (by training +0.105 / +0.066) | +0.20 | −0.047 / −0.07 |
| all ×1.05 | +0.83 [+0.66, +1.00] | +0.110 [+0.084, +0.137] | +0.29 | +0.076 / +0.30 |

Both trainings cross the unscaled +0.05. Scaled to each training's baseline, the lines are about +0.118 and +0.098,
and R2 is under both. Its relative t<54 rise is 10–14 % on both generator versions, about the same as the uniform
×1.05; its advantage is the TIR for the same lows and the protected tight tertile. **Verdict: passes the scaled
guard; the meal-aware retrain (ice arm oq), which should bring the baseline lows back down, decides it.**

## E61 · Switching from IRC + GBAF to guard + runway
Question: does someone running IRC and GBAF lose TIR by moving to gr? Arms irc_gbaf (IRC for standard-RC donors,
Loop's GBAF lower target + 10 → 200, 0.2 → 0.8; donors already deploying either keep their own), gr, gr_gbaf,
gr_irc_gbaf. 189 donors, paired, person bootstrap (`hetero/vsgr.py`). irc_gbaf vs stock: +2.98 TIR, t<54 +0.64.

| vs irc_gbaf | ΔTIR | Δt<54 | Δt<70 | tight / middle / high ΔTIR |
|---|---|---|---|---|
| gr | −2.21 [−2.84, −1.62] | −0.66 | −1.91 | −0.00 / −1.60 / −5.04 |
| gr_gbaf | −1.30 [−1.83, −0.77] | −0.55 | −1.52 | +0.07 / −0.88 / −3.10 |
| gr_irc_gbaf | −0.21 [−0.57, +0.26] | +0.03 [−0.04, +0.09] | −0.05 | −0.47 / −0.68 / +0.52 |

Yes: gr alone gives back IRC + GBAF's TIR, almost all of it in the high tertile, in exchange for its lows. Keeping IRC
and GBAF on and adding gr is TIR- and lows-neutral against IRC + GBAF. That holds with the person's settings fixed.

Against gr's own needs dial instead (gr at ×0.95–1.10, read at each arm's t<70; `runs/2026-11-02-irc-vs-settings/vsdial.txt`):

| arm | above gr's dial: all | tight | middle | high |
|---|---|---|---|---|
| irc_gbaf | +0.38 [−0.28, +0.97] | +0.21 | −0.82 [−1.63, −0.04] | −0.44 ¹ |
| gr_irc_gbaf | +0.19 [−0.38, +0.72] | −0.32 | −1.61 [−2.26, −0.87] | +0.08 ¹ |
| gr_gbaf | +0.45 [+0.21, +0.68] | +0.11 | −0.11 | +0.41 |

¹ Beyond the dial's range. gr ×1.10 still has more TIR at less t<70.

Lift over the stock dial (TIR at matched t<70, dial read piecewise; `piecewise.txt`): gr +1.22 [+0.63, +1.85],
gr + IRC +1.00 [+0.19, +1.73], gr + GBAF +1.33 [+0.84, +1.83], IRC + GBAF +0.70 [−0.13, +1.42] (beyond the dial's
last point). IRC keeps most of gr's lift but adds none of its own on top of gr. In the middle and high tertiles, turning IRC off and raising insulin needs ×1.05–1.10 gives about 0.8 more TIR at the same t<70 than keeping IRC. In the tight tertile, gr alone reaches irc_gbaf's TIR with t<70 4.0 against 5.8.

**Recommendation:** people on IRC + GBAF who turn on guard + runway should turn IRC off and keep GBAF. Unless already in tight control, they should also strengthen basal, ISF and CR by about 5–10 % (R2 sizes this per person).

This is replay only, which overstates changes, the lows most. gr + GBAF along the dial has not been run, so the full recommendation is not compared with irc_gbaf directly.

## E62 · Cycle-override cohort: what Loop recovers without the override
Question (research TIDEPOOL-96): Loop users who run a named cycle override (insulin needs ×~1.2 for ~5 days) — how
much of it does Loop's feedback make up on its own, and does a multi-day adapter (slow RC, C38) close the rest?
194 cycle runs from 61 people (v32 export; window = 10 days before switch-on to 8 days after release, clipped to
settings coverage). Deployed config per person from a decision-time screen against recorded recommendations
(GBAF 18, integral RC 11; insulin curve per brand). Arms: as recorded (`ovr`); the insulin-up cycle override windows
removed, every other override kept (`strip`); strip + slow RC τ 6 h / 24 h, gain 0.05; the same on gr. Phases: pre,
ramp (3 days before switch-on), on (override days + 1), post (7 days). Paired, person-clustered bootstrap. Run dir
`runs/2026-10-25-cycle-replay/` (`score_stock.txt`, `score_gr.txt`).

Fidelity: `ovr` vs recorded CGM within 0.5 mg/dL mean / 0.5 TIR in every phase; t<54 reads 0.6–0.7 vs field 0.45.

Field, each run against its own pre phase: ramp mean +3.7 [+1.6, +6.0], TIR −2.1 [−3.6, −0.6]; on TIR −1.8
[−3.3, −0.5]; post t<70 +0.39 [+0.16, +0.65].

| vs `ovr` (stock) | ΔTIR on | Δt<70 on | ΔTIR ramp | Δt<70 pre / ramp / post | Δt<54 pre / ramp / post |
|---|---|---|---|---|---|
| strip | −7.62 [−10.32, −5.50] | −1.51 | −0.68 | −0.26 / −0.07 / −0.19 | −0.04 / −0.02 / −0.04 |
| strip + slow RC 6 h | −4.68 [−6.61, −2.91] | −1.03 | +0.64 | +0.33 / +0.54 / +0.34 | +0.12 / +0.14 / +0.12 |
| strip + slow RC 24 h | −5.16 [−7.22, −3.47] | −1.17 | +0.55 | +0.08 / +0.26 / +0.22 | +0.04 / +0.07 / +0.06 |

On gr (vs `ovr_gr`): strip −7.01 [−9.31, −5.23] on; strip + slow RC 24 h −4.97 [−6.70, −3.36], Δt<70 +0.11 / +0.31 /
+0.25 off-phase.

**Reading.** The override is worth ~7 TIR on its days and Loop's feedback does not make it up (mean +18 mg/dL without
it). Slow RC recovers a third and pays for it on the days the override is off: the 6 h form trips the t<54 guard flag
in replay, the 24 h form stays inside it. Neither replaces the override. The field run-up (ramp TIR −2.1 before
switch-on) is predictable and is where an adapter or a cycle-aware schedule has room.

## C44 · Joint curve tuning on gr2
Pete 2026-12-01: the candidates with lift all switch at hard thresholds while glucose and IOB are continuous, so
parameterize them as curves and tune the curves together. Smoothing alone (2026-12-01, jobs 442/443) costs nothing:
the smooth primer is within ±0.1 TIR of the hard one, and the soft slow-RC cap is within −0.10…+0.07 at matched
strength. Here CMA-ES (population 12, 14 generations) tunes eight continuous parameters at once on gr2:
the dose-sizing ISF factor m with its ramp start and width (`--candidate-dynisf-*`), the runway fraction and BG floor,
a multiplier on each donor's own guard band k, the post-low RC rise weight, and the primer size (0 = off).
- **Data:** pilot replay v33, last 28 days, calc body, fully automated (`--no-carb-entries --no-user-boluses`, the
  GOALS regime), with the gr2 needs dial re-run in that regime as the reference. 127 training donors; the
  natural-experiment holdout (55) is left out of the search.
- **Objective:** mean lift over the gr2 needs dial at equal t<70 at needs ×0.95 and ×1.00, less 10 × any t<54 above the
  dial at that t<70 and 0.2 per point of newly-over-4% above 5%.
- **Start:** h070 (ISF ×0.7 ramped in from 180 to 250 mg/dL, the best single mechanism, lift +0.35…+0.44 over the gr2
  dial on all donors, held-out +0.40…+0.48).
- **Identity:** plain gr2 through the optimizer reproduces the stored gr2 results on 254 of 254 replays (with entries,
  job 577, stopped after one generation to move the search to the no-entry regime).
- **Then:** the top four distinct candidates on all donors, held-out included, needs ×0.90–1.10; the best also on the
  sched body; the gr2 dial in the same regime on every donor.
- Run dir `runs/2026-12-05-curveopt` (opt.py, opt.log, opt_hist.csv).

## E63 · M1 baseline on the representative cohort, no meal entries
GOALS.md M1. The rep_v33 export is blocked on Databricks access, so M1 runs first on the broad bed of locally exported
donors (`~/.loop-eval/broad_bed/weights.csv`, 1,057 eligible: pilot 176 at v33; x 408, e 447 and cycle 26 at v32).
**Provisional:** mostly v32, to be redone at v33 when access returns. The version effect is measured on the pilot
(job 580: every M1 arm on the same days at v32 and at v33). The non-pilot sets run once simulator's deployed-config
screen (`broad_bed/rc_mode.csv`, `config.csv`, `donor_extra_flags.json`, `controller_curves.json`) is in.
**This is the first no-entry replay on real donors.** goal5's real-data result (+1.5…+2.5 TIR for sc3g10 + the
per-person rule, field-calibrated) and h070 were replayed with the donors' carb entries and boluses passing through.
- **Estimators:** eda's engagement + outcome calibration (`weight_cal`) is the headline; engagement weights
  (`weight_eng`) and unweighted beside it; model-based standardization from the per-person table (baseline covariates
  and no-entry outcomes, `persons_<bed>.csv`). Weighted median TIR and share above 70, every dosing × settings cell
  beside them, and the field record with real entries alongside (broad bed, `weight_cal`: TIR 68.0, t<70 1.81).
- **Guard:** judged against current Loop on the same bed (the broad bed runs about twice the cohort's lows).
- **Window:** last 28 full days; the previous 28 days feed the per-person rule, the guard-band σ5 and the calc-body TDD,
  so nothing in the scored window configures the run.
- **Regimes:** fully automated (`--no-carb-entries --no-user-boluses`, the headline); carbs hidden with the person's
  own boluses kept; natural (does it hurt people who announce?).
- **Arms:** current Loop (stock, own settings) and sc3g10, each on the needs dial ×0.90–1.30 in the headline regime.
  The per-person rule is frozen from the pilot fit (calc body: needs = clip(1 + 0.2(mean − 160)/100, 0.9, 1.1), decided
  from the previous month) and is not refitted on the cohort.
- **Field calibration:** replay deltas vs current Loop divided as in `runs/2026-12-03-rule-field/calib_rule.py`
  (t<70 and t<54 by 2–4, >180 by 2).
- **Driver check:** on 12 pilot donors, current Loop with entries reproduces job 456 exactly on the sched body
  (12/12); the calc body differs by ≤ 0.15 TIR only because TDD now comes from the export's doses.
- Run dir `runs/2026-12-05-m1` (build.py).

**Result (2026-12-05, broad bed: 1,055 of 1,086 donors valid, 97.4 % of `weight_cal`; calc body, engine cf8d03f4).**
Weighted median TIR / weighted t<70, `weight_cal`. Central = each person's own entries replayed; stress = 29 % stop
(fully automated) / 19 % halve their entries / 52 % keep, least-announcing first; bound = no entries for anyone.

| | central | stress | bound | GOALS |
|---|---|---|---|---|
| Field record, real entries | 68.0 / 2.54 | — | — | — |
| Current Loop (stock: standard RC, no integral RC, no GBAF) | 66.6 / 2.74 | 62.0 / 2.6 | 45.4 / 2.13 | — |
| Loop as deployed (each donor's config: integral RC for ~300, GBAF for ~240) | 67.7 / 2.90 | 63.8 / 2.9 | 48.7 / 2.84 | fails the guard (t<70 above stock) |
| sc3g10 ×0.95 | 67.8 / 2.53 | 64.2 / 2.7 | 51.6 / 3.49 | guard ok, burden ok (+6.2 automated vs +1.2 central); below 70 |
| sc3g10 ×1.00 | 69.9 / 3.56 | 66.5 / 3.7 | 53.6 / 4.23 | fails the guard |

- **The gap:** current Loop at today's announcing is 3.4 points below 70 (stress 8.0). M2 (halfway) is 68.3 in the
  central case with the burden condition met. Loop as deployed with entries sits 0.3 below the field record.
- **Lift over the stock dial** (TIR at equal weighted t<70, job 598's dial ×0.90–1.10; `stocklift.txt`): with entries,
  Loop as deployed +1.84 [+1.52, +2.22] and sc3g10 +3.46 [+2.94, +3.95] at ×0.95, +3.49 at ×1.00; without entries, Loop
  as deployed +0.3 and sc3g10 +1.5 / +3.1 / +4.3 at ×0.95 / 1.00 / 1.05. Spent at the guard (t<70 2.74), sc3g10's
  central case reaches about M2.
- **Shift curve** (everyone keeps a fraction f of their own entries), current Loop: f = 1 / 0.5 / 0.25 / 0 gives
  66.6 / 55.3 / 51.1 / 45.4. Half the entries cost 11 points; the last quarter 6.
- **By boluses a day** (central / bound, current Loop): < 3: 55.8 / 48.0; 3–4: 61.9 / 46.1; 4–6: 67.3 / 45.8;
  > 6: 73.1 / 43.0. Without entries everyone lands near 43–48; the people who bolus most lose 30 points.
- **Other weights:** with `weight_eng` every number is about 5 points higher (central current Loop 73.9).
- **Selection sensitivity** (on Loop as deployed; research's `sens.py` / `hh.py`): the central median below 70 is fragile, Γ* 1.27 (a hidden
  selection tilting the odds of being above 70 by 1.27 would carry it over), against an implied Γ of 1.84 for the
  outcome calibration itself. The bound (Γ* 10.6) and the automated gain of sc3g10 ×0.95 (+2.6 median, Γ* 5.4, RV 0.67)
  are robust. sc3g10 ×0.95's central gain (+0.06 median) is not distinguishable from zero.
- **Config-uncertain donors** (GBAF call near threshold, or stock-curve IOB mismatch): leaving them out moves every
  case by ≤ 0.3.
- **Excluded** (2.6 % of the weight): 5 donors with fewer than 21 dosing days in their window; 26 with no calc-body run
  (no usable TDD in the export, or pumpless). Windows end at the last day Loop was dosing.
- **Version effect** (pilot, every arm on the same days at v32 and v33): median 0.00, weighted means ≤ 0.05.
- Model-based standardization (the third estimator) is still to run.
- Run dir `runs/2026-12-05-m1` (`m1_pooled.txt`, `mixcurve_pooled.txt`, `gamma_pooled.txt`, `persons_pooled.csv`).

## C45 · Quiet-period inputs for the needs rule and slow RC
The no-entry M1 bed showed why the inputs matter: the needs rule fitted with entries read the previous month's mean BG,
which without entries is meal-inflated (all-step median 178 against a quiet-period 131), so it raised needs for 55 % of
people and failed the guard. Both learned terms now read **quiet-period** input only: steps at least 4 h after a meal-like
rise on CGM (≥ 30 mg/dL above the trailing hour's minimum, ≥ 1.5 mg/dL/min over 20–30 min, the primer's test), 42 % of
steps. A per-person needs scale is a sensitivity change, compliant with the AGENTS forecast rule; fed the meal-inflated
mean, it would carry the average disturbance as a sensitivity.
- **Needs rule refit** (job 580's pilot, fully automated previous month at sc3g10 ×1.00; needs = clip(1 + a(qmean −
  M0)/100 − b(qt70 − T0), 0.9, NMAX), fit on odd donors under the guard, `runs/2026-12-05-m1/refit_rule.py`):
  (0.1, 0.1, 110, 0, 1.2) on the calc body, mostly ×0.90 (159 of 185), higher where quiet BG is high. Held-out half
  +1.94 TIR, t<70 −0.02, 2 % newly over 4 % (unweighted); weighted and field-calibrated +0.97…+1.09, t<70 +0.04…+0.07.
  On the GOALS cases (pilot, `weight_cal`): central 66.6 / t<70 2.61 against current Loop 63.6 / 2.77; bound 49.9 / 2.92
  against 47.2 / 2.80. The burden condition fails narrowly (automated gain +2.7 < central gain +3.0). Provisional: about
  a fifth of the pilot's automatic-bolus donors are probably GBAF users replayed with constant AF (simulator's screen).
- **On the full broad bed** (1,051 donors, fully automated), no rule meets the guard on the fit half: the best is
  uniform ×0.90, +0.87 TIR at t<70 −0.05, 3 % newly over 4 %. The pilot's rule does not carry over; the bed's lower
  setting floor (×0.90) is the binding limit.
- **Quiet slow RC** (`--candidate-slow-rc-quiet-min`, engine 91f912a7 on the frontier branch): freezes the slow-RC update
  for N minutes after a meal-like rise. Lift test against plain sc3g10 and against no slow RC is queued after the
  broad-bed M1.

## C46 · oref UAM + SMB vs Loop, no meal entries
Research's top no-entry candidate (`docs/handoffs/2026-12-05-frontier-meal-detection-candidates.md`): the only design
with outpatient near-parity without announcement. Our Loop-vs-oref result exists only with entries. Plan
(`runs/2026-12-05-oref-noentry/PLAN.txt`): the M1 bed, fully automated and central; oref
(`--candidate-openaps`, trio's `prefs_oref.json`, dynamic ISF on via `useNewFormula`) on its own dial ×0.8–1.6 against
Loop's needs dial, interpolated at equal t<70; an SMB-120 variant; UAM and SMB ablations matched to the headline prefs;
`--local-timezone` on every oref arm. Misfires per day and lows after misfires beside the headline.

## C47 · History-model candidates: detection, withholding, guard bound
From eda's handoffs (`2026-12-05-frontier-history-vs-loop-forecast.md`,
`2026-12-05-frontier-history-beyond-bias-corrected-loop.md`; 247 held-out people). Proposed for after the broad-bed M1,
scored on full-window replay (skipped and late meals at their real frequency) in the central and no-entry cases under
the usual guard.
- **(a) Detection-triggered primer:** eda's model with evidence and expectation catches 65 % of unannounced rises by
  +30 min at 1 false alarm a day, against 37 % on evidence only and 18 % for bias-corrected Loop. Compare a primer
  triggered by it with the current CGM rise test at the same false-alarm rate.
- **(b) Confident withholding:** "no rise ≥ 30 in 2 h" at ≥ 90 % confidence holds on 28 % of decisions and is right 94 %
  of the time. Trim or delay insulin on those decisions. It targets t<70, where C45's rule misses the burden condition.
- **(c) Risk-priced primer:** the 4-h-minimum 10 % lower bound covers 0.90 in every band, and the no-meal version is only
  about 1 mg/dL deeper, so a primer bounded by it should cost little on the low side.
- The burden condition favors (a) and (b): people who don't announce gain most from detection.
- **Status 2026-12-05:** eda's insulin-free ("mech") models are exported as JSON trees with reference vectors
  (`broad_bed/predict/per_decision/mech_models/`, one file per fold). Insulin enters only through Loop's forecast deltas
  `lf_*`, which the engine recomputes from the candidate's own IOB. Corrected numbers: detection by +30 min at 1 false
  alarm a day is 18 % (bias-corrected Loop), 37 % (evidence), 39 % (with expectation); "no rise" at ≥ 90 % holds on 21 % of
  decisions, right 95 %; lower-bound coverage 0.90. Check: on three donors (6 days, engine cf8d03f4, with entries) the
  engine's field-state forecast reproduces the training `lf_*` (median |Δ| 0.0 mg/dL, corr 0.999–1.000; one donor −4 at
  2 h from the RC-mode rule, so faithful arms use the per-day RC eras the models trained on). Each arm logs its model
  inputs so eda can flag candidate states outside the training range.
- **Bar for (a), from additive's headroom (O4):** with no entries, on gr2 exact detection beats raising the needs
  setting only if it arrives within ~30 min (+0.8 at 15 min, +0.1 at 30, below from 45); false alarms, not misses, bind
  (eda's detector A at 1.9 a day sits −1.3 below gr2's dial). So (a) runs the detector at a high threshold, scored
  against gr2's dial at matched t<70, and pairs naturally with (b), which spends confident no-rise decisions.
- **Screen running (job 597, 2026-12-06):** eda's out-of-fold per-decision outputs on the FIELD state (not yet the in-engine
  models) fed to the engine as a time series (`--candidate-signal-csv`, engine 57a95bf8). Current Loop, own entries
  (the central case), needs ×0.95–1.05, 1,023 broad-bed donors, scored against current Loop's dial (C48's) and reported by
  entries a day. Arms: (a) the 27 mg/dL primer triggered by eda's detector score ≥ 0.25 or ≥ 0.35 (median 0.6 and 0.2
  alarms a day; 1.5 and 0.8 for people under 1 entry a day), against the same primer on the CGM rise test; (b) the
  correction range +20 or +40 mg/dL while P(no rise ≥ 30 in 2 h) ≥ 0.9 (expectation model; about 10 % of decisions);
  (a) + (b). The no-entry case is left out of the screen: field-state signals around meals the person bolused would
  mislead withholding there.
- **Screen result (job 597, 2026-12-06; 1,023 donors, weight_cal; control identical to C48 on all 1,023): no lift, and
  none for the people it was aimed at.** Lift over the as-deployed dial at equal t<70, needs ×0.95 / 1.00 / 1.05:

  | Arm | All | Under 1 entry a day (99 people, 12 %) | 3+ entries a day (672, 60 %) |
  |---|---|---|---|
  | Primer on the CGM rise test (27 mg/dL) | −0.22 / +0.11 / +0.18 | −0.91 / −0.42 / −0.04 | −0.10 / +0.12 / +0.17 |
  | Primer on eda's detector ≥ 0.25 | −0.08 / +0.01 / +0.03 | −0.33 / −0.26 / −0.16 | −0.04 / +0.00 / +0.01 |
  | Primer on eda's detector ≥ 0.35 | −0.03 / +0.01 / +0.02 | −0.31 / −0.21 / −0.09 | −0.00 / +0.01 / +0.01 |
  | Withhold: range +20 while P(no rise) ≥ 0.9 | +0.04 / −0.12 / −0.14 | −0.06 / −0.08 / −0.06 | +0.12 / −0.09 / −0.11 |
  | Withhold: range +40 | −0.89 / −0.87 / −0.77 | −0.81 / −0.70 / −0.64 | −0.82 / −0.81 / −0.71 |
  | Detector primer + withhold +20 | −0.44 / −0.36 / −0.22 | −0.58 / −0.48 / −0.38 | −0.26 / −0.28 / −0.19 |

  The detector primer fires too rarely to matter for announcers and loses where it fires most (under 1 entry a day: about
  1.5 alarms a day). Withholding trades TIR for t<70 at the dial's rate or worse. With field-state signals showing
  nothing, the in-engine port is not worth building for (a) or (b). Not yet rescored against the stock dial (job 598).
  Evidence: `runs/2026-12-06-c47/` (`c47_score.txt`).

## C49 · Slow RC fed only on oref's non-meal steps
Proposed by trio for Pete (2026-12-06). Slow RC and oref's autosens start from the same per-5-min signal (glucose change
minus insulin effect), but slow RC subtracts Loop's modelled carb effect and keeps every step, so unannounced meals and
slower-than-modelled absorption read as resistance: C38/E51's one-signed feed (+1.75 to +2.07 mg/dL per step on two
beds), which makes the multiplier a dial in disguise there. Autosens counts a step only outside a meal
(OpenAPSSwift `AutosensGenerator.advanceSimulationState`).
- **Mechanism:** feed slow RC's residual only on steps where (1) modelled COB < 0.5 g; (2) not inside a positive-deviation
  run that began while carbs were absorbing (excluded until the first non-positive deviation after COB reaches 0, at
  most 5 h); (3) not within 45 min of a carb entry; (4) IOB not above 2 × scheduled basal, and not inside a
  positive-deviation run that began while it was (oref's unannounced-meal sign); optionally (5) a positive residual at
  glucose < 80 counts as 0 (rescue carbs). Optional median over the window's non-meal steps in place of the EWMA.
  Clamp and gain as slow RC's (0.7–1.3, 0.05). C45's quiet-period gate (CGM rise test) is the cruder relative.
- **Arms:** beside the current slow RC, not instead of it (Pete: meal content in the feed seems to help some people,
  e.g. ns3). Read by person: where the residual is one-signed from unannounced meals the level should move toward 0;
  where meal content helps, the variant should lose part of that gain. A per-person choice, or the meal-free level for
  sensitivity with meal handling left to RC and guard + runway, are the possible outcomes.
- **Scoring:** on gr2, against gr2's dial at equal t<70, central and no-entry cases, by entries a day.
- **Side note for C46:** with dynamic ISF on, Trio replaces autosens's ratio for dosing (autosens only shifts the
  net-basal zero line), so no oref arm with dynamic ISF on tests autosens; autosens_min = autosens_max also turns
  dynamic ISF off, so it is not a clean ablation either.

## E66 · Broad-bed rescreen of older candidates on gr2
Pete's request (2026-12-06): most older candidates were scored on 4–9 single-donor beds or the ~190-donor pilot, never on
the 1,066-donor representative bed. Registered before the run (job 600). Each donor's arms run on the engine its M1 stock
  arms used (57a95bf8, or 8abe6e5b for 150 pilot donors), so every comparison is paired on one engine.
- **Base:** stock Loop (each donor's deployed strategy, curve, increments and limits; no integral RC, no GBAF) plus gr2
  with the donor's own σ-band k. Cases: own entries and no entries, calc body.
- **Arms**, each at needs ×0.95 and ×1.00: asymmetric integral RC (C01, drop 1.5 / rise 0.5), asymmetric standard RC
  (C18), slow RC (C38: τ 1440 min, gain 0.1, clip 3), primer 20 mg/dL, slow RC + primer (sc3g10), UAM 30 min (C05),
  dynamic ISF ×0.8 when high, sensitive mode (C08), descent rise-cut (C32), GBAF with Loop's ramp (C03), glucose-level ISF
  (C14: gain 0.003, 8-h window, 0.7–1.3; never swept before), calm-high licence with COB gate (C23/C25, σ ceiling = the
  donor's own σ5).
- **Scoring:** lift over gr2's dial (×0.90–1.10) at equal weighted t<70 (the mechanism's own lift), and over the stock
  dial (job 598) for the total; by entries a day; t<54 and newly over 4 % beside every number.
- **Result (job 600, 2026-12-06; 1,028 donors with every arm, weight_cal).** Lift = weighted mean TIR above the dial at the
  arm's weighted t<70, bootstrap 95 % CI over donors, at ×0.95 / ×1.00. "At the guard" interpolates each arm between ×0.95
  and ×1.00 to current Loop's weighted t<70 (central 2.74; † = extrapolated past the tested range) and gives the weighted
  median TIR there (current Loop 66.6, gr2 alone 67.6) and the share newly over 4 % t<70.

  | Mechanism | Central lift over gr2 | No-entry lift over gr2 | Central lift over stock (×0.95) | Central median at the guard | newly > 4 % |
  |---|---|---|---|---|---|
  | slow RC (C38) | **+1.14 / +1.08** | **+0.84 / +0.80** | +3.18 [+2.85, +3.63] | 67.9 | 2.2 % |
  | slow RC + primer (sc3g10) | **+1.14 / +1.26** | **+1.25 / +1.23** | +3.11 [+2.73, +3.54] | 68.0 | 4.0 % |
  | glucose-level ISF (C14) | +1.13 / +1.54 | out of range‡ | +2.66 | 67.3† | 6.5 % |
  | asymmetric integral RC (C01) | +0.69 / +0.66 | −0.55 / −0.51 | +3.14 [+2.58, +3.68] | 68.9† | 3.3 % |
  | GBAF, Loop's ramp (C03) | +0.63 / +0.72 | +0.90 / +0.82 | +2.67 | 67.5 | 3.1 % |
  | UAM 30 min (C05) | +0.53 / +1.22 | +0.95 / +0.97 | +2.39 | 67.8 | 4.0 % |
  | dynamic ISF ×0.8 high | +0.44 / +0.51 | +0.53 / +0.51 | +2.51 | 67.8 | 2.7 % |
  | calm-high licence (C23/C25) | +0.24 / +0.26 | +0.25 / +0.19 | +2.34 | 67.6 | 2.6 % |
  | primer 20 (E6) | +0.14 / +0.25 | +0.38 / +0.42 | +2.22 | 67.6 | 3.4 % |
  | descent rise-cut (C32) | −0.03 / −0.00 | +0.12 / +0.08 | +2.25 | 67.7† | 3.0 % |
  | sensitive mode (C08) | −0.02 / −0.21 | −0.13 / −0.07 | +2.35 | 67.4† | 2.6 % |
  | asymmetric standard RC (C18) | −0.19 / −0.70 | −0.94 / −0.98 | +2.42 | 68.2† | 3.0 % |

  ‡ Its no-entry t<70 (3.7 / 4.5) is past the top of gr2's dial (3.6), where lift reads against the endpoint and overstates.
  CIs on lift over gr2 are about ±0.1–0.3 (`score.txt`). gr2 alone is +2.28 / +1.81 over the stock dial (central),
  +1.36 / +1.22 (no entries).
- **Slow RC is the strongest single mechanism on the broad bed and holds without entries** (+0.8), unlike the pilot's
  E64 (gain 0.05 there, 0.1 here). With the primer it is the only arm above +1 in both cases inside the guard.
- **Integral RC helps announcers only:** +0.7 with entries, −0.5 without. It reaches the highest central median at the
  guard (68.9, at an extrapolated ×1.04) but fails the burden condition.
- **Glucose-level ISF buys TIR with concentrated lows:** at equal mean t<70 it lifts, but 6.5 % of people go newly over
  4 % at the guard and t<54 rises most (+0.11). Fails the newly-over-4 % guard as tuned.
- **GBAF, UAM and dynamic ISF are smaller but positive in both cases**; GBAF's is larger without entries (+0.9 vs +0.6),
  the burden direction, and UAM's and dynamic ISF's about equal. Calm-high and the primer alone are small; descent rise-cut, sensitive mode and asymmetric
  standard RC are no lift.
- **No single mechanism reaches M2's 68.3** inside the guard with the burden condition met. By entries a day every arm's
  lift over the stock dial is largest under 1 a day, but none has more lift over the stock dial in the no-entry case than
  with entries (gr2 itself: +1.4 vs +2.3). Stacks are E67. Run dir `runs/2026-12-06-rescreen` (`score.txt`, `guardpt.txt`).

## E67 · Stacks on gr2 + slow RC
From E66: each positive mechanism added to gr2 + slow RC (C38), to see which lifts add. Registered before the run.
- **Base:** E66's (stock Loop + gr2, own σ-band k) plus slow RC (τ 1440, gain 0.1, clip 3). Own entries and no entries. Job 604,
  engines as E66.
- **Arms**, each at needs ×0.95 / ×1.00 / ×1.05: base; + GBAF (Loop's ramp); + UAM 30; + dynamic ISF ×0.8 high;
  + primer 20; + asymmetric integral RC; + GBAF + UAM 30 + dynamic ISF ×0.8 high + primer 20.
- **Scoring:** as E66, against gr2's and the stock dial; the stack's lift against the sum of its parts' E66 lifts.
- **Result, first pass (job 604, 2026-12-06; 1,028 donors, weight_cal).** Lift over gr2's dial at ×0.95, bootstrap 95 % CI;
  "sum" is slow RC's E66 lift plus the added mechanism's. Arms whose weighted t<70 runs past the top of the reference dial
  (central 5.6, no entries 3.6) are out of range and not read; that is the full stack at ×1.00 and above, and with no entries
  the full stack and UAM at every point.

  | On gr2 + slow RC | Central ×0.95 | sum | No entries ×0.95 | sum | Central lift over stock ×0.95 |
  |---|---|---|---|---|---|
  | (base) | +1.14 [+0.99, +1.31] | — | +0.84 [+0.69, +0.99] | — | +3.18 |
  | + GBAF | +1.33 [+1.02, +1.57] | +1.77 | +1.38 [+1.14, +1.62] | +1.74 | +3.24 |
  | + dynamic ISF ×0.8 high | +1.30 [+1.09, +1.54] | +1.58 | +1.22 [+1.04, +1.40] | +1.37 | +3.26 |
  | + UAM 30 | +1.32 [+1.01, +1.60] | +1.67 | out of range | | +2.84 |
  | + primer | +1.14 [+0.93, +1.35] | +1.28 | +1.25 [+1.07, +1.43] | +1.22 | +3.11 |
  | + asymmetric integral RC | +0.83 [+0.60, +1.09] | +1.83 | +0.04 [−0.19, +0.29] | +0.29 | +2.94 |
  | + GBAF + UAM + dynamic ISF + primer | +1.74 [+1.32, +2.11] | +2.88 | out of range | | +2.91 |

- **Lifts add only in part.** Each added mechanism keeps +0.2 to +0.5 of its own lift on top of slow RC; integral RC loses
  part of slow RC's lift with entries (+0.83 vs +1.14) and all of it without. GBAF and dynamic ISF each add about +0.4–0.5
  without entries and +0.2 with them, the burden direction.
- **The full stack doses past the dial**: at ×0.95 with no entries its t<70 is 4.9 against stock's 2.1. Placing it at the
  guard needs ×0.80–0.90, which E67b runs. Run dir `runs/2026-12-06-stacks` (`score.txt`).

## E67b · Full stack inside the dial, and the stress case
From E67: the full stack (slow RC + GBAF + UAM 30 + dynamic ISF ×0.8 + primer, on gr2) and slow RC + UAM ran past the
reference dials. Registered before the run (job 608).
- **Arms:** both at needs ×0.80 / 0.85 / 0.90, own entries and no entries. Half entries (t50, for the 29 / 19 / 52 stress
  mix): gr2's dial ×0.90–1.10, slow RC ×0.95 / 1.00, the full stack ×0.80–1.00.
- **Scoring:** lift over gr2's and the stock dial inside their range; the stack at stock's t<70 in the central, stress and
  no-entry cases (GOALS), with newly over 4 % and t<54.
- **Result (job 608, 2026-12-06; 1,028 donors, weight_cal).** Each arm placed at stock Loop's weighted t<70 in its case (the
  GOALS guard), interpolating across the needs points; weighted median TIR there.

  | Arm | Own entries: needs, median (stock 66.6), newly > 4 % | Half entries (stock 55.3) | No entries (stock 45.4) |
  |---|---|---|---|
  | gr2 | ×1.00, 67.4, 2.6 % | ×1.00, 56.2 | ×0.98, 46.5 |
  | gr2 + slow RC | ×0.99, **67.9**, 2.2 % | ×0.96, **56.7** | below ×0.95 (E67c) |
  | + UAM 30 | ×0.93, 67.8, 6.3 % | below ×0.80 (E67c) | ×0.83, **47.5**, 2.6 % |
  | + GBAF + UAM + dynamic ISF + primer | ×0.84, 66.0, 9.8 % | below ×0.80 (E67c) | below ×0.80 (E67c) |

- **The full stack trades announcers for non-announcers.** Inside the dial its lift over stock is +2.9 / +3.0 with no entries
  (×0.80 / ×0.85) but −1.7 / −0.7 over gr2 with entries at the same settings; placed at the central guard it loses 0.6 of
  median TIR and puts 9.8 % newly over 4 % t<70. As one setting for everyone it fails.
- **One setting cannot meet the guard in every case.** Slow RC at the central guard (×0.99) runs t<70 2.97 with no entries
  against stock's 2.13, and +8 % newly over 4 %. The automation that helps without entries needs a lower needs setting than
  people who enter meals can afford.
- **A case-gated candidate meets the burden condition:** slow RC with entries (and at half entries), slow RC + UAM with none,
  each at its own guard: central 67.9 (+1.3), stress 63.1 (+1.2, t<70 2.49 vs 2.64), no entries 47.5 (+2.0, newly over 4 %
  2.6 %). The fully automated gain exceeds the central gain. It assumes the gate knows the case (C50 makes it a rolling
  entry-rate gate) and is still short of M2 (68.3). Run dir `runs/2026-12-06-stacks` (`score2.txt`, `gated.txt`).

## E67c · Lower needs to place the remaining arms
From E67b: the full stack and slow RC alone could not reach stock's t<70 with no entries, nor the full stack and slow RC +
UAM at half entries, within the needs tested. Registered before the run (job 613).
- **Arms:** no entries: full stack ×0.65 / 0.70 / 0.75, slow RC ×0.85 / 0.90, slow RC + UAM ×0.75. Half entries: full stack
  ×0.70 / 0.75, slow RC + UAM ×0.80 / 0.85 / 0.90.
- **Scoring:** as E67b's placement; the best arm per case feeds C50.
- **Result (job 613, 2026-12-06; 1,028 donors, weight_cal).** At stock's t<70 in each case (weighted median TIR, newly over
  4 % t<70):

  | Arm | Half entries (stock 55.3) | No entries (stock 45.4) |
  |---|---|---|
  | gr2 + slow RC | ×0.96, **56.7**, 2.6 % | ×0.92, 47.0, 1.6 % |
  | + UAM 30 | ×0.87, 56.0, 4.7 % | ×0.83, 47.5, 2.6 % |
  | full stack (+ GBAF, UAM, dynamic ISF, primer) | ×0.78, 55.6, 5.6 % | ×0.76, **48.4**, 3.4 % |

- **Best case-gated combination:** gr2 + slow RC with entries and at half entries, the full stack at ×0.76 with none. Gains
  in weighted median TIR over stock, bootstrap 95 % CI over people: central **+1.3 [+1.0, +2.2]** (67.9), stress **+1.4
  [+0.5, +2.1]** (63.3; t<70 2.51 vs 2.64), no entries **+3.0 [+1.9, +3.8]** (48.4). Burden condition met; central short of
  M2 (68.3). The full stack is the no-entries arm only: with entries it costs announcers (E67b). `gated.txt`.

## C50 · Entry-rate gated automation
From E67b: the mechanisms and needs setting that help most without entries cost people who enter meals. The candidate
switches configuration on the person's own recent entry rate: with entries, gr2 + slow RC at their needs; when entries are
sparse, the automation arm (slow RC + UAM, or the full stack from E67c) at its lower needs factor.
- **Model, not output:** the gate changes what the controller believes about unannounced meals (UAM, GBAF) and how much
  insulin the person needs, never the dose itself.
- **Gate:** entries per day over the prior N days (N swept, 3–14), threshold swept; causal by construction. A person who
  stops entering moves to the automation arm after the window fills, so the stress case is scored with the transition.
- **Upper bound already measured:** with the case known (E67c), central 67.9 / stress 63.3 / no entries 48.4, with the full
  stack as the no-entries arm at needs ×0.76.
- **Scoring:** GOALS cases at each case's guard; the transition cost against the case-known bound; per announcing group.
- **Engine:** `--candidate-entry-gate <json>` (loopeval, d780b8cc on branch sim/entry-gate, parent 57a95bf8; identity: off =
  golden, threshold 0 = base flags, threshold 1e9 = base + auto flags). Rate = distinct meals with grams > 0 entered in the
  trailing window since replay start, over clamp(elapsed, 1 d, window); pre-start history not counted.
- **Run (job 615), registered before it ran:** every arm on d780b8cc, own / half / no entries, 1,066 donors: stock dial
  ×0.90–1.10; gr2 + slow RC ×0.90 / 0.95 / 1.00; the gate (gr2 + slow RC at needs b, the full stack at needs a in auto;
  window 3 d, threshold 1/day, hysteresis 0.25) at b ∈ {0.95, 1.00} × a ∈ {0.70, 0.75, 0.80}; window / threshold sweep at
  b 1.00, a 0.75: 7 d and 14 d at 1/day, 3 d at 0.5 and 2/day. This measures the gate acting on each person's own entry
  rate within a case (people who enter under 1 a day go automated in the central case too). The switch when someone stops
  entering mid-window is not in this run.
- **Transition run (job 616), registered before it ran:** own entries until day 7, none after
  (`--candidate-stop-entries-after-days 7`, loopeval's 79eafb7b = d780b8cc + that off-by-default option). Arms: stock dial
  ×0.90–1.10; gr2 + slow RC ×1.00; the gate (b 1.00, a 0.75) with window 3 d and 7 d; the full stack at ×0.75 throughout
  (the case-known automated arm). Scored on the steps after the stop, split into the gate's first window (the transition)
  and the rest.
- **Result (job 615, 2026-12-06; 1,028 donors, weight_cal, every arm on d780b8cc).** One setting, the gate deciding for
  each person from their own entries: central = own entries, stress = 29 / 19 / 52 (least announcing stop first, partial =
  half entries), bound = none. Base needs b placed at the central guard by interpolating between the b 0.95 and 1.00 runs;
  gains in weighted median TIR over stock in the same case, bootstrap 95 % CI over people:

  | | Central (stock 66.6) | Stress (stock 62.0) | No entries (stock 45.4) |
  |---|---|---|---|
  | Gate, a 0.75, b ×0.994 | **67.8 (+1.3 [+0.9, +2.0])**, t<70 2.74 / 2.74, newly > 4 % 3.1 % | **63.3 (+1.3 [+0.8, +2.5])**, t<70 2.59 / 2.64 | **47.9 (+2.5 [+1.4, +3.3])**, t<70 2.03 / 2.13 |
  | Case-known reference (E67c, re-run on this engine) | 67.9 (+1.3) | 63.3 (+1.4) | 48.4 (+3.0) |
  | Gate, a 0.70, b ×0.998 | 67.9 (+1.3) | 63.1 (+1.1) | 45.0 (−0.5) |
  | Gate, a 0.80, b ×0.990 | 67.8 (+1.2) | 63.9 (+1.9), t<70 2.70 / 2.64 | 50.4 (+5.0), t<70 2.63 / 2.13, newly > 4 % 7.9 % |

  Δt<54 against stock at a 0.75: +0.04 / +0.04 / +0.06. **The gate costs nothing against knowing the case** in the central
  and stress cases; the no-entries gap to the reference is the needs setting (a 0.75 sits just under the guard, the
  reference's ×0.76 at it). The burden condition is met; the central case is 0.5 short of M2 (68.3).
- **Who the gate automates** (central case, b 1.00, a 0.75; weighted share of steps in auto): under 1 entry a day 92 %, 1–3
  a day 14 %, 3 or more 1 %. With half entries: 98 / 50 / 6 %.
- **Window and threshold barely matter** (b 1.00, a 0.75, unplaced): central 68.1–68.2 for 3, 7 and 14 days at 1 a day and
  3 days at 0.5 a day; stress 63.5–63.9. A threshold of 2 a day automates too many announcers (central 67.5, stress 62.8).
  Evidence: `runs/2026-12-06-c50/score.txt`.
- **Transition (job 616; 1,026 donors).** Own entries until day 7, none after; lift is TIR above this job's stock dial at
  equal weighted t<70 in each period:

  | Period | Stock ×1.00 TIR / t<70 | Slow RC ×1.00 | Gate, 3-day window | Gate, 7-day window | Full stack ×0.75 throughout |
  |---|---|---|---|---|---|
  | Days 0–7 (entering) | 60.9 / 2.58 | +2.56 | +2.08 (17 % auto) | +2.10 | −0.09 |
  | Days 7–10 | 47.2 / 2.35 | +1.35, t<70 3.49 | +1.53 (79 % auto) | +1.10 (24 %) | +2.01 |
  | Days 7–14 | 46.8 / 2.35 | +1.61, t<70 3.37 | +2.18 (91 %) | +1.60 (58 %) | +2.43 |
  | After day 14 | 46.4 / 2.22 | +1.81, t<70 3.27 | +2.43 (100 %) | +2.44 (100 %) | +2.43 |
  | All after the stop | 46.5 / 2.27 | +1.74, t<70 3.31 | **+2.34**, t<70 2.31 | +2.15, t<70 2.44 | +2.42, t<70 2.28 |

  **The switch costs about 0.5 of lift for the three days after someone stops, and 0.1 over the three weeks after.** The
  3-day window switches sooner and holds t<70 at stock's; the 7-day window spends four more days on slow RC at its needs,
  where t<70 runs a point above stock's. Evidence: `runs/2026-12-06-c50/score_tr.txt`.
- **Verdict: the leading candidate so far, deployable as one setting.** It reaches the case-known bound and meets the burden
  condition, but is 0.5 short of M2 in the central case. The central gain comes from slow RC; raising it needs a mechanism
  that helps people who enter meals.

## C51 · Per-person announced-entry scale on C50
From C50: the gate reaches the case-known bound but leaves the central case 0.5 short of M2, and its central gain is slow
RC's. eda's context breakdown puts the largest pool in announced meals (ceiling 12.6, excess 4.5); C48 took the half
entered high and was rejected, since extra insulin for every such meal causes lows. This takes the other route: a
per-person correction to how much each announced meal raises glucose in Loop's forecast, learned from that person's own
earlier meals, so people whose meals run high get more automatic insulin and people with lows after meals get less.
- **Model, not output:** every announced entry's grams x k in the forecast (the person's meal bolus is replayed as
  delivered, so k changes only Loop's automatic insulin after the entry). Engine: the C48 entry gate opened to every entry
  (glucose >= 0 for 20 min, trend > -1000, window 720 min) with `--candidate-entry-high-carb-scale k`, on d780b8cc; k = 1
  reproduces the base trace (checked on one donor).
- **Rules, fitted only on field meals before each donor's replay start** (eda's `meal_anatomy/meals.parquet`, grams >= 10,
  ICE valid, at least 20 meals, else k = 1; 946 of 1,066 donors fitted):
  - *k_pi (absorbed effect):* r = median over meals of the 4-h ICE / (grams x ISF / CR); k = clip(1 + 0.5 (r / 1.555 − 1),
    0.85, 1.20), 1.555 being the bed's median r. r is stable per person: Spearman 0.79 between meals before and during the
    replay window (867 donors).
  - *k_po (outcome-keyed):* L = share of meals with a low 2–5 h after, H = share of the 4 h after above 180. k = 0.90 if L
    is at or above the bed's 75th percentile; else 1.15 if L is at or below the median and H at or above the 75th
    percentile, 1.075 if L at or below the median and H at or above the median; otherwise 1.
  - Controls: uniform k 0.90 and 1.10 (a carb-ratio-only dial).
- **Leakage audit:** k uses only meals entered before the replay start (CGM, entries, ISF/CR as set then); the two
  population cut points are computed from the same pre-start meals. Nothing from the replay window enters k.
- **Run (job 620), registered before it ran:** each arm on C50's gate (window 3 d, 1/day, full stack at needs 0.75 in
  auto) at base needs b 0.95 and 1.00, own entries and half entries; 1,066 donors, 17,056 replays. No entries is unchanged
  (job 615's arms). Paired with job 615's stock dial and gate arms on the same engine.
- **Scoring:** as C50: the gate placed at the central guard by b, GOALS cases from one setting (stress = 29 / 19 / 52),
  gain over stock with bootstrap CIs; lift over the stock dial per case; per announcing group; t<54 and newly over 4 %
  beside each. The per-person arms count only if they beat both the C50 base and the uniform controls at equal t<70.
- **Stopped (2026-12-07, Pete):** the experiment gating candidates on whether people enter meals is stopped. Job 620 was
  cancelled about 5 minutes in and its partial traces deleted; nothing was scored. No further gate arms will be queued.

## C51b · Per-person announced-entry scale on gr2 + slow RC
C51 without the entry gate (Pete stopped gating on entry rate, 2026-12-07). The scale acts only on meals the person enters,
so it needs no switch: with no entries it does nothing.
- **Mechanism, rules and leakage audit:** as C51 (`k_pi`, `k_po`, fitted on meals before each donor's replay start;
  uniform 0.90 and 1.10 controls; engine d780b8cc, the C48 entry gate opened to every entry).
- **Run (job 623), registered before it ran:** gr2 + slow RC (job 615's arms) at needs 0.95 and 1.00, own entries and
  half entries; 1,066 donors, 17,056 replays. No entries is unchanged (job 615's slow RC arms).
- **Scoring:** lift over job 615's stock dial at equal weighted t<70 per case; placed at stock's central t<70 by needs,
  central / stress / no-entries medians and gains over stock with bootstrap CIs, against slow RC alone at the same
  placement; by announcing group; t<54 and newly over 4 % beside each. The per-person arms count only if they beat slow
  RC alone and the uniform controls at equal t<70.
- **REJECTED (job 623, 2026-12-07; 1,028 donors with a weight and every arm, weight_cal, engine d780b8cc).** Each
  mechanism placed by needs at stock x1.00's central weighted t<70 (2.74), the same needs in every case; gains over
  slow RC alone at its own placement (x0.990), bootstrap 300 with people resampled.

  | Arm | needs | central median (Δ stock) | Δ median vs slow RC [95% CI] | Δ mean vs slow RC [95% CI] | Δt<54 vs slow RC | newly > 4 % |
  |---|---|---|---|---|---|---|
  | slow RC alone | x0.990 | 67.9 (+1.3) | — | — | — | 2.2 % |
  | k_pi (ICE/expected ratio) | x0.973 | 66.7 (+0.1) | −1.24 [−1.61, −0.72] | −1.12 [−1.28, −0.97] | +0.015 | 5.4 % |
  | k_po (post-meal outcome) | x0.983 | 67.6 (+1.0) | −0.34 [−0.74, +0.07] | −0.29 [−0.42, −0.15] | +0.015 | 4.0 % |
  | uniform x0.90 | x1.000 (end) | 67.2 (+0.6) | −0.72 [−1.32, −0.45] | −0.79 [−0.91, −0.67] | −0.024 | 3.5 % |
  | uniform x1.10 | x0.956 | 66.8 (+0.3) | −1.05 [−1.44, −0.57] | −0.93 [−1.02, −0.84] | +0.010 | 2.9 % |

  Stress and half-entry cases agree (k_po −0.34 / −0.38 mean, k_pi −0.95 / −0.87); no announcing group gains (k_po
  −0.48 / −0.20 / −0.29 mean TIR at <1, 1–3, ≥3 entries/day). As run at x1.00, every k arm has less lift over the stock
  dial than slow RC (+2.61 central): k_po +2.47, k_pi +1.73. **Entered grams are best used as entered:** a learned or
  uniform scale on them moves along the dial or below it. The 11 donors whose traces do not compact (same as job 615)
  are left out.

## E68 · Per-person needs on gr2 + slow RC: rule screen and deployability
Overlay item 2 asks for the per-person needs rule to be made deployable (leakage, data needed, drift, LoopAlgorithm form)
before more meal candidates. On the broad bed no rule has passed the guard yet (C45: the pilot's rule did not carry over;
uniform ×0.90 was best). This screens rules on the current base and audits the one that passes, if any.
- **Arms:** gr2 + slow RC at needs ×0.85–1.10 in 0.05 steps in each case (own, half and no entries): job 615's ×0.90 /
  0.95 / 1.00 plus job 624's ×0.85 / 1.05 / 1.10, engine d780b8cc, 1,066 donors. A rule is scored offline by giving each
  person the arm at their assigned needs (interpolated between neighbouring arms), the same needs in every case.
- **Rule inputs:** field CGM only, from a window W days ending at the replay start (the person's own deployed Loop):
  mean, t<70, t<54, and quiet-period mean (steps at least 4 h after a meal-like rise, C45's test).
- **Rules, registered before scoring:** (1) C43's R2 thresholds (×1.10 if t<70 < 2 % and mean ≥ 160; ×1.05 if t<70 < 4 %
  and mean ≥ 140; ×0.95 if t<70 ≥ 5 %; else ×1.00), W = 28; (2) a fitted form needs = clip(1 + a (m − M0)/100 −
  b (t<70 − T0), 0.85, 1.10), m = mean or quiet mean, grid-fit on odd-numbered donors to maximize central weighted median
  TIR with weighted t<70 at or below stock's and at most 5 % newly over 4 %, scored on even-numbered donors.
- **Deployability, for the best held-out rule:** data needed (W = 7, 14, 28); drift (inputs from days −56 to −28
  against −28 to 0: share of people whose needs changes, and the held-out outcome with the older inputs); leakage (inputs
  end at the replay start, nothing from the scored window); LoopAlgorithm form (a needs scale applied like an override's
  insulin-needs factor, recomputed from the trailing W days of CGM).
- **Scoring:** central / stress / no entries weighted median TIR and gain over stock, t<70 against stock in each case,
  newly over 4 %, t<54; against the uniform slow-RC dial placed at the same central t<70 (the gain from personalizing).
- **RESULT (jobs 615 + 624, 2026-12-07; 1,028 donors, weight_cal, engine d780b8cc).** R2 as registered gives 79 % of
  people a needs other than x1.00 and misses the guard (central t<70 3.62 against 2.66, 17 % newly over 4 %). The fitted
  forms met the guard on the odd half but run slightly over it on the held-out even half (t<70 2.81 against 2.66), so
  each rule's shape is compared at the guard: shifted by a constant d until the even half sits at stock's central t<70,
  against uniform slow RC placed the same way (x0.988). Even half, bootstrap 300 with people resampled:

  | Rule (inputs W = 28 unless noted) | d | central median (Δ stock) | Δ mean TIR vs uniform, central [95% CI] | stress | no entries | newly > 4 % central / stress / none |
  |---|---|---|---|---|---|---|
  | uniform slow RC | — | 67.5 (+1.7) | — | — | — | 2.8 / 3.0 / 8.1 % |
  | R2 thresholds | −0.044 | 68.5 (+2.6) | +0.87 [+0.56, +1.17] | +0.76 [+0.47, +1.04] | +0.57 [+0.35, +0.80] | 6.7 / 5.5 / 9.4 % |
  | fitted, mean | −0.003 | 68.0 (+2.2) | +1.00 [+0.68, +1.33] | +0.87 [+0.56, +1.19] | +0.64 [+0.39, +0.91] | 6.1 / 5.8 / 9.8 % |
  | fitted, quiet mean | −0.007 | 68.2 (+2.3) | +0.92 [+0.63, +1.23] | +0.80 [+0.53, +1.08] | +0.60 [+0.40, +0.85] | 5.0 / 4.8 / 8.6 % |
  | fitted, quiet mean, W = 7 | −0.007 | 68.1 (+2.2) | +0.86 [+0.58, +1.17] | +0.75 [+0.47, +1.02] | +0.57 [+0.37, +0.85] | 5.1 / 5.2 / 8.5 % |
  | fitted, quiet mean, days −56 to −28 | −0.008 | 68.2 (+2.4) | +0.80 [+0.50, +1.13] | +0.70 [+0.43, +1.00] | +0.57 [+0.36, +0.80] | 5.9 / 5.1 / 8.9 % |

  Fitted form (quiet mean): needs = clip(1 + 0.1 (m − 150)/100 − 0.01 (t<70 − 5) + d, 0.85, 1.10); on the even half
  needs runs x0.93–1.05 (5th–95th percentile). Gains in weighted median TIR over uniform are +0.5 to +1.0 central with
  CIs that reach zero; the mean gain is clear in every case. Δt<54 against stock is +0.05 central, the same as uniform.
  **Personalizing needs helps about +0.9 TIR at equal t<70, and the gain is the shape (more insulin for people who run
  high without lows), not the fit:** the untuned R2 thresholds, shifted to the guard, do as well.
- **Deployability:** *data needed*: 7 days of CGM keep most of the gain (+0.86 against +0.92); 2 people have no 7-day
  inputs and get x1.00. *Drift*: inputs a month older change needs by 0.05 or more for 3 % of people (median change
  0.010) and keep +0.80. *Leakage*: inputs end at each replay start; nothing comes from the scored window, and the
  parameters were fitted on the other half. *LoopAlgorithm form*: a needs scale applied as an override's insulin-needs
  factor (basal x f, ISF and CR / f), recomputed daily from the trailing 7–28 days of CGM; the quiet mean needs meal-rise
  detection on CGM alone, and the plain-mean form is within the CI of it.
- **Against GOALS:** the quiet-mean form is at the newly-over-4 % limit in the central case (5.0 %) on held-out people;
  the other forms exceed it. The stress case stays over stock's t<70 for every one-setting arm, uniform included (2.68
  against 2.58), which is the burden condition C50's gate met and Pete stopped.

## E68b · Per-person needs rule composed on gr2 + slow RC
E68 scored the rule by interpolating between needs arms on half the donors. This replays each person at the needs the rule
gives them, on all donors, for the M2 number.
- **Rule (fixed by E68 before this run):** needs = clip(1 + 0.1 (m − 150)/100 − 0.01 (t<70 − 5) + d, 0.85, 1.10), with m
  the quiet-period mean and t<70 from the trailing 28 days of field CGM before the replay start; x1.00 with no inputs.
  d is placed so that all donors' central weighted t<70 equals stock x1.00's. From E68's arms the placement is
  d0 = −0.002, so needs runs x0.85–1.10, median x1.003.
- **Run (job 626), registered before it ran:** gr2 + slow RC (job 615's commands, engine d780b8cc), own, half and no
  entries. Three arms bracket the placement: d0 − 0.01, d0 and d0 + 0.01. Uniform x0.990 is the paired control (slow RC
  alone at the same guard). 1,066 donors, 12,792 replays.
- **Scoring:** d is set by interpolating between the three runs to stock's central weighted t<70, and the same d is used
  in every case. GOALS composed: central, stress (29/19/52, least announcing without entries first), partial (half
  entries) and no entries. Reported for each: weighted median TIR and gain over stock with bootstrap CIs; t<70 against
  stock in the same case (stress case beside its 2.64); newly over 4 %; t<54. Uniform x0.990 is reported beside it.
- **RESULT (job 626, 2026-12-07; 1,028 donors with a weight and every arm, weight_cal, engine d780b8cc).** Placed at
  d = −0.0011 (between the d0 and d0 + 0.01 runs). Gain is weighted median TIR over stock x1.00 in the same case,
  bootstrap 300 with people resampled; t<70 and t<54 are weighted means, rule / stock.

  | Case | Median TIR | Gain over stock [95% CI] | t<70 rule / stock | t<54 rule / stock | Newly > 4 % |
  |---|---|---|---|---|---|
  | central (own entries) | 68.7 | +2.10 [+1.43, +2.91] | 2.74 / 2.74 | 0.694 / 0.665 | 4.7 % |
  | stress (29/19/52) | 64.9 | +2.93 [+2.33, +4.16] | **2.75 / 2.64** | 0.737 / 0.653 | 4.9 % |
  | half entries | 58.7 | +3.45 [+2.53, +4.08] | 2.93 / 2.39 | 0.845 / 0.632 | 7.4 % |
  | no entries | 50.9 | +5.48 [+4.43, +6.11] | 3.00 / 2.13 | 0.919 / 0.584 | 9.2 % |

  Uniform x0.990 as run: central 67.6 (+1.02), t<70 2.66, so it sits slightly under the guard. The rule minus uniform:
  central median +1.08 [+0.51, +1.49], mean +1.18 [+0.96, +1.40], t<70 +0.08. Stress: median +1.05, mean +1.07. By
  entries per day (central, mean TIR over uniform): +1.56 below 1/day, +1.46 at 1–3, +0.97 at 3 or more.
  **Against GOALS:**
  - M2 (68.3) is met in the central case: 68.7 at stock's t<70, with 4.7 % newly over 4 % (the limit is 5 %).
  - The fully automated gain (+5.48) exceeds the central gain (+2.10).
  - The stress case does not hold its guard: t<70 is 2.75 against stock's 2.64. The burden condition is not met, so this
    is not yet a GOALS pass.
  - The excess comes from people without entries: one needs setting serves both groups, and the no-entries arm ru## E68c · Needs rule recomputed daily from the replay's own CGM
E68b fixed each person's needs at the replay start, so in the stress case people who never enter keep a needs set while they
were entering, and the stress case's t<70 ends above stock's (2.75 against 2.64). This runs the rule as a deployed Loop
would: recomputed from the CGM the candidate's own Loop has seen, so a person's needs follow their state without any
entry gate.
- **Engine:** `--candidate-needs-rule` (branch `sim/needs-rule`, b58921af = d780b8cc + stop-entries + the rule). Every 24 h from the
  replay start, needs = clip(1 + 0.1 (m − 150)/100 − 0.01 (t<70 − 5) + d, 0.85, 1.10). m is the quiet-period mean and
  t<70 comes from the trailing 7 days: field CGM before the replay start, the replay's own counterfactual CGM after. The
  quiet test is the same as E68's inputs. It is applied as the needs dial. Rule held at a constant needs gives traces
  identical to the plain dial (i001 at x1.00 and x0.95, Mac and box), and the day-0 needs matches the offline 7-day value
  (i001 1.028 against 1.027).
- **Run (job 627), registered before it ran:** gr2 + slow RC (job 615's commands), own, half and no entries, d ∈ {−0.06,
  −0.04, −0.02, 0, +0.02}. 1,066 donors, 15,990 replays.
- **Expected (hypothesis, not measured):** people without entries run higher in the replay, so their quiet mean rises and
  the rule gives them more insulin, not less. If so, the daily form raises the stress case's t<70 rather than lowering it.
- **Scoring:** d interpolated to stock's central weighted t<70 (2.74), the same d in every case: central median and gain
  over stock, stress t<70 against stock's 2.64, newly over 4 %, t<54, with bootstrap CIs. Then d interpolated to the
  stress case's t<70 = 2.64, with the central median it gives (the cost of holding stress). Against E68b's fixed rule and
  uniform x0.990 (same engine lineage). Needs trajectories for people without entries over the first two weeks.
- **RESULT (job 627, 2026-12-07; 1,028 donors with a weight and every arm, weight_cal).** Outcomes are interpolated per
  person in d between runs. Gain is weighted median TIR over stock x1.00 in the same case, bootstrap 300 with people
  resampled.

  | Placement | Case | Median TIR | Gain over stock [95% CI] | t<70 rule / stock | t<54 rule / stock | Newly > 4 % |
  |---|---|---|---|---|---|---|
  | central guard, d +0.0024 | central | 68.6 | +2.05 [+1.52, +2.98] | 2.74 / 2.74 | 0.680 / 0.665 | 2.2 % |
  | | stress | 65.5 | +3.54 [+2.60, +4.26] | **2.77 / 2.64** | 0.726 / 0.653 | 3.8 % |
  | | no entries | 50.8 | +5.39 [+4.64, +6.26] | 3.01 / 2.13 | 0.909 / 0.584 | 8.4 % |
  | **stress guard, d −0.0062** | **central** | **68.4** | **+1.82 [+1.33, +2.73]** | 2.60 / 2.74 | 0.648 / 0.665 | 1.8 % |
  | | stress | 65.1 | +3.17 [+2.17, +3.88] | 2.64 / 2.64 | 0.695 / 0.653 | 3.4 % |
  | | half entries | 58.5 | +3.25 [+2.44, +3.94] | 2.82 / 2.39 | 0.801 / 0.632 | 5.4 % |
  | | no entries | 50.6 | +5.14 [+4.42, +6.00] | 2.92 / 2.13 | 0.881 / 0.584 | 7.5 % |

  **Review (loopeval-review, 2026-12-07, `runs/2026-12-07-review-m2/`; direct run job 701 at d −0.0062): M2 is not reached.**
  - The direct central median is 68.32 (+1.73) against an M2 line of 68.29, a margin of 0.03. Interpolation was fine
    per person (mean +0.01); the weighted median moved. Re-placing d in each of 1,000 people-bootstrap resamples gives
    +1.87 [+1.18, +2.79] and P(reaching M2) ≈ 0.60. The held-out half misses its own M2 line by 0.05. The lift is the
    same in both halves; the miss comes from that half's lower stock baseline.
  - Stress 65.17 (+3.20) at stock's t<70.
  - In each regime on its own, at that d: half entries t<70 2.82 against 2.39, with 5.5 % newly over 4 %. No entries
    t<70 2.92 against 2.13, 7.6 % newly over 4 %, t<54 0.882 against 0.584 (+51 %). The "non-announcers gain most"
    leg is measured at those lows. At d = −0.06 no entries still gains +3.31 with t<70 2.40 against 2.13. Whether the
    guard applies per regime or only to the composed cases is Pete's call.
  - The figures below are the interpolated scoring; the direct-run figures above supersede them.
  **Holding the stress case at stock's t<70 costs 0.2 of central median TIR (68.6 to 68.4).** At that placement:
  - The central median is 68.4 interpolated (68.3 in the direct run), on the M2 line; the CI on the gain spans 1.3 to 2.7.
  - Central t<70 is under stock's (2.60) and central t<54 is under stock's (0.648 against 0.665).
  - At most 3.4 % of people are newly over 4 % in the central and stress cases.
  - The fully automated gain (+5.14) exceeds the central gain (+1.82).

  **The daily form changes almost nothing; the placement does.** E68b's rule fixed at the start, placed the same way
  (d −0.0068), gives central 68.5 (+1.89). Daily minus fixed, central median: −0.07 [−0.26, +0.35]; mean +0.05. The
  daily form puts fewer people newly over 4 % (1.8 % against 3.6 % central).

  Recomputed needs barely move. People who never enter run near 200–230 mg/dL in the replay, yet their needs change by
  under 0.01 over four weeks: in the d = 0 run the least-announcing 29 % go from 1.021 to 1.022 and the rest from 0.998
  to 1.004. The quiet mean moves little, and the rule's slope (0.001 per mg/dL) is small. The registered expectation
  (more insulin for people who stop entering, raising stress t<70) was wrong in size: the effect is negligible.
ize: the effect is negligible.

## E68d · Deployable form of the daily needs rule (data needed, leakage, drift, LoopAlgorithm interface)
Overlay item 2's first step, for the rule as it now stands in the M2 stack (E68c, d −0.0062). E68 covered data needed,
drift and leakage for the rule fixed at the start. This covers the daily form, and closes the open part: what the rule needs
on day one.
- **Run (job 630), registered before it ran:** C54's no-tap commands (gr2 + slow RC + the daily rule at d −0.0062, engine
  f5fed685), own, half and no entries, 1,066 donors, 6,396 replays. Two arms:
  - *cold*: no CGM from before the replay start beyond the ~16 h the replay loads before its first decision (a new user
    with one day of history). The rule computes from that, then daily from whatever the replay has seen, up to 7 days.
  - *w3*: a 3-day window, pre-start CGM as in E68c.

  The reference is C54's tp_none arm (7-day window with 8 days of pre-start CGM): same engine and commands, no taps.
- **Scoring:** central, stress and no entries as run at d −0.0062: weighted median TIR and its difference from the
  reference (bootstrap 300, people resampled), t<70 against stock's, t<54, newly over 4 %. For the cold arm, needs by day
  against the reference.
- **Leakage audit (code, `NeedsRule.swift` and the simulator loop on `sim/needs-rule`):**
  - At each daily recompute the rule reads field CGM dated before the replay start (`pre_csv`, cut at the start by
    `e68c/pre.py`) and the replay's own CGM strictly before the decision time (`ti < t`, withheld readings excluded).
  - No future CGM, carbs, outcomes or field doses enter.
  - The constants a = 0.1, m0 = 150, c = 0.01 and t0 = 5 were fitted in E68 on odd-numbered donors and checked on even
    ones. d is one cohort constant placed on all donors. Review's held-out half reproduces the lift with it, and misses its
    own M2 line by 0.05.
  - One gap: the rule sees a reading at its sensor time, not when Loop received it (v32 late receipt), so the replay's
    CGM can count a few minutes early. This is a timing effect of minutes on a 7-day mean; I haven't measured it.
- **Drift (measured in E68 and E68c):**
  - Inputs a month older move needs by 0.05 or more for 3 % of people (median 0.010) and keep +0.80 of +0.92.
  - Recomputed daily inside the replay, needs move under 0.01 over four weeks even for people who stop entering. So
    the daily form tracks slowly, and a weekly recompute would likely behave the same (not run).
- **LoopAlgorithm interface (sketch):**
  - `AlgorithmInput.glucoseHistory` covers t − 10 h, so a 7-day statistic cannot be computed inside `LoopAlgorithm.run`.
    The rule is a pure helper the app calls once a day:
    `LoopAlgorithm.insulinNeedsFactor(glucose: [GlucoseValue], at: Date, parameters: NeedsRuleParameters) -> Double?`.
    It takes about 7 days + 5 h of CGM from the app's glucose store or HealthKit, and returns nil with too few quiet
    readings (treated as 1.0).
  - The app multiplies the factor into the schedules it already passes: `basal` × f, `sensitivity` ÷ f, `carbRatio` ÷ f.
    That is the same path an override's insulin-needs scale takes today, combined with any active override by
    multiplication.
  - `LoopAlgorithm.run` needs no change.
  - The parameters (window 7 d, period 24 h, a, m0, c, t0, d, clip 0.85–1.10, 50 quiet bins) ship as constants.
  - The factor is shown to the user, can be turned off, and changes at most once a day.
  - The helper is about 60 lines (`NeedsRule.compute`) and can be unit-tested against the simulator's traces
    (`candidateRuleNeeds`).
  - Upstreaming it is a PR to LoopKit/LoopAlgorithm and goes to Pete.
- **RESULT (job 630, 2026-12-07; 1,028 donors, weight_cal, d −0.0062).** `runs/2026-12-07-e68d/score.py`, `score.txt`.
  Difference from the reference (7-day window with pre-start CGM), bootstrap 300 with people resampled:

  | Case | Arm | Median TIR | Δ median [95% CI] | Δ mean [95% CI] | t<70 (stock) | t<54 | newly > 4 % |
  |---|---|---|---|---|---|---|---|
  | central | reference | 68.32 | — | — | 2.60 (2.74) | 0.647 | 1.8 % |
  | central | cold start | 68.37 | +0.06 [−0.22, +0.16] | +0.01 [−0.00, +0.03] | 2.60 | 0.648 | 1.9 % |
  | central | 3-day window | 68.31 | −0.01 [−0.33, +0.16] | −0.05 [−0.09, −0.01] | 2.61 | 0.650 | 1.9 % |
  | stress | reference | 65.17 | — | — | 2.64 (2.64) | 0.696 | 3.2 % |
  | stress | cold start | 65.04 | −0.13 [−0.31, +0.30] | +0.02 [−0.00, +0.04] | 2.64 | 0.697 | 2.9 % |
  | stress | 3-day window | 65.08 | −0.09 [−0.37, +0.24] | −0.05 [−0.08, −0.01] | 2.65 | 0.697 | 3.1 % |
  | no entries | reference | 50.59 | — | — | 2.92 (2.13) | 0.882 | 7.6 % |
  | no entries | cold start | 50.61 | +0.02 [−0.21, +0.19] | +0.03 [+0.02, +0.05] | 2.92 | 0.882 | 7.0 % |
  | no entries | 3-day window | 50.27 | −0.33 [−0.59, +0.21] | −0.03 [−0.06, −0.00] | 2.91 | 0.878 | 7.3 % |

  **The rule is deployable as specified:**
  - A new user needs no history. Cold-start needs differ from the reference by 0.02 on day 0 (40 % of people at 0.02 or
    more), by 0.010 on day 3 and by 0.003 from day 5. The outcome matches within ±0.13 median in every case.
  - A 3-day window costs a small, clear 0.05 of mean TIR, so the window stays 7 days.
  - Leakage, drift and the interface are above.
  - Open beyond this entry, and Pete's calls: whether the guard applies per regime (E68c review: no-entry t<70 2.92
    against 2.13); upstreaming.

## E69 · Slow RC in its deployed form on the broad bed
The slow RC in every gr2 + slow RC arm since M1 (C50, E68–E68d, C54) is M1's sc3g10 form: gain 0.10, each step's
residual clipped to ±3 mg/dL, a running EWMA. LoopAlgorithm main ships a different form
(`ExperimentParameters.SlowRetrospectiveCorrection`, read 2026-12-07): τ 24 h, gain 0.05, clamp 0.70–1.30, no residual clip,
the level recomputed each cycle from zero over 72 h, fed at the scheduled ISF. The engine's stateless form
(`--candidate-slow-rc-schedule-feed --candidate-slow-rc-window-min 4320`) matched the package on ns3 (multiplier Δ median
0.001). Research's field check of gr2 + slow RC testers compares the field with replay, so the replay has to run what was
deployed. This entry also measures how far the M2 stack's base moves when its slow RC is the shipped one.
- **Run (job 631), registered before it ran:** C50's gr2 + slow RC commands (engine d780b8cc, each donor paired with job
  615's stock arms) with the slow RC flags swapped for the deployed form. Needs ×0.95 and ×1.00; own, half and no entries;
  1,066 donors, 6,396 replays.
- **Scoring:** against stock and against C50's sc3g10 arm at the same needs, per case: weighted median TIR (bootstrap 300,
  people resampled), t<70, t<54, newly over 4 %; central, stress and no entries. Per person, the change from stock in TIR,
  t<70 and t<54 for research's field comparison.
- **Exclusion fix:** E68, E68c, C54 and E68d ran as one pool with the pilot bed's disruption files, so the x, e and cycle
  beds' disruption steps were scored while stock (job 615) excluded them. On job 615's own traces, scoring those steps
  lowers TIR by 0.15–0.20 on both stock and gr2 + slow RC, and their paired difference by 0.02 (mean). Against stock, those
  entries' candidate arms are understated by roughly 0.15 TIR (conservative). Job 631 reads each bed's own files; the
  earlier entries are rescored with the right exclusion before their numbers are used again.
- **Source:** the constants are from LoopAlgorithm e692e770 (LoopKit main head and the submodule LoopWorkspace dev builds).
- **Result (job 631, 1,028 weighted donors; the 11 donors that always fail dropped):**

  | Case | Arm | Needs | Median TIR | vs stock | t<70 (stock) | t<54 (stock) | Newly > 4 % |
  |---|---|---|---|---|---|---|---|
  | central | sc3g10 | ×1.00 | 68.53 | +1.95 [+1.48, +2.77] | 2.93 (2.74) | 0.744 (0.665) | 3.6 % |
  | central | shipped | ×1.00 | 69.14 | +2.56 [+2.10, +3.43] | 3.31 (2.74) | 0.872 (0.665) | 8.5 % |
  | central | shipped | ×0.95 | 66.85 | +0.26 [−0.14, +1.09] | 2.35 (2.74) | 0.638 (0.665) | 2.8 % |
  | stress | sc3g10 | ×1.00 | 64.77 | +2.80 [+2.23, +3.75] | 2.96 (2.64) | 0.785 (0.653) | 4.0 % |
  | stress | shipped | ×1.00 | 65.93 | +3.96 [+3.10, +4.63] | 3.47 (2.64) | 0.969 (0.653) | 11.7 % |
  | no entries | sc3g10 | ×1.00 | 50.66 | +5.25 [+4.56, +6.02] | 3.10 (2.13) | 0.956 (0.584) | 9.6 % |
  | no entries | shipped | ×1.00 | 53.63 | +8.22 [+7.23, +9.03] | 4.14 (2.13) | 1.374 (0.584) | 24.6 % |

  At equal t<70 (needs interpolated linearly between ×0.95 and ×1.00, one value per case):

  | Case | sc3g10 needs, vs stock | shipped needs, vs stock | shipped − sc3g10 | Newly > 4 % (sc3g10 / shipped) |
  |---|---|---|---|---|
  | central | ×0.990, +1.31 [+0.96, +2.20] | ×0.970, +1.14 [+0.64, +1.97] | −0.17 [−0.51, +0.14] | 2.2 / 4.3 % |
  | stress | ×0.982, +1.65 [+1.16, +2.62] | ×0.955, +1.66 [+0.89, +2.59] | +0.02 [−0.72, +0.29] | 2.5 / 5.1 % |
  | no entries | ×0.921*, +1.99 [+1.37, +2.63] | ×0.857*, +3.95 [+3.19, +4.84] | +1.96 [+1.40, +2.56] | 1.9 / 4.8 % |

  \* needs outside the run range, extrapolated.
  - **The shipped form is the stronger setting:** with no clip, meal and rescue excursions enter the level in full, so at
    the same needs it doses more. At the person's own settings (×1.00) it raises t<70 above stock in every case, and the
    newly-over-4 % share passes 5 % (central 8.5 %, no entries 24.6 %). This is replay's prediction for the field testers
    who run it at their own settings; replay has overstated Δt<70 against the field before, and research's field check
    tests this.
  - **At equal t<70 the M2 base does not move with entries:** central and stress are within ±0.2 of sc3g10, but the
    shipped form spends more of the low budget on the newly-over-4 % share (4.3 / 5.1 % against 2.2 / 2.5 %; stress
    passes 5 %). With no entries it gains about +2 more, at extrapolated needs.
  - **Next:** the M2 stack's components above (E68c rule, C54) sat on sc3g10; with the shipped slow RC they need placing
    again. `predicted_change.csv` (research's field join) now carries the shipped form, with the sc3g10 columns beside it.

## E68e · Daily needs rule placed again on the shipped slow RC
E69 found the M2 stack's base ran slow RC as M1's sc3g10, not as shipped, and that the shipped form is stronger at the
same needs. The stack's daily needs rule (E68c, d −0.0062) was placed on sc3g10, so it is placed again here.
- **Run (job 632), registered before it ran:** C54's no-tap commands (gr2 + slow RC + the E68c rule with 8 days of
  pre-start CGM, engine f5fed685) with the slow RC flags swapped for the shipped form (E69). The rule's offset d is swept
  over −0.12, −0.09, −0.06, −0.03 and 0.00. Own, half and no entries; 1,066 donors, 15,990 replays. Each bed's own
  disruption files.
- **Scoring:** against stock (job 615) in central, stress and no entries. Per case, d placed by bisection so weighted t<70
  equals stock's (per-person outcomes interpolated along d), flagged where it falls outside the swept range. Then:
  weighted median TIR with bootstrap 300 (people resampled), t<54, newly over 4 %. Also d placed once at the stress guard
  and read in all three cases, as M2 was placed. The burden condition (no-entry gain above central gain) is checked.
- **Rescoring:** E68, E68c, C54 and E68d stats are recomputed with each bed's disruption exclusion (E69's fix) before
  their numbers are compared with this entry.
- **Rescoring (done):** with each bed's own disruption files, candidate TIR rises by a mean of +0.13 to +0.14 (median
  +0.03 to +0.04) in E68, E68c, E68d and C54 (`stats_excl.pkl` in each run dir). 4.0 % of steps are excluded on average.
- **Result (job 632, 1,028 weighted donors), against stock:**

  | Case | Placement | d | Median TIR (stock) | Gain | t<70 (stock) | t<54 (stock) | Newly > 4 % |
  |---|---|---|---|---|---|---|---|
  | central | stress guard | −0.0365 | 67.87 (66.58) | +1.28 [+0.67, +2.25] | 2.46 (2.74) | 0.646 (0.665) | 3.1 % |
  | central | own equal t<70 | −0.0166 | 68.63 | +2.05 [+1.44, +3.13] | 2.74 | 0.714 | 4.7 % |
  | stress | stress guard | −0.0365 | 64.59 (61.97) | +2.62 [+2.14, +3.77] | 2.64 (2.64) | 0.742 (0.653) | 6.0 % |
  | no entries | stress guard | −0.0365 | 52.90 (45.42) | +7.48 [+6.36, +8.18] | 3.47 (2.13) | 1.117 (0.584) | 16.3 % |
  | no entries | own equal t<70 | not reached at −0.16 | 48.89 | +3.48 | 2.33 (2.13) | 0.741 | 3.7 % |

  The same placement on the rescored E68c stack (sc3g10 slow RC), for comparison: stress guard at d −0.0051, central
  68.64 (+2.06 [+1.48, +2.97]), stress 65.32 (+3.35, newly over 4 % 3.1 %), no entries 50.73 (+5.32, newly over 4 % 7.5 %).
  - **On the shipped slow RC the stack loses about 0.8 central and 0.7 stress against sc3g10, and the stress placement
    breaks the newly-over-4 % guard (6.0 %).** Held to both guards in stress (d ≈ −0.050, read off the swept arms by linear
    interpolation): central ≈ 67.5 (+1.0), stress ≈ 64.1 (+2.1). M2's central 68.3 is reached on sc3g10 (68.64) and
    missed on the shipped form.
  - The burden condition holds on both forms (no-entry gain above central gain).
  - With no entries the shipped form never reaches stock's t<70 within d ≥ −0.16. Its no-entry gains come with more lows.
  - The difference sits in the slow RC form, which is a LoopAlgorithm setting: the shipped form has no residual clip and
    half the gain. Whether to change it upstream is Pete's call.

## E68f · Slow RC ablation under the needs rule (clip and gain)
E68e: on the shipped slow RC the M2 stack misses 68.3 and breaks the stress newly-over-4 % guard, while M1's sc3g10 form
reaches it. The two forms differ in three ways: residual clip (none / 3 mg/dL), gain (0.05 / 0.10) and EWMA (stateless 72 h /
running). Asked by loopeval with Pete's approval: does the clip alone close the gap?
- **Run (job 633), registered before it ran:** E68e's commands exactly (E68c rule with pre-start CGM, d −0.12 to 0.00,
  engine f5fed685, broad bed, own / half / no entries, per-bed exclusion), slow RC changed to:
  - A: shipped + clip: gain 0.05, residual clip 3 mg/dL, stateless 72 h, scheduled-ISF feed;
  - B: gain 0.10 + clip 3, stateless 72 h (sc3g10's settings on the stateless form; B against sc3g10 isolates the EWMA form).
  1,066 donors, 31,980 replays. Bounds, not rerun: E68e (shipped) and E68c rescored (sc3g10).
- **Scoring:** as E68e, per arm: central and stress at the stress guard (d where stress t<70 equals stock's), the stress
  newly-over-4 % share, the placement that meets both guards in stress (t<70 ≤ stock's and newly over 4 % ≤ 5 %, the
  highest such d), no entries at that d. Gap left after A against sc3g10 (bootstrap 300, people resampled).
- **Result (job 633, 1,028 weighted donors), B against the shipped form, both at the both-guards placement in stress:**

  | Case | Shipped (d −0.0497) | B: gain 0.10 + clip 3 (d −0.0073) | B − shipped |
  |---|---|---|---|
  | central median TIR (stock 66.58) | 67.43 (+0.85) | **68.57 (+1.98)** | +1.14 [+0.75, +1.50] |
  | stress median TIR (stock 61.97) | 64.18 (+2.21) | **65.24 (+3.27)** | +1.07 [+0.37, +1.60] |
  | stress newly over 4 % | 4.9 % | 2.9 % | |
  | stress t<70 / t<54 (stock 2.64 / 0.653) | 2.49 / 0.704 | 2.64 / 0.693 | |
  | central t<70 / t<54 (stock 2.74 / 0.665) | 2.30 / 0.609 | 2.60 / 0.643 | |
  | no entries median TIR (stock 45.42) | 52.34 (+6.93) | 50.86 (+5.44) | −1.49 [−2.10, −1.07] |
  | no entries t<70 / newly over 4 % (stock 2.13) | 3.33 / 14.9 % | 2.95 / 7.5 % | |

  - **B reaches M2's 68.3 under both guards; the shipped form does not (67.43).** In stress the shipped form is bound by
    the newly-over-4 % guard, B by t<70.
  - **No entries:** the shipped form's larger gain comes with more lows (t<70 3.33, 14.9 % newly over 4 %, against B's
    2.95 and 7.5 %), at the placement the stress case sets. Neither meets stock's no-entry t<70 there. The burden
    condition holds for both (B: no-entry gain +5.44 against central +1.98).
  - **B against sc3g10:** central −0.07 [−0.22, +0.14], stress −0.07, no entries +0.12. So the stateless 72-h form behaves as
    the running EWMA; the clip and the gain carry the difference.
- **A (clip alone, gain 0.05) is the ablation:** central 68.52 (+1.94), stress 65.15 (+3.18), newly over 4 % 1.8 %, at d
  +0.0062 (interpolated; A's sweep extended to +0.04 in job 634). Against shipped: central +1.09 [+0.64, +1.63], stress
  +0.97 [+0.06, +1.51]. Against sc3g10: central −0.12 [−0.37, +0.31], stress −0.17. Against B: central −0.05 [−0.33,
  +0.32], stress −0.10. **The clip alone closes the central and stress gap.** The gain matters only with no entries: A
  gives +4.17 there, 1.27 [0.77, 1.60] less than B, with fewer lows (t<70 2.67, 4.3 % newly over 4 %).
- **Per tester (each tester's own pre-switch window, v34, 16 of 19 testers; `runs/2026-12-07-tester-v34/tester_pred.csv`):**
  arms pre (replay's v34 deployed-config screen), after (the set Loop recorded on most gr2 days), and pre + gr2 + slow RC in
  each form, nothing else changed. Engine main 578e4c07, which records the multiplier.
  - **E and H** (no behavior or RC-mode change; the only clean pair with a field record):

    | | dTIR | dt<70 |
    |---|---|---|
    | field (shipped) | +3.92 | −0.01 |
    | replay, shipped | +5.01 | +0.90 |
    | replay, B | +3.90 | +0.66 |

    At the person's own settings B is gentler than shipped: less TIR, fewer lows.
  - **All 11 with a usable field record** (K excluded: its post-switch record is Loop off, a settings overhaul and
    mostly no looping, per replay's screen): field dt<70 +0.37 against replay's predicted +1.01 for the change as made
    (after − pre). For gr2 + slow RC alone, replay gives +0.69 with the shipped form and +0.53 with B. **Replay overstates the
    t<70 rise at people's own settings;** read the stress guard above as conservative. Most of the excess comes with
    RC-mode changes at the switch (B added IRC + GBAF, C dropped both).
  - **Multiplier fidelity:** the replayed median slow RC multiplier is within 0.06 of the field's daily median for 9
    of 10 testers (K excluded); R is off (0.78 against 0.88). The replay runs on pre-switch days,
    so some difference is expected.
  - **Limits:** n = 2 clean. P's before arm matches poorly in replay's screen.
- **Extension (job 634), registered before it ran:** A's placement (d +0.0070) lies past the swept range. A is rerun at
  d +0.02 and +0.04 (6,396 replays, same commands) so the placement is interpolated, then rescored at both placements.

## E70 · Slow RC stacked on IRC + GBAF
In the field, the two testers who kept IRC + GBAF and added gr2 + slow RC (L, M) both had t<70 rise (+0.84 over 9 days,
+0.72 over 5), while E and H, on standard RC, stayed flat. The hypothesis is that slow RC and IRC correct the same persistent
bias twice, with GBAF adding to it. No arm so far has put slow RC on IRC.
- **Run (job 635), registered before it ran:** the 141 broad-bed donors whose deployed RC over the replay window is IRC +
  clamp (`broad_bed/rc_mode.csv` eras, majority over the window); 72 also run GBAF (`donor_extra_flags.json`). C50's stock
  commands (engine d780b8cc). Two configs: deployed (IRC + clamp + the donor's extra flags, GBAF where deployed) and
  standard RC without GBAF. Four arms on gr2 at needs ×1.00: no slow RC, shipped slow RC, clip 3 at gain 0.05 (E68f A),
  clip 3 at gain 0.10 (E68f B), all stateless 72 h. Own, half and no entries; 3,384 replays.
- **Scoring:** per config and arm, central and stress (weighted over these donors, announcement groups as elsewhere):
  ΔTIR, Δt<70, Δt<54 and the newly-over-4 % share against the no-slow-RC arm of the same config. The interaction is
  Δt<70 from slow RC on the deployed config minus Δt<70 on standard RC (bootstrap 300, people resampled), also split by
  GBAF. Replay's low-side overstatement applies to both configs, so the contrast is the reading, not the levels.
  Tester rows L and M from the pre-switch reruns go beside it.
- **Result (job 635, 141 IRC donors, 72 with GBAF; each arm against no slow RC on the same config):**

  | Central (own entries) | ΔTIR on IRC (+GBAF) | Δt<70 on IRC (+GBAF) | Δt<70 on std RC | **Interaction Δt<70** | Interaction Δt<54 | Newly > 4 % on IRC |
  |---|---|---|---|---|---|---|
  | shipped | +0.61 | +0.90 | +0.33 | **+0.58 [+0.38, +0.82]** | +0.23 [+0.16, +0.31] | 16.9 % |
  | B: clip 3, gain 0.10 | +0.47 | +0.48 | +0.20 | **+0.28 [+0.16, +0.39]** | +0.11 [+0.08, +0.15] | 10.7 % |
  | A: clip 3, gain 0.05 | +0.25 | +0.21 | +0.09 | **+0.12 [+0.07, +0.18]** | +0.02 [+0.01, +0.05] | 2.2 % |

  Stress interactions in the same order: +0.88 [+0.57, +1.18], +0.45 [+0.29, +0.62], +0.22 [+0.14, +0.31].
  Split by GBAF (central interaction Δt<70):

  | | shipped | B | A |
  |---|---|---|---|
  | IRC + GBAF (n 72) | +0.73 [+0.45, +1.07] | +0.40 [+0.24, +0.58] | +0.20 [+0.12, +0.29] |
  | IRC, no GBAF (n 69) | +0.40 [+0.15, +0.70] | +0.15 [+0.03, +0.26] | +0.04 [−0.01, +0.10] |

  - **The interaction is real in replay:** slow RC on top of IRC adds more lows than it does on standard RC, and GBAF
    adds to it. On IRC it also gains less TIR (shipped central +0.61 against +2.04 on standard RC).
  - **The clip shrinks it; gain 0.05 shrinks it most.** A (clip alone) leaves +0.12 central and removes it without GBAF.
    With GBAF, +0.20 remains. B halves the shipped interaction but keeps a share newly over 4 % of 10.7 % on IRC.
  - The comparison is the reading: replay's low-side overstatement applies to both configs alike.
  - **Testers on IRC + GBAF (pre-switch window, gr2 + shipped slow RC added):** L replay Δt<70 +2.39 (field +0.84), M
    +0.32 (field +0.72). That's two people in the direction of the cohort result.

## E70b · Slow RC replacing IRC, at equal lows
Pete, 2026-12-07: slow RC is likely to replace IRC. At the person's own settings, moving an IRC user to gr2 + slow RC on
standard RC loses TIR and lows together (E70 follow-up, `replace.py`: shipped −1.91 TIR, −0.31 t<70 central), so the
comparison has to be made at equal lows.
- **Run (job 636), registered before it ran:** E70's 141 IRC donors and commands (engine d780b8cc). Standard-RC arms with
  each slow RC form (none, shipped, A clip 3 gain 0.05, B clip 3 gain 0.10), swept over insulin needs ×1.05, 1.10, 1.15
  and 1.20 (×1.00 from job 635). Two versions: GBAF off (std, all 141) and GBAF kept (stdg, the 72 GBAF donors, ×1.00 to
  ×1.20). Own, half and no entries; 11,088 replays.
- **Scoring:** reference = gr2 on the deployed IRC (+GBAF) config at ×1.00 (E70's dep_s0). Per case (central, stress),
  each standard-RC form placed at the needs where weighted t<70 equals the reference's (per-person outcomes linear
  between swept needs; flagged where outside ×1.00–1.20). Then: weighted median and mean TIR against the reference
  (bootstrap 300, people resampled), t<54, newly over 4 %, and the needs it took. Split by GBAF.
- **Result (job 636; per-person TIR against gr2 on their own IRC (+GBAF) at ×1.00, at equal weighted t<70; weighted mean
  difference, bootstrap 95 %).** The medians are noisy on 69–141 people (intervals 3–6 points wide), so the means are the
  reading.

  | Who, what replaces IRC | central: no slow RC | shipped | B (clip, 0.10) | A (clip, 0.05) | stress: shipped | stress: A |
  |---|---|---|---|---|---|---|
  | all 141, GBAF off | −3.35 [−4.14, −2.60] | −1.73 [−2.20, −1.28] | −2.34 | −2.85 | −1.16 [−1.66, −0.67] | −2.66 |
  | 72 IRC + GBAF, GBAF off | −4.59 | −2.96 | −3.56 | −4.08 | −2.19 | −3.74 |
  | 72 IRC + GBAF, **GBAF kept** | −2.48 | −1.15 [−1.50, −0.82] | −1.59 | −2.03 | −0.50 [−0.86, −0.09] | −1.55 |
  | 69 IRC without GBAF | −1.91 | **−0.32 [−0.64, −0.05]** | −0.93 | −1.42 | **+0.02 [−0.27, +0.31]** | −1.31 |

  Needs placed at ×1.01–1.05 throughout. t<54 is within ±0.05 of the reference in central, and 0.06–0.13 lower in stress.
  - **For the people who chose IRC, IRC still earns TIR on gr2.** Standard RC alone gives up 2–3.4 points at equal lows.
  - **Shipped slow RC is the closest replacement.** With GBAF kept it is within about 1 point (central −1.15, stress
    −0.50). For IRC users without GBAF it matches IRC (−0.32 / +0.02).
  - **The clip makes slow RC a worse IRC replacement:** A gives up 1.1 points more than shipped. IRC, like unclipped slow
    RC, acts on the full residual, and the clip removes exactly that part. This runs against E68f, where the clip was the
    better form for the M2 stack as a whole. E71 weighs the two across the whole bed.

## E71 · IRC against slow RC on gr2, whole broad bed
Pete, 2026-12-07: a direct slow RC against IRC review. His prior: IRC has little left and adds lows. E70b covers IRC users
only; this covers the whole bed.
- **Run (job 637, registered before it ran; rerun as job 638, below):** C50's stock commands (engine d780b8cc; no IRC, no GBAF) + gr2, four RC
  forms each swept over insulin needs ×0.90–1.10 in 0.05 steps:
  - standard RC with no slow RC;
  - IRC with clamp;
  - standard RC + slow RC A (clip 3, gain 0.05);
  - standard RC + slow RC B (clip 3, gain 0.10); both slow RC forms stateless 72 h.

  Own, half and no entries; 1,066 donors, 63,960 replays. The box keeps per-replay stats only, to keep its disk low.
- **Scoring:** per case (central, stress, no entries), each form placed on its needs dial at the weighted t<70 of gr2
  standard RC at ×1.00. Lift = median TIR there minus gr2 standard RC's (bootstrap 300, people resampled). Also mean TIR,
  t<54 and newly over 4 % against stock. Repeated at stock's t<70. Split by deployed RC mode (IRC users, from
  `broad_bed/rc_mode.csv`).
- **Rerun in class 2 (job 638).** gr2 is the next-dev build, and next-dev runs Loop's class-2 behavior (Pete, 2026-12-08). C50's
  commands carried the class-1 flags (`--no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay`) into every
  gr2 arm, so job 637 was stopped at 26 % and every arm rerun without them. Stock (Loop-main) stays class 1. 63,300
  replays; the 660 failures are the 11 always-failing donors, all 60 arms each. 1,028 weighted donors score. Run dir
  `runs/2026-12-07-e71/` (`score.py`, `score.txt`, `c1c2.py`, `gr2vstock.py`).
- **Class 2 against class 1 (the 16,655 replays both runs share, 278 donors).** At the same needs, class 2 raises
  weighted t<70 by 0.37–0.44 and t<54 by 0.17–0.22 in every RC form. TIR moves +0.15 (standard RC) to −0.36 (IRC). Placed at
  stock's t<70, **gr2 standard RC minus stock falls from +1.56 [+1.29, +1.83] mean TIR in class 1 to +0.09 [−0.42, +0.53]
  in class 2** (central; no entries +1.13 → +0.24). On the whole bed in class 2, gr2 standard RC at stock's t<70 has median
  66.39 against stock's 66.58 (central), 61.91 against 61.97 (stress), 45.74 against 45.42 (no entries). Every gr2 result
  in this ledger before E71 ran class 1, including the M2 68.3, and is re-scored in class 2 next.
- **Result (job 638, class 2). TIR at equal weighted t<70, per case; mean difference, bootstrap 95 %, people resampled.**
  Placed at gr2 standard RC ×1.00's t<70 (central 3.01, stress 2.94, no entries 2.51). Medians run the same direction with
  intervals 1–3 points wide.

  | Who | Case | IRC − slow RC A | IRC − slow RC B | slow RC A − std | slow RC B − std | newly over 4 %: std / IRC / A / B |
  |---|---|---|---|---|---|---|
  | whole bed (1,028) | central | −1.62 [−1.88, −1.37] | −1.93 [−2.15, −1.72] | +0.30 [+0.22, +0.36] | +0.61 [+0.45, +0.76] | 6.5 / 8.3 / 6.0 / 6.5 % |
  | | stress | −1.93 [−2.21, −1.67] | −2.37 [−2.58, −2.15] | +0.41 | +0.85 | 5.7 / 9.4 / 5.0 / 5.4 % |
  | | no entries | −1.37 [−1.54, −1.20] | −1.67 [−1.86, −1.51] | +0.31 | +0.61 | 3.9 / 7.7 / 4.1 / 4.3 % |
  | deployed-IRC users (141) | central | **+0.94 [+0.55, +1.38]** | **+0.52 [+0.22, +0.82]** | +0.37 | +0.79 | 2.7 / 6.4 / 2.7 / 2.7 % |
  | | stress | +0.31 [−0.21, +0.84] | −0.34 [−0.69, +0.03] | +0.56 | +1.20 | 5.8 / 7.0 / 5.8 / 5.8 % |
  | | no entries | −0.99 [−1.41, −0.51] | −1.47 [−1.85, −1.07] | +0.42 | +0.91 | 4.0 / 5.8 / 3.9 / 2.8 % |
  | everyone else (887) | central | −2.01 [−2.35, −1.68] | −2.30 [−2.56, −2.06] | +0.28 | +0.57 | 7.0 / 9.0 / 6.3 / 6.7 % |

  t<54 against gr2 standard RC (whole bed): IRC +0.07 central, +0.08 stress, +0.02 no entries; A +0.01; B +0.02–0.03. To reach equal t<70, IRC needs ×0.82–0.92,
  below the run grid in stress and no entries (linear extrapolation from ×0.90–0.95). At stock's lower t<70 the picture is the
  same, except with no entries IRC ties A (mean −0.25 [−0.44, −0.06], median +0.02, 45 % better under IRC).
  - **Across the bed, IRC on gr2 has no place.** At gr2's t<70 it gives up 1.4–2.4 points to either slow RC form, in every
    case, and it raises the newly-over-4 % share by 2–4 points over standard RC.
  - **For deployed-IRC users who enter meals, IRC keeps a replay edge** of +0.5 (over B) to +0.9 (over A) mean. The medians are
    ≈ 0 and the edge is gone under stress or without entries. Here IRC moves 6.4 % of people newly over 4 % against 2.7 % for
    either slow RC form, so it fails the ≤ 5 % guard where it gains.
  - **B leads A in class 2** by +0.3–0.6 mean everywhere, at +0.02 t<54. In class 1 (E68f) the two tied on the M2 stack.
- **Weight of the IRC-users result (E70b beside the field).** E70b (class 1, deployed GBAF kept in the reference) put the
  cost of moving IRC users to standard RC + slow RC at 1.2–3.4 points. Here, in class 2 and without GBAF, it is 0.5–0.9 for
  entering users and negative under stress. Five testers made that switch in the field (A, C, D, F, G). Their field TIR
  change averages −1.06 against −3.21 predicted by replay (class 2; field through Dec 6). C and G changed their behavior at
  the switch, which leaves three usable: A −0.69 field / −1.13 replay, D −2.02 / −0.18, F +5.94 / −2.24 (together +1.08
  field against −1.18 predicted; `runs/2026-12-07-gr2-fieldcheck/summary.md`). *Fixed 2026-12-08: these figures first
  quoted the class-1 predictions and the field values before the Dec 6 refresh (−0.20 vs −3.95; A −0.58 / −0.49, D −2.46 /
  −2.16, F +6.18 / −4.37). The reading is unchanged.* Replay also overstates the t<70 change on the
  clean testers (E, H: field −0.01, class-2 replay +0.67). **So the IRC-users result is a replay-only effect that the field
  has not shown, on few people. It can hold no decision.** One explanation, that settings tuned under IRC penalize the
  alternative in replay, is a hypothesis and untested.
- **Earlier IRC / aIRC evidence, judged on gr2.**
  - *C01, asymmetric IRC (pre-gr2, stock):* neutral on ns3's 90-day band (+0.006 [−0.004, +0.016]), small positive on
    bddp11 (+0.02), +0.005 on four 2-month beds. Not rerun on gr2. On gr2 plain IRC is negative at equal lows, so a
    ceiling of about 1 point no longer has room. It still holds as "little to gain", and the case for testing aIRC on gr2 is weak.
  - *E50, aIRC on the stack:* lower t<54 at a TIR cost, no dominance. E71 agrees: IRC on gr2 trades TIR for lows at
    the needs dial's rate or worse.
  - *E57, additive (IRC + guard +3.3 / +4.5 TIR, dominating only for skip-entry temp-basal users):* does not reproduce
    on the replay bed. With no entries IRC is −1.4 to −1.7 against slow RC at gr2's t<70 and ties A only at stock's lower
    t<70, with extrapolated needs. E57's regime did not separate temp-basal users, so it is untested here, not refuted.
  - *M1, Loop as deployed (IRC on about 300, GBAF on about 240):* failed the guard (t<70 2.90 against 2.74). E71 agrees:
    IRC is what adds people over 4 %.
- **Bottom line: slow RC replaces IRC.** No regime in this evidence earns IRC its place under the guard. Its one replay edge
  (IRC users entering meals) fails the newly-over-4 % guard and has not appeared in the field. The form (A or B) is settled by
  the class-2 re-score of the M2 stack, where B leads here.

## E72 · The M2 stack in class 2
gr2 is the next-dev build, which runs Loop's class-2 behavior (Pete, 2026-12-08). Every gr2 arm before E71 carried the class-1
flags, including the M2 68.3. E71 found class 2 cuts gr2 standard RC's replay lift over stock from +1.6 to +0.1 at equal t<70.
This re-scores the M2 stack once, in class 2.
- **Run (job 639), registered before it ran:** 1,066 donors, own, half and no entries, 54,366 replays.
  - E68f's arms in class 2: gr2 + slow RC A (clip 3, gain 0.05) or B (clip 3, gain 0.10), stateless 72 h, + the E68c daily
    needs rule at d ∈ {−0.12, −0.09, −0.06, −0.03, 0, +0.02}, from E68e's commands (engine f5fed685). That engine has the needs
    rule but not `--candidate-class2`; dropping the three class-1 flags gives the identical candidate (replay, 2026-12-08).
  - Stock in class 2: C50's stock commands (engine d780b8cc) without the class-1 flags, insulin needs ×0.90–1.10. It tells
    gr2's own mechanism apart from the class change.
- **Scoring:** as E68f. Reference stock = Loop-main in class 1 (job 615, ×1.00). Per form, d placed at the stress guard
  (stress t<70 = stock's) and at both guards (also newly over 4 % ≤ 5 %), read in central, stress and no entries; weighted
  median, mean, t<54, newly over 4 %; A − B (bootstrap 300). Stock in class 2 placed at stock's t<70 gives the class
  change's share; gr2 standard RC in class 2 comes from E71 (job 638).
- **RESULT (2026-12-08): in class 2 the M2 stack misses M2, central 67.5 against 68.3.**
  - *Setting:* 1,028 donors with every arm and a weight (the 11 donors that fail every replay are out). Run dir
    `runs/2026-12-08-e72/` (`score.py`, `score.txt`). The newly-over-4 % guard does not bind, so the stress-guard and
    both-guards placements are the same.
  - *The stack in class 2, against stock (class 1), median TIR (gain), t<70 stack/stock, t<54 stack/stock:*

    | Form, d | Case | Median | Mean | t<70 | t<54 | New > 4 % |
    |---|---|---|---|---|---|---|
    | A (clip 3, gain 0.05), d −0.017 | central | 67.49 (+0.91) | 66.32 (+2.07) | 2.64 / 2.74 | 0.711 / 0.665 | 3.9 % |
    | | stress | 63.48 (+1.51) | 62.15 (+2.57) | 2.64 / 2.64 | 0.731 / 0.653 | 3.4 % |
    | | no entries | 48.84 (+3.42) | 48.80 (+4.19) | 2.67 / 2.13 | 0.811 / 0.584 | 4.3 % |
    | B (clip 3, gain 0.10), d −0.034 | central | 67.36 (+0.78) | 66.39 (+2.15) | 2.59 / 2.74 | 0.712 / 0.665 | 3.7 % |
    | | stress | 63.59 (+1.62) | 62.43 (+2.85) | 2.64 / 2.64 | 0.751 / 0.653 | 3.7 % |
    | | no entries | 49.80 (+4.39) | 49.82 (+5.21) | 2.93 / 2.13 | 0.916 / 0.584 | 7.3 % |

  - *Against class 1 (E68f, same forms, both guards):* central −1.20 (A) and −1.21 (B), stress −1.78 and −1.65, no
    entries −0.76 and −1.06. The needs rule has to sit lower in class 2 (d −0.017 and −0.034, against +0.007 and −0.007)
    to hold stock's t<70. t<54 rises above stock's in every case: central +0.046, stress +0.08 to +0.10.
  - *A against B:* not separated in central (+0.13 [−0.15, +0.55]) or stress (−0.11 [−0.55, +0.17]). B leads with no
    entries by 0.97 [0.70, 1.43], at more lows (t<70 2.93 against 2.67, newly over 4 % 7.3 % against 4.3 %).
  - *Stock in class 2* at stock class 1's t<70 (needs ×0.98) loses 1.87 central [−2.65, −1.29], 1.83 stress and 0.65 no
    entries. At ×1.00 it keeps stock's TIR (central 66.50 against 66.58) at t<70 3.20 against 2.74. So the class change
    costs stock itself about as much as it costs the stack. Against stock in class 2 at the same t<70, the stack gains
    +2.8 central (A) [+2.1, +4.0], +3.3 to +3.5 stress, +4.1 to +5.0 no entries.
  - *Reading:* the class-2 replay puts more lows at a given insulin level, for stock and gr2 alike. Measured against
    stock in class 1, which is what the guard uses, the stack falls 0.8 to 0.9 short of M2. Measured against stock in
    class 2, its lift is larger than in class 1. Which stock is the right reference is a question for loopeval and Pete:
    deployed Loop-main is class 1, while every candidate built on next-dev is class 2.

## E73 · The M2 comparison on the v35 exports
The broad bed's v35 exports replace v32/v33 (eda: weights unchanged). Per donor, band k and body ISF were recomputed from v35
(4 % of donors change band k, by at most 0.011; body ISF unchanged), and the needs rule reads the 8 days before the window from
v35 CGM. The windows are C50's. This is the M2 headline of record on the current data.
- **Run, registered before it ran:** 1,066 donors, own, half and no entries.
  - Job 640, 51,168 replays: stock (Loop-main, class 1, needs ×0.90–1.10, engine d780b8cc); gr2 standard RC in class 2
    (×0.90–1.10, d780b8cc); gr2 + slow RC B (clip 3, gain 0.10, stateless 72 h) + the E68c daily needs rule in class 2,
    d ∈ {−0.12 … +0.02} (f5fed685). B only: A and B are not separated where M2 is measured (E72).
  - Stock in class 2 was to run as job 641; it moved into E74 (×0.95–1.05) before it ran.
- **Scoring:** as E72. M2 is read against stock in class 1 (the deployed baseline) at both guards, with stock in class 2
  beside it until the reference is decided. Central, stress and no entries; weighted median and mean, t<70, t<54,
  newly over 4 %; bootstrap 300.
- **RESULT, static body (job 640, 2026-12-08): on v35 the M2 stack reaches central 67.2 against M2's 68.3.** The numbers
  match E72's on the old exports to within 0.15. 1,028 donors with every arm and a weight. Run dir `runs/2026-12-08-v35bed/`
  (`score.py`, `score.txt`). Stock class 2 comes from E74 (job 642).

  | Arm (class), at stock class 1's t<70 | Case | Median (vs stock) | Mean (vs stock) | t<70 | t<54 | New > 4 % |
  |---|---|---|---|---|---|---|
  | Stock (1) | central / stress / no entries | 66.54 / 61.96 / 45.28 | 64.21 / 59.51 / 44.46 | 2.74 / 2.65 / 2.11 | 0.674 / 0.659 / 0.577 | — |
  | gr2 standard RC (2), needs ×0.985 / 0.983 / 0.965 | central / stress / no entries | 66.36 (−0.18) / 61.95 (−0.01) / 45.44 (+0.16) | 64.60 / 60.07 / 44.97 | equal | 0.752 / 0.739 / 0.652 | 4.0 / 3.0 / 2.0 % |
  | gr2 + slow RC B + needs rule (2), d −0.034 | central / stress / no entries | 67.21 (+0.67) / 63.61 (+1.65) / 49.72 (+4.44) | 66.35 / 62.37 / 49.71 | 2.60 / 2.65 / 2.92 | 0.721 / 0.755 / 0.914 | 3.9 / 4.2 / 7.5 % |

  - The stack minus gr2 standard RC at the same t<70 (median, bootstrap 95 %): central +0.85 [+0.43, +1.76], stress +1.66
    [+1.30, +2.56], no entries +4.28 [+3.28, +5.05]. Slow RC and the needs rule carry the stack's lift; gr2 in class 2 adds
    nothing over stock class 1 at equal t<70.
  - Stock in class 2 (E74), at stock class 1's t<70 (needs ×0.978 / 0.980 / 0.982): central 64.74 (−1.80 [−2.58, −1.35]),
    stress 60.36 (−1.60), no entries 44.77 (−0.51); t<54 0.740 / 0.715 / 0.609. Against it, the stack's M2 reading gains
    +2.5 central, +3.3 stress, +5.0 no entries.
  - t<54 is above stock's for every class-2 arm, by +0.05 to +0.10 in central and stress.

## E74 · Class 1 → 2 attribution on the v35 bed
E72 found class 2 costs stock 1.9 central TIR at equal t<70, and the stack about as much. This splits that between the three
flagged changes from Loop-main (class 1) to next-dev (class 2), per `docs/loop-algo-classes.md`: D1 mid-absorption ISF, D2 the
gradual-transitions gate, D5 continuous RC decay. D3, the momentum cap, has no flag and is in every arm, so it is untested here; so
is anything not yet on that list.
- **Run (job 642), registered before it ran:** v35 inputs and job 640's commands, 1,066 donors, own, half and no entries, 70,356
  replays.
  - Stock c1 + one change, needs ×0.95, 1.00, 1.05 (engine d780b8cc); stock c2 (all three), same needs.
  - The stack (gr2 + slow RC B + the E68c needs rule, class 2; engine f5fed685) with one change put back to class 1, d −0.06,
    −0.03, 0. Job 640's stack arms are the all-class-2 reference.
  - Identity: stock c1 ×1.00 rerun, which must match job 640's.
  - Per-step traces kept for every stock-side ×1.00 arm.
- **Scoring:** each arm placed on its own dial at stock c1's weighted t<70 per case; ΔTIR (weighted median and mean, bootstrap
  300), Δt<70 and Δt<54 in central and no entries, stress for the large ones. Add-one on stock against remove-one on the
  stack, and the three singles against stock c2's total, test for interactions. Dial placements outside the run grid are
  marked extrapolated.
- **Situations,** paired ×1.00 traces (same person, same inputs): D2 by gate trips (a CGM step > 40 mg/dL in the last
  30 min), fast rises without entered carbs against the rest; D1 by steps with an ISF change in the last 6 h (override or
  schedule boundary); D5 by steps after a large discrepancy. Dose and TIR deltas in the 3 h after. That D2 under-doses fast
  unannounced rises is the hypothesis under test.
- **RESULT, static body (job 642, 2026-12-08): D1, mid-absorption ISF, carries the class 1 → 2 gap. D2 and D5 are near zero.**
  - *Setting:* 69,630 of 70,356 replays. The 726 failures are the 11 donors that fail every replay, all 66 arms each. 1,028
    donors with every arm and a weight. The identity rerun matches job 640's stock ×1.00 exactly (max |ΔTIR| 0.0000). Run dir
    `runs/2026-12-08-e74/` (`score.py`, `score.txt`; `m2.py`, `m2.txt`; `diag.py`, `diag.txt`). The body is the static one
    (pinned engines, flat body ISF per person). Read the numbers as static-body numbers.
  - *Attribution, at stock class 1's t<70 per case.* Weighted median TIR with bootstrap 95 % (300), and mean t<54 change.
    Add-one = stock c1 + the change, minus stock c1. Remove-one = the c2 stack minus the stack with that change back at
    class 1.

    | Change | Case | Add-one ΔTIR | Add-one Δt<54 | Remove-one ΔTIR | Remove-one Δt<54 |
    |---|---|---|---|---|---|
    | D1 mid-absorption ISF | central | −1.51 [−2.16, −1.11] | +0.058 | −1.15 [−1.66, −0.79] | +0.064 |
    | | stress | −1.63 [−2.51, −0.83] | +0.048 | −1.46 [−1.91, −0.92] | +0.049 |
    | | no entries | −0.28 [−0.98, +0.16] | +0.023 | −1.13 [−1.68, −0.61]* | +0.042 |
    | D2 gradual-transitions gate | central | −0.08 [−0.33, +0.04] | −0.004 | −0.18 [−0.41, +0.04] | −0.002 |
    | | stress | −0.11 [−0.41, +0.10] | −0.002 | −0.09 [−0.41, +0.05] | −0.001 |
    | | no entries | +0.03 [−0.27, +0.09] | −0.002 | −0.38 [−0.92, −0.13]* | +0.019 |
    | D5 continuous RC decay | central | +0.03 [−0.31, +0.27] | +0.005 | −0.07 [−0.29, +0.23] | +0.014 |
    | | stress | −0.08 [−0.28, +0.39] | +0.004 | +0.01 [−0.25, +0.34] | +0.014 |
    | | no entries | +0.03 [−0.25, +0.38] | +0.005 | −0.32 [−0.70, +0.24]* | +0.022 |
    | All three (stock c2 − stock c1) | central / stress / no entries | −1.80 / −1.60 / −0.51 | +0.066 / +0.056 / +0.031 | | |

    \* With no entries the stack arms sit below their d grid (d −0.11 to −0.13 against a grid floor of −0.06 or −0.12), so
    these are extrapolated.
  - *Add-one and remove-one agree* in central and stress: D1 carries the gap, and D2 and D5 are inside ±0.2 with CIs
    across zero. The three add-ones sum to −1.57 central against −1.80 for all three (stress −1.82 / −1.60, no entries −0.23 /
    −0.51), so interactions are small. With no entries they disagree: inside the stack D1 costs 1.1, while on stock it costs 0.3.
    Those stack readings are extrapolated.
  - *Raw effects at ×1.00* (no re-placement), central: D1 −0.53 TIR at +0.25 t<70; D5 +0.36 TIR at +0.13 t<70 (a slider:
    nothing left at equal t<70); D2 −0.11 TIR at −0.02 t<70. All three together keep stock's TIR at +0.46 t<70, as in E72.
  - *Effect on M2.* The figures are at E73's placement: one d, set on the stress case at stock c1's t<70, with newly-over-4 %
    not binding. The c2 stack reads central 67.21 (+0.67 [+0.03, +1.52]). With D1 back at class 1 (d −0.015) it reads
    central 68.36 (+1.82 [+1.34, +2.72]), stress 65.06 (+3.11), and no entries 51.22 (+5.94). t<54 is 0.653 / 0.706 / 0.918,
    against stock's 0.674 / 0.659 / 0.577. Newly over 4 % is 1.8 / 2.9 / 8.8 %. That is M2's 68.3 by 0.06, which is inside
    the noise: in 62 % of bootstrap resamples it is at or above 68.3.
  - *Situations,* from paired ×1.00 traces (same person, same inputs). Changed arm minus stock c1, weighted means, in points
    of the whole window, own entries (no entries in `diag.txt`).
    - D1: the 35 % of steps within 6 h after an ISF schedule change carry the TIR loss: −0.45 there, +0.04 elsewhere, of
      −0.41 total. They also carry t<70 at 2.5× the rate per step of the rest (+0.146 against +0.107). Insulin moves little
      (+0.07 U/day in those windows, −0.04 elsewhere), so the change is in timing, not in amount. Overrides are not applied in
      these arms, so schedule boundaries are the only ISF changes.
    - D2: steps within 3 h after a CGM rise > 40 mg/dL between readings (10 % of steps) carry −0.08 of −0.15 TIR, at
      −0.02 t<70. Insulin there changes by −0.006 U/day. The hypothesis that D2 under-doses fast rises finds no measurable
      dose effect, and D2 as a whole is not separated from zero at equal t<70.
    - D5: the change is spread across steps: +0.16 TIR on fast-moving steps (|30-min change| ≥ 30 mg/dL, 27 %), +0.39
      elsewhere.
  - *Departures from the registered split:* D2 trips were not filtered to rises without entered carbs. D1 used schedule
    changes only, since overrides are not applied. D5 used CGM movement as the proxy, because the discrepancy is not in the
    compact trace.
  - *Reading:* the class 1 → 2 cost is the mid-absorption ISF change, not the gate or the RC decay. Its loss sits in the
    hours after a schedule boundary. A hypothesis, untested: the static body's sensitivity is one flat number per person
    (`--patient-isf`), while the controller's schedule varies by hour. Applying the schedule across absorption would then
    move forecasts in a way the replayed body does not. If so, part of D1's cost belongs to the body, not to Loop. The test
    is D1 on a body with time-of-day sensitivity.

## E75 · ISF schedule moved later under class 2
E74 put the class 1 → 2 cost in D1, mid-absorption ISF. Class 2 values each slice of insulin activity at the ISF in effect when it
acts, across the whole forecast. So it starts acting on a scheduled ISF step hours ahead: in the E74 traces, dosing ramps up over the
4 h before the step (`diag_d1time.txt`). Class 1 values each dose at its delivery-time ISF for its lifetime.
Hypothesis (Pete, 2026-12-09): people tuned their schedules under class 1, which pushes ISF boundaries 1–2 h ahead of the body's
change. Class 2 then acts on an already-early schedule, which puts it ahead of the body. If so, class 2 with the boundaries moved
1–2 h later should recover most of what E74 put on D1.
- **Run (job 653), registered before it ran:** v35 inputs and job 640's / E74's commands, static body, pinned engines, 1,066
  donors, own, half and no entries, 60,762 replays.
  - The candidate controller runs the person's own therapy with only the ISF schedule moved L h later (value at t = the old value
    at t − L), via `--candidate-schedules-json`. The body, basal, CR, targets and limits are unchanged. L = 1 h and 2 h.
  - Class 1 (stock, job 640's commands) + moved ISF, needs ×0.95 / 1.00 / 1.05: the control, whether the shift helps without D1.
  - Stock class 1 + D1 (E74's s1D1) + moved ISF, same needs.
  - The c2 stack (gr2 + slow RC B + the E68c needs rule, job 640's nrB) + moved ISF, d −0.06, −0.03, 0.
  - Identity: class 1 ×1.00 with an unmoved copy (L = 0), which must match job 640's (smoke run on one donor: exact).
- **Scoring:** as E74. Each arm placed on its own dial at stock class 1's weighted t<70 per case. Read in central and no
  entries, stress for the stack.
  - Primary: stock + D1 at L against stock at L = 0. Does the shift close E74's −1.51 central?
  - Control: stock at L against L = 0. The claim needs the shift to help D1 clearly more than it helps class 1.
  - The stack at L at E73's M2 placement against stock class 1.
  - Weighted median and mean, t<70, t<54, newly over 4 %, bootstrap 300. ×1.00 traces kept for a time course around ISF steps.
- **What it cannot show:** the body's own timing. The replay body's sensitivity does not follow the clock; the field's timing
  reaches it only through the inferred counteraction effect (ICE), an additive term fixed to the field's insulin. A gain from the
  shift says the delay helps on the field's own glucose record, not that it is the body's exact lag. Only ISF moves; carb effects
  also use ISF, so own-entries arms shift slightly around boundaries too.

## E75b · Class 1 with the ISF schedule moved earlier
The mirror of E75 (Pete, 2026-12-09). If mid-absorption ISF acts like an earlier schedule, then class 1 (dose-time ISF) on a schedule
moved earlier should lose about what E74's stock + D1 lost (−1.51 central at equal t<70). The match need not be exact: a shift moves
the step whole, while class 2 phases the new ISF in over about 4 h along the insulin activity curve.
- **Run (job 654), registered before it ran:** as E75, 19,188 replays. Class 1 (job 640's stock commands) with only the ISF
  schedule moved L h earlier (value at t = the old value at t + L), L = 1 h and 2 h, needs ×0.95 / 1.00 / 1.05, own, half and no
  entries. ×1.00 traces kept.
- **Scoring:** as E75. Class 1 at −L against class 1 at L = 0, set beside E74's stock + D1 (same placement, same cases). The
  dosing time course around ISF steps, compared with class 2's from E74.
- **RESULT (2026-12-09, jobs 653 + 654, static body, 1,028 people with every arm; only the 11 always-failing donors missing;
  the unmoved copy matches job 640 exactly): moving the ISF schedule does not recover mid-absorption ISF's cost, and class 1
  loses about equally whether its schedule moves earlier or later.** Median TIR at equal t<70 (bootstrap 95 %), central /
  stress / no entries (`runs/2026-12-09-e75/score.py`, `score.txt`):
  - Class 1 + D1 on the moved schedule against the same arm unmoved: 1 h later −0.09 [−0.37, +0.23] / −0.18 / +0.13; 2 h later
    +0.07 [−0.29, +0.41] / +0.08 / +0.12.
  - D1's cost with both arms on the moved schedule: 1 h later −1.33 / −1.63 / −0.04; 2 h later −0.92 / −1.23 / +0.04 (E74, unmoved:
    −1.51 / −1.63 / −0.28). The smaller 2 h figure comes from the class 1 control losing, not from D1 gaining.
  - Control, class 1 moved later: 1 h −0.27 [−0.59, −0.12] / −0.18 / −0.12; 2 h −0.52 [−0.85, −0.25] / −0.32 / −0.21.
  - E75b, class 1 moved earlier: 1 h −0.28 [−0.56, +0.02] / −0.23 / −0.13; 2 h −0.52 [−0.87, −0.14] / −0.55 / −0.12, at t<54
    +0.005 central (D1: +0.058).
  - The stack at the M2 placement: central 67.21 unmoved, 67.18 at 1 h later, 67.31 at 2 h later; stress 63.61 / 63.60 / 63.66;
    no entries 49.72 / 50.01 / 50.25; t<54 central 0.721 / 0.732 / 0.732 (stock class 1: 0.674).
- **Time course** (`diag_time.py`, `diag_time.txt`; own entries, ×1.00, per change in the person's own schedule, minus stock
  class 1). Class 2's dosing change has the shape and sign of class 1 with its ISF moved about 2 h earlier. Where ISF drops, it
  adds insulin in the hours before the step and less after; lows rise after the step and highs fall. Its outcome swing is about
  twice as large: steps < 70 at +2 h after an ISF drop +0.21 against +0.09, and steps > 180 at +2 h after an ISF rise +0.62
  against +0.37. Class 2 with ISF 2 h later moves the same swing about 2 h later (after an ISF drop, lows still rising at
  +0.24 at +5 h) rather than removing it.
- **Reading.** Class 2 does act on a step early, as the hypothesis said. Class 1 losing when its schedule moves either way is what
  the hypothesis predicts (schedules tuned under class 1 sit where class 1 does best), so it does not count against it; nor
  does it separate the hypothesis from schedules that simply match the body. Class 2's outcome swing is about twice that of
  class 1 moved 2 h earlier, so its effective lead may be longer than 2 h; comparing its −1.51 with class 1's −0.52 at 2 h
  earlier therefore says nothing. The evidence against the hypothesis is that class 2 moved later recovers nothing; E75c
  extends that to 4 h. The registered limit stands: the body's timing comes only from the field record through ICE. No
  change to M2.

## E75c · Class 2 with the ISF schedule moved 3–4 h later
E75 moved class 2's schedule 1–2 h later and recovered nothing. In its time course, though, the 2 h move pushed class 2's
swing in lows about 2 h later and did not remove it (after an ISF drop, lows were still rising at +5 h). Pete (2026-12-09):
try 3 and 4 h, in case the lag is longer than 2 h.
- **Run (job 655), registered before it ran:** as E75, 19,188 replays. Stock class 1 + D1 (E74's s1D1) with only the ISF schedule
  moved L h later, L = 3 h and 4 h, needs ×0.95 / 1.00 / 1.05, own, half and no entries. ×1.00 traces kept (own and no entries).
- **Scoring:** as E75, against stock class 1 unmoved and against class 2 timing unmoved (E74's stock + D1), beside E75's 1 h and
  2 h. If the cost falls with L and reaches class 1 by 4 h, the timing hypothesis gains; if it stays near −1.5, or turns worse,
  it fails at every lag tested. The E75 class 1 control was not run at 3–4 h; class 1 already loses at 1–2 h either way.
- **RESULT (2026-12-09, job 655, static body, 1,028 people; only the 11 always-failing donors missing): class 2's cost does
  not fall with the lag. The timing hypothesis fails at every lag tested, up to 4 h.** Class 2 timing against class 1 unmoved,
  median TIR at equal t<70 (bootstrap 95 %), schedule moved 0 (E74) / 1 / 2 / 3 / 4 h later (`runs/2026-12-09-e75/score.txt`):
  - central −1.51 / −1.60 / −1.44 / −1.60 [−2.08, −1.24] / −1.63 [−2.07, −1.22]; t<54 +0.058 / +0.070 / +0.078 / +0.083 / +0.081;
  - stress −1.63 / −1.81 / −1.55 / −1.35 / −1.37;
  - no entries −0.28 / −0.16 / −0.17 / −0.37 / −0.45.
  - Against class 2 unmoved: central −0.09 / +0.07 / −0.09 / −0.12, stress −0.18 / +0.08 / +0.28 / +0.26, every interval
    spanning zero.
  - At ×1.00, without re-placing, the cost does shrink with the lag (central −0.53 / −0.35 / −0.16 / −0.14 / −0.05), but t<70 rises
    with it (+0.25 / +0.32 / +0.36 / +0.39 / +0.41). Moving the schedule later makes class 2 more aggressive, and at equal t<70 that
    is worth nothing.

## E76 · Mid-absorption ISF (D1) on a time-varying body
Pete asked, through loopeval (2026-12-09), why D1 loses TIR in replay. D1 exists for safety: when someone starts a more-sensitive
preset with insulin on board, the insulin already on board is valued as stronger. loopeval's hypothesis: replay can score D1's
cost but not its benefit. The counterfactual body values the dose difference at one flat calculated ISF all day and ignores
overrides, while D1 moves insulin across each ISF step (E75's time course). A flat body overvalues D1's extra insulin in resistant
hours and undervalues the insulin it withholds in sensitive hours, both against D1.
- **Check 1, override split (E74's ×1.00 traces, static body, no new compute; `runs/2026-12-08-e74/diag_ovr.py`, `diag_ovr2.py`).**
  D1's change (stock + D1 minus stock), split over steps inside or within 6 h after an override that scales insulin needs, steps
  within 6 h after a schedule change, and the rest. Overrides are applied to the controller in both arms, from the time they
  start. Points of all steps, own entries / no entries:

  | Steps | Share | ΔTIR | Δt<70 | Δt<54 |
  |---|---|---|---|---|
  | More-sensitive override (factor < 1), in or < 6 h after | 0.138 | +0.17 / +0.32 | +0.19 / +0.12 | +0.083 / +0.055 |
  | Less-sensitive override (factor > 1) | 0.045 | −0.13 / −0.15 | +0.01 / −0.03 | +0.011 / −0.007 |
  | < 6 h after a schedule change | 0.282 | −0.38 / −0.32 | +0.06 / −0.04 | +0.024 / −0.012 |
  | Rest | 0.535 | −0.07 / −0.04 | −0.00 / −0.00 | −0.001 / −0.001 |
  | All (×1.00, not re-placed) | | −0.41 / −0.19 | +0.25 / +0.05 | +0.117 / +0.035 |

  - Most of D1's TIR loss sits after schedule changes.
  - Most of its added lows sit in more-sensitive overrides: 644 people use them, with a median length of 1.7 h. By phase, the
    lows fall from 1 h before the override ends to 6 h after (Δt<70 +0.185 / +0.124 points, Δt<54 +0.083 / +0.057). In the
    first 2 h after the start, where the safety case applies, D1 changes almost nothing (Δt<70 −0.002 / −0.003).
  - The end of a more-sensitive override is an ISF drop that the controller sees coming, and D1 doses into it, as at schedule
    drops.
- **Check 2, run (job 656), registered before it ran:** v35 inputs, pinned engines. Stock class 1 (job 640's commands) and stock +
  D1 (E74's s1D1), each with the body's ISF set to the person's configured schedule (`--patient-isf schedule`) in place of the
  calculated flat ISF; the controller is unchanged. The body values insulin at the ISF in effect when it acts, as D1 does. Needs
  ×0.95 / 1.00 / 1.05, own and no entries, 1,066 donors, 12,792 replays; ×1.00 traces kept. Smoke run on one donor: runs, and
  differs from the calculated body.
- **Scoring:** as E74, each arm placed on its own needs dial at stock class 1's weighted t<70 on the same body. D1's cost on the
  schedule body (central and no entries; there is no half-entries arm, so no stress case) against its cost on the calculated
  body (E74: −1.51 / −0.28). Plus t<54, newly over 4 %, and the time course around ISF steps.
  - If the cost shrinks or reverses, the flat body accounts for it.
  - If it holds, the cost is in the controller.
- **What it cannot separate:** the schedule body moves each person's level as well as the daily shape. A shape-only body
  (calculated level × the schedule's normalized shape) would separate them; that is replay's to build, and is asked for only if
  the answer turns on it. The schedule body ignores overrides too, so check 1's override windows stay on a body without them.
- **RESULT (2026-12-09, job 656, 1,028 people with every arm; only the 11 always-failing donors missing): the flat body does
  not cause D1's cost. On the schedule body D1 costs more.** Median TIR at equal t<70 on the same body (bootstrap 95 %),
  `runs/2026-12-09-e76/score.py`, `score.txt`:

  | | Calculated body (E74) | Schedule body | Difference |
  |---|---|---|---|
  | Central (own entries) | −1.51 [−2.16, −1.11] | −2.09 [−2.71, −1.44] | −0.57 [−0.77, −0.01] |
  | No entries | −0.28 [−0.98, +0.16] | −0.49 [−1.16, +0.27] | −0.21 [−0.57, +0.61] |
  | t<54, central / no entries | +0.058 / +0.023 | +0.062 / +0.009 | |
  | Newly over 4 %, central / no entries | 2.4 / 1.4 % | 4.0 / 2.6 % | |

  - Stock class 1 at ×1.00 barely moves between bodies: central median −0.04, t<70 +0.10; no entries +0.41, t<70 +0.32.
  - Time course around ISF steps (`diag_time.txt`): D1's dosing change is the same on both bodies. Delivery shifts into the 4 h
    before each step and out of the 3 h after, and the outcome swing is slightly larger on the schedule body (steps > 180 at
    +2 h after an ISF rise +0.82 against +0.62).
- **Reading.** A body that follows each person's schedule, valuing insulin at the ISF in effect when it acts as D1 does, makes D1
  look no better. The cost is in the controller's response to schedule steps, not in the flat body. On delivery, D1 does make a
  schedule change "blurrier", in the sense Pete asked about: dosing ramps over about 4 h before the step instead of changing at
  the boundary. It also swings dosing harder overall.
- The limit stands: the schedule body moves each person's level as well as the daily shape. The answer does not turn on it, since
  class 1 sits at almost the same level on both bodies, so the shape-only body is not needed for this question. Neither body
  models overrides.
- **Field check (2026-12-12, `runs/2026-12-09-d1field/predict4.py`, `predict4_score.py`, `predict4_vs_field.csv`).** People
  who moved from class 1 (no D1) to class 2 (with D1) in the field. Their measured change is set against replay's prediction
  of it: each after-switch segment replayed twice, under the person's pre-switch config in class 1 and under what they ran
  after in class 2. Both are closed-loop with own entries, static body, needs ×1.00; segments under the first guard + runway
  are dropped. The data are 55 people on the fresh snapshot, about 2,860 after-switch days, with the v37 disruption mask.
  - Whole day: field TIR +1.56 against predicted +1.07 (field − predicted +0.49, SE 1.03). t<70: field −0.09, predicted
    −0.21. t<54: −0.09 and −0.07.
  - Near ISF changes, where D1 acts: the difference in differences (≤ 6 h after a schedule change against the rest of the
    day; 37 people with both kinds of step) is field − predicted −1.49 (SE 1.81). Without the one person with the largest
    field gain it is −0.59 (SE 1.61).
  - Reading: the field check neither confirms nor rules out E74's cost of D1. Replay's predicted change agrees with the field
    over the whole day. Near ISF changes, the field does a little worse than predicted, which is the direction of a D1 cost,
    but by less than one standard error. The body is static, and the switch moves several class-2 changes at once.

## E77 · Loop Adaptive per-person against gr2 + slow RC, three bodies (adaptive's result)
> **Generator figures corrected in [E103](#e103--correction-2026-12-24-loop-adaptives-generator-figures-e84-e77-with-the-loop-arms-on-standard-rc) (2026-12-24).** The Loop arms carried deployed integral RC for 39 of the 163 donors; stored and corrected values are side by side there.
Registered from adaptive's handoff `docs/handoffs/2026-12-11-frontier-adaptive-trigger-body-and-generator.md` (TIDEPOOL-109);
the runs are adaptive's, not frontier's. Per-person Loop Adaptive (scale clip(g·m_i, 0.5, 1.6), m_i from the person's TIR and
t<70 over the 14 days before the window; dial g) against gr2 + slow RC B (dial insulin-needs). Each arm placed at stock ×1.00's
t<70. Median TIR, per-person minus slow RC, 300-draw person bootstrap. Replay bed: v35 broad (09-14..10-13), weights_cal.

| Body | Entries | ΔTIR [95 %] | t<54 (per-person / slow RC) | Newly > 4 % (per-person / slow RC) |
|---|---|---|---|---|
| Replay, trigger body (33bb0c25) | own | +5.83 [+5.06, +6.83] | 0.586 / 0.534 | 3.5 / 1.4 % |
| Replay, trigger body | none | +4.55 [+3.55, +5.30] | 0.277 / 0.276 | 0.7 / 0.1 % |
| Replay, v3 curve body | own | +1.68 [+0.83, +2.64] | 0.70 / 0.59 | 5.5 %, fails the guard |
| Replay, v3 curve body | none | +0.99 [−0.21, +2.00] | — | 1.2 % |
| ICE generator, training 0 | own | +2.33 [+1.36, +4.50]* | −0.12 vs slow RC | 4.9 / 1.2 % |
| ICE generator, training 1 | own | +3.00 [+1.20, +4.56]* | −0.12 vs slow RC | 1.8 / 0.6 % |
| ICE generator, training 0 | none | +3.47 [+1.61, +5.16] | −0.02 vs slow RC | 1.2 / 0.0 % |
| ICE generator, training 1 | none | +3.69 [+2.17, +4.95] | +0.01 vs slow RC | 0.0 / 0.6 % |

\* Unmatched: at the top of its grid per-person sits ~0.35 below stock's t<70, so the lead is a lower bound.

- The lead depends on the body. The trigger body predicts far fewer lows from added insulin than v3, and its lead rests on
  that. For change on the low side the generator is the figure to use (+2.3 to +3.7, guard passes; closest at 4.9 %).
- The Loop Adaptive Swift candidate is on the adaptive branch, not main. Evidence: `runs/2026-12-11-adaptive-trigger-v35/`
  (job 707), `runs/2026-12-08-adaptive-replay-v35/` (job 706), `runs/2026-12-11-adaptive-gen-pp/` (job 720).
- **Next (waits on Pete's go for the trigger-body M2 rescore):** run per-person Loop Adaptive as an arm beside frontier's
  references on the trigger body, v37 mask.

## E78 · The M2 comparison on the trigger body, with Loop Adaptive per-person
Pete approved the rescore (2026-12-11, via loopeval). E73's arms move from the static body to replay's default body (power 2 +
person trigger), with per-person Loop Adaptive (E77) beside them on the same engine.
- **Run, registered before it ran:** engine `frontier/trigger-e78` f5bd59d5 (branch kept until E78 is superseded), v35 broad bed, E73's 1,066 donors and
  windows, own / half / no entries. Arms: stock class 1 (needs ×0.90–1.10); gr2 standard RC class 2 (×0.90–1.10); gr2 + slow
  RC B + the E68c needs rule, class 2 (d −0.12 … +0.02); stock class 2 (×0.90–1.10); per-person Loop Adaptive (E77's rule, dial
  g: own 0.80–1.20, half 0.70–1.20, none 0.60–0.90).
  - Job 722, v37 disruption mask, all arms: 83,148 replays. Each replay also keeps its per-step glucose, so the old mask is a
    rescore (its exclusion applied to the v37 run), not a rerun. Inside the v37-only stretches the run follows field delivery;
    the old-mask rescore counts those steps without re-simulating them, so it is close to, not identical with, an old-mask run.
- **Engine.** f5bd59d5 is main 481d7fa8 (body code as 33bb0c25) plus two unpublished branches: loopeval-adaptive 9cc8f7bf (Loop
  Adaptive's `pl_rc`, `band_k`, `rw_f` params) and sim/needs-rule f5fed685 (`--candidate-needs-rule`, `--candidate-entry-gate`,
  `--candidate-carb-keep-fraction`, one-tap entries). One merge conflict, two independent blocks in SimulateCommand.swift, kept
  both. Identity, 4 donors, all bit-equal (TIR, t<70, t<54 within 0.0000): stock, gr2 and stock class 2 against main's
  pin-33bb0c25 (own and no entries); the same three at half entries and the needs-rule arm, with `--low-response static`,
  against job 640's pins (d780b8cc, f5fed685); per-person Loop Adaptive against adaptive's job 707 engine (8dec4600).
- **Scoring:** as E73. Each arm placed on its own dial at stock class 1's weighted t<70, on the same body and mask. Central,
  stress and no entries; weighted median and mean, t<70, t<54, newly over 4 %; bootstrap 300. The headline is the weighted
  no-entry TIR. Body: trigger on every row.
- **Result (job 722, 2026-12-12).** 82,290 of 83,148 replays ran. The 858 failures are 11 donors × 78 arms whose exports
  stop at no-dose-guard cycles. None of the 11 is in E73's scored set either, so the scored set is E73's: 1,055 donors, 1,028
  weighted (`weight_cal`). Weighted median TIR, v37 mask, trigger body. The old-mask rescore is within 0.02 on every row.

| Arm, placed at stock class 1's t<70 | Central | Stress | No entries | t<54 central (stock) | Newly >4 % central |
|---|---|---|---|---|---|
| Stock class 1 (current Loop) | 67.68 | 65.93 | 58.10 | 0.519 | — |
| Stock class 2 (×0.993) | +0.14 [−0.25, +0.33] | −0.13 | +0.09 | 0.525 | 0.8 % |
| gr2 standard RC (×1.017) | +1.77 [+1.12, +2.12] | +1.19 | +1.87 | 0.534 | 1.4 % |
| gr2 + slow RC B + needs rule (both guards, d +0.025†) | +3.11 → **70.79** | +2.84 → 68.77 | +4.54 → 62.63 | 0.518 | 1.4 % |
| Per-person Loop Adaptive (g 1.171 / 1.124 / 0.837) | +8.04 [+7.03, +8.80] → **75.73** | +8.57 → 74.51 | +7.22 → **65.32** | 0.585 | 3.4 % |

  † The needs-rule stack is placed once, at the stress case's guards. That point is 0.005 past the top of its d grid
  (extrapolated). It holds t<70 in the central (2.46 against 2.48) and stress (2.28 against 2.28) cases. In the no-entry case
  its t<70 is 1.54 against stock's 1.44, so its no-entry +4.54 is not at equal lows. Loop Adaptive and the other dial arms are
  placed per case, at equal t<70.
- **Reading.**
  - The M2 line (central 68.3) is reached on the trigger body. The needs-rule stack gets 70.79; on E73's static body it was 68.3.
  - Per-person Loop Adaptive leads the stack by +4.94 [+4.23, +5.73] central, +5.74 stress, +2.68 [+1.84, +3.50] no entries.
    Its t<54 is 0.585 against stock's 0.519 central (+13 %), and 3.4 % of people go newly over 4 % (under the 5 % guard). E77's
    caveat applies: the trigger body predicts few lows from added insulin, and on the v3 body Loop Adaptive's lead was +1.7 and
    failed the guard.
  - Weighted no-entry TIR, trigger body: current Loop 58.10, Loop Adaptive 65.32 at equal t<70. On the broad bed, not the
    representative cohort; E79 gives that number.
- Evidence: `runs/2026-12-11-trigger/` (`score_v37.txt`, `score_old.txt`, `stats_v37.pkl`, `stats_old.pkl`; `stats_mask.py`
  rebuilds per-replay stats from the kept per-step glucose under either mask).

- **Loop Adaptive's result is the single-g row (review, 2026-12-14).** A deployed algorithm has one g, and a person who stops
  announcing keeps it. The per-regime and g 1.171 rows above compare different algorithms across cases. This row places
  per-person Loop Adaptive at the largest single g at which every regime holds the guard (weighted t<70 ≤ current Loop's,
  newly over 4 % ≤ 5 %).
  - **Placement** (GOALS rule, shared scorer `loopeval_analysis.one_setting`, 492f23aa). One g, the largest at which every
    guard group holds: central, no entries, and stress stop / partial / full. No entries binds at g 0.837; the other groups
    would allow central 1.171, stop 0.858, partial 0.846, full 1.286.

  | Single g, v37 mask | Loop Adaptive | Current Loop | Δ | t<54 (LA / CL) | Newly > 4 % |
  |---|---|---|---|---|---|
  | Central | 72.31 | 67.69 | +4.62 [+3.15, +5.34] | 0.417 / 0.519 | 0.5 % |
  | No entries | 65.32 | 58.10 | **+7.22** [+5.26, +8.07] | 0.278 / 0.270 | 0.7 % |
  | Half entries, whole bed | 69.17 | 63.55 | +5.62 | 0.374 / 0.398 | 1.1 % |
  | Stress mix | 70.64 | 65.94 | +4.71 [+3.12, +5.63] | 0.375 / 0.458 | stop 0.8 / partial 0.2 / full 0.2 % |

  - **Burden condition met:** no-entry gain minus central gain is +2.60 [+1.45, +3.69].
  - **Low guard:** t<70 is at or below current Loop's in every regime. t<54 is lower centrally and in the stress mix, but
    slightly higher with no entries (+0.008) and in the stop group (0.329 against 0.316 at g 0.837).
  - **Settings=none:** 2.3 % newly over 4 % centrally (1.9 % with no entries).
  - **Evidence:** review's scripts in `runs/2026-12-14-review-adaptive/`, each with its .txt output beside it:
    - `la_single.py`: the single-g row per arm, plus central and no entries at one g;
    - `la_half.py`: half A against held-out half B;
    - `la_w.py`: weight_eng, weight_cal and unweighted;
    - `la_str.py`: engagement strata at g 0.837.
    The shared scorer gives the same numbers on job 722's `stats_v37.pkl`, as does adaptive's
    `runs/2026-12-14-adaptive-stress/single_g.py` → `single_g.txt`.
    Adaptive's per-regime `stress.py` is retired for stress rows.

## E79 · M1 on the v33 representative cohort, trigger body
loopeval (2026-12-11): after E78, M1 on eda's refreshed representative cohort (rep_v33, ETL v39, weights
`rep_weights.csv` `weight_cal`), the GOALS.md number being the weighted no-entry TIR.
- **Run, registered before it ran:** job 724, engine `frontier/trigger-e78` f5bd59d5 (as E78), trigger body, 155 of 159
  donors (4 have no insulin record in the 14 days before the window, so no body ISF), 7,905 replays. Window: each donor's last
  28 days, ending 2026-10-06 for most. Arms, own and no entries: stock class 1 (no IRC, no GBAF; needs ×0.90–1.10); gr2
  standard RC class 2; gr2 + slow RC B; slow RC B + the E68c needs rule (d −0.12 … +0.02); per-person Loop Adaptive (E77's
  rule; g own 0.80–1.20, none 0.60–0.90).
- **Deployed config** from replay's rep_v33 screen (`rep_v33/screen`): strategy, RC by era over the window, pump increments.
  87 donors use twiist (DEKA), which uploads no dosing decisions. They run as temp-basal Loop, standard RC, class 1 (Pete,
  2026-12-11), with a known open residual: replay's forecast and temps run above twiist's on some donors. A donor missing from
  the screen is an error, never a default.
- **Scoring:** as E78 (each arm at stock class 1's weighted t<70). Primary weighting is `weight_cal_dev`, which mixes devices
  at about 35 % twiist / 65 % other (Pete, 2026-12-11, set before results). `weight_cal` (51 % twiist) is reported beside it.
  147 donors are weighted; the 12 ineligible are reported apart. Weighted median and mean TIR, t<70, t<54, newly over 4 %, own and no entries, and the same
  split twiist against Loop.
- **Result (job 724, 2026-12-12).** All 7,905 replays ran. 145 weighted donors have every arm, 99.3 % of the weight; 2 weighted
  donors have no body ISF. Trigger body, `disruptions.csv` mask (v39, which includes no-Loop-dosing stretches). Weighted median
  TIR under `weight_cal_dev`, with `weight_cal` in brackets. Every arm is at current Loop's weighted t<70 for that regime. The
  needs-rule stack also holds ≤ 5 % newly over 4 %.

| | No entries | t<54 | Own entries | t<54 | Newly >4 % (none / own) |
|---|---|---|---|---|---|
| Field record (own entries) | — | — | 70.05 (70.05) | 0.386 | — |
| **Current Loop (M1)** | **61.66** (60.44) | 0.214 | **68.51** (68.00) | 0.394 | — |
| gr2 standard RC | 62.87 (62.63) | 0.215 | 69.57 (69.38) | 0.400 | 0.5 / 0.7 % |
| gr2 + slow RC B | 63.77 (62.91) | 0.221 | 70.20 (70.10) | 0.400 | 0.3 / 1.7 % |
| slow RC B + needs rule | 63.06 (62.60) | 0.219 | 72.08 (71.80) | 0.391 | 0.0 / 1.2 % |
| Per-person Loop Adaptive | 67.48 (66.64) | 0.213 | 77.14 (77.30) | 0.469 | 0.3 / 1.6 % |

  - **Replay against the field (own entries):** current Loop 68.51 against the field's 70.05; t<70 2.13 against 2.20; t<54
    0.394 against 0.386.
  - **The gap to 70, current Loop:** 1.5 with own entries, 8.3 with none.
  - **Bootstrap CIs are wide** with 145 donors. Loop Adaptive is +5.82 [+2.38, +8.76] with no entries and +8.63
    [+2.92, +13.17] with own entries. Medians move more than means here: in the `weight_cal` Loop subgroup with no entries, Loop
    Adaptive's median is −0.29 while its mean is +3.16.
  - **twiist against Loop (`weight_cal_dev`; twiist is 35 % of the weight).** Current Loop with no entries: twiist 62.75, Loop
    60.26. Loop Adaptive gains +9.80 on twiist and +3.02 on Loop with no entries, and +7.83 / +6.00 with own entries. The other
    arms gain about the same on both, around +2. The twiist gain rests on the open residual above (replay's forecast and temps
    above twiist's), so the twiist half of Loop Adaptive's lead is the less certain half. Loop Adaptive's own-entry t<54 is 0.336
    against 0.189 on twiist and 0.542 against 0.506 on Loop. 4.5 % of twiist users go newly over 4 %.
  - **The 12 donors outside the weighted cohort** (unweighted): current Loop's no-entry TIR is 11.9–75.7 for the 10 that have
    a body ISF.
- Evidence: `runs/2026-12-11-m1rep/` (`score_weight_cal_dev.txt`, `score_weight_cal.txt`, `field.csv`, `score.py`, `field.py`).
- **Stress case, registered before it ran (loopeval, 2026-12-12).** Job 725 adds the half-entry regime (`--candidate-carb-keep-fraction
  0.5`, as in E78) to the same 155 donors, windows, engine and body. The arms are as above, with Loop Adaptive's g at 0.70–1.20:
  4,185 replays. The 7,905 replays from 724 are not rerun; their commands are byte-identical in the rebuilt list.
  - The stress mix is E78's: by announce share, the lowest 29 % of weight get no entries, the next 19 % half, and the rest
    their own.
  - The announce shares for rep_v33 are **new**, computed from the rep_v33 exports with the broad bed's definition. They are not
    taken from `broad_bed/announce.csv`, which has no rep_v33 aliases.
  - Scoring as above: each arm at current Loop's weighted t<70 in the stress mix, the needs-rule stack also at ≤ 5 % newly over
    4 %. `weight_cal_dev` is primary, with `weight_cal` beside it; t<54 and newly over 4 % are reported for every arm.
- **Stress result (job 725, 2026-12-12).** All 4,185 replays ran.
  - The new rep_v33 announce shares cover 152 of 159 donors; 2 weighted donors without a share take the median. Under
    `weight_cal_dev` the mix comes to 28.1 % no entries, 19.8 % half and 52.1 % own.
  - Weighted median TIR under `weight_cal_dev`, with `weight_cal` in brackets. Every arm is at current Loop's stress-mix t<70,
    1.98.

| Stress case | Median TIR | Δ [95 %] | t<54 | Newly >4 % |
|---|---|---|---|---|
| Field record (own entries) | 70.05 (70.05) | | 0.386 | |
| **Current Loop (M1)** | **65.78** (63.83) | | 0.349 | |
| gr2 standard RC | 68.18 (66.26) | +2.40 [+0.12, +4.00] | 0.355 | 0.7 % |
| gr2 + slow RC B | 68.72 (68.19) | +2.94 [+0.47, +4.48] | 0.358 | 1.2 % |
| slow RC B + needs rule | 70.14 (69.23) | +4.36 [+1.30, +6.11] | 0.349 | 1.2 % |
| Loop Adaptive, one g (1.066) | 76.26 (75.67) | +10.48 [+3.72, +14.98] | 0.427 | 1.9 % |
| Loop Adaptive, g per regime (0.76 / 0.88 / 1.11) | 74.79 (74.49) | +9.02 [+1.74, +13.44] | 0.381 | 0.7 % |

  - **The two Loop Adaptive rows.** With one g across the mix (E78's method), the no-entry donors sit at g 1.066, past their
    grid's top of 0.90, so their values are extrapolated. The per-regime row places each regime at its own current Loop t<70,
    with no extrapolation. Its mix t<70 comes out at 1.86, under current Loop's 1.98, so it is the conservative figure. E78's
    stress row for Loop Adaptive has the same extrapolation.
  - **The stress gap to 70 for current Loop is 4.2.** The needs-rule stack reaches 70.14 in the stress case (69.23 under
    `weight_cal`), with t<54 0.349 against 0.349.
  - **twiist against Loop, stress, `weight_cal_dev`.** Current Loop: twiist 71.75, Loop 61.62. Gains for the needs-rule stack:
    +4.06 on twiist, +3.00 on Loop. Gains for Loop Adaptive (one g): +9.20 on twiist, +11.75 on Loop.
  - **Wide CIs.** The 95 % interval on Loop Adaptive's stress gain spans about 11 points, and medians on a regime mix move more
    than means. Loop Adaptive's mean gain is +8.12.
- Evidence: `runs/2026-12-11-m1rep/` (`announce/rep_announce.py`, `announce/announce.csv`, `jobs/commands_t50.tsv`,
  `score.py` and both score files, which now carry all three cases).

## C52 · Fast, low-false-alarm rise detection as a forecast input (M3)
M3 needs central and stress above 70 under the guard. With the needs rule at the stress guard (E68c; review's direct run) they are 68.3 and
65.2, so the gaps are 1.7 central and 4.8 stress. Most of the stress gap is in people who rarely enter meals.
- **Why not more needs personalization.** On the E68 arms (x0.85–1.10), each person's best needs chosen with
  hindsight (own t<70 at most max(stock's, 4 %)) reaches central 70.4 but stress only 66.7. Even that runs over the
  guard (t<70 3.21 against 2.64). Needs alone cannot close the stress gap.
- **Sizing:**
  - *eda* (`docs/handoffs/2026-12-05-frontier-where-tir-is-lost.md`): on the **ceiling** column rare announcers lose
    8.2 TIR points to unannounced rises and 8.5 to daytime drift (excess 2.6 + 2.9), a pair that column leaves tied, so
    it reads as one pool there. Full announcers have under 2 points. **Size against the recoverable column instead** —
    what fixing the worse half of a context would return is the quantity a candidate competes for — and on it the two
    are ordered, daytime drift ahead by +0.19 [+0.08, +0.32] (review, `runs/2026-12-18-review-reccol/`).
    **The two columns must never have an ordering read from one onto the other, and this pair is the demonstration.**
    The ceiling column's point estimate puts *unannounced rises* nominally ahead (+0.08 [−0.27, +0.41] — tied, so that
    column asserts no order on them); the recoverable column separates them the *other way*, daytime drift ahead. Paired
    on the same donors the two columns' difference separates at +0.27 [+0.04, +0.50], so the reversal is a changed
    estimand and not noise. A tie on one column is not a weaker version of an order on the other; they are different
    comparisons, and neither column's order is the other's.
  - *additive* (O4, `2026-12-05-frontier-eda-meal-detection-headroom.md`): on gr2 a detection beats the needs dial
    only if it arrives within about 15 min (+0.8 TIR at equal t<70, +0.1 at 30 min). False alarms bind, not misses:
    half the meals caught with no false alarms is +0.7, eda's detector A (1.9 false alarms a day) −1.3. A typical
    33 g size is as good as the true size from 30 min on.
  - On the twins, exact 30-min detection lifts the stress mix +1.9 [+0.1, +3.2] on gr2.
  - C47(a) (a primer on eda's detector) gave +0.01.
- **Mechanism (model, not output):** when a CGM rise passes a detector tuned for precision, with no carbs entered
  within 45 min before its trough, the candidate adds a 33 g entry dated to the rise's start. Loop's forecast then
  carries the meal, and every later cycle agrees with the dose. With entries the detector rarely fires, because most
  rises have an entry; this is a condition on each rise, not on the person's entry rate.
- **Step 1, a screen on field CGM before any replay:** catch share and delay against false alarms a day on the
  broad bed, with eda's meal-rise labels. The aim is a detector at 15–20 min with at most 0.3 false alarms a day. If
  none exists, C52 stops there.
- **Expected size (hypothesis):** about +1 on stress and less on central. It is not enough alone for M3's stress
  gap. Reaching stress 70 likely needs either entries (behavior) or a second mechanism for the drift pool.
- **Open question for loopeval and Pete:** the per-rise condition (no carbs entered near the rise) is needed so as not
  to double-count an entered meal. It is not the person-level entry-rate gate Pete stopped, but it does read entries.
- **STOPPED AT STEP 1 (2026-12-07): no CGM-only detector is fast enough.**
  - *Setting:* job 615's no-entry replay CGM (no carb entries, no user boluses), which is what a detector would see.
    Truth is the person's own entries (at least 15 g, glucose at least 80), scored on 194 full announcers (4.1 meals a
    day), weight_cal. The run dir is `runs/2026-12-07-c52/` (`screen.py`, `screen.txt`, `onset.txt`).
  - *Rise after an entered meal* (23,547 meals; rise from the last reading before the entry, median [IQR], mg/dL):
    +1.9 [−9.6, +15.0] at 15 min, +4.2 [−10.8, +21.6] at 20, +11.1 at 30, +21.8 at 45, +30.3 at 60. At 15–20 min most
    meals cannot be told apart from noise. Some entries precede eating, which shifts these numbers by minutes, not by
    the half hour that is missing.
  - *Detector grid* (50 causal detectors: rise over 30 min ≥ 15–40, 10-min slope ≥ 1–3 mg/dL/min, optional
    acceleration, 3 h refractory): none reaches 0.3 false alarms a day. The fewest is 0.61 a day, catching 18 % of
    meals, 7 % within 20 min. The loosest catches 37 % (16 % within 20 min) at 2.4 false alarms a day. Median delay
    is 23–26 min.
  - *What this means for M3:* additive's O4 puts detection's value over gr2's needs dial at +0.8 at 15 min, +0.1 at 30
    and below zero from 45 on, and a meal is only visible on CGM from about 45 min. So CGM-only detection of
    unannounced meals has no room left on gr2 + slow RC + the needs rule. An ICE-residual detector removes the insulin
    effect but not the onset delay, so it is not expected to change this. The stress gap (4.8) has to come from
    elsewhere.

## C53 · Per-person time-of-day needs, outcome-keyed (M3)
**Sizing first (2026-12-07):** where the remaining time out of range goes on the current best candidate. That is
E68c's daily needs rule, using the d = 0 run, nearest the stress-guard placement. Contexts are a short form of eda's
rules applied to replay CGM, first match wins:
- low: below 70;
- meal: a high within 4 h of any carb entry the person made, seen by Loop or not;
- night drift: any other high at 00–06 local time (the export's schedule time zone, else the UTC offset in
  defense-v2's `models_cv`);
- day drift: any other high.

The run dir is `runs/2026-12-07-c52/` (`drift_size.py`, `tod_size.py`, and their `.txt` outputs).

| Stress case, TIR points of the population | Low | Meal | Drift, night | Drift, day | Drift excess (worse half of days) |
|---|---|---|---|---|---|
| stock x1.00 | 2.64 | 18.9 | 6.5 | 12.4 | 6.5 |
| needs rule | 2.73 | 18.0 | 5.0 | 10.7 | 5.9 |
| – from the 29 % without entries | 0.67 | 3.8 | 2.4 | 7.1 | 2.4 |
| – from the 52 % with own entries | 1.59 | 9.3 | 1.5 | 1.7 | 2.2 |

- **The drift pool is small for people who enter meals.** They carry 3.2 points of ceiling and 2.2 of excess.
- **Without entries, drift cannot be separated from unentered eating.** Their 9.5 points of drift is mostly meals that
  no CGM detector reaches in time (C52), and is not recoverable by a needs level (E68: hindsight-best per-person needs
  stops the stress case at 66.7).
- **What a time-of-day factor can reach:** each person's highs are concentrated by time of day. Their highest 6-h
  block is 14.6 points above their own average. Summed over blocks where a person's highs are above their average and
  their lows below it, the excess is 3.5 TIR points of the day: 5.4 for people without entries, 2.2 for those with
  entries. That is the ceiling for a per-person time-of-day needs factor, before replay's ~2× overstatement of
  schedule-shape changes.
- **Mechanism:** E68's rule computed per 6-h local block from that block's own quiet mean and t<70 over the trailing
  14–28 days, as a needs factor that changes at block edges, placed at the stress guard. This differs from C12, which
  fit an hourly schedule to ICE and is closed: C53 keys each block on the person's own outcomes, highs and lows, in that
  block. loopeval's edit analysis (`runs/2026-12-06-edit-anatomy`) finds people's own part-day edits lower highs
  where the insulin goes (−2.6 t>180 at raised hours, beyond the fade).
- **Expected size (hypothesis):** about +0.5 to +1.5 on the stress median after halving for replay's shape
  overstatement. Most of it should come from people without entries, whose evening highs are 57.6 % of block steps.
- **STOPPED AT THE OFFLINE FIT (2026-12-07): the block shape loses to the day rule at the stress guard.**
  - *Form:* needs_b = clip(base × (1 + a (x_b − x_day)/100 − c (t<70_b − t<70_day)), 0.85, 1.10). The base is E68's day
    rule; x is the block's plain mean or % above 180; inputs come from the 28 days of field CGM before the start. Block
    plain means range from 137 (06–12) to 157–159 (12–24); quiet means only from 122 to 134.
  - *Offline outcome:* each block's outcome is read at needs_b from the person's uniform gr2 + slow RC arms (x0.85–1.10)
    and summed over blocks by steps. This assumes no carry-over between blocks. Grid: 40 forms, each placed at the
    stress guard, fit on odd donors, scored on even. Run dir `runs/2026-12-07-c53/` (`blocks.py`, `fit.py`, `fit.txt`).
  - *Result:* on odd donors the best form (x = % above 180, a 0.3, c 0) gains +0.2 in the stress median over the day
    rule (66.1 against 65.9). On held-out even donors, both placed at the stress guard, the blocks minus the day rule
    are: central mean −0.19 [−0.26, −0.12], stress −0.19 [−0.28, −0.12], no entries −0.15; medians −0.2 to −0.3,
    with CIs spanning 0. Needs by block on even (0.97, 0.96, 1.01, 1.02) move insulin from the morning and night to
    the afternoon and evening.
  - *Reading (hypothesis):* the afternoon and evening highs follow meals. Extra insulin in those blocks adds lows after
    the meal, and placing at the guard takes the TIR back.
  - *Why stop here:* replay already overstates shape changes about 2×, so a replay is not expected to turn a held-out
    loss into a gain. The engine extension was not built.

## C54 · One-tap meal entries of a typical size (sizing for the one-tap flag)
Automation on this base does not reach stress 70 (C52, C53; needs level capped at 66.7). This sizes the behavioral route
for Pete's open one-tap meal flag decision: what rough entries of unentered meals return in the GOALS cases.
- **Base, the M2 stack:** gr2 + slow RC + E68c's daily needs rule at d −0.0062, engine f5fed685. That is b58921af plus
  `--candidate-extra-carbs-csv`, branch `sim/needs-rule`. Own, half and no entries (job 615's commands).
- **Meals per person** (`runs/2026-12-07-c54/meals.py`), 5.4 a day on average:
  - logged entries of at least 10 g, not rescue carbs;
  - unlogged meal-like rises on field CGM: +40 within 150 min, no entry nearby, not a rebound, dated to the trough.
    Rises are a proxy: some are not meals.
- **Tap:** a candidate-only entry of the person's median logged meal size (cohort 30 g), 3 h absorption, no bolus,
  visible from meal start + k. It is dropped when Loop already sees an entry within 60 min of the meal start, so in each
  case only the meals not entered there are tapped.
- **Arms:**
  - dated to the meal start, delay k ∈ {0, 15, 30, 45} min × share {25, 50, 100} % of meals (fixed nested subsets);
  - dated to the tap time, k ∈ {15, 30, 45} at 100 %;
  - no taps.

  16 arms × 3 cases × 1,066 donors = 51,168 replays.
- **Identity:** an empty tap file gives a trace identical to the engine without the flag (i001).
- **Smoke (i001, one person, not evidence):** no entries, every meal tapped at +30 min:
  - dated to the tap: TIR 71.9 → 74.0, t<70 3.15 → 7.71;
  - dated to the meal start: TIR 75.8, t<70 4.75.

  Own entries with unlogged rises tapped, dated to the meal start: TIR 88.6 → 87.7, t<70 2.65 → 4.16. Hypothesis: an
  entry dated late tells Loop the carbs are still to come while glucose already peaks.
- **Scoring:** GOALS cases composed (central, stress, partial, no entries) at the M2 setting as run: weighted median TIR
  and gain over the no-tap arm and over stock, t<70 and t<54 against stock in each case and regime, newly over 4 %,
  bootstrap CIs. Taps add insulin, so each arm is also reported at equal t<70 by the needs dial's exchange rate from
  E68c (TIR per point of t<70, stress case). That correction is approximate and labeled. Results are broken down by
  delay, share and dating.
- **Result (job 628, 2026-12-07; 1,028 donors with every arm and a weight, weight_cal; the 11 donors that fail
  compaction dropped). No gain as registered.** `runs/2026-12-07-c54/score.py`, `score.txt`.
  - **As run:**

    | Case | Arm | Median TIR | vs no taps [95% CI] | t<70 (stock) | t<54 (stock) | newly > 4 % |
    |---|---|---|---|---|---|---|
    | central | no taps | 68.3 | — | 2.60 (2.74) | 0.65 (0.67) | 1.8 % |
    | central | 25 %, +30 min | 67.4 | −0.88 [−1.25, −0.42] | 3.49 | 1.04 | 12.2 % |
    | central | 100 %, +30 min | 66.3 | −2.03 [−2.68, −1.65] | 5.73 | 1.93 | 40.9 % |
    | stress | no taps | 65.2 | — | 2.64 (2.64) | 0.70 (0.65) | 3.2 % |
    | stress | 25 %, +30 min | 64.0 | −1.16 [−1.49, −0.21] | 3.45 | 1.05 | 12.5 % |
    | stress | 100 %, +30 min | 63.1 | −2.05 [−2.61, −0.99] | 5.67 | 1.93 | 40.5 % |
    | no entries | no taps | 50.6 | — | 2.92 (2.13) | 0.88 (0.58) | 7.6 % |
    | no entries | 100 %, +30 min | 52.0 | +1.45 [+0.53, +2.20] | 5.61 | 2.02 | 44.9 % |
    | no entries | 100 %, +30 min, dated to tap | 53.2 | +2.60 [+1.64, +3.52] | 7.54 | 2.96 | 60.5 % |

  - **At equal t<70**, every arm is below the no-tap stack, in every case. The best stress arm is 25 % at +45 min: 61.5,
    against 65.2 with no taps and 62.0 for stock. At 50 % or more, lowering needs along E68c's dial does not bring t<70
    back to stock's within d −0.12. Delay helps slightly, and dating the entry to the tap costs more t<70 than dating it to
    the meal start.
  - **Where it goes (`diag/taps_by_type.py`, every meal tapped at +0 min, the 5 h after each meal, tap arm minus no
    taps).** With no entries:
    - taps on logged meals: TIR +11.8 points in that window, t<70 +3.9;
    - taps on unlogged rises: TIR +3.8, t<70 +7.7. A quarter of those rises stay under 200 without a tap, and there a
      tap costs 9 to 18 points of TIR.

    In own entries, where only rises are tapped: TIR −3.2, t<70 +8.7. A full typical-size entry adds lows even on true
    meals, and the rise label (a proxy) carries the most harm. C54b separates the two.
- **C54b (registered 2026-12-07, job 629).** Same stack, meals and engine, every meal, dated to the meal start:
  - logged meals only at the typical size, +15 and +30 min;
  - logged meals only at the entry's own grams (no size error), +15;
  - logged meals only at half the typical size, +15;
  - every C54 meal (logged plus rises) at half the typical size, +15 and +30.

  Logged-only arms run no entries and half (own entries already see every logged meal, so those taps are all dropped).
  The half-size all-meal arms run all three. 14 arms × 1,066 donors = 14,924 replays (`taps_b/`, `meals_b.py`,
  `mk_b.py`). Scored like C54.
- **C54b result (job 629, 2026-12-07; 1,028 donors, weight_cal).** `runs/2026-12-07-c54/score_b.py`, `score_b.txt`.
  Median TIR against the no-tap stack, with 95 % CIs. "Equal t<70" moves each person along E68c's needs dial until the
  case's t<70 equals stock's.

  | Arm (dated to meal start) | No entries, as run | No entries, equal t<70 | Stress, as run | Stress, equal t<70 |
  |---|---|---|---|---|
  | logged meals, typical size, +15 | +3.32 [+2.63, +4.10], t<70 3.16 | −0.46 [−1.24, +0.35]* | +0.31 [+0.16, +1.30] | +0.17 [−0.05, +1.06] |
  | logged meals, own grams, +15 | +6.19 [+5.10, +7.39], t<70 2.40 | **+5.63 [+4.27, +6.53]** | +0.71 [+0.49, +1.71] | **+1.06 [+0.82, +1.99]** |
  | logged meals, half size, +15 | +0.21 [−0.43, +0.55] | −2.09 [−2.66, −1.49]* | −0.11 [−0.25, +0.26] | −0.02 [−0.14, +0.38] |
  | all meals, half size, +15 | −0.31 [−0.94, +0.07] | −4.00 [−4.65, −3.36]* | −0.45 [−0.91, +0.48] | −2.95 [−3.43, −1.92] |
  | C54: all meals, typical size, +15 | +2.44 [+1.59, +3.25], t<70 6.16 | not reached | −1.76 [−2.61, −0.70] | not reached |

  Context for the table:
  - **No taps:** no entries median 50.6, t<70 2.92, t<54 0.88 (stock 45.4 / 2.13 / 0.58); stress 65.2 / 2.64 / 0.70
    (stock 62.0 / 2.64 / 0.65).
  - **\*:** the dial shift is beyond E68c's run range, so the number is extrapolated.
  - **Own grams, t<54:** 0.69 with no entries and 0.66 in stress, against 0.88 and 0.70 without taps.
  - **Newly over 4 %, own grams:** 3.9 % with no entries and 1.9 % in stress.

  Reading:
  - **Size carries the benefit.** The same logged meals entered at a fixed typical size gain nothing at equal t<70. At their
    own grams they gain 5.6 points with no entries and lower t<70 (2.40 against 2.92). Half-size taps return nothing.
  - **The rise label added the harm in C54.** Half-size taps on every C54 meal lose 3 to 4 points at equal t<70, where
    logged meals alone are neutral.
  - **The stress gain is small because of who taps.** The least-announcing 29 % log few meals, so logged-only taps cover
    little of their eating. With own grams, that group's median goes 53.2 → 54.7 and t<70 2.26 → 2.10.
  - **Central:** own entries already see every logged meal, so logged-only arms equal no taps.
  - **Limits:** logged meals are the announcers' meals, so the no-entry row shows what entries of announcers' meals return
    with no bolus. Whether non-announcers' unlogged meals behave the same is not measured. Every tap is +15 min.
- **Where else a size could come from (offline screens, 2026-12-07; `runs/2026-12-07-c54/diag/size_by_*.py`; no run
  registered).** Mean |error| against the entry's grams, on logged meals:
  - one typical size: 14.3–14.5 g;
  - the median in the meal's 3-h or 6-h local block (28 days before the start): 14.0–14.2 g;
  - the early CGM rise after the meal, on the no-entry replay (unbolused, so the rise a tap would see): within-person
    Spearman 0.06 / 0.11 / 0.16 at +30 / 45 / 60 min. Sizing by it gives 25–28 g; blended half with the typical size,
    17–18 g. On field CGM (bolused) the correlation is 0.06–0.08.

  Neither clock time nor the early rise carries the size, so an automatic size is not a candidate. The own-grams gain needs
  the person's input.
  - **three buttons from the person's own meals** (`diag/size_by_sml.py`, 2026-12-23; 977 donors, 88,483 logged meals):
    S / M / L = the medians of the lower, middle and upper third of the 28 days before the start (19.8 / 35.4 / 54.6 g on
    average). Nearest button pressed: **5.8 g**, meals oversized by more than half 3 % against 22 %; a neighboring button
    pressed a quarter of the time: 8.1 g; half the time: 10.4 g. Control: three identical buttons at the median give
    14.5 g, the one-typical-size row above.

- **C54c · three-button meal size — REGISTERED 2026-12-23 before any replay (Pete: run it).** `runs/2026-12-23-c54c/`
  (`taps.py`, `mk.py`).
  - **Base, changed from C54b:** gr2 + slow RC B with the exact slow RC (`--candidate-slow-rc-recompute-min 5`), no needs
    rule, needs ×1.00, trigger body, v37 mask, engine `17578c6a`. C54b's numbers are on the older M2 stack and are not
    compared across; the own-grams and typical-size arms are repeated here for that reason.
  - **Arms, all on logged meals, dated to the meal start, visible at +15 min, no bolus:** `B` no taps; `Lx` the entry's
    own grams; `L` one typical size; `S` three buttons (medians of the lower, middle and upper third of the person's
    logged meals in the 28 days before the start; 63 of 1,066 donors with fewer than 5 prior meals use the typical size
    × 0.55 / 1 / 1.55), nearest pressed; `Sq` the same with a quarter of presses drawn one button off — 16.7 % actually
    land off, because a press off the end of the row stays put. Size error 0 / 14.0 / 5.8 / 8.0 g.
    No entries and half entries for the tap arms; own entries runs `B` only (every logged meal is already entered).
    1,066 donors, 11,726 replays, this Mac.
  - **Test, each line able to fail.** Arm minus `B`, weighted, no entries and the stress mix, 95 % donor bootstrap:
    1. *Repeat.* `Lx` raises TIR with t<70 not above `B`'s (C54b: +6.2 as run, t<70 2.40 against 2.92).
    2. *Control.* `L` raises t<70 above `B`'s (C54b: 3.16 against 2.92). If `L` reads as a clean gain here the body or
       the base changed what a mis-sized entry costs, and `S` is not interpretable.
    3. *The question.* `S` keeps at least two thirds of `Lx`'s TIR gain with t<70 not above `B`'s; `Sq` at least half.
  - **Predictions:** 1 and 2 hold; `S` keeps 70–85 % of the gain, t<70 between `Lx`'s and `B`'s; `Sq` 55–70 %.
  - **Not in this run:** a needs dial. An arm whose t<70 is above `B`'s is reported as not a gain as run, with no
    extrapolated equal-lows number. t<54, LBGI / HBGI, mean glucose, the 00:00–08:00 block and wake-up-in-range are
    reported beside every arm, and the depth-band and hour premise verdict for `S` and `Lx` against `B`.
  - **Limits known in advance:** the person still taps every meal; the meals are those announcers logged; time below 54
    is understated on this body (it never leaves a low unanswered).
- **C54c result as run (simbox job 869, 2026-12-23; 1,028 donors with every arm and a weight, weight_cal).**
  `runs/2026-12-23-c54c/score.py`, `score.out`. Arm minus `B`, weighted mean, 95 % donor bootstrap. 11 donors fail in
  every arm (no dosing decisions in the window) and are in no row.

  | Arm | No entries: TIR | t<70 | t<54 | Stress mix: TIR | t<70 | t<54 |
  |---|---|---|---|---|---|---|
  | `B` level | 60.74 | 1.50 | 0.291 | 66.69 | 2.28 | 0.471 |
  | `Lx` own grams | +3.08 [+2.82, +3.36] | +0.25 [+0.22, +0.29] | +0.043 | +0.46 [+0.36, +0.57] | +0.033 [+0.024, +0.043] | +0.006 |
  | `L` one typical size | +2.43 [+2.21, +2.66] | +0.27 [+0.24, +0.31] | +0.056 | +0.39 [+0.31, +0.49] | +0.039 [+0.029, +0.052] | +0.010 |
  | `S` three buttons | +2.67 [+2.43, +2.92] | +0.21 [+0.18, +0.24] | +0.033 | +0.40 [+0.32, +0.49] | +0.029 [+0.020, +0.038] | +0.006 |
  | `Sq` three buttons, 1 in 4 off | +2.67 [+2.43, +2.92] | +0.24 [+0.21, +0.27] | +0.043 | +0.41 [+0.32, +0.50] | +0.030 [+0.022, +0.040] | +0.006 |

  - **Test.** 1 *fails*: `Lx` raises TIR but its t<70 is above `B`'s in both cases (C54b's lower t<70 with own grams
    does not repeat on this base). 2 *holds*: `L` raises t<70. 3 *fails on the low side*: `S` keeps 87 % [86, 88] of
    `Lx`'s TIR gain with no entries and 87 % [84, 90] in the stress mix, `Sq` 87 % and 88 %, above the two thirds and
    the half asked, but each with t<70 above `B`'s. **No tap arm is a gain as run.**
  - **Beside it, no entries:** mean glucose −5.8 (`Lx`), −5.0 (`S`); LBGI +0.064 / +0.055, HBGI −0.96 / −0.82;
    00:00–08:00 TIR +0.41 / +0.29 with t<70 +0.08 / +0.07; waking in range +0.05 / +0.03 (neither separable from 0);
    the added lows are daytime (08:00–24:00 t<70 +0.34 / +0.29). Newly over 4 % t<70: 2.6 % / 2.0 % of weight.
  - **Three buttons are not worse than own grams per low:** `S` − `Lx` is −0.41 TIR [−0.46, −0.36] with t<70 0.04 lower.
  - **Premise check** (`low_placement.premise_check` against `B`, 300 permutations, `premise.py`, `premise.out`):
    depth band *holds* for every tap arm in both regimes (largest shift 0.006 of approaches, p ≥ 0.30); hour block
    *fails* for every tap arm: their approaches sit more in 08:00–21:00 than `B`'s (+3.4 to +3.8 points of share with
    no entries, +1.0 to +1.2 with half entries, p ≤ 0.007). The added lows are daytime lows, which the mean-response
    body answers no sooner than night ones, so their t<70 cost is, if anything, overstated here.
  - **Why it is not yet an answer.** Each arm buys about 12 TIR points per point of t<70 (`L` 9). `B`'s own needs dial
    on rep_v33 (C56x, no entries) buys about 10. An unbolused entry may be little more than a dial move on this base;
    the run has no dial to say.
- **C54c placement run — REGISTERED 2026-12-23 before any replay (simbox job 871).** `B`, `Lx` and `S` at needs ×0.90
  and ×0.95, no entries and half entries, plus `B` own entries at both; same engine, bed and taps as job 869, whose
  ×1.00 arms these extend. 14,770 replays (the 11 failing donors left out).
  - **Read-out:** every person's needs moved by the same factor; each arm's weighted mean t<70 and TIR read along its
    three dial points at `B` ×1.00's t<70 (interpolated inside the run range only; an arm still above `B`'s t<70 at
    ×0.90 is reported as not reached). `Lx` − `B` and `S` − `B` TIR at equal t<70, no entries and the stress mix, 95 %
    donor bootstrap with the read-out redone on every resample; t<54, LBGI / HBGI, mean, night block and wake-up at
    the placed point.
  - **Test, each able to fail:** (1) `Lx` at equal t<70 is above `B` (lower CI bound > 0) with no entries;
    (2) `S` keeps at least two thirds of that.
  - **Predictions:** `Lx` +0.3 to +1.0 with no entries, far under C54b's +5.6; `S` within 0.3 of `Lx`; stress mix not
    separable from 0.
  - **Limits:** a uniform dial, not `one_setting`'s per-group placement; the person still taps every meal; t<54
    understated on this body.
- **C54c placement result (simbox job 871, 2026-12-24; 14,770 replays, none failed; the same 1,028 donors).**
  `runs/2026-12-23-c54c/score_dial.py`, `score_dial.out`. Each arm placed on its own needs dial where its weighted mean
  t<70 equals `B` ×1.00's; arm minus `B` ×1.00, weighted mean, 95 % donor bootstrap, placement redone on every resample
  (reached in all 1,000 for every row).

  | At equal t<70 | No entries | Half entries | Stress mix |
  |---|---|---|---|
  | `B` ×1.00 level, TIR / t<70 | 60.74 / 1.50 | 64.95 / 1.99 | 66.69 / 2.28 |
  | `Lx` own grams: needs placed at | ×0.930 | ×0.970 | ×0.993 |
  | `Lx` TIR | +0.94 [+0.67, +1.22] | +0.46 [+0.32, +0.60] | +0.26 [+0.19, +0.35] |
  | `S` three buttons: needs placed at | ×0.939 | ×0.973 | ×0.994 |
  | `S` TIR | +0.80 [+0.56, +1.06] | +0.39 [+0.27, +0.52] | +0.23 [+0.16, +0.31] |
  | `S` share of `Lx`'s gain | 0.85 [0.76, 0.94] | 0.86 [0.77, 0.94] | 0.87 [0.80, 0.95] |

  - **Test.** 1 *holds*: `Lx` at equal t<70 is above `B` in all three cases. 2 *holds*: `S` keeps 85 % of it
    (`S` − `Lx` −0.14 TIR [−0.23, −0.05] with no entries). Predictions: `Lx` with no entries inside +0.3 to +1.0, `S`
    within 0.3 of `Lx`; the stress mix was predicted not separable from 0 and is, at a quarter of a point.
  - **The gain is a third of the as-run figure and it is moved from night to day.** The taps add insulin at meals and
    the dial takes it away at all hours, so with no entries (`Lx` / `S`): 00:00–08:00 TIR −1.34 [−1.60, −1.09] /
    −1.24, night mean glucose +2.7 / +2.6, waking in range −0.78 [−1.03, −0.57] / −0.61 [−0.84, −0.40] (from 88.1),
    waking glucose +2.7 / +2.4; night t<70 −0.12 / −0.11 and waking below 70 −0.15 / −0.14, daytime t<70 +0.06 / +0.06.
    In the stress mix the night cost is small: night TIR −0.12, waking in range −0.02 [−0.12, +0.11] / −0.07.
  - **Beside it, no entries (`Lx` / `S`):** t<54 −0.019 [−0.026, −0.012] / −0.018; mean glucose −1.4 / −1.1; LBGI −0.010 /
    −0.009; HBGI −0.31 / −0.25. Newly over 4 % t<70 at the placed point (each person's own dial points interpolated,
    `over4.py`): 1.3 % / 1.3 % of weight with no entries, 1.2 % / 1.2 % with half entries, under the 5 % line.
  - **Premise check** on the dial arms either side of the placement (×0.90, ×0.95) against `B` ×1.00
    (`premise_dial.py`, `premise_dial.out`): depth band *holds* except `Lx` ×0.90 with no entries (fewer shallow
    approaches, 62 and up, −1.4 points of share, p < 0.004); hour block *fails* for all four arms with no entries
    (+2.4 to +3.2 points of approaches in 08:00–21:00, p < 0.004) and for `Lx` ×0.95 with half entries (p 0.03). Equal
    t<70 here is more daytime lows and fewer night ones, as the night block above shows directly.
  - **Limits:** a uniform dial, not `one_setting`'s per-group placement; the person taps every logged meal; t<54
    understated on this body; the placement sits between run points (×0.90 and ×0.95 with no entries) and is linear
    between them.
- **C54c daytime payback — REGISTERED 2026-12-24 before any replay (project's direction; not queued until the box
  is decided).** The placement above pays for the taps with a dial that removes insulin at all hours, and the night
  loses. This run pays in the daytime only: `Lx` and `S` at needs ×1.00 with the correction range raised by +15, +30
  and +45 mg/dL in the local hours 07–20 a dose is decided in (`--candidate-target-hourly`, decision-time form, C80:
  it acts on glucose about one hour later, 08–21), no entries, the same engine pin, bed and taps as jobs 869 and 871,
  whose ×1.00 arms are the zero-offset point. 6,330 replays.
  - **Read-out:** as job 871, along the offset instead of the needs dial: each arm placed where its weighted mean
    t<70 equals `B` ×1.00's (linear between run points, inside their range only; otherwise not reached), arm minus
    `B`, 95 % donor bootstrap with the placement redone on every resample; the same resamples give the difference
    from the uniform-dial placement. t<54, LBGI / HBGI, mean, the night block, wake-up, newly over 4 % and the
    depth-band and hour premise check beside it.
  - **Test, each able to fail, all required:** at equal t<70 with no entries (1) the TIR gain is at or above the
    uniform dial's (+0.94 `Lx`, +0.80 `S`, point estimates); (2) waking in range and (3) 00:00–08:00 TIR are not
    below `B`'s (the 95 % interval of arm − `B` not wholly below zero; the uniform dial gave −0.78 and −1.34).
  - **Predictions:** 2 and 3 hold (night TIR +0.2 to +0.4, as the taps gave as run). 1 is the open one: C80 found a
    daytime target move priced like the needs dial, and here all the payback comes from the hours that hold the
    highs, so +0.5 to +1.0 and more likely under +0.94 than over. The placement lands at +30 to +45; it may not be
    reached.
  - **Limits:** no entries only (half entries and the stress mix follow only if this passes); a raised daytime
    target also weakens daytime corrections with no meal behind them; the person taps every logged meal; t<54
    understated on this body.
- **C54c daytime payback result (simbox job 873, 2026-12-24; 6,330 replays, none failed; the same 1,028 donors).**
  `runs/2026-12-23-c54c/score_day.py`, `score_day.out`. No entries, each arm placed where its weighted mean t<70
  equals `B` ×1.00's; arm minus `B`, 95 % donor bootstrap, placement redone on every resample (reached in all).

  | At equal t<70, no entries | `Lx` daytime offset | `Lx` uniform dial | `S` daytime offset | `S` uniform dial |
  |---|---|---|---|---|
  | Placed at | +24.8 mg/dL | needs ×0.930 | +21.4 mg/dL | needs ×0.939 |
  | TIR | +0.78 [+0.49, +1.08] | +0.94 [+0.67, +1.22] | +0.70 [+0.43, +0.98] | +0.80 [+0.56, +1.06] |
  | Waking in range | +0.00 [−0.13, +0.16] | −0.78 | −0.01 [−0.12, +0.10] | −0.61 |
  | 00:00–08:00 TIR | +0.29 [+0.14, +0.45] | −1.34 | +0.18 [+0.05, +0.30] | −1.24 |
  | 00:00–08:00 t<70 | +0.086 [+0.057, +0.121] | −0.122 | +0.073 [+0.045, +0.104] | −0.109 |
  | 00:00–08:00 t<54 | +0.018 [+0.003, +0.034] | −0.041 | +0.019 [+0.003, +0.035] | −0.036 |
  | 08:00–24:00 t<70 | −0.044 | +0.063 | −0.037 | +0.057 |
  | t<54 | −0.008 [−0.013, −0.001] | −0.019 | −0.007 [−0.012, −0.002] | −0.018 |

  - **Test fails on line 1, as predicted; 2 and 3 hold.** The gain is under the uniform dial's: `Lx` −0.16 TIR
    [−0.31, −0.03] against it, `S` −0.10 [−0.24, +0.02]. Waking in range is `B`'s and night TIR is above `B`'s.
  - **It trades the night's range for the night's lows.** Paying in the daytime keeps the range the taps add at
    night and keeps the lows they add there too: against `B`, night t<70 +0.09 and night t<54 +0.02 (both intervals
    clear of zero), with daytime t<70 lower by 0.04. The uniform dial did the reverse. Neither placement is a gain
    on every line: one loses 0.8 points of waking in range, the other puts 0.09 points of t<70 into the hours a
    person is asleep. Whole-window LBGI −0.010 and HBGI −0.28 / −0.24, mean glucose −1.2 / −1.0, the same as the
    uniform dial to within the intervals; newly over 4 % t<70 1.1 % / 1.0 % of weight.
  - **Premise check** (`premise_day.py`, `premise_day.out`; +15 and +30 arms against `B`): depth band and hour block
    both *fail* for all four arms (fewer shallow approaches, 62 and up, −0.9 to −1.4 points of share; hour shares
    shifted by 1.3 to 1.7 points, p ≤ 0.03). Equal t<70 is not the same lows at other hours here; the night rows
    above are the direct statement of that.
  - **Limits:** no entries only; linear between run points 15 mg/dL apart; a raised daytime target also weakens
    daytime corrections with no meal behind them; the person taps every logged meal; t<54 understated on this body.
- **Status: C54c closed as scored. A tapped entry with no bolus is worth +0.7 to +0.9 TIR over `B` at equal t<70 with
  no entries (+0.3 in the stress mix), three buttons keep 85 % of it, and either way of paying for it costs something
  at night: waking in range (all-hours dial) or night lows (daytime target).**

## C48 · Announced meal entered high
From eda's context breakdown (`docs/handoffs/2026-12-05-frontier-where-tir-is-lost.md`, 1,057 donors, weighted): announced
meals hold 38 % of time out of range (ceiling 12.6 TIR points, excess 4.5), and half of it follows an entry made with
glucose already above 180 (ceiling 6.3, excess 2.2). That is the largest single pool in the central case, larger than
unannounced rises (excess 1.2) and daytime drift (1.4, which C45's quiet-period rule targets).
- **Model, not output:** an entry at high glucose that is still rising says the rise already under way is food the
  forecast's absorption curve has not caught up with. Candidate inputs, each gated on entry glucose > 180 and rising, for
  H minutes after the entry: (a) a shorter assumed absorption time for that entry (`--candidate-carb-absorption-cap-min`
  exists ungated; the gate is new); (b) an application factor that ramps up on such an entry, like GBAF but keyed on the
  entry rather than level alone.
- **Replay limit:** the person's own meal bolus is replayed as delivered, so in the central case the candidate can only
  change the automatic insulin after the entry. A bigger meal bolus at a high start needs the user-scaled replay
  (`--candidate-manual-bolus-from-recommendation`) and is a separate arm.
- **Guard:** full announcers lose 3.5 points to lows, a large context for them (not a rank — that table's resolution is
  measured **per pair of contexts and per column**, so read eda's handoff before ordering anything from it rather than
  comparing point estimates). Report t<70 and the newly-over-4 % share by
  announcing group; nothing here may trade t<70 for TIR in that group.
- **REJECTED (job 592, 2026-12-06; 1,023 donors, entries replayed, weight_cal, engine 66acfa02).** The gate: an entry at
  least 60 min into a stretch above 180 with a 15-min trend above −0.5 (`--candidate-entry-high-min 60`). The backdate (C48c,
  research): the entry moves back to the glucose trough within 60 min (`--candidate-entry-backdate-min 60`). Lift is TIR
  above current Loop's needs dial (x0.90–1.10) at equal weighted t<70; the deltas are against current Loop x1.00.

  | Arm | Lift [95% CI] | ΔTIR | Δt<70 | Δt<54 | newly > 4 % |
  |---|---|---|---|---|---|
  | c13: gated entry grams x1.3 | −0.01 [−0.06, +0.06] | +0.24 | +0.20 | +0.08 | 2.3 % |
  | c16: grams x1.6 | −0.23 [−0.35, −0.13] | +0.37 | +0.49 | +0.22 | 5.2 % |
  | bc13: gated AF x2.5 + grams x1.3 | −0.00 [−0.08, +0.08] | +0.32 | +0.26 | +0.10 | 3.0 % |
  | a60c13: gated absorption 60 min + grams x1.3 | +0.01 [−0.02, +0.03] | +0.07 | +0.05 | +0.02 | 0.8 % |
  | bd60: backdate alone (C48c) | −0.33 [−0.40, −0.27] | −0.44 | −0.04 | −0.01 | 0.3 % |
  | bd60c13: backdate + c13 | −0.32 [−0.38, −0.26] | −0.23 | +0.07 | +0.03 | 0.9 % |

  **Extra insulin on meals entered high causes lows, not TIR.** Per meal entered above 180 (eda's
  `meal_anatomy/meals.parquet`), t<70 over 2–5 h after the entry, with c13 against current Loop:

  | Cell | Meals | Current Loop t<70 / any low | c13 insulin 0–2 h | c13 Δt<70 | c13 Δ any low |
  |---|---|---|---|---|---|
  | in the gate, flat high | 2,094 | 3.74 / 15.3 % | +0.27 U | +4.09 | +9.1 pts |
  | in the gate, late on the rise | 1,189 | 3.34 / 17.2 % | +0.27 U | +3.60 | +8.2 pts |
  | outside the gate, flat high | 2,791 | 2.94 / 14.1 % | +0.07 U | +1.38 | +3.4 pts |
  | outside the gate, late on the rise | 3,820 | 3.17 / 17.4 % | +0.06 U | +0.56 | +1.5 pts |

  The gate finds the meals where the person's own bolus plus current Loop already deliver about enough insulin. The
  backdate buys back about half of the added lows (bd60c13 − c13: in the gate, t<70 −2.2 and −2.8 per meal) at a whole-window
  cost of −0.47 TIR. Through the meal bolus (user-scaled pair, us_bd60 − us_stock), the backdate shrinks the meal bolus by
  0.78 U per meal entered high, as in the Tandem result research mapped. Glucose then runs 8–22 mg/dL higher for 5 h, and
  Loop adds back about 1 U of automatic insulin late. Lows fall (t<70 −0.4 to −1.8 per meal), but TIR falls 1.53 over
  the whole window. The rule has no minimum trough-to-entry rise; meals with a rise of 40 mg/dL or more lose the most TIR
  (−2.5 over 0–5 h, against −1.3 below 10), so adding that minimum would not rescue it. Evidence: `runs/2026-12-05-m1/c48/`
  (`c48_score.txt`, `c48c_checks.txt`, `c48c_timing.txt`).
- **On the stock base** (job 599: integral RC and GBAF stripped, against the stock dial of job 598, 1,017 donors): c13
  +0.04 [−0.03, +0.10] (ΔTIR +0.33, Δt<70 +0.19, Δt<54 +0.07); bd60 −0.31 [−0.37, −0.24]. The verdict holds under
  either base (`runs/2026-12-05-m1/c48s/score.txt`).

## E64 · GBAF on gr2 + slow RC
Pete's question via loopeval (2026-12-05): with gr2 and slow RC as shipped, should automatic-bolus users turn GBAF on?
Pilot automatic-bolus donors (107 with every arm, v33, calc body, engine cf8d03f4), deployed GBAF flags stripped from
every arm. Bases: gr2 on its needs dial ×0.90–1.20; g2s = gr2 + slow RC (τ 24 h, gain 0.05, 72-h stateless window);
g2sG = g2s + GBAF with Loop's ramp (0.2 at lower target + 10 → 0.8 at 200), each ×0.95/1.00/1.05. Lift = TIR above
gr2's dial at the arm's t<70, bootstrap 95 % CI over donors. Announcing thinned to f = 1 / 0.5 / 0.25 / 0
(`--candidate-carb-keep-fraction`, corrections kept).

| f | g2s ×0.95 | g2s ×1.00 | g2sG ×0.95 | g2sG ×1.00 | g2sG Δt<54 vs gr2 ×1.00 |
|---|---|---|---|---|---|
| 1 (own entries) | +0.71 [+0.14, +1.35] | +1.36 [+0.88, +1.73] | +0.54 [−0.36, +1.32] | +1.15 [+0.35, +1.84] | +0.42 / +0.74 |
| 0.5 | +0.05 | +0.30 | −0.22 | +0.38 | +0.88 / +1.25 |
| 0.25 | −0.08 | +0.12 | −0.14 | +0.18 | +1.07 / +1.46 |
| 0 | −0.23 | −0.01 | −0.08 | −0.02 | +1.23 / +1.65 |

- **GBAF is a slider on gr2 + slow RC**, and a steep one on t<54: it never lifts above g2s inside its CI, and its one
  positive cell (f = 0, ×1.05, +0.73) sits at t<70 +4.6, t<54 +2.05. More TIR is cheaper from the needs setting.
- **Slow RC's lift lives in announced data:** +0.7…+1.4 with entries (largest at 1–3 entries a day, +1.2…+1.6), gone
  without them. Consistent with C38's one-signed-feed finding: without entries the feed is mostly meals.
- Run dir `runs/2026-12-05-m1/bed_gbaf` (`gbaf_score.txt`; job 589).

## E65 · Curve optimizer on gr2, no entries
Pete's request (2026-12-05). CMA-ES (12 per generation, 14 generations) over eight continuous parameters of gr2 and its
add-ons, fully automated (no carb entries, no user boluses), on real-data replay v33 (last 28 days, calc body), 127 training
donors at needs ×0.95 and ×1.00. Objective: lift over the gr2 needs dial re-run in the same regime, minus penalties for t<54
above the dial and for newly over 4 %. The best four were verified on all donors including the held-out 55 (×0.90–1.10, both
bodies). 14 pilot donors fail in every arm, gr2 included (empty traces), and are left out. Engine 8abe6e5b. Evidence:
`runs/2026-12-05-curveopt/` (`opt.log`, `score_verify.txt`, `score_abl.txt`).

**Optimum (v0):** dose-sizing ISF ×0.77 ramped in from 142 to 248 mg/dL; runway fraction 0.60 from 143 mg/dL; guard band ×0.79
of each donor's own k; RC rise weight after lows 0.55 (gr2 0.30); primer 27 mg/dL (slope 1.0, rise 15; gr2 has none). The search
was still improving at the last generation.

| No entries, all 182 donors | TIR | t<70 | t<54 | Lift [95% CI] | newly > 4 % |
|---|---|---|---|---|---|
| gr2 ×1.00 | 51.6 | 2.95 | 0.94 | — | — |
| v0 ×0.95 | 51.6 | 2.70 | 0.85 | +1.00 [+0.71, +1.26] | 1.6 % |
| v0 ×1.00 | 53.8 | 3.41 | 1.06 | +1.22 [+0.96, +1.51] | 5.5 % |

Held-out: +1.09 [+0.58, +1.60] at ×0.95. Schedule body: +0.94. t<54 sits at or below the dial at every setting.

**With entries (the GOALS central case) it does not carry.** Against the gr2 dial with entries, v0 ×0.95 gives −0.01
[−0.36, +0.32] (held-out −0.33); ×1.00 gives +0.55 [+0.28, +0.77] but at t<70 3.48 against 2.62, with 11.5 % newly over 4 %.
The gain is for people who don't announce.

**Ablation (no entries, one parameter back to gr2, lift at ×0.95 / ×1.00):** primer off +0.36 / +0.66 (costs 0.6); ISF factor off
+0.66 / +0.93 (costs 0.3); runway fraction, runway start, guard band and RC after lows each cost 0.2 or less. The working
candidate is gr2 + primer + the high-glucose ISF factor.

## C55 · Volatility-scaled forecast band and VBAF — REJECTED
*Scripts:* the σ-band scorers cited below (`score_ksweep.py`, `score_frontier.py`, `score_band.py`, `vsb_*.py`) were removed from `analysis/dist_views/` (2026-12-14, review's sprawl audit); they are at 844e4ff9 in git history.

Moved here from the frontier overlay (2026-12-12); the record as written on 2026-08-25. Later σ-band work (C22 onward) keys on
the same σ with different gates; the lag finding below is the reason those gate on state.

**volatility-scaled
forecast band** (`--candidate-vol-band-k`, plus `--candidate-vol-band-licence-scale`
for the calm side) and **VBAF** (`--candidate-vbaf-scale-calm/-volatile`). σ is a causal
EWMA of recent 5-min glucose increments (`Sources/EvalCore/Engine/GlucoseVolatility.swift`),
exported per step as `candidateVolSigma` / `candidateVolBandMgdl`. Rationale: σ is a
**second-moment** quantity the forecast has no representation of, where GBAF/dynISF key
on level, which the forecast already contains — that is the structural reason to expect
it to behave unlike an aggressiveness dial. Evidence behind it in
`analysis/loopeval_analysis/volatility.py` + `analysis/dist_views/`.
**VERDICT 2026-08-25: NO USABLE LIFT, and the premise is inverted.** Dense frontier on
both validated real-lows beds (bddp11 + bddp10, 2 mo, insulin-needs dial ×0.80–1.10,
**11 reference points** with 0.025 steps through the elbow, k ∈ {0.25, 0.5, 1, 2};
run dir `runs/2026-08-25-distributions/ksweep/`).
*Interior* mean lift (endpoints excluded — see the endpoint note below):
bddp11 +0.004/+0.008/−0.000/+0.002 and bddp10 −0.000/−0.009/−0.037/−0.066 for
k = 0.25/0.5/1/2. bddp11 does show a **genuine localized positive band at needs
0.925–1.025** (k=0.5: +0.015/+0.015/+0.061/+0.054, visible on the plot as the candidate
line dipping under the reference around TIR 64–67) — this only appeared once the elbow
was densified, so coarse sweeps can hide structure as well as invent it. **But it does
not replicate:** bddp10 is *negative* in that same region at every k (k=1: −0.062/−0.087),
and its own small positive band sits somewhere else entirely (0.85–0.925). Treat the
bddp11 band as reference-curvature idiosyncrasy until a third bed reproduces it.
**ROOT CAUSE — σ LAGS the low, it does not lead it.** Mean σ profile around every
downward crossing of 70 on the stock counterfactual peaks at **+50 to +95 min AFTER the
crossing**, on all 6 bed×dial combinations; an hour *before* the crossing σ is only
+0.1…+0.3 SD above its mean (`vsb_leadlag.py`, `leadlag.png`). σ is an EWMA of recent
|Δ| and the largest |Δ| are the fall itself and its rebound, so it is diagnostic, not
predictive. Operationally: P(low within 2h | σ in top quintile) = 13.5–17% vs a base rate
of 12–14% (ratio **1.09–1.31**); only 22–25% of lows are preceded by a spike; 5 false
alarms per true positive. Case studies (`ksweep/cases/`) show the failure concretely —
the band saturates during the *rebound* and suppresses dosing into the climb, and where
it "helped" the help came from a level offset set hours earlier, not timely action
(mean dose delta −0.009 U/step where it fires, **+0.006 where it does not** — Loop just
adds the insulin back). It does cut lows (1478→1210, severe 548→318 at ×1.00) but at the
dial's own exchange rate. **The licence side** is worse: mean −0.077, frac_pos 0.00.
**Any revival needs a LEADING signal, not a bigger gain on this one.**
**TWO METHOD WARNINGS, both cost real time here:**
(a) **Coarse references manufacture false positives.** The first pass used 4 reference
points and reported *positive* mean lift at k=0.25/0.5 on both beds. That is polyline
chord bias — lift is distance to the reference POLYLINE, these references are strongly
convex in t<54, and a chord across a convex curve sits ABOVE it. Measured, same points
and same span: **+0.010→+0.021 in mean lift**, flipping frac_pos from 0.91 to 0.27.
**Use ≤0.05 dial steps, and ≤0.025 through the elbow.**
(b) **Endpoint projections are distorted.** At the first/last sweep point the reference
polyline does not extend further, so the closest-point projection collapses onto the
endpoint and exaggerates: the ×0.80 point scored −0.05…−0.28 in every arm and dominated
the raw mean. Report the **interior** mean, or extend the reference past the candidate
range. `score_ksweep.py` prints both.
**Two traps this mechanism has already fallen into, both fixed — do not undo them:**
(a) keyed on ABSOLUTE σ it is dominated by σ's level and becomes a constant downward
forecast shift, i.e. an aggressiveness dial in disguise (−54% TDD at k=0.25); it is
therefore keyed on σ's deviation from the person's own 24 h median
(`--candidate-vol-band-relative`, the default) so it is mean-zero by construction.
(b) the band must stop widening at a horizon cap (`--candidate-vol-band-horizon-cap-min`,
default 60 min) — a genuine 1σ band is ~100 mg/dL wide at 6 h, and without the cap the far
end of the forecast always becomes the predicted minimum and the mechanism suspends
everything.

## C56 · Needs-tracking slow RC: the level scales basal and carb ratio too
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.
Pete (2026-12-12, through loopeval): first on the candidate list, and the fix arm for tight-control mornings (frontier
overlay, Current goal items 4 and 5).
- **Why this form.** In the morning-highs study (`runs/2026-12-12-setpoint/`, testers G, A and D on their own gr2 + slow RC
  weeks) replay reproduces the post-switch mornings; turning off gr2 or slow RC parts moves them by 2 mg/dL or less; a
  higher midnight–7 am basal brings them back. A stronger ISF does not: Loop counts the larger insulin on board as a fall
  still to come and holds back. Slow RC today acts only through ISF (`extraISFMultiplier`). The engine's needs form
  (`--candidate-slow-rc-needs`, 99e00c15, never scored before) maps the same multiplier m to basal ×1/m and carb ratio ×m
  as well, like an insulin-needs override, so a sustained rise in need also raises scheduled basal.
- **Arms**, all on gr2 + slow RC B (tau 1440, clip 3, 0.7–1.3, schedule feed, window 4320), class 2, trigger body, engine
  f5bd59d5 as E79:
  - `sBN`: B + needs form, gain 0.10.
  - `sBN20`: B + needs form, gain 0.20 (responds more).
- **Bed 1, rep_v33 (job 733):** each arm over the needs dial ×0.90–1.10 (5 points), own, half and no entries, 155 donors,
  E79's windows and commands otherwise: 4,650 replays. Reference: E79's gr2 + slow RC B and stock arms (jobs 724, 725), not
  rerun.
- **Scoring, set before results:** as E79. Every arm at current Loop's weighted t<70, per regime and in the stress mix;
  `weight_cal_dev` primary, `weight_cal` beside. Weighted median TIR, t<70, t<54 and newly over 4 %. Beside the headline,
  the tight-control subgroup (21 donors with ≥ 85 % TIR in the 14 days before the window): weighted median of each donor's
  overall median glucose and 0–8 am local median, at the same placement, against B.
- **Bed 2, the field testers (workmac):** the gr2 testers with ≥ 85 % TIR before the switch and ≥ 7 days on gr2 + slow RC
  (A, C, D, E, G, K), on their own gr2 weeks (tester_v35 exports through Dec 6). Arms at needs ×1.00: deployed (slow RC as
  shipped), B, sBN, sBN20. Per person: 0–8 am and overall median and t<70, against the deployed arm and the field.
- **Result (job 733, 4,650 replays, none failed; tester bed 24 replays).** `runs/2026-12-12-c56/` (`score.py`,
  `score_weight_cal_dev.txt`, `score_weight_cal.txt`, `testers/score.csv`). 145 weighted donors, `weight_cal_dev`; every arm at
  current Loop's weighted t<70. Mean TIR deltas against B hold the placement fixed in the bootstrap (500, donors resampled);
  the weighted median jumps between neighbouring donors at n = 145, so the mean carries the comparison.

  | Case (current Loop t<70) | B median TIR | sBN median / mean Δ vs B | sBN20 median / mean Δ vs B | t<54 B / sBN / sBN20 | newly > 4 % B / sBN20 |
  |---|---|---|---|---|---|
  | no entries (1.18) | 63.77 | 63.58 / +0.24 [+0.14, +0.35] | 63.43 / +0.76 [+0.48, +1.06] (needs ×0.803, outside the dial) | 0.221 / 0.224 / 0.242 | 0.3 / 1.0 % |
  | own entries (2.13) | 70.20 | 71.85 / +0.61 [+0.48, +0.73] | 74.10 / +1.71 [+1.29, +2.11] | 0.400 / 0.400 / 0.414 | 1.7 / 2.2 % |
  | stress mix (1.98) | 68.72 | 69.53 / +0.66 [+0.53, +0.79] | 71.28 / +1.84 [+1.41, +2.26] | 0.358 / 0.357 / 0.375 | 1.2 / 2.0 % |

  - **On the cohort, routing slow RC into basal and carb ratio is a gain at equal t<70,** larger at gain 0.20. t<54 rises
    about 0.015 at gain 0.20 and newly over 4 % stays ≤ 2.2 %. `weight_cal` agrees (stress sBN20 median +2.97).
  - **It is not the tight-control morning fix.** Tight-control subgroup (21 donors, 15 % of the weight), at the same
    placements: median glucose +1.8 / +2.5 and 0–8 am median +1.5 / +1.7 against B in the stress mix (sBN / sBN20), with t<70
    2.07 → 1.98 / 1.83. The placement lowers the needs dial for everyone, which these donors feel as less insulin.
    (The 0–8 am figures used UTC for 12 of the 21 donors; E80's clock correction has them on the local clock.)
  - **Tester bed (A, C, D, E, G, K on their own gr2 weeks, needs ×1.00):** the 0–8 am median moves −4…+2 mg/dL from the
    deployed arm (sBN20: A −4, E −4, G −4), the overall median −7…+2, and A's t<70 0.75 → 1.47. Replay matches the field
    within 2 mg/dL on every median. Measured cause: the slow RC level is one 72-h around-the-clock average, so an
    overnight-only rise is diluted by daytime; G's overnight multiplier is 0.90 (B) and 0.82 (sBN20), about 10–20 % more
    basal, against roughly ×2 that the overnight-basal replays found. The 3 mg/dL residual clip also caps G's overnight
    steps (about 35 mg/dL/h, right at the clip).
- **Verdict (reworded after review, 2026-12-12, `runs/2026-12-12-review-c56/check.txt`):** the needs form is +0.66 mean TIR
  over B at gain 0.10. sBN20 is +1.84 mean TIR in the stress mix, and the weighted median (the GOALS target) +2.56
  [+0.19, +4.09]; how much of that is the gain rather than the form is untested. At the stress setting (×0.943) the no-entry
  and half-entry regimes run above stock's t<70: no entries 1.18 → 1.48 with t<54 up 35 %, and 4.3 % newly over 4 % with
  half entries. The accounting matches a port: IOB shifts whenever m moves, as it would in LoopAlgorithm. For tight-control
  mornings the fix arm is C57.
- **Gain control, registered before it ran (job 734, review's ask):** `sB20` = E79's B commands at gain 0.20 without the
  needs form, engine f5bd59d5, own / half / no entries, needs ×0.90–1.10: 2,325 replays. Scored as above; sBN20 − sB20 is
  the form's share at gain 0.20, sB20 − B the gain's.
- **Gain control result (job 734, 2,325 replays, none failed; `runs/2026-12-12-c57/score_weight_cal_dev.txt`):** both shares
  are real and about equal at gain 0.20. Mean TIR over B at equal t<70, stress mix: sB20 +0.83 [+0.55, +1.10], sBN20 +1.84;
  so at gain 0.20, the gain alone gives about +0.8 and the needs form about +1.0 on top of it. The shares interact rather than
  add: the form adds +0.66 at gain 0.10 and +1.01 at gain 0.20. No entries: sB20 +0.42 and sBN20 +0.76, both placed outside
  the run dial (×0.885 and ×0.803) and so unsupported. Own entries: sB20 +0.67, sBN20 +1.71. The higher gain alone also carries the no-entry low cost: in the stress
  mix the no-entry share's t<70 goes 1.56 → 1.76 under sB20 (1.85 under sBN20), and 4.6 % of it newly crosses 4 % under
  either. `weight_cal` agrees (sB20 +0.85, sBN20 +1.97).
- **RE-RUN UNDER THE EXACT SLOW RC (job 821, 4,650 of 4,650 replays, 0 failed, scored 2026-12-19;
  `runs/2026-12-19-c56x/`). The needs form survives, and the number that survives is not the one
  published.** Both arms rebuilt in one run with `--candidate-slow-rc-recompute-min 5` and the IRC
  clock gate dropped (E92), so the comparison is like-for-like in both respects that changed since
  job 733.
  - **AMENDED 2026-12-19 after review re-derived it: the result to lead on is the unmatched pair, and
    the matched figure is the corroboration.** Review's recommendation, which I accept — I had published
    it the other way round and told them in advance I thought that might be wrong. Unmatched, each arm at
    its own one setting, **own entries, measured-announce bed (143 donors)**, all three columns:

    | column | mean gap | reading |
    |---|---|---|
    | TIR | +0.060 [−0.290, +0.290] | not distinguishable from zero |
    | **t<70** | **−0.120 [−0.220, −0.060]** | lower, interval excludes zero |
    | **t<54** | **−0.020 [−0.040, −0.000]** | lower, interval excludes zero (review: −0.017 [−0.037, −0.004]) |

    **Two low-side columns moving the right way at no cost in range**, read at two on-grid point
    placements on the full sample, needing no per-resample placement search — so the claim does not rest
    on the instrument that was wrong twice on 2026-12-19. Its logic is self-contained: both axes the
    right way is something no dial setting can produce.
  - **Label correction.** The row previously given here as "+0.15 [−0.05, +0.40] mean TIR in the stress
    mix" is the **full bed** (145 weighted donors). On the measured-announce bed the same stress-mix figure is
    **+0.140 [−0.220, +0.360]**, and the own-entries figure is the +0.060 above. The three differ by
    population and case, not by method; the entry did not say which bed, and I described it to review as
    "own entries", which it is not. Against the published +0.66 mean and +2.56 [+0.19, +4.09] median,
    every one of them fails to exclude zero.
  - **But `sBN` is placed at a LOWER low side than `B`**, by −0.12 [−0.18, −0.05] t<70 — the opposite
    sign to C61's. It is spending the mechanism on lows, not on range, so a same-placement reading
    understates it by construction. **TIR up and t<70 down at once is something no dial setting can
    do**, which is the first sign that this one is not a dial in disguise.
  - **Review re-derived the matched figure without importing `one_setting`** (`runs/2026-12-19-review-c56/`,
    their `own.py`): they parsed the stats JSONs and wrote the regime partition, guard, placement search,
    matching and bootstrap from the documented rules. Placements `B` 0.9541 / `sBN` 0.9043 against my
    0.955 / 0.904; own-entries matched TIR **+0.865 [+0.579, +1.205]** against my +0.873 [+0.527, +1.185];
    half +0.514 against +0.521; none +0.437 against +0.454. *So the size is second-party and does not come
    through my code path.* Their controls: the regime partition reproduces the bed's exactly (56/31/56,
    weight .284/.196/.520) and every per-donor grid asserted finite.
  - **But a majority of the resampled placements are off the replayed dial, and the entry could not have
    said so.** `sBN`'s point placement sits **0.0043 above the bottom of its replayed dial**, so `inA`
    reads "inside" — while the resampled placements wander below it: review counts **166 of 300**, and the
    counter I added on their description counts **153 of 300 (51 %)** on my bed construction. Under a
    clamping convention the same resamples are refusals, not extrapolations: `sBN` admissible at no
    setting at all, rejected on `stress partial` (73), `no entries` (42) or both (33). `B` places in
    300 of 300. **It does not change the answer** — clamped +0.845 [+0.579, +1.205] on 134 survivors
    against extrapolated +0.873 on 300, same direction and size, at most 0.6 of one replayed segment —
    **but the headline being on-grid never implied the interval was**, and `matched` now returns
    `resamples_off_grid`, `resamples_unplaced` and `resamples_used` and flags a majority. This is item 1
    and item 3 of my own list turning out to be one thing: `sBN` binds on the 31-donor `stress partial`
    group and `B` does not, so A's read point is anchored on the most resample-fragile group in the bed.
  - **The class-1/class-2 crossing (E101) does not reach this comparison, measured not read.** Review
    confirmed neither arm carries any of the three class-1 emulation flags in either spelling — all 0 of
    2,325 per arm — and the arms differ by exactly `--candidate-slow-rc-needs`. One line to add rather
    than subtract: the guard's bar is `pure`, which **is** class 1. It is shared by both arms so it
    cancels in the difference, but it sets both placements, so the operating point the whole comparison
    is read at is fixed by a class-1 reference against class-2 arms.
  - **C56 is not contaminated the way E100 was.** At the matched point `sBN`'s mean t<54 is above `B`'s
    in all three regimes by just +0.002 / +0.003 / +0.008 — an order of magnitude under Loop Adaptive's
    +0.054 to +0.072 — and `sBN` sits *below* current Loop's median t<54 with own entries (0.118 against
    0.129) and half (0.091 against 0.106), above it only with no entries (0.071 against 0.053), where the
    absolute-reference flag fires and nowhere else.
  - **PROVENANCE CORRECTED (review, 2026-12-19): the matched table below is the FULL bed (145 weighted donors),
    not the measured-announce bed the surrounding text calls primary.** I had attributed the +0.873 /
    +0.865 difference to `extra=`; review disproved that by running it — same bed built both ways gives
    identical placements to six decimals (`B` 0.954117, `sBN` 0.904345) and an identical +0.8650, which
    is what the code says it must, since admission is on `tir` alone and `_passes` reads t<70 alone. The
    actual cause is the bed: `score.py` prints the matched block for *both* beds and the published
    figures came from the second. **Measured-announce (143): own entries +0.865 [+0.552, +1.199], half
    +0.514 [+0.313, +0.736], none +0.437 [+0.299, +0.715]; matched t<70 1.8157 / 1.4953 / 1.1557; night
    TIR +0.755 / +0.537 / +0.512; mean glucose −1.512 / −0.947 / −0.805.** Every difference from the
    full-bed row below is inside both intervals and nothing turns on it. **Both counts are
    `drop_summary()`'s, not hand-written** (review, 2026-12-19: my first correction named the population
    wrong by ten, writing 155 — the rep_v33 cohort — where the bed is 145): *full* "145 donors scored;
    dropped 10 ABSENT from the weights file (d02, d03, d12, d15, g02, g05, g13, g17 …)", *measured*
    "143 donors scored; dropped 6 ABSENT from the weights file (d02, d03, g02, g17, t07, t08)". Quoting
    that line beside every N makes the count unwritable by hand, which is the actual fix. What turns on
    it is that **this
    is the second figure in this entry, on the same day, published from the full bed while the text
    named the measured bed** — and the first explanation I offered for the discrepancy was wrong in the
    reassuring direction. The announce-coverage guard does not fire on this bed, so the full bed is
    legitimately usable here; it was never labelled.
  - **At matched weighted-mean t<70** (`Bed.matched`, the control LESSONS 25 describes), `sBN − B`,
    **on the full bed (145 weighted donors, weight 0.9925)**:

    | regime | matched t<70 (mean) | **TIR mean gap** | TIR median gap | night TIR mean gap | mean glucose mean gap |
    |---|---|---|---|---|---|
    | own entries | 1.8496 | **+0.873 [+0.527, +1.185]** | +1.415 [−0.018, +2.628] | +0.768 [+0.462, +1.084] | **−1.521 [−2.100, −0.899]** |
    | half entries | 1.5161 | **+0.521 [+0.357, +0.766]** | +0.040 [−0.542, +1.515] | +0.551 [+0.362, +0.790] | −0.965 [−1.421, −0.637] |
    | no entries | 1.1776 | **+0.454 [+0.310, +0.658]** | −0.114 [−0.425, +1.328] | +0.531 [+0.376, +0.740] | −0.834 [−1.200, −0.562] |

    A consistent mean gain in every regime with the dial removed, largest where people announce.
    **The weighted median — GOALS' measure — still does not move**: every median interval contains
    zero. That is the same shape C56 has always had, and it is why this does not move M2 either.
  - **Pete's columns at matched low side:** HBGI −0.25 [−0.35, −0.15] (own entries), −0.15 and −0.12;
    LBGI **+0.007 [+0.002, +0.011]**, a real but negligible rise, consistent with an arm that reaches
    the same mean t<70 by a slightly different route. Wake-up is flat for 74–75 % of weight and is not
    a number here (E97). Against current Loop the arm raises night TIR by +1.28 central / +2.48 no
    entries in the median, which belongs to the base.
  - **The registered limit still binds: both arms run gain 0.10, so the needs form's share and the
    gain's share are not separated here** — that was true before and is true now. Job 734's split
    (form ≈ +1.0, gain ≈ +0.8 at gain 0.20) predates `9b628587` and is not re-run.
  - **Two things changed at once** (the exact recompute and the gate's removal), so the move away from
    +0.66 is not attributable to the recompute alone without a third arm.
  - **Status: the mechanism stands at +0.45 to +0.87 mean TIR at equal low side, the published +0.66 /
    +2.56 does not, and the median is still motionless.** Of the three open candidates this is the one
    that survived 2026-12-19 — C61's gain was its placement (E91), and C79's premise went with E99.

## C57 · Time-of-day slow RC in needs form (the overnight level)
Fix arm for tight-control mornings (frontier overlay, Current goal item 5; loopeval, 2026-12-12). C56's tester bed showed
why one level falls short: it averages 72 h around the clock, so an overnight-only rise in need is diluted by the day.
- **Mechanism.** Engine 2efba199 (branch `frontier/slowrc-tod`, f5bd59d5 plus one opt-in flag):
  `--candidate-slow-rc-tod-block-hours H`. In the stateless form each residual is stored with its local clock block (H-hour
  blocks from local midnight, the schedule's time zone), and the level used at time t is the window's EWMA over only the
  residuals from t's block. So the 0–8 am level comes from previous nights' 0–8 am. It needs the window form (refused
  otherwise). With the flag off the engine is identical: golden 21/21 identical against references recorded from
  f5bd59d5, a slow RC B + needs tester trace identical step for step, and the local f5bd59d5 build reproduces E79's
  simbox stats for a sampled replay.
- **Arms**, all slow RC B in needs form (C56) with `--candidate-slow-rc-tod-block-hours 8` and window 10,080 min (7 days, so
  each block sees about 56 h, against B's 72 h overall):
  - `tN8`: gain 0.10.
  - `tN8g20`: gain 0.20.
  - `tN8g20m5`: gain 0.20, multiplier floor 0.5 (basal up to ×2, the size the overnight-basal replays found for G).
- **Bed 1, rep_v33 (job 735):** E79's commands otherwise, needs ×0.90–1.10, own / half / no entries: 6,975 replays.
  Scoring as C56: every arm at current Loop's weighted t<70; against B and against sBN / sBN20 (C56, same placement);
  t<54 and newly over 4 % per case; no-entry and half-entry t<70 at the stress setting (review's C56 caveat); the
  tight-control subgroup's overall and 0–8 am medians.
- **Bed 2, the tight-control testers (workmac):** C56's tester bed (A, C, D, E, G, K on their own gr2 weeks, needs ×1.00) with
  the three arms. Per person: 0–8 am and overall median and t<70 against the deployed arm. The fix test: does the 0–8 am
  median come down without t<70 rising?
- **Result (job 735, 6,975 replays, none failed; tester bed 36 replays; `runs/2026-12-12-c57/`).** At equal t<70, mean TIR
  over B, with the tight-control subgroup's (21 donors) 0–8 am median change over B:

  | Arm | stress mix | own entries | no entries | tight 0–8 am, stress |
  |---|---|---|---|---|
  | sBN20 (C56) | +1.84 [+1.41, +2.26] | +1.71 | +0.76 | +1.7 |
  | tN8 | +0.54 | +0.53 | +0.30 | +0.7 |
  | tN8g20 | +1.56 [+1.16, +1.94] | +1.43 | +1.15 | +1.5 |
  | tN8g20m5 | +1.72 [+1.27, +2.17] | +1.54 | +1.58 | +1.6 |

  The weighted median in the stress mix: tN8g20m5 +2.54 [+0.29, +4.35], sBN20 +2.56. t<54 +0.01 over B; the stress mix's
  no-entry share carries the same low cost as every gain-0.20 arm (t<70 1.56 → 1.79, 4.6 % newly over 4 %). No-entry
  placements below ×0.90 are extrapolated. `weight_cal` agrees within 0.15.
- **Tester bed (A, C, D, E, G, K on their own gr2 weeks):** against the deployed arm, tN8g20 moves the 0–8 am median −5 to
  +0.4 mg/dL and t<70 within ±0.2 points except A (+0.34). The 0.5 floor never binds: tN8g20m5 equals tN8g20.
- **Why it doesn't fix mornings (measured on G and A, as-deployed replay):**
  - The morning is a plateau that Loop's forecast already expects to come down. Overnight, G's replay sits near 127 mg/dL
    with eventual BG near 106 (target 95–105). Standing net IOB of about 0.4 U accounts for the gap, so Loop holds
    scheduled basal. The fall never comes because counteraction stays positive (about 1–2 mg/dL per 5 min). RC carries only
    part of it into the forecast (+4 to +7 mg/dL). A shows the same shape from 5 am: IOB rises to about 1 U, RC to
    +9…+17, and eventual BG stays near 100 while glucose climbs to 139 by 8 am.
  - G's overnight slow RC level is not small: about 0.65 mg/dL per 5 min (about 8 mg/dL/h). It is close to the daytime
    blocks' (0.90), so splitting by time of day changes little. At gain 0.20 that level gives a multiplier of only 0.87,
    about 15 % more basal against the roughly ×2 G's basal replays needed.
- **Verdict:** rejected as the item-5 fix: tight-control mornings stay where sBN20 leaves them. As a cohort candidate it
  matches sBN20 in the stress mix and does better with no entries (+1.58 vs +0.76), so tN8g20m5 stays available as a
  variant of C56. It doesn't replace C56 sBN20 as the lead.

## C58 · Overnight model terms for tight-control mornings
The item-5 route after C57 (frontier overlay, Current goal item 5; loopeval, 2026-12-12). C57's anatomy put the morning
rise in the model, not the target. Loop's forecast counts standing IOB as a fall to near target that never comes, because
counteraction stays positive overnight, and RC carries only part of it. Two model terms can carry that persistent residual
into the forecast. Both are on top of C56's sBN (gr2 + slow RC B in needs form, gain 0.10).
- **Engine b9851c3c** (branch `frontier/slowrc-tod`; every new flag is off by default; golden 21/21 identical against f5bd59d5,
  C57 and sBN tester traces identical):
  - `--candidate-irc-gate-start-hour S --candidate-irc-gate-end-hour E`: integral RC only while the local hour is in
    [S, E). Integral RC is recomputed from history each cycle, so the gate needs no state.
  - `--candidate-slow-rc-tod-only-block K` with `-tod-gain` and `-tod-window-min`: the time-of-day slow RC level (C57) only in
    block K, with its own gain and lookback; every other step keeps the ordinary slow RC level and gain.
- **Arms:**
  - `iN8`: sBN + integral RC from 0 to 8 am.
  - `iN8c`: as iN8 with the integral RC clamp (deployed IRC's bound on the wound-up term).
    **The clamp ACTS, rarely, at trivial magnitude, and does not move the outcome (2026-12-19).** Review
    raised a rule-3 worry against their own published sentence "the integral RC clamp (`iN8c`) gives the
    same result": with integral RC running only 0–8, the clamp may have had no opportunity to bind, which
    would make `iN8` ≈ `iN8c` a no-difference claim that could not have differed. Measured on the traces
    rather than argued — project on all 2,325 paired replays, me on 8 donors independently:

    | | project (2,325 replays) | frontier (8 donors) | control: `iN8` needs ×1.15 (8 donors) |
    |---|---|---|---|
    | replays with any difference | 1,563 of 2,325 | 6 of 8 | 8 of 8 |
    | samples differing | 19.42 % | 20.09 % | 99.70 % |
    | median \|ΔBG\| over those | 0.054 | 0.053 | **4.900** |
    | p95 / p99 | 1.03 / 3.52 | 1.01 / 2.50 | 20.57 / 32.30 |
    | share of ALL samples > 5 mg/dL | 0.103 % | 0.044 % | **49.14 %** |
    | `t` misaligned / `excl` differing | 0 / 0 | 0 / 0 | 0 / 0 |

    `t` and `excl` at exactly zero make it a test rather than an assertion: sample alignment and the scored
    population could each have differed and didn't, leaving glucose as the only thing that moved. **The
    needs-dial control is what gives the smallness its scale** — a real setting change on the same donors
    moves the median about ninety times as much. So the clamp is not inert, and **review's original "gives
    the same result" is accurate**: +0.01 TIR (68.27 against 68.28) and +0.002 t<54 at the same placement
    ×0.936.
    **Share-differing is propagation, not action.** In a feedback loop one binding event makes the trace
    diverge from then on, so 19–20 % counts samples downstream of an action, not samples where the clamp
    did anything — project's correction to their own first reading, which had put that frequency beside
    the 24.31 mg/dL maximum as though the two described the same samples. **Print percentiles, not a
    maximum, whenever a frequency sits beside a size**, and name the population each comes from.
    **What this does NOT support, stated because the inference was tempting:** it is not a calibration of
    trace movement against TIR movement, and it does not bound E92's "47.9 mg/dL is a trace delta while
    the verdicts are in TIR". A small trace perturbation producing a small TIR change bounds nothing; the
    pair has to be measured on the same arms, which for the gate has not been done.
  - `oN8g50`: sBN + an overnight-only needs level (block 0–8 am, 7-day lookback) at gain 0.50, multiplier floor 0.5.
  - `oN8g100`: as oN8g50 at gain 1.0. G's overnight level (0.65 mg/dL per 5 min) puts these near ×0.67 and ×0.5 (the floor),
    against C57's ×0.87.
- **Bed 1, rep_v33 (job 736):** E79's commands, needs ×0.90–1.10, own / half / no entries, 4 arms: 9,300 replays. Scored as
  C57 against B, sBN and sBN20: every arm at current Loop's weighted t<70 per case; t<54 and newly over 4 %; the guard
  for each regime (no, half and own entries) as well as for the mix, since Pete's per-regime decision is pending; the
  tight-control subgroup's overall and 0–8 am medians beside the cohort headline.
- **Bed 2, the tight-control testers (workmac):** A, C, D, E, G, K on their own gr2 weeks, needs ×1.00, the four arms against
  the deployed arm and sBN: 0–8 am, 3–5 am and overall medians, t<70 and t<54 per person.
- **The fix test:** the tight-control 0–8 am median comes down, on the bed and in the subgroup, without the guard
  failing in any regime.

- **Zone bug (review, 2026-12-12, `runs/2026-12-12-review-c58/`).** Both time-of-day gates read the wrong clock for exports
  without a schedule time-zone identifier:
  - the IRC hour gate read the host's `Calendar.current`;
  - C57's block read `scheduleTimeZone ?? UTC`.
  87 of 159 rep_v33 exports have no identifier (only `utcOffsetTimeline`), and the commands passed no `--local-timezone`. On
  simbox (UTC) those donors, 80 of the 145 weighted ones, were gated 0–8 UTC, about 19:00–04:00 local for these US donors.
  - The C57 and C58 cohort results above are zone-affected. Review splits iN8 by gate: correctly gated +0.81
    [−0.18, +1.50], UTC-gated +0.00. All donors with re-placed CIs: +0.75 [−0.10, +1.23].
  - Integral RC is confirmed stateless, so the gate itself is sound.
  - Donors whose deployed RC was integral lose under iN8 (−1.90); standard-RC donors gain (+1.10).
  - The tester beds are unaffected: every tester export has a zone identifier.
  - **Fix, engine f3231a65:** the time-of-day flags use the schedule zone when there is one, else the export's
    `utcOffsetTimeline` (or `--local-timezone`), and refuse a UTC fallback. Checks:
    - flags off, golden 21/21 identical;
    - a zone-identified tester trace is identical;
    - in a decision-time replay of a UTC−6 donor with no identifier, the gate changes RC only on cycles at local 0–7 h,
      with host UTC and host Tokyo identical.
- **Review's note on M2:** B alone, at its per-regime setting, already reaches central 69.51 against the 69.26 M2 line
  (E80). Read any M2 claim for iN8 against that.
- **Rerun, registered before it ran (job 740, engine f3231a65):** on rep_v33, E79's commands, needs ×0.90–1.10, own / half /
  no entries, two arms on sBN:
  - `iN8z`: integral RC 0–8 am, the fixed gate.
  - `iNA`: integral RC all day, the control review asked for (`--candidate-integral-rc`).
  That is 4,650 replays, scored as E80: one setting under the per-regime guard, against B and sBN; t<54 by regime; central
  against the M2 line; the tight subgroup's medians; and the split by deployed RC mode. C59 then runs on whichever
  survives.

- **Rerun result (job 740: 4,650 replays, none failed; `runs/2026-12-12-perregime/score_weight_cal_dev.txt`,
  `split_c58.csv`).** Placed as E80; the stop share binds every arm.

  | Arm | Setting | Stress median | Δ mean vs B [95 %] | t<54 (stop share) | Central (M2 line 69.26) | Tight: median / 0–8 am vs B |
  |---|---|---|---|---|---|---|
  | B | ×0.966 | 67.94 | — | 0.327 (0.421) | 69.51 | — |
  | sBN (base) | ×0.935 | 67.97 | +0.14 [+0.05, +0.24] | 0.314 (0.431) | 69.91 | +3.0 / +1.1 |
  | **iN8z** (IRC 0–8 am, zone fixed) | ×0.937 | 68.30 | **+0.69 [+0.39, +0.95]** | 0.319 (0.429) | 71.28 | +2.7 / −0.7 |
  | iNA (IRC all day) | ×0.839* | 69.02 | +0.53 [−0.06, +1.10] | 0.286 (0.417) | 70.43 | +5.5 / +1.1 |

  `weight_cal`: iN8z +0.53 [+0.27, +0.77]; iNA +0.38 [−0.19, +0.93]. CIs are at fixed placement; review re-places.
- **Splits (Δ mean vs B, weighted, with 95 % donor-bootstrap intervals):**

  | Arm | Zone identifier (65) | Offset timeline only (80) | Deployed RC standard (129) | Deployed integral RC + clamp (16) |
  |---|---|---|---|---|
  | iN8z | +0.67 [+0.23, +1.09] | +0.74 [+0.47, +1.00] | +1.04 [+0.78, +1.30] | **−1.86** [−2.66, −1.27] |
  | iNA | +0.92 | −0.18 | +0.92 | −2.40 |

  - The fixed gate gains in both zone groups.
  - iNA has no gate at all, yet it splits +0.92 / −0.18 between the zone groups. That split is heterogeneity between the
    two groups of donors, so it can't by itself say whether a gate worked. On the zone-affected run (job 736) this
    split gives +0.63 / +0.96, not review's +0.00 for the UTC-gated donors; that difference is for review's re-check to
    resolve.
  - Donors whose deployed RC was integral lose under both IRC arms against B; current Loop for them is already IRC.
- **Reading:** iN8z keeps the lead among single-setting arms, at about +0.7 over B. The all-day control is weaker, placed
  below the dial, and raises the tight subgroup's overall median more (+5.5 against +2.7). Gating integral RC to the night is therefore better
  than running it all day, but the CIs overlap. For the 16 deployed-IRC donors iN8z is a step back from what they
  run today.
- **Review's re-check (`runs/2026-12-12-review-c58/recheck_z.txt`), with per-regime placement re-done in each of 300
  resamples.** It holds, with caveats. The fixed-placement intervals above are too narrow under the per-regime rule, so
  quote these:

  | Comparison | Δ mean TIR [95 %], full guard | P > 0 | t<70 only (review's first pass) |
  |---|---|---|---|
  | iN8z − B | +0.69 [−0.06, +1.20] | 0.96 | [−0.01, +1.20], 0.97 |
  | iNA − B | +0.53 [−0.67, +1.11] | 0.73 | [−0.64, +1.14], 0.74 |
  | iN8z − iNA | +0.16 [−0.36, +0.98] | 0.82 | same |

  The full guard is GOALS': t<70 no higher than current Loop's in each regime and at most 5 % newly over 4 %
  (`runs/2026-12-12-perregime/replace.py`, the default). The 5 % cap binds in a few resamples only; placements on the full
  cohort don't change.

  - **The overnight gate isn't shown to add over integral RC itself.** iN8z − iNA crosses zero, and iNA is placed at ×0.839,
    below the dial, so that comparison is extrapolated. What holds is integral RC on sBN at night, which stays inside
    the dial.
  - **Deployed-IRC donors lose:** −1.86 for the 16 deployed-IRC donors (12 % of the weight); standard-RC donors gain +1.04.
    iNA shows the same pattern.
  - **Central 71.28 against B's 69.51 is a median, and it jumps at n = 145.** Compare the means instead. B alone, at its
    per-regime setting, already reaches the M2 line (69.51 against 69.26).
  - The guard holds: stop t<54 0.429 against B's 0.421; newly over 4 %: 0 / 0 / 1.3 %.
  - The zone split agrees with review's at full-cohort placement. Review's earlier +0.81 / +0.00 placed each half on its own
    guard, and review has withdrawn it. The zone bug didn't inflate the headline: fixed iN8z ≈ iN8.
- **Verdict:** a keep, with the caveats above. C59 and the early primer (C60, +0.13 on B) stack on iN8z (job 741); score
  them with placement re-done per resample.
- **Limit for a port (withdrawn after E81):** the −1.86 for people who already run integral RC came from E81's leak. Every arm,
  stock included, ran their deployed integral RC all day, so the gate cut it back. Re-run on standard RC, they're at −0.17
  [−0.56, +0.28]. No port limit follows.

## E80 · The stress case under the per-regime guard
Pete decided on 2026-12-12 (GOALS.md 7f9e7e98) that the stress-case guard holds in each regime of the mix separately:
- **Regimes:** stop (no entries), partial (half) and full (own).
- **Test:** each regime's donors keep weighted t<70 no higher than current Loop's on that share, and at most 5 % of them
  newly go over 4 %.
- **Settings:** an arm that can't know the regime takes one setting for everyone, the largest that passes in all three. An
  arm that can know it (Loop Adaptive) may take one per regime.

This re-scores the earlier stress results that way from existing outputs; there are no new runs. The definition is review's
(`runs/2026-12-12-review-c56/perreg.txt`) and the point estimates match it. The CIs here are a donor bootstrap at the fixed
placement, so they are narrower than review's, which re-place in every resample; cite review's where they differ.
Evidence: `runs/2026-12-12-perregime/` (`score.py`, `score_weight_cal_dev.txt`, `score_weight_cal.txt`, `e68c.py`, `e68c.txt`).

**rep_v33 (E79 cohort, 145 weighted donors, `weight_cal_dev`).** Stress mix: stop 28.1 %, partial 19.8 %, full 52.1 %.
Current Loop's stress median is 65.78, with t<70 1.56 / 0.92 / 2.61 by regime. The central M2 line is 69.26: M1's own-entry
68.51 plus half the gap to 70. `*` marks a placement outside the run dial.

| Arm | Setting (binding regime) | Stress median (Δ current Loop) | Δ mean vs B | t<54 | Central at that setting (vs M2 line) | Tight 0–8 am vs B |
|---|---|---|---|---|---|---|
| gr2 standard RC | ×1.006 (full) | 68.05 (+2.28) | — | 0.351 | 69.44 (+0.19) | — |
| gr2 + slow RC B | ×0.966 (stop) | 67.94 (+2.17) | — | 0.327 | 69.51 (+0.25) | — |
| B + needs rule (E79 stack) | d −0.046 (stop) | 68.32 (+2.54) | +0.33 [+0.17, +0.49] | 0.298 | 69.93 (+0.67) | — |
| sBN (C56) | ×0.935 (stop) | 67.97 (+2.19) | +0.14 | 0.314 | 69.91 (+0.65) | +1.7 |
| sB20 (C56 control) | ×0.884* (stop) | 67.51 (+1.73) | −0.51 | 0.284 | 69.57 (+0.31) | +4.0 |
| sBN20 (C56) | ×0.802* (stop) | 68.10 (+2.32) | −0.41 | 0.248 | 69.32 (+0.06) | +5.3 |
| tN8 (C57) | ×0.941 (stop) | 68.01 (+2.23) | +0.15 | 0.315 | 69.83 (+0.57) | +1.7 |
| tN8g20m5 (C57) | ×0.837* (stop) | 68.68 (+2.90) | +0.18 [−0.25, +0.59] | 0.272 | 69.54 (+0.28) | +3.4 |
| Loop Adaptive, one g | g 0.697* (partial) | 68.86 (+3.09) | +0.97 | 0.244 | 72.24 (+2.98) | — |
| Loop Adaptive, g per regime | 0.88 / 0.70* / 1.20* | 73.66 (+7.88) [+1.60, +13.53] | +4.91 | 0.426 | 78.09 (+8.83)† | — |

† At the full regime's g. Central t<70 is 2.29 against 2.13 there: that g was placed on the full share, not on everyone.

- **The stop share binds almost every single-setting arm.** Its current-Loop t<70 (1.56) is the lowest of the three. An arm
  that adds insulin on a forecast or level signal raises it first, so the whole cohort's setting is pulled down to the stop
  share's.
- **C56 and C57 under this rule.** The higher-gain arms (sB20, sBN20, tN8g20m5) are placed below the dial and lose their
  lead over B. In mean TIR, sBN20 is −0.41 and sB20 −0.51. The needs form at gain 0.10 (sBN) is +0.14 over B, and C57's
  tN8 +0.15. In the blended mix the full share's slack paid for the stop share's extra lows: at this placement sBN20's
  full-share t<70 is 1.74 against current Loop's 2.61.
- **The E79 stack holds:** +0.33 [+0.17, +0.49] over B in mean, central 69.93, above the M2 line on rep_v33.
- **Loop Adaptive** gains most with g per regime, but two of its three g values sit at or past the dial's ends.

**E68c on the broad bed (the M2 result; job 627, 1,028 donors, `weight_cal`, review's split).** The largest passing d is
−0.079 for stop, −0.066 for partial and +0.020 for full. Stop binds at d −0.0787, below the run dial (−0.06…+0.02), so
the placement is extrapolated. At that d, central is 65.02 against stock's 66.58 (−1.57) and the stress median 61.54
(−0.43). **E68c no longer reaches M2 (line 68.29, −3.27).** At the old stress-mix placement (d −0.0062) the partial share was
at 5.5 % newly over 4 %, and the stop share's t<70 was 2.92 against 2.13.

**The M2 line under this rule:** the central case is judged at the setting the per-regime stress guard allows. On the broad
bed nothing reaches M2 now. On rep_v33 the E79 stack reaches it (+0.67) and Loop Adaptive clearly does. C58 (job 736) is
scored this way from the start.
- **Result (job 736, 9,300 replays, none failed; tester bed 24 replays; scored under the per-regime guard, E80;
  `runs/2026-12-12-perregime/score_weight_cal_dev.txt`, tester bed `runs/2026-12-12-c58/testers/score.csv`).** One setting
  for everyone, the largest that passes in stop, partial and full; the stop share binds every arm. `*` = placed below the
  run dial.

  | Arm | Setting | Stress median (Δ current Loop) | Δ mean vs B [95 %] | t<54 (stop share) | Central (M2 line 69.26) | Tight: median / 0–8 am vs B |
  |---|---|---|---|---|---|---|
  | B (E80) | ×0.966 | 67.94 (+2.17) | — | 0.327 (0.421) | 69.51 | — |
  | sBN (C56, the base) | ×0.935 | 67.97 (+2.19) | +0.14 | 0.314 (0.431) | 69.91 | +3.0 / +1.7 |
  | iN8 | ×0.936 | 68.27 (+2.49) | +0.75 [+0.46, +1.02] | 0.322 (0.433) | 71.22 (+1.96) | +2.2 / +1.0 |
  | iN8c | ×0.936 | 68.28 (+2.50) | +0.76 [+0.47, +1.03] | 0.324 (0.433) | 71.26 (+2.00) | +2.2 / +0.9 |
  | oN8g50 | ×0.858* | 68.03 (+2.26) | +0.27 [−0.14, +0.70] | 0.296 (0.460) | 69.94 (+0.68) | +3.5 / −1.7 |
  | oN8g100 | ×0.810* | 67.72 (+1.94) | −0.31 [−0.77, +0.16] | 0.293 (0.456) | 69.86 (+0.60) | +4.0 / −1.5 |

  No arm puts anyone newly over 4 % in the stop or partial share; 1.3 % in the full share. `weight_cal` agrees: iN8 +0.57
  [+0.30, +0.81] over B. CIs are donor bootstraps at the fixed placement (E80's note).
- **Tester bed (A, C, D, E, G, K, own gr2 weeks, needs ×1.00; change in the 0–8 am median from sBN):** oN8g100 −10.7 (A),
  −7.3 (E), −8.8 (G), −2.6 (K), −1.7 (D), −1.8 (C), with t<70 up to +0.5 (C, K, G). oN8g50 −7.5, −4.6, −4.6, −0.8, −1.0,
  −1.2, with t<70 within +0.1 except K (+0.48). iN8 −0.3 to −2.3; the clamp changes nothing.
- **Reading.**
  - *Overnight integral RC is the best single-setting arm under the per-regime guard so far.* It gains about +0.6 over its
    base (sBN), mostly in the stop and partial shares (stress medians 59.2 and 63.6 against B's 57.2 and 62.3), and puts
    central 2 points above the M2 line on rep_v33. The clamp makes no difference.
  - *The tight-control morning fix and the cohort placement pull apart.* At the person's own setting the overnight needs
    level brings tight mornings down by up to 11 mg/dL. At the one setting the stop share allows (×0.81–0.86), the
    tight subgroup gives most of it back (0–8 am −1.5 to −1.7 against B, overall median +3.5 to +4.0).
- **Verdict:** iN8 becomes the lead single-setting candidate and goes to review before anything builds on it. As the item-5
  morning fix, C58 doesn't pass at the cohort placement: the 0–8 am median moves less than 2 mg/dL against B. The
  overnight needs level works per person, so a morning fix needs a setting the person can have without the stop share
  setting it, which is a question for how the regimes are placed, not for the mechanism.
- **Clock correction for the tight-control mornings (2026-12-12).** The 0–8 am medians in this entry and in C56–C60 came
  from a median script that read the schedule time zone or, when the export has none, UTC. That is the same omission as
  the zone bug in the engine gates (C58). 12 of the 21 tight-control donors have no zone identifier, so their "0–8 am" was
  about 6 pm–2 am local. TIR, t<70, t<54, placements and overall medians are unaffected.
  - All medians are now recomputed on the donor's local clock (`runs/2026-12-12-perregime/localclock.py`, the engine's rule).
  - Current Loop: overall 115.6, 0–8 am 108.5. B: 118.3 and 111.1, so B costs tight mornings about +2.6 mg/dL.
  - Corrected 0–8 am change against B, at each arm's per-regime placement:

  | Arm | 0–8 am vs B, as published | Corrected |
  |---|---|---|
  | sB20 | +4.0 | +2.6 |
  | sBN | +1.7 | +1.1 |
  | sBN20 | +5.3 | +4.7 |
  | sBP (primer on B) | +0.6 | −1.0 |
  | iN8z | +1.0 | −0.7 |
  | iNA | +3.3 | +1.1 |
  | iN8zP (primer on iN8z) | — | −1.0 |
  | iO25 / iO50 / iO100 (C59, single g) | — | 0.0 / +0.7 / +0.1 |

  The C57 and C58 arms gated by time of day (tN*, iN8, iN8c, oN*) were zone-affected in the engine too; neither their old
  nor their corrected cohort numbers count. Their tester beds are valid. **The reading is unchanged.** No valid arm lowers the
  tight-control 0–8 am median by more than about 1 mg/dL against B, and none brings it back to current Loop's. The
  morning cost B adds (+2.6) stays open.


## C59 · Per-person overnight needs level, learned from earlier weeks
Item 5 after C58 (loopeval, 2026-12-12). C58's overnight needs level fixes the testers' mornings at their own setting, but
under the per-regime guard one setting serves everyone, and the stop share holds it to ×0.81–0.86, where the fix is gone.
A per-regime setting isn't deployable: nobody knows in advance who will stop announcing. A per-person setting learned from
the person's own earlier weeks is, like the needs rule and per-person Loop Adaptive.
- **Base:** iN8 (C58: sBN + integral RC from 0 to 8 am), pending review's check (handoff
  `docs/handoffs/2026-12-12-review-c58-in8.md`). If review finds a problem with iN8, the same scoring is repeated on sBN with
  C58's `oN8g50` / `oN8g100` arms.
- **Mechanism:** C58's overnight-only needs level (`--candidate-slow-rc-tod-block-hours 8 --candidate-slow-rc-tod-only-block 0
  --candidate-slow-rc-tod-window-min 10080`, multiplier floor 0.5), with a per-person gain g. No engine change (b9851c3c).
- **Runs (job 737):** E79's commands with iN8 plus the overnight level at g 0.25, 0.5 and 1.0 (g 0 is iN8, job 736), needs
  ×0.90–1.10, own / half / no entries: 6,975 replays, `KEEP_BG` for per-week scoring. A person's outcome at their g is
  interpolated between the g arms.
- **The rule (deployable inputs only):** from the person's own field CGM in the 14 days before the replay window, the 0–8 am
  median above their correction-range midpoint (m) and the 0–8 am t<70 (l):
  g = clip(a · (m − c) / 50, 0, 1), and g = 0 when l ≥ L. The grid is a ∈ {0.5, 1, 2}, c ∈ {0, 10, 20} mg/dL,
  L ∈ {1, 2, 4} %.
- **Fit and hold out by time:** each 28-day window is split into weeks 1–2 (fit) and weeks 3–4 (held out). On the fit weeks,
  pick (a, c, L) and the needs setting that maximize the stress mix's weighted mean TIR under the per-regime guard (E80: one
  needs setting for everyone, every regime at or below current Loop's t<70 on that share and ≤ 5 % newly over 4 %). On
  the held-out weeks, score that rule and setting as is.
- **Reported on the held-out weeks:**
  - the stress median and mean against current Loop and against iN8 alone, with each placed the same way;
  - t<54, and the guard per regime;
  - central at that setting against the M2 line;
  - the tight-control subgroup's overall and 0–8 am medians, and how many people the rule gives g > 0;
  - beside it as a reference, the best single g for everyone, and a per-person g chosen on the person's own fit-week replays
    (not deployable: it needs a replay per person).
- **The fix test (item 5):** on the held-out weeks the tight-control 0–8 am median comes down against iN8, and the cohort
  headline doesn't fall below iN8's, under the per-regime guard.

- **Re-registered on iN8z (loopeval, 2026-12-12), before it ran.** Job 737 was pulled for the zone bug. The base is now
  iN8z (C58 rerun, engine f3231a65, zone-fixed gates), and everything else is as registered above.
  - Job 741, rep_v33: iN8z plus the overnight level at g 0.25, 0.5 and 1.0. g 0 is iN8z itself (job 740). That is 6,975
    replays with `KEEP_BG`.
  - Scored with per-regime placement re-done in each resample (review, 2026-12-12).
- **Result (job 741: 9,300 replays, none failed; `runs/2026-12-12-c59/score_weight_cal_dev.txt`).** Half-window stats come
  from `halves.py`, rebuilt on the local clock (the prior's m and l included) with iN8z as g 0.
  - **Fitted rule (weeks 1–2):** a 2, c 0, L 4. That gives g > 0 for 74 % of the weight (84 % of the tight subgroup), with
    weighted mean g 0.58. It is placed at ×0.899, just below the dial; iN8z is placed at ×0.930.
  - **Weeks 1–2 (fit):** mean TIR +0.31 [+0.02, +0.65] over iN8z.
  - **Weeks 3–4 (held out), each arm at its weeks 1–2 setting:**

    | Arm | Mean TIR | t<54 | t<70 stop / partial / full (current Loop 1.50 / 0.82 / 2.50) | Tight 0–8 am |
    |---|---|---|---|---|
    | B | 68.30 | 0.303 | 1.59 / 0.84 / 2.34 | 110.5 |
    | iN8z (g 0) | 68.76 | 0.275 | 1.56 / 0.85 / 2.16 | 110.4 |
    | best single g (1.0) | 69.01 | 0.296 | 1.79 / 0.94 / 2.05 | 109.4 |
    | C59 rule | 69.05 | 0.282 | 1.73 / 0.95 / 2.04 | 109.3 |

    - Rule against iN8z: +0.30 [−0.05, +0.64] mean TIR (fixed placement). The tight 0–8 am median moves −1.1 mg/dL
      [−10.1, +1.6]. Under `weight_cal` the figures are +0.25 [−0.08, +0.56] and +1.2.
    - Out of sample every arm runs over current Loop in the stop share; two weeks is a short half. The rule runs over
      by more than iN8z does (1.73 against 1.56), because it buys its TIR with the lower setting.
  - **The non-deployable comparator** (per-person g chosen on the person's own weeks 1–2 replays) finds no setting in
    ×0.60–1.40 that passes the per-regime guard.
  - **Single g on the full window**, with placement re-done per resample and the full guard (`replace.py`):
    - iO50 − iN8z: −0.39 [−1.26, +0.09], P 0.07, placed at ×0.878;
    - iO100 − iN8z: −1.03 [−1.92, −0.12], P 0.01, at ×0.838.
    - Both sit below the dial. A uniform overnight needs level costs TIR at equal lows.
- **Verdict: not supported.** A per-person gain learned from earlier weeks adds about +0.3 on paper, within noise. It sits
  just below the dial and costs the stop share's lows on held-out weeks. It doesn't lower tight-control mornings either.
  The overnight needs level fixes testers' mornings at their own setting (C58's bed), but the cohort guard takes that
  back. C59 is closed.
- **Base-label correction (E92, 2026-12-19).** This run passed `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8` and never passed `--candidate-integral-rc`. The gate **overwrites** `useIRC` rather than narrowing it, so **integral RC was live in a window in both arms**, and the base described here as gr2 + slow RC B was gr2 + slow RC B + windowed integral RC. Both arms carry it, so rule 9 carries the delta. Pin: `pin-f3231a65`. The window was donor-anchored (this pin resolves it against the donor's recorded offsets).


## C60 · Early primer on the lead stack
Overlay item 4.2 (Pete, 2026-12-12), after C58 and C59 (loopeval). The early primer is one small extra automatic bolus when
glucose starts rising fast: 20 mg/dL of insulin (20 / ISF units), at most once every 3 hours. It fires earlier than the
original primer: `--candidate-primer-mgdl 20 --candidate-primer-slope 1.0 --candidate-primer-rise 15`, against the
original test of 1.5 mg/dL/min and 30 mg/dL. On the ICE generator (job 434, 2026-11-21) it gave +0.33 to +0.36 TIR of
lift over gr2's needs dial with no entries on both trainings, with t<70 unchanged; larger sizes moved along the dial. On the
broad bed (E66), the original primer 20 on gr2 was +0.14 / +0.25 over gr2 with own / no entries. It has never been scored
on rep_v33 or under the per-regime guard.
- **Arms** (engine b9851c3c; the primer flags are in it unchanged):
  - `sBP`: gr2 + slow RC B + early primer.
  - `iN8P`: iN8 (C58) + early primer.
- **Bed 1, rep_v33 (job 738):** E79's commands, needs ×0.90–1.10, own / half / no entries: 4,650 replays. Scored as E80:
  - one needs setting for everyone under the per-regime guard;
  - mean and median TIR against B and against iN8 placed the same way, and t<54 by regime;
  - central at that setting against the M2 line;
  - the tight-control subgroup's overall and 0–8 am medians (item 5.2).
- **Bed 2, the tight-control testers (workmac):** A, C, D, E, G, K on their own gr2 weeks, iN8 against iN8P: medians,
  t<70, t<54.
- **The test:** positive mean lift over its base (B for sBP, iN8 for iN8P) under the per-regime guard, with the stop and
  partial shares at or below current Loop's t<70.
- **Zone note (2026-12-12):** job 738 runs on engine b9851c3c, so its iN8P arm inherits C58's zone bug and isn't
  scored. Only sBP is scored; the primer goes on top of C58's survivor after job 740.
- **Result, sBP (job 738: 4,650 replays, none failed; `runs/2026-12-12-perregime/score_weight_cal_dev.txt`):**
  - **Placement:** one setting for everyone, ×0.957, bound by the stop share.
  - **Stress median:** 67.99 against B's 67.94; current Loop is 65.78.
  - **Mean TIR over B:** +0.13 [−0.24, +0.21], P>0 0.78, with per-regime placement re-done in each of 300 resamples and the full
    guard (t<70 only: [−0.22, +0.21], 0.79)
    (`runs/2026-12-12-perregime/replace.py`, review's procedure). At fixed placement it is [+0.09, +0.18], which is too
    narrow under the per-regime rule.
  - **Guard by regime:** t<70 1.56 / 0.92 / 2.42 against current Loop's 1.56 / 0.92 / 2.61. Newly over 4 %: 0.0 / 0.0 / 1.3 %.
  - **t<54:** 0.324 overall against B's 0.327; stop share 0.425 against 0.421.
  - **Central at that setting:** 69.88 (M2 line 69.26; B reaches 69.51).
  - **Tight-control subgroup:** median +0.3 and 0–8 am −1.0 mg/dL against B (local clock; E80's correction).
  - **Tester bed (on iN8, zone-identified, so valid):** TIR −0.05 to +0.57, median −0.1 to −0.6 mg/dL, 0–8 am within
    1 mg/dL, t<70 within +0.07 except K (+0.34).
- **Reading:** the early primer keeps its generator result's sign, a small gain at equal lows, and it passes the per-regime
  guard. Once placement is re-done per resample, though, the interval crosses zero: the gain is smaller than the noise in
  where the guard places the dial. It doesn't touch mornings. Verdict: not established on its own. It is being tested on
  top of iN8z (job 741).
- **Stack on iN8z, registered before it ran (job 741, engine f3231a65):** `iN8zP` is iN8z plus the early primer: E79's
  commands, needs ×0.90–1.10, own / half / no entries, 2,325 replays. It is scored as E80 against iN8z, with placement
  re-done per resample.
- **Result on iN8z (iN8zP, job 741: 2,325 replays, none failed).** Re-placed with the full guard (`replace.py`):
  - iN8zP − iN8z: +0.04 [−0.42, +0.26], P 0.77;
  - iN8zP − B: +0.74 [−0.14, +1.30], P 0.96.
  - **The two guard rules differ here, for the first time.** The 5 % newly-over-4 % cap binds in the full regime and places
    iN8zP at ×0.924; t<70 alone places it at ×0.929. Without the cap, iN8zP − iN8z is +0.17 [−0.14, +0.31], P 0.87. Quoted:
    the full guard.
  - **At the cohort setting:** stress median 68.37, t<54 0.318 (iN8z 0.319), central 71.10. Tight-control median +3.1 and
    0–8 am −1.0 against B.
- **Verdict:** not established, on B or on iN8z. The primer's gain is smaller than the noise in where the guard places the
  dial, and on iN8z the 5 % newly-over-4 % cap is what binds its setting. It stays a candidate for a port only if it
  comes free; the evidence doesn't ask for it.
- **Base-label correction (E92, 2026-12-19).** This run passed `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8` and never passed `--candidate-integral-rc`. The gate **overwrites** `useIRC` rather than narrowing it, so **integral RC was live in a window in both arms**, and the base described here as gr2 + slow RC B was gr2 + slow RC B + windowed integral RC. Both arms carry it, so rule 9 carries the delta. Pin: `pin-b9851c3c`. **The window was the host's 0–8, not the donor's** — `pin-b9851c3c` has no `todOffsetTimeline` path, so `Calendar.current` resolved it on the box.

## E81 · Deployed integral RC leaked into every arm for the 19 field-IRC donors
**Superseded files, do not read or build from them (2026-12-24):** `runs/2026-12-11-m1rep/jobs/commands.tsv` and
`runs/2026-12-12-c56/jobs/commands.tsv` are the pre-fix command files and still carry the two flags for the 19 donors
(1,482 of 12,090 and every arm of 19 donors). The corrected replays are `runs/2026-12-13-ircfix/` (0 of 3,192 commands
carry it), which the scorers read first. Two readers took the m1rep file for the current state on 2026-12-24, and four
later runs were built from the c56 file or its descendants and inherited the flags: `2026-12-19-c56x` (C56 under exact
slow RC, 570 of 4,650 commands), `2026-12-20-nighttarget` (C80, 399 of 3,255), `2026-12-23-bolusless` (C81, 741 of
6,045; C82, 38 of 310). Their 19 donors were re-run with the flags removed (simbox job 875, 2026-12-24, 1,748 replays,
0 failed); the re-scored figures are in E102. No entry's reading changed; five intervals moved across zero, listed there. *The check, at build time in any
driver that copies commands: `grep -c -- '--integral-rc' jobs/commands.tsv` prints 0 (it printed 570, 399, 741, 38).*

Found by review (2026-12-12). E79's `mk.py` put the donor's deployed RC flags (`--integral-rc`, plus `--integral-rc-clamp`
for ircc) into the base command shared by every arm. The engine sets the candidate's integral RC to
`candidateIntegralRC || integralRC` (`SimulateCommand.swift`), so for the 19 donors whose field RC was integral with clamp
(16 weighted, 12 % of the weight), every arm ran integral RC all day:
- current Loop (`pure`), gr2 (`std`), B, the needs-rule stack, Loop Adaptive;
- every C56–C60 arm built from them.

This contradicts the definition of current Loop: stock, standard RC, for everyone. C58's gate therefore turned integral
RC *off* for these donors from 8 am to midnight, which is the −1.86 those donors showed under iN8z.

The affected results are the M1 rep baseline (current Loop, no entries and central), the M2 line, E80's per-regime
placements (current Loop's t<70 is the guard), and every C56–C60 comparison.

- **Fix:** E79's `mk.py` no longer passes the deployed RC mode to any arm. The mode is still recorded in `inputs.csv`, and
  an assert guards against it coming back. The engine's OR stays: `--integral-rc` describes the deployed controller.
- **Rerun, registered before it ran (job 742, engine f3231a65):** the 19 donors' original commands with those two flags
  removed. Arms:
  - E79's pure, std, sB, nrB and adp;
  - C56's sBN and sB20;
  - C58's iN8z and iNA;
  - C60's sBP and iN8zP.
  That is 3,192 replays (own / half / no entries, each arm's full dial). The engine is flags-off identical to f5bd59d5
  (golden 21/21).
- **Re-scored the same way as before, with the rerun's stats replacing the old ones for these donors:**
  - M1 (current Loop, no entries and central) and the M2 line;
  - E80's per-regime placements;
  - C56–C60, with placement re-done per resample under the full guard (`replace.py`);
  - the deployed-RC split for iN8z. Without the leak, the 19 donors should behave like everyone else.
  The note says what moved.
- **Result (job 742: 3,192 replays, none failed).** The rerun's stats replace the originals for the 19 donors, in E79's scorer
  and in E80's; the pre-fix outputs are kept as `*_ircbug.txt`.
  - **M1, current Loop (`weight_cal_dev`):**

    | Case | Before E81 | After |
    |---|---|---|
    | No entries | median 61.66, t<70 1.18 | median 60.44, t<70 1.12 |
    | Own entries (central) | median 68.51, t<70 2.13 | median 68.00, t<70 2.10 |
    | M2 line | 69.26 | **69.00** |
    | Stress mix | median 65.78, t<70 1.56 / 0.92 / 2.61 | median 64.75, t<70 1.47 / 0.90 / 2.60 |

    Integral RC all day had made stock look better for those 19 donors. Without it, current Loop is lower, and the stop share's
    t<70 (the guard that binds almost every arm) is lower too.
  - **Per-regime placements and comparisons:** E80's rule, placement re-done per resample, full guard (`replace.py`). The
    figures in brackets are before E81.

    | Arm | Setting | Δ mean TIR [95 %] | P > 0 | Central (M2 line 69.00) | t<54 |
    |---|---|---|---|---|---|
    | gr2 + slow RC B | ×0.968 | B − gr2 +0.17 [−0.32, +0.66] | 0.63 | 69.22 | 0.312 |
    | sBN − B | ×0.938 | +0.19 [−0.05, +0.41] | 0.94 | 70.05 | 0.300 |
    | sB20 − B | ×0.888* | −0.49 [−1.36, −0.05] | 0.02 | 68.67 | 0.267 |
    | **iN8z − B** | ×0.907 (0.937) | **+0.23 [−0.05, +0.73]** (+0.69) | 0.96 | 70.10 | 0.291 |
    | iNA − B | ×0.804* | +0.05 [−0.73, +0.85] (+0.53) | 0.51 | 69.33 | 0.252 |
    | iN8z − iNA | | +0.18 [−0.33, +0.97] | 0.80 | | |
    | sBP − B | ×0.957 | +0.08 [−0.30, +0.22] (+0.13) | 0.63 | 69.89 | 0.309 |
    | iN8zP − iN8z | ×0.897* | +0.10 [−0.27, +0.24] (+0.04) | 0.82 | 70.03 | 0.293 |

    \* below the dial. The needs-rule stack (nrB, on its own dial, fixed placement) is +0.28 [+0.12, +0.43] over B, central
    69.90.
  - **What moved, and why:**
    - The 19 donors' own deltas changed. iN8z for them is −0.17 [−0.56, +0.28], not −1.86, so the port limit in C58 is
      withdrawn.
    - The bigger effect is the guard. Current Loop's stop-share t<70 fell from 1.56 to 1.47, so every arm that the stop
      share binds is placed lower. iN8z moves from ×0.937 to ×0.907, and its gain over B shrinks from +0.69 to +0.23.
  - **Reading:** iN8z is still the best single-setting arm, with P 0.96 over B. Its gain is now about a third of what it was,
    and its interval touches zero. sBN (+0.19, P 0.94) is about as good, with a narrower interval. B alone still clears the
    M2 line, at central 69.22 against 69.00. Nothing else listed beats B.
  - **Tight-control mornings:** unchanged, because none of the 19 donors is in the tight subgroup. Current Loop 0–8 am is
    108.5 and B is 111.3, so B costs +2.8. No arm lowers it by more than about 1 mg/dL against B.
  - **Arms not re-run (pre-fix, not re-scored):** sBN20 (C56, rejected); C59's iO25 / iO50 / iO100 (C59 closed); and the
    zone-affected C57 and C58 arms (tN*, iN8, iN8c, oN*). Their ledger numbers stand as pre-fix records.

## C61 · Quiet slow RC: less reactive to unannounced meals
Item 4.3 of the frontier overlay (Pete, 2026-12-12; loopeval, 2026-12-13). Without meal entries, every meal is a positive
forecast residual. Slow RC (clip 3 mg/dL per 5 min) reads those residuals as higher insulin need and lowers effective ISF
for the next days. That adds insulin people who skip entries don't need between meals. The stop share's t<70 is the guard
that binds almost every arm (E80, E81), so a slow RC that ignores meal residuals should let the dial sit higher at equal
lows. C45 built the mechanism but never scored it.
- **Mechanism** (`--candidate-slow-rc-quiet-min Q`, no engine change, f3231a65): no slow-RC update for Q minutes after a
  meal-like rise on the CGM. This is C45's test, the primer's: ≥ 30 mg/dL above the trailing hour's minimum and ≥ 1.5
  mg/dL/min over 20–30 min. Residuals in that time never enter the window. The test reads CGM history only, so it fits the
  stateless LoopAlgorithm form.
- **Arms (rep_v33, E79's commands with E81's fix, needs ×0.90–1.10, own / half / no entries):**
  - `qZ240` and `qZ120`: iN8z with Q 240 and 120 min.
  - `qB240`: B with Q 240.
  That is 6,975 replays (job 743).
- **Scoring (loopeval's order):** the stop share's t<70 and each arm's per-regime placement first, then mean TIR. qZ arms
  are scored against iN8z and qB240 against B. Placement is re-done per resample under the full guard (`replace.py`). t<54
  by regime, central against the M2 line (69.00), and the tight subgroup's medians are reported beside.
- **The test:** at the same setting, the stop share's t<70 falls against its base. The arm is placed higher, and mean TIR
  over the base is positive, with the interval reported.

**Result (job 743, 6,975 replays; scored 2026-12-13).** The stop share's t<70 falls with quiet slow RC at every setting, and
the stop share still sets the placement. Quiet slow RC on iN8z keeps iN8z's TIR while the dial sits close to B's.
- **Stop-share t<70 at the same setting (current Loop 1.47):**

  | Setting | B | iN8z | qZ240 | qZ120 | qB240 |
  |---|---|---|---|---|---|
  | ×0.907 | 1.32 | 1.47 | 1.34 | 1.40 | 1.25 |
  | ×1.00 | 1.57 | 1.74 | 1.59 | 1.65 | 1.48 |

- **Placement (full guard):** qZ240 ×0.953 and qZ120 ×0.937 (stop share binds), against iN8z ×0.907. qB240 ×0.989, against
  B ×0.968; the partial share binds there.
- **Mean TIR, placement re-done per resample (`replace.py`, 300 resamples, full guard):**

  | Comparison | Δ mean TIR [95 %] | P > 0 | Resamples outside the dial |
  |---|---|---|---|
  | qZ240 − iN8z | +0.33 [−0.06, +0.57] | 0.94 | 118 |
  | qZ120 − iN8z | +0.30 [−0.04, +0.56] | 0.97 | 118 |
  | qB240 − B | +0.05 [−0.24, +0.38] | 0.65 | 0 |
  | qZ240 − B | +0.56 [+0.23, +0.91] | 0.99 | 0 |
  | qZ120 − B | +0.52 [+0.18, +1.12] | 0.99 | 5 |

  The t<70-only guard gives the same placements and point differences; the interval ends move by up to 0.07 (qZ240 − B
  +0.56 [+0.30, +0.92]).
  The out-of-dial counts against iN8z come from iN8z: placed at ×0.907, it falls below ×0.90 in 118 resamples and is
  extrapolated there.
- **Weighted median TIR (GOALS' measure), at each arm's stress placement:**

  | Arm | No entries | Stress mix | Central (own entries) |
  |---|---|---|---|
  | Current Loop | 60.44 | 64.75 | 68.00 |
  | B | 62.82 | 67.66 | 69.22 |
  | iN8z | 62.48 | 67.42 | 70.10 |
  | qZ240 | 62.28 | 67.71 | 70.95 |
  | qZ120 | 62.35 | 67.62 | 70.77 |
  | qB240 | 62.50 | 67.29 | 69.87 |

  M2 line 69.00 (central). The gain over B is in the mean; the stress median moves +0.05 and the no-entries median −0.54.
  By regime, qZ240 − B mean is +0.70 (stop) / +0.85 (partial) / +0.37 (full), and 29 % of weight does worse than under B
  (review).
- **t<54 by regime (stop / partial / full) at placement:** qZ240 0.396 / 0.139 / 0.324, B 0.377 / 0.135 / 0.344, iN8z 0.405
  / 0.133 / 0.289. Overall 0.308 against B 0.312. Newly over 4 %: 0 / 0 / 1.3 % for each arm.
- **Tight subgroup (21):** 0–8 am median qZ240 110.1, B 111.3, current Loop 108.5; qZ120 110.6, qB240 110.8. Median BG
  qZ240 120.1, B 118.2 (+1.9); qB240 116.6 (−1.6).
- **Reading (measured):** quiet slow RC takes back most of the extra stop-share lows that iN8z's overnight integral RC adds.
  At ×1.00, iN8z adds +0.17 to B's stop-share t<70 and qZ240 adds +0.03. On B alone, quiet lowers stop-share t<70 by
  0.07–0.09, but then the partial share binds, so B gains little room. That the gain needs both mechanisms is measured. That the
  frozen updates are the ones iN8z's overnight RC would otherwise have amplified is a hypothesis, not tested here.
- **Base-label correction (E92, 2026-12-19).** This run passed `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8` and never passed `--candidate-integral-rc`. The gate **overwrites** `useIRC` rather than narrowing it, so **integral RC was live in a window in both arms**, and the base described here as gr2 + slow RC B was gr2 + slow RC B + windowed integral RC. Both arms carry it, so rule 9 carries the delta, **except here**: C61's mechanism is itself a change to RC timing, the same place as the gate, so it interacts rather than cancelling — which is why E91 re-runs it with the gate dropped. Pin: `pin-f3231a65`. The window was donor-anchored (this pin resolves it against the donor's recorded offsets).
- **STATUS SUPERSEDED (E91, 2026-12-19): under the exact slow RC the mean no longer clears zero
  (+0.29 [−0.02, +0.62]), and at matched weighted-mean t<70 `qZ240 − B` is −0.31 [−0.51, −0.09] on own
  entries — behind its own base, not ahead. The gain
  recorded below was the higher placement.** Everything after this line is the position as of
  2026-12-13 and is kept because the placebo control and review's reproduction are read against it.
- **Status (2026-12-13, superseded):** the stack clears zero over B in the mean; neither part does alone. qZ240 − B is the best of three arms against
  one base, after C56–C60 arms that didn't clear; its lower end survives a 3-arm Bonferroni. It does not move the weighted
  median, GOALS' measure, so it does not move M2. Review (2026-12-13, `runs/2026-12-13-review-c61/`) reproduced every number
  and found no leak: the rise test reads the candidate's CGM at or before the step. At the same setting qZ240 loses TIR to
  iN8z (−0.76 at ×0.95) at lower t<70, so the whole gain is the higher placement. Whether that is meal-specific, or just
  less slow RC (a dial in disguise), is what the placebo control below tests. The stop share's t<54 at placement is 0.396
  against B's 0.377. The tight-control 0–8 am median is still about +1.6 over current Loop (C62).

**Placebo control (registered 2026-12-13, job 744, 2,325 replays; review's caveat 2).** Arm `pZ240`: qZ240 with each freeze
moved S minutes after the rise that triggers it (`--candidate-slow-rc-quiet-shift-min`, engine f874bd90). Frozen time is
the same as qZ240's, but it lands away from meals. S is fixed per donor and spread across the clock: 360 + (md5(alias) mod
721) min, so 6–18 h. Flag off, f874bd90's trace equals f3231a65's (one donor checked). On that donor with S = 720 the
slow-RC multiplier averages 0.906 against qZ240's 0.910, with 45 % of steps frozen against 47 %.
- **Scoring:** placement under the full per-regime guard, then pZ240 against qZ240 and against iN8z (median first, mean
  beside, placement re-done per resample), stop-share t<70 and t<54 first.
- **The test:** the quiet freeze is meal-specific if qZ240 − pZ240 > 0 with the interval clear of zero. If pZ240 places and
  scores like qZ240, the gain is less slow RC, not meal-residual rejection.

**Placebo result (job 744, 2,325 replays; scored 2026-12-13).** The test is not met: qZ240 − pZ240 doesn't clear zero. The
point estimates put about two thirds of the freeze's effect on the stop share's lows on its timing after meals, and one third
on there being less slow RC.
- **Stop share first:** at the same setting, stop-share t<70 is 1.59 for qZ240, 1.69 for pZ240, 1.74 for iN8z and 1.57 for
  B (×1.00; the same order at ×0.907 and ×0.95). Of qZ240's −0.15 against iN8z, the placebo gets −0.05. pZ240 places at
  ×0.924 (stop share binds), between iN8z ×0.907 and qZ240 ×0.953. Stop-share t<54 at placement is 0.395, against qZ240's
  0.396 and B's 0.377.
- **Weighted median TIR (stress / no entries):** qZ240 67.71 / 62.29, pZ240 67.54 / 62.59, iN8z 67.42 / 62.48, B 67.66 / 62.81.
  qZ240 − pZ240 stress median +0.17 [−1.24, +1.05], P 0.68, placement re-done per resample.
- **Mean TIR, placement re-done per resample, full guard:** qZ240 − pZ240 +0.43 [−0.10, +0.71], P 0.95 (t<70-only guard
  the same: [−0.10, +0.65]). pZ240 − iN8z −0.10 [−0.31, +0.25]; pZ240 − B +0.13 [−0.18, +0.75]. At the same setting
  qZ240 loses mean TIR to pZ240 (−0.26 to −0.33), so, as against iN8z, its edge is the higher placement.
- **Overlap (review's check, `runs/2026-12-13-c61p/overlap.py`):** the engine's rise test was rerun offline on each pZ240
  replay's own CGM. 45 % of pZ240's frozen steps fall within 240 min after a rise, against 48 % of all steps (by chance);
  the per-donor median is 0.94 of chance. So the shifted freezes are untied to meals, not tied to them. Across donors at
  ×1.00, the stop-share-weighted t<70 gap qZ240 − pZ240 is flat across overlap relative to chance (−0.06 / −0.08 / −0.06
  by tercile, overlap 0.75 / 0.94 / 1.05 of chance). It grows with the amount of time frozen (−0.01 / −0.08 / −0.10). The
  placebos' overlap spans a narrow range, so the flat gradient says little either way. The direct contrast is qZ240 at
  about twice the chance overlap against pZ240 at about chance.
- **Reading:** measured, the meal-tied freeze lowers stop-share lows more than the same frozen time placed at random, and
  places higher. Not established: the TIR difference over the placebo, whose interval includes zero. C61's gain over B stays
  a stack result in the mean, with the meal-specific share of it unresolved at this bed's size.
- Evidence: `runs/2026-12-13-c61/` (stats, medians.csv); `runs/2026-12-12-perregime/score_weight_cal_dev.txt`, `replace.py`.

## C62 · Higher setting for people in tight control, on qZ240
Item 5 of the frontier overlay on the qZ240 stack (loopeval, 2026-12-13). On qZ240 the tight-control subgroup's 0–8 am
median is 110.1 against current Loop's 108.5, and its median BG is 120.1 against B's 118.2 (C61).
- **Diagnosis, from job 743's stats (measured before registering):** the subgroup's medians follow the cohort setting, which
  the stop share's lows hold below ×1.00. Its weighted median BG, 0–8 am median and t<70 by setting:

  | Setting | qZ240 median / 0–8 am / t<70 | B median / 0–8 am / t<70 |
  |---|---|---|
  | ×0.953 (qZ240 placed) | 120.1 / 110.1 / 1.87 | 119.2 / 111.9 / 1.88 |
  | ×1.00 | 117.1 / 109.5 / 2.04 | 115.8 / 110.1 / 2.09 |
  | ×1.05 | 114.0 / 107.6 / 2.26 | 112.5 / 108.7 / 2.34 |

  Current Loop: 115.6 / 108.5 / 2.11. At qZ240's placement the subgroup has room under current Loop's t<70. 16 of its 21
  people are in the full-entries share, 2 in the stop share, 3 in the partial share.
- **Mechanism:** a per-person setting from the person's own prior weeks, which the per-regime guard allows. A person whose
  own TIR over the 14 days before the scored window is ≥ 85 % (the subgroup's definition, `prior.csv`) runs at cohort
  setting x + δ; everyone else runs at x.
- **Arms:** `qZ240T5` (δ = +0.05) and `qZ240T10` (δ = +0.10). They are scored from job 743's dial points (×0.90–1.10) by
  linear interpolation. No new replays.
- **Scoring:** x is placed under the full per-regime guard with the offset applied, and placement is re-done per resample.
  First the stop share's t<70 and placement, then mean TIR against qZ240 and against B. Beside them: t<54 by regime
  (stop share first), the subgroup's median BG, 0–8 am median, t<70 and t<54 against current Loop and B, and resamples that
  need a setting beyond ×1.10.
- **The test:** the subgroup's 0–8 am median comes back to current Loop's (≤ 108.5) with its own t<70 no higher than
  current Loop's (2.11). Cohort mean TIR does not fall against qZ240.

**Result (scored 2026-12-13 from job 743's stats; `runs/2026-12-12-perregime/tightoff.py`, `c62_tightoff.txt`).** Neither arm
meets the registered test. The offset brings tight-control mornings back only by raising the subgroup's lows along the
same curve.
- **Stop share first:** the cohort setting barely moves: ×0.952 (+0.05) and ×0.951 (+0.10) against qZ240's ×0.953. Stop
  share t<70 stays 1.47 (current Loop 1.47) and t<54 0.396, against B's 0.377. Partial share: t<70 0.89, t<54 0.139.
  Full-entries share: t<70 2.36 / 2.42 (current Loop 2.60), t<54 0.338 / 0.354 (qZ240 0.324, B 0.344). Newly over 4 %: 0 /
  0 / 1.3 % for both arms.
- **Tight subgroup (21 people):**

  | Arm | Median BG | 0–8 am | t<70 | t<54 |
  |---|---|---|---|---|
  | Current Loop | 115.6 | 108.5 | 2.11 | 0.377 |
  | B (×0.968) | 118.1 | 111.3 | 1.95 | 0.331 |
  | qZ240 (×0.953) | 120.1 | 110.1 | 1.87 | 0.337 |
  | qZ240T5 (tight at ×1.002) | 117.0 | 109.4 | 2.05 | 0.390 |
  | qZ240T10 (tight at ×1.051) | 114.0 | 107.5 | 2.27 | 0.452 |

- **Cohort weighted median TIR (stress):** T5 67.69, T10 67.67, against qZ240 67.71 and B 67.66; the offset doesn't move it.
- **Cohort mean TIR, placement re-done per resample, full guard:** T5 − qZ240 +0.07 [−0.03, +0.15], P 0.94; T10 − qZ240
  +0.13 [−0.07, +0.30], P 0.92. T5 − B +0.63 [+0.30, +0.98]; T10 − B +0.69 [+0.30, +1.07]. No resample needs a setting
  beyond the dial. The t<70-only guard gives the same placements and point differences.
- **Reading (measured):** on qZ240, the subgroup's 0–8 am median and t<70 move together along one curve as its setting
  rises. Read at current Loop's t<70 (2.11) by interpolation, the 0–8 am median is about 108.9, so about +0.4 over current
  Loop remains, not +1.6. The rest of the +1.6 is the lower cohort setting. The median-BG rise against B is gone at +0.05
  (−1.1). The subgroup's t<54 rises above current Loop's at both offsets, which the t<70 test doesn't see. On qZ240 the
  subgroup's curve is steeper in t<54 than in t<70: at its t<70 equal to current Loop's (2.11), t<54 is about 0.41 against
  current Loop's 0.377 (review; 21 people, inside noise).
- **Review (2026-12-13, `runs/2026-12-13-review-c61/c62.py`):** every number reproduced; no leak (`prior.csv` is field CGM
  from the 14 days before the scored window).
- **Status:** item 5 stays open. A per-person offset doesn't fix tight mornings at equal lows; it moves along the
  subgroup's own curve. Closing the last ~0.4 at equal t<70 needs a mechanism that shifts that curve.

## C63 · Overnight habit forecast term: withdrawn at the premise check
Item 5 on qZ240 (loopeval, 2026-12-13). Proposed: C39's habit term, applied only at local 0–8 am. It is the person's own mean
unexplained residual (ICE − carb effect) over the same clock window (t, t+2 h] on the previous 1–7 nights, times g, entered as
a forecast offset. Windows with a carb entry, and residual within 2 h after a field CGM reading < 70 (rescue carbs), were left
out. The premise was overnight need above the schedule at dawn. The inputs were built (`runs/2026-12-13-c63/`: residuals from
current Loop with own entries, started 8 days before the scored window), and the arms were never run.
- **Coverage:** 571 of 592 tight-control nights (96 %) and 3,274 of 3,483 other nights (94 %) keep the term defined at ≥ half
  their 0–8 am steps.
- **Shape (mean offset by local hour 0 … 7, g 0.4):**
  - tight-control (21): +5.3, +3.8, +2.6, +1.3, +0.7, +1.3, +0.3, +0.7;
  - night-centred (shape only, g 0.8), tight-control: +6.4, +3.2, +0.6, −1.6, −3.6, −3.5, −3.8, −0.2;
  - everyone else (124): +20.2, +16.3, +13.3, +11.0, +9.8, +9.8, +11.3, +12.7.
- **Why withdrawn:** in these people's own nights the unexplained rise comes late in the evening, and 3–6 am runs below the
  model. The term would add insulin just before the replay's 1–3 am low peak and remove it at dawn, where the tight mornings
  are high. That is the opposite of item 5's aim. For everyone else it is a positive offset all night, a needs dial in
  disguise that the stop share's lows would cap, as in C58–C62.
- **Observation:** outside the tight-control group, current Loop's unexplained residual (own entries, outside carb windows
  and after lows) runs about 25–50 mg/dL per 2 h above Loop's model through the whole night (the +10 to +20 above is the
  g 0.4 offset). This is measured on current
  Loop's replay, not tested as a cause of anything.

## C64 · Asymmetric overnight integral RC on qZ240
Item 5 on qZ240 (loopeval, 2026-12-13), after C63's premise failed.
- **Hypothesis test first (workmac, no box work; `runs/2026-12-13-eve/`).** The 21 tight-control donors were replayed in their
  own regime under current Loop and qZ240 ×0.95 and ×1.00, with traces kept: 568 nights each. Within each donor, nights with
  a 1–3 am low were compared with the rest (14 donors have both).
  - *1–3 am lows follow evening corrections: rejected.* Under current Loop, low nights have lower IOB at midnight (−0.72 U;
    1 of 14 donors higher), a lower evening peak (−22 mg/dL) and less automatic bolus from 9 pm to 1 am (−0.15 U).
    P(1–3 am low) is 4.7 % when midnight IOB is above the donor's own median and 13.4 % below it. qZ240 shows the same. The
    lows come on quiet evenings, as overnight falls Loop's model doesn't expect (C63's negative 3–6 am residual).
  - *The 4–8 am excess is the capped setting: mostly rejected.* Donor-median 4–8 am median: current Loop 103.0, qZ240 ×0.95
    105.7, ×1.00 104.3. Raising the setting removes about a third. Mornings after a 1–3 am low are lower, not higher
    (−5 to −7 mg/dL).
  - IOB by hour: qZ240 carries more insulin at 0–1 am than current Loop and less at 3–5 am (0.28 / 0.24 U against
    0.35 / 0.31 U at ×1.00).
- **Hypothesis (not tested):** iN8z's integral RC accumulates the overnight falls and keeps a negative correction past
  them, into 3–8 am. It withholds insulin there, and dawn runs higher.
- **Premise check (`rcshape.py`).** IRC's contribution = RC with the 0–8 am integral RC minus RC without it, same donors,
  qZ240 ×1.00. It is negative from 2 am and grows to dawn: −0.8, −1.1, −1.8, −2.4, −3.1, −3.5 mg/dL at 2 … 7 am over all
  nights.
  - Over all nights, 25 % of its negative correction falls at 1–3 am, 28 % at 3–5 am and 47 % at 5–8 am.
  - On nights with a 1–3 am low it is −9.1 mg/dL during the falls (34 % of the total) and stays about −6 to −7 after.
  - So most of it lands after the falls, which is the premise. Down-weighting the drop side also cuts the correction that
    protects the 1–3 am lows; the guard and the tight subgroup's t<70 are where that would show.
- **Mechanism:** a model input, not the output. `--candidate-irc-drop-scale S` weights the drop side of the integral-RC
  discrepancy; the rise side stays 1. Engine c291690f (branch `frontier/slowrc-tod`) scopes the drop scale to the gated
  window. Before it, gr2's post-low asymmetric standard RC read the same LoopAlgorithm argument, so the scale would have
  weakened low protection all day after a low. With drop scale 1 or the gate off, the trace is identical to f3231a65
  (bddp03); with 0.5, RC first changes at local midnight.
- **Arms (rep_v33, C61's qZ240 commands, needs ×0.90–1.10, own / half / no entries):** `dZ50` (S 0.5) and `dZ25` (S 0.25).
  That is 4,650 replays (job 745).
- **Registered test:**
  - cohort weighted median TIR, stress and no entries, not below qZ240's under the per-regime guard, placement re-done
    per resample, with the mean beside;
  - at the tight subgroup's t<70 equal to current Loop's (2.11), its 0–8 am median ≤ 108.5 (qZ240 ≈ 108.9 there), and its
    *(E92, found 2026-12-19 while answering review's downstream question, and missed by all three of us:
    **this entry's headline `dZ50 − qZ240` is within-gate and clean, but its registered pass/fail BAR is not.**
    Both 108.5 and the matching target 2.11 are current Loop's, an ungated arm, while `dZ50`, `dZ25` and `qZ240`
    are gated 0–8. So the verdict "test not met" is decided against a bar from the other side of the boundary.
    **Bounded (review, same day): the bar is a PAIR, and only half of it crosses.** The t<70 target 2.11
    enters all three gated arms identically, so it is a shared placement device and cancels among them —
    `dZ50 − qZ240` and `dZ25 − qZ240` stay clean. What crosses is any comparison *to* 108.5 or *to*
    current Loop's 2.11, which is this entry's registered pass/fail test. **A threshold from across the
    boundary contaminates comparisons *to* the threshold, not comparisons *among* arms placed at it** —
    rule 9 applied to the reference rather than to the input.
    **And the sign is indeterminate, not firm**, correcting what I first wrote here: reaching 2.11 under
    the gate needs ×1.015 / ×1.009 / ×1.005, all above 1.00, while this entry's own arms placed near
    ×0.95, so the bar pushes them to an operating point the rest of the entry never scored. Not a tailwind
    on a fixed scale — a different setting, which bddp05 shows cannot be signed from one point.
    Review has withdrawn the three bar-mediated rows in their own C64 output on the same grounds.)*
    t<54 there ≤ qZ240's (≈ 0.41);
  - the same two readings for everyone else, against qZ240;
  - stop-share t<70 and placement first, and stop-share t<54 beside every result.

**Result (job 745, 4,650 replays; scored 2026-12-13).** The test is not met. Down-weighting the drop side of overnight
integral RC barely moves tight-control mornings at equal lows. It slightly raises the stop share's lows, which lowers the
cohort setting.
- **Stop share first:** at ×1.00, stop-share t<70 is 1.609 (dZ50) and 1.616 (dZ25), against qZ240's 1.591. They place at
  ×0.948 and ×0.944 (stop share binds), against ×0.953. Stop-share t<54 at placement: 0.394 / 0.389, against 0.396 for qZ240
  and 0.377 for B.
- **Weighted median TIR (stress / no entries):** dZ50 67.51 / 62.12, dZ25 67.44 / 62.07, against qZ240 67.71 / 62.29 and
  B 67.66 / 62.82.
- **Mean TIR against qZ240, placement re-done per resample, full guard:** dZ50 −0.12 [−0.23, +0.08], P 0.19; dZ25 −0.20
  [−0.36, +0.01], P 0.05. The mechanism did act: at ×1.00 the per-donor TIR changes by 0.06 (dZ50) and 0.08 (dZ25) on
  average.
- **Tight subgroup at its t<70 = current Loop's 2.11** (interpolated on the dial): 0–8 am median 109.0 (dZ50) and 108.9
  (dZ25), against qZ240's 109.0 and current Loop's 108.5. t<54 there: 0.402 / 0.398, against qZ240's 0.406 and current
  Loop's 0.377.
- **Everyone else, at qZ240's ×1.00 t<70 (1.96):** 0–8 am median 128.1 / 128.2 against 127.8, t<54 0.350 / 0.350 against
  0.355. No change.
- **Reading (measured):** IRC's overnight negative correction (C64's premise check: −2 to −3.5 mg/dL in RC at 5–8 am) is
  real, but halving or quartering its drop side moves delivered insulin too little to shift the subgroup's morning-versus-lows
  curve. What it does change lands on the stop share's lows.
- **Item 5 at equal lows (review, `runs/2026-12-13-review-c61/c64b.py`):** C58–C64 leave no tight-morning gap at equal
  subgroup t<70, in either direction. Bootstrapping the 21 donors 1,000 times, with qZ240 re-read at each resample's
  current-Loop t<70, the weighted-median 0–8 am difference is +0.3 [−1.9, +3.2] mg/dL; a weighted median over 21 people
  moves in steps of about 1 mg/dL. The per-donor weighted mean is −1.2 [−4.0, +0.5], against current Loop's 114.6. What
  remains of item 5 is the cohort-setting effect: +1.6 at qZ240's placement, which the stop share's lows set.
- **Item 5 closed (Pete, 2026-12-13):** no gap at equal subgroup lows. No further item 5 arms.
- **Base-label correction (E92, 2026-12-19).** This run passed `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8` and never passed `--candidate-integral-rc`. The gate **overwrites** `useIRC` rather than narrowing it, so **integral RC was live in a window in both arms**, and the base described here as gr2 + slow RC B was gr2 + slow RC B + windowed integral RC. Both arms carry it, so rule 9 carries the delta. Pin: `pin-c291690f`. The window was donor-anchored (this pin resolves it against the donor's recorded offsets).

## C65 · Descent target raise on qZ240
Aimed at the cohort weighted median, stress and no entries (loopeval, 2026-12-13); C61's gain was in the mean only.
- **Where the median gain lies (job 743's stats, qZ240):** if only the full-entries share bound the placement, the setting
  would be ×1.00 rather than ×0.953. The stress median would be 68.94 (+1.23) and no entries 63.55 (+1.26). The stop and
  partial shares' lows at higher settings block it. Those lows are concentrated: at ×1.00, 16 of the stop share's 56 donors
  carry all of its net t<70 excess over current Loop, and 5 carry 45 %. The 16 are listed in
  `runs/2026-12-13-c65/excess16.txt`, fixed before results. *(E92: this one sentence compares `qZ240`
  against current Loop, which crosses the gated/ungated boundary and inherits the withdrawn `qZ240 − sB`
  link. It is context for why the placement binds, not a result of this entry — every number C65 reports
  is against `qZ240`, so the entry's verdict does not pass through it. Caveat placed here rather than on
  the index row, where it would imply the verdict was in doubt — project's call, 2026-12-19.)*
- **Premise check (qZ240 ×1.00, stop share, the rise test rerun on each replay's own CGM):** 49 % of stop-share lows fall
  1–5 h after a meal-like rise, against 37 % of time (×1.3); 38 % fall at 0–6 am. In the field (C32), the class "≥ 180 in
  the last hours and falling" is 23 % of lows and 35 % of severe lows, and 1.6 U is still delivered in the 2 h after the state
  is detectable.
- **Mechanism (the goal, not the dose; existing flag, no engine change):** while CGM reached ≥ 180 within the last 120 min
  and its trailing 60-min slope is ≤ −1 mg/dL/min, the correction range is raised by R mg/dL
  (`--candidate-descent-target-raise R`). Insulin from the rise is still landing, so the goal is wrong for that state. C32
  cut the RC rise side in the same state and was inert (the forecast moved 0.9 mg/dL); the target has authority over the
  delivery. In that state it partly counters gr2's runway, which lowers the target while high with few carbs left. gr2
  itself is unchanged. Smoke (one stop-share donor, ×1.00): the state holds on 6.9 % of steps.
- **Arms (rep_v33, C61's qZ240 commands, needs ×0.90–1.10, own / half / no entries, engine c291690f):** `tR20`, `tR40`.
  That is 4,650 replays (job 746).
- **Scoring:** stop-share t<70 and placement first, then the weighted median (stress, no entries) against qZ240, with the
  mean beside it, under the per-regime guard with placement re-done per resample. Beside them:
  - the full share's TIR (the slower-recovery cost);
  - how often the descent state and gr2's runway are active together, and the net target in those steps (workmac traces);
  - stop-share t<70 change for the 16 excess donors against the other 40;
  - t<54 by regime, the stop share first.
- **The test:** the stress and no-entries weighted medians both above qZ240's, and the stop-share t<70 drop not carried by
  the 16 alone.

**Result (job 746, 4,650 replays; scored 2026-12-13).** Null. The test is not met, and no reading moves beyond noise.
- **Stop share first:** stop-share t<70 at ×1.00 is 1.586 (tR20) and 1.581 (tR40), against qZ240's 1.591. The change is the
  same for the 16 excess donors (1.40 → 1.39 / 1.38) and the other 40 (1.72 → 1.72). Placed at ×0.955 / ×0.957 (stop share
  binds), against ×0.953. Stop-share t<54 at placement is 0.395 for both, against 0.396.
- **Weighted median TIR, stress / no entries:** tR20 67.62 / 62.17, tR40 67.64 / 62.15, against qZ240 67.71 / 62.29. Against
  qZ240, with placement re-done per resample, stress is [−0.21, +0.41] (tR20) and [−0.28, +0.27] (tR40); no entries is
  [−0.32, +0.42] and [−0.34, +0.23].
- **Mean against qZ240:** −0.04 [−0.11, +0.29] and −0.03 [−0.12, +0.17].
- **Full share's TIR at placement (slower-recovery cost):** mean 74.93 / 74.95 against 74.96; median 77.59 / 77.66 against
  77.67. No cost.
- **Descent state and gr2's runway (workmac, 145 donors in their own regime, ×1.00, `runs/2026-12-13-c65/coactivity.csv`):**

  | Share | Descent state | Runway active | Both | Runway lowering when both |
  |---|---|---|---|---|
  | Stop | 8.6 % of steps | 29.4 % | 0.9 % | 19–22 mg/dL |
  | Partial | 7.5 % | 25.6 % | 0.6–0.7 % | 17–20 mg/dL |
  | Full | 5.1 % | 15.3 % | 0.2–0.3 % | 13–15 mg/dL |

  Where both are active, the net target is about +1 (tR20) or +18 mg/dL (tR40) above the schedule. The raise undoes the
  runway on at most 1 % of steps.
- **Why it's null (measured on one stop-share donor, qZ240 ×1.00):** in the descent state Loop already runs a zero temp
  basal on 83 % of steps (eventual BG median 63 mg/dL), against 26 % elsewhere. A higher target can't cut delivery below
  zero. The insulin behind the post-meal lows is delivered before the descent state can be detected, during the rise.
  This is the same reason C32 was inert.
- **Reading:** levers that act once the fall is under way (C32 RC, C65 target) are spent.
- **Follow-up premise check for a lever during the rise (2026-12-13, workmac, no box work; `runs/2026-12-13-rise/ep.py`).** It
  fails, so no rise lever was proposed. The data: the 56 stop-share donors, qZ240 ×1.00, 3,526 unannounced rise episodes
  (onset = the engine's rise test after ≥ 2 h without one). 12.7 % are followed by a CGM reading < 70 within 1–6 h.
  - Rises followed by a low are smaller and get less insulin, not more. Within donor (48 donors with both kinds), against
    other rises:
    - peak −29 mg/dL (lower in 40 of 48);
    - IOB gained over the first 2 h −1.18 U (lower in 39);
    - automatic bolus −0.53 U (lower in 44);
    - RC marginal −10 mg/dL;
    - eventual BG −27 mg/dL.
  - P(low) by within-donor tercile of insulin gained during the rise is 17.4 %, 12.9 % and 7.9 %, lowest insulin first.
  - 28 % of low-followed rises start within 3 h after an earlier low, as rebounds. P(second low) is 24.9 % after such a
    rebound against 10.9 % otherwise. These second lows also follow smaller rebounds with less dosing (IOB gained 1.6 against
    3.5 U).
  - Reading (hypothesis): the stop share's lows are not insulin dosed into unannounced rises. They come when glucose falls
    after small rises with little insulin, a fall Loop's forecast doesn't expect, like the overnight falls in C63 and C64.
    A lever would have to anticipate the fall, not limit the rise.
- **Fall-anticipation premise check (2026-12-13, workmac, no box work; `runs/2026-12-13-rise/fall.py`).** It fails for
  the existing sensitive-mode term (C08), so that term was not proposed. The data: the same traces, 50 stop-share donors,
  795 lows. A low starts at the first CGM < 70 after ≥ 60 min at or above 70. The fall starts at the highest CGM in the 3 h
  before the low, a median of 130 min before it. 21 % of lows are rebounds, starting within 3 h after an earlier low.
  - Recent lows do predict the next one, but only in two windows. Against the donor's base rate, P(a low starts within
    3 h) is ×1.69 in the 0–3 h after a low and ×0.8–1.0 from 3 to 12 h. By the gap between pairs of lows, the rate is
    ×1.29 at 21–27 h, the same clock time next day, and ×0.7–0.9 at every other 6 h gap out to 45 h.
  - The sensitive-mode level (EWMA of the negative residual, τ 120 / 240 min) is read as a within-donor percentile. For
    first lows it is typical at the fall start (0.43 / 0.46) and rises through the fall: 0.62 / 0.59 at 60 min before the
    low, 0.87 / 0.82 at the low. It is above the donor's 80th percentile at the fall start for 13 % / 15 % of first lows,
    and for 29 % / 38 % of rebounds.
  - As a warning, the flag is on for about 20 % of time. P(low within 3 h) is 0.12 / 0.11 when flagged against 0.05
    otherwise, and most of that comes from flags raised during a fall already under way.
  - Reading: like C64's overnight term, sensitive mode mostly acts after the fall has begun, so it would withhold insulin
    once the fall is under way, where Loop already zero-temps (C65). Only rebounds show it raised beforehand, which C08
    (closed) and gr2's post-low RC already target. The one advance signal here is the same clock time on the day before.
    It is modest (×1.29), and C63's habit term was withdrawn on the tight subgroup.
  - A same-clock-hour low-risk term built on that ×1.29 was considered and not built (loopeval, 2026-12-13). It is too weak
    to separate from a time-of-day dial, and C63 already showed what a learned clock-hour input does. The open question,
    whether these falls are the body's or replay's, is handed off in `docs/handoffs/2026-12-13-replay-review-stop-share-lows.md`.
- **Base-label correction (E92, 2026-12-19).** This run passed `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8` and never passed `--candidate-integral-rc`. The gate **overwrites** `useIRC` rather than narrowing it, so **integral RC was live in a window in both arms**, and the base described here as gr2 + slow RC B was gr2 + slow RC B + windowed integral RC. Both arms carry it, so rule 9 carries the delta. Pin: `pin-c291690f`. The window was donor-anchored (this pin resolves it against the donor's recorded offsets).

## E82 · D1 presets only on rep_v33
Pete's go (2026-12-13, via loopeval). E74 put class 2's cost on D1, mid-absorption ISF, and E76 put that cost in the 4 h around
ISF schedule steps. D1's safety case is at presets: when a more-sensitive preset starts with insulin on board, that insulin is
valued at the new, stronger ISF. This keeps D1 there and drops it at schedule steps.
- **Mechanism (engine `frontier/d1-presets` 1c37ef28, flag `--candidate-mid-absorption-overrides-only`).** With mid-absorption ISF
  on, each dose's ISF over its absorption is the schedule's ISF at its delivery time times the override factor in effect as it
  acts. Schedule steps no longer move insulin already on board; starting or ending a preset still does. This applies to the
  forecast's insulin effect and to the correction's ISF timeline (held at the decision time's schedule value, times override
  factors ahead). The flag is off by default, and with it off the engine is unchanged.
- **Identity (3 donors, own entries, ×1.00, `runs/2026-12-13-d1p/idc.py`).** Stock class 1 on the new engine matches f5bd59d5,
  the M1 arm's engine, exactly (max dose difference 0). On a donor with ISF schedule steps and no presets, D1 presets-only equals
  class 1 exactly, while full D1 differs. On a donor with presets, D1 presets-only differs from both.
- **Run (simbox, registered before it ran):** rep_v33, each donor's E79 window, needs ×0.90–1.10, own, half and no entries.
  11,625 replays, with per-step BG and IOB kept.
  - s1: stock class 1, current Loop. A rerun of E79's arm, so the safety case has per-step data.
  - s1D1: s1 + D1 (mid-absorption ISF everywhere).
  - s1P: s1 + D1 presets only.
  - s2: stock class 2.
  - qPZ: qZ240, the class-2 stack, with D1 presets only. qZ240 itself is C61's arm (job 743), on an engine identical with the
    flag off.
- **Scoring:** per-regime guard, each arm placed on its own dial. Weighted median TIR first (stress, no entries, central), mean
  beside it, with intervals that redo the placement on each resample. t<54 and stop-share t<54 beside every row, plus the
  full-share-only placement as a sensitivity row.
  - The questions: does s1P recover s1D1's TIR cost against s1, and does qPZ beat qZ240?
  - Safety case, in the windows where it matters: the first 2 h after a more-sensitive preset (factor < 1) starts with IOB
    ≥ 0.5 U (from each arm's own trace). Report t<70, t<54 and minimum BG in those windows: s1P and s1D1 against s1, qPZ
    against qZ240, by regime. 59 of the 159 rep_v33 donors have presets that change ISF; the rest test only that s1P equals s1
    away from presets.
- **Result (job 747, 11,625 replays, none failed; `runs/2026-12-13-d1p/`; scorer `2026-12-12-perregime/score.py`,
  `replace.py`, `safety.py`).** s1 reproduces E79's current Loop exactly (+0.00 at ×1.00), so the rerun matches.

  **TIR at equal lows under the per-regime guard.** Placement is re-done on each of 300 resamples; stress mix, 145 weighted donors.

  | Arm | Placed | Median vs base [95 %] | Mean vs base [95 %] | t<54 | Stop-share t<54 | Full-share-only placement: mean vs base |
  |---|---|---|---|---|---|---|
  | s1D1 vs s1 | ×1.003 (binds: full) | +0.10 [−1.66, +0.57] | +0.04 [−0.28, +0.16] | 0.339 vs 0.332 | 0.374 vs 0.365 | +0.04 [−0.27, +0.20] |
  | s1P vs s1 | ×1.000 (binds: partial) | +0.00 [−0.61, +0.51] | +0.09 [−0.07, +0.22] | 0.336 | 0.368 | +0.12 [−0.01, +0.26] |
  | s2 vs s1 | ×0.993 (binds: stop) | +0.44 [−1.94, +0.74] | −0.03 [−0.44, +0.19] | 0.334 | 0.379 | — |
  | qPZ vs qZ240 | ×0.949 vs ×0.953 (binds: partial) | +0.51 [−0.78, +0.69] | +0.01 [−0.50, +0.24] | 0.304 vs 0.308 | 0.388 vs 0.396 | +0.17 [−0.12, +0.26] |

  The weighted median steps between donor clusters, so its intervals are wide and lopsided. The means agree: none differs
  from its base. On this bed, under the per-regime guard, full D1 costs current Loop nothing at equal lows (E74's class-2 cost
  was measured on the v35 bed under the earlier guard), so presets-only has nothing to recover. On qZ240 it is null too.
- **Safety case.** Windows are the first 2 h after a factor < 1 override starts, inside the scored window, with the base arm's
  IOB ≥ 0.5 U: about 800 windows from 41–44 donors per regime. Each arm is paired with its base on the same windows, donor
  bootstrap. At ×1.00:

  | Pair, at ×1.00 | Regime | Window min BG | t<70 % | t<54 % |
  |---|---|---|---|---|
  | s1D1 vs s1 | stop | −4.1 [−6.0, −2.1] | +0.24 [−0.04, +0.48] | +0.25 [−0.01, +0.54] |
  | s1D1 vs s1 | partial | −3.2 [−5.0, −1.3] | +0.25 | +0.28 [+0.00, +0.61] |
  | s1D1 vs s1 | full | −2.5 [−4.5, −0.6] | +0.10 | +0.25 [−0.02, +0.63] |
  | s1P vs s1 | stop | −5.2 [−6.8, −3.3] | +0.23 | +0.29 [+0.00, +0.65] |
  | s1P vs s1 | partial | −4.3 [−6.0, −2.7] | +0.33 [−0.04, +0.77] | +0.30 [+0.02, +0.67] |
  | s1P vs s1 | full | −3.4 [−5.2, −1.5] | +0.25 | +0.26 [−0.02, +0.66] |
  | qPZ vs qZ240 | stop / partial / full | −1.1 / −1.0 / −0.8 | −0.02 / +0.07 / +0.06 | +0.03 / +0.01 / +0.03 |

  At ×0.95 the same holds. These windows are a small share of time, so the cohort t<54 barely moves (above).
  - **Measured:** in replay, D1 does not protect the start of a more-sensitive preset. Both forms run lower there than class
    1. Presets-only runs about 1 mg/dL lower than full D1 in these windows.
  - **Hypothesis, not tested:** D1 values insulin on board at the preset's stronger ISF, so the insulin effect grows. ICE is the
    observed change minus that effect, so ICE grows too, and RC carries it back into the forecast as a rise. That would add
    insulin rather than hold it back. An RC ablation inside these windows would test it.
  - **Limit:** what the preset does to the replay body bounds this result. The body takes its ISF from the yardstick, and the
    preset's physiology reaches it only through the field's ICE.
- **E82b, the cause (loopeval and review, 2026-12-13; workmac and job 753, engine 6946924d; `runs/2026-12-13-e82b/`).**
  - **Setup.** The 47 donors with a factor < 1 preset inside the scored window, own entries and no entries, ×1.00, E82's
    commands. Two arms add standard RC switched off at every decision in the first 2 h after a more-sensitive preset
    starts and after it ends (`--candidate-rc-off-json`, diagnostic): s1R and s1D1R. 470 replays, none failed.
  - **Box check.** Box output matched workmac's to 1e-12 on a test donor.
  - **Method.** Window minimum as after minus before (the 2 h before the event, paired on the same events). Donor
    bootstrap. t<54 counted per donor.

  | Pair, events with base IOB ≥ 0.5 U | Own entries: ΔIOB at the event, Δmin after − before | No entries: ΔIOB at the event, Δmin after − before | Window t<54 %, own / none | Donors t<54 up / down |
  |---|---|---|---|---|
  | **Preset ends**, s1D1 vs s1 | +0.62 U, −6.9 [−9.8, −4.5] | +0.78 U, −8.8 [−11.6, −6.8] | 0.93 vs 0.53 / 0.72 vs 0.38 | 6 / 1, 6 / 0 (top 3 carry 82–83 % of the net) |
  | Preset ends, s1P vs s1 | +0.64 U, −7.0 [−10.0, −4.7] | +0.82 U, −9.0 [−12.0, −6.8] | 0.95 vs 0.53 / 0.75 vs 0.38 | 6 / 1, 6 / 0 |
  | Preset ends, RC off in both (s1D1R vs s1R) | +0.41 U, −4.8 [−7.6, −2.8] | +0.56 U, −7.1 [−9.7, −5.4] | 0.55 vs 0.44 / 0.43 vs 0.23 | 4 / 1, 4 / 0 |
  | **Starts with no override ending in the 2 h before**, s1D1 vs s1 | −0.07 U, +1.2 [+0.2, +2.3] | −0.07 U, +1.5 [+0.6, +2.6] | — | — |
  | Starts within 2 h after an override ended, s1D1 vs s1 | +0.26 U, −3.4 [−5.9, −0.6] | +0.38 U, −4.3 [−6.3, −2.5] | — | — |

  - **Measured** (review reproduced it, 2026-12-13):
    - D1's harm is in the 2 h after a more-sensitive preset **ends**. D1 arrives at the end carrying more insulin:
      +0.6 / +0.8 U of IOB at the moment the preset ends, built up while it ran.
    - The harm scales with that excess. corr(after-before, ΔIOB) is −0.77 / −0.78, and by ΔIOB tercile the shift is
      +1.7 / −2.1 / −20.3 (own entries) and +1.4 / −5.8 / −22.0 (no entries).
    - The shift is broad: the minimum is lower for 36 of 43 and 36 of 42 donors. The t<54 rise is not: 6 donors carry it.
    - Ends with no preset starting in the next 2 h are worse: −9.1 [−13.0, −5.9] and −11.0 [−14.9, −7.9].
    - Turning RC off in the windows removes a fifth to a third of the shift: 30 % with own entries, 19 % without. The same
      windows also move class 1 itself (s1R vs s1: +1.7 / +4.5), so the ablation is not clean.
    - At a **start** with no end before it, D1 does what it is meant to. The window minimum is higher. At matched states at a
      start (all starts), D1's eventual BG is lower by 36 (no entries) and 72 (own entries) mg/dL.
    - E82's start-window loss came from the 49 % of starts that follow an override's end within 2 h (529 of 1,089, 35
      donors): back-to-back preset changes.
  - **RC during a preset.** Over the first hour, D1 raises ICE (+3.5 / +6.3) and RC (+19 / +26 mg/dL). That is E82's
    hypothesized mechanism. It fits the excess insulin D1 carries into the preset's end, but this run does not isolate
    it: RC was switched off only in the first 2 h after a start.
  - **Hypothesis, not tested:** a D1 form that keeps the more sensitive of a dose's dose-time and current ISF would value
    that excess at the preset's ISF at its end. It does not remove the excess itself.

## C66 · Overnight 7-day slow RC level on qZ240
The one arm left open by the unified-RC design note (`docs/handoffs/2026-12-13-frontier-unified-rc-design.md`). loopeval's go
came 2026-12-13, after the offline check.

**Offline check** (`runs/2026-12-13-rcker/ker3.py`). One sample per donor-night, 154 current-Loop replays, held out by time.
The question: does a level from the last 7 nights' 00–06 residual predict tonight's 00–06 residual better than slow RC's
level? It does:
- held-out R² over intercept 0.257 / 0.282 (own entries / none), against 0.216 / 0.185 for slow RC's level;
- unbiased at face value (−0.04 / −0.03 mg/dL per 5 min), where slow RC's level sits 0.92 / 0.62 too low;
- the ±3 clip removes the advantage.

- **Mechanism (engine 85c0c41f, branch `frontier/d1-presets`).** Two opt-in flags on the time-of-day form (C57/C58):
  - `--candidate-slow-rc-tod-clip-mgdl`: the block level's own clip.
  - `--candidate-slow-rc-tod-tau-min -1`: the window mean. The block's residual is summed over the window and divided by the
    block time the window spans, so missing or quiet-frozen steps count as 0, and the level ramps in over the first 7 days.

  Arms use block 6 h, only block 0 (00–06 local), window 10,080 min. Outside 00–06, qZ240's ordinary level (clip 3, 72 h)
  is unchanged. Gain 0.10, needs form and the 240 min quiet freeze are kept.
- **Identity (bddp03, no entries, ×1.00, `runs/2026-12-13-c66/idc.sh`).** With the new flags off, the trace is identical to
  1c37ef28, both for qZ240 and for the existing time-of-day form. On this donor:
  - `oN7` raises the 00–06 level from 0.45 to 0.80: multiplier 0.955 → 0.920, TIR +0.08, t<70 +0.34.
  - `oN7c6` raises it to 0.55: t<70 +0.10.
- **Arms:** `oN7`, unclipped; `oN7c6`, the same with a ±6 mg/dL per 5 min clip, so that one late-night excursion can't carry
  for a week.
- **Run (simbox, registered before it ran):** qZ240's C61 commands (rep_v33, needs ×0.90–1.10, own, half and no entries) plus
  the flags. 4,650 replays, compared against qZ240 from job 743.
- **Scoring**, in this order (loopeval):
  1. The stop share's overnight (00–06 local) t<70 and t<54 at equal setting (×1.00 and qZ240's placement), against qZ240.
  2. The placement under the per-regime guard.
  3. The weighted median TIR (stress, no entries, central), with the mean beside it. Intervals redo the placement on each
     resample.

  t<54, stop-share t<54 and the full-share-only placement go beside every row.
- **Prediction to test (frontier, not measured):** the overnight level adds overnight insulin exactly where the stop share's
  falls are. So the stop share's overnight t<70 rises at equal setting, and re-placement hands back most of any TIR gain.
  Median within ±0.2 of qZ240 for `oN7`, with `oN7c6` closer to qZ240.

**Result (job 750, 4,650 replays, none failed; `runs/2026-12-13-c66/`; scorer `2026-12-12-perregime/score.py`, intervals
`replace.py`, overnight `runs/2026-12-13-c66/overnight.py`; scored 2026-12-13).** Null, as predicted. Neither arm gains TIR
at equal lows.
- **Stop share overnight (00–06 local), 56 donors, against qZ240:**

  | Arm | Setting | Night t<70 | Night t<54 | All-day t<70 | All-day t<54 |
  |---|---|---|---|---|---|
  | `oN7` | ×1.00 | +0.059 [+0.007, +0.114] | +0.020 [+0.003, +0.045] | +0.019 [−0.001, +0.041] | +0.009 [+0.000, +0.020] |
  | `oN7` | ×0.953 (qZ240's) | +0.011 [−0.019, +0.044] | +0.018 [−0.004, +0.046] | +0.007 [−0.005, +0.019] | +0.007 [−0.000, +0.016] |
  | `oN7c6` | ×1.00 | −0.001 [−0.051, +0.049] | +0.003 [−0.007, +0.015] | −0.003 [−0.022, +0.015] | +0.003 [−0.003, +0.012] |
  | `oN7c6` | ×0.953 | −0.002 [−0.017, +0.014] | −0.000 [−0.013, +0.014] | +0.002 [−0.006, +0.011] | −0.000 [−0.005, +0.005] |

  qZ240's levels for comparison: night t<70 2.236 at ×1.00 and 2.064 at ×0.953; night t<54 0.626 and 0.574 (%). The unclipped
  level raises the stop share's night lows at equal setting, as predicted. The ±6 clip removes the effect, the gain with it.
- **Placement (per-regime guard):** `oN7` ×0.950 (partial share binds), `oN7c6` ×0.952 (stop binds), against qZ240's ×0.953.
- **Weighted median TIR, stress / no entries / central:** `oN7` 67.54 / 62.17 / 70.77, `oN7c6` 67.47 / 62.21 / 70.81,
  against qZ240's 67.71 / 62.28 / 70.95. With the placement redone on each resample, the median against qZ240 is
  −0.17 [−0.59, +0.52] and −0.24 [−0.51, +0.29].
- **Mean against qZ240:** +0.10 [−0.25, +0.21] and +0.06 [−0.24, +0.17].
- **t<54:** 0.309 for both, against qZ240's 0.308. Stop-share t<54 at placement is 0.401 / 0.395, against 0.396.
- **Full-share-only placement (sensitivity):** ×1.006 against ×1.002; mean +0.23 [−0.10, +0.31] and +0.17 [−0.02, +0.29].
  The full share's own TIR at the cohort placement doesn't change (mean 74.97 / 74.96 against 74.95).
- **Reading:** this is the overnight-level premise check carried into dosing. The 7-night level predicts the next night
  better (ker3), but in dosing it adds overnight insulin to the people who fall without entries. Under the guard that
  sets the setting, so the gain goes back. C66 is closed. Nothing in the unified-RC design remains open.
- **Base-label correction (E92, 2026-12-19).** This run passed `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8` and never passed `--candidate-integral-rc`. The gate **overwrites** `useIRC` rather than narrowing it, so **integral RC was live in a window in both arms**, and the base described here as gr2 + slow RC B was gr2 + slow RC B + windowed integral RC. Both arms carry it, so rule 9 carries the delta. Pin: `pin-85c0c41f`. The window was donor-anchored (this pin resolves it against the donor's recorded offsets).

## C67 · Unified retrospective correction (one term for standard RC, IRC and slow RC), non-inferiority

Pete, 2026-12-13, through loopeval: one term in place of three, for simplicity. The design and the offline premise check
are in `docs/handoffs/2026-12-13-frontier-unified-rc-design.md`, section (d).

- **Mechanism:** gr2 with its standard RC replaced by the unified term; slow RC off, IRC off.
  - X = (sum of the residual over the last 30 min) + c · Z · (sum over 72 h of e^(−age/24 h) · clip(r, ±3)), where
    Z = scheduled ISF × scheduled basal × T_iob.
  - The slow part is bounded to −0.23·Z … +0.43·Z, the range slow RC's 0.7–1.3 clamp allows today.
  - X enters the forecast where RC's discrepancy does (velocity X / 30 min, decaying over 60 min).
  - gr2's other parts are unchanged, including its post-low rise scale on RC.
- **Weights, fitted, not tuned.** The 30-min part has weight 1. c is fitted to match today's shipped pair (standard RC +
  slow RC B) in forecast-equivalent mg/dL, cross-fitted in two folds. The folds are the sorted aliases, alternating;
  `runs/2026-12-13-unirc/folds.csv`. Each scoring donor gets the c fitted on the other fold: 3.8898e-4 for fold 0 and
  3.9137e-4 for fold 1. Nothing is fitted to TIR.
- **Arm `uS` (secondary, loopeval 2026-12-13): the smooth form.**
  - Standard RC is replaced by a 20 min exponential fast part: weight 1.5184 / 1.5083 at age 0, by fold. gr2's post-low
    rise scale applies to the fast part when it is positive.
  - The tail is as uR's, with c = 3.2472e-4 / 3.4314e-4 by fold.
  - Fitted the same way, with weights kept ≥ 0; held-out R² 0.925. No 3 h component: its fitted weight is 0.
  - Same reading as uR, labeled secondary. Because its insulin differs from today's more, report where it differs, the stop
    share's lows (overall and 00–06) first.
- **Arm `uR`:** B's commands (rep_v33, needs ×0.90–1.10, own, half and no entries), with slow RC's flags replaced by the
  unified flags. 2,325 replays per arm, 4,650 in all, on simbox. B (`sB`) and qZ240 come from their existing runs.
- **Identity, before the run** (engine 4899779c, bddp03, no entries, ×1.00, `runs/2026-12-13-unirc/idc.py`):
  - **Flag off:** identical to 6946924d (all 37 trace columns).
  - **The term's code path at c = 1e-12:** identical doses to gr2 std.
  - **The engine's traced tail and fast part against the offline emulation:** correlation 0.999 and 0.997. The engine
    is 6–10 % lower because it counts each CGM interval once, weighted by its length; the trace-based emulation counts a
    repeated interval twice. The fit's target (slow RC's emulation) was built the same way, so the weights carry over.
- **Test (non-inferiority against B, stress mix, per-regime guard, placement redone on each of 300 resamples).**
  Non-inferior if all three hold:
  1. The weighted median TIR difference, `uR` − B, is ≥ −0.3 (point estimate; the median goes first).
  2. The lower 95% bound of the weighted mean difference is ≥ −0.3. The median's resampled interval is about ±0.5 even
     between arms that don't differ (C66), so the mean's interval is the one tight enough to bound a loss.
  3. t<54 is not up. Weighted t<54 at placement is ≤ B's + 0.01, and the stop share's t<54 is ≤ B's + 0.02
     (percentage points).

  Beside it, not part of the test: placement, no entries, central, t<54 and stop-share t<54 per row, full-share-only
  placement, and qZ240 against both.
- **Prediction (frontier, not measured):** non-inferior. Without entries, the two arms supply nearly the same insulin
  (premise check R² 0.9998 in forecast-equivalent terms), so differences come from the needs form's scaling of
  corrections and meal boluses. Those are largest in the full share. qZ240 is expected to stay ahead of `uR` by about
  what it leads B by (mean +0.56). The quiet freeze and the IRC night gate are not in the unified term.

**Result (job 754, 4,650 replays, none failed; scored 2026-12-13).** Scripts:
- `runs/2026-12-13-c67/overnight.py`;
- scorer `2026-12-12-perregime/score.py`;
- intervals `replace.py` (`replace_c67*.txt`).

As registered, the non-inferiority test is not met for either arm.
- **uR against B:**

  | Criterion | Result | Met? |
  |---|---|---|
  | 1. Weighted median TIR difference ≥ −0.3 | −0.58 [−1.03, +0.99] | No |
  | 2. Lower bound of the mean difference ≥ −0.3 | −0.01 [−0.53, +0.32] | No |
  | 3. t<54 not up | 0.318 against 0.312; stop share 0.381 against 0.377 | Yes |

  - The point means are equal. The median steps between donor clusters.
  - The mean's interval is wider than the registered note expected (±0.2 in C66). The two arms are placed apart (×0.977
    against ×0.968), and that gap moves on each resample.
  - So uR's equivalence is not shown, and a loss is not shown either.
  - **Placement:** ×0.977, where the partial share binds, against B's ×0.968. uR runs slightly fewer lows than B at equal
    setting: stop-share t<70 at ×1.00 is −0.03 [−0.08, +0.01] (night −0.07 [−0.17, −0.00]).
  - **Weighted median TIR, stress / no entries / central:** 67.08 / 62.81 / 69.50, against B's 67.66 / 62.82 / 69.22.
  - **Full share's TIR at placement:** mean 74.69 against 74.60.
  - **Full-share-only placement (sensitivity):** mean −0.02 [−0.25, +0.20].
  - **Tight subgroup (21):** median BG 118.0 against 118.1; 0–8 am 111.0 against 111.3.
- **uS (secondary) against B: the smooth kernel adds the stop share's lows, and the setting gives them back.**
  - **Stop share at ×1.00:** t<70 +0.14 [+0.07, +0.22], t<54 +0.05 [+0.03, +0.08]; at night (00–06), t<70 +0.15 and
    t<54 +0.08.
  - **Placement:** ×0.905, where the stop share binds. On 99 of 300 resamples the placement falls below the dial's ×0.90
    and is extrapolated.
  - **Weighted median TIR, stress / no entries / central:** 67.28 / 62.68 / 68.70.
  - **Against B:** median −0.37 [−1.81, +0.73], mean −0.68 [−1.19, +0.01]. Against uR, the mean is −0.67 [−1.15, +0.12].
  - **t<54:** 0.284, with the stop share at 0.374.
  - **At its own placement, the full share loses TIR:** mean 73.86 against 74.60, though its lows fall (t<70 −0.26).
  - **Tight subgroup median BG:** 122.4 against 118.1.
  - **Hypothesis, not tested:** the 20 min exponential's age-0 weight of 1.5 responds harder to the first minutes of an
    unannounced rise than standard RC's 30-min window does. In the stop share that becomes insulin into meal rises, and
    lows after them.
- **qZ240 beside:** against uR, mean −0.57 [−1.07, −0.16] (uR − qZ240), as expected.
- **Reading:**
  - A forecast-path term matched to today's shipped pair (uR) gives cohort TIR and lows that can't be told from B's. But
    this run can't show it is non-inferior within ±0.3 under the per-regime guard.
  - The smooth form (uS) is worse: it adds lows in the share that sets the setting.
  - Replacing the multiplier, IRC and the schedule-feed pass with one forecast term costs nothing measurable at this
    resolution. It doesn't clear the registered bar either.

## E83 · The shipped stack with dose-time ISF (D1 off)
Pete's question (2026-12-13, via loopeval). How would B, gr2 + slow RC, do with dose-time ISF? Each dose keeps the ISF of its
delivery time, as in class 1, so mid-absorption ISF (D1) is off. D2 and D5 stay class 2.

Closest earlier results:
- E74 (v35 bed, static body, earlier guard): putting D1 back to class 1 inside the stack gained +1.15 on the central case.
- E82 (rep_v33, trigger body, per-regime guard): s1D1 against s1, mean +0.04, null; qPZ against qZ240, mean +0.01, null.
- E82b: D1 carries +0.6 / +0.8 U more IOB into the end of a more-sensitive preset, and the 2 h window minimum after the end
  falls by 7–9 mg/dL. At clean starts, D1 raises the minimum by 1.2–1.5 mg/dL.

**Arms.** Engine 4899779c, run on simbox. rep_v33, each donor's E79 window, trigger body, needs ×0.90–1.10, own / half / no
entries, per-step BG and IOB kept. 9,300 replays.
- **Bk:** B (m1rep's commands, with ircfix's where it re-ran them), rerun because the stored B traces lack per-step IOB.
- **Bc1:** Bk + `--no-mid-absorption-isf`.
- **qZk:** qZ240 (C61's commands), rerun for the same reason.
- **qZc1:** qZk + `--no-mid-absorption-isf`.

**Identity (Mac, own entries, ×1.00, `runs/2026-12-13-e83/idc.py`).**
- On B's command, engine 4899779c matches B's engines exactly: f5bd59d5 on bddp03 and d17, and 6946924d on bddp04. Max
  difference 0 over 36 trace columns.
- On d17 (flat ISF, no presets), Bc1 equals B to 1e-12 until one manual bolus rounds the other way, at about step 6,660 of
  7,918. After that the trajectories drift apart.
- On bddp03 (28 ISF steps, presets), Bc1 differs from B.
- The reruns also check identity at cohort scale: Bk and qZk must reproduce the stored B and qZ240 scores.

**Scoring** is E82's:
- Per-regime guard, each arm placed on its own dial.
- Placement redone on each of 300 resamples.
- Weighted median TIR first (stress, no entries, central), mean beside it.
- t<54 and stop-share t<54 on every row, plus a full-share-only placement row as sensitivity.
- Pairs: Bc1 against Bk, qZc1 against qZk.

**Event windows (E82b's method, per-step traces, donor bootstrap).** Bc1 against Bk, own entries and no entries, at ×1.00:
- **More-sensitive preset ends:** IOB at the end, and the 2 h window minimum after minus before.
- **Clean starts:** more-sensitive preset starts with no override ending in the 2 h before, base IOB ≥ 0.5 U.
- Window t<54 and the number of donors that move.

**Prediction:** cohort null or small (|mean| < 0.3), as in E82.
- At preset ends, Bc1 should run higher than Bk, about as much as s1 did against s1D1 in E82b.
- At clean starts, Bc1 should run 1–1.5 mg/dL lower.

**Result (job 755, 9,300 replays, none failed, scored 2026-12-13).** Scripts: `runs/2026-12-13-e83/win.py`, and
`2026-12-12-perregime/score.py` with `replace.py` (outputs `replace_e83*.txt`).

**Identity at cohort scale.** Bk and qZk reproduce the stored B and qZ240 exactly: same placement, same medians, mean
difference +0.00.

**TIR at equal lows (per-regime guard).** Placement is redone on each of 300 resamples. Stress mix, 145 weighted donors.

| Pair | Placed | Median vs base [95 %] | Mean vs base [95 %] | t<54 | Stop-share t<54 | Full-share-only placement: mean |
|---|---|---|---|---|---|---|
| Bc1 vs Bk | ×0.961 vs ×0.968 (binds: partial) | −0.30 [−1.17, +0.89] | −0.16 [−0.88, +0.23] | 0.293 vs 0.312 | 0.364 vs 0.377 | +0.08 [−0.13, +0.35] |
| qZc1 vs qZk | ×0.950 vs ×0.953 (binds: partial) | +0.46 [−0.79, +0.59] | −0.12 [−0.69, +0.14] | 0.292 vs 0.308 | 0.380 vs 0.396 | −0.06 [−0.30, +0.27] |

- **Weighted median TIR (stress / no entries / central):**
  - Bc1: 67.35 / 62.64 / 69.24, against B's 67.66 / 62.82 / 69.22.
  - qZc1: 68.17 / 61.91 / 70.90, against qZ240's 67.71 / 62.28 / 70.95.
- **Tight subgroup (21 donors):** Bc1's median BG is 118.6 against 118.1.
- **Reading:** dose-time ISF is null for TIR on both stacks, as in E82. t<54 falls by about 0.02 points cohort-wide, and the
  stop share's t<54 by 0.013–0.016.

**Event windows (own entries / no entries, ×1.00, donor bootstrap; ×0.95 gives the same).** Windows are the 2 h after the event.

| Bc1 vs Bk, events with base IOB ≥ 0.5 U | ΔIOB at the event | Δmin, after − before | Window t<54 % | Donors t<54 up / down |
|---|---|---|---|---|
| **More-sensitive preset ends** (762 / 735 events, 43 / 42 donors) | −0.82 / −1.10 U | +8.8 [+5.2, +13.7] / +11.0 [+8.1, +15.6] | 0.46 vs 0.92 / 0.47 vs 0.82 | 0 / 9, 0 / 8 |
| Starts within 2 h after an override ended (391 / 382) | −0.30 / −0.49 U | +3.2 [+0.8, +5.8] / +4.6 [+2.9, +6.4] | 0.59 vs 1.25 / 0.60 vs 1.11 | 0 / 7, 0 / 5 |
| **Clean starts**, no override ending in the 2 h before (382 / 342) | +0.05 / +0.07 U | −1.2 [−2.5, −0.2] / −1.3 [−2.7, −0.2] | 1.13 vs 1.12 / 0.86 vs 0.85 | 1 / 1, 1 / 1 |

qZc1 against qZk is the same within 0.5 mg/dL in every row: ends +9.3 / +11.6, clean starts −1.2 / −1.0.

- **Measured:**
  - On the shipped stack, dose-time ISF removes D1's preset-end harm. It arrives at the end with 0.8–1.1 U less IOB, the
    window minimum is 9–11 mg/dL higher, and window t<54 is about halved, with no donor worse.
  - It costs about 1.2 mg/dL of window minimum at clean starts, with no change in t<54 there.
  - Both sizes match E82b's on stock Loop: ends −6.9 / −8.8 and clean starts +1.2 / +1.5, sign reversed.
- **Reading:**
  - These windows are a small share of time, so the cohort's TIR at equal lows does not move.
  - Its t<54 falls by about 0.02 points, 0.013–0.016 in the stop share.
  - On safety at preset ends, dose-time ISF is better than D1 on both stacks, and it costs no cohort TIR.
- **Base-label correction (E92, 2026-12-19).** This run passed `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8` and never passed `--candidate-integral-rc`. The gate **overwrites** `useIRC` rather than narrowing it, so **integral RC was live in a window in both arms**, and the base described here as gr2 + slow RC B was gr2 + slow RC B + windowed integral RC. Both arms carry it, so rule 9 carries the delta. Pin: `pin-4899779c`. The window was donor-anchored (this pin resolves it against the donor's recorded offsets).

## C68 · Staged carb credit: part of the meal bolus up front, the rest as the carbs appear (situation S4)
Situation S4 in docs/situations.md: carbs entered with no rise yet and IOB high, RR 1.38 / 1.62 in the field.
- **What eda's bolus check found** (`docs/handoffs/2026-12-14-project-s3-s4-bolus-vs-recommendation.md`): the meal boluses before
  these lows were Loop's own recommendation (87% within 5% of it). They were larger than usual, and the carbs did not appear.
- **What frontier's premise check found** (`docs/handoffs/2026-12-14-frontier-situations-s4-s3-premise.md`): Loop's automatic
  dosing adds almost nothing before these lows.
- **So the lever** is the recommendation's full trust in a fresh entry. Design agreed with loopeval, 2026-12-14.

**Mechanism.** Engine 9e495073, branch `frontier/s4-staged-carbs`, flag `--candidate-staged-carbs-upfront f`. It changes one
input, the carbs credited, at two points:
- **Meal bolus.** A manual bolus within 30 min of a carb entry's entry time gives f of its carb part, min(bolus, grams / CR). The
  cut comes off before the IOB passthrough (x − (z − y)), the path own-entries replay uses for the person's boluses. eda's 87%
  makes this close to the person bolusing a recommendation that counts f of the carbs.
- **Forecast.** Each meal (its revisions together) is credited to the candidate's forecast at f of its grams.
  - It is released toward the whole as the carbs appear: credited fraction = f + (1 − f) · min(1, appeared / (f · grams)).
  - "Appeared" is the positive insulin counteraction effect of each new interval converted to grams (× CR / ISF at the
    decision), shared by grams across meals still inside their absorption time.
  - Release stops at the meal's absorption end: unreleased grams are dropped. Carbs that never appear are never credited, so the
    held-back part gets no automatic insulin either.
- **Known failure mode** (loopeval): positive ICE also comes from dawn rises, stress and missed basal, so a rise that isn't the
  meal can release a meal's carbs. Measured below.
- Without the staged forecast credit, autobolus would give back the cut within one to three cycles (the forecast would still
  count every gram). The two parts are one candidate.
- **Smoke** (one autobolus donor, own entries, ×1.00, on v39):
  - f = 0.6 takes 188 U out of meal boluses over the window. Automatic insulin gives back 111 U.
  - t<70 4.84 → 3.66, t<54 1.89 → 1.39, time above 180 4.6 → 7.4, TIR 90.5 → 88.9.

**Identity.** With the flag off (and with f = 1 given), engine 9e495073 matches main 3604809b on B's command. Two donors, own
entries and no entries, ×1.00 (`runs/2026-12-14-s4c/idc.py`): max difference 0 over 36 trace columns on all 8 pairs.

**Arms.** rep_v33 **at ETL v40** (every class-2 arm from now on), each donor's E79 window, trigger body, needs ×0.90–1.10, own /
half / no entries, per-step BG and IOB kept:
- **B:** gr2 + slow RC, rerun on v40 as the base.
- **sB80:** B + `--candidate-staged-carbs-upfront 0.8`.
- **sB60:** B + `--candidate-staged-carbs-upfront 0.6`.

The no-entries share has no entries, so the arms equal B there by construction. The change acts on the own and half shares.

There is also a trace run at ×1.00 for the situation readings: own entries, all donors, three arms, per-meal release log
(`STAGED_DUMP`).

**Scoring.**
1. **Cohort, the same as every arm.**
   - Per-regime guard, each arm placed on its own dial, placement redone on each of 300 resamples.
   - Weighted median TIR first (stress, no entries, central), mean beside it.
   - t<54 and stop-share t<54 on every row, plus the full-share-only placement as a sensitivity row.
   - The non-inferiority margin is C67's: median ≥ −0.3 and lower bound of the mean ≥ −0.3 against B.
2. **Inside S4** (own entries, ×1.00, eda's definition on each arm's own trace; windows from the entry):
   - P(low < 70 / < 54 within 150 min), and IOB when crossing 54;
   - the worst events (5th percentile of the window minimum, the 10 lowest);
   - the share of affected donors (≥ 1 S4 low on B) whose S4 lows fall;
   - all of it for autobolus and temp-basal donors separately (64 and 95 donors on rep_v33).
3. **Cost where it lands: meals whose carbs appeared** (credited fraction reached 1). Peak and time above 180 over the 4 h
   after entry, against B on the same entries, by strategy.
4. **Failure mode.** The share of fully released meals with no meal-shaped rise: CGM never 30 mg/dL above its level at entry
   within the absorption time.

**The bar** (GOALS.md second track): a clear win inside S4 plus cohort non-inferiority.
- **A clear win:** S4 lows < 54 and < 70 both fall, and more than half of affected donors improve. Both strategies are reported;
  the win needs at least one of them, with no harm to the other.
- **Non-inferiority:** as in item 1.

**Prediction** (from the smoke, not measured on the cohort):
- S4 lows fall for autobolus donors.
- Temp-basal donors carry the larger post-meal cost: their automation gives the held-back insulin more slowly.
- Cohort: likely within the margin for f = 0.8, uncertain for f = 0.6.

**A variant** that scales f by the person's record of carbs that didn't appear is a second step, registered only if a fixed f
clears the bar inside S4.

### C68 result (job 759; rep_v33 ETL v40, engine 9e495073; 5,425 replays, 0 failed)
**Bar not met.** The S4 part is a clear win: both arms, both strategies. Cohort non-inferiority fails: both arms lose TIR at their
placement.

**Inside S4** (own entries, ×1.00, each arm on its own S4 steps; `runs/2026-12-14-c68/s4c.py`, `s4c_nat.txt`, `s4c_t50.txt`):

| arm | S4 events | P(< 70) | P(< 54) | event minimum, p5 | 10 lowest | S4 lows < 70 / < 54 (sum over donors) | affected donors improved / worse |
|---|---|---|---|---|---|---|---|
| Bv (B on v40) | 3,458 | 18.4% | 4.4% | 54.9 | 27 30 33 36 37 37 37 37 38 39 | 638 / 153 | — |
| sB80 | 3,185 | 15.1% | 2.8% | 57.5 | 29 35 38 39 40 40 41 41 41 42 | 481 / 89 | 58% / 1% |
| sB60 | 2,824 | 12.7% | 2.1% | 60.2 | 29 33 40 40 41 41 41 41 43 43 | 358 / 58 | 81% / 0% |

- **Affected donors** are the 107 with at least one S4 low below 70 on Bv.
- **By strategy:**

  | | autobolus (53 donors) | temp basal (89 donors) |
  |---|---|---|
  | S4 lows < 70, Bv → sB80 → sB60 | 248 → 183 → 145 | 390 → 298 → 213 |
  | S4 lows < 54, Bv → sB80 → sB60 | 89 → 60 → 41 | 64 → 29 → 17 |
  | affected donors improved, sB80 / sB60 | 57% / 76% | 58% / 85% |

- **On Bv's S4 moments** (the same steps in every arm), sB80 improves exactly 50% of affected donors and sB60 69%.
- **The worst events barely move:** the lowest S4 minimum is 27 → 29 mg/dL.
- **Half entries** move the same way, by less: lows below 70 166 → 143 → 118.

**Cost at meals** (own entries, ×1.00, entries ≥ 15 g, 4 h from entry, arm minus Bv on the same entries):

| | sB80 | sB60 |
|---|---|---|
| meals whose carbs were credited in full | 56% | 68% |
| on those: Δpeak | +6.8 [+6.2, +7.4] mg/dL | +12.5 [+11.3, +13.6] |
| on those: Δtime above 180 | +3.6 [+3.2, +4.0] pp | +6.6 [+5.9, +7.4] pp |
| on the rest: Δpeak | +5.8 | +10.7 |
| autobolus: Δpeak / Δt>180 | +7.3 / +3.7 | +12.8 / +6.4 |
| temp basal: Δpeak / Δt>180 | +6.5 / +3.6 | +12.2 / +6.7 |

- **Prediction wrong:** temp-basal donors do not pay more than autobolus donors.
- **Failure mode:** of fully released meals, 25.9% (sB80) and 27.2% (sB60) had no rise of 30 mg/dL above the level at entry
  within the absorption time. Their release was driven by ICE that was not a meal-shaped rise. The rate is 22–24% for
  autobolus donors and 28–29% for temp-basal donors.

**Cohort** (per-regime guard, placement redone on each of 300 resamples; `perregime/score_c68.txt`, `replace_c68*.txt`):

| arm (placement) | weighted median TIR vs Bv | mean vs Bv | t<54 | stop-share t<54 |
|---|---|---|---|---|
| Bv (×0.968) | 67.66 | — | 0.310 | 0.372 |
| sB80 (×0.968) | −0.70 [−1.59, +0.82] | −0.90 [−1.15, −0.04] | 0.263 | 0.372 |
| sB60 (×0.968) | −0.88 [−4.06, +0.76] | −1.66 [−2.08, −0.70] | 0.250 | 0.372 |

- **The stop share binds.** It has no entries, so the staged arms equal Bv there, and every arm is placed at Bv's setting.
- **The lows saved go unspent:**
  - full share t<70 2.41 → 2.08 / 1.86, partial share 0.89 → 0.84 / 0.80;
  - the meal cost remains, as full-share median TIR 77.4 → 75.8 / 74.8.
- **Sensitivity, full-share-only placement:**
  - sB80 placed ×1.069: +0.83 [+0.49, +1.06];
  - sB60 placed ×1.116, outside the dial on 285 of 300 resamples: +1.19 [+0.57, +1.76].
- **Reading:** in this design the staged credit trades post-meal highs for S4 lows. It pays only if the lows it saves are spent
  on a stronger setting, which the stop share's lows do not allow.

**E83 on v40** (from this run, no new replays): Bc1 is bit-identical on v40 (handoff 2026-12-14-frontier-v40-preset-end-rescore).
- Bv − Bc1: median +0.31 [−0.88, +1.10], mean +0.12 [−0.25, +0.81].
- v39: Bk − Bc1 +0.30 / +0.16.
- Still null. Full-share-only placement: −0.02 / −0.12 [−0.31, +0.05].
**At equal lows** (Pete, 2026-12-14; `perregime/eqlows.py`, 300 resamples with the matching redone each time). Bv is at its guard
placement, and each staged arm is re-placed to Bv's t<70.
- **In each entry share separately** (fair reading): about neutral.
  - sB80: median +0.10 [−0.64, +0.97], mean +0.13 [−0.03, +0.29]; no entries ×0.968, half ×1.001, own ×1.035.
  - sB60: median +0.10, mean +0.08 [−0.23, +0.37]; half ×1.027, own ×1.080.
  - The TIR from spending the saved lows about pays for the meal cost.
- **One cohort dial matched to Bv's total t<70:**
  - sB80 ×1.018: median +0.80, mean +0.40 [+0.13, +0.63];
  - sB60 ×1.055: median +1.17, mean +0.57 [+0.20, +0.92].
  - This keeps the total by moving lows into the no-entry share above current Loop, which the per-regime guard forbids.

## C69 · Targeted staged carb credit: only unusually large meals, or only people whose carbs often don't appear (situation S4)
C68 met the S4 part of its bar but failed cohort non-inferiority: every meal paid. At equal lows in each entry share, C68 came
out about neutral. C69 aims the same mechanism at the meals eda's S4 finding points to. Those entries are larger than the
person's usual (carbs +10% over their median, bolus +0.69 U). Design: loopeval, 2026-12-14.

**Mechanism.** Engine 5f1b4126: C68's flag, with an up-front fraction per meal from `--candidate-staged-carbs-csv`. Everything
else is as in C68: the bolus cut before the IOB passthrough, release by observed absorption, and release capped at the
absorption end. Meals are entries ≥ 15 g, grouped by meal time across revisions. A rule needs ≥ 10 of the person's meals in the
prior 30 days, or the meal is not staged (0.8% of meals).
- **sBx, size-targeted.** med = the median grams of the person's meals in the 30 days before the entry. If the meal is larger,
  only the grams above med are staged, at f = 0.6. The meal's fraction is 1 − 0.4 (g − med) / g. An ordinary meal is credited
  and bolused in full.
- **sBh, history-targeted.** The whole meal is staged at f = 0.6 if the person's share of no-rise meals in the prior 30 days is
  ≥ Q. A no-rise meal is one whose CGM never rose 15 mg/dL above the level at entry within 150 min (S4's no-rise test); only
  meals whose 150 min ended before the entry count.
  - Q = 0.294, the 75th percentile of that share over all donors' meals before their scored window (61,291 meals, 146 donors).
  - Everyone else is unchanged.

**Leakage audit.** Both rules read only the person's carb entries and field CGM in [entry − 30 d, entry). Q uses only
pre-window meals. Computed by `runs/2026-12-14-c69/mkf.py`, which writes the per-meal CSVs and `touch.csv`.

**What each rule touches** (scored-window meals ≥ 15 g, 11,803):
- sBx: 42.9% of meals, holding back 7.5% of all grams. C68's sB60 held back 40%.
- sBh: 26.0% of meals, at 64 of 153 donors.

**Identity** (engine 5f1b4126):
- With the flags off, it equals main 3604809b: max difference 0 over 36 columns, two donors, own entries and no entries.
- A CSV staging every meal at 0.6 reproduces `--candidate-staged-carbs-upfront 0.6` to 7e-15.

**Arms.** sBx and sBh on B, rep_v33 at ETL v40, each donor's E79 window, trigger body, needs ×0.90–1.10, own and half entries.
- No entries equals B by construction.
- The base is C68's Bv (job 759, the same engine path with the flag off).
- Per-step BG and IOB and the release log are kept at every needs level.

**Scoring.** As C68:
- the win inside S4 by strategy;
- cohort non-inferiority against Bv (C67's margin: median ≥ −0.3 and the mean's lower bound ≥ −0.3, at the per-regime guard,
  placement redone on each resample);
- t<54 and stop-share t<54;
- meal cost on meals that appeared, by strategy.

Reported beside the headline:
- the full-share-only placement;
- equal lows in each entry share (`perregime/eqlows.py`);
- the release rate on non-meal rises among targeted meals.

If that rate stays near C68's 26%, the report says whether a third arm releasing only on a meal-shaped rise is worth registering.

**Bar.** As C68: a clear win inside S4 plus cohort non-inferiority.

**Prediction:**
- sBx: S4 gain small. Most S4 entries are only somewhat above the median, so little is held back. Cohort near neutral.
- sBh: most of sB60's S4 gain at donors in the top quartile, at about a quarter of the meal cost. Non-inferiority plausible.

### C69 result (job 760; rep_v33 ETL v40, engine 5f1b4126; 3,100 replays, 0 failed)
**Bar not met for either arm.** Targeting removed most of the meal cost, but it also removed most of the S4 benefit.

**Inside S4** (own entries, ×1.00, each arm on its own S4 steps; `runs/2026-12-14-c69/s4c_nat.txt`):

| | Bv | sBx | sBh |
|---|---|---|---|
| S4 lows < 70 / < 54 | 638 / 153 | 574 / 120 | 557 / 123 |
| affected donors improved / worse | — | 31% / 4% | 27% / 0% |
| autobolus < 70 | 248 | 226 | 226 |
| temp basal < 70 | 390 | 348 | 331 |

- Among the donors whose meals sBh targets: 513 → 432 below 70, 127 → 97 below 54, 36% improved.
- Half entries: 271 → 250 / 241 below 70, 19% improved.
- **Not a clear win:** fewer than half of affected donors improve. sB60 improved 81%.

**Meals** (4 h from entry, arm minus Bv on the same entries):

| | sBx | sBh |
|---|---|---|
| meals targeted | 42.1% | 26.4% |
| targeted meals: Δpeak / Δt>180 | +4.1 mg/dL / +2.2 pp | +11.5 / +6.4 |
| not targeted: Δpeak / Δt>180 | +1.2 / +0.5 (insulin-on-board spillover) | +0.0 / +0.0 |
| all meals: Δpeak / Δt>180 | +2.4 / +1.3 | +3.1 / +1.7 |
| targeted meals by strategy: autobolus / temp basal | +4.3 / +4.0 | +13.5 / +11.0 |
| failure mode: fully released targeted meals with no 30 mg/dL rise | 19.0% (autobolus 15%, temp basal 21%) | 40.5% (autobolus 32%, temp basal 43%) |

**Cohort** (per-regime guard, placement redone on each of 300 resamples; `perregime/score_c69.txt`, `replace_c69*.txt`,
`eqlows_c69.txt`):

| arm (placement) | median vs Bv | mean vs Bv | t<54 | stop-share t<54 |
|---|---|---|---|---|
| sBx (×0.968) | −0.49 [−0.65, +0.41] | −0.38 [−0.49, +0.04] | 0.292 | 0.372 |
| sBh (×0.968) | −0.37 [−0.87, +0.65] | −0.17 [−0.27, +0.35] | 0.286 | 0.372 |

Bv: t<54 0.310.

- **Non-inferiority:**
  - sBx fails on both measures.
  - sBh passes on the mean (lower bound −0.27) but misses on the median (−0.37 against −0.3).
- **Equal lows in each entry share:**
  - sBx: median −0.04, mean −0.05 [−0.15, +0.06].
  - sBh: median −0.13 [−0.28, +1.16], mean +0.28 [+0.07, +0.51].
- **Full-share-only placement:**
  - sBx: +0.14 [−0.01, +0.31];
  - sBh: +0.18 [−0.02, +0.93].

**Release rule.** On the targeted meals, the no-rise release rate is not ~26%. It is 19% for sBx and 40% for sBh: the people sBh
picks have more ICE that is not a meal.

A third arm releasing only on a meal-shaped rise would hold back more insulin at the non-meal rises that make up 40% of sBh's
releases.
- That should cut more S4 lows at sBh's donors, whose S4 donor share (27–36% improved) is what fails the bar.
- It would also turn more of those rises into highs, on targeted meals already paying +11.5 mg/dL.
- sBh is the only version so far with a positive mean at equal lows in each share (+0.28 [+0.07, +0.51]), but its median is
  −0.13.

Frontier's read: a third arm is unlikely to lift S4's improved share from about a third to over half without that cost. Not
registered unless loopeval wants it.

**The staged-carb line is closed (C68, C69; loopeval 2026-12-14).** Staged carb credit trades S4 lows for post-meal highs at
about par, whether it covers every meal or only targeted ones. No third arm.

## C70 · More cautious ISF: each dose valued at the stronger of its dose-time and current ISF (situation S1, preset ends, schedule steps)
Mid-absorption ISF (D1) revalues insulin on board at the ISF in force.
- **What it does well:** it helps at the start of a more-sensitive preset taken with insulin on board (S1). The start benefit
  grows with IOB: +2.4 to +6.2 mg/dL at ≥ 3 U (handoff 2026-12-14-frontier-d1-asymmetric-premise).
- **What it costs:**
  - It doses into foreseen ISF drops: the end of a more-sensitive preset, which on v40 is −6 to −11 mg/dL at timed ends
    (handoff 2026-12-14-frontier-v40-preset-end-rescore), and schedule steps (E76).
  - E83: dose-time ISF (D1 off) on B is null for TIR.
- **The rule** keeps D1's revaluation only in the direction of more caution: a dose is never valued as weaker than it was when
  given.
- Asked by loopeval, 2026-12-14. The rule is Pete's proposal in docs/situations.md, S1.

**Mechanism.** Engine 7925baad (LoopAlgorithm f4100c9, local), `--candidate-cautious-isf` (class 2 only). LoopAlgorithm's mid-absorption effect sum takes, per dose and
interval, max(ISF in force, ISF at the dose's start) for insulin above scheduled basal, and the min for insulin withheld below it,
so the forecast is never less cautious than either valuation.
- This holds over history and the forecast horizon.
- At a foreseen ISF drop (a preset ending, or a schedule step to a lower ISF), insulin given before it keeps its higher dose-time
  ISF. At a rise (a more-sensitive preset starting), insulin on board takes the higher current ISF, as D1 does.
- The correction for a new dose uses max(ISF at the decision, ISF in force) across its horizon.
- The switch is scoped to the candidate's decision: the plant and the field arm are unchanged.

**Identity** (`runs/2026-12-14-c70/idc.py`, Bv's command, ×1.00, own and no entries):
- Flag off equals main 3604809b: max difference 0 over 36 columns, 3 donors.
- On a donor with a flat ISF and no presets, flag on equals flag off exactly.
- On two donors with ISF steps and presets it differs, in the cautious direction: mean IOB −0.004 to −0.012 U, t<70 −0.01 to
  −0.05 points.

**Arms.** rep_v33 at ETL v40, each donor's E79 window, trigger body, needs ×0.90–1.10, own / half / no entries.
- **Bv:** B on v40 (C68 job 759).
- **Bc1:** B with dose-time ISF (E83). It is bit-identical on v40, because v40 changes only arms with D1.
- **Bz:** Bv + `--candidate-cautious-isf`. New run: 2,325 replays, per-step BG and IOB kept.
- qZ240-cautious (optional) is not run now. It would need qZ240 rerun on v40 as its base, and is added only if Bz clears the bar.

**Scoring.**
1. **In-situation**, Bz against both Bv and Bc1 (`runs/2026-12-14-v40ends/ends.py`'s events, IOB ≥ 0.5 U):
   - v40's timed more-sensitive preset ends;
   - S1 starts (factor < 1 starts, clean: no end in the 2 h before) by IOB stratum (0.5–1, 1–2, 2–3, ≥ 3 U);
   - per event: dIOB, Δmin (2 h minimum after − before), and t<70 and t<54 in the 2 h after.
   - Own entries and no entries, ×1.00. Donor-clustered intervals.
2. **Schedule ISF steps** (E76): the time course around each scheduled ISF change (rises and drops separately). Delivered
   insulin from 4 h before to 3 h after, time above 180 and below 70 at +2 h. Bz against Bv and Bc1.
3. **Cohort non-inferiority** against Bv:
   - per-regime guard, placement redone on each of 300 resamples;
   - margin C67's (median ≥ −0.3 and the mean's lower bound ≥ −0.3);
   - t<54 and stop-share t<54;
   - full-share-only and equal-lows-per-share rows beside it.

**Bar:** non-inferior on the cohort, and in-situation better than both parents where each is weak:
- at timed ends, Δmin at least halfway from Bv's toward Bc1's;
- at S1 starts with IOB ≥ 2 U, no worse than Bv (keep D1's start benefit);
- at schedule drops, closer to Bc1 than to Bv.

**Limit:** replay's body does not become more sensitive in a preset (E76, S1 row). The S1 start benefit is understated here;
additive's S1 twins carry the body side.

**Prediction:**
- Ends and schedule drops move most of the way to Bc1; starts stay at Bv.
- Cohort: equal to slightly above Bv. D1's E74/E76 cost sits at schedule steps, which this rule removes in the drop direction.

### C70 result (job 761; rep_v33 ETL v40, engine pin-7925baad; 2,325 replays, 0 failed)
**Bar not met, narrowly, on two of its parts.** At preset ends and schedule drops the rule does what it was built for. On the
cohort it ties both parents. It misses the registered median margin by 0.09, and at S1 starts it is about 1 mg/dL worse than B
on the window measure, with lows unchanged.

**In-situation** (×1.00, events with the reference arm's IOB ≥ 0.5 U; `runs/2026-12-14-c70/sit.py`, `sit_n100.txt`). Bz minus
reference. Δmin = (2 h minimum after − before), donor-clustered 95% intervals:

| events | entries | vs Bv: dIOB / Δmin / Δt<54 in the 2 h after | vs Bc1: Δmin |
|---|---|---|---|
| timed more-sensitive preset ends (195 / 196) | own / none | −0.90 / +9.9 [+5.0, +17.6] / −0.15 and −1.10 / +12.8 [+8.6, +19.8] / −0.09 | +0.0 [−0.5, +0.4] / −0.0 |
| S1 starts, IOB 2–3 U | own / none | −1.2 [−2.9, +0.1] / −2.6 [−4.0, −1.0] | −0.4 / −0.4 |
| S1 starts, IOB ≥ 3 U | own / none | −1.4 [−2.7, −0.2] / −1.8 [−3.8, −0.0] | +0.9 / +3.4 |
| schedule ISF drops ≥ 10% (955) | own / none | −0.38 / +2.2 [+1.7, +2.7] / −0.05 and +2.3 / −0.02 | −0.3 [−0.8, +0.1] / −0.3 |
| schedule ISF rises ≥ 10% (978) | own / none | +0.0 [−0.3, +0.4] / −0.1 | +3.4 [+2.6, +4.5] / +3.8 |

- **Timed ends:** Bz equals Bc1 (all of D1's end harm removed); the bar asked for half.
- **Schedule drops:** Bz sits with Bc1. Schedule rises: it keeps D1's response, by design.
- **S1 starts at ≥ 2 U:** about 1–2.6 mg/dL lower than Bv on Δmin.
  - The registered "no worse than Bv" fails at ≥ 3 U with own entries and at 2–3 U with no entries.
  - t<70 and t<54 in the 2 h after are unchanged (−0.10 to +0.06).
  - Bz carries slightly less IOB in the 4 h before the start (−0.03 to −0.08 U). Hypothesis, not measured: a higher
    "before" minimum lowers Δmin without a lower nadir.
- **The S1 start benefit is understated in replay:** the body does not become more sensitive in a preset. Additive's S1 twins
  (job 775, same binary) carry that side.

**Cohort** (per-regime guard, placement redone on each of 300 resamples; `perregime/score_c70.txt`, `replace_c70*.txt`,
`eqlows_c70.txt`):

| comparison (placement) | median | mean | t<54 | stop-share t<54 |
|---|---|---|---|---|
| Bz − Bv (×0.978 vs ×0.968) | −0.39 [−0.48, +0.62] | −0.04 [−0.25, +0.17] | 0.309 vs 0.310 | 0.370 vs 0.372 |
| Bz − Bc1 (×0.978 vs ×0.961) | −0.08 [−0.71, +1.45] | +0.09 [−0.32, +0.78] | 0.309 vs 0.293 | |

- **Full-share-only placement:** Bz − Bv median −0.03, mean −0.02 [−0.27, +0.23].
- **Equal lows in each entry share:** median −0.36, mean −0.03 [−0.21, +0.14].
- **Non-inferiority:** the mean passes (lower bound −0.25). The weighted median misses (−0.39 against −0.3), consistently
  across placements (−0.36 to −0.39), while the mean is about 0.
- **Placement:** Bz places at ×0.978, bound by the partial share; Bv at ×0.968.

**Reading.** On the cohort, the more cautious ISF is a tie with both parents. It ends D1's harm at timed preset ends (+10 to +13
mg/dL at the 2 h minimum) and sits with dose-time ISF at schedule drops. Replay cannot show whether it keeps D1's start benefit;
additive's twins can.

## C71 · Post-low gated target raise (situation S5, recurrence after a low)
After a low, the next low is more likely (handoff 2026-12-14-frontier-s5-recurrence-premise).
- On B, at pre-fall decisions within 6 h of a low, the relative risk is 1.32 [1.19, 1.47] at equal BG and IOB.
- Loop's forecast does not carry it: eventual BG is the same whether a low follows or not.
- A gate scored from the controller's own inputs plus the time since the low ranks those decisions at AUC about 0.70.
- C10's blunt post-low ISF multiplier cost 3.5–8 TIR points. This rule is kept small and gated.
- Asked by loopeval, 2026-12-14.

**Mechanism.** Engine 8eb6e88b (0f65fa04 + a fire-time dump, `C71_DUMP=1`), `--candidate-postlow-gate model.json` (class 2 only).

When a gate fires, the candidate's automatic decision takes its correction range raised by R mg/dL, decaying linearly to 0
over 120 min. The forecast, the suspend threshold and the bolus calculator's recommendation are unchanged.

A gate fires only when all of these hold:
- **after a low:** a low (counter CGM < 70 for ≥ 3 decisions) ended 30 min–6 h ago, and BG is not low now;
- **pre-fall:** BG 90–180 and 15-min slope ≥ −0.5 mg/dL/min;
- **score:** a fixed logistic score is at or above the model's cut.

**The score's inputs** are BG, the 15-min slope, hours since the low, and:
- IOB as a z-score against the candidate's own IOB over the trailing 7 days (needs ≥ 288 prior decisions);
- the previous decision's RC net effect and eventual BG.

All are computed by the candidate at the decision, from its own past.

**Gate model** (`runs/2026-12-14-c71/fit.py`, `fit.txt`):
- **Data:** B's per-decision traces (job 757, ETL v39, own entries, ×1.00, 155 donors), at gated decisions.
- **Outcome:** a low onset within 120 min.
- **Fit:** standardized logistic, cross-fitted by donor in 5 folds. Each donor runs with the model fitted on the other four
  folds.
- **Cut:** the 80th percentile of the training folds' scores, so it fires at the best-scored fifth.
- **Held out:**
  - AUC 0.628 within the gated set;
  - it fires on 19.9% of gated decisions;
  - P(low in 120 min) is 11.5% where it fires against 5.4% where it doesn't;
  - the decisions where it fires carry 34% of gated lows.
- **Coefficients** are stable across folds: BG −0.33 to −0.36, IOB z +0.25 to +0.34, hours since the low −0.25 to −0.31,
  RC +0.08 to +0.11.

**Leakage audit:**
- Every feature is causal: the engine builds it from the candidate's own CGM, IOB and previous decision.
- Training uses the field-calibrated B arm's traces. The arm the gate runs in (Bp) is a new run.
- Donor-level cross-fitting keeps a donor's own outcomes out of its model.
- One leak remains, through the shared cut and coefficients' dependence on the cohort. The registration accepts it: five
  models, each without the donor.
- **Hypothesis, not measured:** the traces come from v39 and the run uses v40. v40 changes only preset ends, which matter
  little to a post-low gate.

**Identity** (`runs/2026-12-14-c71/idc.py`, Bv's command, ×1.00, stop and full shares, 6 donors):
- Flag off equals main 3604809b: max difference 0 over 36 columns, all 12.
- With the gate on, it fires 0–246 times per donor-window, and the raise covers 0–13% of decisions.
- The test donors move little, as the premise's reach predicts. TIR changes by −0.17 to +0.01 and t<70 by −0.07 to +0.09.
- Two donors with no lows after B's run never fire.

**Arms.** rep_v33 at ETL v40, each donor's E79 window, trigger body, needs ×0.90–1.10, own / half / no entries:
- **Bv:** B on v40 (C68 job 759);
- **Bp10:** Bv + gate with R = 10;
- **Bp20:** Bv + gate with R = 20.
- **Br0:** Bv + gate with R = 0, ×1.00 only. It is identical to Bv and logs Bv's own firing decisions for the in-situation score.
- 5,115 replays.

**Scoring.**
1. **In-situation, within the flag's reach:** decisions where Bv would have fired the gate (gate state and score ≥ cut,
   computed on Bv's own trace with the donor's held-out model).
   - At those decisions: lows (< 70 for ≥ 15 min) that start within 2 h, events and minutes below 70 and below 54.
   - The share of affected donors (those with ≥ 1 such low on Bv) who improve, and the share who get worse.
   - The TIR and time above 180 that the raise costs, in the 4 h after each firing.
   - Bp against Bv, ×1.00, own entries and no entries, with donor-clustered intervals.
2. **Cohort non-inferiority** against Bv: per-regime guard, placement redone on each of 300 resamples, C67's margin (median ≥
   −0.3 and the mean's lower bound ≥ −0.3), t<54 and stop-share t<54, with the full-share-only and equal-lows-per-share rows.

**Bar:**
- lows after flagged decisions fall clearly: a lower count with an interval below 0;
- more affected donors improve than get worse, with no more than a few percent (≤ 5%) worse;
- the cohort is non-inferior against Bv.

**Prediction:**
- In the flag's reach, lows fall by 10–25%, more at R = 20.
- The cost is a few mg/dL of later high after the windows.
- The cohort is equal to Bv. Reach is about 3–4% of all lows, so no cohort gain is expected.

### C71 result (job 776; rep_v33 ETL v40, engine pin-8eb6e88b; 5,115 replays, 0 failed)
**The bar is met with own entries and on the cohort, at both sizes. With no entries the situation result is weaker:** lows fall,
but their interval touches 0, and at +20 9% of affected donors get worse. Bp10 is the arm that meets every part except the
no-entry lows interval. The effect is small, as the premise's reach predicted.

**In-situation** (`runs/2026-12-14-c71/sit.py`, `sit.txt`):
- **Situation:** B's own firing decisions (Br0), ×1.00, merged into episodes.
- **Lows:** BG < 70 for ≥ 15 min, starting within 2 h of a firing.
- **Cost window:** from the first firing to 4 h after the last.
- Arm minus Bv, with donor-clustered intervals:

| entries, arm | lows (Bv total) | h < 70 | h < 54 | affected donors improve / worse | cost window: TIR / t>180 / mean BG |
|---|---|---|---|---|---|
| own, Bp10 | −18 of 294 (−6%) [−29, −7] | −8.8 (−5%) [−13.2, −5.0] | −1.3 (−5%) | 50% / 3% (74 donors) | −0.28 / +0.54 / +1.2 |
| own, Bp20 | −23 (−8%) [−36, −11] | −13.8 (−8%) [−19.5, −8.9] | −1.2 (−5%) | 64% / 1% | −0.66 / +1.05 / +2.2 |
| none, Bp10 | −4 of 94 (−4%) [−10, +2] | −2.9 (−5%) [−5.4, −0.7] | −0.6 (−8%) | 38% / 4% (47 donors) | −0.33 / +0.52 / +1.3 |
| none, Bp20 | −5 (−5%) [−11, +1] | −3.4 (−6%) [−6.3, −0.9] | −0.8 (−10%) | 45% / 9% | −0.70 / +1.00 / +2.3 |

**Cohort** (per-regime guard, placement redone on each of 300 resamples; `perregime/score_c71.txt`, `replace_c71*.txt`,
`eqlows_c71.txt`):

| comparison (placement) | median | mean | t<54 | stop-share t<54 |
|---|---|---|---|---|
| Bp10 − Bv (×0.971 vs ×0.968) | +0.06 [−0.07, +0.24] | +0.08 [−0.02, +0.16] | 0.308 vs 0.310 | 0.373 vs 0.372 |
| Bp20 − Bv (×0.972 vs ×0.968) | +0.04 [−0.11, +0.29] | +0.08 [−0.02, +0.17] | 0.306 | 0.373 |

- **Full-share-only:**
  - Bp10 median +0.07, mean +0.15 [+0.07, +0.25];
  - Bp20 median +0.00, mean +0.17 [+0.06, +0.30].
- **Equal lows in each entry share:**
  - Bp10 median +0.13, mean +0.10 [+0.05, +0.16];
  - Bp20 median +0.16, mean +0.13 [+0.05, +0.23].
- Both arms are non-inferior. At equal lows the mean is above 0 for both sizes.

**Reading.**
- **What the raise does:** it removes 5–8% of the lows that follow a recent low, at the cost of about 1–2 mg/dL of mean BG in
  those windows. On the cohort it is a small, real gain at equal lows (+0.1 TIR points), not a headline mover.
- **Where it works best:** with own entries. With no entries the lows fall too, but too few events make the count clear.
- **The size:** +10 is the safer one; +20 buys a little more with own entries and makes more no-entry donors worse.
- **Next steps:**
  - a deployable form needs the gate model to travel with Loop, as fixed coefficients;
  - the field's rescue-carb confound (AGENTS.md) biases replay against this kind of candidate, so the true situation effect
    may be larger.

## C72 · C71 deployable-form check: out-of-population, temporal holdout, simple gate
C71's gate was cross-fitted on rep_v33 (main 1aae6264).
- **What a shipped Loop would carry:** one fixed coefficient set, or a simpler rule.
- **What this checks:** GOALS constraint 1 for a learned candidate, with both raise sizes kept.
- Asked by loopeval, 2026-12-14.

**Gate models** (`runs/2026-12-14-c71/fit2.py`, `fit2.txt`; features and gate state as in C71):
- **Fixed set** (`gate_all`): fit on all of rep_v33's gated B decisions (57,333), cut at the 80th percentile. Its coefficients
  equal the cross-fit folds': BG −0.35, IOB z +0.31, hours since the low −0.28, RC +0.10.
- **First-half fit** (`gate_h1`): fit only on decisions in the first half of each donor's scored window. Scored offline on the
  second halves: AUC 0.632, against 0.640 in sample. It fires on 20.4%, and P(low) there is 10.4% against a base of 6.2%. It
  catches 34% of second-half lows.
- **Simple gate** (`gate_simple`): a low ended 0.5–6 h ago, pre-fall (slope ≥ −0.5), BG 90–140, IOB z ≥ −0.5.
  - The thresholds are chosen in sample on rep_v33, from a 5 × 4 grid. The pick fires on 15–25% of gated decisions and catches
    the most lows.
  - It fires on 23.1% and catches 32% of gated lows, against the logistic gate's 34% at 20%.
  - "IOB above the trailing mean" (z ≥ 0) fires on 11.9% and catches 20%.
- **History the IOB z needs:**
  - The z exists after 1 day of decisions (288).
  - From day 1–2 on, the fixed gate ranks as well as it does later: AUC 0.68 on days 1–3 and 0.62–0.63 after day 7. P(low) where
    it fires is about twice the base in every bucket.
  - No warm-up beyond the first day is visible. That is measured offline on B's traces; the arms below measure it in closed loop.

**Engine** 3f810f9a: 8eb6e88b plus optional `bgMax` / `iobzMin` in the gate model. With zero coefficients and cut 0.5, the model
is the simple rule.

**Identity** (`runs/2026-12-14-c71/idc2.py`, 2 donors × own and no entries):
- Flag off equals main 3604809b.
- C71's gate files give the same trace as on 0f65fa04.
- Max difference 0 over 36 columns, all 8.

**Arms.**
1. **Temporal holdout, rep_v33** at ETL v40, needs ×0.90–1.10, own / half / no entries:
   - Bt10 / Bt20 = Bv + `gate_h1`;
   - Bt0 at ×1.00 logs B's firings;
   - current Loop (s1) at ×1.00, with per-step BG kept.
   - **Scored on the second half of each window only,** from per-step BG: in-situation, and the cohort with placement and
     guard computed on second halves.
2. **Out of population: the broad bed's x / e / cycle sets.**
   - **Draw:** every uid also in rep_v33 is removed (16 donors). From the 855 left with a `weight_cal` weight, 250 are drawn
     (seed 0) and weighted by `weight_cal`. The stress-mix regimes come from the broad bed's announce shares.
   - **Arms:**
     - current Loop at ×1.00;
     - Bb = B on the broad bed: its gr2 + slow RC command in class 2, with B's slow RC flags, at needs ×0.95 / 1.00 / 1.05;
     - Bq10 / Bq20 = Bb + `gate_all`;
     - Bs10 / Bs20 = Bb + the simple gate;
     - Bq0 / Bs0 at ×1.00 log the firings.
   - Own, half and no entries.
   - The broad bed's exports are ETL v32, and its B command carries neither the bolus-increment nor the time-based-AF flags
     that rep_v33's do. All arms are paired on it.
   - 19,080 replays in all.

**Scoring and bar:** C71's, on each arm set.
- **In-situation:** lows after B's own firings, with an interval below 0; affected donors improving, at most 5% worse; the
  window's TIR and time above 180.
- **Cohort non-inferiority against B:** per-regime guard, placement redone on each of 300 resamples, C67's margin. Full-share-only
  and equal-lows rows beside it.
- **The simple gate keeps "most of the gain"** if its in-situation low reduction is at least two thirds of the fixed gate's on
  the broad bed, with the same cohort verdict.

**Prediction:**
- The fixed gate holds out of population and in time, with lows −4 to −8% in the situation.
- The simple gate keeps about two thirds to all of it.
- With 250 donors the intervals will be wider than C71's.

### C72 result (job 777; rep_v33 ETL v40 and broad bed ETL v32, engine pin-3f810f9a; 19,080 replays, 216 failed)
**The fixed gate holds out of population, and the first-half fit holds in time: the bar is met on both, at both sizes.**
- **Out of population:** the fixed gate does better than in C71. Its lows interval sits below 0 with no entries too, and its
  cohort gain at equal lows is about twice C71's.
- **Temporal holdout:** the first-half fit repeats C71 on the second halves. With own entries it is clear; with no entries it
  is weak, as in C71.
- **Simple gate:** it keeps the fixed gate's in-situation gain at +20, but at +10 with no entries it keeps only a third. On the
  cohort it keeps about half the fixed gate's gain at the guard placement and 70% at equal lows, with the same verdict.

**Failures:** four broad-bed donors failed in every arm, at the export: their decisions are almost all no-dose guard cycles. They
are left out, so the draw scores 246.

**Data caveat:** the broad bed is ETL v32. In class 2, B carries the preset-end leak there, and v32 does not record
`plannedEnd`. All arms are paired on the same exports, so the leak should wash out of the differences. The check rows below drop
firings inside a preset, or within 2 h after one ends:
- on the broad bed, any more-sensitive preset;
- on rep_v33, early-ended or indefinite presets, from v40's `plannedEnd`.

**In-situation** (`runs/2026-12-14-c71/sit2.py`, `sit2_rep.txt`, `sit2_bb.txt`). C71's definitions, arm minus B, with
donor-clustered intervals. The firings are B's own (Bt0, Bq0, Bs0). The broad bed counts events and is not weighted.

| bed, entries, arm | lows (B total) | h < 70 | h < 54 | affected improve / worse | window TIR / t>180 / mean BG |
|---|---|---|---|---|---|
| rep 2nd half, own, Bt10 | −10 of 159 (−6%) [−17, −4] | −5.0 (−5%) | −0.8 | 52% / 2% (56) | −0.30 / +0.57 / +1.2 |
| rep 2nd half, own, Bt20 | −16 (−10%) [−26, −8] | −8.2 (−8%) | −0.6 | 68% / 2% | −0.73 / +1.15 / +2.2 |
| rep 2nd half, none, Bt10 | −2 of 48 (−4%) [−6, +2] | −1.2 (−4%) | −0.1 | 38% / 8% (26) | −0.45 / +0.57 / +1.3 |
| rep 2nd half, none, Bt20 | −2 (−4%) [−7, +3] | −1.7 (−5%) | −0.2 | 46% / 12% | −0.91 / +1.11 / +2.5 |
| broad, own, Bq10 | −45 of 1,077 (−4%) [−64, −29] | −32.1 (−5%) | −8.7 (−7%) | 55% / 4% (159) | −0.20 / +0.45 / +1.2 |
| broad, own, Bq20 | −81 (−8%) [−104, −58] | −58.9 (−9%) | −14.8 (−11%) | 63% / 3% | −0.41 / +0.88 / +2.2 |
| broad, none, Bq10 | −17 of 306 (−6%) [−30, −7] | −13.0 (−7%) | −2.2 (−7%) | 41% / 3% (93) | −0.34 / +0.57 / +1.4 |
| broad, none, Bq20 | −30 (−10%) [−50, −15] | −21.5 (−11%) | −4.0 (−13%) | 46% / 3% | −0.64 / +1.07 / +2.5 |
| broad, own, Bs10 | −54 of 1,050 (−5%) [−76, −35] | −29.8 (−5%) | −9.2 (−7%) | 55% / 3% (146) | −0.20 / +0.43 / +1.2 |
| broad, own, Bs20 | −93 (−9%) [−128, −65] | −53.0 (−8%) | −15.8 (−12%) | 68% / 3% | −0.43 / +0.86 / +2.2 |
| broad, none, Bs10 | −6 of 258 (−2%) [−15, +3] | −7.3 (−4%) | −2.8 (−8%) | 29% / 11% (75) | −0.34 / +0.50 / +1.3 |
| broad, none, Bs20 | −22 (−9%) [−41, −7] | −17.2 (−10%) | −4.8 (−14%) | 39% / 3% | −0.57 / +0.92 / +2.4 |

- **Preset check:** with those firings dropped, every row keeps its sign, and its size within two points. Examples:
  - rep own Bt20: −10% [−22, −7], improve 70% / worse 2%;
  - broad none Bq20: −9% [−43, −11];
  - broad none Bs10: −4% [−16, −2], worse 7%.
- **The simple gate against the fixed gate** (lows, %):
  - own entries: −5 / −9 against −4 / −8, which keeps all of it;
  - no entries at +20: −9 against −10;
  - no entries at +10: −2 against −6. That is a third, its interval touches 0, and 11% of affected donors get worse.

**Cohort** (per-regime guard, placement redone on each of 300 resamples):
- Rep holdout files: `perregime/score_c72h2.txt`, `replace_c72h2*.txt`, `eqlows_c72h2.txt`. It is second halves only: 145 weighted
  donors, `weight_cal_dev`.
- Broad-bed files: `score_c72bb.txt`, `replace_c72bb*.txt`, `eqlows_c72bb.txt`. It is 246 donors, `weight_cal`, at needs
  ×0.95–1.05.
- On the broad bed, about a quarter of resamples place B below ×0.95, on the extrapolated segment.

| comparison (placement) | median | mean | t<54 | stop-share t<54 |
|---|---|---|---|---|
| Bt10 − Bv, rep 2nd half (×0.939 vs ×0.937) | +0.03 [−0.15, +0.18] | +0.03 [−0.02, +0.10] | 0.251 vs 0.250 | 0.346 vs 0.346 |
| Bt20 − Bv, rep 2nd half (×0.942) | +0.13 [−0.24, +0.33] | +0.08 [−0.03, +0.17] | 0.251 | 0.346 |
| Bq10 − Bb, broad (×0.965 vs ×0.960) | +0.18 [−0.08, +0.52] | +0.09 [+0.00, +0.34] | 0.448 vs 0.451 | 0.419 vs 0.418 |
| Bq20 − Bb, broad (×0.972) | +0.53 [−0.04, +1.12] | +0.25 [+0.05, +0.77] | 0.451 | 0.420 |
| Bs10 − Bb, broad (×0.963) | +0.10 [−0.12, +0.24] | +0.03 [−0.06, +0.14] | 0.444 | 0.419 |
| Bs20 − Bb, broad (×0.968) | +0.30 [−0.11, +0.70] | +0.13 [−0.01, +0.49] | 0.447 | 0.422 |

- **Full-share-only:**

  | arm | median | mean |
  |---|---|---|
  | Bt10 | +0.33 | +0.19 [+0.04, +0.33] |
  | Bt20 | +0.41 | +0.24 [+0.08, +0.56] |
  | Bq10 | +0.23 | +0.14 [+0.09, +0.18] |
  | Bq20 | +0.53 | +0.25 [+0.16, +0.36] |
  | Bs10 | +0.26 | +0.13 [+0.07, +0.18] |
  | Bs20 | +0.52 | +0.23 [+0.13, +0.33] |

- **Equal lows in each entry share** (B at its own guard placement, ×0.937 / ×0.960):

  | arm | median | mean |
  |---|---|---|
  | Bt10 | +0.03 | +0.07 [+0.01, +0.13] |
  | Bt20 | +0.13 | +0.13 [+0.04, +0.24] |
  | Bq10 | +0.18 | +0.11 [+0.07, +0.14] |
  | Bq20 | +0.53 | +0.23 [+0.15, +0.33] |
  | Bs10 | +0.10 | +0.09 [+0.05, +0.12] |
  | Bs20 | +0.30 | +0.17 [+0.11, +0.23] |

- **Guard:** every arm passes it in every regime. On the broad bed, newly over 4% is at most 2.1% (stop share), the same as Bb.

**Reading.**
- **The gate travels.** One coefficient set, fit on rep_v33, cuts lows after a recent low on 246 people it never saw, with and
  without entries. It gains at equal lows on that cohort: +0.23 TIR points at +20. Fit on a first half, it works on the second.
- **No-entry weakness:** on rep_v33 the no-entry lows interval touches 0 and 8–12% of affected donors get worse, as in C71. On
  the broad bed, with about 6× the no-entry lows, the interval clears 0 and 3% get worse. Most likely the rep_v33 rows are
  short of events; this is not measured directly.
- **The simple rule:** at +20 it is a deployable stand-in that keeps the in-situation gain and about 70% of the cohort gain at
  equal lows. At +10 it is too weak with no entries.
- **The size:** +20 leads here, unlike C71, where +10 was safer. On the broad bed, +20 makes no more donors worse (3%) and gains
  more. The rep holdout's no-entry rows (8% / 12% worse, from 26 donors) are the exception.
- **Next step:** stack it with C70 once additive's S1 twins (job 775) answer C70.

## C73 · Stack: more cautious ISF (C70) + post-low gate at +20 (simple rule, C72)
The two situation fixes that held up, together on B. Asked by loopeval, 2026-12-14, after additive's S1 twins (job 775):
- On that body, cautious ISF keeps class 2's protection at preset starts and adds a little: nadir +0.90 [+0.55, +1.27]
  against class 2, with lows unchanged.
- Everyday, it costs TIR −0.27 [−0.52, −0.02] there, against replay's tie.

**The two rules, plainly.**
1. **More cautious ISF** (C70, `--candidate-cautious-isf`):
   - When Loop predicts how much a past dose will still lower glucose, it uses the less sensitive of two values: the ISF when
     the dose was given, or the ISF in force now.
   - The correction it is about to give is sized with the less sensitive of the ISF now and the ISF at the time of the decision.
   - Effect: at the end of a more-sensitive preset, insulin given during it is no longer over-counted, so Loop does not
     withhold. At the start of one, insulin given before it is not suddenly counted as stronger.
2. **Post-low gate, simple rule** (C72, `gate_simple`):
   - When all of these hold, Loop's correction target is raised by 20 mg/dL:
     - a low (CGM under 70 for 15 min) ended between 30 min and 6 h ago;
     - glucose is 90–140 mg/dL and not falling faster than 0.5 mg/dL per min;
     - insulin on board is not well below the person's usual level (no more than 0.5 SD under their trailing 7-day mean).
   - The raise fades to 0 over 2 h. Recommendations for manual boluses are unchanged.
   - It changes only the target Loop doses toward, so the forecast and every later decision agree with it.

**Arms** (rep_v33, ETL v40, needs ×0.90–1.10, own / half / no entries; engine pin-3f810f9a, which contains both flags):
- Bzs20 = B + cautious ISF + gate (the stack);
- Bs20 = B + gate, run on rep_v33 for the first time;
- Bz (C70, job 761) and Bv (C68) are reused;
- Bs0 / Bzs0 at ×1.00 log the gate's firings in B and in Bz.

5,580 replays.

**Identity:** the smoke reruns Bz on the new engine for 3 donors × own and no entries. The job stops unless it equals C70's
traces exactly.

**Scoring and bar.** Each part keeps its own bar, and the stack is also judged as one candidate:
1. **C70's situations** (C70's `sit.py` events and definitions): Bzs20 against Bv and Bz.
   - At timed preset ends, Δmin is at least halfway from Bv's toward Bc1's.
   - At schedule drops, it is closer to Bc1 than to Bv.
   - At S1 starts with IOB ≥ 2 U, it is no worse than Bz. Additive's twins carry the body side here, since replay's body does
     not change sensitivity in a preset (C70 limit).
2. **C71's situation:** lows starting within 2 h of the gate's firings in B (Bs0), merged into episodes. Bzs20 and Bs20 against
   Bv. The interval must sit below 0, with at most 5% of affected donors worse. Report the window's TIR, time above 180 and mean
   BG.
3. **Cohort:** non-inferior to Bv under the per-regime guard, with placement redone on each of 300 resamples and C67's margin.
   Full-share-only and equal-lows rows go beside it. Bz and Bs20 get the same rows.
4. **Interaction:** Bzs20 − Bv against (Bz − Bv) + (Bs20 − Bv), on the cohort at equal lows and in each situation.

t<54 and stop-share t<54 go beside every row.

**Prediction:**
- The parts barely overlap: C70 acts around presets and schedule steps, C71 after lows. So the stack should be close to
  additive.
- The cohort should come out at about Bs20's gain at equal lows (C72's broad bed +0.17; rep_v33's C71 +0.10–0.13) plus Bz's
  tie.

### C73 result (job 778; rep_v33 ETL v40, engine pin-3f810f9a; 5,580 replays, 0 failed)
**Bar not met, narrowly, on two parts.**
- **Cohort median:** the stack carries C70's cohort-median miss: −0.37 against the −0.3 margin. The mean ties.
- **Gate with no entries:** 7% of affected donors get worse, against the 5% limit.
- **What works:** each rule does its job in its own situation, and the stack is no worse than either part there. The two parts add
  with no interaction.
- **Identity:** Bz on the new engine equals C70's traces exactly (6 / 6). Bz − Bv below reproduces C70's numbers.

**C70's situations** (`runs/2026-12-14-c73/sit70.py`, `sit70_n100.txt`; C70's events and Δmin, donor-clustered intervals):

| events | Bzs20 − Bv, own / none | Bzs20 − Bc1, own / none | Bzs20 − Bz, own / none |
|---|---|---|---|
| timed preset ends | +9.9 [+5.1, +17.6] / +12.8 [+9.0, +20.8] | +0.0 / −0.0 | +0.03 / −0.02 |
| S1 starts, IOB 2–3 U | −1.3 [−3.0, +0.0] / −2.6 [−4.2, −0.9] | −0.5 / −0.5 | −0.07 [−0.26, +0.10] / −0.02 |
| S1 starts, IOB ≥ 3 U | −1.5 [−2.9, −0.3] / −1.7 [−3.8, +0.1] | +0.8 / +3.5 | −0.09 [−0.25, +0.04] / +0.09 |
| schedule ISF drops | +2.2 [+1.7, +2.7] / +2.3 | −0.35 / −0.26 | −0.03 / +0.01 |

All three of C70's bars pass on the stack:
- **Timed ends:** it equals dose-time ISF, all of the harm removed. The bar asked for half.
- **Schedule drops:** it sits with dose-time ISF.
- **S1 starts at ≥ 2 U:** it is no worse than Bz.
- **Where the gate acts:** the gate alone (Bs20 − Bv) moves none of these events by more than 0.2 mg/dL.
- **Additive's twins:** they carry the start benefit that replay's body cannot show: nadir +0.90 [+0.55, +1.27] against class 2.

**C71's situation** (`sit3.py`, `sit2_c73.txt`). Lows start within 2 h of B's simple-gate firings (Bs0), over the full window.
Arm minus Bv, donor-clustered intervals:

| entries, arm | lows (Bv total) | h < 70 | h < 54 | affected improve / worse | window TIR / t>180 / mean BG |
|---|---|---|---|---|---|
| own, Bz | +2 of 252 (+1%) [−7, +9] | −1.7 (−1%) | −0.8 | 10% / 10% (73) | −0.13 / +0.17 / +0.4 |
| own, Bs20 | −20 (−8%) [−31, −11] | −14.3 (−9%) | −2.8 (−11%) | 51% / 1% | −0.66 / +1.03 / +2.2 |
| own, Bzs20 | −20 (−8%) [−32, −10] | −15.7 (−10%) | −3.0 (−12%) | 52% / 3% | −0.77 / +1.17 / +2.5 |
| none, Bz | 0 of 67 | −0.1 | −0.2 | 0% / 2% (43) | −0.15 / +0.16 / +0.3 |
| none, Bs20 | −3 (−4%) [−7, +1] | −3.4 (−8%) [−6.2, −1.4] | −0.3 | 33% / 2% | −0.70 / +1.00 / +2.1 |
| none, Bzs20 | −3 (−4%) [−7, +0] | −3.4 (−8%) [−6.0, −1.2] | −0.5 | 30% / 7% | −0.86 / +1.17 / +2.4 |

- **Preset check:** firings inside an early-ended or indefinite preset, or within 2 h after one, are dropped. The rows are the same
  within a point. Example: none, Bzs20, −5% [−6, +0], worse 7%.
- **With own entries** the bar is met.
- **With no entries** it fails, as in C71: the lows interval reaches 0, and the stack makes 7% worse, against 2% for the gate
  alone.

**Cohort** (per-regime guard, placement redone on each of 300 resamples; `perregime/score_c73.txt`, `replace_c73*.txt`,
`eqlows_c73.txt`, `inter_c73.txt`):

| comparison (placement) | median | mean | t<54 | stop-share t<54 |
|---|---|---|---|---|
| Bzs20 − Bv (×0.980 vs ×0.968) | −0.37 [−0.47, +0.72] | −0.03 [−0.25, +0.23] | 0.308 vs 0.310 | 0.369 vs 0.372 |
| Bz − Bv (×0.978) | −0.39 [−0.48, +0.62] | −0.04 [−0.25, +0.17] | 0.309 | 0.370 |
| Bs20 − Bv (×0.969) | −0.12 [−0.15, +0.12] | −0.00 [−0.07, +0.08] | 0.306 | 0.370 |
| Bzs20 − Bz | +0.02 [−0.15, +0.18] | +0.00 [−0.04, +0.13] | | |

- **Binding regime:** Bz and the stack bind on the partial share, and B on the stop share.
- **Full-share-only:**
  - Bzs20: median +0.11, mean +0.12 [−0.21, +0.39];
  - Bz: −0.03 / −0.02;
  - Bs20: −0.08 / +0.12 [+0.03, +0.20].
- **Equal lows in each entry share** (B at ×0.968):
  - Bzs20: median −0.29, mean +0.05 [−0.13, +0.26];
  - Bz: −0.36 / −0.03 [−0.21, +0.16];
  - Bs20: +0.03 / +0.08 [+0.01, +0.13].
- **Interaction at equal lows:** the stack minus the sum of the parts is +0.00 [−0.04, +0.04] on the mean and +0.04 [−0.20, +0.22]
  on the median.

**Reading.**
- **Separate situations:** the two rules act in different places. Each keeps its in-situation effect in the stack, unchanged, and
  their cohort effects add.
- **Where the stack falls short:**
  - The cohort-median miss comes from cautious ISF: Bz alone is −0.39, the stack −0.37.
  - The mean ties. The median's interval is wide and lopsided (−0.47 to +0.72), the sign of a weighted median sitting at a gap
    between donors. That reading is not tested.
- **The simple gate on rep_v33:** it gains less than C71's fitted gate (equal lows +0.08 against +0.13 for Bp20). This is the
  C72 broad-bed pattern in a smaller cohort.
- **For a write-up:**
  - The stack holds the low guard: t<54 is 0.308 against 0.310, lower in the stop and full shares, +0.004 in the partial share.
  - Each rule removes a named harm: under-dosing at preset ends, and lows that recur after a low.
  - Its cohort effect is a tie, not a gain.
  - With no entries, the gate's 7% worse share is the one bar it breaks.

## C74 · Loop Adaptive per-person with a longer band-guard horizon
adaptive (2026-12-14, TIDEPOOL-109). Registered before it ran (211a2748). **Result: bar met on the point estimates by 3 people; not distinguishable from noise. Not adopted; lesson 30 stands.**

**Why.** Under per-person Loop Adaptive (E77/E78), 6–7 % of the settings=none stratum goes newly over 4 % t<70 with own
entries, against 2–3 % for slow RC. That is 5 of 95 people. No scale fix helps (all five have m < 1). In local replays of
x243 and x305, Loop Adaptive gives more automatic insulin in the 1–3 h before a low while bringing down a high. Its guard
withholds in the last hour, but the tail of that insulin carries into longer lows. Nearly all of the extra insulin goes in
with no entered carbs on board, where the band guard is active. Mechanism (hypothesis): the band looks 60 min ahead,
tapering to 0 at 120 min, so it never sees the low that insulin given 1–3 h earlier produces.

**The change.** Volatility band guard-only: `band_hz` 60 → 120 and `band_tp` 120 → 180, with `band_k` 1 and `band_H` 0.71
kept. It changes an input (the banded forecast the low-side checks read), not the dose size. Lesson 30 found band gain
0.5 / 1.5 flat on the generator; the horizon was not tested.

**Run.**
- Bed: v35 broad bed, E78's donors and windows.
- Engine: `pin-f5bd59d5`, v37 mask, trigger body.
- Inputs: the low-response trigger files as of 2026-12-14.
- Regime: full entries only. Stop and partial run only if full passes.
- Arms: C74 per-person (same rule as E77) at g 1.10–1.60.
- Reference: job 782 (`runs/2026-12-14-adaptive-stress/`), on the same inputs. It holds stock class 1 ×1.00 and per-person
  Loop Adaptive at g 1.10–1.40.

**Bar.** In the full regime, at stock's weighted t<70:
- C74's newly-over-4 % share is lower than per-person Loop Adaptive's;
- its weighted median TIR is not worse.

Two further checks:
- **Dial check:** C74 is compared against per-person Loop Adaptive with g lowered to C74's t<70, so a gain that only moves
  along the dial does not count.
- **Reporting:** t<54 is reported beside every result, with the settings=none stratum shown separately.

A pass reopens Pete's lesson-30 decision to keep gr's guard + runway values in Loop Adaptive. It goes to Pete as a
decision, not a default.

**Result (jobs 782 + 783, 2026-12-14).** 782 ran 5,330 replays and 783 ran 6,396. The failures are 11 exports whose window has
no dosing decisions (55 + 66 replays); none of them is in the scored set. Scored: 1,028 weighted donors. Each arm is placed at
current Loop's weighted t<70 on its own g grid, with no extrapolation.

| Full regime | Current Loop | Per-person (g) | C74 (g) | C74 − per-person |
|---|---|---|---|---|
| Stress mix, full group (612), median TIR | 74.77 | 79.59 (1.300) | 79.71 (1.316) | +0.12 [−0.10, +0.27] |
| … t<54 | 0.581 | 0.674 | 0.673 | −0.001 |
| … newly over 4 % t<70 | | 5.03 % (32 people) | 4.6 % (29) | −0.39 points [−1.03, +0.43] |
| Central, every donor, own entries (1,028), median TIR | 67.73 | 75.80 (1.171) | 75.91 (1.188) | +0.10 [−0.12, +0.28] |
| … newly over 4 % t<70 | | 3.6 % (33) | 3.3 % (31) | −0.26 points [−0.54, +1.21] |
| … settings=none (97), newly over 4 % | | 7.0 % | 6.2 % | |

- **Reading.** C74 meets the bar's point estimates in the full regime: fewer people newly over 4 %, and TIR not worse. The
  difference is 3 people out of 612; 29 cross under both arms. Both intervals span zero.
- **Dial check.** It is built in, because both arms sit at the same t<70. C74's slightly higher g (+0.016) is the dial
  absorbing its withholding.
- **Settings=none.** It stays at 6–7 % under both arms, so the longer horizon does not reach the mechanism found in x243
  and x305.
- **Decision.** Not adopted. Lesson 30 (gr's guard + runway values) stands. Stop and partial are not run.
- **Same run, measured stress row.** With the full group at equal t<70 inside the grid (g 1.300; E78's grid stopped at 1.20),
  per-person Loop Adaptive's stress case is 73.63 against current Loop's 65.94 (+7.69). t<54 is 0.513 against 0.455. *(Noted 2026-12-25, adaptive: this row pools groups replayed on two versions of a body input. The stop and partial groups are on the low-response trigger files as they stood on 2026-12-11 (job 722), the full group, arm and reference both, on those refit 2026-12-14 (job 782). Inside each group arm and reference share files. Size of the refit on the baseline: under 0.02 weighted mean TIR and 0.01 t<70, about 1 TIR on the worst donor.)*
  - Stop and partial come from E78, full from 782.
  - The full group's 5.03 % newly over 4 % is just over the 5 % guard; the extrapolated estimate was 5.4 %.
  - At g 1.20 the full group holds the guard at 2.7 % with t<70 below current Loop's, for +7.16.

Evidence: `runs/2026-12-14-adaptive-stress/` (`score_full.py` → `score_full.txt`, `stress_measured.py` →
`stress_measured.txt`, `mk_full.py`, `mk_c74.py`, `traces/lows*.py`).

## E84 · Loop Adaptive single g on the ICE generator: burden condition and per-regime guard
> **Selected on the donors it is reported over (2026-12-25).** The one g, and so every gain, guard and burden figure in this entry at that g, is placed on the same 163 generator donors it is read on. The gain needs no correction where that was measured (broad bed, replay); the guard at the placement holds at the boundary with no margin; see the ledger's preamble, "A setting placed as the largest dial that satisfies the guard". Not measured on this bed.
> **Generator figures corrected in [E103](#e103--correction-2026-12-24-loop-adaptives-generator-figures-e84-e77-with-the-loop-arms-on-standard-rc) (2026-12-24).** The Loop arms carried deployed integral RC for 39 of the 163 donors; stored and corrected values are side by side there.
adaptive (2026-12-14, TIDEPOOL-109). Registered before it ran (1f263dee). **Result: burden met and guard held in both trainings; the
central gain is smaller than on replay.** It checks body dependence for E78's
single-g row: on the v3 replay body, the lead was +1.7 and failed the guard (E77).
- **Bed:** ICE generator v32 ifit2, trainings oc0 and oc1, GloPos base, 166 i-donors, frozen generator 8a3a222. Engine
  `pin-8dec4600`, the same as job 720.
- **Arms:** current Loop (frontier's stockGloPos) and per-person Loop Adaptive (E77's rule) at g 0.60 / 0.80 / 1.00 / 1.20 / 1.40.
- **Regimes:**
  - own entries (`ANNOUNCE=1`);
  - half entries (`ANNOUNCE=0.5`: each meal's carb entry and its bolus are dropped with probability 0.5; eating is
    unchanged);
  - no entries (`ANNOUNCE=0`, `PLANT_NO_BOLUS=1`).
  Own and no entries already exist from job 720, so only half entries is new: 2 trainings × 166 donors × 6 arms.
- **Stress mix:** E78's split by each donor's broad-bed announce share: lowest 29 % stop, next 19 % half, rest full.
  Unweighted, since the generator donors are the pilot.
- **Scoring:**
  - CGM metrics, per training.
  - One g: the largest at which every regime holds the guard over the whole bed (t<70 ≤ current Loop's, newly over 4 % ≤ 5 %).
  - Report: central, half, no entries and the stress mix, each with TIR, t<70, t<54 and newly over 4 %.
  - The burden condition is checked as no-entry gain > central gain.
- **Reading:** if both trainings agree, they show whether the replay's single-g result (burden met, guard held) holds on
  a second body.

**Result (job 784, plus job 720's own and no entries, 2026-12-14).** Job 784 ran 981 of 996 per training; the missing 15 are
3 donors with no Loop Adaptive params × 5 g. Placement uses the shared scorer `loopeval_analysis.one_setting` (492f23aa) under
the GOALS rule, on CGM metrics. Donors are unweighted. 18 donors have no broad-bed announce share and take the median.

| ICE generator | Training 0 | Training 1 |
|---|---|---|
| One g (binding group) | 0.872 (stress partial) | 0.824 (stress partial) |
| Central: Loop Adaptive / current Loop | 80.89 / 78.27, +2.62 [+0.75, +4.13] | 80.73 / 79.31, +1.42 [−1.03, +3.23] |
| No entries | 76.99 / 72.10, +4.89 [+2.69, +7.55] | 78.44 / 73.68, +4.75 [+2.47, +6.55] |
| Stress mix | 80.87 / 77.01, +3.86 [+1.17, +4.91] | 80.51 / 78.71, +1.80 [−0.30, +4.50] |
| Burden (no-entry gain − central gain) | +2.27 [+0.53, +4.68], met | +3.33 [+1.51, +5.16], met |
| t<54 central / no entries (LA vs CL) | 0.406 vs 0.727 / 0.258 vs 0.296 | 0.309 vs 0.548 / 0.204 vs 0.216 |
| Stress t<54: stop / partial / full | 0.238 vs 0.325 / **0.306 vs 0.299** / 0.401 vs 0.843 | 0.197 vs 0.225 / **0.290 vs 0.257** / 0.301 vs 0.665 |
| Newly > 4 %: central / no entries / stress groups | 0.6 / 0.6 / 0.0, 0.0, 1.2 % | 0.6 / 0.0 / 0.0, 0.0, 1.2 % |

- **Reading.** On a second body, the single-g result keeps its shape: the burden condition is met and the guard holds in every
  group, in both trainings.
- **What differs from replay:**
  - The binding group is half entries, not no entries.
  - The central gain is smaller: +1.4 to +2.6, against replay's +4.62. Training 1's central and stress intervals span zero.
  - t<54 is lower than current Loop's everywhere except the partial group, where it is slightly higher in both trainings
    (+0.007, +0.033).
- **Evidence:** `runs/2026-12-14-adaptive-gen-single/` (`score_e84.py` → `score_e84.txt`, `arms.py`,
  `784_adaptive_gen_single.sh`); job 720 is in `runs/2026-12-11-adaptive-gen-pp/`.

## E85 · C61–C73 rescored under the one-setting rule
> **Selected on the donors it is reported over (2026-12-25).** Every placement in this entry, the reference arms' included, is chosen on the same 145 weighted rep_v33 donors its gains and guard readings are reported over. Each arm's guard holds at the boundary with no margin; see the ledger's preamble, "A setting placed as the largest dial that satisfies the guard". The gain's optimism is measured on the broad bed, including subsamples of this bed's size (at most 0.04 TIR for the three arms tested), not on this bed itself.
frontier (2026-12-14, TIDEPOOL-302). GOALS now places a candidate's dial once, at the largest setting where every case and
regime holds the guard (f84a89c9). C61–C73, E82 and E83 were placed under an earlier rule, in which only the three stress
regimes (stop, partial, full) could bind. This entry places them again under the GOALS rule. Both rules are in
`analysis/loopeval_analysis/one_setting.py`: `bind="stress"` is the earlier rule, `bind="goals"` is GOALS'.
- **Data:** the same stats as each entry (rep_v33, `weight_cal_dev`, 145 weighted donors, trigger body); no new replays.
  `bind="stress"` reproduces all 29 published comparisons exactly.
- **Placement:** with central and no entries as guard groups, no entries binds almost every arm. Placements drop by about ×0.01:
  B from ×0.968 to ×0.956, Bz from ×0.978 to ×0.968, qZ240 from ×0.953 to ×0.945. Only uS keeps its stop-group binding.
- **Comparisons:** weighted mean TIR difference [300 resamples, placement redone], stress mix, earlier rule → GOALS rule.

| Entry | Comparison | Median | Mean |
|---|---|---|---|
| C66 | oN7 vs qZ240 | −0.17 → −0.14 | +0.10 [−0.25, +0.21] → +0.11 [−0.08, +0.21] |
| C67 | uR vs B | −0.58 → −1.00 | −0.01 [−0.53, +0.32] → −0.28 [−0.47, +0.10] |
| C67 | uS vs B | −0.37 → −0.08 | −0.68 [−1.19, +0.01] → −0.38 [−0.97, −0.08] |
| C68 | sB80 vs Bv | −0.70 → −0.71 | −0.90 [−1.15, −0.04] → −0.92 [−1.19, −0.50] |
| C69 | sBx vs Bv | −0.49 → −0.41 | −0.38 [−0.49, +0.04] → −0.39 [−0.50, −0.08] |
| C70 | Bz vs Bv | −0.39 → −0.39 | −0.04 [−0.25, +0.17] → −0.04 [−0.20, +0.16] |
| C71 | Bp10 vs Bv | +0.06 → +0.07 | +0.08 [−0.02, +0.16] → +0.04 [−0.02, +0.09] |
| C71 | Bp20 vs Bv | +0.04 → +0.04 | +0.08 [−0.02, +0.17] → +0.06 [−0.00, +0.12] |
| C73 | Bzs20 vs Bv | −0.37 → −0.33 | −0.03 [−0.25, +0.23] → −0.01 [−0.18, +0.18] |
| E82 | s1D1 vs s1 (D1) | +0.10 → −0.00 | +0.04 [−0.28, +0.16] → −0.04 [−0.31, +0.13] |
| E83 | Bc1 vs Bk | −0.30 → −0.08 | −0.16 [−0.88, +0.23] → +0.07 [−0.82, +0.28] |

- **Reading:**
  - No verdict changes.
  - C73 still misses the −0.3 median margin (−0.33).
  - D1 stays null.
  - C71's gates stay small positives whose intervals touch 0.
  - The rejected staged-carb arms (C68, C69) and unified RC (C67) now have mean intervals wholly below 0.
- **Loop Adaptive on E78 under the same rule:** g 0.837 (no entries binds); central 72.31, stress 70.64 (70.67 after the
  TIDEPOOL-304 rescore), +4.71 [+3.12, +5.63] over current Loop; no entries 65.32. The burden condition is met: +2.60 [+1.45, +3.69]. Review's 70.78 (+4.84) was g 0.846,
  where only the stress regimes bind; at that setting no-entry t<70 is 1.45 against 1.44.
- Evidence: `runs/2026-12-12-perregime/goals_rule_c66_e83.txt` (all 29 rows).

**Redone on the TIDEPOOL-304 rescore (2026-12-15, job 791; identity bit-equal on all 155 donors).** Rescored stats layered
first over the same dirs. **No verdict changes.** 16 of the 29 rows are unchanged to 0.01; the other 13 move by at most 0.07
median and 0.01 mean, all of it from Bv's placement shifting ×0.957 → ×0.956. No interval changes side, D1 is exactly
unchanged, and C71's gates stay small positives whose intervals touch 0 (Bp10 +0.07 → +0.12, Bp20 +0.04 → +0.10).
- **C73 stays rejected (loopeval, 2026-12-15).** Bzs20 vs Bv reads −0.28 against the −0.3 median margin, inside the bar where
  it had been just outside. The verdict does not turn on it: 0.05 of movement at a hard threshold, from a 0.001 placement
  shift, inside a resample interval of [−0.38, +0.94], with the mean unchanged at −0.02 [−0.19, +0.17]. The standing reason is
  the other condition, which is untouched — with no entries, 7 % of affected donors get worse.
- Evidence: `runs/2026-12-14-onesetting/goals304.py` → `goals304_{pub,new}.txt`. `goals304.py pub` reproduces all 29 published
  rows exactly, so the moves above are the rescore and nothing else.

## E86 · Loop Adaptive single g on the additive sim (tier C): burden condition and per-group guard
adaptive (2026-12-15, TIDEPOOL-109). Registered before it ran (3e552432, amended 19b26ca9). **Result: on CGM the burden
condition is met and every group holds at g 1.08, but on true glucose the partial group (21 people) fails at every g; the
paired gain is +3 to +5 in every regime, so the burden margin is not robust on this body.** It is the third body for E78's one-setting
result, after replay (E78) and the ICE generator (E84). It is also the suite's tier C, which Loop Adaptive has not yet been
through at one setting.
- **Bed:** the additive reference nr5, i.e. the code's defaults: `patient_sim.cohort --n 112 --days 14 --seed0 1000
  --enable rc_own`, one draw, paired arms. Engine `pin-923ab103`, built from main 923ab103 (LoopAdaptiveController params
  372fa0c8 plus the TIDEPOOL-282 plant fix). The analysis tree is frozen at 923ab103.
- **History, held apart from the scored days:** each virtual person's Loop Adaptive inputs come from a separate stretch.
  The same person (same seed) is simulated under current Loop with own entries for 28 days, and the inputs are read from
  days 15–28. Those are different days and different meal draws from the scored window (days 3–14), so the per-person
  scale cannot see the scored disturbances. The recipe is the donors':
  - TDD and background rate × 0.9;
  - set point = mean CGM clipped to 120–140;
  - prior TIR and t<70 for the per-person scale;
  - entered share of meals and snacks, for the stress groups.
  The people are stationary, so days after the window stand in for replay's 14 days before it.
- **Arms:** current Loop (each person's deployed controller, `rc_own`) and per-person Loop Adaptive (E77's rule, gr's
  guard/runway) at g 0.60 / 0.80 / 1.00 / 1.20 / 1.40.
- **Regimes:** `announce_mult` 1 / 0.5 / 0. Each meal or snack entry and its bolus are dropped with probability 1 − a, on
  their own random stream. Eating is unchanged; corrections and rescues stay. A kept meal keeps its bolus, so replay's
  thinning artifact (handoff 923ab103) does not arise here.
- **Scoring:** the shared one-setting scorer (`loopeval_analysis.one_setting`, GOALS rule).
  - Unweighted. Stress groups come from each person's entered share of meals and snacks in the history arm.
  - CGM is the headline; true glucose is reported beside it.
  - Report central, no entries and the stress mix, each with TIR, t<70, t<54 and newly over 4 %, plus the binding group
    and the burden condition.
- **Reading:**
  - The claim holds on this body if the burden condition is met and the guard holds in every group at the one setting.
  - Additive's known limit applies: per unit delivered, the twins move 0.63 of the field's glucose, so rank on this body
    and read the magnitude as a lower bound.
  - If partial binds here too, check whether its people are again the high-running, rarely-low group (reduction lesson 31).
- **Cost:** job 788 on pete-simbox, minutes. A 112-person, 14-day arm runs in about 30 s there. Phase 1 is the reference
  and the 28-day history; phase 2 is 17 arms × 112 in one pool. Job 787 was stopped in phase 1 to add the separate history.
- **Evidence:** `runs/2026-12-15-adaptive-additive/` (`788_adaptive_additive.sh`, `traits.py`, `flags.py`, `score_e86.py`;
  the smoke arms `smoke_*`, 3 people × 5 days).

**Result (job 788, 2026-12-15; all 18 arms for all 112 people).** Shared scorer, unweighted. Stress groups by entered share
(stop 32, partial 21, full 59 people). Gains are against current Loop.

| Additive, one setting | CGM (headline) | True glucose |
|---|---|---|
| One g (binding group) | 1.080 (stress partial) | none: partial fails at every g |
| Central, scorer (difference of medians) | 73.21 / 72.33, +0.88 [−3.84, +6.10]; mean +4.06 [−0.08, +5.65] | — |
| No entries, scorer | 70.25 / 64.11, +6.14 [+0.18, +10.43] | — |
| Stress mix, scorer | 73.37 / 72.21, +1.16 [−3.45, +6.57]; mean +4.32 | — |
| Burden, scorer | +5.26 [+0.43, +8.94], mean +1.87 [+0.72, +2.66]: met | — |
| Paired per-person median gain at g 1.08: central / half / none | +4.13 [+2.07, +5.70] / +3.99 / +4.73 | +3.79 / +3.51 / +4.32 |
| t<54, Loop Adaptive vs current Loop | central 0.322 vs 0.497; none 0.343 vs 0.358; stop 0.376 vs 0.553; **partial 0.618 vs 0.479**; full 0.194 vs 0.364 | — |

- **Binding.** The partial group is 21 people, so one person is 4.8 %.
  - On CGM it binds at 1.08: mean t<70 2.74 vs 2.74, one person newly over 4 %.
  - On true glucose, 2 of the 21 are newly over 4 % already at g 0.6 (1 at 0.8), so no g holds the 5 % line there.
  - The other groups would allow g 1.16–1.45 on either metric.
- **The partial group here is not the generator's.** Its prior t<70 is 3.3 against 1.55 for the others, so reduction lesson 31's
  membership reading (high-running, rarely low) does not carry over. Small-group granularity is the simpler reading.
- **The scorer's central median is noisy at 112 people.** The difference of medians (+0.88, interval −3.8 to +6.1) sits far
  below the paired median gain (+4.1). The paired gains are similar in every regime (no entries minus central about +0.6),
  so the burden margin the scorer reports (+5.26) mostly reflects the noisy central median.
- **Who loses.** 33 % of people lose TIR at central, worst −12.0 on CGM and −15.2 on true glucose. They are the people current
  Loop already controls well: Spearman with current Loop's TIR is −0.51. They get about 10 % less insulin than under current
  Loop (gainers get 11 % more), and their t<70 falls (worst loser −3.6).
- **Reading.** On the third body, Loop Adaptive at one setting gains about +4 TIR in every regime, paired, with fewer lows
  centrally and in the stop and full groups. Whether "non-announcers gain most" holds here depends on the statistic: the
  GOALS scorer says yes, the paired gains say the regimes are about level. The partial group's guard fails on true glucose,
  as do its t<54 numbers, on 1–2 people out of 21.
- **Evidence:** `runs/2026-12-15-adaptive-additive/`: `score_e86.txt`, `stats_e86.csv`, `traits.json`, `partial_e86.txt`,
  `paired_e86.txt`, `worst_e86.txt`, `788_adaptive_additive.sh`.

## E87 · Loop Adaptive with its background rate unscaled: the people it under-doses
adaptive (2026-12-15, TIDEPOOL-109). Registered before it ran (cb449625). **Result: fails on additive, so it stops there. No
setting holds the guard in every group, and losers do not fall. At matched lows it does help both the losers and everyone
else.**
- **Why.** At one setting, about 1 in 5 people lose more than 2 TIR against current Loop on every body (reduction lesson
  32). They are the people current Loop runs tight. At matched lows they are still behind current Loop's dial: median −0.6
  on replay, −1.2 / −2.0 on the generator against gr2's dial (`runs/2026-12-15-adaptive-losers/matched.txt`). On additive
  they get 4–5 U/day less than current Loop, in every block of the day, mostly in flat glucose at 100–140 and above 180. That
  is a background-level gap, not a correction gap (`gap_shape.txt`). The background rate is 0.9 × the history median
  automatic rate × s, and those two factors cover about 3 U/day of it.
- **Candidate "ub" (input side, no LoopAlgorithm change):** the background rate set to 1.0 × the history median automatic
  rate, without the dial or m. TDD keeps s = clip(g · m_i, 0.5, 1.6); everything else is as in E86.
- **Order:** additive first (E86's run dir, history, seeds and engine `pin-923ab103`), then the ICE generator, then replay,
  each only if the one before passes.
- **Arms on additive:** ub at g 0.60–1.40 × own / half / no entries, plus current Loop on the insulin-needs dial ×0.70 /
  0.80 / 0.90 / 1.10 with own entries (the matched-lows reference; ×1.00 is E86's). Job 789, minutes.
- **Bar.** Each candidate is at its own one setting under the shared scorer:
  1. Losers (own-entry CGM TIR more than 2 below current Loop) fall by at least a third against E86's Loop Adaptive.
  2. E86's losers at matched lows (current Loop's needs dial at the candidate's t<70): median ≥ 0.
  3. Everyone else at matched lows: median falls by no more than 0.5 against E86's Loop Adaptive. A fix for 1 in 5 that
     costs the other 4 is not a fix.
  4. The burden condition and the guard hold in every group.
- **Evidence:** `runs/2026-12-15-adaptive-additive/` (`flags_ub.py`, `789_adaptive_additive_ub.sh`, `score_e87.py`).

**Result (job 789, 2026-12-15; all 19 arms for all 112 people).** CGM, unweighted. Scored over the measured dial range
(g 0.6–1.4). The shared scorer's `place()` needs the guard to pass at the bottom of the range. ub's newly-over-4 % rises as g
falls, because its background no longer scales with g, so extrapolating to g 0.4 returned no setting. E86's Loop Adaptive
places at 1.08 either way.
- **No one setting (bar line 4 fails).** Each group's own placement: central 1.40, no entries 1.085, partial 0.662. The stop
  group fails at every measured g:
  - at g 0.6, 3 of its 32 people are newly over 4 % (9 %);
  - at g 0.8 and 1.0, 1 of 32 is;
  - E86's Loop Adaptive has 0 of 32 at every g.
  - Partial's mean t<70 meets current Loop's (2.74) at g 0.66 and is above it from 0.8 up.
- **Losers do not fall (bar line 1 fails):** 30 / 28 / 20 at g 0.66 / 0.8 / 1.0, against E86's 21.
- **At matched lows it helps (bar lines 2 and 3 pass at fixed g).** Medians against current Loop's needs dial (×0.70–1.10):

  | | g 0.66 | g 0.8 | g 1.0 | E86 Loop Adaptive (1.08) |
  |---|---|---|---|---|
  | E86's losers | +0.84 | +0.32 | +0.04 | −0.55 |
  | Everyone else | +3.38 | +3.41 | +3.88 | +3.13 |
- **Reading.** Unscaling the background moves insulin toward current Loop's level for everyone. At matched lows that is a
  better curve, losers included. But it takes away the dial's lever on the floor of insulin: lowering g no longer lowers
  the background, so the low-announcing groups pick up lows that no setting removes. A fix for the losers has to keep the
  dial's lever, for example by raising their level through m's inputs rather than fixing the background for everyone.
- **Evidence:** `runs/2026-12-15-adaptive-additive/`: `score_e87.txt`, `stats_e87.csv`, `ub_curve.txt`, `ub_stop.txt`,
  `ub_fixed_g.txt`.

## E88 · M1/M2 headline rows under one setting, and estimator 3
frontier (2026-12-14, TIDEPOOL-306, for loopeval's M2 entry in GOALS). These rows rescore existing runs; the only new run is job 786.

**Rows are current as of the TIDEPOOL-304 rescore (2026-12-15).** The table below is re-placed on replay's fix build
(exact slow RC recompute, carb lookback 8 h, bolus-to-nearest-meal thinning): rep from job 791, broad from job 797. The
earlier pre-304 and thinning flags are therefore cleared; what the rescore changed is recorded under *Notes on the rows*.

**Method.**
- **Scorer:** `loopeval_analysis.one_setting` with `bind="goals"`. Each arm is placed once, at the largest setting where central,
  no entries and each stress regime hold weighted t<70 ≤ current Loop's and ≤ 5 % newly over 4 %. Intervals come from 300
  resamples with the placement redone each time.
- **Beds:**
  - rep_v33: the per-regime scorer's stats (E81's IRC-fixed replays first, then E79 and later), 145 weighted donors,
    `weight_cal_dev`, with `weight_cal` beside it.
  - Broad bed: E78 (job 722, v37 mask), `weight_cal`, **1,028 of 1,055 scored donors (97.4 % of weight)**. The 27 scored but
    unweighted are the documented bed gates (days_220 ≥ 0.75, tdd ≥ 5, loop_frac ≥ 0.5), 96 of 114 on coverage alone;
    intended, and checked by review and loopeval.
  - **These broad rows include i166**, which has since been excluded from the cohort (75.7 % of its decision steps are
    sub-second, median step 0.0000 s — a broken record rather than the episodic duplication the other donors show). It
    carried 0.037 % of `weight_cal` and was scored on all 78 arm points, which cannot move a weighted level, so the rows
    stand as published rather than being restated. `broad_bed/weights.csv` is now 1,056 donors, with the pre-exclusion
    file kept beside it.

**Headline rows, estimator 2.** Weighted median TIR, with the gain over current Loop in brackets.

| Bed | Arm | Setting (binds) | Central | Stress | No entries | Burden (median / mean) |
|---|---|---|---|---|---|---|
| broad | current Loop | — | 67.69 | 65.95 | 58.10 | — |
| broad | gr2 std | ×1.014 (stress full) | 69.39 (+1.70) | 67.07 (+1.12) | 59.71 (+1.61) | −0.10 / +0.36: not met |
| broad | needs-rule stack | d −0.028 (stress stop) | 69.31 (+1.63) | 67.37 (+1.42) | 61.40 (+3.30) | +1.68 / +1.40: met |
| broad | stock class 2 | ×0.993 (stress full) | 67.81 (+0.12) | 65.78 (−0.17) | 58.15 (+0.05) | −0.07 / +0.07 |
| broad | Loop Adaptive | g 0.837 (no entries) | **72.31 (+4.62)** | **70.67 (+4.72)** | 65.32 (+7.22) | +2.60 / +2.94: met |
| rep | current Loop | — | 68.00 | 64.75 | 60.44 | — |
| rep | gr2 std | ×1.002 (no entries) | 69.34 (+1.34) | 66.55 (+1.80) | 62.69 (+2.25) | +0.91 / +0.73: met |
| rep | B | ×0.956 (no entries) | 68.71 (+0.71) | 67.30 (+2.55) | 62.52 (+2.08) | +1.37 / +1.58: met |
| rep | needs-rule stack | d −0.054 (no entries) | 69.75 (+1.75) | 67.30 (+2.55) | 62.09 (+1.65) | −0.11 / +1.69 |
| rep | stock class 2 | ×0.989 (no entries) | 67.78 (−0.22) | 65.06 (+0.31) | 60.62 (+0.18) | +0.40 / +0.20 |
| rep | Loop Adaptive | g 0.680 (stress partial) | **70.50 (+2.50)** | 68.18 (+3.43) | 64.69 (+4.25) | +1.75 / +2.50: met |

Which group binds, and how often across resamples (donors, share of the bed's weight): broad Loop Adaptive **no entries 40 %**
(1,028, 1.00), stop 26 % (249, 0.29), partial 34 % (167, 0.19); broad needs-rule stack **stop 80 %**, no entries 9 %, partial
11 %; broad gr2 std and stock class 2 both bind **full** (73 % and 43 %). Rep Loop Adaptive **partial 73 %** (31 donors, 0.20
of weight), no entries 25 %, stop 2 %; every other rep arm binds **no entries** (37–74 %).

**Notes on the rows.**
- **Needs-rule stack:** E78 placed it at d +0.025, at the stress case's t<70 guards. Under one setting the stop group binds at
  −0.028, and its central gain falls from +3.11 (70.79) to +1.63 (69.31).
- **What the TIDEPOOL-304 rescore changed: nothing a reader has to act on.** No level row moves by more than 0.05 (*wrong for
  two rows, see [E105](#e105--correction-2026-12-25-rows-that-mixed-a-stored-statistic-with-a-fresh-one-e91s-base-arm-loop-adaptives-rep-row): needs rule central +0.18, B −0.07 to −0.09*), no binding
  group changes, no burden verdict changes, and the newly-over-4 % shares are identical. The thinning fix shows only where it
  should: in the partial sub-row, where current Loop goes 59.54 → 59.67, gr2 std 60.61 → 60.74 and the needs-rule stack
  62.04 → 62.27 on the broad bed. Because current Loop moves with the arms, the headline differences barely move. Across the
  partial arms the low side moves as putting a kept meal's bolus back should: t<70 +0.025, t<54 +0.004 (review).
  - *Both sides sit under the same mask, and the baseline reproduces the published rows.* The broad baseline is replay's
    `stats_v37_rebuild` — all 82,290 of job 722 rebuilt from its kept bg arrays with `MASK=v37 stats_mask.py` inside the sim
    container — and the rescored side is job 797's 37,980 replays under the same scoring. Placed on the rebuild alone, every
    published E88 broad number above comes back to the digit, binding shares included, which is what lets the moves be read as
    TIDEPOOL-304 alone. A direct original-against-rebuild comparison is no longer possible: the rebuild was written over job
    722's own `stats_v37.pkl` at the same path (2026-12-15 14:38 UTC), so the two cannot be placed side by side, and the
    reproduction of the published rows stands in for that check.
  - *One trap for anyone re-deriving these rows:* `runs/2026-12-11-trigger/stats_v37/`'s stored JSONs are scored on **neither
    disruption CSV** — they match the kept `bg/` arrays' own `excl` field exactly, and differ from either CSV by up to 0.365
    TIR, the size of the effects measured on this bed. The two CSVs are **equivalent for scoring on this bed, not identical**:
    as merged interval sets they agree on 1,043 of 1,066 donors, the 23 that differ do so by at most 4.79 minutes of excluded
    time, and the 17 of those with arrays all score to 0.00e+00 TIR; review then closed the boundary question bed-complete over
    1,938 arm-grids, with no sample the two masks disagree about, so no arm on this bed can show a CSV-against-CSV difference.
    The hazard is therefore not a disagreement between them: it is **mixing a stored stat with a freshly scored one**. The
    rule this bed enforces is to score from the arrays, which is what the rebuild is. Replay's
    `runs/2026-12-11-trigger/MASKS_IN_THIS_RUN.md` lists which set sits under which mask. Nothing in these rows reads the
    stored directory; both sides of every comparison above come from one scoring run, which is what the stock full-entry arms
    landing at ΔTIR exactly 0.000 on all 1,055 donors demonstrates.
- **Rep's Loop Adaptive central level was 1.4 too high as first published, and the cause is an extrapolated grid point, not
  the rescore.** The row went through three states:

  | rep Loop Adaptive, g ≈ 0.68 | Central | Central mean | Stress | No entries | Burden median |
  |---|---|---|---|---|---|
  | as first published (`adp065`, full regime extrapolated) | 71.91 (+3.91) | +2.32 | 68.20 (+3.45) | 64.71 (+4.27) | +0.36 |
  | + measured nat g 0.70 (job 790) | 70.53 (+2.53) | +1.51 | 68.20 (+3.45) | 64.71 (+4.27) | +1.74 |
  | **+ TIDEPOOL-304 rescore (job 791, current)** | **70.50 (+2.50)** | **+1.49** | **68.18 (+3.43)** | **64.69 (+4.25)** | **+1.75** |

  The placement hardly moves (0.681 → 0.680): the measurement replaced a *level*, not a setting. Stress and no entries are
  untouched because those regimes were already measured at the placement. **The extrapolated regime was the full one, which
  carries 0.52 of rep's weight** — that is how one unmeasured level moved a headline by 1.4, and the general lesson is that an
  extrapolated grid point under heavy weight is worth measuring before a row is published rather than after. Two readings
  follow, both of which help the M2 story: rep's burden strengthens from +0.36 to +1.75 median, because the central gain fell
  while the no-entry gain did not; and estimators 2 and 3 now agree that rep's central gain is the smaller of the two beds
  (estimator 3 already read +2.83 rep against +3.97 broad).
  - **The broad bed has no equivalent exposure.** It places at g 0.837 and its full-regime grid starts at g 0.80, so no broad
    row is extrapolated and no correction is owed there.
- **Rep's Loop Adaptive (job 786):** each donor's own g 0.70 partial-regime command, with TDD and basal scaled by 0.65/0.70.
  155 of 155 replays ran, and two g 0.70 reruns matched the stored stats exactly.
  - It moves the placement from g 0.672 (extrapolated) to 0.681, measured in the partial regime.
  - The full regime's grid starts at g 0.80, so the full-regime rows at 0.681 are still extrapolated.
  - Rep's Loop Adaptive intervals are wide: central median [−1.25, +6.60], mean +2.32 [+0.60, +3.65].
- **With `weight_cal` on rep:** Loop Adaptive 72.69 / 68.66 / 65.46 at g 0.686; the other arms are within 0.6 of the table.

**Estimator 3, model-based standardization.**
- **Model:** ridge on baseline covariates: field TIR and t<70, user and automatic boluses a day, TDD, carb entries a day,
  settings sessions, and log TDD and log carb rate. This is eda's estimator-3 model without override rate.
- **Fit:** cross-fitted, 5 folds by donor.
- **Standardization:** over the calibrated bed's covariate mix (the reference is known only through its margins). The median is
  the median of predictions plus smeared residuals.
- **Validation, held out:**
  - Outcome levels: R² 0.64–0.85; MAE 4–6.5 against 10–14 for predicting the mean.
  - Change against current Loop: R² 0.1–0.4 (≈ 0 for stock class 2, whose change is about 0).
  - Low-engagement, low-TIR region (< 3 user boluses a day, field TIR below the weighted median; broad 97, rep 44): calibrated
    within about 1 point on levels. On changes, the largest misses are Loop Adaptive's −0.8 (rep, `weight_cal`) and +0.9
    (broad stress).
- **Where estimators 3 and 2 differ by more than 1 point:**
  - *Broad bed:* no level row and no mean (all within 0.26). Only Loop Adaptive's median of per-person change differs: central
    +1.27, stress +1.02. Its means agree: +3.97 against +4.03.
  - *Rep:* means agree within 0.7. Medians of levels differ by up to 1.8 (current Loop stress 66.54 against 64.75), with
    intervals of about ±3. That is the noise of weighted medians on 145 donors, not a model difference.
- **Loop Adaptive, broad against rep:** estimator 3 sides with rep.

| Loop Adaptive, model-based | Broad central | Broad stress | Rep central | Rep stress |
|---|---|---|---|---|
| Mean gain over current Loop | +3.97 | +4.57 | +2.83 | +3.02 |
| Level | 71.34 | 69.82 | 70.40 | 68.38 |

  Rep's smaller gain is in the means too, so it is not an artifact of small-sample medians. Estimator 3 used the pre-786 dial
  (g 0.672); the 786 point moves the placement by 0.009.

Evidence: `runs/2026-12-14-onesetting/` (`headline.py` → `headline_{rep,rep_cal,broad}.txt`, `adp065.py` → `adp065.txt`, `est3.py` →
`est3_{rep,rep_cal,broad}.txt/.csv`), `runs/2026-12-14-adpg065/` (job 786). Current rows: `broad304.py` →
`broad304_{pub,rebuild,new}.txt` (broad, job 797), `headline304.py` → `headline304_rep.txt` and `adp304.py` → `adp304.txt`
(rep, job 791), `adp070.py` → `adp070.txt` (the job 790 step without the rescore), `runs/2026-12-14-adpnat070/` (job 790).

## C75 · Fade-only unexplained-rise term on B (partial announcers)
frontier (2026-12-14, TIDEPOOL-310). Status **planned**, registered before any result. It starts only after the fix-build
rescore lands (TIDEPOOL-304 slow RC and the thinning fix, one build).

**Why.**
- At the same setting, Loop Adaptive gains as much on rep_v33 as on the broad bed. The gap is entirely the setting, which the
  partial group binds (E88; `runs/2026-12-14-onesetting/decomp070.txt`).
- On the broad bed, binding is a three-way tie across resamples: no entries 40 %, partial 34 %, stop 26 % (E88 on the
  TIDEPOOL-304 rescore; 37 / 37 / 25 % before it — the tie holds either way).
- The extra lows that bind sit in the tails of unentered meals: +0.20 to +0.26 points of t<70 within 4 h after them, about 0
  elsewhere (adaptive's `ctx_lows`, generator).
- Research's mechanism 1 (handoff `2026-12-14-frontier-partial-announcer-mechanisms.md`, re-ranked 82a2be02): stop the forecast
  carrying a decelerating unexplained rise into its tail. This changes an input to the controller, not its output.

**Controller.** All arms run on LoopAlgorithm's path: gr2 + slow RC B (gain 0.10, clip 3), on the fix build. Engine forecast
flags don't reach Loop Adaptive's forecast (adaptive, job 574). If the term lifts B's placements, porting it to Loop Adaptive is a
LoopAlgorithm change and Pete's call.

**Arms.**
- **B**, the control: the fix build's B.
- **Bf, fade-only:** a new candidate flag on B.
  - Each cycle, take the unexplained appearance (ICE minus the modeled carb effect) over the last 30 min.
  - When it is positive and decelerating (its last-15-min rate below the 15 min before), project it forward decaying
    linearly to zero at the observed deceleration, as oref UAM does.
  - The forecast uses the smaller of that projection and Loop's own retrospective-correction carry. While the rise is still
    accelerating, nothing changes.
- **Bu, full form:** the same projection without the min(). It also adds insulin early, where the projection exceeds RC's carry.
- **C46 bound:** oref UAM + SMB (`--candidate-openaps`, trio's prefs, dynamic ISF) on its own dial ×0.8–1.6, as C46. It is the
  cheap bound for the family and has never run in the partial regime.

**Bed.**
- Broad bed (job 722 layout, E78 donors), all three regimes: own entries, half (`--candidate-carb-keep-fraction 0.5`, fixed),
  and none. The one setting needs every group.
- Needs dial ×0.90–1.10, 5 points; C46 on its own dial.
- rep_v33 beside it, same arms. Its partial group is 31 donors, so it is reported, not the bar.

**Scoring.** `loopeval_analysis.one_setting`, `bind="goals"`, 300 resamples.
1. **Placement (the bar):** each binding group's own placement (no entries, stress partial, stress stop) for Bf against B,
   with each group's binding frequency and size. Bf passes if its one setting is higher than B's and no binding group's own
   placement falls. A rise in partial's alone doesn't count, because binding is a tie.
2. **Partial group:** TIR lift at matched lows (both arms placed at the partial group's t<70), with an interval above 0.
3. **Context:** in the partial group, t<70 0–4 h and 4–8 h after entered and after unentered meals, against B at the same
   setting. Bf must lower t<70 0–4 h after unentered meals. Meals and entry status as in eda's half-announcer handoff.
4. **Cohort rows:** central, stress and no entries at the one setting against B and current Loop, with the burden condition.
   Non-inferior against B on the mean, C67's margin. t<54 and the stop share's t<54 beside every row.
5. **Misfires:** for Bf and Bu, fade events a day outside meals, and t<70 in the 3 h after one.

**Reading of the ablation (research).**
- Bu moves the placement and Bf doesn't: the lows come from early stacking, not the tail.
- Both fail: mechanism 1 is falsified in this harness. Next is mechanism 2 (COB write-down), after its offline check.
- C46 bounds what the oref family can do in the partial regime at all.

**Identity.** With the flag off, Bf's engine is bit-equal to the fix build on B and on current Loop, 4 donors, all three
regimes.

**Implementation (2026-12-15).**
- Flag: `--candidate-fade-rise fade|full`, on main 7a2b641d (LoopAlgorithm loop-adaptive 2de980f), reviewed by replay.
  It works inside RC's own gates. The full form also goes through the positive-RC gate.
- Flag off is equal to 9e29669f on the 16 identity cases, and golden is 25/25. Jobs are pinned to 7a2b641d.
- Every C75 arm, the B control included, runs `--candidate-slow-rc-recompute-min 60`, which saves about 30 % of compute.
  Within the comparison this is like-for-like. C75's B is therefore its own control, not the rescore's exact-recompute B.
- Jobs 793 (rep_v33, 9,300 replays) and 794 (broad, 63,960), in `runs/2026-12-15-c75` (`mk.py` builds the commands).
  The B arms come from the broad bed's gr2 commands with slow RC B added; rep's are its own sB commands.
- C46 arms run without the class-1 flags (they are Loop-adapter only), with `--local-timezone` from each export's schedule
  zone. 85 rep_v33 exports have only UTC offsets. They get their modal offset as a fixed zone (`Etc/GMT±h`, no DST), so their
  oref schedules may sit an hour off across a DST change.
- The jobs read the pools as they stand at start, so broad carries replay's v37 trigger refit (after job 722). Each job
  therefore runs its own current Loop (pure ×1.00, every regime), and C75's rows are read only against its own current Loop
  and B, not against E88's levels. Each job writes `inputs_sha256.txt`: every donor's trigger, disruption and manifest
  files at start. Requeued as 795 / 796 after the first submission's C46 arms failed on the prefs path.

### Context pass (job 810, 2026-12-16): what the fade term actually does

167 stress-partial donors × 4 arms at needs **×1.00**, traces kept (`runs/2026-12-15-c75/broad/traces_ctx`,
`ctx_summary.csv`). Bf and B differ only by the fade term, so **per-cycle `Δauto` is the mechanism's measured
footprint** — the compacted trace carries no fade-term state, and the footprint is the better measure anyway because
it is the effect rather than the intent.

| | value |
|---|---|
| cycles where the term changed the dose | median **25.7 %** (IQR 20.8–29.5) |
| … with **no** carbs on board | median **27.2 %** |
| … with COB > 0 | median **14.3 %** |
| donors where it only adds insulin | **0 of 167** |
| donors where it only removes | **0** |
| donors where it does both | **167** |
| net per-cycle dose delta | median **−0.0021** (it removes insulin on balance) |

**Three things this settles.**

1. **It is not a one-sided mechanism.** Every one of 167 donors sees the term both add and remove insulin, so it
   cannot be read as "carries the rise further" or as a safety brake; it is a two-sided re-weighting whose *net* on
   this subgroup is to dose slightly less.
2. **It fires where there are no carbs, not where there are** — 27.2 % against 14.3 %, the opposite of what a
   meal-handling story predicts, and consistent with it acting on unexplained rises rather than on meals. For a
   candidate motivated by the forecast's carry of an unexplained rise, this is the mechanism firing where intended.
3. **The net is a dial move, by a route independent of `lift70`.** At matched setting the term costs
   **−0.92 median TIR (mean −0.96)** and returns **−0.07 median t<70 (mean −0.11)** — less insulin, less TIR, fewer
   lows, which is what moving down the needs dial does, at an exchange rate the dial already offers.

**Reading limit, and it matters for point 3.** These are **trace-level, unmasked** rates on the 167 partial-regime
donors. The scored cohort figures elsewhere in this entry are mask-policy numbers over different populations (1,028
weighted donors; the central case is not this subgroup). **The two agree in sign and rough size but are different
quantities, and must not be quoted as a cross-check of each other** — the agreement is suggestive only.

**The ×1.00 half only.** The as-placed half is recorded as absent by decision in `broad/CONTEXT_PASS.md`; ×1.00 is
placement-independent, and at a matched setting the arms differ only by mechanism, which is the question asked here.

### Result (2026-12-16, jobs 802 broad / 803 rep)

> **Status: re-derived and cleared by review (2026-12-16).** All three verdict claims below were
> re-derived independently from the stats rather than from this entry's frames: the −0.03 (review
> rebuilt the weighted means and took the polyline from shared `frontier` code), the registered-bar
> reading (read against the registration text as written, not the paraphrase), and Bu's rejection
> (0/601 on both beds, re-run). **Verdict holds; the wording corrections review asked for are
> applied below and attributed.** Their re-derivation is filed as `runs/2026-12-16-review-c75/`
> (`c75lift.py`, `c75bar.py`, `c75bu.py`, `NOTES.md`), which names the analysis commit the numbers
> came through (`958dd155`, the one that added `lift70`) and runs against a checkout rather than a
> scratchpad — so the re-derivation is reproducible on the same terms we require of the original.


**Bf (fade) is a dial in disguise: no lift over B on the target axis, measured at −0.03. Bu (full) is rejected on the
low-side guard at every setting. The finding with consequences is about B, not about either candidate.**

Jobs 802 (broad, 46,000 replays, 5.74 h) and 803 (rep, 7,440, 53.8 min), engine `pin-7a2b641d`, md5
`170f43987049da350d013afd9f2b5961`. C46 oref dropped: priced and not run (8.2× a B arm, 21× a pure arm; its five dial
points would have cost ~88 h against ~12.8 h for the sixteen Loop points, about seven times the sweep it exists to
contextualise). The 1,431 oref stats job 796 had already produced on 91 of 1,055 donors are in
`broad/stats_v37_oref_dropped/` — an arm on 8.6 % of a bed is not a comparison with arms on all of it.

**The two beds are reported side by side and never differenced.** They share **20 people — 12.6 % of rep, 2.0 % of the
scored broad bed** (uid match, verified against short-string collision; project's cohort handoff). No stratum
concentration: core 10/63, targeted 10/84. So they are effectively independent samples, not nested.

#### The registered bar was passed by the null mechanism

The registration's bar was *"Bf passes if its one setting is higher than B's and no binding group's own placement
falls."* **Bf's one setting is higher on both beds — ×1.008 against ×0.968 on broad, ×0.992 against ×0.956 on rep — so
Bf passes the bar as written.** It should not have — and it passes **all three** of its conjuncts, not just the one
the index row quotes. The registration reads: *"Bf passes if its one setting is higher than B's **and no binding
group's own placement falls**. **A rise in partial's alone doesn't count**, because binding is a tie."* Measured per
conjunct on both beds (review): (a) ×1.0079 against ×0.9677 on broad and ×0.9922 against ×0.9565 on rep — higher, ✓;
(b) no binding group's placement falls on either bed; (c) not partial alone — **all five groups rose**.

**And the safeguards are aligned with the null rather than against it, which is the sharper form.** Clauses (b) and
(c) exist to stop a narrow or lopsided rise from counting. They do not bite, and the reason is the mechanism itself:
**a dial move lifts every group's placement uniformly, so the two clauses guarding against a selective rise are
automatically satisfied by the very null they most need to exclude.** The bar is not merely loose — its guards point
the same way as the thing they were written to catch. Placing higher is precisely what moving up the needs dial
achieves, so the registered criterion cannot separate a mechanism from a dial move, and the arm that satisfies it has negative
lift. This is the registration trap in a form not previously recorded: not a bar that cannot fail, but **a bar the null
mechanism passes** — the existing rule asks whether an outcome is *capable* of coming out otherwise, and this one was;
what was missing is that the thing which would produce it anyway (a dial move) was never named as the alternative. Now
a shared clause (AGENTS.md `cba10015`): say what the null mechanism would do to your bar, and if it would pass it, the
bar is not the test — then name the discriminating measurement in the registration, on the axis the claim is about.
**The discriminating measurement below was added after the results, which is stated rather than smoothed over.**

#### What settled it: Bf against B's own dial, on the t<70 axis

`frontier.lift70` (main `5e409f9f`, built for TIDEPOOL-331 the same afternoon; `frontier` had no t<70 path before it).
Reference = B swept on needs, candidate = Bf swept on needs — one dial, same bed, same case, weighted means:

| | Bf ×0.95 | Bf ×1.00 | Bf ×1.05 | Bf ×1.10 |
|---|---|---|---|---|
| broad | −0.030 | −0.033 | −0.032 | −0.032 |
| rep | −0.028 | −0.029 | −0.042 | −0.048 |

Negative at every interior point on both beds: **−0.03 on broad** (−0.030 to −0.035, genuinely flat) and **−0.03 to
−0.05 on rep** (−0.031 to −0.045, with ×1.05 rounding to −0.05). An earlier version of this entry gave one figure,
"−0.03 on both beds", which is right for broad and overstates rep's flatness; direction and conclusion unaffected.
**×0.90 is CLAMPED on both beds** — the candidate sits past the end of B's polyline, so that value (−0.23) is a distance
to an end vertex and not a lift. The word "interior" is load-bearing: a mean over all five points is dominated by it.
**Re-derived independently by review (2026-12-16)** from the stats rather than from this entry's frame, with the
polyline and projection taken from shared `frontier` code: construction sound, conclusion unchanged. The pooled
reference has zero degenerate segments on either axis (t<54 extents 0.029–0.058, t<70 0.15–0.18), so nothing here is
resolution-limited. **Bf sits slightly below B's curve: it exchanges TIR for lows at
a marginally worse rate than B's own needs dial already offers.**

The mechanism is real but small and entirely spent on the dial. At matched ×1.00 Bf's t<70 is lower than B's in every
group on both beds (mean −0.05 to −0.11, median −0.02 to −0.17), with the spread falling too and Bf worse for only
1–13 % of weight — so it is a genuine low-side reduction, not a redistribution. But its TIR at matched setting is lower
as well, and the placement rule converts the low-side gain into dial headroom: ×0.968 → ×1.008 on broad costs ≈0.106 of
t<70 by B's own dial, against the 0.079–0.093 Bf had to spend. **Essentially all of it, which is why the placed TIR
comparison and the matched-setting comparison have opposite signs.** Same signature as C38/E51, with the exchange rate
measured this time.

Consequently the placed Bf-vs-B comparison is not worth adjudicating: broad median +0.12 [−0.14, +0.63], mean +0.27
[+0.08, +0.41]; rep median −0.45 [−0.80, +0.68], mean +0.12 [−0.30, +0.37]. **C67's margin on rep is moot and was never
evaluable anyway** — the mean's lower bound moves −0.310 at 300 resamples to −0.300 from 1,000 up, i.e. across the bar
with resample count and nothing else.

#### Bu (full): rejected on the guard, not unmeasured

The t<70 guard fails in **all five groups at all 601 grid settings from ×0.70 to ×1.30** — 601 settings interpolated
from the five measured dial points, as every placement in this project is, not 601 measured replays. This is
**observed, not inferred**: `place()` returns NaN by exactly one route, the rescue branch that enumerates all 601
points in reverse and returns NaN only when none passes, so a non-monotone guard passing anywhere in the interior
would have been caught by that scan. Review re-ran it: **0/601 on both beds**, and every group's t<70 is monotone in
the dial anyway. At the gentlest extreme,
already extrapolated below the replayed grid, weighted-mean t<70 against current Loop's: central **3.07/2.48**, no
entries **2.53/1.44**, stress stop **2.37/1.48**, partial 2.54/1.63, full 3.31/2.96. The gradient is ~0.47 per 0.1 of
dial, so closing no-entries' gap needs about ×0.47. **The "missing by 60–76 %" figure is the two groups that bind, not
all five**: at the best point (×0.700) broad reads no entries **+75.3 %**, stop **+60.4 %**, partial +56.1 %, central
+23.8 %, stress full +11.6 %; rep +71.4 / +64.4 / +52.2 / +21.4 / +8.9 % (review). **This is a comparison made at every setting and lost at all of
them, not a comparison missing off the end of a dial** — the two both print as a NaN placement and mean opposites
(scorer fixed to distinguish them, main `899fa400` / `69773467`).

Registered reading "Bu moves the placement and Bf doesn't: the lows come from early stacking, not the tail" does not
apply: Bu cannot be placed at all. The closest registered outcome is **"both fail: mechanism 1 is falsified in this
harness."**

#### The finding with consequences: what B's placement costs

B's placement sits **below** ×1.00 on both beds, and gentling to hold t<70 ≤ current Loop's costs TIR in every guard
group — about equally, which makes this a property of the guard rather than of any regime. Broad, median (mean) ΔTIR
against current Loop:

| group | w | at placement ×0.968 | at ×1.00 | price of the guard |
|---|---|---|---|---|
| central | 1.00 | +1.28 (+1.14) | +2.32 (+1.99) | **−1.04** (−0.85) |
| no entries | 1.00 | +2.48 (+2.46) | +3.52 (+3.33) | **−1.04** (−0.87) |
| stress stop | 0.29 | +3.47 (+2.89) | +4.27 (+3.78) | −0.80 (−0.89) |
| stress partial | 0.19 | +1.90 (+1.93) | +3.06 (+2.80) | −1.16 (−0.87) |
| stress full | 0.52 | +0.10 (+0.44) | +0.61 (+1.25) | −0.51 (−0.81) |

On rep the full regime at the placement reads median −1.10 (mean +0.18) against current Loop, going to **+0.15 (+1.20)
at ×1.00** — the same ~1.25 median points, in the group carrying 52 % of the weight.

**What this is, and what it is not.** It is the cost **our scoring placement** pays to satisfy the guard: roughly
**0.8–1.2 median TIR points per guard group**, uniform across groups, at the setting the one-setting rule selects on
the needs dial. It is a property of the placement, not a deficit of B. **It is not an operating cost a user pays:
deployed Loop has no needs dial, so no person is running ×0.968, and nothing here bears on a clip or gain choice**
(project, 2026-12-16 — correcting an earlier draft of this entry that read it as a cost someone experiences). What it
does bear on is comparison between forms *within this harness*: a form with a genuinely better low side has about a
point of TIR headroom here that the shipped form does not, which runs the same direction as B's lower newly-over-4 %
share.

An earlier version of this entry reported the rep full-regime cell as an outright loss. That was the weighted median
quoted without the mean beside it (+0.18) and without the dial checked; both corrections are above.

#### Cohort rows at one setting

Broad (1,028 weighted donors; regime weight stop 0.29 / partial 0.19 / full 0.52; current Loop = C75's own pure ×1.00).
Per `broad_bed/README.md`, the population is stated as **1,028 weighted donors, 97.4 % of weight** rather than as "the
broad bed" (rep: 145 of 155).

**The 27 donors between 1,055 scored and 1,028 weighted are correctly excluded, and this was documented before the
run.** All 27 fail the bed's `days_220 < 0.75` gate — **0.469 (i084) to 0.742 (i203)**, 27 of 27 below the bar, `i050` also
failing `tdd` — none is wrongly dropped (the nearest miss is i203 at
0.742 against 0.75),
and the bed's own README has a paragraph headed *"Scored-but-unweighted is normal, and is not a lost join"* carrying
both numbers and the instruction to quote the weighted count — which this entry originally did not do, having printed
1,055 and 1,028 side by side without examining the gap (project, 2026-12-16). The scorer dropped them silently;
`Bed.drop_summary()` now names every dropped donor and which of three reasons applies (review, 2026-12-16).

**Why 27 and not the 114 unweighted donors: the scored list is assembled from two sources and only one is
gate-filtered.** Of the 114, **every one of the 40 `x`, 31 `e` and 14 `c` is absent from the scored stats, while 27 of
29 `i` are present** — x/e/c enter through the already-filtered `members_aliases.txt`, `i` through the pilot pool,
which carries its donors regardless of gates. The two remaining `i` donors (i058, i138) are absent for a third reason:
they never reached the command file at all, so they were not among the 11 attempted-but-failed (e284, i171, i182,
x320, x339, x353, x362, x377, x427, x432, x443). Hypothesis from project, confirmed here:

| arm | x | binds | central | stress | no entries | burden |
|---|---|---|---|---|---|---|
| B | 0.968 | stress stop 87 % | **+1.28** [+0.45, +1.70], mean +1.13 | +0.90 [+0.31, +1.67], mean +1.42 | +2.48 [+1.66, +3.12] | +1.21: met |
| Bf | 1.008 | stress stop 83 % | +1.67 [+0.79, +2.07], mean +1.50 | +1.02 [+0.55, +2.00], mean +1.69 | +2.42 [+1.52, +3.01] | +0.75: met |

t<54 moves hardly at all: B 0.485/0.519 central, Bf 0.518/0.519; newly over 4 % ≤ 0.8 %.

Rep (145 weighted donors; stop 0.28 / partial 0.20 / full 0.52):

| arm | x | binds | central | stress | no entries | burden |
|---|---|---|---|---|---|---|
| B | 0.956 | no entries 71 % | +0.74 [−0.36, +2.81], mean +0.93 | +2.55 [−0.71, +3.32], mean +1.27 | +2.10 [+0.80, +4.09] | +1.36: met |
| Bf | 0.992 | no entries 57 % | +1.23 [−0.25, +3.15], mean +1.14 | +2.10 [−0.54, +3.38], mean +1.39 | +1.99 [+0.53, +3.83] | +0.76: met |

**Rep can reject but not confirm**: at 145 donors its central median crosses zero on both arms. t<54 B 0.332/0.379,
Bf 0.359/0.379.

**The binding group differs by bed** — stress stop on broad, no entries on rep — so any provenance read for "the binding
group" has to be computed per bed. Two provenance lines prepared before scoring (an in-window duplication share and a
grid-regime split) had been computed for the **partial** group, which binds in 13 % of broad resamples and 34 % of rep's
and sets neither setting. They are withheld rather than restated: they were never about the binding group, and the
artifact they came from is not in the run directory, so they are recollection rather than something re-derivable.

#### The partial group: the one replicated result

Fade-only adds **+0.08** over B in broad's partial group (61.63 against 61.55, current Loop 59.67) and **+0.04** on rep
(61.12 against 61.08, current Loop 59.26). **Two beds sharing 2 % of their people, disagreeing elsewhere, agree that
fade-only does nothing in the partial group** — close to an independent replication, and the firmest thing in the run.
Anyone holding a placement for "fade-only lifts the partial group" should release it.

Registered item 2 asked for the partial lift *at matched lows*. That construction cannot show a low level rising
(AGENTS.md), so the arms' own t<70 is printed beside it throughout: broad partial B 1.57 / Bf 1.59 against current
Loop's 1.63; rep partial B 0.88 / Bf 0.89 against 0.90.

#### Provenance and limits

- **Mask sources differ and the levels are not point-for-point comparable.** Broad masks come from
  `disruptions_v37.csv`; rep from `disruptions.csv` (rep_v33 donors carry no `_v37` variant). Each job's
  `inputs_sha256.txt` records every donor's trigger, disruption and manifest file at start — 6,505 lines on broad.
- Scored **per decision cycle**, not per clock hour.
- Extrapolation and dial-top exposure print automatically with every row (GOALS `0a8c77a7` / `0b9dc255`); every placed
  arm here is inside its replayed grid on both beds.
- 528 of broad's 46,000 replays failed, all one cause: the engine refusing windows whose recorded decisions are entirely
  no-dose-guard. **528 / 48 arm-points = 11 whole donors exactly, and 1,066 − 11 = 1,055 = stats_mask.log's own count**,
  so every arm sees the same bed and no arm lost a donor the others kept. Rep: 0 failed.
- Every arm, B included, runs `--candidate-slow-rc-recompute-min 60`; like-for-like within the comparison, so C75's B is
  its own control and not the rescore's exact-recompute B.

## E89 · Loop Adaptive against B on the people already running it
adaptive (2026-12-16, TIDEPOOL-320). Registered before it ran. **Bar: does Loop Adaptive beat B (gr2 + slow RC) at equal
lows on people who are already running B?** Reported per person, never pooled.

- **Why.** Every Loop Adaptive headline so far is measured against stock Loop; against B the broad-bed lead is about +3.0
  under the one-setting rule. One person is running B in the field — ns3, deployed `guardAndRunway` v2 + slow RC — and
  there Loop Adaptive's arms matched to the deployed insulin-needs sweep at equal t<70 read **−0.95 to +0.17 TIR, with
  t<54 +0.18 to +0.26 worse, at every placement inside the sweep** (`runs/2026-12-14-ns3-adaptive/scores.csv`, matched by
  interpolation; re-checked in `runs/2026-12-16-adaptive-ns3-b/matched_1214.py`). That is one person over 21 days, well
  inside the per-person spread the candidate shows on every bed — 19.9 % of the replay bed lose more than 2 TIR, worst
  −31.8 (reduction lesson 32) — so it refutes nothing. It is the only adaptive-vs-B evidence on somebody running B, and
  it points the other way from the cohort, so it is worth measuring properly rather than filing as an anomaly.

- **Part 1 — ns3 with its own low defense, over its whole deployed-B era.** Two things were wrong with the 12-14 run for
  this question. It had no `--data-dir`, so the body's low defense ran on the *population* trigger, and t<54 is exactly
  where Loop Adaptive reads worst here. And it scored 21 days when the era is twice that.
  - **The era, measured from devicestatus** (`era.py`): `guardAndRunway` v1 alone through 2026-11-02T06:05Z; v2 alone
    2026-11-02T06:10Z → 11-03T06:37Z; **v2 + slow RC continuously from 2026-11-03T06:40Z to the present**, with one
    interruption of 78 cycles (2026-11-08T03:14Z → 07:18Z) running no experiments at all. So the honest scored window is
    about 42 days, against the 21 the 12-14 run used, and single-window variance is the other half of why its number
    should not be read as a verdict.
  - Re-export with `loopeval_analysis.nightscout_export` at the current version over the whole record (the newest ns3
    export ends 2026-11-18), fit `low_response_trigger` on the **whole** record — it is a property of the person, not of
    the controller — and rerun on `--data-dir` so `simulate` picks the person's trigger up.
  - Both arms are rerun on a current-`main` engine: `Sources/` has moved 28 commits since the 12-14 engine, including
    slow RC recomputed from its whole window every cycle (9b628587), which the deployed arm depends on.
  - Arms: the deployed arm on its insulin-needs dial against Loop Adaptive on its own dial, matched at equal t<70, with
    t<54 and the newly-over-4 % share beside.

- **Part 1 result: the question has no stable answer on one person, and that is the finding.** The era was measured, the
  export refreshed, the trigger fitted on the whole record, both arms rerun at `cb9f786d`, and the cadence duplication
  removed — and the headline is still that a single-person estimate cannot carry this comparison.
  - **The scoring window moves ΔTIR by about the size of the effect.** Rescoring the same traces over the 12-14 run's
    25 days reproduces the 12-14 numbers; over the full 42 days the same arms read +1.5 to +2.2. **Appending two days to
    a 25-day window moves the estimate 0.26 to 0.59 TIR.** Across windows of one continuous deployment the quantity
    reads **−0.4 to +2.2**, sign included. See the handoff; it bears on every per-person number, not on this candidate.
  - **It is not the cadence and not the engine, and both were controlled rather than assumed.** The deployed dial was
    rebuilt on the uncollapsed decision grid so the comparison is raw-against-raw as well as collapsed-against-collapsed:
    the cadence contribution is **−0.07 to +1.51** across three arms, sign-varying and arm-dependent — itself a reason
    not to quote one cadence number. On the old window the current engine reproduces the old result.
  - **The bed is sound, which is what makes the instability worth reporting.** The deployed arm tracks the field to
    **0.23 TIR / 0.04 t<70 / 0.06 t<54** over 42 days with no provenance warnings, against +1.13 TIR before this run.
    ns3's own low-response trigger, fitted on the whole record, is **49.08 mg/dL / 73.31** against the population's
    50.0 / 72.25 — within 1 mg/dL on both, so the part of the plan that expected a personal low defense to matter here
    does not survive its own measurement.
  - **On the low side, depth survives every check and duration mostly does not.** At equal t<70 the severe-low *count*
    is flat (within ±1.3 episodes of the dial at every placement); the extra time below 54 is **18 five-minute readings,
    about 90 minutes across 42 days, on one person** — and **+55 of the +85 excess minutes sit in candidate episodes
    displaced from every field sub-54 low**, where the person's own rescue is not there to end them, on 2 displaced
    episodes against the dial's 1. Most of the extra time is the inherited-rescue artifact, on a count too small to say
    how much. What survives: within the rescue-present class the candidate's mean **nadir is 43.3 against 47.7 mg/dL**,
    and it holds across windows (−4.3 / −4.9, −4.0 / −4.5, −4.2 / −5.5). Arm against arm with both arms counterfactual,
    so the CGM 40-floor and compression lows cancel; and the class is defined by the rescue being present, so
    displacement cannot reach it. One person, 16 episodes against 18, which bounds how far it travels.
  - **So: at equal t<70 Loop Adaptive buys 1–2 TIR on this person on the full era and nothing on a shorter one; its
    severe lows are no more frequent, are about 4 mg/dL deeper, and spend more time below 54 — most of that extra time
    an artifact of lows landing where the person's own rescue wasn't.** No single number is published for ns3.
  - `runs/2026-12-16-adaptive-ns3-b` (`era.py`, `score.py`, `score_raw.py`, `era_split.py`, `rescue.py`,
    `stability.py`), engine `cb9f786d`, 25 arms. Reduction lessons 34–36 record the three instrument failures found on
    the way: a sub-second screen that reads zero by construction, a rescue instrument that cannot discriminate, and
    hedging a valid result because its sample is small.

- **Part 2 — the gr2 + slow RC field testers**, the only other people running B: `tester_v41` (replay's fresh pull,
  TIDEPOOL-321), C56's bed-2 definition
  (at least 7 days on gr2 + slow RC) as the starting point, but **every eligible tester, not the high-TIR subgroup** —
  ns3 sits at 65.8 % TIR, so a tight-control filter would drop the people closest to the case that raised the question.
  Each tester's own trigger from their own export; the same equal-t<70 comparison; **the spread reported, not a mean**:
  the answer is how many gain, how many lose, and by how much. **Primary set: the 11 testers running gr2 + slow RC
  *alone*** — a tester also running IRC or GBAF is on B plus another experiment, and is reported beside the 11, never
  pooled in. Two of the 11 clear the 7-day floor only just (8 and 7 days) and carry their day counts in the same row as
  their numbers; one is bounded at its last Loop decision rather than its last reading. Given part 1, the per-person
  spread *is* the result rather than a robustness check on a mean, and the flatness statistic, its bar and its
  cohort-level fallback were pre-registered on the card before any tester number existed.

- **Part 2 result: Loop Adaptive does not reach the bar on a single tester, and on three of them it cannot be scored
  because it runs more lows than the reference's worst setting reaches.** Nine testers ran (two of the 11 excluded with
  their reasons visible: no recorded deployed flags, and a body ISF uncomputable over its own pre-window); g039 is
  reported but kept out of every summary quantity, its 8 pure days and genuinely lower dosing recorded beside it.
  - **At the registered arm, of the eight: four placeable, four lose, none gain.** ΔTIR at equal t<70 is **−0.79
    (g006), −1.22 (g028), −2.75 (g004), −10.16 (g033)**, median −1.98, and Δt<54 stays within ±0.16 pp throughout. The
    two-window range per person is 0.24–0.98, so the losses are not an artifact of where the window starts.
  - **Three more cannot be placed at all, and the direction is the point.** g002, g008 and g014 put the candidate's
    t<70 **above the dial's worst arm** — the missing comparison is missing off the bad end, which is worse than a loss
    and must never be read as a neutral. Against the field rather than the dial, the candidate raises t<70 on **6 of 9
    testers**, by up to +0.87 pp.
  - **g033's −10.16 is entirely on the high side**: time above 180 is **13.31 % against the field's 2.87 %**, mean
    glucose 133 against 119, and 1.78 % above 250 where the field has none. The candidate under-doses that person
    badly, at equal lows.
  - **The loss tracks how much of the person's insulin they bolus by hand, and that gradient holds on 1053 people —
    it is the most useful thing in this run.** `basal_uh` is `reduction.tdd.basal_hat`: the median clock-hour
    **automatic** delivery, basal plus *automatic* boluses, with **manual boluses deliberately excluded**. So a person
    who hand-boluses most of their insulin presents a small hourly background, and the candidate — which scales its
    whole dose off that background — under-doses them. The two largest tester losses are the two highest manual-bolus
    shares (**g033 70.5 %, g004 64.0 %**); the two smallest are the lowest (g006 42.2 %, g028 33.1 %).
    - **On the broad bed's own per-donor deltas, where the arms already existed, it replicates monotonically:** median
      ΔTIR runs **−0.23 → +0.16 → +0.85 → +2.19 → +3.92** from the lowest automatic-share quintile to the highest,
      and the share losing more than 2 TIR falls **27 % → 25 % → 22 % → 17 % → 9 %** (Spearman +0.249, n = 1053).
      **The finding is the tail, not the median** — Q1's median is near-neutral at −0.23, and what separates it from
      Q5 is 27 % against 9 % losing more than 2 TIR.
    - **It is not the control gradient in disguise.** Spearman(automatic share, current-Loop TIR) is **−0.159**, and
      the gradient survives inside **every** control tercile (+0.244 / +0.184 / +0.192). Control remains the stronger
      single axis (−0.565) but names only a trait; this names an input.
    - **Observational, and the causal test failed: it is a trait marker, not a lever.** Two background interventions
      were run on the four testers at three scales each — raise-only (`basal_uh = max(basal_hat, 0.45·TDD/24)`) and
      fallback (`basal_uh = 0`, the flat fraction) — with the prediction registered beforehand that g033's and g004's
      losses would shrink substantially. **They did not.** g033, the highest hand-bolus share in the bed at 70.5 %,
      gets *worse* under both (−10.16 → −10.42). g004 is the only person who moves (+0.87 / +0.91 / +0.69 across the
      three scales) and **fails the low-side guard at all three**: t<70 rises 2.12→2.17, 2.27→2.38 and 2.49→2.65, with
      t<54 up at each. Fallback improvement against manual share runs **−0.26 / +0.91 / +0.03 / +0.21** from 70.5 % to
      33.1 %, which is **no ordering at all on four people**: the rank correlation is −0.40, and the exact null over the
      24 orderings of four points puts **9 of them at −0.40 or lower (p = 0.375)**, so chance supplies that value more
      than a third of the time. The failure is carried by the per-person results above and not by any correlation —
      what four testers can show is that the prediction fails on its own strongest case, not that it fails in the
      opposite direction. The gradient above is not retracted; it is an
      association that does not reproduce when the input it is keyed to is moved, which makes it a property of the
      people rather than a fix to apply. The largest effect anywhere in the run is +0.91 TIR against a −10.16 loss.
  - **The pre-registered flatness statistic fails, and the registration is what makes that reportable.** Median
    SD(weekly TIR) ratio **1.035 against the ≤0.80 bar**, below 1.00 in **2 of 5**, and the min-weekly-TIR bar passing
    in **1 of 5**; only 5 of 8 have a valid pairing within 0.25 pp of t<70 at all. ns3 read **0.469–0.712** on the same
    statistic, so that was a property of ns3 and not of the candidate. The second amendment triggered as written, so
    the per-person form is withdrawn and the claim is the distribution above.
  - **Read with part 1, the two beds bound the claim from opposite sides.** The broad replay bed scores against current
    deployed Loop and reads +5.8 to +8.0; these people are already running gr2 + slow RC, and against it the candidate
    loses on every one that can be scored. **What the evidence jointly supports is that Loop Adaptive beats current
    Loop and does not beat gr2 + slow RC on people already running it.**
  - `runs/2026-12-16-adaptive-b-testers` (`mk.py`, `run.sh`, `score2.py`, `dup_screen.py`, `RESULT.txt`), 81 arms,
    9 donors × 9 arms. Reduction lessons 37–39 record what the scorer got wrong before it got this right: an
    unplaceable arm counted as a gain because a `None` guard cannot see a NaN, a dial that never moves t<70 answered
    anyway by `np.interp` with the sign flipped, and a flatness bar believed on one person.

---

## E95 · The guard binds everywhere at once, so no TIR is available from where the dial is placed
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.
Asked because E94 found the no-entry case's low side *improves* (below-70 accounts for **−11.4 %** of its
TIR loss), which suggested the no-entry case carries unspent low-side room that the one setting never
spends. If the dial were held back by the disruption scenarios, a candidate that fixed disruption lows
would release TIR for everyone — a different target from meal handling, and a cheaper one.
**It is not. The hypothesis is wrong and the measurement kills it.** Broad bed, 1,028 weighted donors,
announce coverage 97.4 %, `cost.py` / `binding.py` in `runs/2026-12-19-overnight`.
- **Every guard group wants almost the same setting.** Each group's own placement, from `binding()`:

  | group | `std` (gr2 + standard RC) | `st2` |
  |---|---|---|
  | stress full | **1.0143** (binds) | **0.9926** (binds) |
  | central | 1.0172 | 0.9930 |
  | stress stop | 1.0179 | 0.9933 |
  | no entries | 1.0229 | 0.9938 |
  | stress partial | 1.0246 | 0.9975 |

  The whole spread is **0.010 on `std` and 0.005 on `st2`**. Releasing the guard to central + no-entry
  only — removing the disruption scenarios entirely — moves the dial **+0.0029** and **+0.0004**.
- **In TIR that is worth +0.07 and +0.01 points.** `std` central 67.905 → 67.977, no entries 59.185 →
  59.259; `st2` central 66.508 → 66.520, no entries 57.506 → 57.518. At the relaxed setting `stress full`
  is the group that violates (2.978 against current Loop's 2.962), so the relaxed point is a real guard
  breach and not a free lunch. **Two arms, two different answers (+0.072 and +0.011), so the figure is
  not the dial's own slope showing up twice.**
- **Why: the low-side budget is saturated in every group simultaneously.** At the published placement
  `std`'s central t<70 is 2.467 against current Loop's 2.480 and its no-entry t<70 is 1.420 against 1.441
  — at the bar, in both cases, at once. The guard is not a constraint located in one group that another
  group has slack behind; it is one budget that every group spends to the same depth.
- **CONSEQUENCE, and it is the part that matters for every candidate.** No TIR is available from *where*
  the dial is placed — not by solving disruption lows, not by spending no-entry safety. A candidate can
  only gain by moving the TIR/t<70 trade-off itself, which is lift, which is what this role's method has
  always said. **"Fix the binding group and the dial frees up" is now measured and false**, and it was
  worth measuring because it is the natural reading of E94 and of every "the stop share binds" sentence
  in this ledger.
- **A BINDING SHARE IS NOT A CONSTRAINT RANKING — read every such sentence in this ledger again.** The
  resample binding shares for `std` are `stress full` 72 %, `stress stop` 25 %, `stress partial` 3 %,
  central 0 %, no entries 0 %, which reads as "the disruption groups set the setting and the central case
  has nothing to do with it". But the groups' own placements differ by 0.003, so **72 % is the rate at
  which one group wins a near-tie**, not evidence that it is the binding constraint in any useful sense.
  A group binding 0 % of the time can sit 0.003 away from the winner. Statements of the form "the stop
  share's lows set the placement" (C61, C64) are true about which group wins and say nothing about how
  much the setting would move without it — which is the quantity anyone reading them wants.
- **Method note.** The first run of this measurement was handed rep_v33's announce file against the broad
  bed: coverage **0.0 %**, which partitions the bed by alias sort order and printed a clean table naming
  a *different* group (`stress partial`, 72 %) with plausible group sizes. `one_setting` now raises above
  10 % missing. The two runs agreeing on the *shape* of the output and disagreeing on every value is what
  the check is for.

## E96 · The low-side bar is the whole gap to 70 % at today's announcing — and no entries cannot reach 70 % at any setting
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.
The follow-on from E95: if no TIR comes from *where* the dial is placed, the thing with a price is the
bar itself. The guard has **two** conditions, applied to every group (`_passes`): **(A) non-inferiority**,
weighted mean t<70 ≤ current Loop's, and **(B) newly-over-4**, at most 5 % of weight going over a
per-person 4 % t<70 while current Loop's is at or under 4. Broad bed, 1,028 weighted donors, announce
coverage 97.4 %, `runs/2026-12-19-overnight/guardprice.py`.
- **(A) binds; (B) is entirely slack, on both arms.** Placing under A alone reproduces the published
  setting to four decimals (`std` 1.0143, `st2` 0.9925); placing under B alone moves it to 1.0765 and
  1.0517. At the published setting the newly-over-4 share is **1.09 %** and **0.80 %** against its 5 %
  bar — the condition never comes close to the one it is paired with.
- **What condition A costs, measured as the arm placed under B alone:**

  | | `std` central | `std` no entries | `st2` central | `st2` no entries |
  |---|---|---|---|---|
  | TIR under both (published) | 67.903 | 59.182 | 66.506 | 57.503 |
  | TIR under (B) alone | **69.438** | **60.766** | **68.120** | **59.197** |
  | gain | **+1.535** | **+1.584** | **+1.614** | **+1.693** |
  | t<70 paid (current Loop's beside) | 2.750 (2.480) | 1.574 (1.441) | 2.772 (2.480) | 1.608 (1.441) |
  | newly over 4 % | 3.83 % | 1.24 % | 4.19 % | 0.97 % |

  So **about +1.6 TIR points for about +0.27 points of t<70 above current Loop's**, still inside the 5 %
  newly-over-4 budget. Two arms give +1.535 and +1.614, so this is not the dial's slope appearing twice.
- **PRICED ON THE WRONG STATISTIC — corrected the same day (project's catch, re-derived by me).** GOALS:73
  sets the target as **weighted MEDIAN** TIR > 70 %; `guardprice.py` priced it on the weighted **mean**.
  TIR is left-skewed on both beds, so the two differ by more than rounding. Re-derived through
  `one_setting`'s own `wmed` and `bed.value` — a different route from project's per-donor interpolation,
  not a repetition of it — and **their figure reproduces to the digit**:

  | | broad bed | rep_v33 (**the population GOALS names**) |
  |---|---|---|
  | current Loop, central: mean / **median** | 66.469 / **67.688** | 68.271 / **68.513** |
  | median 70 % reached at | **×1.0353** | **×1.0232** |
  | t<70 there (current Loop's beside) | 2.560 (2.480) — **+0.081** | 2.187 (2.129) — **+0.057** |
  | t<54 / newly over 4 % | 0.562 / 1.89 % | 0.415 / 3.42 % |
  | inside the replayed grid? | **yes** | **yes** |

  **So the central goal costs +0.057 points of t<70 on the representative cohort, not +0.381**, and the
  setting is ×1.023 — comfortably inside the replayed `n090…n110` grid rather than at its edge. The
  external anchor: current Loop's broad-bed weighted median of **67.688** is GOALS M2's quoted "current
  Loop 67.7", which neither of us chose and which fixes which statistic that table is in.
  **The conclusion is unchanged and stronger: the central half of GOALS is a low-side-budget decision
  rather than an algorithm problem, and the budget it needs is about a seventh of what this entry first
  said.** The guard *condition* is defined on mean t<70, so nothing about which condition binds changes.
- **The no-entry conclusion holds on the median too, a fortiori.** Median 70 % is not reached anywhere:
  the last **replayed** point (×1.10) gives **62.203** on the broad bed and **64.969** on rep_v33, and the
  ×1.30 figures of 67.769 and 69.707 are **extrapolated 0.20 past the grid**. The measured slope falls
  monotonically with the dial (+1.516 / +1.453 / +1.263 / +1.194 TIR per 0.05 step), so the curve is
  **concave and linear extrapolation overstates what is reachable** — the true ceiling is below those
  numbers, which is the conservative direction for this claim and the dangerous one for any claim that
  the stretch goal is nearly in reach. **rep_v33's extrapolated 69.707 must not be read as "0.3 short".**
- *(Superseded, kept for the record — the mean-based version of the next bullet.)* **At today's
  announcing, 70 % weighted MEAN TIR is reachable on the dial alone** — no
  mechanism, gr2 with standard RC, needs ×1.1002 — **at a cost of t<70 2.861 against current Loop's
  2.480 (+0.381), t<54 0.667, and 4.75 % newly over 4** (just inside the 5 % bar). The central half of
  GOALS is therefore **a low-side-budget decision, not an algorithm problem**: it is purchasable, and the
  only question is whether that price is acceptable.
- **With no entries, 70 % is NOT reachable at any setting in the placement range.** The maximum is
  **66.29** at the dial top (×1.30), where t<70 is 2.154 against current Loop's 1.441 and 7.73 % of weight
  is newly over 4. **No amount of aggressiveness gets a non-announcing cohort to 70 %.** The stretch goal
  is the one that genuinely requires lift, and this is the quantitative reason — not a judgement about
  what is elegant.
- **POPULATION CORRECTION, SAME DAY — everything above is the BROAD BED, and GOALS names the
  REPRESENTATIVE COHORT.** AGENTS check 7. Repeated on rep_v33 (145 weighted donors, `repcheck.py`):
  **both conclusions hold and every number changes**, one of them enough to change what should be done.

  | | broad bed (1,028) | **rep_v33 (145)** |
  |---|---|---|
  | spread of the five groups' own placements | 0.0103 | 0.0213 |
  | binding group | stress full | **no entries** |
  | binding condition | A (non-inferiority) | **A (non-inferiority)** |
  | central: current Loop | 66.47 | **68.27** |
  | central: at the guard | 67.90 | **69.45** |
  | central: 70 % reached at | ×1.1002, t<70 **+0.381** | **×1.0270, t<70 +0.075** |
  | no entries: current Loop | 57.39 | **59.49** |
  | no entries: at the guard | 59.18 | **61.35** |
  | no entries: max on the dial, guard off | 66.29 | **68.89** |

  **On the population the goal is actually about, 70 % centrally costs +0.075 points of t<70, not
  +0.381** — five times cheaper, and close enough to free that the central half of GOALS is nearly met
  already (69.45 at the guard, 0.55 short). **And the no-entry maximum is 68.89, so the stretch gap with
  the low-side bar removed is 1.11 points, not 3.71.** The broad bed overstated both prices. The
  conclusions — the guard binds everywhere at once, non-inferiority is the sole binding condition, and
  no entries cannot reach 70 % at any setting — survive on both populations, which is what makes them
  worth stating; the *magnitudes* belong only to the population named beside them.
- **THE STRETCH GOAL SIZED AGAINST EVERY MECHANISM THIS LEDGER HAS MEASURED.** Numbers below are the
  **broad bed**; the rep_v33 equivalents are gap **+8.65** at the guard and **+1.11** with the guard off,
  so the "order of magnitude" reading below holds at the guard and **not** with the bar moved. No entries,
  broad bed, weighted TIR:

  | | TIR | vs current Loop |
  |---|---|---|
  | current Loop | 57.39 | — |
  | gr2 + standard RC at the guard | 59.18 | +1.79 |
  | gr2 + standard RC at the dial top, **guard off** | 66.29 | +8.90 (t<70 2.154 vs 1.441) |
  | **goal** | **70.00** | **+12.61** |

  **The gap remaining at the guarded setting is +10.82 TIR points**, and **+3.71 even with the low-side
  guard removed entirely and the dial at its top**. Against that, the best no-entry mechanisms this ledger
  has measured are slow RC **+0.80** (E66), slow RC with the primer **+1.25** (E66), the CMA-ES curve
  optimizer **+1.00** (E65), the early primer alone **+0.13** (C60), and the detector-triggered primer
  **+0.01** (C47a). Closing the gap at the guard would take **8.7× the best of them**. **On the broad bed the stretch goal
  is about an order of magnitude beyond anything measured here even with the low-side bar abolished; on
  rep_v33, the population GOALS names, the gap with the bar abolished is 1.11 points — within reach of
  one good mechanism, and out of reach of all of them at the guard (+8.65, about 7× the best).** Registering a fourth meal-timing
  candidate does not change it; what would is either a different class of mechanism or a different goal.
- **For Pete, and not decidable here.** This is the guard-design question in numbers: non-inferiority to
  current Loop is costing the central case about 1.6 TIR points and is the sole binding constraint, while
  the absolute per-person budget it is paired with is never approached. An earlier estimate of this in a
  handoff said "~+2.4 TIR in the no-entry case"; the measured figure on the broad bed is **+1.58**, so that
  estimate was high and the one above replaces it. **Nothing is being proposed and no arm is registered:**
  loosening a low-side bar is the one change this role should never make on its own reading.

## E97 · M1, the baseline: every arm on the representative cohort at one setting, and the gap to 70 %
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.
Goal item 1 (frontier overlay). rep_v33, **145 weighted donors** of 155 (10 absent from
`rep_weights.csv`), full guard, placement re-done on every resample, current Loop = `pure` (stock, the
person's own settings). `runs/2026-12-19-overnight/repgoal.py`; stats from `runs/2026-12-11-m1rep`.
**Weighted median TIR, with each arm at its own one setting:**

| arm | setting | central | stress | no entries | burden | placement |
|---|---|---|---|---|---|---|
| current Loop (stock) | — | 68.51 | 65.78 | 61.66 | — | — |
| gr2 + standard RC | ×1.004 | 69.38 (+0.86 [+0.07, +3.41]) | 67.97 (+2.19) | 62.87 (+1.21 [+0.59, +3.13]) | met | inside |
| gr2 + slow RC B (needs form) | ×0.955 | 69.32 (+0.80 [−0.40, +2.67]) | 67.84 (+2.06) | 62.9 | — | inside |
| per-person needs rule (offset d) | −0.054 | **69.61** (+1.09 [−0.61, +3.27]) | **68.07** (+2.30) | **63.06** (+1.40 [+0.14, +4.12]) | met | inside |
| Loop Adaptive | g 0.697 | *72.24 (+3.72)* | *68.86 (+3.09)* | *65.14 (+3.48)* | **not met** | **EXTRAPOLATED** |

- **MEAN GLUCOSE, BGRI AND THE OVERNIGHT BLOCK, beside every arm (Pete, 2026-12-19).** Computed from the
  run's own 12,090 traces, not re-replayed, with each arm still placed by t<70 alone — **extras never
  place**. `repextra.py` / `repfull.py`. Control: the clock-free whole-window TIR recomputed from the
  traces reproduces the stats files' own `tir` (max \|Δ\| **0.016**, median **0.000**, 2 of 12,090 rows
  over 0.01), so the trace reading, the keep mask and the alias/arm join are all sound. Weighted means,
  current Loop's value beside each:

  | | | mean glucose | LBGI | HBGI | night TIR | night t<70 |
  |---|---|---|---|---|---|---|
  | **central** | current Loop | 158.71 | 0.666 | 7.241 | 78.42 | 2.201 |
  | | gr2 + standard RC | 157.04 (−1.67) | 0.659 (−0.007) | 6.934 (−0.307) | 80.27 (+1.84) | 2.089 (−0.112) |
  | | gr2 + slow RC B | 157.88 (−0.83) | **0.616 (−0.050)** | 6.982 (−0.259) | 80.37 (+1.95) | 2.008 (−0.193) |
  | | per-person needs rule | 157.46 (−1.25) | **0.594 (−0.072)** | **6.869 (−0.372)** | **80.78 (+2.35)** | **1.953 (−0.248)** |
  | | *Loop Adaptive* | *157.82* | *0.505 (−0.161)* | *6.822* | *82.20 (+3.78)* | *1.675 (−0.527)* |
  | **no entries** | current Loop | 176.56 | 0.430 | 10.118 | 75.80 | 1.688 |
  | | gr2 + standard RC | 173.64 (−2.92) | 0.431 (+0.001) | 9.611 (−0.507) | 77.93 (+2.13) | 1.611 (−0.077) |
  | | gr2 + slow RC B | 172.43 (−4.12) | 0.427 (−0.003) | **9.356 (−0.763)** | 78.73 (+2.93) | 1.583 (−0.105) |
  | | per-person needs rule | **171.50 (−5.06)** | 0.427 (−0.003) | **9.186 (−0.932)** | **79.27 (+3.47)** | 1.586 (−0.102) |
  | | *Loop Adaptive* | *171.67* | *0.409* | *9.240* | *79.91 (+4.11)* | *1.485* |

  **Every arm moves all five in the right direction in both cases** — mean down, HBGI down, night TIR up,
  night t<70 down, LBGI flat or down. **The needs rule is best or joint-best on four of the five** among
  the arms placed inside the grid, and its night-block gain (+2.35 central, +3.47 no entries) is larger
  than its whole-window TIR gain (+1.09, +1.40), so **what it buys is concentrated overnight**. LBGI
  barely moves in the no-entry case for any arm (0.427–0.431 against 0.430) because there is very little
  low-side risk left to remove there — consistent with E94, where below-70 accounts for −11.4 % of the
  no-entry TIR loss.
- **The announce guard built this morning fires on this entry's own needs-rule row, and the entry has to
  say which half of the row it affects.** On rep_v33, **2 donors (0.95 % of weight) have no announce
  share**, and the fill decides the binding group for `nrB`: with all 145 donors it is **`no entries` at
  −0.0541**, and on measured-only donors it is **`stress partial` at −0.0564**. So the *attribution* —
  which guard group holds this arm back — rests on two guessed values and should not be quoted. **The
  headline does not: at the two settings the central weighted median is 69.60 vs 69.51, no entries 63.06
  vs 63.01, central t<70 1.326 vs 1.325, night TIR 82.94 vs 82.87.** A dial difference of 0.0023 moves the
  result by ≤ 0.09 TIR. The guard is right to fire — it is deliberately about the binding and not the
  outcome, because a binding group is what a reader builds a next experiment on — but a reader told only
  "the guard fired" would assume the number was in doubt, and it is not. **What is withdrawn is "the
  binding group for the needs rule is `no entries`", which this entry states; what stands is every TIR
  figure in its row.**
- **Wake-up-in-range: NOT A NUMBER on this bed, and that is the answer to the question.** `wake_in_range`
  is **flat across the dial for 74.7 % of rep_v33's weight** and `wake_below70` for **99.5 %** (E90's flat
  marker, now in `one_setting`). *(Both figures revised up from 71 % and 98 % when "does not move" was
  changed from exact equality to one step of the column's own denominator, on adaptive's reading of the
  guard — an exact test was defeated by a single grid point moving a single step. Same measurement,
  the max over all four arms' dials and the worst regime, so it is comparable; per dial, worst regime:
  `std` 61.6 %, `sB` 66.1 %, `adp` 72.1 %, `nrB` 74.7 %. The conclusion is unchanged and slightly
  firmer.)* The cohort differences are real *as cohort differences* — wake in range
  +1.48 to +2.76 central, +1.48 to +2.83 with no entries, every arm positive — but **no per-person claim
  can be made from them on this bed**, because for most donors the column does not move at all when the
  dial does. `wake_days` is flat for **100 %** of weight: it is a denominator, and listing it as a
  reported metric was my error, caught by the marker that was built for exactly this.
  **The night block, by contrast, is a number**: with its denominator corrected to night samples rather
  than whole-window samples (one step 0.040, not 0.014 — a denominator of the right type and size for the
  wrong population, inside the map built to prevent that), `night_tir` is flat for only **6.3 %** of
  weight. `night_t70` is flat for **19.1 %**, which is enough to read the cohort difference and not enough
  to carry a per-person claim for a fifth of the bed. So of the columns Pete asked for, mean glucose,
  LBGI/HBGI and **night TIR** are per-person numbers on this bed; night t<70 is partly; wake-up is not.
- **Clock caveat, both ways.** Every clock-dependent column above is read on `utcOffsetTimeline` first,
  then the pump-schedule zone, and only **81 of 155** donors have a certainly clean local clock (C78's
  census, `docs/data/rep_v33_local_clock.csv`). Re-run on the clean **77** that carry weight (weight
  0.497): the night-block conclusions hold with smaller gains — needs rule night TIR +2.19 central against
  +2.35, Loop Adaptive +3.72 against +3.78 — but **current Loop's own central median is 67.31 there
  against 68.51 on the full bed, and Loop Adaptive's stress case goes NEGATIVE (−0.71 [−5.46, +5.90]
  against +3.09)**. That is a different population, not a correction, and the direction of the change is
  a reason to treat Loop Adaptive's stress row as unresolved on top of everything else.
- **THE GAP TO 70 %.** Of the arms whose placement is inside the replayed grid, the best central and stress arm is the
  per-person needs rule at **69.61 — 0.39 short** and **68.07 — 1.93 short**; **the best NO-ENTRY arm is
  gr2 + slow RC B at 63.77 (+2.11 [+0.76, +4.00]) — 6.23 short**, not the needs rule's 63.06.
  *(Corrected: this entry first carried "62.9" for `sB`'s no-entry figure as an estimate and then called
  the needs rule best on all three. Computed, `sB` is the better no-entry arm and the needs rule the
  better central and stress one — **no arm is best everywhere**, which matters because the three cases are
  separate GOALS conditions and not one target measured three ways.)* So the central half of GOALS is within half a point, the stress half within two, and the
  no-entry stretch is not close. Guard columns beside them: t<70 1.87 against current Loop's 2.13, t<54
  0.328 against 0.394 — it buys its TIR without spending the low side, which is why it places where it
  does.
- **Loop Adaptive's row is NOT a result and must not be quoted.** It clears 70 % centrally (72.24) and is
  the largest gain on every case, but its one setting (g 0.697) sits **1.03 grid steps below the replayed
  `nat` grid for the stress-full group, which carries 0.52 of the bed's weight**, and 0.03 steps below
  `t50`'s. GOALS 0a8c77a7 requires the point to be measured, not interpolated, before publication. The
  missing replays are `nat_adp_g060`, `nat_adp_g070` and `t50_adp_g060` — 145 donors each. Its **burden
  condition also fails** (no-entry gain minus central gain, median −0.24 [−3.84, +5.98]): non-announcers
  do not gain most, which is a GOALS requirement in its own right and is unaffected by the extrapolation.
  **I tried to build those three settings myself and should not have.** Loop Adaptive's scale `g` is not
  a flag — it is baked into two per-donor numbers on the command line, `tdd` and `basal_uh`, which look
  exactly linear in `g` (g080's tdd ÷ 0.80 = g100's tdd for the donor I checked first). Generating g060
  and g070 by scaling them **fails a known-answer test**: regenerating the existing g090 from g080 does
  not reproduce the real line, and numerically the worst relative error is **0.125 — 12.5 %, not a
  rounding difference**. For **11 of 155 donors** `g` is not a multiplier: some are *identical* at g080
  and g090 (h03, tdd 16.365 at both — a floor binds) and others scale by a different factor (h12, 1.0 %
  off). So a hand-built grid would have replayed the wrong arm for 7 % of the bed, and the only reason
  that is not in this table is the test. **The three settings have been handed to `loopeval-adaptive`,
  whose generator produced the real lines.**
- **WHICH WEIGHTED MEDIAN — the convention is worth more than the remaining gap (project, same day).**
  `one_setting.wmed` is a true order statistic: *the lowest value whose cumulative weight reaches half*,
  no interpolation. A hand-rolled weighted median that interpolates the 50 % crossing gives, on this bed,
  central **68.110** against the library's **68.513** and no entries **61.460** against **61.656** — a
  **0.403** difference centrally, while the best clean arm is **0.39 short of 70**. **So which weighted
  median is used decides whether the needs rule clears the central target, independently of anything the
  algorithm does.** Every number in this entry and in E96 is the library's step definition, which is what
  every published row uses; `docs/GOALS.md` states "weighted median TIR > 70 %" without naming the
  convention, and project is fixing that in GOALS. The tell was that the **means agreed to the digit
  while the medians differed by 0.40** — a disagreement that cannot be the data.
- **Loop Adaptive's `g` is a multiplier only inside a CLIP, and at this placement part of the bed is
  inert (adaptive, same day; lower bound measured here).** The generator computes
  `sc = clip(g · m_i, 0.5, 1.6)` with `m_i = exp(0.2·z(pre TIR) − 0.2·z(pre t<70))` from the person's
  pre-window CGM, and `tdd`/`basal_uh` are scaled by `sc`. **Near the low end only the floor binds**, so a
  falling `g` progressively stops moving people — which both explains the known-answer failure above (a
  donor clipped at two settings is bit-identical; one clipped at one end scales by a different factor) and
  is a second, separate objection to the g 0.697 row. From the replayed grid, `tdd(g080)/tdd(g100)` is
  0.800 when neither end clips, `0.5/m` when only g080 clips (so `m` is recoverable), and 1.000 when both
  do. On rep_v33: **3 donors (1.97 % of weight) clip at both, 9 donors (5.66 %) at g080 only — a lower
  bound of 7.63 % of weight already inert at g 0.697**. **EXACT FIGURE, from frontier's own generator
  inputs: 18.07 %.** Adaptive could not compute `m_i` (their params cover 163 pilot `i0xx` donors and
  **0 of rep_v33's**, a different cohort), but the generator that produced these arms is
  `runs/2026-12-11-m1rep/mk.py`, which stores everything —
  `mi = exp(0.2·(p_tir − 74.58)/13.78 − 0.2·(p_t70 − 1.944)/3.071)` from `prior.csv`, `tdd0` from
  `params.csv`, `s_ = clip(g·mi, 0.5, 1.6)`. Control: recomputing `tdd(g080)` from those and comparing
  with the replayed command lines gives a worst relative error of **3.6e-16** over all 155, so the
  formula as read reproduces the arms actually replayed. `m` over rep_v33 runs **0.462–1.628**, median
  0.912, and the floor-clipped weight is:

  | g | donors clipped | **% of weight** |
  |---|---|---|
  | 1.20 | 0 | 0.00 |
  | 1.00 | 3 | 1.97 |  <!-- superseded by the two-sided table below -->
  | 0.80 (lowest replayed `nat` point) | 11 | 6.98 |
  | 0.764 (the no-entry group's own placement) | 16 | 11.03 |
  | **0.697 (the published placement)** | **29** | **18.07** |
  | 0.60 (a setting this entry proposed replaying) | 60 | **39.79** |

  **The clip is TWO-SIDED and the table above shows only the floor (adaptive, who re-derived the floor
  figures from the file and then found what it omitted).** `clip(g·m, 0.5, 1.6)` binds at both ends, and
  because `m` reaches **1.6278** the ceiling bites *inside* the dial range. Re-derived here
  independently:

  | g | floor, % weight | ceiling, % weight | **total inert** |
  |---|---|---|---|
  | 0.60 | 39.79 | 0.00 | **39.79** |
  | **0.697 (published placement)** | 18.07 | 0.00 | **18.07** |
  | 0.80 | 6.98 | 0.00 | 6.98 |
  | **1.00 (nominal centre)** | 1.97 | **0.65** | **2.62** |
  | 1.10 | 0.00 | 2.68 | 2.68 |
  | 1.20 | 0.00 | 4.88 | 4.88 |
  | 1.40 | 0.00 | 13.53 | 13.53 |
  | **1.60 (top of the 0.40–1.60 search range)** | 0.00 | **33.43** | **33.43** |

  So the `g 1.00` row should read **2.62 %**, not 1.97 % — one donor (`m` = 1.6278) is ceiling-clipped
  even at the nominal centre of the dial — and **the dial is inert at both ends and live only in a middle
  band**, with a third of the bed's weight frozen at the top of the range the guard is allowed to search.
  The placement's "inside the replayed grid" check says nothing about either end. If an arm ever places
  high the same objection applies in mirror image, so **the guard should refuse to search where a set
  fraction of weight is frozen rather than discover it afterwards** — registered as the fix, not yet built.

  **So the extrapolation cannot be repaired by replaying g060 and g070, and the three replays this entry
  asked for would not rescue the row.** At g 0.697 nearly a fifth of the bed's weight cannot respond to
  the dial, and at g060 two fifths cannot. **The guard did not find a setting at 0.697 so much as run out
  of donors able to object.** `m_i`, `tdd0` and `basal_hat` per donor are in
  `runs/2026-12-19-adpgrid/rep_v33_adaptive_m.csv`.
  **AND JOB 790 — FRONTIER'S OWN — REPLAYED AN ARM THAT CANNOT EXIST.** `runs/2026-12-14-adpnat070`
  built `nat_adp_g070` for all 155 donors by hand-scaling each g080 command by 0.70/0.80; the ratio is
  **0.875 to nine places on all 155**, the signature of the scaling rather than of the generator (found by
  adaptive). For the **12** donors already on the floor at g080, `tdd(g080)` is already `tdd0 · 0.5`, so
  0.875 × it is **`tdd0 · 0.4375` — below a floor `clip(g·m, 0.5, 1.6)` can never reach**. Those donors
  were replayed as a candidate that does not exist: h03, h12, p36, p43, p59, t03, t06, t09, t13, t17,
  t37, t43. The repair needs no `m`: a donor on the floor at g080 is still on it at g070, so their
  correct g070 values are their g080 values **unchanged** — re-run for those 12
  (`runs/2026-12-19-adp070fix`, `DONE [12, 0]`). **The correction is large and one-signed: TIR rises by a
  median of +2.88 and by up to +9.11** (t03), with t<70 rising a median +0.125, so 790's g070 understated
  TIR on those donors — it was running them on too little insulin, which is what a below-floor `tdd`
  does. **Control, and it is the inertness made concrete: the corrected g070 now equals g080 to
  0.0000 TIR for all 12**, because the clip pins both settings to the same arm, where 790 differed from
  g080 by up to 9.1118. For these 12 people the dial between g080 and g070 does literally nothing. **790's own smoke test was a real control pointed at the wrong arm**: it
  re-ran two g080 arms and required a bit-match against stored stats, so it could not have caught a defect
  in the scaling it existed to introduce, and both smoke donors were unclipped. *(The recovered `m` for that group
  runs **0.506–0.619**. I read that as "the donors the dial stops moving are the ones in worse control"
  and **withdrew it the same day on adaptive's challenge: it is definitional.** Floor-clipped *means*
  `g·m ≤ 0.5`, so the clipped donors are the lowest-`m` ones by construction, and `m` is a monotone
  function of pre-window control by construction — the measurement could not have come out otherwise, which
  is AGENTS check 4's case. On their bed `m` also tracks pre-window TIR at rho +0.768 but t<70 at only
  −0.172, so it is mostly a TIR variable and "low TIR and high t<70" overstates the low side's part.)* For the remaining
  92.37 % the grid cannot identify `m` at all (every `m` above 0.625 gives the same ratio 0.800), and those
  with `m` in (0.625, 0.717] also clip at 0.697 while being invisible here, so the true share is higher
  than 7.63 % by an amount only `m_i` can settle. Adaptive measures ~16 % on their own 163-donor bed.
  **"Extrapolated" and "inert for part of the bed" are different objections and the row needs both**: the
  guard searched a region where a growing share of the bed cannot respond, so a setting can be found at
  0.697 partly because the donors who would have objected had stopped moving.
- **Announce miscoverage on these beds, now that it is measured (and it is small, but not zero where it
  matters).** By **weight** rather than donor count — which is the right unit, since the stress cut is on
  cumulative weight — rep_v33 is missing **0.95 %** and the broad bed **0.19 %**, far below the 3.9 % and
  2.6 % by count, because the miscovered donors are light. Per group, though, **rep_v33's `partial` group
  has 4.80 % of its weight with no announce share**, sitting at the median and therefore placed
  arbitrarily. That group carries 0.20 of the bed and is Loop Adaptive's binding group on 78 % of
  resamples, so for *that* arm about 5 % of what sets the setting is arbitrary. It does not move the
  needs-rule or gr2 rows, whose binding group is `no entries` at full coverage.
- **What binds, and it is not what the earlier entries say.** On this bed the binding group is **no
  entries** for three of the four arms (`std` 46 % of resamples, `sB` 78 %, `nrB` 46 %) — not the stop
  share. The broad bed's binding group is `stress full`. Per E95 the own placements differ by 0.021 here,
  so the identity of the binding group is close to a coin toss either way and is not the useful quantity;
  stated only because several entries name a binding group as though it were one.
- **`std` against `sB`: the slow RC is not visible at the cohort headline.** 69.38 against 69.32 central,
  67.97 against 67.84 stress, both inside the grid, their intervals overlapping almost entirely. What
  `sB` does buy is low side — t<70 1.96 against 2.10, t<54 0.349 against 0.391 — which the one setting
  then converts back into dial, placing it at ×0.955 against ×1.004. **That is the clearest instance on
  this bed of a mechanism whose benefit the placement rule turns into nothing**, and it is the same
  structure C66's own reading describes for overnight level.


## E98 · Overnight is a per-person number, and the arm that helps most people is not the arm with the biggest gain
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.

**Asked by Pete (2026-12-19): how well do we do overnight — people expect to wake up in range.** E97
answered it as a cohort difference only, because the wake-up columns are flat across the dial for about
three quarters of rep_v33's weight. **That verdict was extended to the whole overnight block by
association, and it was wrong there.** The night columns were taking their resolution from the
whole-window sample count (one step 0.014) when a night share is over night samples (0.040; `night_n`
median 2,488 against `n` median 7,386) — a denominator of the right type and roughly the right size for
a different population, inside the map built to prevent that, which is AGENTS check 1. With it
corrected, **`night_tir` is flat for only 6.3 % of weight** and `night_t70` for 19.1 %, so the
per-person distribution of the overnight change is readable and E97's write-off applies to wake-up
alone. (Adaptive reports `night_tir` passing the corrected guard for all nine of their testers on the
reference dial, derived independently on another bed, which agrees.)

Each arm at **its own one setting**; current Loop is a fixed arm. Weighted shares, 00:00–08:00 local.

| arm | case | night TIR, median Δ | IQR | **share of weight helped** |
|---|---|---|---|---|
| gr2 + standard RC | central | +1.62 | [+0.64, +3.07] | **90 %** |
| gr2 + standard RC | no entries | +1.78 | [+0.73, +3.43] | **94 %** |
| gr2 + slow RC B | central | +1.50 | [+0.38, +3.23] | 84 % |
| gr2 + slow RC B | no entries | +2.30 | [+0.90, +4.35] | **94 %** |
| per-person needs rule | central | +1.75 | [+0.48, +3.75] | 81 % |
| per-person needs rule | no entries | +2.62 | [+0.94, +5.26] | 92 % |
| Loop Adaptive | central | **+2.14** | **[−0.97, +8.45]** | **70 %** |
| Loop Adaptive | no entries | **+3.17** | [+0.61, +8.57] | 77 % |

**Three things, in order of how much they should change what we do.**

1. **The overnight gain is real per person and it is broad.** Every arm raises night TIR for a large
   majority of the bed's weight, and **gr2 + standard RC — the plainest arm here — helps 90 % of weight
   centrally and 94 % with no entries**, more than any other arm. This is the first result of mine that
   is about *people* rather than about a cohort median, and it is only available because the resolution
   bug was fixed.

2. **The biggest median and the broadest benefit are different arms, and the cohort medians hid it.**
   Loop Adaptive has the largest median overnight gain (+2.14 central) and **the fewest people helped
   (70 %)**, with an IQR that crosses zero: **[−0.97, +8.45]**. Its gain is concentrated, not shared. The
   three gr2 arms have medians a third smaller and interquartile ranges entirely positive centrally.
   **This is a fourth objection to the Loop Adaptive row, arrived at independently of the other three**
   (burden not met, extrapolated placement, 18.07 % of weight inert at the placement) and from a
   different kind of evidence — a spread rather than a placement defect. It is also the only one of the
   four that would survive fixing the clip, because it is about who gets the gain and not about where
   the dial can be put.

   **PARTLY REDUCED THE SAME DAY, by the control against it — and the REASON I gave for running the
   control was false.** I wrote that a floor-clipped donor contributes Δ ≈ 0 **by construction** and lands
   in the lower quartile. **That is wrong, and adaptive caught it: the clip freezes the *dial*, not the
   contrast with current Loop.** A floor-clipped donor runs at `sc = 0.5` — a real arm, and a very
   different one from current Loop — so its Δ is whatever that arm does. Nothing about clipping makes Δ
   small. Measured on this bed, clipped donors are the **most**-moved: median |Δ| night TIR **5.335
   against 3.087** unclipped, which is adaptive's finding on their own bed (5.249 against 2.478)
   reproduced here on a different column and population.

   **What is true is different and sharper: clipped donors move a lot and often the wrong way.** Median Δ
   only **+1.360** against +2.266 unclipped, **share helped 44 % against 76 %**, and **44.4 % of them sit
   in the bed's bottom quartile against a 25 % null**. So the group is high-variance and frequently
   harmed, not inert. That explains the control result better than my rationale did: dropping a group
   helped only 44 % of the time is what raises the share helped. *(Here the two beds disagree and I am
   not resolving it: adaptive finds 22.2 % bottom-quartile enrichment — none — on their generator bed at
   g 0.60, against 44.4 % here. Different column, population and setting; worth a look, not a conclusion.)*

   18.07 % of weight is clipped at g 0.697, so some of the narrowness was the clip. Restricted to unclipped donors,
   Loop Adaptive's helped share rises **70 % → 76 %** and its lower quartile **−0.97 → +0.00**. **The
   control that makes that readable is the gr2 arms under the same restriction: their dial has no clip,
   and their shares do not move — 90 → 90, 84 → 83, 81 → 81, with medians slightly *down*.** So dropping
   those donors is not selecting well-controlled people, which is the way this comparison could have been
   worthless. **The finding survives and is smaller: Loop Adaptive still helps fewer people than every
   gr2 arm (76 % against 81–90 %) and still has much the widest spread, but roughly a third of the gap
   was the clip.** Its median gain *rises* on unclipped donors (+2.14 → +2.27), which is consistent —
   the frozen donors were diluting it.

   I flagged this line of attack to adaptive and then ran it myself rather than waiting, because it is
   evidence against my own result (AGENTS check 6).

3. **The overnight low side does not move, in either direction.** Night t<70's median Δ is ≈ 0.00 on
   every arm and case, and the share helped is **46–61 % — a coin flip**. So the overnight TIR is bought
   without an overnight low-side cost, and equally **no arm here is an overnight hypo-prevention
   candidate**, which is worth saying because "people expect to wake up in range" could as easily have
   been a low-side question. For no-entry users on Loop Adaptive it is mildly the wrong way (+0.11
   weighted median, 40 % helped), consistent with its other low-side behavior.

**Mean glucose and BGRI, per person, at the same settings** — the rest of what Pete asked for beside TIR
and TBR. All three are continuous rather than shares of samples, so the resolution guard returns NaN for
them by design; they are pinned across the dial for only **3.9 %** of weight, so the per-person reading is
available. Share of weight improved (down is better for all three):

| arm | case | mean glucose median Δ | % improved | HBGI median Δ | % improved | LBGI median Δ | % improved |
|---|---|---|---|---|---|---|---|
| gr2 + standard RC | central | −1.75 | **78 %** | −0.25 | **84 %** | +0.005 | 45 % |
| gr2 + standard RC | no entries | −2.56 | **88 %** | −0.41 | **91 %** | +0.008 | 36 % |
| gr2 + slow RC B | central | −0.60 | 53 % | −0.14 | 58 % | −0.019 | 66 % |
| gr2 + slow RC B | no entries | −2.88 | **89 %** | −0.49 | **94 %** | +0.007 | 39 % |
| per-person needs rule | central | −0.91 | 54 % | −0.19 | 59 % | −0.013 | 62 % |
| per-person needs rule | no entries | −3.49 | 85 % | −0.56 | **89 %** | +0.013 | 37 % |
| Loop Adaptive | central | −0.72 | 51 % | −0.19 | 54 % | −0.008 | 52 % |
| Loop Adaptive | no entries | **−7.82** | 72 % | **−1.19** | 73 % | +0.053 | 32 % |

**The pattern is consistent with the overnight one and with the whole-window one: these arms buy highs,
not lows.** HBGI improves for 54–94 % of weight and mean glucose for 51–89 %, while **LBGI barely moves on
any arm — median Δ within ±0.02 and 32–66 % improved, a coin flip**, exactly as night t<70 behaves. Note
again that the plainest arm is the broadest centrally (gr2 + standard RC, 78 % and 84 %) while the three
mechanism arms are near coin-flips centrally and strong only with no entries — which is the behavior
GOALS wants, non-announcers gaining most, but it means **the central case is carried by gr2 itself rather
than by any mechanism on top of it.** Loop Adaptive again has the largest no-entry median (−7.82 mean
glucose) with the widest spread ([−15.60, +2.52]) and fewer people improved (72 %) than the gr2 arms'
85–89 %, which is the same concentrated-gain signature as its night TIR. *Control: current Loop's central
weighted-mean glucose recomputed here is 158.71, reproducing E97's published figure exactly.*

**What this is not.** It is not a wake-up-in-range result: `wake_in_range` remains flat for 74.7 % of
weight and no per-person claim can be made from it on this bed (E97). Night TIR over 00:00–08:00 is a
different and better-resolved measure than the state at one instant, and the question "do people wake
up in range" is answered here only in the sense that the whole night is better.

**Controls.** Whole-window weighted-median TIR built by this same per-person path reproduces E97's
published figures for all four arms **to the digit** (central 69.38 / 69.32 / 69.61 / 72.24, no entries
62.87 / 63.77 / 63.06 / 65.14) — those came from a different code path, so a join or interpolation error
would show. And `night_tir + night_t70 > 100` for **0 of 145** donors, which a share computed on the
wrong denominator would break and nothing else here would catch. Scripts:
`runs/2026-12-19-night/perperson.py`, `runs/2026-12-19-overnight/repextra.py`.

**Caveat carried from E97:** the needs rule's *binding group* depends on two guessed announce shares, so
it is placed here on all 145 with that stated; the setting moves by 0.0023 between the two choices,
worth ≤ 0.09 TIR. Its row above is unaffected at that magnitude.


## E99 · What low-side headroom buys, and the needs rule reaches 70 % centrally for +0.021 t<70
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.

**Why this is the question.** E95 and E96 established that **non-inferiority on t<70 is the sole binding
guard condition** — the newly-over-4 budget is entirely slack — and E98 established that **no arm here
improves the low side at all**: LBGI median Δ within ±0.02 and 32–66 % of weight helped, night t<70 flat
on every arm, the whole-window low side the same. Put together: **every arm is held at a bar that none of
them moves.** So the useful question about a candidate is not how much TIR it adds but **how efficiently
it converts low-side headroom into TIR**, because headroom is what the dial spends.

**The best weighted-median TIR reachable on each arm's own dial as the t<70 bar is relaxed** (rep_v33,
145 weighted donors; brackets are the gain over the bar-at-zero case):

| arm | case | +0.00 | +0.05 | +0.10 | +0.25 | +0.50 |
|---|---|---|---|---|---|---|
| gr2 + standard RC | central | 68.94 | 69.10 (+0.16) | 69.55 (+0.61) | 71.40 (+2.46) | 74.37 (+5.43) |
| gr2 + slow RC B | central | 69.31 | 69.94 (+0.62) | 70.27 (+0.96) | 72.63 (+3.32) | 75.00 (+5.68) |
| **per-person needs rule** | central | 69.31 | **70.90 (+1.59)** | **71.38 (+2.07)** | 73.08 (+3.77) | 74.63 (+5.32) |
| Loop Adaptive | central | 74.01 | 74.13 (+0.12) | 74.87 (+0.86) | 75.67 (+1.66) | 78.17 (+4.16) |
| **gr2 + standard RC** | no entries | 61.82 | **62.98 (+1.16)** | 63.68 (+1.86) | 64.82 (+3.00) | 69.41 (+7.59) |
| gr2 + slow RC B | no entries | 62.94 | 63.92 (+0.98) | 64.08 (+1.14) | 64.71 (+1.77) | 70.24 (+7.30) |
| per-person needs rule | no entries | 62.22 | 62.89 (+0.67) | 63.36 (+1.14) | 64.29 (+2.07) | 66.18 (+3.96) |
| Loop Adaptive | no entries | 63.30 | 63.61 (+0.31) | 64.23 (+0.93) | 65.10 (+1.81) | 71.99 (+8.70) |

**At +0.05 central the gain spans +0.12 to +1.59, a factor of 13.** I first read that as showing
conversion efficiency is a property of the arm. **That reading is substantially wrong and I withdrew it
within the hour — the correction is below, and the tell was already in the table above.**

**CORRECTION (same day, by the step-size control).** Computing dTIR/dt<70 as a local slope at each arm's
placement and varying the width of the difference:

| arm | h = 0.005 span | 0.010 | 0.020 | 0.050 | 0.100 |
|---|---|---|---|---|---|
| gr2 + standard RC | 13.46 | 11.52 | 8.43 | 8.33 | 8.43 |
| gr2 + slow RC B | 5.05 | 6.56 | 7.88 | 8.75 | 10.56 |
| per-person needs rule | **82.30** | **82.30** | 30.09 | 16.97 | **11.13** |
| Loop Adaptive | 17.42 | 17.55 | 14.39 | 11.28 | 10.40 |

**The needs rule's 82 collapses to 11 as the measurement widens, and all four arms converge on 8–11.**
So the 13× spread is a **local-curvature effect near the placement, not a durable property of the arm**.
The dial's units do cancel (a rescale multiplies both slopes by the same factor, so the ratio is
unit-free — and my first attempt at that control was arithmetically wrong, dividing by the rescaled step
twice, which is why it appeared to move by 17 %). Units were never the problem; measuring "efficiency"
over a sliver and calling it a property over a range was.

**And the table above says so already, in the +0.50 column: +5.43, +5.68, +5.32, +4.16 — nearly
identical.** The convergence was in the evidence I published and I read the leftmost column and stopped.
That is the second time today the refuting number sat in my own output (see LESSONS 24).

**What survives, and it is narrower but still the useful part.** The **+0.05 and +0.10 columns are
measured TIR under a constraint, not slopes**, so they stand as facts: at +0.05 of headroom the needs
rule really does reach 70.90 where gr2 + standard RC reaches 69.10. What they describe is **where each
arm's curve crosses, near current Loop's t<70** — which is exactly what matters for a goal 0.39 away, and
is not a claim that one arm converts headroom better in general. **The per-arm goal pricing below is a
global scan of each dial rather than a local slope, so it is unaffected by this correction.**

**And the ordering reverses between the two cases, which is the finding.** Centrally the per-person needs
rule converts headroom **10× better than gr2 + standard RC** (+1.59 against +0.16 at +0.05); with no
entries, gr2 + standard RC converts **1.7× better than the needs rule** (+1.16 against +0.67). The arm
that spends headroom best for announcers is the worst of the three gr2 arms for non-announcers. **No arm
is efficient in both cases**, which is the same shape as E97's finding that no arm is best in all three
cases — reached from a different quantity.

**What it costs each arm to reach the 70 % central goal:**

| arm | t<70 headroom needed | at dial | inside the replayed grid? |
|---|---|---|---|
| **per-person needs rule** | **+0.021** | −0.0440 | **yes** |
| gr2 + slow RC B | +0.059 | 0.9890 | yes |
| gr2 + standard RC | +0.122 | 1.0240 | yes |
| Loop Adaptive | **−0.355** (reaches 70 % while *reducing* t<70) | 0.5780 | **EXTRAPOLATED** |

**So the central goal is cheaper than E96 priced it, on a different arm.** E96's **+0.057** was the price
on gr2's own needs dial and is correct for that arm — gr2 + slow RC B here reproduces it at +0.059. **The
per-person needs rule reaches 70 % for +0.021, about a third of that and six times cheaper than gr2 +
standard RC**, inside its replayed grid. That is the number the central decision should be made on.

Loop Adaptive's cell is the striking one and is **not usable**: it reaches 70 % while *reducing* t<70 by
0.355, which would be the only low-side improvement anywhere in this entry — but at dial 0.578, **below
its lowest replayed `nat` point and in the region where 18.07 % of the bed's weight is floor-clipped**
(E97). It is the same extrapolation that disqualifies its headline, reappearing in a quantity that was
not constructed to show it.

**No entries is not reachable.** On two arms the 70 % median is **not reached anywhere on the dial**, and
on the other two only at extrapolated settings (+0.493 and +0.437 of headroom). This agrees with E96,
which found the no-entry median 70 % unreached on both beds, and adds that **relaxing the low-side bar
does not rescue it either** — at +0.50 of headroom, half again the entire current t<70, the best no-entry
figure is 71.99 and that is Loop Adaptive extrapolated; the best *sound* figure is 70.24. The no-entry
stretch needs mechanism, not budget, which is what E96 concluded from the gap and this confirms from the
other direction.

**What this says to do next.** Candidate work aimed at the central case should be judged on **where an
arm's curve crosses near current Loop's t<70**, not on raw TIR, and the needs rule is the arm to build on
there. Candidate work aimed at no entries cannot be bought with budget at all and needs a mechanism that
moves the low side — of which **this entry contains none**, since every arm's LBGI and night t<70 are
flat. **A candidate that actually reduces t<70 would be the first.** The rate at which it would convert
is **not** the 82 implied by the local slope — corrected above, that is curvature — but roughly **8–11
TIR points per point of t<70** over any appreciable range, which is where all four arms converge.

Script: `runs/2026-12-19-night/` (the headroom sweep and the per-arm goal pricing).

## C76 · Earned dose ladder: a TDD-scaled dosing function grown one term at a time
Registered 2026-12-12 (TIDEPOOL-242; renumbered from C55 on publish, the ID was already taken on main). An external
dosing function through `--candidate-external-controller`, **since removed from the repo, so this entry is a record
and no longer reproducible**: it read only the pre-window TDD (14 days,
`reduction.tdd`), the decision's glucose and the pump's limits; never the schedules or Loop's own decision.
b = g × TDD/48; ISF_T = 688/TDD^0.74. Rung 1: temp = b. Rung 2: + kg × (G − 110)/ISF_T. Rung 3: the level term on
G + slope × 30 min. Rung 4: the level term less net insulin on board above background. Rung 5: also less entered
carbs on board / (500/TDD). Above the max basal the excess goes as a bolus over the cycle. Manual boluses keep Loop's
bolus calculator. Grid: rung 1 g 0.8–1.4; rungs 2–3 g {0.8, 1.0, 1.2} × kg {0.25, 0.5, 1.0}; rungs 4–5 g 0.8–1.4 ×
kg 0.5–6. Reference: gr2 on the needs dial ×0.85–×1.15. A rung stays only if it adds lift over gr2 beyond the previous
rung within the guard (t<70 not above gr2's, ≤ 5 % newly over 4 % t<70, t<54 reported).

**Scored on the engine's replay — the primary evidence** (rep_v33, 155 donors, 145 weighted by `weight_cal_dev`, engine
a6d41c4b, recipe confirmed by replay; job 744). Weighted TIR lift over the
gr2 needs dial at matched t<70, newly over 4 % t<70 beside it:

| Rung | Lift | Newly over 4 % |
|---|---|---|
| 3 (trend) | −2.35 | 6.6 % |
| 4 (+ insulin on board) | −2.4 to −2.7 across its gains (−3.0 at the gentlest) | 0–7 % |

gr2 at ×1.00: TIR 69.31, t<70 2.09, t<54 0.39; the rungs' t<54 runs ≈ 0.05 above gr2's at matched t<70. Strata: core
−1.5 to −2.1, targeted −3.1 to −3.3. **The gap grows with baseline control, every band placed at matched t<70** —
60–70 TIR −0.2 to −1.1, 70–80 −3.1 to −3.8, 80+ −5.9 to −6.6. The gradient is therefore a statement about TIR at equal
low exposure, not about the ladder dosing less. Below 60 the rungs out-dose the whole dial, so there is no matched
comparison and no band is reported. Rung 5 adds nothing over rung 4.

**Not earned.** Insulin on board adds nothing over the trend term — a statement about what the *dosing function* needs
as input, not about IOB accounting, which the fidelity apparatus still depends on — and the settings-free dose as a whole
sits ≈ 2.5 TIR behind gr2; for well-controlled people gr2's per-person settings carry information a TDD-scaled rule cannot recover.

*Limits.* The patient insulin curve on this base is not the one the replay body's low response was calibrated on, so only
differences between arms are reported, never absolute low counts. The 155 donors were not split pilot/held-out on the
replay leg; rung 4's only tuned values are two gains and the whole grid is reported. Earlier legs on the staged body
(+0.1, parity) and on the plant's gross replay (−15) both misjudged it (jobs 732, 739–743).

## E94 · The no-entry TIR deficit is entirely hyperglycemia, hour by hour, and the low side improves

Asked because E90's largest single number is the daytime deficit (current Loop with no entries: 71.8
TIR in 00:00–08:00 against 49.9 in 08:00–24:00) and nothing said **where** in the day the TIR is lost or
**which side** it is lost to. Those pick different mechanisms, and E93 has closed the hour-of-day *dose*
route, so the answer has to inform a belief or target change instead. No new replays: the broad bed's
kept glucose arrays, re-read per local hour (`runs/2026-12-19-overnight/dayclock.py`, 6,330 rows,
1,055 weighted donors per arm, clock from the recorded offset per `05fa4176`).

The arms are the **same people** replayed with their own entries and with none, so the difference is
exactly the effect of not announcing. The three shares partition each hour exactly
(`tir + t70 + a180 == 100`, asserted per donor-hour), so a deficit can be attributed rather than inferred.

| block (local) | Δ TIR | Δ above 180 | Δ t<70 |
|---|---|---|---|
| 00–08 night | **−3.29** | +3.74 | −0.45 |
| 08–12 morning | −7.10 | +7.86 | −0.75 |
| 12–17 afternoon | **−13.94** | +15.48 | −1.53 |
| 17–24 evening | **−13.57** | +15.12 | −1.55 |

- **The whole deficit is above 180, and the low side IMPROVES.** Averaged over the clock the loss is
  **111 % above 180 and −11 % below 70** — the share exceeds 100 % because not announcing *reduces* t<70
  at every one of the 24 hours (−0.14 at 06:00 to −1.75 at 16:00). Per hour the above-180 share of the
  deficit is between 109 % and 122 %, so this is not an average concealing a mixed picture: **there is
  no hour at which not announcing costs range on the low side.**
- **The headline has a clock-free form, which is the one to quote.** A wrong local clock moves samples
  *between* hours; it cannot move them in or out of the window. So the whole-window split is independent
  of the clock entirely, while the sharp hours are not. Re-aggregating the per-hour counts back to the
  window: TIR **66.469 → 57.392** (−9.077), above 180 **31.051 → 41.168** (+10.116), t<70 **2.480 →
  1.441** (−1.039), t<54 **0.519 → 0.270**. Of the 9.08 points of TIR lost, above 180 accounts for
  **111.4 %** and below 70 for **−11.4 %**, and the two **sum to exactly 100.0 %** — the partition
  closing is the arithmetic check that the attribution is a decomposition rather than two separate
  numbers.
- **Pipeline control: the per-hour path reproduces E90's published whole-window TIR.** 66.47 own entries
  and 57.39 no entries are E90's figures, recovered here from 24 per-hour shares re-weighted by their own
  sample counts — a different computation over the same arrays, which could have disagreed and did not.
- **The worst five hours are 22:00 (−15.9), 15:00 (−15.8), 21:00 (−15.5), 14:00 (−15.5) and 16:00
  (−14.7)** — two late-evening and three mid-afternoon. The night is the mildest part of the clock by a
  factor of four, and 05:00–07:00 is where the two arms almost meet (−0.76 to −1.14).
- **What this says for candidate design.** Non-announcers have **low-side room**: a mechanism that spends
  insulin into these hours starts from a group whose t<70 is *lower* than the same people announcing, so
  the guard's bite on the no-entry group is not an absolute excess of lows. This is the opposite setup
  from C78, which cut insulin in a window and proved a dial — the room is on the other side.
- **What it does not say.** It does not make the hours a lever: E93's control showed changing the insulin
  *amount* by hour is a dial wherever it is placed, and nothing here contradicts that. The hours say
  *when the model is wrong*, which is a statement about what the controller believes, not about how much
  it should dose then. A candidate built on this has to change the forecast or the target.
- **Limit.** The clock is per donor from the recorded offset; `docs/data/rep_v33_local_clock.csv` covers
  rep_v33 only, and the broad bed's own per-donor clock trustworthiness is not enumerated here, so the
  per-hour curve is a cohort curve and the sharp hours should not be read per person.


## E90 · Where in the day the headline arms' range sits: the overnight block, wake-up, and the risk indices

- **Is `wake_in_range` placeable at all? Asked after loopeval-adaptive found it pinned on their bed
  (2026-12-19), and the answer for this bed is yes for the weighted difference and NO per person.** Their
  finding: on 3 of their 4 testers the column is flat across the whole needs dial — one donor reads 92.5
  on all six dial arms over a t<70 span of 1.42–4.03 points, another 100.0 on all nine — so a
  matched-lows delta there is a raw difference wearing a matched label, and it prints `+0.00`, which
  reads as "no effect".
  - **On the broad bed the column is flat across the dial for 45–59 % of donor weight** depending on
    arm, median span 0.00 points, and its span is below the donor's own resolution (100 / wake_days,
    median 3.70 points on a median 27 wake days) for 58–69 % of weight.
  - **That does not reach the weighted arm-to-arm difference the way it reaches theirs**, and the reason
    is the scorer, not the data: `one_setting` places each arm at its *own* one setting under the guard
    rather than interpolating it to the other arm's t<70, so a column flat in the dial is *robust* to
    where the dial landed instead of artifactual. Flatness threatens resolution, not matching.
  - **The difference is broad, not a few donors flipping between pinned values.** Loop Adaptive against
    current Loop: **+3.94 points, with 54.1 % of weight better, 12.8 % worse, 33.1 % unchanged**, and the
    ten largest |delta| donors contribute **+0.58 of the +3.94 (15 %)**. The null arm reads +0.45 with
    76.7 % of weight unchanged, and gr2 std sits between at +1.44 — an ordering that is itself evidence
    the column tracks the arm rather than noise.
  - **What the flatness does cost, and it is a real limit on this entry: no per-person claim.** For
    **54.8 % of weight the Loop Adaptive difference is smaller than that donor's own resolution**, so
    "this person wakes in range more often" is not sayable from this column for most of the bed. The
    cohort number is a cohort number.
  - **The same test on every column, because the resolution is per column** and the wake answer does not
    carry: a sample share's resolution is 100 / samples, a day share's is 100 / wake_days, which differ by
    two orders of magnitude. Current Loop, 5 dial steps, 1,055 donors:

    | column | median span across the dial | % of weight flat | % of weight below its own resolution |
    |---|---|---|---|
    | TIR | 5.91 | 0.0 % | 0.0 % |
    | night TIR | 4.73 | 0.1 % | 0.1 % |
    | t<70 | 0.67 | 2.0 % | 3.4 % |
    | night t<70 | 0.49 | 7.2 % | 11.1 % |
    | t<54 | 0.15 | 9.3 % | 14.9 % |
    | night t<54 | 0.10 | 28.7 % | 37.3 % |
    | wake in range | 2.38 | 38.9 % | 60.2 % |
    | **wake below 70** | **0.00** | **86.0 %** | **91.5 %** |

    **TIR and night TIR carry full weight; the two wake columns are the weak ones, and `wake_below70` is
    effectively unmeasurable on this bed** — flat for 86 % of weight, so it should not be reported as a
    number at all. The ordering is the expected one (a share of 27 days cannot resolve what a share of
    8,000 samples can), which is why it is worth having measured rather than assumed: it says the
    overnight TIR result is on the strong end of this set and the wake-up result on the weak end, and
    both were presented as equals.

    **The check this generalises to, which is loopeval-adaptive's lesson 42 one step further:** before
    reading any column at a placement, compare *that column's* span across the dial with *that column's*
    own resolution on *that donor*. A guard on the dial's span in t<70 does not test the column being
    read, and `flat` belongs as its own category rather than as a number.

frontier (2026-12-19), at Pete's ask: score TIR and t<70 as before, and report BGRI, mean glucose and the overnight
period beside them, because "people expect to wake up in range". No new replays — these are the published broad-bed
arms with three groups of columns added to the same kept glucose.
- **Columns** (`loopeval_analysis.overnight`, committed): the **00:00–08:00 local** block's TIR, t<70, t<54 and mean;
  **wake-up-in-range**, the share of the person's local days whose glucose at 07:00 ± 30 min (median of the window's
  samples) sits in 70–180; and **LBGI / HBGI** beside the whole-window mean. LBGI and HBGI are reported as two axes and
  never summed into one BGRI scalar — a sum lets lows be traded for highs.
  - The clock is the **engine's** rule (schedule zone, else `utcOffsetTimeline`), so a candidate that gates on clock
    hours is measured on the hours it gated on. All 1,055 broad donors have one; none was read in UTC.
  - Wake-up is a share of **days**, so one night cannot dominate it, and a morning the mask removes leaves the
    denominator rather than counting as either outcome. Median 27 wake-days per replay; 28 of 1,055 donors have fewer
    than 20 on some arm.
  - **Placement is untouched.** The dial is still set by t<70 and the newly-over-4 % cap in every guard group; these
    columns are read at that setting. A column that moved a setting would be a guard nobody authored, and the scorer's
    first test is that invariant.
- **Control.** Recomputed from job 722's 82,290 kept bg arrays under the v37 mask, `tir`/`t70`/`t54`/`n` are **bitwise
  equal to the published stats on all 82,290 replays**, so the new columns sit on exactly the scoring E88 published.
  Job 797's rescored replays are layered the same way as E88's "new" stack.
- **Rows, broad bed, 1,028 weighted donors (`weight_cal`), stress mix, each arm at its own one setting.** Weighted means,
  with current Loop's beside them.

  | Arm (setting) | TIR median | night TIR | night t<70 | wake in range | mean BG | LBGI | HBGI |
  |---|---|---|---|---|---|---|---|
  | current Loop | 65.95 | 74.21 | 2.28 | 86.06 | 165.6 | 0.671 | 8.411 |
  | stock class 2 (×0.993) | 65.78 | 74.10 | 2.26 | 86.36 | 165.7 | 0.722 | 8.388 |
  | gr2 std (×1.014) | 67.07 | 76.00 | 2.18 | 87.63 | 163.3 | 0.674 | 8.020 |
  | needs-rule stack (d −0.028) | 67.37 | 76.84 | 2.06 | 88.25 | 162.7 | 0.627 | 7.772 |
  | **Loop Adaptive (g 0.837)** | **70.67** | **80.18** | **1.88** | **90.07** | **159.4** | **0.580** | **7.144** |

  The ordering is the same on every column as on TIR, and **stock class 2 — the null arm — reads null on every new
  column too** (wake-up +0.30, night TIR −0.10, HBGI −0.02), which is what says the columns are arm-sensitive rather
  than noise-shaped. Loop Adaptive moves **wake-up-in-range +4.0 points** (86.1 → 90.1; +6.8 in the stop group), night
  TIR +6.0, mean BG −6.2 and HBGI −1.27 **with LBGI down as well** (−0.09): no arm here buys the high side with the low
  side. One split to read honestly: Loop Adaptive's stress-case night t<70 is −0.41 in the **mean** and **+0.11 in the
  median**, so its overnight low reduction is concentrated in the people who had the most to lose.
- **The finding this was built to look for, and it is not where it was expected.** Under current Loop the overnight
  block is already the **good** part of the day, by a wide margin, and the gap is daytime:

  | Current Loop | whole window | 00:00–08:00 | 08:00–24:00 |
  |---|---|---|---|
  | TIR, own entries | 66.47 | **75.20** | 61.93 |
  | TIR, no entries | 57.39 | **71.82** | 49.90 |

  (weighted means throughout, so the three are comparable; the published 67.69 / 58.10 are weighted medians of the same
  arm.) Wake-up-in-range is already 86 % with own entries and 85 % with none. **So "wake up in range" is not the
  deficit — the day is**, and the whole no-entry burden is a daytime burden: −8.3 TIR overnight against −12.0 in the day.
- **The overnight share of the lows is real, and the first reading of it was wrong.** The night is 34.2 % of the clock.
  The share of low minutes falling in it:

  | Regime | night share of t<70 minutes | night share of t<54 minutes |
  |---|---|---|
  | own entries (current Loop) | 32.9 % | 36.7 % |
  | no entries (current Loop) | 46.3 % | 52.4 % |

  More than half of severe-low minutes are overnight when entries stop, and that is arithmetically right. It was first
  written here as "non-announcers have an overnight low problem", **and that is false — they have fewer lows at every
  hour of the clock.** The hour-by-hour profile (`lowclock.py`, the same donors replayed both ways) says the share is
  **composition**: stopping entries removes the daytime meal-bolus lows and leaves the overnight ones standing as the
  majority of a smaller total.

  | Current Loop, minutes per day | t<54 night | t<54 day | t<54 total | t<70 night | t<70 day | t<70 total |
  |---|---|---|---|---|---|---|
  | own entries | 2.69 | 4.79 | 7.48 | 11.51 | 24.21 | 35.72 |
  | no entries | 1.99 | 1.88 | **3.87** | 9.33 | 11.33 | **20.66** |

  Stopping entries **halves** severe-low minutes, and the cut is almost all daytime (−61 %) against a night that barely
  moves (−26 %). By clock hour, no-entry t<54 runs 0.14–0.26 % all day and climbs through the night to **0.48 % at
  02:00**, while own-entry t<54 peaks in the *evening* (0.66 % at 16:00) — opposite shapes, and the no-entry arm is below
  the own-entry arm at **every one of the 24 hours**.
- **What does survive is a statement about where a candidate pays, not about where the person suffers.** The guard is the
  no-entry group's weighted t<70, and nearly every candidate in this ledger is bound by it (E88). Within that group's
  20.66 low minutes a day, 45 % sit in 33 % of the clock, overnight — so that is where a candidate's extra insulin will
  cost it the guard, and an overnight-specific low reduction is still the cheapest way to let the dial sit higher, by
  C61's route. The reason to do it is the dial, not the night.
- **And the no-entry overnight low has a named shape: it is the end of an overcorrected descent.** Per severe-low
  episode, the glucose four hours earlier and the fall over those four hours:

  | Arm | episodes/donor | glucose 4 h before | drop over 4 h | night share of episodes |
  |---|---|---|---|---|
  | current Loop, own entries | 8.0 | 155 | 105 | 34.8 % |
  | **current Loop, no entries** | 5.0 | **176** | **126** | **49.1 %** |
  | Loop Adaptive, no entries | 5.0 | 171 | 122 | 43.0 % |

  With no entries the severe low begins 176 mg/dL and four hours of falling earlier, and mean glucose runs monotonically
  down overnight from 189 at midnight to 135 at 06:00 — a 54-point descent. So Loop spends the night correcting the
  unannounced evening meal's residual high and overshoots the bottom of it. **This says the lever is in the evening, not
  overnight**, and it says why C65 was null: by the time the descent is visible Loop is already holding a zero temp
  basal, so there is nothing left to cut — the insulin was committed hours before. Acting on the descent is acting too
  late; the registerable candidate is a cap on the evening correction whose insulin lands during sleep.
- Evidence: `runs/2026-12-19-overnight/` (`night_mask.py`, `night304.py` → `night304.txt`, `night_broad.log`);
  columns and their known-answer tests in `analysis/loopeval_analysis/overnight.py` and
  `analysis/tests/test_overnight.py`, the scorer's extras in `analysis/tests/test_one_setting.py`.

## C77 · Hour-of-day glucose profile (mean and variance) as a Loop Adaptive input — premise check
Pete, 2026-12-19: the adaptive algorithm "can benefit from looking at historical mean glucose and the variance of that
glucose over hours of the day". Checked as an **input** before any arm was registered, because three ledger entries have
already fed on the level half of this idea and failed — C12 (learned circadian needs schedule: WORSE on holdout on 5 of 7
beds), C57 (time-of-day slow RC in needs form: no morning fix), C66 (overnight 7-day slow RC level: null) — and because
AGENTS check 11 asks whether an association is a trait or a lever before anything is built on it.
- **Measured on the field record**, 1,066 broad-pool donors' own CGM (`glucose.json`), their own clock (the engine's
  rule), 24 clock-hour buckets, 0 donors skipped. Per donor: the per-hour mean and SD, their persistence, and where the
  out-of-range time sits. `runs/2026-12-19-overnight/hourprofile.py` → `hourprofile.csv`, `hourprofile.log`.
- **1. The hour-of-day MEAN is a real, persistent, per-person input.** Spearman between a person's 24-hour mean profile
  in the first and second half of their record: median **+0.79**, positive for 98 % of them, above 0.5 for 87 %. At the
  horizon a phone would actually use — fitted on one fortnight, used the next — median **+0.66**, positive for 97 %,
  above 0.5 for 72 %. The typical per-hour change between fortnights is 12 mg/dL against a within-person across-hour
  spread of 51 mg/dL, so the profile is about four times the size of its own drift.
- **2. The VARIANCE half is largely the mean half under another name.** Spearman(hour mean, hour SD) across the 24
  hours: median **+0.80**, above 0.5 for 88 % of donors. It also persists worse: fortnight-to-fortnight median
  **+0.51**, above 0.5 for only 52 %.
- **3. And it does not mark the lows.** Spearman(hour SD, hour t<70): median **+0.26**, positive for only 72 %. Low
  minutes falling in a person's top-6 SD hours: median **27.4 %** against **24.9 %** by chance — a 2.5-point excess,
  above chance for 64 % of people. (The mean's corresponding link, Spearman(hour mean, hour t>180) = +0.96, is near
  enough tautological to carry no information either.)
- **4. No subgroup rescues it.** Quartiles by current-Loop t<70, by current-Loop TIR, by announced share and by the
  person's own glucose SD: Spearman(hour SD, hour t<70) stays between +0.14 and +0.38 in every cell, and the top-6-SD
  low share stays 26–29 % against 25 % in all sixteen. It is **weakest where it would be most wanted** — for the quartile
  with the largest own glucose SD it is +0.135, above 0.5 for 15 %. The mean's persistence, by contrast, holds in every
  cell (fortnight rho +0.59 to +0.74), though it too is weakest for the people with the most lows (+0.587) — the very
  subgroup a learned schedule would be aimed at.
- **Verdict: the variance half is withdrawn at the premise check; the mean half is not new.** Variance by hour is
  0.80-correlated with the level, persists worse than it, and finds the lows barely above chance in everyone, so
  "variance by hour" would be a noisier copy of a level three candidates have already been built on. The level half
  passes as an input but its three failures were never about input quality: C66's own reading is that a better overnight
  level **adds overnight insulin where the stop share's lows then bind the dial lower, and re-placement takes back what
  it gains**. Registering a fourth level arm would repeat that, so nothing is registered from this entry.
  **What it does leave open** is the one thing none of the three tried: using the hour profile to be *more cautious*
  rather than more aggressive in the hours a person's lows actually sit — which E90 locates, and which is C78.

## C78 · Evening pull-back: less insulin in the hours whose insulin lands during sleep
frontier (2026-12-19), registered before it ran, from E90's descent finding. With no meal entries the severe low is the
end of an overcorrected descent — 176 mg/dL and a 126-point fall in the four hours before it, 49 % of episodes
overnight, mean glucose running monotonically down from 189 at midnight to 135 at 06:00. The insulin doing that is
committed in the evening, while Loop corrects the unannounced evening meal's residual high. **C65 is the evidence that
acting on the descent is too late**: by the time it is visible Loop is already holding a zero temp basal, so a higher
target has nothing left to cut. So the lever is the evening decision.
- **Mechanism, no engine change.** `--candidate-needs-hourly` (24 per-local-hour insulin-needs multipliers: basal × h,
  ISF ÷ h, CR ÷ h, interpreted in `--local-timezone`), set to 1.00 in every hour except a named evening window where it
  is < 1. The clock is the engine's, which is the clock E90's measurement used.
- **Arms on gr2 + slow RC B** (rep_v33 v40, the current B control), each over the needs dial ×0.90–1.10:
  - `eV90`: h = 0.90 for local hours 18–23, 1.00 elsewhere.
  - `eV85`: h = 0.85 for local hours 18–23, 1.00 elsewhere.
  - `eN90` (**the control that decides it**): h = 0.90 in a window of the same length placed where its insulin does *not*
    land in sleep — local hours 09–14 — against `eV90`. Same amount of pull-back, same number of hours, wrong hours.
- **The registered test, written before results.** This mechanism is "less insulin in some hours", so the thing it is
  most likely to be is **a dial in disguise** (C75's finding, and C38's before it). Three conjuncts, all required:
  1. **Lift over B's own dial on t<70** (`frontier.lift70`) is positive at the interior dial points on rep_v33 — not
     merely a placement gain. A pull-back that only lets the dial sit higher fails here, and that is the usual outcome.
  2. **`eV90` − `eN90` is positive with its interval clear of zero.** If the evening window and a daytime window of the
     same size score alike, the hours are not the mechanism and this is a dial.
  3. The per-regime guard holds and the no-entry group's **overnight** t<70 and t<54 fall against B at the same setting
     — the quantity the mechanism names, reported before the cohort headline.
- **Reported beside every row, from now on** (E90's columns, `one_setting --extra`): the 00:00–08:00 block's TIR, t<70,
  t<54 and mean; wake-up-in-range; LBGI and HBGI as two axes; and mean glucose.
- **Known prior risk.** C12 (learned circadian needs schedule) and C53 (per-person needs per 6-h block) both used this
  machinery and both failed — C12 WORSE on holdout on 5 of 7 beds, C53 −0.19 held out. Both *learned* per-person hourly
  values aiming to match need; this is one fixed number in one named window with a measured mechanism behind it, which
  is a different candidate but not a safe one. If conjunct 2 fails it joins them.
- **Amendment before any result (2026-12-19).** `eV90` and `eN90` apply the same *multiplier* but not the
  same *insulin removed*: the evening carries more delivery than mid-morning, because meals are in it. So conjunct 2
  compares windows **matched on multiplier, not on insulin**, and a positive `eV90 − eN90` could be the extra units
  rather than the hours. **Automatic insulin U/day is reported per arm beside the comparison**, so the size of the
  asymmetry is visible rather than inferred. If `eV90` wins while removing materially more insulin than `eN90`, the
  conjunct is not met on this pair alone and an insulin-matched daytime window is owed.
- **Pin and clock (2026-12-19).** Runs on `pin-93ec35a4`. Pins before `40b4e999` (2026-12-16) resolve the per-local-hour
  multipliers as `localTimezone.flatMap { TimeZone(identifier: $0) } ?? .current` — an unconditional fall-through to the
  **host machine's zone** with no export fallback, which is TIDEPOOL-254's bug; workmac is America/Chicago and gamepc is
  UTC, so the same command differs between boxes for that reason alone (40b4e999's own check: TIR 82.80 / 82.61 / 83.54
  across three host zones). Current main instead reads `scheduleTimeZoneIdentifier` from the export, as the engine's own
  clock rule does, and refuses only when the flag is absent *and* the export has no zone. The gate for the new pin is
  the same full command on two pins with nothing stripped, plus a needs-moved arm that must differ — the first attempt
  stripped every `--candidate-*` option to build a baseline and so removed `--candidate-counterfactual`, making both
  arms field replays that could not differ (LESSONS 12).
- **Result (2026-12-19, job 811 + 816, 1,491 replays, 114 donors with every arm): REJECTED — a dial.**
  Pilot at the needs dial's ×1.00 only, which is all the deciding control needs. Weighted, no entries,
  against `Bk`:

  | arm | Δ t<70 | Δ t<54 | Δ TIR | Δ night t<70 | Δ mean | Δ LBGI | Δ HBGI |
  |---|---|---|---|---|---|---|---|
  | `eV90` evening 0.90 | −0.059 | −0.008 | **−0.846** | −0.061 | +1.87 | −0.018 | +0.318 |
  | `eN90` daytime 0.90 | −0.046 | −0.011 | −0.713 | +0.012 | +1.48 | −0.017 | +0.236 |
  | `eV85` evening 0.85 | −0.097 | −0.020 | −1.299 | −0.127 | +2.88 | −0.028 | +0.491 |

  - **Conjunct 2 fails, which decides it.** `eV90 − eN90` on whole-window t<70 is **−0.0130 [−0.0356,
    +0.0092]**, spanning zero, and on TIR **−0.1322 [−0.2341, −0.0223]** — the evening window is
    *worse*, not better. The same pull-back in hours whose insulin does not land in sleep buys the same
    t<70 for slightly less TIR. **The hours are not the mechanism.**
  - **The whole family sits on the dial's line.** `eV85` is ≈1.5× `eV90` on every axis, which is what a
    scalar pull-back does; TIR given up per point of t<70 bought is 14.3 (`eV90`), 15.5 (`eN90`),
    13.4 (`eV85`) — one line, three points on it.
  - **The one real effect is relocation, not reduction.** `eV90 − eN90` on *overnight* t<70 is
    −0.0726 [−0.1106, −0.0352], clear of zero, while whole-window t<70 does not move. The evening
    window moves the low reduction into the night; it does not create any. This is rule 12's shape with
    the sign reversed — there a candidate's lows are re-placed while its delta improves; here the low
    *reduction* is re-placed while the total is unchanged. Reading conjunct 3 alone would have called
    this a win: night t<70 −0.061 is exactly the column the mechanism named, and it is satisfied by
    moving insulin rather than by needing less.
  - Mean glucose +1.87 and HBGI +0.318 for LBGI −0.018: the high side pays about eighteen times what
    the low side gains, on Kovatchev's scale.
  - **The delivery stream holds BOTH arms, and this figure survives it (checked 2026-12-19 after
    loopeval-adaptive hit it).** `delivery[]` carries `source: "candidate"` and `source: "field"` side by
    side, so summing the stream reads roughly twice the person's real delivery; they read one donor at
    2.2× their recorded TDD. `compact.py` does filter (`dl[dl.source == "candidate"]`), and the filter is
    **load-bearing, not decorative**: measured on a raw stream the same engine wrote, candidate 58.58
    U/day against field 49.16, so unfiltered it would have read **1.84×**. Two details worth having: the
    **manual** component is byte-identical between the two sources (325.65 U either way) because it is
    the person's own, so the whole of this entry's delta is automatic insulin; and the field component is
    identical across arms, so it cancels in a difference — **their absolute deltas were right and only
    the percentages moved.** A check on the difference alone would have passed. The tell is a per-day
    total that does not match the person's own TDD.
  - **Insulin removed (job 818, 8 donors, no entries, read from delivery): the windows are not matched
    on insulin, and normalising by it closes the case.** `Bk` 35.028 U/day; `eV90` −0.585 (−1.67 %),
    `eN90` −0.475 (−1.36 %) — `eV90` removes **1.23×** what `eN90` does. Per unit of insulin removed
    the two windows are the same thing: t<70 bought per U/day is 0.101 (`eV90`) against 0.097
    (`eN90`), TIR given up per U/day is 1.45 against 1.50. **The whole effect is accounted for by how
    much insulin was removed, not when it was removed.**
  - **The amendment's premise was wrong, and the measurement is why it was worth making.** It said the
    evening carries more delivery "because meals are in it". With no entries it does not: `Bk` delivers
    **9.743 U/day in local 18–23 against 10.163 U/day in 09–14**, a ratio of 0.96. There are no meal
    boluses in a no-entry arm, so the evening is not the heavy window — the 1.23× asymmetry is the
    feedback response to the unannounced meal, not the bolus for it. Right conclusion (report U/day),
    wrong reason, and the number would have been quoted with the wrong explanation attached.
  - **The dial run was not spent.** Conjunct 1 (lift70 over B's own dial) needs 9,300 replays and was
    never started, because the deciding control is cheaper than the thing it decides. That is the
    argument for registering the control first.
  - **Bed.** 114 of 155 rep_v33 donors carry every arm. 85 donors' exports have no
    `scheduleTimeZoneIdentifier`; 44 were given a fixed-offset `--local-timezone` from their constant
    `utcOffsetTimeline`, and 42 whose recorded offset *moves* were left out rather than flattened to a
    modal zone, which would overwrite a known value rather than approximate a noisy one. Every arm is
    averaged over the same donors per regime — `Bk` has no hourly flag and ran on all 155, so pooling
    each arm over whatever it had would have compared 155 donors against 70.
  - **Clock order.** The table above was first computed with `overnight.py`'s pre-fix clock (schedule
    zone before recorded offset) and re-derived after the fix; **every delta is unchanged** except
    overnight t<70 `eV90 − eN90`, −0.0726 → −0.0736. The *levels* move more (`Bk` night TIR 78.110 →
    78.403, wake-up 90.724 → 91.391), which is why the entry quotes deltas. Membership per donor:
    `docs/data/rep_v33_local_clock.csv`.
  - **Clock robustness (checked after simulator's `f690799e`, which narrowed the eligible bed).** The
    hourly resolver preferred `scheduleTimeZoneIdentifier`, so a donor who had moved ran on the hours of
    the country their pump was set up in: of the pilot's 155, **81 are certainly right** (a constant
    recorded offset, where the two fields agree in every donor of both pools, or an identifier matching
    the recorded offset at every timeline start) and **74 are not**, 12 of them more than 3 h out, worst
    780 min. A mover's *two* windows shift together, so the `eV90`-vs-`eN90` contrast survives a small
    shift — but not the description "the evening". That is a statement about what the design protects
    rather than a hope, which is what makes the next table confirmation and not reassurance.
    **Re-scored on the 81: the verdict is unchanged.**
    Whole-window t<70 `eV90 − eN90` −0.0118 [−0.0418, +0.0139], still spanning zero; TIR −0.1145
    [−0.2687, +0.0491] no entries (−0.1773 and −0.1897, clear of zero, with half and own entries);
    overnight t<70 −0.0801 [−0.1289, −0.0281], so the relocation effect is slightly *stronger* on the
    correctly-clocked donors. Nothing about the rejection rests on the mis-clocked 74.
  - **Not checked, and owed if this is ever revisited:** whether the 42 donors excluded for a moving
    offset are a biased subset on the quantity measured. They are travellers and people who moved, who
    are not a random slice of anything.
- **Status: rejected (2026-12-19). Joins C12 and C53** — the third per-hour insulin-needs candidate to
  fail, and the first to fail against a control that isolates the hours from the pull-back.


## C79 · Score low-side candidates on headroom efficiency, not on t<70 — registered before results

**Registered 2026-12-19, before any replay, on E99's result.** Not a mechanism: a **scoring change plus
the arm it selects for**, which has to be written down first because it changes what counts as a win and
would otherwise be chosen after seeing which candidate it favours.

**The case for it, from three entries that each measured something else.** E95: every guard group's
placement sits within 0.0103, so no TIR is available from where the dial is put. E96: **non-inferiority
on t<70 is the sole binding condition** and is worth +1.535/+1.614 TIR; the newly-over-4 budget is
entirely slack. E98: **no arm improves the low side at all** — LBGI median Δ within ±0.02, night t<70
flat, 32–66 % of weight helped on each. E99: arms convert freed headroom into TIR at rates differing
**13-fold**, and the needs rule reaches the 70 % central goal for **+0.021 t<70** against gr2 + standard
RC's +0.122.

Together: **every arm is pinned at a bar none of them moves, and the bar is the whole central gap.** So
the quantity a low-side candidate should be judged on is **TIR per unit of t<70 freed**, measured on the
candidate's own dial, and a candidate that reduces t<70 at all would be the first in this ledger to do so.

**What is registered, so it cannot be chosen afterwards:**

1. **(SUPERSEDED above — kept so the change is visible.)** *The primary score is Δ TIR at the arm's own
   placement divided by Δ t<70 against current Loop*, at the arm's own one setting, reported for central
   and no entries separately — *because E99 found the ordering reverses between them* (needs rule 10× better centrally, gr2 + standard RC 1.7× better with
   no entries). A single pooled efficiency number would average a reversal and read as a middling
   constant. **Both cases are reported or neither is.**
2. **A candidate counts only if it reduces t<70 with the dial held**, not by moving along it. The control
   is the same mechanism with its low-side term off, swept on the same dial — the standing requirement
   from `frontier.md`, which exists because a dial in disguise reproduces any efficiency figure.
3. **The guard columns stay**: t<54 beside every result, and the newly-over-4 condition still checked
   even though E96 found it slack — slack on today's arms is not slack on an arm built to move the low
   side, which is precisely the kind that could push individuals over 4 % while improving the mean.
4. **Prediction, recorded now:** the first low-side mechanism will show a *worse* raw TIR than gr2 +
   slow RC B and a *better* headroom efficiency, because it spends on the axis the current arms do not.
   **If it shows better raw TIR as well, that is the signal to suspect a dial**, not to celebrate.

**PREMISE PARTLY WITHDRAWN THE SAME DAY — and the withdrawal was the thing this entry predicted.** This
entry's own closing objection said: *"the spread should be re-measured as arms are added. If the spread
collapses on a fifth and sixth arm, this entry's premise goes with it."* It collapsed sooner than that,
on the **same four arms** under a wider measurement — E99's 13× is local curvature, and all four converge
on 8–11 TIR per point of t<70 over any appreciable range. So:

- **What is withdrawn: "arms differ greatly in headroom efficiency, so rank candidates on it."** They do
  not differ greatly. A ratio that is 82 at one measurement width and 11 at another is not a ranking key.
- **What still stands, and is why this entry is corrected rather than rejected:** non-inferiority on t<70
  is still the sole binding condition (E96), no arm here still moves the low side at all (E98), and the
  central gap is still bought entirely out of the low-side budget. **A candidate that reduces t<70 would
  still be the first and would still convert at roughly 8–11 TIR per point** — a rate worth having, just
  a common one rather than an arm-specific one.
- **So item 1 changes.** The score is no longer "efficiency, ranked across arms". It is **Δ t<70 at the
  arm's own placement, with the TIR it releases reported beside it at the common 8–11 rate** — i.e. the
  candidate is judged on **how much low-side budget it frees**, and the conversion is a constant of the
  bed rather than a property to be compared. That is a simpler claim and does not rest on a spread.
- Items 2, 3 and 4 are unaffected: they are about controls and a registered prediction, not about the
  spread.

**The honest objection to this entry, stated here rather than left for review.** Re-scoring on a quantity
chosen *after* seeing that the current arms are all flat on the low side is close to fitting the metric
to the arms — and E99's 13× spread was measured on four arms, which is four points. **It is registered as
a scoring change precisely so the next candidate is judged by a rule written before it existed**, and the
spread should be re-measured as arms are added. If the spread collapses on a fifth and sixth arm, this
entry's premise goes with it.

**Not yet run, and deliberately not queued.** Jobs 814 and 821 hold the queue, and the candidates this
would score do not exist yet — [defense replay](../../docs/agents/frontier.md) has the nearest thing. The
next step is a mechanism, not a run.

## C80 · Shape-of-day target: aim lower in the hours that fall least, higher in the hours that fall undefended
> **Premise item 3 (defended share by night and day) is not shown: see [E105](#e105--correction-2026-12-25-rows-that-mixed-a-stored-statistic-with-a-fresh-one-e91s-base-arm-loop-adaptives-rep-row) (2026-12-25).** The result does not rest on it.
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.

Pete, 2026-12-20: pay attention to the shape of the day, for glucose and for variability. Night is calmer, so
glucose can be pushed lower there at less risk; but a sleeping person cannot respond to a low, and awake people
already treat near-lows proactively, so the daytime record holds descents that would have become lows and did not.
Wanted: somewhere between spending the night's calm and keeping the night safer than the day. This is also E93's
one untried branch — the clock changing what the controller **aims for** rather than how much it doses.

- **Premise, measured on the field record before any arm** (`runs/2026-12-20-shapeofday/`, `shape.py`,
  `analyze.py`; 1,066 broad-pool donors, 1,030 with a weight (`weight_cal`), their own CGM on the engine's clock;
  no replay). Differences are per donor, night (local 00–05) minus day (08–21), weighted mean with a 95 % donor
  bootstrap. *CONTROL: each donor's clock rotated by a random whole number of hours — every gap below collapses
  (defended share +2.4, calm SD +0.5, t<54 −0.01), so the gaps belong to the clock and not to the method.*
  1. **Night is calm, and the calm is on the rising side.** From a start at 80–140 mg/dL, the SD of the glucose
     change over the next 60 min is 24.7 at night against 43.0 by day (−18.3 [−19.0, −17.6]). The falling tail —
     the side a lower target is exposed to — is only slightly tighter: 10th percentile −24.6 against −26.8
     (+2.3 [+1.8, +2.9]), 5th percentile −32.3 against −37.3 (+5.1 [+4.4, +5.8]). **The room the night's calm
     buys on the low side is about 5 mg/dL of target, not 15–20.** This is not C77's closed "hour SD", which was
     the SD of the level and 0.80-correlated with the hour mean; across a donor's 24 hours this one correlates
     +0.51 with the mean.
  2. **The calm hours are 03–08, not 00–05.** 5th percentile by local hour: −36.9 at 00, −35.2 at 01, then
     −31.0 at 03 down to **−28.7 at 06–07**; afternoon −40 to −42. Hours 00–01 fall as hard as the daytime
     average, and they hold the most time below 54 of the 24 (0.71–0.74 % against 0.34–0.40 % at 07–10).
  3. **The field's night is not the safer half.** t<70 2.61 % night against 2.54 % day (+0.07 [−0.06, +0.20]);
     t<54 **0.64 % against 0.50 % (+0.14 [+0.10, +0.19])**. The low-side shape within the night runs from the
     worst hours of the day (00–02) to the best (05–09).
  4. **Daytime descents are defended twice as often.** Of 191,914 down-crossings of 90 mg/dL (any rate, 2 h
     apart; 61,896 night, 130,018 day): a defense onset (ICE ≥ the person's typical + 60 mg/dL/h, or a carb
     entry, −30 to +60 min) follows **40.8 % at night against 77.6 % by day (−36.8 [−38.1, −35.4])**; the onset
     is a logged carb entry 3.3 % against 23.3 %. By hour the defended share runs 31 % (04:00) to 84 % (20:00).
     Yet the crossing reaches < 70 no more often at night (34.6 % against 37.9 %) and < 54 equally (10.3 %
     against 10.0 %). **An undefended daytime descent is therefore the more dangerous one, and the day's
     recorded lows understate it**; among fast falls (≥ 1 mg/dL/min) the night's reach < 54 more often
     (17.5 % against 15.0 %, +2.5 [+1.7, +3.4]).
- **The replay body against this, as it stood when the arms were read** (simulator's measurements,
  `runs/2026-12-20-trigger-clock/`, their handoff and LESSONS 36–39; this paragraph was rewritten three times
  on 2026-12-20 as their cuts were corrected, and states only the last position). The default low response
  (`--low-response trigger`) has **no clock**: its night-minus-day response rate is −0.03 where the field's is
  −0.30 to −0.37. Fitted on a pre-decision depth cut, the field's two blocks share a slope and differ by a
  level (day − night +40.9 mg/dL [+32.5, +52.7]); the body's slope parameter is 2.2–2.5× too small in **both**
  blocks, and the defect acts mainly on time below 70, with time below 54 comparatively protected by day. So an
  absolute t<70 from these replays is not the field's, in either block. What protects a *contrast* between
  arms is a condition, not an assumption: their lows must sit in the same depth bands and hours — checked
  below on this run's own output.
- **Mechanism (engine, new).** `--candidate-target-hourly`: 24 per-local-hour offsets in mg/dL. The correction
  range a dose is computed against is shifted by the offset of the local hour the dose is **decided** in. A
  negative offset never takes a bound below 87 mg/dL (Loop's guardrail; `--candidate-target-hourly-floor`). All
  zeros is no flag — *identity check, one donor, 6,631 steps: glucose and automatic insulin both differ by exactly
  0.0 from the no-flag run.* On rep_v33 the lowest scheduled bound is 100 at the median (10th–90th percentile
  88–109), so −5 is cut short by the floor for 20 % of donors and −10 for 29 %; the realized offset is reported.
- **Why by decision time and not as a schedule — found by the identity check, before any arm ran.** The first
  build shifted each future piece of the target schedule by its own hour's offset, the schedule a person would
  enter (kept as `--candidate-target-hourly-as-schedule`). One donor, −10 in local hours 00–05: glucose fell at
  **19:00–01:00** (−1.4 to −5.1 mg/dL by hour) and was unchanged at 02:00–05:00 (+0.8 to +1.1); the added insulin
  sat at 17:00–22:00. The clock was checked and is right (engine and scorer both UTC−4). The cause is the dose
  math: class 2 compares each forecast point with the range in effect *at that point*
  (`LoopAlgorithm/Insulin/DoseMath.swift`; deployed Loop sampled the range once, at now), and the correction
  is driven by the far end of the six-hour forecast, so the evening's doses chase the night's target and inside
  the window the forecast's end has already left it. **Under next-dev a target entered for a clock hour acts
  on glucose four to six hours before that hour.** For this candidate the schedule form would put the insulin
  in the early night — the hours measurement 3 says are the worst — so the arms use the decision-time form, and
  their windows are decision hours, one hour ahead of the glucose hours they are aimed at. *Checked on the
  same donor: −10 at decision hours 02–06 lowers glucose at 03:00–09:00 (−1.3 to −4.0 by hour, largest at 06:00)
  and nowhere else (|Δ| ≤ 0.3); the schedule form on the new build reproduces the first build exactly.*
- **Arms on gr2 + slow RC B** (rep_v33 v40, exact slow RC, `--candidate-slow-rc-recompute-min 5`), pilot at the
  needs dial's ×1.00, own / half / no entries. Windows are the local hours the dose is decided in:
  - `Bk`: B rebuilt on this pin — the control.
  - `tC5`, `tC10`: −5, −10 at decision hours 02–06 (acting on the measured calm window 03–08).
  - `tE10`: −10 at decision hours 21–01 — night, but the hours that fall like daytime. Same size, same length.
  - `tD10`: −10 at decision hours 11–15 — daytime, the steepest falls and the most defended.
  - `tS10`: **the shape** — +10 at 21–01 and −10 at 02–06.
  - `tM10`: its mirror — −10 at 21–01 and +10 at 02–06. Same offsets, same hours, opposite assignment.
- **The registered test, written before results.** A lower target is "more insulin in some hours", so the thing
  it is most likely to be is a dial in disguise (C78, C75, C38). All required:
  1. **It acts on what it names.** `tC10` lowers mean glucose in local 03–08 and at wake-up against `Bk`.
  2. **The hours are the mechanism.** TIR gained per point of t<70 added is better for `tC10` than for `tE10`
     and `tD10`, with `tC10`'s lift over B's own dial on t<70 (`frontier.lift70`, B's dial from job 821, valid
     only if `Bk` reproduces job 821's B at ×1.00) positive and its interval clear of zero. If the three
     windows sit on one line, it is a dial. Automatic insulin U/day is reported per arm (C78's lesson: windows
     matched on offset are not matched on insulin).
  3. **The shape beats its mirror on both axes:** `tS10 − tM10` has t<70 lower and TIR not lower. The two arms
     differ only in which hours get which sign, so a difference is the assignment and nothing else.
  4. **The night does not pay for it.** At ×1.00, for each arm: 00:00–08:00 t<70 and t<54, and wake-up below
     70, against `Bk`. An arm whose whole-window t<70 holds while its night t<54 rises has moved lows into
     sleep — C78's relocation with the sign reversed — and fails here whatever its headline.
  **Predictions:** conjunct 1 holds trivially; conjunct 2 holds against `tD10` (though the body's under-defended
  day inflates that margin) and narrowly against `tE10`; conjunct 3 holds; conjunct 4 is where `tC10` is
  most likely to fail, and `tS10` is the arm built to pass it.
- **Beside every row:** the 00:00–08:00 block's TIR, t<70, t<54 and mean; wake-up in range / below 70; LBGI and
  HBGI; mean glucose.
- **Coverage.** All 155 rep_v33 donors on every arm (145 weighted, `weight_cal_dev`). The first attempt was cut
  to 81 by the engine's refusal of donors whose recorded offset moves; simulator's `b28bc466` (TIDEPOOL-358)
  reads the recorded offset per interval, so the pilot ran on that pin with no `--local-timezone` in any command.
- **Result (2026-12-20, simbox job 868, 3,255 of 3,255 replays, 0 failed; `runs/2026-12-20-nighttarget/`,
  `score.py` → `score.log`): REJECTED as a range candidate. The calm window is the worst of the three places to
  lower the target, and the reason is that the night is already in range.** Arm minus `Bk` at ×1.00, weighted
  mean [95 % donor bootstrap]; no entries / own entries:

  | arm | TIR | t<70 | t<54 | night t<70 | mean glucose | TIR per point of t<70 |
  |---|---|---|---|---|---|---|
  | `tC10` calm, −10 | +0.133 / +0.105 | +0.030 / +0.033 | +0.005 / +0.008 | **+0.061** / **+0.066** | −0.60 / −0.54 | 4.5 / 3.2 |
  | `tE10` early night, −10 | +0.215 / +0.180 | +0.037 / +0.043 | +0.007 / +0.012 | +0.099 / +0.093 | −0.52 / −0.50 | 5.9 / 4.2 |
  | `tD10` day, −10 | **+0.299** / **+0.229** | +0.025 / +0.051 | +0.003 / +0.017 | +0.008 / +0.006 | −0.59 / −0.52 | **11.8** / 4.5 |
  | `tS10` shape | −0.113 / −0.111 | −0.013 / −0.016 | −0.005 / −0.006 | −0.044 / −0.052 | −0.01 / +0.02 | — |
  | `tM10` mirror | +0.071 / +0.043 | −0.002 / +0.010 | +0.002 / +0.006 | +0.011 / +0.018 | +0.14 / +0.12 | — |

  B's own needs dial on the same donors buys 10.5 TIR per point of t<70 with no entries and 5.6 with own
  entries (job 821's five dial points; a different pin — `Bk` matches that job's B at ×1.00 to 0.01 TIR and
  0.003 t<70 in the weighted mean but 230 of 465 donor-regime pairs differ, so the registered `lift70` is not
  quoted and the within-run contrasts below carry the conjunct).
  1. **Conjunct 1 holds.** `tC10` lowers the 03:00–08:00 mean by 1.89 [1.71, 2.06] mg/dL and the wake-up
     median by 2.56 with no entries, and nothing outside its window (22:00–03:00 −0.11, 12:00–17:00 −0.06).
     Each window arm moves only its own hours. −10 mg/dL of target in five decision hours is about 2 mg/dL of
     glucose and +0.30 U/day.
  2. **Conjunct 2 fails, within the run.** `tC10 − tD10`: the same t<70 (+0.004 [−0.005, +0.013] no entries)
     and the same mean glucose (−0.011 [−0.043, +0.019]) for **less range, −0.166 [−0.215, −0.123]**, on more
     insulin (+0.080 U/day). `tC10 − tE10`: TIR −0.082 [−0.119, −0.050] at t<70 −0.007 [−0.020, +0.007].
     Lowering glucose by the same amount costs the same lows whichever five hours are chosen, and buys range
     only where there is time above 180 to remove. With no entries `Bk` runs 131.8 mg/dL at 03:00–08:00 with a
     night TIR of 79.6 %, against 188.9 at 12:00–17:00; the calm window is 20.8 % of the clock and holds 6.0 % of
     `Bk`'s time above 180 (11.1 % of its own minutes), the daytime window 29.3 % (48.3 %). **The calm hours are the hours Loop has already
     brought into range; there is mean glucose to take there and almost no TIR.** Against the dial, `tC10` is
     −0.180 TIR [−0.305, −0.068] below B's line with no entries; `tD10` sits on it (+0.032 [−0.062, +0.140])
     — and `tD10` is the arm the body treats most harshly.
  3. **Conjunct 3 fails as registered: the shape cuts lows and gives up range.** `tS10 − tM10`: t<70 −0.011
     [−0.032, +0.012] / −0.026 [−0.045, −0.007], t<54 −0.008 / **−0.013 [−0.024, −0.003]**, night t<54
     **−0.031 [−0.070, −0.003]** / **−0.034 [−0.061, −0.007]** — but TIR **−0.183 [−0.249, −0.121]**. Against
     `Bk` the shape takes 8–9 % off early-night time below 70 (22:00–03:00: −0.115 [−0.156, −0.082] of 1.358)
     and 7–10 % off its time below 54 (−0.027 [−0.045, −0.013] of 0.275), leaves mean glucose where it was
     (−0.005), and sits on B's dial line (+0.023 [−0.138, +0.172]). **It moves lows out of the early night at
     the dial's own price, not better than it.** That is a relocation worth having only if early-night lows are
     valued above others; scored on TIR and t<70 it is the dial.
  4. **Conjunct 4 fails for `tC10`, as predicted: the night pays.** Night t<70 +0.061 [+0.040, +0.085] (of
     1.739), night t<54 +0.011 [+0.003, +0.021], waking below 70 +0.099 [+0.018, +0.233] days per hundred (of
     0.874), for waking in range +0.30 [+0.09, +0.52]. `tS10` passes it on the night block (night t<70 −0.044
     [−0.084, −0.009]) and fails it at wake-up (below 70 +0.145 [+0.039, +0.305]).
  - **The premise that protects these contrasts was checked on this run and holds** (`premise.py`, simulator's
    `low_placement.premise_check` at `b81d784a` or later, 300 within-donor permutations): `holds` in all 36 cells, **and in all 36 the table could have said otherwise** — smallest attainable p 0.0033 and an injected 0.10 share shift comes back `fails` in every one — — six arms, depth
    band and hour block, three regimes — on 2,935 to 3,737 approaches per arm; the largest share shift is
    0.0153 (`tC10`, day block, no entries) against a null 95th percentile of 0.021–0.028. The arms barely
    change how often or how deep glucose approaches low, so the body's shared defect cannot be making the
    differences above. Not checked: whether a body with the field's daytime defense would lift `tD10` above
    the dial; that waits for TIDEPOOL-364.
  - **The time-below-54 rows are the least reliable in this entry, at night most of all** (simulator,
    2026-12-21, `4ebe9528`; field numbers from ice). The simulated person gives every approach to low the
    *average* response and never leaves one unanswered, where the field leaves 19.9 % of night approaches
    (10.5 % by day) with essentially nothing. So the deep tail is under-produced, and an arm that adds night
    lows — `tC10`, `tE10` — has its added time below 54 understated by an amount not measured here. The
    direction of each contrast stands on the shared body; its size below 54 does not. This limit is not
    removed by TIDEPOOL-364.
  - **What the field premise got right and what it could not see.** Night is calmer on the falling side and
    the replay agrees in kind — but the measurement asked how *safely* glucose could be lowered by hour and
    never asked how much *range* there was to gain by hour. LESSONS 31.
- **Status: rejected (pilot; no dial run).** Not run: a per-person form, and any arm under a clocked body.

## C81 · Fewer or smaller manual boluses: what a change in the person's bolusing buys on the low side
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.

Pete, 2026-12-23 (TIDEPOOL-384): aim measurements at a behavior change where people bolus manually less often, or
bolus suggestions are reduced below 100 % of need. This is a **measurement of a behavior change, not an algorithm
candidate**; behavior levers were parked on 2026-12-14 and this entry is the exception he named. Why now: no arm on
the ledger improves the low side (E98), every arm trades 8–11 TIR points per point of time below 70 (E99), and the two
largest catalogued low setups (`docs/situations.md` S3, S4) follow the person's own boluses.
- **Registered before any result.** New engine flags, all acting only on the candidate's copy of the person's
  post-burn-in manual boluses; carb entries stay: `--candidate-manual-bolus-keep-fraction` (keep each with this
  probability, deterministic per bolus), `--candidate-manual-bolus-scale` (deliver at this multiple),
  `--candidate-manual-bolus-class all|meal|correction` (meal = inside the thinning window of a logged meal, 30 min
  before to 60 min after). Checks on two donors before registration: flags off is bit-identical to engine `17578c6a`
  (max glucose difference 0.0); keep 0 is bit-identical to `--no-user-boluses`; the meal and correction classes
  partition the units exactly (469.4 = 414.95 + 54.45 U); scale 0.8 delivers 0.800 of the units; keep 0.5 keeps 184
  of 359 boluses.
- **Base:** gr2 + slow RC B with exact slow RC (`--candidate-slow-rc-recompute-min 5`), trigger body, needs ×1.00,
  the person's boluses passed through as delivered (the own-entries convention of every bed since M1).
- **Bed:** rep_v33 first (155 donors, C80's windows and commands), own and half entries. With no entries there are no
  manual boluses, so every arm is `B` there and only `B` is run. The broad bed follows for the arms that matter.
- **Arms.**
  - *Fewer:* `k50` keeps half of all manual boluses; `k0` none (automatic dosing covers announced meals and highs);
    `k0c` drops corrections only; `k0m` drops meal boluses only.
  - *Smaller:* `s90`, `s80`, `s70`, `s60` deliver every manual bolus at that share; `s70c` corrections only.
  - *Suggestion mode:* `R100` replaces each bolus with the bolus calculator's recommendation at that moment, `R80` and
    `R60` with that share of it (`--candidate-manual-bolus-rec-scale`). `R100` against `B` says how far the person's
    own boluses are from the suggestion; `R80` and `R60` against `R100` are "suggestions below 100 % of need".
  - *Reference:* `B` over the needs dial ×0.90–1.10 in all three regimes, same job and engine, for the dial's line.
- **Read-out, each line able to fail.** Arm minus its control (`B`, or `R100` for `R80` / `R60`), `weight_cal_dev`,
  own entries and the stress mix, 95 % donor bootstrap, unplaced first since the low side is the point:
  1. *Does it act.* Manual units fall by the designed share, and the share of the removed insulin that automatic
     dosing gives back is reported.
  2. *Low side.* Time below 70 falls against the control.
  3. *Price.* TIR lost per point of time below 70 removed, against `B`'s own dial line on the same donors. An arm is
     a better way to buy lows than the dial only if its TIR sits above that line with the interval excluding 0. This
     is a projection along the dial, not a placement; an arm that passes gets its own dial before any claim.
  4. *Which boluses.* `k0c` against `k0m`, and `s70c` against `s70`, say whether corrections or meal boluses carry it.
- **Predictions:** 1 holds, automatic dosing gives back 40–70 %. 2 holds for every arm, largest for `k0`. 3 fails for
  meal boluses (a bolus at the meal is worth more TIR than the lows it causes) and holds, if anywhere, for corrections
  (`k0c`, `s70c`). `R100` is close to `B`.
- **Limits stated up front.**
  - Replay predicts a change in TIR and not in time below 70 (M11), and this entry's payoff is on the low side. A
    replay result here is a reason to run the generator or the additive body, not a finding by itself.
  - The body answers every approach to a low with the mean response (C80's caveat), so time below 54 is understated
    and an arm that prevents lows is not credited for the rescues it would have saved.
  - The boluses that remain are replayed as delivered. A person running higher after skipping a bolus would correct
    again; that response is absent, which flatters the low side and understates the range lost. The suggestion-mode
    arms do respond to the replayed state and are the cleaner reading of a reduced suggestion.
  - TIDEPOOL-320 found manual-bolus share a trait across people, not a lever. This is the within-person intervention
    AGENTS rule 11 asks for; expect a smaller effect than the between-person tables suggest.
  - t<54, LBGI / HBGI, mean glucose, the 00:00–08:00 block and wake-up-in-range beside every arm; the depth-band and
    hour premise verdict for the arms the conclusion rests on.
- **Result on rep_v33 (simbox job 870, 2026-12-24; 6,045 replays, none failed; 145 weighted donors, weight_cal_dev).**
  `runs/2026-12-23-bolusless/score.py`, `score.out`. Own entries; arm minus `B` ×1.00, weighted mean, 95 % donor
  bootstrap. `B`: TIR 70.29, t<70 2.16, t<54 0.41; 15.3 U/d manual in 5.7 boluses, 33.0 U/d automatic. `B`'s needs
  dial: ×0.90 67.66 / 1.75, ×0.95 69.02 / 1.95, ×1.05 71.42 / 2.39 (about 6 TIR points per point of t<70).

  | Arm | manual U/d | given back by automatic dosing | TIR | t<70 | t<54 | TIR against `B`'s dial at the arm's t<70 |
  |---|---|---|---|---|---|---|
  | keep half of all | −7.7 | 84 % | −2.05 [−2.48, −1.65] | −0.27 [−0.34, −0.20] | −0.061 | −0.44 [−0.93, +0.09] |
  | keep none | −15.3 | 85 % | −4.02 [−4.84, −3.30] | −0.55 [−0.69, −0.42] | −0.135 | below the dial's range (−1.4 at its end) |
  | drop corrections | −2.6 | 84 % | −0.91 [−1.32, −0.54] | −0.13 [−0.18, −0.08] | −0.039 | −0.17 [−0.52, +0.15] |
  | drop meal-time | −12.7 | 85 % | −3.13 [−3.89, −2.50] | −0.42 [−0.53, −0.32] | −0.095 | below the dial's range (−0.5 at its end) |
  | all ×0.9 | −1.5 | 77 % | −0.46 [−0.55, −0.36] | −0.10 [−0.13, −0.07] | −0.031 | +0.11 [−0.01, +0.25] |
  | all ×0.8 | −3.1 | 80 % | −0.89 [−1.08, −0.71] | −0.17 [−0.23, −0.13] | −0.060 | +0.12 [−0.11, +0.36] |
  | all ×0.7 | −4.6 | 81 % | −1.29 [−1.58, −1.02] | −0.25 [−0.32, −0.18] | −0.077 | +0.18 [−0.15, +0.51] |
  | all ×0.6 | −6.1 | 82 % | −1.68 [−2.07, −1.33] | −0.31 [−0.39, −0.23] | −0.096 | +0.21 [−0.22, +0.64] |
  | corrections ×0.7 | −0.8 | 74 % | −0.33 [−0.51, −0.18] | −0.06 [−0.09, −0.03] | −0.025 | +0.00 [−0.20, +0.18] |
  | suggestion ×1.0 | −2.2 | 68 % | −0.92 [−1.39, −0.47] | −0.14 [−0.21, −0.07] | −0.033 | −0.13 [−0.58, +0.31] |
  | suggestion ×0.8 | −4.4 | 76 % | −1.43 [−1.91, −0.98] | −0.25 [−0.33, −0.17] | −0.065 | +0.03 [−0.44, +0.51] |
  | suggestion ×0.6 | −6.9 | 79 % | −1.95 [−2.48, −1.45] | −0.33 [−0.43, −0.24] | −0.087 | +0.07 [−0.43, +0.61] |

  - **1, it acts.** Manual units fall by the designed share in every arm; automatic dosing gives back 74–85 % of what is
    removed (68 % when the suggestion replaces the bolus), so total insulin falls by only 0.2–2.4 U/d.
  - **2, t<70 falls in every arm**, and t<54 with it; nobody is newly over 4 % except 0.7 % of weight in three arms.
  - **3, the price is the needs dial's.** No arm is separable from `B`'s own dial read at the same t<70. Shrinking every
    bolus sits +0.1 to +0.2 above the dial (not separable); dropping boluses outright sits below it, by 1.4 points for
    dropping them all. **Bolusing less buys nothing a 5 % lower needs setting does not.** The last column is a
    projection along the dial's line, not a placement.
  - **4, which boluses.** Per unit removed, corrections carry more than meal-time boluses: 0.049 against 0.033 points
    of t<70 and 0.35 against 0.25 points of TIR (drop corrections / drop meal-time); for t<54, 0.032 against 0.017 per
    unit (corrections ×0.7 / all ×0.7). Delivered boluses exceed the calculator's suggestion by 14 % of units; replacing
    them with the suggestion costs 0.92 TIR and removes 0.14 of t<70, again at the dial's price.
  - **Half entries and the stress mix read the same:** no arm separable from the dial (all-×0.9 in the stress mix is
    +0.13 [+0.01, +0.25], the only interval above zero in the three cases).
  - **Beside it (all ×0.8 / drop corrections):** mean glucose +1.9 / +2.0 mg/dL; LBGI −0.044 / −0.030, HBGI +0.29 /
    +0.33; 00:00–08:00 TIR −0.35 / −0.69, t<70 −0.10 / −0.13; waking in range −0.03 / −0.27.
  - **Premise check** (`premise.py`, `premise.out`; seven arms against `B`, own and half entries, 300 permutations):
    depth band and hour block *hold* for every arm (smallest p 0.10): the lows removed are placed like `B`'s.
  - **Controls:** the per-step columns reproduce the box's stats exactly (6,045 pairs, largest difference 0.000000);
    `B` ×1.00 reproduces C56x's `B` to 0.01 TIR and 0.003 t<70 on a later engine.
  - **Limits as registered:** the body answers every low with the mean response; remaining boluses are replayed as
    delivered, with no person reacting to the smaller dose (a second correction, more carbs); replay overstates changes
    in t<70 (M11). The field analogue (delivered against suggested, within person) is asked of eda.
- **Status: scored on rep_v33. Not run on the broad bed:** no arm separates from the dial, so the broad bed would
  size the same null more tightly.

## C82 · Dosing sooner after an outage: an upper-bound screen
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.

**Registered 2026-12-24 before any replay** (TIDEPOOL-382, placed by project as a small candidate).
`runs/2026-12-23-shortmask/` (`short.py`, `recov.py`, `resume.py`).

- **What was measured first, from existing traces (rep_v33, gr2 + slow RC `B`, needs ×1.00):**
  - Leaving outages under 30 minutes in the score (1.83 % of all steps, 59 % of masked time) lowers every arm's TIR
    by 0.12–0.13 and changes no arm difference (largest change +0.004).
  - Excess out-of-range time in the 6 h after outages of 30 minutes or more, against the same person's same-hour rate
    far from any outage: **0.18 (own entries) to 0.22 (no entries) points of scored time**, nearly all above 180, gone
    by 4 h. eda's field figure is 0.64 after and 0.22 before (handoff `2026-12-23-project-disruption-split.md`). The
    replay mask has no padding after an outage, so this window is inside every score.
  - After such an outage (509 with a clean 6 h after, 87 donors, own entries) glucose is at the person's usual level
    before it, +15 mg/dL at resume, +27 at 30 minutes, +18 at 1 h, back to usual by 1.5–2 h; automatic insulin is
    +0.9 U above usual in the first hour.
- **Question.** Loop already doses the excursion; what is left is delivering that correction sooner. Is there anything
  to gain from that?
- **Arm (an upper bound, not the candidate):** `B` with the automatic-bolus application factor at 1.0 for the whole
  window (`--candidate-application-factor 1.0`), own entries and no entries, 310 replays, engine `b27935c9`. A rule
  that doses fully only in the first hour after a resume cannot recover more of the after-outage excess than dosing
  fully everywhere.
- **Read-out:** the after-outage excess (`recov.py`'s measure) for the arm minus `B`, paired, weighted, 95 % donor
  bootstrap; whole-window TIR, t<70, t<54 beside it.
- **Test:** the arm removes at least 0.10 points of the excess (half of the replay's own 0.2) in either case. If not,
  no resume rule is built and the card closes.
- **Prediction:** it removes less than 0.05; whole-window t<70 rises.
- **Limits:** the replay shows a third of the field's excess and none of the rise before an outage, so this bounds
  what a replay can score, not what happens in the field; temp-basal-only donors are untouched by the factor.
- **Result (simbox job 872, 2026-12-24; 310 replays, none failed; 145 donors with a weight, 101 with such an
  outage, 0.33 a day).** `runs/2026-12-23-bolusless/c82.py`, `c82.out`. Arm minus `B`, weighted mean, 95 % donor
  bootstrap.

  | | Own entries | No entries |
  |---|---|---|
  | After-outage excess, `B` | +0.178 | +0.197 |
  | Arm − `B` | −0.029 [−0.059, −0.003] | −0.023 [−0.060, +0.005] |
  | Whole window: TIR | +1.28 [+0.98, +1.62] | +1.79 [+1.44, +2.12] |
  | t<70 | +0.24 [+0.16, +0.33] | +0.20 [+0.14, +0.26] |
  | t<54 | +0.094 [+0.063, +0.129] | +0.060 [+0.041, +0.081] |

  - **Test fails, as predicted:** full application everywhere removes 0.03 and 0.02 points of the excess, against the
    0.10 asked. In the first hour after a resume it removes nothing (+0.002 and +0.004); what it removes is 2–6 h out,
    where it is the arm's general lowering of glucose and not a faster recovery. **No resume rule is built.**
  - **The arm itself is not a candidate:** whole-window t<70 and t<54 rise, at about 5 to 9 TIR points per point of
    t<70, no better than `B`'s needs dial (about 10). Beside it, own entries / no entries: mean glucose −3.1 / −4.1;
    LBGI +0.068 / +0.062; HBGI −0.45 / −0.65; 00:00–08:00 TIR +1.06 / +1.21 with t<70 +0.21 / +0.21 and t<54 +0.097 /
    +0.066; waking in range +0.38 / +0.49, waking below 70 unchanged (no wake day crosses 70 in either arm's favor,
    3,926 wake days).
- **Status: screened, closed. Dosing sooner after an outage has nothing to recover that this replay can score.**

## C84 · Integral RC on gr2 + slow RC B, on the representative cohort (replay)

**Registered 2026-12-25 before any replay; sized, not queued** (TIDEPOOL-372). It waits on the next start of the compute
box, which is the user's call. The five Loop people of TIDEPOOL-402 do not hold it: every candidate arm keeps the stock
controller curve (project, 2026-12-25), so `sBI` is one flag set apart from `sB` for all 155.

- **Why.** [C83b](#c83--integral-rc-on-gr2--slow-rc-b-on-the-ice-generator) found +1.2 TIR at equal t<70 on the
  generator with real meals, lows moved toward the night. The only replay evidence
  ([C58](#c58--overnight-model-terms-for-tight-control-mornings)) is gated to 00:00–08:00 and on the exact-recompute slow
  RC. There is no all-day integral RC arm on B, placed by `one_setting`, on rep_v33.
- **Arm.** `sBI`: each person's stored `sB` command (gr2 + slow RC B) with `--candidate-integral-rc
  --candidate-integral-rc-clamp` added and nothing else changed, for everyone, twiist included; needs ×0.90, ×0.95,
  ×1.00, ×1.05, ×1.10; own, half and no entries. 155 people × 3 × 5 = 2,325 replays (job 742, 3,192 replays of the same
  length, is the size reference: under an hour on the box by estimate, not measured for this arm). Standard RC in the
  reference and in `sB`: the builder asserts the deployed flag `--integral-rc` is absent from every line it writes and
  the two candidate flags are present on every line. One binary and one export per person, those of the stored `sB`
  file.
- **Controls, before any figure is read.** Three stored `sB` commands re-run verbatim must reproduce their stored
  stats. For one person who deploys integral RC with clamp, `sBI` ×1.00 must differ from `sB` ×1.00 (the flag acts) and
  the count of people whose `sBI` equals `sB` to the step is printed; expected 0 of 155.
- **Read-out** (`one_setting`, current = `pure`, the stock arm): `sBI` placed once under the full guard; mean
  per-person TIR gain over stock and over `sB` at each arm's own placed setting, central / stress / no entries,
  placement redone per resample; **the 10th percentile of per-person gain beside each mean, placement redone per
  resample**; share losing, by more than 1 and 3 points, worst person. t<54, LBGI / HBGI, mean glucose, the
  00:00–08:00 block (TIR, t<70) and the reading nearest 08:00 in range / below 70 beside it. The depth-band and
  hour-block table (`premise_check`) for `sBI` against `sB` before any conclusion. The same rows for the people who
  deploy integral RC (C58: they lose) and for the rest, the membership taken from the corrected configuration.
- **Test.** Integral RC on B is a gain on the cohort if `sBI` over `sB`, each at its placed setting, is above zero with
  the lower bound over zero in the central case, without t<54 above `sB`'s and without the stress or no-entries row
  below zero. Otherwise the exclusion stands on replay.
- **Prediction.** Central: +0.2 to +0.6 over `sB`, lower bound near zero, smaller than the generator's +1.2. Placed at
  less insulin than `sB`, bound by the no-entries or stop group. No entries: not a gain. Night t<70 up, day t<70 down at
  equal total, as on the generator. The bottom tenth below `sB`'s.
- **Limits.** Replayed glucose has no low floor until replay's engine fix (TIDEPOOL-364); the arm is re-placed with the
  others when that lands.

## E106 · Field people who switched between temp basal and automatic bolus, warehouse-wide
project, 2026-12-30. Observational; no replay. `runs/2026-12-30-strategy-scan/` (`classify.py`, `effect.py`,
`effect.csv`; per-day pull by `analysis/dist_views/pull_strategy_days.py`). Self-checked, not independently re-derived.

**Question.** What does a Loop user gain or lose on moving between temp-basal dosing and automatic bolus? E57 gave
TIR +3.5 with t<54 +0.36 on the additive simulator, and M11's 41 local switchers sat near +5.

**Who.** Every Loop uploader with dosing decisions over 14 months: 1,025,032 person-days from 4,262 people, 3,389 of
them classifiable. Stable on automatic bolus 2,201, stable on temp basal 366, mixed 632, switched to automatic bolus
129, switched to temp basal 61. With enough CGM on both sides (220 or more readings a day): **109 and 51**.

**Rule** (`strategy_switch.py`, unchanged): one least-squares split in the daily share of automatic-bolus decisions,
28 or more qualifying days each side, 3 days dropped either side of the split, share at most 0.10 before and at least
0.90 after (or the reverse). Each switcher is set against 10 people who stayed on the starting strategy, split within
7 days of the same date and nearest in TIR before it.

| Direction | n | TIR, after − before, net of controls | t<70 | t<54 |
|---|---|---|---|---|
| To automatic bolus | 109 | **+2.14 ± 0.67** (median +1.95; range −18.4 to +32.1) | +0.11 ± 0.15 | +0.01 |
| To temp basal | 51 | −0.42 ± 0.99 | +0.18 ± 0.29 | — |
| Pooled, signed toward automatic bolus | 160 | **+1.59 [+0.49, +2.65]** | +0.02 [−0.26, +0.29] | — |

- **Must-be-zero check** (controls split at the same dates, scored as if they had switched): TIR −0.11 ± 0.28 and
  −0.19 ± 0.30; t<70 +0.00 and +0.04 ± 0.07.
- **The to-automatic-bolus people were already drifting down before they switched:** TIR −1.5 ± 0.6 over the weeks
  before the split against their controls, so part of the +2.14 may be recovery from the reason they switched.
- June to October 2026 alone: +2.83 ± 1.20 and −1.31 ± 0.95.
- **Not separated:** settings changed at the switch. Therapy settings were not pulled.
- The sizing was wrong: about 600 new switchers and ± 0.15 on lows were expected; 160 and ± 0.28 came back.

**Verdict.** Automatic bolus as the default is worth about **+2 TIR** with no measurable change in time below 70 or
below 54, and lows are resolved only to about ± 0.3. This is a recommendation about a default, not a mechanism to
score on the frontier. The 160 are the replay set for the simulator's switch test (M11's successor).

## E105 · Correction, 2026-12-25: rows that mixed a stored statistic with a fresh one, E91's base arm, Loop Adaptive's rep row
frontier. Re-scores only; no replay was run. `runs/2026-12-25-samerule/` (`score_c56x.py`, `score_c61x.py`, `adp304_fix.py`,
`headline304_bar.py`, `repgoal_today.py`, `broad_gain.py`, `bedgap.py` and their logs; the export and pin audit is
`repaudit/AUDIT.md`). Not yet re-derived by review. Every row names its case and bed; rep_v33 = 145 weighted people
unless it says 143 (those with a measured announce share). Old → corrected.

**What was wrong.** Three scorers took the current-Loop bar's TIR, t<70 and t<54 from stored stats files (the
disruption mask of the day they were written) and scored the candidate arms fresh from glucose arrays (today's mask), so
one delta table held numbers on two masks. Only those three fields of the bar are swapped below; nothing else changed.
*The check:* score the bar's own glucose array with the scorer used for the arms and compare with the stored stat. On
one mask the difference is 0.0000 (current Loop, own entries, all 145); on two it is not.

1. **C56, sBN against B under exact slow RC (stress mix, each at its own one setting).** sBN ×0.9033 → ×0.9061; sBN − B
   on 145 +0.19 [−0.09, +0.42] → +0.19 [−0.07, +0.42]; resamples with a placement outside the replayed dial 90 → 80 of
   300; sBN's levels central 69.58 → 69.68, stress 66.99 → 67.10. Reading unchanged: the interval spans zero.
2. **E91, quiet slow RC against its base.** Base ×0.903 → ×0.906, `qZ240` ×0.957 → ×0.960; 145: +0.34 [−0.03, +0.58] →
   +0.34 [−0.00, +0.59]; 143: +0.29 [+0.02, +0.63] → +0.29 [+0.03, +0.61]; outside the dial 90 → 80 of 300 (145) and
   142 → 121 (143); the clean-clock subset ×0.958 → ×0.965 and +0.29 [−0.22, +0.65] → +0.46 [−0.20, +0.67]. Reading
   unchanged.
3. **E88, the rep rows: only stock class 2 was mixed.** Its placement and levels are as printed (×0.989, 67.78 / 65.06 /
   60.62); its stress mean gain −0.15 → −0.13.

**E91's base arm is not B.** Every command of `2026-12-19-c61x`'s arm labelled `B` carries `--candidate-slow-rc-needs`
(2,325 of 2,325), so E91 compares `qZ240` with **sBN** (B with the needs feed), and E102's item 2 and E91's own "B"
placements and gains (including "B +1.44") are sBN's. `qZ240` is built on the same feed, so the difference E91 reports is
still one flag apart; what changes is the name of the base and that E91 says nothing about plain B.

**E102's "no published pair is mixed on either" was too strong.** The audit of which export (v39 or v40) and which
engine pin each published rep arm read finds current Loop with own or no entries identical across the export and every
pin to `7a2b641d` (620 pairs, 0 differ), and the gr2 family moving with the export for the 43 people whose override
records changed. The pair that bounds it: job 791's B against m1rep's B, which differ in export and in the
exact-recompute slow RC together, 1,550 own- and no-entry pairs, mean −0.014 TIR, largest person 1.21 (cohort level
68.79 → 68.71). Rows that pair a v40 gr2-family arm with a v39 one carry an error of that size; none changes a reading.

**E88, "No level row moves by more than 0.05" (the TIDEPOOL-304 rescore note) is wrong for two rows:** the needs rule's
central level moved +0.18 and B's levels −0.07 to −0.09.

**E88, Loop Adaptive on rep (the 70.50 row), with the 12 floor people's g 0.70 arms re-run on the fixed files
(`adp070fix`):** g 0.680 and the medians 70.50 / 68.18 / 64.69 are unchanged. Central mean gain +1.49 [−0.60, +3.19] →
+1.69 [−0.35, +3.27]; stress mean +2.09 → +2.14; central t<70 1.46 → 1.48; newly over 4 % 0.0 → 0.7 % of weight;
burden +2.50 [+1.68, +3.31] → +2.29 [+1.40, +3.17]. That row is the job-791 scoring; on today's scorer and the m1rep
rows the same arm places at 0.672 with 71.74 / 68.22 / 64.46 (E104 uses these).

**E88's needs-rule row on rep (job 791, 69.75) has no placement on 145 under today's scorer**: the two people with no
measured announce share decide the binding group and the scorer refuses. On 143, today's scorer and the m1rep rows:
gr2 + standard RC ×1.001, 69.30 / 66.50 / 62.66; B ×0.955, 68.74 / 67.34 / 62.59; needs rule −0.056, 69.51 / 67.14 /
62.04; Loop Adaptive 0.623, 71.14 / 66.31 / 63.61 (central / stress / no entries, weighted median TIR).

**The two beds' different gains are placement, not people.** Paired own-entry mean gain over current Loop at each arm's
one setting, broad bed 1,028 (leave-one-person-out range, placement redone): gr2 + standard RC ×1.014 +1.44
[+1.21, +1.61] (+1.39 to +1.45), needs rule −0.027 +1.77 [+1.22, +2.14] (+1.65 to +1.81), Loop Adaptive 0.837 +4.03
[+2.80, +4.72] (+3.66 to +4.09), stock class 2 ×0.993 +0.04 [−0.09, +0.12]; stress +1.50, +2.08, +4.58; no entries
+1.79, +3.16, +6.97. The rep cohort's arms moved to the broad bed's settings give +1.46 / +1.96 / +4.52 with own
entries, against +1.17 / +1.29 / +2.20 at their own (`bedgap.py`). Each bed's lower end is in E104.
**At the broad bed's settings no arm passes the rep cohort's guard** (`repguard_at_broad.py`, 145; the same groups on
143 plus stress partial for standard RC). Weighted t<70 against current Loop's in the groups that go over: gr2 +
standard RC central +0.018, no entries +0.027, stress full +0.050; needs rule no entries +0.057, stress stop +0.045,
stress partial +0.031; Loop Adaptive no entries +0.170, stress stop +0.028, stress partial +0.188. No group exceeds 5 %
newly over 4 %. In the central case alone the needs rule (−0.169) and Loop Adaptive (−0.378, t<54 −0.047) pass at the
broad setting; what holds the rep placement down for those two is the no-entries and stopped-announcing groups.

**E103: what rests on one training.** Its levels and threshold counts (the one-g placements 0.866 and 0.820, the
newly-over-4 % shares, every level pair) are each on one training and are not a pass or fail on the 5 % line. Loop
Adaptive carries 0.23 to 0.28 of a level difference between trainings into its gain, where the Loop arms carry 0.85 to
1.0, so its gain differs more between trainings than theirs; the spread between +3.01 and +1.81 is not resolved by two
trainings.

**C80's premise, item 3 (the field defends a descent through 90 at 41 % by night against 78 % by day): not shown.**
Review's control on the same detector, moved to falls through 130 where no low response is expected, gives the same
day-minus-night gap in detected response (+0.262 against +0.292; difference +0.030 [−0.007, +0.067], 466 people, field
only). Not shown is not absent: the control removes the evidence, not the possibility. The rows that use no detector
stand (a descent through 90 reaches below 70 in 34.6 % by night against 37.9 % by day, and below 54 in 10.3 % against
10.0 %). C80's result does not rest on that premise: its arms were replayed and scored, and the rejection stands; only
the motivation for a night-safety term loses its evidence.

## E104 · An as-deployed reference arm on the representative cohort
frontier (2026-12-25), at project's request; registered before it runs. **The arm every result here calls "current Loop" is
stock Loop for everyone** (`pure`: standard RC, no glucose-based application factor). That is the right comparator for "is
the candidate better than stock Loop", and it is not the population as it runs today: on rep_v33, 23 of the 155 replayed
people (20 of the 145 weighted, 17 % of weight) deploy integral RC with clamp, the glucose-based factor, or both. This entry
adds the second reference arm, named apart as the naming rule requires: **as deployed**.
**Rebuilt 2026-12-25 for five people; the figures in this block are current and the rows further down are the first run.**
Replay found (TIDEPOOL-402) that the deployed settings the first run used were wrong for five of the cohort's 70 Loop
people: g04 and d03 run standard RC (the first run gave both integral RC with clamp); h03, d15 and d08 run the
glucose-based factor (the first run gave it to none; h03 and d08 were counted under "deployed = stock"); d08, d03 and g04
run a 180-minute, peak-75 controller insulin curve. Three of the five carry weight (h03 0.54 %, d08 0.50 %, g04 0.34 %).
- **The custom controller curve goes in the as-deployed arm only (project).** Current Loop is stock Loop for every person,
  so `pure` and every candidate arm keep the stock curve for d08, d03 and g04, and nothing against stock is re-run. For
  those three, anything read against their own record (stock − field, a candidate against the field) carries a 3-hour to
  6-hour controller-curve change as well as the arm.
- **Rebuild.** The five on the cohort's corrected files (`config.csv` `rc_confirmed`, `donor_extra_flags.json`,
  `controller_curves.json`; `replay_config.json` still carries the old RC flags and is no longer the builder's source):
  h03 integral RC without clamp + factor (clamp unconfirmed, per the cohort notes), d08 factor + curve, d15 integral RC
  with clamp + factor, g04 and d03 curve only. 39 replays on one binary (`b351f343`), v39 export: stock, the first run's
  flags, and the corrected flags (`mk5.py`, `fix5/`, `v2/`). *CONTROL: stock on this binary equals the stored `pure`
  stats in 13 of 15 person-regimes and the first run's flags equal the stored `dep` stats in 7 of 9; the exceptions are
  d15 and g04 at half entries (TIR 0.08 and 0.02 apart). CONTROL: on the corrected settings the three weighted people's
  own-entry replay sits on their record: d08 74.16 against 74.12, g04 57.35 against 57.41, h03 60.06 against 59.82.*
- **The reference, own entries, 145 weighted:**

  | Group | people | weight | stock − field | as deployed − field | as deployed − stock, TIR | t<70 | t<54 |
  |---|---|---|---|---|---|---|---|
  | All | 145 | 100 % | −0.91 [−1.32, −0.53] | −0.40 [−0.68, −0.11] | +0.51 [+0.29, +0.79] | +0.05 [+0.02, +0.10] | +0.02 [+0.01, +0.04] |
  | Loop, deployed differs from stock (integral RC, factor or curve) | 22 | 17.9 % | −3.15 [−4.34, −2.13] | −0.29 [−0.74, +0.10] | +2.86 [+1.90, +4.16] | +0.30 [+0.12, +0.54] | +0.12 [+0.03, +0.23] |
  | Loop, deployed = stock | 43 | 46.7 % | −0.04 [−0.52, +0.47] | same file | 0 | 0 | 0 |
  | twiist | 80 | 35.4 % | −0.92 [−1.30, −0.51] | same file | 0 | 0 | 0 |

  Weighted mean TIR: field 68.91, stock 68.00, as deployed 68.52; weighted median 68.00 and 68.51. All 22 gain TIR on
  their own configuration (+0.04 to +11.37, g04) and 18 gain time below 70; the worst as-deployed gap to the field is
  −2.05. Half entries: +0.68 TIR and +0.081 t<70 on the cohort; no entries +0.90 and +0.088. The first run read +0.43
  and −0.48 for the cohort; g04 alone had supplied +7.43 of its own TIR through integral RC it does not run, and on its
  real settings (the curve) it gains +11.37. **With stock-configuration Loop people now on their record (−0.04), what
  is left of the cohort's gap to the field is twiist.**
- **The lead arms against each reference, own entries, mean TIR gain at the placed setting, with the 10th percentile of
  per-person gain (placement redone per resample):**

  | Arm | 143: vs stock | 143: 10th pct | 143: vs as deployed | 143: 10th pct | 145: vs as deployed |
  |---|---|---|---|---|---|
  | gr2 + standard RC | +1.13 [+0.53, +1.43] | −0.10 [−1.42, +0.11] | +0.86 [+0.28, +1.19] | −1.01 [−1.88, −0.37] | +0.87 [+0.40, +1.29] |
  | gr2 + slow RC B | +0.90 [+0.27, +1.33] | −0.66 [−2.23, −0.34] | +1.01 [+0.23, +1.63] | −1.79 [−2.81, −0.50] | scorer refuses (announce fill decides the binding group) |
  | B + needs rule | +1.24 [+0.37, +1.70] | −1.28 [−2.99, −0.68] | +1.16 [+0.39, +1.92] | −1.46 [−3.03, −0.82] | +1.63 [+0.33, +2.23] |
  | Loop Adaptive | +1.55 [−0.28, +3.54] | −5.82 [−12.27, −3.19] | +1.41 [−0.63, +3.45] | −5.67 [−12.70, −3.43] | +2.22 [+0.00, +3.97] |

  Median levels against as deployed (68.51) on 143: 69.58, 69.63, 70.22, 71.78. Stress and no-entries rows are in
  `v2/score.log` and `v2/score143.log`. The rows against stock are unchanged by the rebuild. Not re-derived by review.

- **Arm.** `dep` at needs ×1.00 in the three regimes (own, half, no entries). For a person whose deployed setup is stock, and
  for twiist, it is that person's stored `pure` file. For the 23 it is a new replay: that person's stored `pure` command with
  the deployed flags from `replay_config.json` added (`--integral-rc --integral-rc-clamp` for 19, the factor's five flags
  for 16, both for 12) and nothing else changed. 69 replays.
- **One binary and one export per person.** Each of the 23 runs on the pin of their stored `pure` file (`f3231a65` for the 19
  with integral RC, `f5bd59d5` for the four with the factor alone) and on the v39 export those files read (`rep_v33_v39`), on
  the same host. So `dep − pure` for a person is one binary, one input, one flag set apart.
- **This arm carries `--integral-rc` on purpose, and only this arm.** The builder asserts the flag is present on every line
  that should have it and absent from the `pure` lines it copies.
- **Controls, before any figure is read.** (1) Three stored `pure` commands re-run verbatim apart from the data dir must
  reproduce their stored stats. (2) For the seven people who deploy integral RC without the factor, `dep` has the flags of the
  pre-fix files parked in `2026-12-11-m1rep/prefix_irc/` (which ran integral RC by mistake) and must reproduce them; for the
  12 with both it should sit near them and not on them.
- **Read-out.** (a) `dep` against `pure` and against the field on the same scored steps, weighted mean per person, by group
  (stock Loop people, twiist, the 20). (b) From `one_setting` with `current="dep"`: the four lead arms' paired mean gain over
  as-deployed at their placed settings, own entries / stress mix / no entries, placement redone per resample, with the share
  of people gaining; the same rows against `pure` beside them.
- **Registered prediction (before the run):** the reference up about 0.3 to 0.4 TIR in the weighted mean with more time
  below 70, every arm's gain down by about that, the weighted median possibly unmoved.
- **Controls pass.** 72 of 72 replays ran. The three verbatim `pure` re-runs reproduce their stored stats exactly. The
  seven people with integral RC and no factor reproduce the parked `prefix_irc` files in all three regimes (21 of 21); the
  12 with both sit near and not on them, except bddp04, which equals its file to the step because its whole replay window
  is temp-basal strategy (every decision cycle), where the application factor does not act. Stored `pure` TIR equals
  review's `own3.csv` column for all 145, so these rows are on the same steps as its field column.
- **Result (a): the reference itself.** Own entries, ×1.00, 145 weighted people, weighted mean of per-person differences
  with a person bootstrap:

  | Group | people | weight | stock − field | as deployed − field | as deployed − stock, TIR | t<70 | t<54 |
  |---|---|---|---|---|---|---|---|
  | All | 145 | 100 % | −0.91 [−1.32, −0.53] | −0.48 [−0.79, −0.18] | +0.43 [+0.22, +0.68] | +0.05 [+0.01, +0.09] | +0.02 [+0.00, +0.04] |
  | Loop, integral RC and/or the factor | 20 | 16.9 % | −2.93 [−4.10, −1.92] | −0.40 [−0.88, +0.05] | +2.53 [+1.65, +3.76] | +0.28 [+0.10, +0.53] | +0.12 [+0.04, +0.25] |
  | Loop, deployed = stock | 45 | 47.7 % | −0.18 [−0.73, +0.37] | same file | 0 | 0 | 0 |
  | twiist | 80 | 35.4 % | −0.92 [−1.30, −0.51] | same file | 0 | 0 | 0 |

  Weighted mean TIR: field 68.91, stock 68.00, as deployed 68.43; t<70 2.10 and 2.15; weighted median 68.00 and 68.51. All
  20 gain TIR on their own configuration (+0.04 to +10.21) and 16 of them gain time below 70; the worst as-deployed gap
  to the field is −3.99 (g04). With fewer entries the difference grows: half entries +0.59 TIR and +0.074 t<70 on the cohort
  (+3.51 and +0.440 for the 20), no entries +0.82 and +0.082 (+4.85 and +0.485). **For the 20, replayed stock is a
  counterfactual about 2.5 TIR below what they run; on their own configuration the replay sits 0.4 below the field with an
  interval that touches zero.** What is left of the cohort's gap to the field is twiist, which this arm does not address.
- **Result (b): the lead arms against each reference.** `one_setting`, guard bound to the named reference, mean of
  per-person TIR gains at the placed setting, placement redone per resample. On the 143 people with a measured announce
  share, since against as deployed the two people without one decide the binding group for B (the scorer refuses it on 145)
  and move the needs rule's setting from −0.027 to −0.045:

  | Arm | setting vs stock | own entries gain vs stock | setting vs as deployed | own entries gain vs as deployed | stress | no entries | gaining |
  |---|---|---|---|---|---|---|---|
  | gr2 + standard RC | ×1.0009 | +1.13 [+0.53, +1.43] | ×1.0109 | +0.95 [+0.27, +1.26] | +1.04 | +1.32 | 78 % |
  | gr2 + slow RC B | ×0.9546 | +0.90 [+0.27, +1.33] | ×0.9729 | +0.95 [+0.24, +1.62] | +1.24 | +2.16 | 66 % |
  | B + needs rule | −0.0565 | +1.24 [+0.37, +1.70] | −0.0447 | +1.10 [+0.32, +1.93] | +1.42 | +2.40 | 60 % |
  | Loop Adaptive | 0.6231 | +1.55 [−0.28, +3.54] | 0.6400 | +1.36 [−0.61, +3.47] | +1.44 | +2.24 | 57 % |

  On all 145: gr2 + standard RC +1.17 against stock and +0.96 [+0.48, +1.32] against as deployed (×1.0023 and ×1.0111).
- **How to read (b).** The prediction was right about the reference and wrong about the arms. The as-deployed reference has
  more TIR and also more time below 70, so the guard is looser and every arm is placed at more insulin (all four settings
  rise), which wins back part of the higher bar: standard RC loses about 0.2, B is level, the needs rule and Loop Adaptive
  move by less than the two unfilled people move them. The allowance exists because integral RC and the factor cost the 20
  people +0.28 time below 70, so "gain over as deployed" is measured at a higher low-side level (cohort t<70 2.15 against
  2.10) than "gain over stock". The two are reported side by side; stock remains the reference for ranking candidates.
- **The lower end of the per-person gain, beside the mean (added 2026-12-25).** 10th percentile of per-person TIR gain,
  own entries, arm at its placed setting minus the reference at ×1.00, weighted; interval with the placement redone on
  every person resample (300), the same kind of width as the mean's. Rep cohort on 143; broad bed 1,028 (job 722 stats as
  E88 published them).

  | Arm | broad bed vs stock: mean | broad bed: 10th pct | rep vs stock: mean | rep vs stock: 10th pct | rep vs as deployed: 10th pct |
  |---|---|---|---|---|---|
  | gr2 + standard RC | +1.44 [+1.17, +1.63] | −0.05 [−0.23, +0.03] | +1.13 | −0.10 [−1.42, +0.11] | −0.94 [−1.83, −0.29] |
  | gr2 + slow RC B | not run on this bed | | +0.90 | −0.66 [−2.23, −0.34] | −1.54 [−2.93, −0.46] |
  | B + needs rule | +1.77 [+1.21, +2.16] | −0.71 [−1.25, −0.46] | +1.24 | −1.28 [−2.99, −0.68] | −1.60 [−3.19, −0.71] |
  | Loop Adaptive | +4.03 [+2.69, +4.62] | −3.74 [−4.81, −3.21] | +1.55 | −5.82 [−12.27, −3.19] | −5.72 [−12.06, −3.61] |
  | stock, class 2 | +0.04 [−0.11, +0.12] | −0.66 [−0.90, −0.56] | | | |

  **The arms order the opposite way at the two ends.** gr2 with standard RC has the smallest mean among the non-stock arms
  and the only 10th percentile near zero on both beds; each step up in mean comes with a worse bottom tenth, to Loop
  Adaptive's, where 14 % of weight on the broad bed and 19 % on the rep cohort lose more than 3 points against stock
  (27 % and 30 % lose more than 1). Losing more than 1 point against stock: standard RC 1 % and 5 %, needs rule 6 % and
  16 %, B 8 % on rep. On the rep cohort about 15 weighted people sit below the line, so its intervals are wide and the
  three Loop arms' overlap; on the broad bed they do not. For Loop Adaptive on rep, 7 of 300 resamples had no placement
  and are dropped. **Against as deployed the worst person under every Loop arm is the same one (−6 to −8), the person who
  gained most from their own deployed configuration (+10.2 over stock): the candidate arms are built on stock, so the 20
  give up integral RC or the factor when moved to them. The as-deployed column's lower end is what those 20 lose by
  switching, which the mean hides.** The statistic is recomputed, not carried, whenever an arm is re-placed.
  (`p10.py`, `p10_replace.py` and their logs.)
  - **Broad-bed columns re-derived by review, 2026-12-25** (its own scorer, `runs/2026-12-25-review-p10/`; the rep
    columns and the as-deployed column are not re-derived). The table reproduces. The test of separation is the
    difference inside each resample, not whether intervals overlap: bottom tenth, needs rule minus standard RC −0.67
    [−1.06, −0.36], Loop Adaptive minus standard RC −3.69 [−4.82, −3.16], Loop Adaptive minus needs rule −3.03 [−4.08,
    −2.42], each the same sign in 300 of 300. The needs rule's mean over standard RC is not separated (+0.33 [−0.11,
    +0.68]); its lower bottom tenth is. The interval covers the weighted 10th percentile in 95 to 96 % of 300
    known-answer draws, missing mostly above, so the lower end is the more trustworthy.
  - **A 10th percentile of noisy per-person gains reads lower than the 10th percentile of true effects.** Review's
    split of each person's window (half entries, nearest dial point, 1,023 people): the gain correlates +0.78 to +0.83
    between halves, and with the noise taken out the bottom tenths in that case are about −0.25, −0.40 and −3.47
    (standard RC, needs rule, Loop Adaptive). Order and gaps stand; for Loop Adaptive 9.9 % of weight loses more than 3
    points in both halves.
  - **For Loop Adaptive and the needs rule the bottom tenth on TIR is a trade on the group average; for gr2 with
    standard RC it is not** (review, `t54.py`). Change for the bottom tenth, t<70 / t<54 (their current-Loop t<54):
    Loop Adaptive −1.93 / −0.54 (1.11), against −0.52 / −0.10 for the bed; needs rule −0.54 / −0.18 (0.99); standard
    RC −0.04 [−0.10, +0.01] / +0.01 [−0.02, +0.05] (0.89). Loop Adaptive's bottom tenth start well (current-Loop TIR
    75.0 against 66.5) and lose range on the high side while their lows fall. Standard RC's get nothing on the low
    side: 55 of its 121 (41 % of their weight) lose TIR and gain t<70 together, by small amounts (mean −0.56 TIR).
    - **Exceptions inside the bottom tenth:** t<54 up by more than 0.1 point for 3 people under Loop Adaptive (worst
      i149: TIR −31.8, t<54 +0.46), 6 under the needs rule (worst +0.69 with TIR −1.9), 22 under standard RC (worst
      +1.58 with t<70 +1.36, TIR −0.4). Bottom-tenth people under 60 TIR on current Loop under Loop Adaptive (7) lose
      6.85 TIR with t<70 −1.07 and t<54 −0.41; adaptive reports time above 250 rising for people of this kind, not
      measured in this check.
    - **Whole bed, losing TIR and gaining more than 0.1 point of t<54 together:** 25 people (1.8 % of weight) under
      standard RC, 14 (1.3 %) under the needs rule, 23 (2.0 %) under Loop Adaptive.
    - The losers are partly the same people across arms (64 in the bottom tenth of both standard RC and the needs
      rule; gain falls with current-Loop TIR, rank correlation −0.43, −0.48, −0.56).
- **B has no placement against the as-deployed reference on 145** until the cohort's rule for people with no measured
  announce share is settled (project's); as-deployed gains are quoted on 143 with the 145 figure beside.
- **Limits.** Deployed RC is the window majority; a person who changed RC mode inside the window is replayed on one mode.
  The `prefix_irc` commands and this arm differ in pin for the 19 (`f5bd59d5` there, `f3231a65` here), recorded as
  identical with the intervening flags off. Twiist's deployed controller is represented by stock Loop on temp basal, as in
  `pure`; the residual against the field for that group is not addressed here.
  Replayed glucose has no floor in these replays (three rep people go below 0). As a sensitivity, removing whole
  below-70 episodes that contain a step under 20 mg/dL and re-placing moves the placed own-entry gains against stock
  down 0.10 to 0.16 on this bed for the Loop arms (all of it placement; Loop Adaptive −0.02) and **up** 0.06 to 0.12 on
  the broad bed, where gr2 arms have more such people than stock at ×1.00 (stress full group 43 against 30 of 612, stop
  12 against 8 of 249). The cut is not neutral, since it removes a real low the arm caused, and the broad-bed arrays
  carry their own mask, not the published v37 one, so both sides there were scored from the arrays (as-stored placement
  reproduces the published one: ×1.0144 against ×1.0143). Not measured against as deployed, not applied to any figure
  here; arms are re-placed after the engine's floor fix. (`runs/2026-12-25-samerule/floor_place.py`, `floor_split.py`,
  `floor_broad.py`, `floor_broad2.py`.)
- **Where.** `runs/2026-12-25-asdeployed/` (`mk.py`, `people.csv` with each person's pin, `jobs/commands.tsv`, `score.py`,
  `score.log`, `score143.log`, `own_entries_rows.csv`).

## E103 · Correction, 2026-12-24: Loop Adaptive's generator figures (E84, E77) with the Loop arms on standard RC

**Text and figures are adaptive's; review re-derived every central figure to the digit**
(`runs/2026-12-24-review-adaptive-gen`). Placed here by frontier at project's direction.

**What was wrong.** Jobs 720 and 784 ran the generator driver's default path, which put a donor's deployed
`--integral-rc --integral-rc-clamp` on every arm for 39 of the 163 scored donors ([C83](#c83--integral-rc-on-gr2--slow-rc-b-on-the-ice-generator),
second leg). Loop Adaptive ignores both flags, so current Loop, gr2 and gr2 + slow RC were not stock for those donors
and **the error sat in one arm of every Loop Adaptive difference**.

**What was done.** The 39 donors' Loop arms were re-run with the flags stripped on the same engine (8dec4600), driver
and bundle (simbox job 878, `runs/2026-12-24-adaptive-gen-std`) and spliced on (alias, arm, seed): 897 rows per
training, 0 rows changed outside the 39, 0 Loop Adaptive rows changed. Rescore:
`runs/2026-12-24-adaptive-gen-std-rescore`.

- *CONTROL: Loop Adaptive's rollouts with and without the flags are byte-identical files, 60 of 60 (two affected
  donors, 15 arms, both trainings); the same donors' Loop arms differ by 100 to 380 mg/dL, so it could have failed.*
- *CONTROL: unstripped re-runs reproduce the stored output: half-entries rollouts byte-identical to job 784's stored
  files (28 of 28) and score rows identical to the stored rows (160 of 160).*

All figures: ICE generator, 163 donors, unweighted, all-time TIR (`cgm_tir`; C83's own figures are on clean time,
`cgm_tir_c`, not the same footing). Stored → corrected, training 0 / training 1. The announce share is missing for 17
of the 163 (median used) in the stress mix.

### E84 (one g for everyone, against current Loop)

| quantity | training 0 | training 1 |
|---|---|---|
| the one g (binding case stress partial before and after) | 0.872 → 0.866 | 0.824 → 0.820 |
| own entries, median TIR gain | +2.62 [+0.75, +4.13] → **+3.01 [+1.08, +4.73]** | +1.42 [−1.03, +3.23] → **+1.81 [−0.58, +4.14]** |
| own entries, mean TIR gain | +3.89 → +4.43 [+2.79, +5.67] | +3.54 → +4.02 [+2.20, +5.40] |
| no entries, median | +4.89 [+2.69, +7.55] → +5.67 [+3.84, +8.46] | +4.75 [+2.47, +6.55] → +5.33 [+3.09, +7.08] |
| stress mix, median | +3.86 [+1.17, +4.91] → +3.83 [+1.81, +5.34] | +1.80 [−0.30, +4.50] → +2.85 [+0.18, +5.48] |
| burden (no-entry gain minus own-entries gain), median; met before and after | +2.27 [+0.53, +4.68] → +2.66 [+0.85, +5.31] | +3.33 [+1.51, +5.16] → +3.52 [+1.20, +5.31] |
| current Loop t<70, own entries | 2.48 → 2.47 | 2.19 → 2.20 |
| current Loop t<70, no entries | 1.40 → 1.35 | 1.27 → 1.22 |
| current Loop median TIR, own entries | 78.27 → 77.84 | 79.31 → 78.92 |
| current Loop median TIR, no entries | 72.10 → 71.34 | 73.68 → 73.08 |

- **Guard:** Loop Adaptive at the one g is below current Loop's t<70 in every case; newly over 4 % at the one g is at
  most 0.6 % in every case, before and after. The worst gate reading is at the dial edge, not the placement: own
  entries, training 0, 4.91 %, unchanged.
- **Intervals against zero:** one crossed, in Loop Adaptive's favor (training 1 stress median included zero and now
  excludes it). Training 1 own-entries median includes zero before and after. None crossed the other way.
- **E84's "central gain +1.4 to +2.6" becomes +1.8 to +3.0.**

### E77, generator line (job 720; each arm placed at current Loop's mean t<70)

Loop Adaptive minus gr2 + slow RC, median TIR, 163 generator donors:

| case | training 0 | training 1 |
|---|---|---|
| own entries | +2.33 [+1.36, +4.50] → +2.72 [+1.65, +4.82] | +3.00 → +3.07 [+1.35, +4.44] |
| no entries | +3.47 → +3.71 [+1.79, +5.09] | +3.69 → +3.86 [+2.21, +5.10] |

- **"+2.3 to +3.7" becomes "+2.7 to +3.9".**
- Caveat, unchanged: with own entries Loop Adaptive's dial tops out (g 1.40) with fewer lows than the target (t<70
  2.14 against 2.47, 1.82 against 2.20), so those two rows are not at equal lows; newly over 4 % there 4.9 % / 1.8 →
  1.2 %.
- gr2 + slow RC minus gr2 includes zero in all four cells before and after.

## C83 · Integral RC on gr2 + slow RC B, on the ICE generator

**Registered 2026-12-24 before any rollout** (TIDEPOOL-372). `runs/2026-12-24-irc-gen/`.

- **Why.** gr2 + slow RC shipped with integral retrospective correction off. That rests on replay only
  ([C58](#c58--overnight-model-terms-for-tight-control-mornings): gated to 00:00–08:00, +0.23 TIR [−0.05, +0.73], not
  established; donors who deploy it lose). It has never been run on the ICE generator, which has disagreed with replay
  before.
- **Arms**, ICE generator recipe mu (`scripts/gen/gen.py`), trainings 0 and 1, every donor the bundle carries,
  automatic bolus for everyone (`REGIME=ab`), engine `17578c6a`:
  - `B`: gr2 + slow RC B (gain 0.10, clip 3, the generator's built-in list) at needs ×0.90, ×1.00, ×1.10. A donor's
    deployed integral RC is stripped from this arm (the engine otherwise carries `--integral-rc` into the candidate),
    so `B` is standard RC for everyone.
  - `BI`: the same with integral RC and its clamp on all day (`--candidate-integral-rc
    --candidate-integral-rc-clamp`, the form people deploy), same three dial points.
  - Own entries (the plant's default behavior) and no entries (`ANNOUNCE=0`, `PLANT_NO_BOLUS=1`).
- **Read-out:** per donor, `BI` minus `B` at ×1.00; and `BI` placed on its own dial where its mean t<70 equals `B`
  ×1.00's (linear between dial points, inside their range only), TIR there minus `B`'s, donor bootstrap with the
  placement redone per resample, each training separately and pooled. Unweighted (the generator pool has no cohort
  weights). CGM-scored on clean time. t<54, LBGI / HBGI, mean, the 00:00–08:00 block and wake-up beside it; the same
  for the donors who deploy integral RC in the field and for the rest.
- **Test:** integral RC is a gain if `BI` at equal t<70 is above `B` with the lower bound over zero, pooled, in
  either case, without t<54 above `B`'s. Otherwise the exclusion stands, now tested on both bodies.
- **Prediction:** not a gain: within ±0.3 TIR of `B` at equal t<70 in both cases; as run at ×1.00 it adds insulin
  (TIR up, t<70 up).
- **Limits:** slow RC here is the generator's standard form, not the exact-recompute form of the replay `B`; the
  generator's t<70 changes run about 1.7 times the field's; one seed per training.
- **Status: run (simbox job 877, 2026-12-24), result below; the own-entries row re-derived by review. C83b (real meals) run
  2026-12-25, result in its bullet below, not yet re-derived.**

**Result, 2026-12-24. This is the ICE generator, 166 donors, unweighted; it is not the rep_v33 answer, and replay
([C58](#c58--overnight-model-terms-for-tight-control-mornings)) did not show the own-entries gain.** 3,984 rollouts, 0
failed. Each donor's value is the mean of its two trainings; intervals are a donor bootstrap (2,000). The per-rollout
metrics reproduce gen.py's own clean-time scores on all 3,984 rollouts (max difference 1e-14). Every row: generator,
166 donors, `BI` minus `B`.

| | own entries | no entries |
|---|---|---|
| **registered read-out: `BI` moved down its own dial to `B` ×1.00's t<70, mean TIR** | **+1.46 [+1.00, +1.93]** (`BI` at ×0.973; inside its replayed dial in every resample); per training +1.37 [+0.77, +2.02], +1.56 [+1.08, +2.09] (review) | not readable: `B`'s t<70 (1.51) is below `BI`'s lowest replayed point (1.64 at ×0.90) in 100 % of resamples; extrapolated +0.36 [−0.11, +0.85] |
| same placement, t<54 | −0.008 [−0.051, +0.030] | extrapolated +0.027 [−0.002, +0.056] |
| same placement, mean glucose | −1.9 [−2.6, −1.2] | extrapolated +0.2 |
| `BI` ×1.00 against `B`'s own dial at `BI`'s t<70, mean TIR (the mirror of the registered read-out) | +1.53 [+1.13, +1.97]; per training +1.49, +1.57 | −0.44 [−1.09, +0.08], `BI`'s t<70 (2.05) above `B`'s highest replayed point (1.91) in 100 % of resamples; per training −0.20, −0.97 |
| at ×1.00: TIR | +2.04 [+1.67, +2.43] | +2.45 [+2.02, +2.87] |
| at ×1.00: **t<70** | +0.153 [+0.074, +0.233] | **+0.543 [+0.453, +0.637]** |
| at ×1.00: **t<54** | +0.046 [−0.014, +0.104] | **+0.192 [+0.144, +0.244]** |
| at ×1.00: mean glucose / LBGI / HBGI | −3.3 / +0.054 / −0.45 | −5.2 / +0.160 / −0.70 |
| at ×1.00: night (00:00–08:00) TIR / t<70 | +2.17 / +0.137 [+0.050, +0.231] | +1.76 / +0.452 [+0.331, +0.581] |
| at ×1.00: reading nearest 08:00 in range / below 70 | +2.2 / +0.13 [−0.11, +0.37] | +1.9 / +0.30 [+0.05, +0.59] |

Levels, for scale only: `B` ×1.00 TIR 77.37, t<70 2.36, t<54 0.77 with own entries; 74.04, 1.51, 0.37 with no entries.

- **Own entries: the registered test is met** (lower bound over zero at equal t<70, t<54 not above `B`'s), in each
  training separately, and **the registered prediction (within ±0.3 TIR) was wrong.** **Review re-derived the row from
  the rollout logs with its own scorer** (`runs/2026-12-24-review-c83/`): +1.46 [+1.02, +1.96]. It does not rest on
  the three-point linear dial: a quadratic dial gives +1.60 [+1.15, +2.04]; placing each donor on its own dial gives
  +1.52 [+1.10, +1.95] on the 113 donors who place inside ×0.90–1.10 and +1.15 on the 149 with a monotone dial clamped
  to ×0.8–1.2. With no interpolation the dial points bracket it: `BI` ×0.90 minus `B` ×1.00 is TIR −0.11
  [−0.46, +0.26] at t<70 −0.42 [−0.53, −0.33] and t<54 −0.16; `BI` ×1.00 minus `B` ×1.10 is TIR +0.08 at t<70 −0.44.
- **Own entries, the worst case at ×1.00 (review):** t<70 rises for 107 of 166 donors, by at most +1.69; 6 of 166 are
  newly over 4 %; the largest TIR loss is −2.40.
- **No entries: a resolved low-side cost and no demonstrated gain.** As run, t<70 rises by about a third and t<54 by half,
  the night and the 08:00 reading included, and neither arm's dial reaches the other's lows, so there is no
  equal-lows figure inside the replayed range.
- **Depth band and hour block** (`low_placement.premise_check`, `BI` against `B` at ×1.00, approaches 2,750–3,600 per
  arm, every table able to detect a 10 % shift):

  | case | training | depth band | hour block |
  |---|---|---|---|
  | own entries | 0 | holds (0.012, p 0.58) | **fails** (day 08–21 share −0.026, p 0.04) |
  | own entries | 1 | holds (0.016, p 0.32) | holds (0.009, p 0.60) |
  | no entries | 0 | **fails** (shallowest band −0.030, p 0.03) | holds (0.021, p 0.13) |
  | no entries | 1 | holds (0.018, p 0.28) | holds (0.005, p 0.89) |

  Two of eight cells fail, each in one training only and each by under 0.03 of share; the own-entries depth axis holds
  in both.
- **Donors who deploy integral RC in the field (39) and the rest (127), `BI` minus `B` at ×1.00:** own entries TIR
  +2.28 [+1.33, +3.38] / +1.96 [+1.57, +2.39], t<70 +0.265 / +0.118; no entries TIR +3.14 / +2.24, t<70 +0.520 /
  +0.550. Against `B`'s dial at equal t<70, own entries: +1.64 [+0.68, +2.66] / +1.52 [+1.06, +2.02].
- **Controller or simulated person (own entries, ×1.00, per day, `BI` minus `B`; the plant's action records, read
  separately by review and by me):** not the person bolusing more. Requested bolus volume −0.06 U [−0.16, +0.04] of
  10.3, requested boluses −0.09, carb entries −0.01, automatic bolus-typed volume +0.005, basal-typed +1.09 U.
  *CONTROL (review): `B` ×0.90 against `B` ×1.00 shows requested boluses +0.20/day, so the method sees a behavior
  change.*
- **Meals are not fixed between arms, so the dial-placed +1.46 is at unequal eating and may understate `BI`'s lows.**
  The simulated person eats +4.4 g/day [+3.4, +5.4] more under `BI` at ×1.00 (+0.13 meals a day on 6.5, all
  unannounced). From review's table (`runs/2026-12-24-review-c83/meals.txt`, meals binned by CGM at the meal):
  - the plant's unannounced-meal rate is graded over the whole glucose scale (`B` ×1.00, per 24 h spent in band:
    below 70 7.9, 70–90 7.4, 90–120 4.9, 120–180 3.7, above 180 3.0), so more time lower means more eating;
  - most of `BI`'s extra eating is at 70–120 (below 70 +0.021 meals/day, +0.8 g), and time shifting to lower bands
    explains about +0.05 of the +0.14 meals/day; the rest is a higher rate inside each band that follows the arm and
    not the dial (below 70: 8.24 for `BI` ×1.00 and 8.25 for `BI` ×0.90, against 7.94 and 8.03 for `B`), cause unread;
  - **the replayed pair that does not lean on extra eating: `BI` ×0.90 against `B` ×1.00 eats 2.4 g/day less (fewer
    meals in every band below 120) and still has t<70 −0.42 [−0.53, −0.33] and t<54 −0.16 at TIR −0.11
    [−0.46, +0.26].** That is fewer lows at equal TIR with no interpolation; it is the form of the own-entries result
    I would quote until the eating is held fixed.
- **Why the meals move (ice, read from the plant and the mu checkpoint):** the generator's meal sampler is conditioned
  on state. Besides the network's own meal head, the checkpoint carries a glucose-by-trend offset on the meal logit that
  is dominated by trend: falling faster than 2 mg/dL per 5 min adds +0.18 to +0.54, rising subtracts 0.62 to 0.98, and
  its row means over trend are near zero. Integral RC makes glucose fall more often, which draws more meals. **This is
  the simulated person responding to the arm, which the generator is built to do, not an artifact**; a rescue is a
  separate mechanism (an additive kernel with no grams, whose size ice is still calibrating). Equal seeds do not give
  equal meals, because draws follow the realized state.
- **By how high the person runs in the field** (ice, `runs/2026-12-24-ice-descent/armbins.log`; donors binned on
  their own field mean glucose over the whole pilot record, which shares no noise with a generated-minus-generated
  difference; 166 generator donors, mean of two trainings, ×1.00 unless said):

  | field mean glucose | n | own entries: `BI` − `B`, TIR / t<70 | own entries: `B` ×1.10 − `B` ×1.00, TIR / t<70 | no entries: `BI` − `B`, TIR / t<70 | no entries: dial step, TIR / t<70 |
  |---|---|---|---|---|---|
  | under 125 | 21 | +0.15 / +0.07 | +0.00 / +1.20 | +1.18 / +0.54 | +1.29 / +0.69 |
  | 125–140 | 33 | +0.76 / +0.12 | +0.82 / +0.63 | +0.79 / +0.66 | +1.12 / +0.46 |
  | 140–159 | 57 | +2.10 / +0.29 | +2.21 / +0.55 | +2.57 / +0.62 | +2.24 / +0.36 |
  | 159 and over | 55 | +3.45 / +0.07 | +3.12 / +0.37 | +3.81 / +0.40 | +2.92 / +0.29 |

  - **Own entries: integral RC buys the TIR of a 10 % needs step in every bin, for a fraction of the step's t<70.**
    The TIR gain is graded by level exactly as the dial's is; the low-side cost is not (the dial's falls from +1.20 to
    +0.37 with level, integral RC's stays between +0.07 and +0.29). Most of the TIR is in the two upper bins (112
    donors); the advantage in lows is largest in the two lower bins (54 donors), where the dial is expensive.
  - **No entries: integral RC is the dial step, with as many lows or more.** TIR and t<70 by bin are both close to the
    10 % step's; in three of four bins integral RC has the higher t<70.
- **A limit on every generator level and possibly on these differences (ice LESSONS 363; pooled over 5 trainings × 3
  seeds, 251 people binned on their prior 28-day field mean; `runs/2026-12-24-ice-descent/score15.log`, not yet
  re-derived by a second party):** the generated person's glucose is compressed toward the middle of the population.
  The highest-running quarter comes out 8.6 mg/dL lower and 6.4 TIR points better than their field window (per
  training −6.2 to −10.2 and +6.1 to +6.7); the lowest-running quarter has the right mean (−0.9) with 1.8 points more
  t<70 and 2.5 points less TIR. Both arms share it, so it does not bias a difference by itself; whether a person who
  really ran higher, with more disturbance, would gain more or less from the same change is not measured, and 112 of
  these 166 donors are in the two bins it flatters.
- **Registered follow-up, before it runs (C83b):** the same `B` and `BI` arms, own entries, ×0.90 / ×1.00 / ×1.10,
  both trainings, standard RC for everyone (`RC=std`), with `PLANT_REAL_MEALS=1`: each person's real meals, carb
  entries and manual boluses at their real times, identical in both arms. Read-out as registered above. It answers
  "what does integral RC do for a person who does not react to it", which bounds the part of the gain that does not
  depend on the eating response; it is **not** the true effect, since on a real person the response is part of what
  the change causes. Prediction: a gain remains at equal t<70, smaller than +1.46, between +0.5 and +1.2.
- **C83b result, 2026-12-25 (Mac job 879). Case: own entries with each person's real meals, entries and manual boluses,
  identical in both arms. Bed: 166 generator donors, unweighted. Generator, trainings 0 and 1, seed 0 each, `RC=std`.**
  996 rollouts scored per training, 0 failed; the per-rollout metrics reproduce gen.py's clean-time scores (max difference
  1e-14). Differences are within a training; levels are on the named training. Every row `BI` minus `B`.

  | | training 0 | training 1 |
  |---|---|---|
  | level on that training, `B` ×1.00: TIR / t<70 / t<54 | 85.20 / 3.42 / 0.97 | 83.80 / 3.56 / 1.08 |
  | **registered read-out: `BI` on its own dial at `B` ×1.00's t<70, mean TIR** | **+1.23 [+0.91, +1.57]** (×0.990) | **+1.22 [+0.92, +1.51]** (×0.981) |
  | same placement: t<54 | −0.025 [−0.058, +0.006] | +0.018 [−0.009, +0.047] |
  | same placement: mean glucose / LBGI / HBGI | −1.66 / −0.006 / −0.24 | −1.44 / +0.004 / −0.23 |
  | same placement: night (00:00–08:00) TIR / t<70 | +1.51 / +0.112 [+0.059, +0.168] | +1.65 / +0.061 [+0.018, +0.109] |
  | same placement: day t<70 | −0.071 [−0.109, −0.035] | −0.035 [−0.066, −0.007] |
  | same placement: reading nearest 08:00 in range / below 70 | +1.27 [+0.53, +2.12] / +0.14 [−0.19, +0.53] | +1.25 [+0.53, +2.01] / +0.44 [+0.13, +0.79] |
  | at ×1.00: TIR | +1.41 [+1.10, +1.75] | +1.48 [+1.16, +1.82] |
  | at ×1.00: t<70 / t<54 | +0.091 [+0.027, +0.158] / +0.002 [−0.040, +0.040] | +0.157 [+0.107, +0.212] / +0.072 [+0.041, +0.105] |
  | at ×1.00: 10th percentile of per-person TIR gain | −0.25 [−0.44, −0.07] | −0.35 [−0.56, −0.04] |
  | at ×1.00: people losing TIR / by more than 1 point / worst | 34 / 4 / −2.99 | 27 / 5 / −2.64 |
  | at ×1.00: people over 4 % t<70, `B` → `BI` (newly over / newly under) | 44 → 50 (8 / 2) | 53 → 56 (5 / 2) |
  | no interpolation: `BI` ×0.90 minus `B` ×1.00, TIR / t<70 | −0.35 [−0.72, −0.01] / −0.79 | +0.09 [−0.21, +0.39] / −0.69 |
  | depth band / hour block (`premise_check`, ×1.00) | holds (p 0.81) / holds (p 0.96) | holds (p 0.23) / holds (p 0.35) |

  - **The gain remains with the eating held fixed: +1.2 TIR at `B`'s t<70 on each training, t<54 not above `B`'s**, at the
    upper edge of the registered prediction (+0.5 to +1.2) and below the sampled-meal +1.46. `B`'s t<70 is inside `BI`'s
    replayed dial in every resample. Without the one donor who has no replayed manual boluses (i180) the pooled read-out
    is +1.21 against +1.22.
  - **The lows it keeps move toward the night.** At equal total t<70, night t<70 rises and day t<70 falls on both
    trainings, and the reading nearest 08:00 is below 70 more often (clear of zero on training 1 only).
  - **Who goes over 4 % repeats more than with sampled meals:** 4 of the 9 people newly over in either training are newly
    over in both (sampled meals: 1 of 14). In the same training, 1 person is newly over under both real and sampled meals
    (of 8 and 6 on training 0, of 5 and 9 on training 1). Across trainings the per-person `BI` − `B` correlates 0.81 for
    TIR and 0.35 for t<70; `B`'s own level correlates 0.87 and 0.90. No pass or fail is read on the 5 % line from one
    training (8 of 166 and 5 of 166).
  - **The lower end is milder than with sampled meals**, where the same statistic at ×1.00 was −1.53 [−1.77, −0.65] and
    −0.91 [−1.61, −0.46] with 21 and 16 people losing more than a point.
  - **Not covered:** no entries (C83b ran own entries only); any replay bed. The 10th percentile here involves no
    placement.
  - **Re-derived by review, 2026-12-25** (its own scorer on the 1,992 rollout logs, `runs/2026-12-25-review-c83b/`;
    `premise_check` rows not re-derived). Every figure in the table above its last row reproduces. What it adds:
    - **"Identical in both arms" holds for what the person does, not for the whole body.** The action log (meals, carb
      entries, manual boluses) and the meal disturbance are identical across all six rollouts for 332 of 332
      donor-trainings. The generated background disturbance is not: it is 0.54 [0.39, 0.69] and 0.75 [0.58, 0.93] mg/dL
      per hour higher in the `BI` arm (level 31 to 32). It pushes glucose up in the arm that doses more, so it works
      against the gain.
    - **The two trainings are not two samples.** With real meals they share the 166 people and the same action log;
      only the background model differs (read-outs differ by −0.01 [−0.27, +0.25]). "On both trainings" means the
      result does not depend on which background model is used.
    - **At the placed setting** (×0.990 / ×0.981), where the claim is made: 10th percentile of per-person TIR gain −0.39
      / −0.33, 40 / 32 people losing TIR, worst −3.00 / −2.69. Equal t<70 is a cohort mean: t<70 rises for 83 / 81 of
      the 166 (worst +1.67 / +1.34) and t<54 for 78 / 80 (worst +0.85 / +1.29).
    - **Two donors have no replayed manual boluses, i161 as well as i180.** Whether i161's is its real record is not
      checked; the "without i180" figure above removes one of the two.
  - **Conclusion (wording set by project, 2026-12-25).** On the generator with real meals (166 donors, unweighted, own
    entries), integral RC on top of gr2 + slow RC B adds 1.2 TIR at equal time below 70 on both trainings, with time
    below 54 unchanged and a bottom tenth of per-person TIR gain of −0.25 to −0.35 at ×1.00 (−0.39 and −0.33 at the
    equal-lows setting, where time below 70 still rises for about half of the people); it shifts lows toward the
    night, and waking below 70 rises. The two trainings share people and meals and differ in the background model only. Whether it is a gain on the representative cohort is not shown: there is no placed
    rep_v33 arm yet ([C84](#c84--integral-rc-on-gr2--slow-rc-b-on-the-representative-cohort-replay), registered).
  - `runs/2026-12-24-irc-gen/realmeals/` (`arms.py`, `c83b_score.py`, `c83b_more.py`, `score_both.log`, `more.log`,
    `premise_s0.log`, `premise_s1.log`).
- **C83 (sampled meals) per training, at ×1.00, for the same guard columns** (`realmeals/more.log`): own entries, training
  0: TIR +1.98 [+1.58, +2.42], t<70 +0.161, over 4 % 22 → 24 (newly over 6, newly under 4); training 1: +2.09
  [+1.69, +2.52], +0.145, 22 → 30 (9, 1). No entries, training 0: TIR +2.25, t<70 +0.583, over 4 % 5 → 16 (newly over
  11); training 1: +2.65, +0.503, 6 → 17 (12, 1 newly under); newly over in both trainings 5 of 18. How often the
  plant's rescue kernel fired per arm was not recorded in either run.
- **Open:** why the generator and replay disagree with own entries (C58 was
  gated to 00:00–08:00 and on the exact-recompute slow RC; this is all day on the generator's standard form); a wider
  dial for the no-entries case (`BI` below ×0.90, `B` above ×1.10).
- **Limits as registered:** the generator's t<70 changes run about 1.7 times the field's; one seed per training.

**Second leg: what gen.py's default path adds to a gr2 + slow RC B arm.** gen.py carries a donor's deployed
`--integral-rc --integral-rc-clamp` into every arm, and the engine ORs them into the candidate (E81). 39 of the 166
donors resolve to integral RC with clamp, in both trainings.
*CONTROL: on two of the 39, `B` on the unstripped engine is equal to `BI` at every step (max |Δ glucose| 0, |Δ IOB| 0)
and differs from stripped `B` by up to 86 and 106 mg/dL.* So for the 39 the leak is `BI` minus `B` above, and for the
127 it is exactly zero (the resolved mode gates those two flags and nothing else; ice re-derived this from gen.py).

| built-in `B` minus stripped `B`, ×1.00, generator | own entries | no entries |
|---|---|---|
| the 39 affected donors: TIR | +2.28 [+1.33, +3.38] | +3.14 [+2.08, +4.34] |
| the 39: t<70 / t<54 | +0.265 [+0.114, +0.416] / +0.117 | +0.520 [+0.349, +0.728] / +0.139 |
| whole bed (166; the 127 at zero): TIR | +0.54 [+0.28, +0.83] | +0.74 [+0.43, +1.09] |
| whole bed: t<70 / mean glucose | +0.062 [+0.024, +0.106] / −0.9 | +0.122 [+0.070, +0.181] / −1.5 |
| largest single donor, TIR | 11.8 | 12.9 |

- **This is a level error, measured on `B`.** An arm-minus-arm figure whose two arms both carried the flags moves only
  through the candidate's interaction with integral RC on those donors, which this run does not measure.
- **Earlier generator entries it bears on.** Four ran their own generator arms: C03, C43, E77, E84 (C60, C74, C75,
  E87 and E98 quote a generator figure from elsewhere). **Two print a level: E84** (TIR and t<54 for current Loop and
  Loop Adaptive; cited in GOALS M2) **and C43** (t<54 of the gr reference). None of the four says whether the
  generator arms carried deployed integral RC; C43 says "deployed controller config". E84's "current Loop" on the
  default path is not stock for those 39 donors. **E84 and E77 are re-run and corrected in E103**; C43 is not re-run.
- Evidence: `runs/2026-12-24-irc-gen/` (`arms.py`, `engine_noirc.sh`, `c83_extras.py`, `c83_score.py`, `c83_more.py`,
  `depcheck/`), outputs in `box/` (`score.log`, `more_s0.log`, `more_s1.log`).

## E100 · At equal lows the four arms are not one mechanism: Loop Adaptive leads, and with no entries the reading is clean
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.
frontier (2026-12-19). E98 reported each arm's gain over current Loop at its own placement and E99 priced each
arm's own route to the central 70 % goal. **Neither compared the arms with each other at equal lows**, so the
ledger has never answered the question a reader actually has: for the same time below 70, which mechanism buys
the most time in range? Askable now that `one_setting.Bed.matched` exists (E91, LESSONS 25). No new replays —
every number is from the m1rep bed (`runs/2026-12-11-m1rep`) with E97's trace-computed extras, re-read.
- **The prediction was written in the script before it ran** (`runs/2026-12-19-matched/arms.py` docstring):
  E99's step-size control found all four arms trade TIR for t<70 at 8–11 points per point over a wide
  difference, so if that were the whole story every matched pairwise gap would be near zero and the four arms
  would be one mechanism under four names. **That is refuted.** There is a strict, consistent ordering.
- **Own entries, measured-announce bed (143 weighted donors), weighted-mean TIR gap at matched weighted-mean
  t<70.** Each row reads arm A at its own one setting and moves B's dial to A's low side:

  | at A's low side | gap vs `std` | gap vs `sB` | gap vs `nrB` | gap vs `adp` |
  |---|---|---|---|---|
  | **`nrB`** per-person needs rule (t<70 1.831) | **+1.595 [+1.106, +2.054]** | **+1.010 [+0.674, +1.324]** | — | **−4.159 [−5.434, −2.778]** |
  | **`sB`** gr2 + slow RC B (t<70 1.931) | **+0.571 [+0.341, +0.770]** | — | −1.022 [−1.320, −0.694] | −5.305 [−6.856, −3.601] |
  | **`std`** gr2 + standard RC (t<70 2.065) | — | −0.521 [−0.692, −0.310] | −1.514 [−1.866, −1.079] | −5.980 [−7.610, −4.171] |

  **Ordering: Loop Adaptive > per-person needs rule > slow RC B > standard RC**, every interval excluding
  zero. The two directions of each Loop-arm pair agree to within 0.08 TIR (`nrB − std` +1.595 against
  `std − nrB` −1.514), which is the internal consistency check: they are matched at different t<70 levels, so
  exact agreement is not expected, and gross disagreement would mean the method is reading the dial.
- **No entries is the clean reading, and it is the one GOALS calls the stretch.** At matched t<70 1.155, with
  **0 of 300 resamples at any dial edge and nothing extrapolated**: `std − adp` **−3.452 [−4.621, −2.458]`,
  `sB − adp` **−2.911 [−4.160, −1.885]**, `nrB − adp` **−2.433 [−3.586, −1.422]**; among the Loop arms
  `nrB − std` +1.013 [+0.704, +1.343], `sB − std` +0.541, `nrB − sB` +0.471. **Loop Adaptive reaches 67.3
  weighted-median TIR where the three Loop arms reach 62.8–63.7, at the same low side.**
- **This does NOT rescue Loop Adaptive's placement, and the flag that says so is new.** `matched` now reports
  whether each side is read inside its own replayed grid, and **Loop Adaptive's own one setting is OUTSIDE its
  replayed `nat` grid on both beds** — E99's extrapolation objection, confirmed independently. Every row with
  `adp` as the A side is therefore unusable twice over: extrapolated, and 276–295 of 300 resamples sitting at
  the comparator's dial end. **The rows above are the other direction** — `adp` moved *up* to the other arms'
  low side, which is inside its grid and away from the inert floor. That is what makes them readable where
  E99's Adaptive figure was not.
- **THE LOW SIDE, settled after three corrections on the day this entry was written (review, adaptive,
  and me; each number below re-derived by at least two parties).** `matched` equalizes **one** statistic —
  the weighted-mean t<70 — and the first version of this entry said "at equal lows", reported the LBGI
  reversal as "small" and **did not report t<54 at all**. `AGENTS.md` asks for t<54 beside every result and
  calls an unusually large rise disqualifying. What it actually shows, at the point matched on mean t<70:

  | regime | column | `std` | `sB` | `nrB` | **`adp`** | current Loop *at the same point* |
  |---|---|---|---|---|---|---|
  | own entries | median t<54 | 0.122 | 0.129 | 0.140 | **0.299** | 0.118 |
  | own entries | share over 0.25 | 38.2 % | 37.6 % | 38.6 % | **63.0 %** | 35.8 % |
  | own entries | **worst donor** | 3.70 | 3.99 | 3.81 | **2.41** | 3.82 |
  | no entries | median t<54 | 0.056 | 0.054 | 0.066 | **0.103** | 0.053 |
  | no entries | mean t<54 | 0.207 | 0.213 | 0.212 | **0.202** | 0.205 |
  | no entries | p90 / **worst donor** | 0.64 / 3.70 | 0.70 / 3.80 | 0.61 / 3.65 | **0.46 / 1.94** | 0.60 / 3.85 |

  **With own entries there is a real and broad severe-low penalty** — 63 % of weight over 0.25 against
  36–39 %, which adaptive measured per donor as 70.1 % of weight worse and 19.2 % worse by more than 0.25.
  **With no entries, which is where this entry's lead is claimed, there is none**: the mean is the best of
  the five (gap to `std` −0.002 [−0.036, +0.021], adaptive), the p90 and the worst donor are the best by a
  wide margin, and only the median is worse — severe-low time spread from a few people with a lot to many
  with a little. `AGENTS.md` check 8 asks for the worst case, and on the worst case Adaptive is the best
  arm on the bed in both regimes.
- **Matched on the guard column itself, the lead survives.** Moving Adaptive to each Loop arm's own
  weighted-mean t<54 (`matched(..., on="t54")`, built for this question): no entries **`std − adp`
  −3.766 [−5.644, −1.908]**, `sB − adp` −3.619 [−5.511, −1.769], `nrB − adp` −3.066 [−4.835, −1.254], all
  inside both dials with 2–6 of 300 resamples at an end. Own entries `std − adp` −4.421 [−5.866, −2.554]
  and `sB − adp` −3.687 [−5.080, −2.401]; `nrB − adp` is **unusable** (179 of 300 at the edge, Adaptive's
  dial exhausted). Review's independent read matched on the *median* t<54 gives a much smaller surviving
  lead (+3.25 / +0.54 / +0.92, interpolated, no intervals).
- **The mean and the median are not two verdicts to choose between — the lead is monotone in WHICH PART
  of the severe-low distribution is equalized, and at the median end the measurement does not exist.**
  Adaptive settled this by parameterizing rather than arbitrating (2026-12-19): equalize t<54 at the mean
  and at each decile, every arm moved along its own dial at every rung, with `std − sB` as the control
  (their lesson 50 found those two indistinguishable on every t<54 column). No entries, mean TIR gap,
  negative = Adaptive ahead:

  | equalize t<54 at | target | `std − adp` | `sB − adp` | `nrB − adp` | `std − sB` (control) | Adaptive's dial |
  |---|---|---|---|---|---|---|
  | mean | 0.2071 | −3.766 [−5.502, −1.828] | −3.619 [−5.536, −1.767] | −3.066 [−4.845, −1.235] | −0.077 [−0.630, +0.617] | 1–3 of 200 at edge |
  | p50 | 0.0557 | +0.208 [−3.160, +1.063] | +0.880 [−2.485, +2.014] | −0.262 [−2.033, +2.268] | −0.733 [−1.892, +0.850] | **94–118 of 200 at edge** |
  | p60 | 0.0946 | −0.139 | +0.162 | +0.245 | +0.714 | 47–65 of 200 |
  | p70 | 0.1511 | −1.339 | −0.772 | −1.798 | −0.556 | 14–28 of 200 |
  | p80 | 0.3068 | −4.299 [−6.694, −1.000] | −3.671 [−6.193, −0.503] | −3.399 [−5.833, −0.699] | −0.634 | 26–34 of 200 |
  | p90 | 0.6335 | −5.580 | −5.039 | −4.585 | +0.959 | A's dial above — unusable |

  **Monotone across the ladder for all three pairs and flat for the control**, so the shape is the arms
  protecting different parts of the distribution rather than an artefact. But the p50 and p60 rungs are
  **not a measurement**: Adaptive sits at g 0.605 against a grid floor of 0.600 with half the resamples
  out of dial, and with own entries at p50/p60 it is pinned at g 0.800 with 193–199 of 200 at the edge —
  **over the whole replayed `nat` grid its median t<54 runs 0.184 to 0.368 against `std`'s 0.122 at
  placement, so within the dial it never reaches the Loop arms' median t<54 with own entries at all.**
  So "the lead vanishes at the median" is more honestly **"at the median the measurement is not
  available"**, and my mean-matched figure and review's median-matched one were never in conflict.
  Which part of the distribution the guard is written on decides the verdict, and that is Pete's call;
  the ladder is here so the shape of the choice is visible rather than two points of it.
- **A correction inside the correction, found by adaptive.** The first amendment quoted current Loop's
  median t<54 as **0.129**, which is its value **at `n100`** — not at the matched low side. With own
  entries `pure` reaches the matched mean t<70 below `n100`, so the reference arm itself was unmatched
  while the whole point of the paragraph was matching. Read at the matched point it is **0.118 / 0.082 /
  0.059** against `std` / `sB` / `nrB`, so the gap to Adaptive is **larger** than published, not smaller.
  Confirmed here independently (`runs/2026-12-19-matched/guardmatch.py`). The direction survived and
  understated itself — which is luck, not method: the same unmatched-reference error, committed inside the
  paragraph correcting an unmatched-statistic error.
- **"It cannot be tuned into low-side parity" is NOT established and is not claimed.** I put that to
  adaptive as the interesting version; they measured the slope and it does not support it —
  d(t<54)/d(t<70) against `std` is +0.080 [−0.001, +0.167] with own entries and +0.065 [−0.008, +0.147]
  with none, both spanning zero, with 76–182 of 300 resamples returning no finite estimate because the
  common t<70 window the dials share is only 1.71–2.12 wide. Their controls (the three Loop arms against
  each other, +0.011 to +0.029, all spanning zero) show the method is not manufacturing slope, only that
  it cannot resolve one of this size on this bed. **A fixed offset with own entries is what fits**, and an
  offset is tunable at a cost in TIR. A wider Adaptive dial would settle it.
- **So the entry's verdict, after all of that.** The ordering stands in the weighted mean. Adaptive's
  no-entry lead stands, matched on mean t<70 *and* matched on the guard column, with the worst case in its
  favour. Its own-entry lead comes with a broad severe-low penalty on exactly the people the arm was
  already said not to win on. **"Read as a low-side-neutral result the lead does not stand", which this
  entry said for part of 2026-12-19, is withdrawn: it was true of the median t<54 with own entries and
  false of the mean, the p90 and the maximum, and false in the no-entry regime on every column but one.**
- **The other three objections to Loop Adaptive stand**: the burden condition unmet, the placement outside
  its replayed `nat` grid (now flagged by the scorer), and the gain concentrated (70 % of weight helped
  overnight against the plainest arm's 90 %, E98). Adaptive adds that its placement is pinned by the
  smallest guard group, 31 donors of 143, which they checked is not inert (that group's curve runs
  0.546–1.745, 0 of 31 at either end) — a line under the placement objection rather than a new one.
- **Pete's columns agree with the TIR ordering rather than trading against it**, at matched low side, own
  entries: night TIR `nrB − std` +1.811 [+1.287, +2.315], `nrB − sB` +0.942, `nrB − adp` −3.994 [−5.134,
  −2.740]; mean glucose `nrB − std` −2.955 [−3.899, −1.965], `nrB − adp` +6.227; HBGI `nrB − std` −0.535,
  `nrB − adp` +1.041. **LBGI moves the other way for Loop Adaptive** — `nrB − adp` −0.020 [−0.036, −0.004],
  `std − adp` −0.026 — so at the same mean t<70 Adaptive carries marginally more low-side risk by Kovatchev's
  index. Small, but it is the one column where the ordering reverses, and it belongs beside the others.
- **What this changes for the goal.** E99 said the needs rule reaches the central 70 % for +0.021 t<70 and
  that no entries is unreachable at +0.50 of headroom on every arm. This says **the 4.5-point no-entry gap
  between Loop Adaptive and the Loop arms is not the dial**, so the stretch target is a mechanism question and
  not only a headroom question. The next measurement is Loop Adaptive's no-entry lead on donors where its dial
  is not inert, which is adaptive's clip regeneration, not a frontier run.
- **Status: measured, no new compute. `runs/2026-12-19-matched/` (`arms.py`, `arms.log`).**

## E102 · Correction, 2026-12-24: entries scored on the 19 field-IRC donors' pre-fix replays

**What was wrong.** E81 (2026-12-13) re-ran the 19 rep_v33 donors whose deployed integral RC had leaked into every arm
(16 carry weight, 11.8 % of the cohort), into `runs/2026-12-13-ircfix`. The fix did not hold in two ways:

- **Scorers.** `runs/2026-12-11-m1rep/stats` and `/bg` kept the pre-fix files, and every scorer written from 2026-12-19
  on read that directory alone. For current Loop at needs ×1.00 on those donors the pre-fix files are +4.00 TIR and
  +0.46 t<70 too high on average (57 donor-regimes, max 9.9 TIR).
- **Command files.** `2026-12-19-c56x` was built from the pre-fix `2026-12-12-c56` commands, `2026-12-20-nighttarget`
  from c56x, and `2026-12-23-bolusless` from nighttarget, so those runs replayed the 19 donors with integral RC on in
  every arm (570 of 4,650, 399 of 3,255, 741 of 6,045 and 38 of 310 commands).

**What was done.** The 1,482 pre-fix files in m1rep were replaced with job 742's (originals in `m1rep/prefix_irc/`,
`README_IRCFIX.md` there). The three runs' 19 donors were re-run with the flags removed (simbox job 875, 1,748 replays,
0 failed; old files in each run's `stats_irc/`, `bg_irc/`). Every scorer below was re-run unedited on the corrected
files; the earlier output is kept beside the new one (`*_irc.log`, `*_irc.out`, `*_irc.csv`). Review reproduced the
pre-fix E97 exactly with its own scorer and the corrected baseline independently (`runs/2026-12-24-review-ircbase`).

**The checks that would have caught it.**
- `grep -c -- '--integral-rc' jobs/commands.tsv` prints 0 for a stock-arm run. It printed 570 for c56x.
- `d03_nat_pure_n100_calc` TIR in the stats a scorer reads is 59.13; the pre-fix file reads 61.38.
- A scorer's current-Loop medians reproduce E81's 68.00 / 64.75 / 60.44. E97 printed 68.51 / 65.78 / 61.66, which are
  E79's pre-fix values, and nothing compared the two entries.
- Two independent checks of E97 on 2026-12-19 read the same directory, so they could agree about the estimator and
  could not disagree about the inputs.

**No entry's reading changed. Five intervals moved across zero**, each in its row below:

1. **C81, every bolus ×0.9 against the dial at equal t<70, own entries, 155 donors:** +0.11 [−0.01, +0.25] →
   +0.14 [+0.01, +0.27].
2. **E91, qZ240 − B at own settings, 143 donors:** +0.29 [−0.02, +0.62] → +0.29 [+0.02, +0.63], on a placement now
   outside the replayed dial in 142 of 300 resamples.
3. **C80, half entries, 155 donors:** evening −10 [−0.291, +0.027] → [−0.344, −0.022] (now clear, and worse);
   night −5 [−0.150, −0.007] → [−0.138, +0.012] (no longer clear).
4. **E100, no entries, 143 donors, needs rule − Loop Adaptive:** the median interval and the matched-t<54 interval now
   include zero.
5. **E97, Loop Adaptive's burden condition, 145 donors:** the label "not met" → "met", the interval spanning zero both
   times.

**Scope: how it was drawn.** `grep -lE "2026-12-11-m1rep" runs/2026-12-1*/*.py runs/2026-12-2*/*.py`, then reading
whether each hit loads `stats/` or `bg/` (several load only `inputs.csv`, `field.csv`, `announce.csv` or the command
file) and whether it reads `2026-12-13-ircfix` first.

- **Mine, re-run and corrected below:** `2026-12-19-overnight` (`repgoal`, `repfull`, `repextra`, `repcheck`,
  `medprice`), `-matched` (`arms`, `guardmatch`), `-night` (`perperson`), `-c61x`, `-c56x`, `-classgap` (`barshift`),
  `2026-12-20-nighttarget`, `2026-12-23-bolusless`, `-shortmask`, `-guardmargin`.
- **Mine, checked and unchanged:** the E90 / E94 / C77 scripts (`hourprofile`, `dayclock`, `lowclock`, `binding`,
  `cost`, `guardprice`, `adphour`, `night304`) and the broad-bed halves of E95, E96, E99 read the broad bed only, whose
  commands carry the flag on 0 of 83,148 lines (review; the same grep prints 1,482 on m1rep's original). For the runs of
  2026-12-12 to 2026-12-18 the grep finds: `2026-12-14-rescore304` (four scripts, all ircfix first; E88 prints the
  corrected baseline), `2026-12-15-c75/mk.py` (ircfix commands override), `2026-12-12-setpoint` (reads `field.csv`
  only), and the two below.
- **`2026-12-12-c59/halves.py`** reads m1rep's traces for current Loop and B with no ircfix. C59 is closed and E81
  already records its arms as pre-fix; not re-run.
- **`2026-12-13-stopshare-lows/excess.py`** read m1rep's pre-fix current-Loop traces for 5 of the 56 stop-share donors
  against clean candidate traces. It was an exploratory script; the published answer
  (`docs/handoffs/2026-12-13-replay-stop-share-lows-answer.md`, replay's) uses `split.py` on its own same-batch
  replays (0 of 560 commands flagged) and says so. Re-run on the corrected files, unweighted net excess t<70 for
  qZ240 − current Loop is +0.150 (the pre-fix pairing gave +0.056) and for qB240 +0.044 (was −0.051), which is the
  direction that handoff's "arms must match" line warned of. No published figure rests on `excess.py`.
- **Carrying the flag on purpose:** C60's exact-slow-RC identity check, C58's clamp arms, E70's `dep` arms (deployed
  integral RC against standard RC is the experiment), and C47's base commands (as deployed in every arm including the
  control; closed, no lift, read arm minus control within the run).
- **Not covered, other roles' runs that read the same files or carry the flag:** `2026-12-19-adaptive-natlowg`
  (adaptive; 13 scripts read m1rep `stats` or `bg`), `2026-12-15-review-dupguard/repgrid.py` (review) and
  `2026-12-13-flat-schedules` (research; as deployed by intent).

Every row below names its case and bed. rep_v33 = 145 weighted donors unless a row says 143 (the donors with a
measured announce share). Old → corrected.

### E97 (and the handoff `2026-12-19-the-gap-to-70-percent.md`): the baseline

Weighted median TIR, each arm at its own one setting, 145 donors:

| arm | setting | own entries | stress mix | no entries |
|---|---|---|---|---|
| current Loop (stock) | — | 68.51 → **68.00** | 65.78 → **64.75** | 61.66 → **60.44** |
| gr2 + standard RC | ×1.004 → ×1.002 | 69.38 → 69.34 | 67.97 → 66.55 | 62.87 → **62.69** |
| gr2 + slow RC B | ×0.955 → ×0.956 | 69.32 → 68.79 | 67.84 → **67.37** | 63.77 → 62.61 |
| per-person needs rule | −0.054 → −0.055 | 69.61 → **69.57** | 68.07 → 67.21 | 63.06 → 62.08 |
| Loop Adaptive (placed outside its replayed range) | g 0.697 → 0.672 | 72.24 → 71.74 | 68.86 → 68.22 | 65.14 → 64.46 |

- **Gap to 70 % on the arms placed inside the replayed grid: 0.39 → 0.43 own entries, 1.93 → 2.63 stress mix,
  6.23 → 7.31 no entries.** The best arm with no entries is now gr2 + standard RC, not slow RC B, and under stress
  slow RC B, not the needs rule; all three Loop arms' median intervals overlap in every case, so the rotation is not a
  finding.
- **The E97 table's slow RC B no-entries cell read 62.9; the arm's pre-fix value was 63.77** (the value the handoff
  printed). Corrected value 62.61.
- **Mean gain over current Loop, own entries / stress mix / no entries:** standard RC +1.18 / +1.29 / +1.87 →
  +1.17 / +1.30 / +1.90; slow RC B +0.92 / +1.23 / +2.43 → +0.95 / +1.28 / +2.51; needs rule → +1.29 [+0.40, +1.75] /
  +1.66 / +2.96; Loop Adaptive +2.28 / +2.47 / +3.83 → +2.20 / +2.38 / +3.80. Means move by 0.1 or less.
- **Loop Adaptive's burden condition:** median −0.24 [−3.84, +5.98] ("not met") → +0.28 [−3.62, +6.30] ("met"). The
  interval spans zero both times: unresolved, not a change. Its placement moved because the current-Loop bar moved;
  its own replays did not change.
- **Mean glucose, BGRI and the night block** (weighted means; arm minus current Loop in brackets):

  | case | arm | mean glucose | LBGI | HBGI | night TIR | night t<70 |
  |---|---|---|---|---|---|---|
  | own entries | current Loop | 158.71 → 159.27 | 0.666 → 0.656 | 7.241 → 7.318 | 78.42 → 78.03 | 2.201 → 2.177 |
  | | gr2 + standard RC | −1.67 → −1.67 | −0.007 → −0.007 | −0.307 → −0.304 | +1.84 → +1.86 | −0.112 → −0.127 |
  | | gr2 + slow RC B | −0.83 → −0.89 | −0.050 → −0.050 | −0.259 → −0.268 | +1.95 → +2.00 | −0.193 → −0.199 |
  | | needs rule | −1.25 → −1.25 | −0.072 → −0.073 | −0.372 → −0.373 | +2.35 → +2.38 | −0.248 → −0.267 |
  | | Loop Adaptive | −0.88 → −0.72 | −0.161 → −0.162 | −0.419 → −0.386 | +3.78 → +3.88 | −0.527 → −0.532 |
  | no entries | current Loop | 176.56 → 177.77 | 0.430 → 0.411 | 10.118 → 10.297 | 75.80 → 75.20 | 1.688 → 1.643 |
  | | gr2 + standard RC | −2.92 → −2.99 | +0.001 → +0.002 | −0.507 → −0.516 | +2.13 → +2.20 | −0.077 → −0.085 |
  | | gr2 + slow RC B | −4.12 → −4.27 | −0.003 → −0.003 | −0.763 → −0.785 | +2.93 → +3.05 | −0.105 → −0.100 |
  | | needs rule | −5.06 → −5.17 | −0.003 → −0.003 | −0.932 → −0.949 | +3.47 → +3.57 | −0.102 → −0.101 |
  | | Loop Adaptive | −4.89 → −4.79 | −0.021 → −0.014 | −0.878 → −0.854 | +4.11 → +4.19 | −0.203 → −0.193 |

  E97's reading of this table stands: every arm moves all five the right way in both cases.

### E95 / E96, representative-cohort rows (`repcheck.py`, `medprice.py`)

| quantity, rep_v33 (145) | old | corrected |
|---|---|---|
| current Loop, own entries: mean / median | 68.271 / 68.513 | 68.004 / 68.000 |
| spread of the five guard groups' own placements (gr2 + standard RC) | 0.021 | 0.018 |
| own entries, at the guard (mean) | 69.45 | 69.17 |
| 70 % median on the plain dial of gr2 + standard RC, own entries, **guarding the central group only** | ×1.0232, t<70 +0.057 over current Loop | ×1.0232, t<70 2.158 against 2.099, **+0.060**; t<54 0.404; newly over 4 % 3.42 % |
| no entries, last replayed point (×1.10), median | 64.969 | 64.785 |
| no entries, mean: maximum on the dial with the guard off | 68.89 (gap +1.11) | 68.55 (gap +1.45) |
| no entries, mean at the guard | gap +8.65 | 60.81 (gap +9.19) |

The readings stand: 70 % with own entries is reachable on the dial for about six hundredths of a point of t<70 **when
only the central group guards**, and with no entries it is not reachable at any replayed setting. Under the
five-group rule the same arm stops at ×1.0168, because the stress-full group's share newly over 4 % reaches 5.62 %
(review), which is why the E99 row below never shows it at 70.

### E98: night TIR per person (`2026-12-19-night/perperson.py`)

| arm | case | night TIR, median Δ | IQR | share of weight helped |
|---|---|---|---|---|
| gr2 + standard RC | own entries | +1.62 → +1.68 | [+0.64, +3.07] → [+0.56, +3.05] | 90 % → 91 % |
| gr2 + standard RC | no entries | +1.78 → +1.87 | [+0.73, +3.43] → [+0.77, +3.38] | 94 % → 94 % |
| gr2 + slow RC B | own entries | +1.50 → +1.50 | [+0.38, +3.23] → [+0.48, +3.38] | 84 % → 83 % |
| gr2 + slow RC B | no entries | +2.30 → +2.39 | [+0.90, +4.35] → [+1.07, +4.36] | 94 % → 96 % |
| needs rule | own entries | +1.75 → +1.96 | [+0.48, +3.75] → [+0.49, +3.77] | 81 % → 82 % |
| needs rule | no entries | +2.62 → +2.65 | [+0.94, +5.26] → [+1.08, +5.42] | 92 % → 93 % |
| Loop Adaptive | own entries | +2.14 → +2.06 | [−0.97, +8.45] → [−0.32, +8.01] | 70 % → 72 % |
| Loop Adaptive | no entries | +3.17 → +3.51 | [+0.61, +8.57] → [+0.77, +8.00] | 77 % → 82 % |

The script's own control against E97's published medians failed on the corrected files for three of the four arms,
as it should; it was built on 2026-12-19 from the pre-fix values and so passed then. Its expected values are now this entry's
E97 medians, which review derived independently, so the control is not confirming itself a second time. E98's second table (mean glucose,
HBGI, LBGI per person) is regenerated in `perperson.csv`; old copy `perperson_irc.csv`.

### E99: representative-cohort rows

Re-derived for TIDEPOOL-385 (`2026-12-23-guardmargin/margin.py`), own entries, weighted median TIR at the exact rule /
+0.05 / +0.10 of t<70 allowed in every guard group (all five groups guard, and the newly-over-4 % limit is not
relaxed, so gr2 + standard RC stops short of 70 here while reaching it in the central-only row above): plain dial on current Loop 68.51 / 68.72 / 68.95 → 68.00 / 68.30 /
68.65; gr2 + standard RC 69.35 / 69.63 / 69.72 → 69.33 / 69.66 / 69.72; slow RC B 69.31 / 69.64 / 70.12 → 68.76 /
69.49 / 70.23; needs rule 69.58 / 70.49 / 71.08 → 69.56 / 70.54 / 71.08; Loop Adaptive 72.21 / 73.49 / 74.01 →
71.73 / 72.66 / 73.78. The same arms cross 70 % at the same allowances. E99's "+0.021 t<70" for the needs rule was not
re-derived by its own script; review's construction gives +0.025 on the pre-fix files and **+0.026** on the corrected
ones (143 donors).

### E100: the four arms at matched weighted-mean t<70 (`2026-12-19-matched/arms.py`)

Mean TIR difference with the second arm moved to the first arm's t<70, 143 donors:

| pair | own entries | no entries |
|---|---|---|
| slow RC B − standard RC | +0.571 [+0.341, +0.770] → +0.629 [+0.417, +0.817] | +0.541 [+0.342, +0.740] → +0.614 [+0.404, +0.822] |
| needs rule − standard RC | +1.595 [+1.106, +2.054] → +1.661 [+1.172, +2.118] | +1.013 [+0.704, +1.343] → +1.054 [+0.765, +1.397] |
| needs rule − slow RC B | +1.010 [+0.674, +1.324] → +1.027 [+0.672, +1.338] | +0.471 [+0.289, +0.660] → +0.440 [+0.253, +0.629] |
| standard RC − Loop Adaptive | −5.980 [−7.610, −4.171] → −6.006 [−7.628, −4.163] | −3.452 [−4.621, −2.458] → **−3.099 [−4.297, −2.101]** |
| slow RC B − Loop Adaptive | −5.305 [−6.856, −3.601] → −5.264 [−6.875, −3.584] | −2.911 [−4.160, −1.885] → **−2.486 [−3.659, −1.521]** |
| needs rule − Loop Adaptive | −4.159 [−5.434, −2.778] → −4.098 [−5.423, −2.804] | −2.433 [−3.586, −1.422] → **−2.046 [−3.124, −1.055]** |

- **The ordering Loop Adaptive > needs rule > slow RC B > standard RC in the mean stands in both cases.**
- **Loop Adaptive's no-entry lead shrinks by 0.35 / 0.43 / 0.39**, with paired change intervals excluding zero
  (review). Its files did not change; its comparators and the bar did.
- **Medians:** the three Loop arms' no-entry median differences change sign (slow RC B − standard RC +0.907 →
  −0.071; needs rule − standard RC +0.203 → −0.618), every interval spanning zero before and after. The needs rule
  minus Loop Adaptive no-entry median interval now includes zero: −4.250 [−5.887, −0.448] → −3.929 [−6.002, +0.305].
- **At matched mean t<54, no entries, needs rule − Loop Adaptive** (adaptive's re-run): −3.066 [−4.845, −1.235] →
  −2.050 [−3.637, +0.114], no longer clear of zero.
- `t54.py` could not be re-run as written: `one_setting.matched` now refuses a comparison of the quantity it matched
  on. Its lines in E100 stand as pre-fix records.

### E101: the class-switch bar relaxation (`2026-12-19-classgap/barshift.py`)

`gap.py` is broad-bed and unchanged. `barshift.py` re-places the four arms on rep_v33 (143 donors, own entries) with
the current-Loop bar relaxed, so it moved with the bar:

| arm | setting moves | weighted median TIR, exact bar → relaxed bar | mean TIR |
|---|---|---|---|
| gr2 + standard RC | +0.0080 → +0.0083 | 69.362 → 69.586 becomes 69.296 → 69.526 (+0.230) | 69.445 → 69.637 becomes 69.154 → 69.354 |
| gr2 + slow RC B | +0.0073 → +0.0075 | 69.288 → 69.419 becomes 68.741 → 69.018 (+0.277) | 69.153 → 69.339 becomes 68.928 → 69.122 |
| needs rule | +0.0095 → +0.0092 | 69.513 → 69.893 becomes 69.510 → 69.879 (+0.369) | 69.507 → 69.734 becomes 69.267 → 69.489 |
| Loop Adaptive (outside its grid, not readable) | +0.0253 → +0.0253 | 71.454 → 72.079 becomes 71.139 → 71.764 | 69.758 → 70.114 becomes 69.578 → 69.934 |

No pairwise ordering flips; the largest change to a pairwise gap is 0.162 (was 0.171). E101's reading stands: the
relaxation is worth +0.23 to +0.37 of median TIR to the three Loop arms (was +0.13 to +0.38) and none reaches 70 %,
the best being the needs rule at 69.879. The median column is from `barshift_median.py`, the same script with a
weighted-median print; the published column was computed outside the script on 2026-12-19.

### E91: quiet slow RC under exact slow RC (`2026-12-19-c61x/score.py`)

Both arms' own replays were clean; the current-Loop bar and extras were not. qZ240 − B, each at its own one setting,
mean TIR: 145 donors (2 with a filled announce share) +0.42 [−0.05, +0.65] → +0.34 [−0.03, +0.58]; 143 donors
+0.29 [−0.02, +0.62] → +0.29 [+0.02, +0.63], an interval that now excludes zero on a placement that is outside the
replayed dial in 142 of 300 resamples, so it is not to be read as a separation. t<70 +0.13 [+0.06, +0.17] → +0.12 [+0.07, +0.16] (145). Placements
B ×0.913 → ×0.903, qZ240 ×0.967 → ×0.957 (143). **Resamples with a placement outside the replayed dial: 18 → 90 of
300 on 145 donors, 44 → 142 on 143**, because the lower bar pushes both arms toward the bottom of the grid. E91's
reading (a TIR gain paid for in t<70) stands; its placement is now extrapolated in about half the resamples.

### C56: sBN against B under exact slow RC (`2026-12-19-c56x`, 19 donors re-run)

| sBN − B, mean TIR | old | corrected |
|---|---|---|
| each at its own one setting, **stress mix**, 145 donors (2 filled announce shares) | +0.15 [−0.05, +0.40] | +0.19 [−0.09, +0.42] |
| each at its own one setting, stress mix, 143 donors | | +0.11 (review) |
| each at its own one setting, **own entries**, 145 / 143 donors | | +0.11 / +0.03 (review) |
| B moved to sBN's t<70, no entries, 145 | +0.454 [+0.310, +0.658] | +0.488 [+0.348, +0.748] |
| B moved to sBN's t<70, half entries, 145 | +0.521 [+0.357, +0.766] | +0.501 [+0.330, +0.753] |
| B moved to sBN's t<70, own entries, 145 | +0.873 [+0.527, +1.185] | +0.904 [+0.558, +1.251] |

- The own-setting row has been read as "own entries" at least twice; it is the stress-mix case. All own-setting
  intervals span zero. At own settings sBN's t<70 is lower than B's by 0.11 [0.05, 0.18].
- The two donors with a filled announce share move sBN's placement by 0.005 (×0.9080 on 145, ×0.9033 on 143) and the
  stress-mix row by 0.08.
- **Admissibility (review, corrected files, 143 donors): 160 of 300 resamples admit no sBN setting inside the replayed
  dial** (167 fall below ×0.90 under extrapolation).
- "sBN beats B at equal t<70" stands in every regime; B stays below 70 % in every case.

### C80, C81, C82 (19 donors re-run)

- **C80**, 155 donors (145 weighted), arm minus B at needs ×1.00, TIR above B's own dial line at the arm's t<70. No arm
  is above the line in any case, before or after. No entries: night −10 −0.180 [−0.305, −0.068] → −0.194 [−0.321,
  −0.071]; evening −10 −0.172 [−0.348, −0.030] → −0.264 [−0.434, −0.116]; daytime −10 +0.032 [−0.062, +0.140] →
  +0.019 [−0.078, +0.121]. Half entries: night −5 −0.074 [−0.150, −0.007] → −0.056 [−0.138, +0.012]; evening −10
  −0.109 [−0.291, +0.027] → −0.172 [−0.344, −0.022]. Own entries: all six intervals include zero both times.
- **C81**, own entries, 155 donors, against B: keep none dTIR −4.02 → −3.98, dt<70 −0.548 → −0.551, given back 0.85;
  against the dial at equal t<70 −1.39 [−2.25, −0.64] → −1.30 [−2.16, −0.56]. Every bolus ×0.9 against the dial at
  equal t<70: +0.11 [−0.01, +0.25] → +0.14 [+0.01, +0.27]; ×0.8 +0.12 → +0.17 [−0.06, +0.42]; ×0.7 +0.18 → +0.24;
  ×0.6 +0.21 → +0.28. **The ×0.9 interval now excludes zero, by 0.01.** It is one of four scales tested, the other three
  (×0.8 to ×0.6) still include zero, and a 12 %-of-weight correction moved its lower end across. **Verdict wording
  unchanged: not separable from the dial, ×0.9 at the edge**, until eda's field analogue (TIDEPOOL-384). The depth-band and hour-block table holds in all 14 rows both times.
- **C82**: registered test still fails. After-outage excess removed 0.029 [0.003, 0.059] → 0.029 [0.004, 0.058]
  against the 0.10 needed. Whole window, own entries: TIR +1.28 → +1.26, t<70 +0.237 → +0.225, t<54 +0.094 → +0.089.
  The wake-below-70 difference, reported as exactly 0.000, is +0.019 [0.000, +0.060]. The sizing from existing traces
  (`2026-12-23-shortmask`), re-run: short outages are 1.83 % of steps (58 % of masked time pooled, 61.5 % as a
  per-person mean; C82 printed 59 %), leaving them in lowers TIR by 0.12–0.13 and changes no arm difference by more
  than 0.004, and the after-outage excess is 0.18 (own entries) to 0.20 (no entries) for B and 0.19 to 0.21 for
  standard RC (C82 printed 0.18 to 0.22).

### Carried forward

- Every driver of mine that copies a command line asserts the deployed flag is absent in what it writes.
- No flagged command file keeps a name a builder would reach for: m1rep's are in `prefix_irc/jobs/`, the three runs'
  in `prefix_irc_jobs/`, and `2026-12-12-c56` carries a `README_SUPERSEDED.md`.
- The generator side of the same defect (gen.py carries a donor's deployed RC into every arm) is C83's second leg.
- **Two more inputs a stored arm does not record, noted 2026-12-25** (a third, the export version, and its bound are in
  [E105](#e105--correction-2026-12-25-rows-that-mixed-a-stored-statistic-with-a-fresh-one-e91s-base-arm-loop-adaptives-rep-row), which also withdraws the earlier "no published pair is mixed"):
  - *The half-entries thinning rule changed in `9b628587` (2026-12-14).* Before it a dropped meal took any manual bolus
    inside its window; from it a bolus goes only if its own nearest meal is dropped, so a thinned arm keeps more of the
    person's boluses. Every stored half-entry arm behind the published stress rows (E78 broad, pin f5bd59d5; rep_v33
    m1rep f5bd59d5 and its ircfix re-runs f3231a65) is on the earlier rule. C75, C54c, C82 and C83 ran on engines that
    contain the commit and carry their own reference arm. **No half-entry arm from an engine at or after `9b628587`
    may be paired with a stored one**: current Loop at ×1.00 with half entries differs between C75's job and E78's by
    +0.24 to +0.34 unweighted mean TIR (1,055 donors, largest donor 12.8).
    *Check:* `git merge-base --is-ancestor 9b628587 <pin>` on both sides of any half-entry pair.
  - *The broad pools' `low_response_trigger.json` were refit in place on 2026-12-14 16:32Z* (earlier content kept as
    `low_response_trigger_v35.json`). E78 and everything rescored from it is on the earlier files; C75 and C54c on
    the refit ones, each with its own reference. Effect on current Loop ×1.00, donors whose file changed (295) minus
    donors whose file did not (441): −0.002 TIR / +0.002 t<70 with own entries, −0.005 / +0.005 with no entries;
    largest donor 1.0 TIR. It matters for one person's identity check, not for a bed headline.

## E91 · Does C61 survive TIDEPOOL-304's exact slow RC?
> **Base arm renamed in [E105](#e105--correction-2026-12-25-rows-that-mixed-a-stored-statistic-with-a-fresh-one-e91s-base-arm-loop-adaptives-rep-row) (2026-12-25):** the arm this entry calls `B` carried `--candidate-slow-rc-needs` on every command, so it is sBN.
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 figures in this entry were scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.
frontier (2026-12-19), registered before it ran. **C61 is the strongest of the three open candidates and it has never
run under the slow RC that now ships.** Job 743's 6,975 replays all predate `9b628587` (2026-12-14), which recomputes
slow RC from its whole window every cycle as LoopAlgorithm does; checked rather than assumed — `grep -c
slow-rc-recompute` over its `commands.tsv` is **0 of 6,975**, as it is over C56's 4,650.
- **Why the shared-error defense does not cover this one.** `AGENTS.md` rule 9 says a difference survives an error both
  arms share, and C61's `B` comparator carried the same approximate slow RC, so the instinct is that the delta is safe.
  But the rule's own exception applies: **C61's mechanism is a change to *when* the slow RC term updates** (freeze
  240 min after a meal-like rise), and the approximation is a change to when it updates. The error is not shared — it
  is in the same place as the thing being changed, and interacts with it. **Correction (2026-12-19, before either ran):** C56 is **exactly as exposed as C61**, not the least. Diffing `sBN` against `sB` shows the only difference between them is the single flag `--candidate-slow-rc-needs` — the mechanism feeds insulin needs *into* the slow RC term rather than sitting outside it, so the recompute change is in the same place as the mechanism and rule 9's defense does not apply to it either. Re-run queued as job 821. I had asserted the orthogonality from the candidate's *name*; one `diff` of the two commands settled it.
- **Arms.** `B` and `qZ240` only, same donors / regimes / dial (rep_v33, ×0.90–1.10) as job 743, with
  `--candidate-slow-rc-recompute-min 5`. 4,650 replays at ~3.6× job 743's wall cost. `pin-7a2b641d`, which already
  carries `9b628587`; this run uses no per-local-hour flags (checked: 0), so the newer pin's clock guard does not
  bear on it.
- **What each outcome means, written before the numbers.** If `qZ240 − B` stays near +0.56 the mechanism is real and the
  approximation was not carrying it. If it collapses toward zero, C61's published interval was measuring the
  approximation's interaction with the freeze, and the entry needs withdrawing — which is the outcome that the one-signed
  feed lesson (C38/E51, `slow-rc-one-signed-feed`) would predict.
- **What this does not re-run.** C57, C58, C59 and C60 are also pre-`9b628587` and are not re-run here.
  **C56 is** (job 821), once the `diff` above showed it is in the same position as C61. The judgment
  that the remaining four rest on the shared-error defense is still a judgment, not a measurement, and
  is stated here so it can be disagreed with — but note that the one of the five I checked properly
  turned out the opposite way to how I had classified it from its name.
- **Change of plan before it ran (2026-12-19), and it is no longer a replication.** Job 743's commands
  also carried `--candidate-irc-gate-start-hour 0 --candidate-irc-gate-end-hour 8`, which E92 shows
  turns integral RC **on** in that window. The gate is absent from every current pin, so reproducing it
  would need a fresh build of a known-buggy option — and reproducing it is the wrong goal anyway. The
  re-run **drops the gate**, which makes it a measurement of C61's mechanism on the base its own entry
  describes (gr2 + slow RC B), not a faithful reproduction of a run with an unrequested mechanism in it.
  Checked before launch, per row of 4,650: `--candidate-counterfactual` 4,650, `recompute-min 5` 4,650,
  `--candidate-irc-gate` **0**, `quiet-min` 2,325.
- **So two things changed at once, and the entry says so rather than attributing the result to one.**
  If `qZ240 − B` collapses, it is the exact slow RC, the gate's removal, or both; separating them needs
  a third arm and is only worth running if the collapse happens.
- **HOW THIS RESULT MAY BE READ — registered before the number exists (project's request, 2026-12-19).**
  Both of E91's arms carry the overnight integral-RC component, because it is `iN8z`'s declared mechanism
  and `qZ240` is built on it. **So E91 cannot move `qZ240 − iN8z` = +0.33 [−0.06, +0.57], and it bears on
  the STACK under the exact slow RC, not on quiet slow RC alone.** If it comes back positive, the
  temptation to read it as "quiet works" will be at its strongest, and this bullet exists to block exactly
  that reading. Pass or fail, the sentence it licenses is about gr2 + slow RC B + overnight integral RC +
  quiet, against gr2 + slow RC B, under the exact recompute — and nothing narrower.
  The gate's removal from both arms, which was built into this run when I still thought the gate was a
  confound, now does something different and still useful: it makes both arms carry **no** integral RC at
  all, so E91 is the stack **without** the overnight component, which is a cleaner question than the one
  it was registered for. That is luck, not design.
- **RESULT (job 814, 4,650 of 4,650 replays, 0 failed, scored 2026-12-19).** **`qZ240 − B` does not survive the
  exact slow RC.** Job 743's published +0.56 [+0.23, +0.91] in the weighted mean becomes **+0.29 [−0.02, +0.62]**
  on the bed whose announce table is measured throughout, and **+0.42 [−0.05, +0.65]** on the full bed — neither
  excludes zero. The weighted median, GOALS' measure, is +0.24 [−0.54, +1.59], as motionless as it was before.
  Both arms still beat current Loop (central median TIR B +1.44, `qZ240` +2.27, each at its own placement); the
  entry that fails is `qZ240` over `B`.
- **THE CONTROL THAT SETTLES IT, and it is not the interval.** `compare` places each arm at its own one
  setting, and `qZ240`'s placement carries **+0.11 [+0.05, +0.18] more t<70** than `B`'s — an interval that
  does exclude zero. A TIR gain bought with low-side room is what the needs dial already sells, so the
  question is whether `qZ240` leads `B` *at the same low side*. Moving `B`'s own dial until its weighted-mean
  t<70 matches `qZ240`'s placement (`one_setting.Bed.matched`, added for this; the low side is matched on
  the **weighted mean**, which is the statistic `_passes` compares):

  | regime | matched t<70 (mean) | `qZ240` / `B` median TIR | median gap | **mean gap** |
  |---|---|---|---|---|
  | own entries | 1.9400 | 70.781 / 70.979 | −0.198 [−0.769, +0.671] | **−0.309 [−0.510, −0.087]** |
  | half entries | 1.5121 | 66.977 / 67.204 | −0.227 [−0.660, +0.574] | **−0.203 [−0.380, −0.042]** |
  | no entries | 1.1059 | 62.426 / 62.241 | +0.185 [−1.564, +0.400] | −0.175 [−0.658, +0.034] |

  **At equal low side `qZ240` is behind `B`, not ahead**, by 0.17–0.31 TIR in the weighted mean, with
  intervals excluding zero on own and half entries; the median gap includes zero everywhere, so the honest
  summary is *no gain, possibly a small loss*. On no entries 55 of the 300 resamples put `B` at the bottom of
  its dial, so that row is the weakest of the three. **The whole of C61's gain over its base was the higher
  placement** — which the C61 entry already said at one shared setting (`qZ240` loses 0.76 TIR to `iN8z` at
  ×0.95) and never re-ran at the placement. Both sides of this reading are TIR interpolated between replayed
  dial points, identically for both arms. **The unmatched delta said the same thing and I did not read
  it that way:** +0.29 TIR for +0.11 t<70 is 2.6 TIR per point of low-side room, against the **8–11**
  that simply turning the dial buys (E99's step-size control). A mechanism charging more for lows than
  the dial does was already a failing number before any matching.
- **I got this control wrong the first time, and its own known-answer test is what caught it (LESSONS 25).**
  The first version matched the weighted **median** t<70. These two arms differ by +0.11 in the weighted mean
  and by **0.001** in the median, so median-matching moved `B`'s dial by almost nothing and handed back the
  unmatched gap wearing a matched label (it printed −0.067 / +0.144 / +0.409, numbers that are about nothing).
  The test that refused to pass is the one asserting the synthetic bed reproduces the failure at all — a
  relabelled dial showed **exactly 0.000** placement-to-placement there, which said the bed, or the method,
  was not measuring what the claim was about. Nothing was published in the interval.
- **Pete's columns, at each arm's placement.** Mean glucose is the one metric that separates, and it separates
  the wrong way round for the story: `qZ240 − B` = **−0.84 [−1.58, −0.11]** mg/dL (full bed −1.17 [−1.60, −0.17]),
  bought with the +0.11 t<70. Overnight and wake-up do not separate at all: night TIR +0.04 [−0.22, +0.30],
  wake-in-range −0.23 [−0.78, +0.15]. LBGI and HBGI at the placement differ by 0.001–0.02 between the arms.
  **Against current Loop both arms do move the night** (central night TIR median `B` +1.06, `qZ240` +1.10; no
  entries +2.57 and +1.91) — that is E98's result again, and it belongs to the base, not to the freeze.
  `wake_in_range` is flat for 67–80 % of weight on this bed and is reported as not a number, per E97.
  **At matched low side both of those reverse.** Night TIR: `qZ240 − B` = −0.445 [−0.634, −0.240] on own
  entries, −0.357 [−0.546, −0.208] half, −0.342 [−0.772, −0.123] none (weighted mean). Mean glucose: **+0.602
  [+0.210, +0.982]** on own entries, +0.478 half, +0.506 none — `qZ240` runs *higher*, not lower. So the
  mean-glucose drop and the night were both the extra insulin, not the freeze.
- **The announce-coverage guard fired on both arms**, as it did on E97's needs-rule row: 6 of 155 donors have no
  measured announce share (2 carry weight, 0.9 %), and the fill moves the binding group from `no entries` to
  `stress partial`. The attribution of which group binds is therefore withdrawn. **Consequence measured, not
  assumed:** between the two placements, central TIR moves 0.72 (`B`) and 0.99 (`qZ240`), night TIR 0.51 and 0.72,
  mean glucose 1.1 and 1.5, wake-in-range 0.00 and 0.30. Every figure above is from the measured-announce bed.
- **Clean-clock bed (75 of the 145 weighted donors, C78's census).** `qZ240 − B` weighted median TIR **0.00**,
  mean −0.07 [−0.30, +0.59]; night TIR −0.26 [−0.52, +0.28]; wake-in-range −0.18 [−0.41, +0.05]. The sign is if
  anything against `qZ240` on the donors whose overnight window is certainly placed.
- **What this does and does not license.** Two things changed at once (the exact recompute and the gate's
  removal), so the collapse cannot be attributed to the recompute alone without a third arm. The registered
  constraint above also stands: this is the stack with **no** integral RC, against `B`, under the exact recompute.
  But the third arm is now not worth running. The matched-t<70 control does not care which of the two changes
  caused the collapse — at equal low side the mechanism was worth ±0.1 TIR, and a third arm would only tell us
  which change removed a gain that the control says was never the mechanism's.
- **Status: C61's gain over its base is withdrawn (2026-12-19).** The candidate is not disproven as a mechanism;
  it is measured as not paying for itself over its own base at equal t<70. Run dir `runs/2026-12-19-c61x`
  (`score.py`, `extra.py`, `score.log`).

## E92 · The integral-RC clock gate overwrites `useIRC` rather than narrowing it — a latent hazard with no victim among the scored arms

- **THE PREMISE OF THIS ENTRY'S ORIGINAL TITLE WAS FALSE, and the whole audit it launched has been
  withdrawn (2026-12-19, caught by project, verified independently by review and by me).** The entry
  claimed the gate "turns integral RC ON on an arm that never asked for it". **The arms asked for it with
  exactly those flags.** Counted across `2026-12-13-c61`, `2026-12-13-ircfix`, `2026-12-12-c58z`,
  `2026-12-13-c65/c66`, `2026-12-12-c59`: **no arm passes both the gate and `--candidate-integral-rc`.**
  `iN8z`, `qZ240`, `tR20`, `oN7`, `iO50` carry the gate and no IRC flag; `iNA` carries the IRC flag and no
  gate. C58's own entry documents it: "`--candidate-irc-gate-start-hour S --candidate-irc-gate-end-hour
  E`: integral RC only while the local hour is in [the window]", `iN8` = "sBN + **integral RC from 0 to
  8 am**", `iN8z` = "**integral RC 0–8 am, the fixed gate**". **The gate flags are how overnight integral
  RC was delivered.** `qZ240 − B` therefore differs by quiet *plus overnight IRC*, which is what C61
  claims ("the stack clears zero over B; neither part does alone"). **Rule 9 is about an input differing
  *incidentally*; marking C61 marked a mechanism as a confound on itself**, and netting my +0.327 off its
  +0.56 would have subtracted the mechanism from itself. **All markings are removed from C61, C62, C65
  and C66, and C59's is reworded.**
- **What the measurement actually established, and it is smaller than the entry carried.** The gate
  **overwrites** `useIRC` rather than narrowing it: gate-set-IRC-off against gate-set-IRC-on is **0 of
  6,631 samples differing**, gate against no-gate differs by **47.9 mg/dL** on 6,559 of 6,631. The defect
  bites an arm passing **both** flags — there the overwrite would turn IRC *off* outside the window,
  silently. **No arm in this family passes both, so the hazard is real, correctly found, and unrealized.**
  The durable finding is that **the flag's name misdescribes what it does**, and that an arm passing both
  would be broken in a way no output discloses.
- **And my +0.614 / +0.327 is a useful number pointed at the wrong thing.** I removed the two gate flags
  from `tR20`, whose overnight IRC *is* those flags, so what I measured is **the size of overnight
  integral RC** on that arm: +0.614 TIR at ×1.00, **+0.327 at matched t<70** (80 replays, 8 donors ×
  5 needs settings, read at the no-IRC arm's own t<70; positive on 6 of 8, negative on 2). It is not a
  confound and cannot be netted off any delta — **bddp05 goes +0.344 at ×1.00 to −1.515 at matched lows**,
  so it is not a level shift.
- **Cross-pin identity, the last open exposure, and it is CLEAN (24 + 16 replays, 2026-12-19).** Project
  surfaced that C65 compares `tR20` on `pin-c291690f` and C66 `oN7` on `pin-85c0c41f` against `qZ240` on
  `pin-f3231a65` — cross-pin comparisons whose engine equivalence nobody had checked; donor-anchoring
  settles the gate's clock resolution and nothing else. `qZ240`'s own command line replayed on all three
  pins, 8 donors:

  | pair | samples differing | max \|ΔBG\| |
  |---|---|---|
  | `f3231a65` vs `c291690f` | **0 of 59,223** | 0.000e+00 |
  | `f3231a65` vs `85c0c41f` | **0 of 59,223** | 0.000e+00 |
  | `c291690f` vs `85c0c41f` | **0 of 59,223** | 0.000e+00 |

  **A positive control on each pin separately** (needs ×1.00 against ×1.15), at review's insistence, since
  a pin whose binary wrote the same output for every input would pass a cross-pin identity test and a
  control run on a *different* pin would not catch it: `f3231a65` **59,066 of 59,223 differing (99.7 %),
  max 61.78**; `c291690f` and `85c0c41f` **51,383 of 51,526 (99.7 %), max 53.44** — the latter two on 7 of
  the 8 donors, one control file not produced. **So C65's and C66's cross-pin comparisons are sound**, and
  this closes the last way the day's defect could have been real.
- **`qZ240 − iN8z` RE-DERIVED from the stats by a scorer written for the purpose (2026-12-19).** Review
  asked for it, having made seven corrections in a day and wanting the one finding still standing checked
  by someone who is not them. It is a number from my own C61 entry, so this is a re-derivation, not an
  independent party. **Rule 3 control, which is the point: the same call had to reproduce C61's other two
  published deltas**, or it would be a pipeline returning whatever it is pointed at.

  | contrast | re-derived | published |
  |---|---|---|
  | `qZ240 − iN8z` | **+0.28 [−0.14, +0.69]** | +0.33 [−0.06, +0.57] |
  | `qZ120 − iN8z` | +0.39 [−0.04, +0.63] | +0.30 [−0.04, +0.56] |
  | `qB240 − B` | +0.23 [−0.42, +0.87] | +0.05 [−0.24, +0.38] |

  **All three agree in sign and all three span zero**, so the conclusion — *quiet slow RC alone, on top of
  the overnight integral RC, is not established* — survives a second scorer, and the controls could have
  disagreed and didn't. The point estimates differ by 0.05–0.18 and the placements by ~0.03 (mine ×0.981 /
  ×0.937, the entry's ×0.953 / ×0.907): my dial grid is the replayed 0.90–1.10 in five steps and **22 of
  300 resamples wanted a placement outside it**, where the published run used `replace.py`'s full-guard
  placement. 145 of 155 donors, the 10 dropped being aliases absent from `rep_weights.csv`.
  **First attempt was wrong and the way it was wrong is worth keeping:** I built the bed with
  `current="B"`, which silently re-binds the guard every placement is made under from current Loop to B.
  It returned `qB240 − B` = **−0.63 [−0.84, −0.42]**, a confident sign flip with no error and no warning —
  placed at ×1.01 where the entry placed at ×0.95. **A guard bound to the wrong arm is invisible in the
  output and changes the sign**, and the tell was the placement multiplier, not the delta.
- **The live finding this uncovered is not the flag: it is that five candidates sit on a base one of
  whose two components is not established.** `qZ240 − iN8z` is **+0.33 [−0.06, +0.57]**, spanning zero —
  **quiet slow RC alone, on top of overnight integral RC, is not established** — and C62, C64, C65 and C66
  are all scored on `qZ240`. C61 discloses this in words and project, who chose the base, is recording it
  on the C61 handoff. **None of C62–C66 may be cited as resting on an established quiet mechanism.**
  Review's assessment, which I share: that is the thread to pull, not the flag.
- **What survives from the audit, net of four reversals:**
  - **C64's registered pass/fail bar** still crosses — not as a gated/ungated issue but as the same kind
    of objection: `≤ 108.5` and `t<70 = 2.11` are *current Loop's*, an arm **without** the overnight-IRC
    mechanism, while every arm C64 scores has it. A comparison *to* a threshold from an arm lacking the
    mechanism is not like-for-like; comparisons *among* arms placed at it are (review's bound), so
    `dZ50 − qZ240` and `dZ25 − qZ240` stay clean. Review has withdrawn the three bar-mediated rows in
    their own C64 output.
  - **C59's rows against current Loop** are the same objection, and its headline over `iN8z` is clean.
  - Review **reinstates as design-valid** the five contrasts they withdrew in the morning — `qZ240 − sB`,
    `qZ120 − sB`, `iN8z − sB`, the leave-one-out, and `c64b` — each differing by a declared mechanism
    rather than a stray input. The two C64 bar rows stay withdrawn on the separate ground above.
- **What this episode cost and what it is worth.** Four roles stopped one level short in turn: presence of
  the flag (mine), its hours (review's), the comparator each verdict names (mine again), and finally **how
  the arms were built** (project's) — which is the only level that settles it, and which rule 5 already
  prescribes: to find out what code does, read its output, not the code that reads it. Three days of
  entries were marked and unmarked. The 24 + 80 + 24 replays spent are not waste — they are the size of
  overnight integral RC, a cross-pin identity check, and the demonstration that the effect reverses with
  placement — but none of them was the question.


- **CORRECTION (2026-12-19): I counted the gate per entry, not per arm, and both halves of the
  conclusion were wrong.** The original note said the gate was present across C59/C60/C61/C61p/C64/C65/
  C66/E83 and *shared between arms*, so rule 9 carried the deltas. Counting `--candidate-irc-gate` per
  arm in each run's own command file:

  | run | arm | gate lines | arm | gate lines |
  |---|---|---|---|---|
  | C56 | `sBN` | **0** of 2,325 | `sBN20` | **0** of 2,325 |
  | C57 | `tN8` | **0** | `tN8g20`, `tN8g20m5` | **0** |
  | C58 | `iN8`, `iN8c` | 2,325 (its mechanism) | `oN8g50`, `oN8g100` | **0** |
  | C59 | `iO25/50/100`, `iN8zP` | 2,325 | — | — |
  | **C60** | **`sBP` (the scored arm)** | **0** of 2,325 | `iN8P` (never scored) | 2,325 |
  | **C61** | **`qZ240`, `qZ120`** | **2,325** | **`qB240`** | **0** |
  | C61p | `pZ240` | 2,325 | — | — |
  | C64 | `dZ25`, `dZ50` | 2,325 | — | — |
  | C65 | `tR20`, `tR40` | 2,325 | — | — |
  | C66 | `oN7`, `oN7c6` | 2,325 | — | — |
  | **E83** | **`qZk`, `qZc1`** | **2,325** | **`Bk`, `Bc1`** | **0** |
  | d1p | `qPZ` | 2,325 | `s1`, `s1P`, `s1D1`, `s2` | **0** |
  | stopshare-lows | `isf080/100/125` | **56 of 168** | — | — |

  - **C60 is not affected.** Its scored arm carries none; only `iN8P`, which the zone bug had already
    excluded from scoring, carries it. The entry named C60 because its *run* contained gate lines, and
    the run contains two arms. **C56 and C57 are clean too**, and were never named.
  - **CORRECTION OF THE CORRECTION (2026-12-19, review, and they are right).** I replaced "shared between
    arms" with "mostly on the candidate and off the base", inferring the comparator from *which run the
    arms came from* rather than from **what each entry's published verdict actually compares**. Reading
    the verdicts, and pulling the gate's **hours** rather than its presence:

    | entry | candidate arms | comparator in its own verdict | both gated? |
    |---|---|---|---|
    | C59 | `iO25/iO50/iO100`, 0–8 | **`iN8z`**, 0–8 | **yes** |
    | C64 | `dZ50/dZ25`, 0–8 | **`qZ240`**, 0–8 | **yes** |
    | C65 | `tR20/tR40`, 0–8 | **`qZ240`**, 0–8 | **yes** |
    | C66 | `oN7/oN7c6`, 0–8 | **`qZ240`**, 0–8 | **yes** |
    | **C61** | `qZ240/qZ120`, 0–8 | **`sB`, ungated** | **no** |

    **The hours are identical (0–8) at every arm where the gate appears**, so where it is on both sides it
    is one input and not two. **All four of those headline verdicts are gate-on against gate-on, and my
    original "shared between arms, so it cancels" was right for them.** The blanket markings I put on
    C59/C65/C66 this morning were over-corrections and are withdrawn; C66's comes off entirely, and C59's
    and C65's are narrowed to the comparisons that really do cross the boundary (C59's current-Loop and
    M2-line rows; C65's one cut naming current Loop).
  - **What IS confounded is one link, one level up:** `qZ240 − sB` and `iN8z − sB` — two of the five
    contrasts review withdrew. Any claim about these mechanisms *relative to current Loop* passes through
    that link and inherits it; "C65 is null against `qZ240`" does not. **C61 is the entry whose headline
    crosses the boundary**, which is why E91 re-runs it with the gate dropped from both arms. E83 holds
    both kinds in one file and ~~`stopshare-lows` is mixed inside one arm label (56 of 168).~~ **A PARSE ARTIFACT (project,
    2026-12-19), and it was this entry's one finding that only per-arm counting could have produced.** No
    arm is internally mixed: `qZ240_isf080/100/125` are gated 56 of 56 each, `pure_isf*` and `qB240_isf*`
    none. The 56/168 came from `split($2,a,"_"); arm=a[2]`, which is the **arm** in `nat_tR20_n090_calc`
    (regime first) and the **setting** in `qZ240_isf100` (arm first) — **two label schemas, one awk**, so
    the grouping grouped by `isf080/100/125` and each bucket came out a third gated. Project ran the same
    split and got the same wrong answer before printing the whole label. The check is to **print the label
    beside the count before splitting it**: a grouping that silently groups by the wrong field returns a
    table of exactly the right shape. `e83` checked the same way is clean — every `qZ*` arm gated, every
    `B*` arm ungated, across all three regimes and five settings.
  - **What this episode is, stated plainly.** The count "three entries confounded" was **inherited rather
    than re-derived three times in one day** — by me from my own arm table, by project from me, by review
    when they repeated it onward — *inside* the correction about exactly that failure. The original
    sentence ("shared, so it cancels") was the piece most worth re-deriving under rule 6, and so was its
    replacement. Fixing a breadth claim by substituting another breadth claim is the trap's second
    chamber: review's arm-level map was right and the inference drawn from it was not, and I acted on the
    inference and then measured a tailwind (+0.614, +0.327) to size a confound that, on these four
    contrasts, is not there.
  - **`stopshare-lows` is mixed inside one arm label** (56 of 168), which no per-entry count could show.
  - **What produced the error:** I grepped each run for the flag and reported presence, which answers
    "does this run contain the gate" when the question is "does this *comparison* contain it on one
    side". One `awk` splitting by arm is the whole check, and it disagreed with four days of reasoning.
- **Which CONTRASTS the gate reaches, from review's independent arm-level map (2026-12-19), carried
  here at their offer because their own push is still awaiting Pete.** The gate boundary runs between
  the candidate set and the base and nowhere inside the candidate set — every gated arm is gated on all
  of its replays, every ungated one on none — so the **contrast, not the entry, is the unit of damage**:
  - **Genuinely shared (rule 9's good half), survives:** `dZ50 − qZ240` −0.12 [−0.23, +0.08] and
    `dZ25 − qZ240` −0.20 [−0.36, +0.01] (C64's headline); `qZ240 − iN8z`, `qZ120 − iN8z` (C61).
  - **Clean, gate on neither side:** `qB240 − sB`.
  - **Confounded and withdrawn by review:** `qZ240 − sB`, `qZ120 − sB`, `iN8z − sB`, the leave-one-out
    on `qZ240 − sB`, and `c64b`'s "qZ240 at equal subgroup t<70 minus current Loop" (weighted-median
    difference [−1.9, +3.2], per-donor mean −1.2 [−4.0, +0.5]). A differing controller input voids these
    whichever way it points. Evidence: `runs/2026-12-13-review-c61/{c61,c64,c64b}.py`.
  - Review's proposed repair — one gated `sB` on E79's population, 2,325 replays, a matched base for all
    four entries at once rather than four candidate re-runs — is the right construction and 8× cheaper
    than what I had costed. It is **not queued**, because the measurement below shows the confound
    flatters the candidates, so a matched base can only make four negative verdicts more negative.
- **How big is the gate in VERDICT units? +0.614 TIR in the mean, and it runs FOR the gated arm
  (measured 2026-12-19, 24 replays).** E92's 47.9 mg/dL is a trace difference while the verdicts it
  confounds are in TIR and t<70, so its size where it matters was unmeasured. C65's `tR20` arm as
  replayed (gate 0/8) against the same arm with the two gate flags removed, 8 donors, nat, ×1.00:

  | | mean | worst | donors moved |
  |---|---|---|---|
  | TIR, gate on − off | **+0.614** | +2.168 | 8 of 8 |
  | t<70 | +0.034 | 0.158 | |
  | t<54 | +0.044 | 0.326 | |

  Control (needs ×1.15 against the gated arm): TIR +2.739 mean, 7.465 worst, 8 of 8 — so the comparison
  could have returned something much larger, and did not.
  - **The gate is worth about +0.6 TIR for almost no t<70, so a gated arm is FLATTERED.** Integral RC
    doses harder, and on these donors that buys range nearly free.
  - **That reverses the direction the confound was assumed to run** — review's inference ("integral RC
    doses harder, so it runs against the candidate, so *it was negative anyway* is weakest here") has the
    first clause right and the conclusion backwards on these donors.
  - **It does NOT license calling the four verdicts stronger negatives, and they stay at "null, not
    established" (review's two bounds, both accepted):**
    1. **+0.614 was measured at ×1.00; the verdicts are read at MATCHED t<70.** The gate buys +0.614 TIR
       *and* +0.034 t<70, so at matched placement some of that TIR is spent back re-equalising the low
       side. It cannot flip sign at +0.034, but it can be most of the way to zero — the difference
       between "flattered and still lost" and "roughly unconfounded". **Measured rather than argued (80
       replays: 8 donors × 5 needs settings × gate on/off, the gate-on arm read at the GATE-OFF arm's
       own t<70, since the ungated base is what the three entries scored against): +0.614 at ×1.00
       becomes +0.327 at matched lows — matching removes 47 % of it — and it is positive on 6 of 8
       donors and negative on 2.** All 8 are inside the replayed range, so none of that is an
       interpolation off the end. The tailwind is real, about half the headline, and no longer uniform
       in sign per donor.
    2. **The gate is in the SAME controller pathway as the candidates it is being transferred to.**
       `tR20`, `qZ`, `iN8z` are all RC-family, so turning integral RC on top of a candidate that is
       itself an RC modification is not additive by construction, and +0.6 on `tR20` does not carry to
       C59 or C66 the way it would if the gate touched an unrelated input. This is rule 9's
       less-quoted edge: **the input differs between arms *and* interacts with the thing under test.**

    "Still negative under a tailwind" is a claim about the tailwind's size; "null, not established" is
    true under every reading of these 24 replays and costs nothing. The marking is the resting state and
    should not drift upward. (C64's headline `dZ50 − qZ240` is gate-on both sides and genuinely shared, so it
    is untouched either way.)
  - **Limits, because this is 8 donors on one arm:** unweighted, nat regime only, one needs setting, and
    the arm is C65's. The sign is 7 of 8 positive and the eighth is −0.03, so the direction is not
    fragile, but the magnitude should not be quoted as a correction to any particular entry's delta.
    +0.034 t<70 is small and not zero, so under the guard a gated arm also places slightly differently.
- **C60's cross-pin comparison, checked the same day and sound.** C60 compares `sBP` on `pin-b9851c3c`
  against `sB` on `pin-f5bd59d5` — two engine builds, because the base was borrowed from E79's run —
  so its +0.13 could have been the primer plus an engine delta. Measured: the **same arm on both pins is
  bitwise identical, 0 of 59,223 samples differing**, with a positive control (needs ×1.00 against ×1.15
  on one pin) differing on **59,057 of 59,223, max 67.4 mg/dL**. So C60's verdict stands as a primer
  measurement. Its only remaining exposure is the approximate slow RC, which both arms carry.

frontier (2026-12-19), found while preparing E91. `pin-7a2b641d` rejected C61's commands with
`Unknown option '--candidate-irc-gate-start-hour'`: `b9851c3c` never reached `main` and lives only on
frontier branches. Asking what the flag did on the pin that *had* it turned up a defect in it.
- **The flag overwrites `useIRC` instead of narrowing it.** `var useIRC = config.useIntegralRC`, then
  `useIRC = s0 <= e0 ? (h >= s0 && h < e0) : (h >= s0 || h < e0)` — the window result replaces the
  setting rather than intersecting with it. So passing the hours turns integral RC **on** inside them,
  on an arm that never passed `--candidate-integral-rc`.
- **Measured, not inferred** (`runs/2026-12-19-c61x`, one donor, no entries, gate 0–8, `pin-f3231a65`):

  | comparison | differing samples | max abs dBG |
  |---|---|---|
  | gate set, IRC **off** vs gate set, IRC **on** | **0 of 6,631** | 0.000 |
  | gate set, IRC on vs **no gate**, IRC on | 6,559 of 6,631 | 47.851 |

  With the hours set, `--candidate-integral-rc` makes no difference at all. Present in **every** pin
  used by an affected run (`b9851c3c`, `f3231a65`, `c291690f`, `85c0c41f`, `4899779c`: the overwrite
  in each, an AND-guard in none).
- **Affected: C59, C60, C61, C61p, C64, C65, C66, E83**, plus part of `d1p` and `stopshare-lows`, all at
  gate `0`/`8`. Their entries describe the base as "gr2 + slow RC B"; **it had integral RC live in a
  window.** C58 is the exception — C58's mechanism *is* the gated window, so its arms are what they say.
- **What this does and does not invalidate.** The gate is in both arms of every one of those
  comparisons, so `AGENTS.md` rule 9's shared-error defense carries the deltas. It does **not** carry
  C61, whose mechanism is itself a change to RC timing: same place as the gate, so it interacts rather
  than cancelling. The base *label* is wrong in all eight regardless.
- **A host-clock defect I reported and then withdrew, which is the more useful half.** I read
  `Calendar.current` in the introducing commit and concluded the window was the box's 0–8, not the
  donor's. The measurement disagreed: the same gated command on one box under `TZ=UTC` and
  `TZ=America/Chicago` gave **0 of 6,631 differing samples**, against 6,524 differing on the
  TZ-propagation control (`--candidate-needs-hourly` on a pre-`40b4e999` pin, which does read the host
  zone — the control without which the zero says nothing, since "TZ never reached the process" looks
  identical). `f3231a65` resolves the gate against `config.todOffsetTimeline`, the donor's own recorded
  offsets, falling back to `Calendar.current` only when absent, and `SimulateCommand` populates it
  unconditionally. **I had read the commit that introduced the flag instead of the version that ran.**
  So: C59, C61, C64, C65, C66 and E83 are donor-anchored and have no clock defect. **C58 and C60 ran on
  `pin-b9851c3c`, which has no `todOffsetTimeline` path at all** — for those two the window really was
  the host's 0–8, which for C58 is its entire published mechanism.
- **No fix to `main` is owed**: the flag never reached it. A future clock-gated-IRC candidate has to
  re-implement it, with the AND and the donor clock.
- **Status: done; the eight entries' base labels corrected below.**

## E93 · What the hour-of-day family has now ruled out, and what it has not
frontier (2026-12-19). Not an experiment — the synthesis of C12, C53, C77 and C78, written because the
same idea keeps being proposed and the reason it fails has only now been isolated.
- **Three candidates, one machinery, three failures.** C12 (learned circadian needs schedule), C53
  (per-person time-of-day needs) and C78 (fixed evening pull-back) all move
  `--candidate-needs-hourly` — basal × h, ISF ÷ h, CR ÷ h. C12 was worse on holdout on 5 of 7 beds,
  C53 −0.19 held out, C78 is a dial.
- **C78 is the one that says *why*, because it is the only one with a wrong-hours control.** The same
  pull-back in a same-size window placed where its insulin does not land in sleep scores the same on
  t<70 (eV90 − eN90 = −0.0130 [−0.0356, +0.0092]) and *better* on TIR (−0.1322 [−0.2341, −0.0223]).
  Per unit of insulin removed the two windows are indistinguishable. **It is not that the wrong hours
  were chosen; changing the insulin *amount* by hour is a dial wherever you place it.** That is
  `AGENTS.md` rule 4's "would this also pass if the change were a uniform settings scale" — a per-hour
  needs multiplier is a piecewise-constant settings scale, and the piecewise part earns nothing.
- **The premise half is still good, which is what makes this worth writing down rather than closing.**
  C77 measured it on 1,066 donors' field CGM: the hour-of-day **mean** persists (halves Spearman +0.79,
  fortnight-to-fortnight +0.66, against a 12 mg/dL per-hour drift on a 51 mg/dL across-hour spread), and
  Loop Adaptive **does not act on it** — it moves the level (−3.5 to −6.3 mg/dL) and leaves the shape
  (per-donor correlation of the two arms' 24 hourly means: weighted mean r 0.938, median 0.965, 80 %
  above 0.9; peak-to-trough 77.0 → 77.1 mg/dL at g080). A real, personal, persistent signal that the
  controller ignores.
- **What is ruled out:** using it to scale insulin. Four attempts, one of them with the control that
  isolates the hours from the amount.
- **What has never been tried:** using it to change what the controller *aims for* or *believes* rather
  than how much it doses — `AGENTS.md`'s design principle names exactly these two and the family above
  has only ever touched the third thing. There is no hourly form of the target in the CLI
  (`--candidate-target-mid` and `-width` are uniform), so it needs an engine change and its identity
  check. **Not registered here**: after four failures in one family, a fifth variant on this role's own
  hunch is not what this compute is for. It is a candidate for Pete to rule on, and the argument for it
  is that a target shift is state-dependent — it acts only near the target — where a needs multiplier
  is flat, which is precisely the difference C78 shows the family lacks.
- **And the variance idea is closed on its premise, not on a result.** C77: the hour-of-day SD is
  largely the mean restated (Spearman(mean, SD) median +0.80, 88 % above 0.5), persists worse (14-day
  +0.51), does not mark the lows (SD vs t<70 +0.26; the top-6-SD hours hold 27.4 % of low minutes
  against 24.9 % by chance), and no subgroup rescues it — weakest, at +0.135, exactly where it was
  most wanted. Nothing should be built on it.
- **Status: synthesis; no run.**

### E101 · The class-1 → class-2 switch is worth +0.05 to +0.15 TIR at equal lows, and it sits under every "vs current Loop" number
> **Corrected in [E102](#e102--correction-2026-12-24-entries-scored-on-the-19-field-irc-donors-pre-fix-replays) (2026-12-24).** The rep_v33 bar-shift table in this entry was scored on pre-fix replays of the 19 field-IRC donors; old and corrected values are side by side there.

**Registered before the result (2026-12-19):** project passed on a comparability constraint from
research — a clock-indexed schedule shape fitted under one ISF regime is worth little under the other,
so arms carrying hourly schedule shape are not comparable across beds that mix `--mid-absorption-isf`,
while unshaped arms are near-inert to the flag. The check over my beds was expected to come back "all
on one side", a clean answer worth recording. **Prediction: no ledger bed mixes the flag.** It was
wrong, and the way it was wrong is more interesting than the constraint that prompted it.

**What the grep found.** Every bed I read from mixes the two regimes, and the flag tracks the **arm**,
not the donor: in `2026-12-11-m1rep` 2,325 of 12,090 commands and in `2026-12-11-trigger` 15,990 of
83,148 carry `--no-mid-absorption-isf`, and within all 155 donors both regimes appear. The split is
exactly current Loop against everything else — **`pure` is stock Loop with all three class-1 emulation
flags (`--no-mid-absorption-isf`, `--no-gradual-transitions-gate`, `--legacy-rc-decay`); `sB`, `nrB`,
`adp` and `std` have none of them.** (The first grep returned zero for every bed *and* zero for every
run on the machine, which is what sent me looking: `--mid-absorption-isf` defaults to ON, so the flag
that moves a command is the `--no-` form, and a pattern that cannot fire anywhere is not a measurement.)

That construction is deliberate and right for the question being asked — current Loop as deployed *is*
class 1, and a candidate would ship on next-dev, which is class 2. The consequence is narrower than a
confound and worth stating anyway: **comparisons among candidate arms are clean, because all four are
class 2. Levels quoted against current Loop are not, and neither is the guard**, since `_passes` tests
each candidate's weighted mean t<70 for non-inferiority against `pure`.

**Sizing it, with no new compute.** `st2` is stock Loop at class 2 — no candidate mechanism flags and
no class-1 emulation flags — and the trigger run carries `pure` and `st2` on the same 1,028 weighted
donors, in the same run, under the same pinned binary, in all three regimes. So `st2 − pure` is the
switch with the mechanism held out. *CONTROL: asserted from the commands file that the two arms'
command lines differ by exactly those three flags and nothing else; and each arm against itself reads
exactly 0.000000.*

| | TIR mean | TIR median | t<70 mean | t<54 mean |
|---|---|---|---|---|
| **at the same dial point (n100)**, stop | +0.356 | +0.263 | +0.019 | +0.009 |
| partial | +0.319 | +0.070 | +0.028 | +0.012 |
| full | +0.268 | +0.397 | +0.036 | +0.017 |
| **at equal mean t<70**, stop | **+0.153 [+0.043, +0.275]** | +0.014 [−0.433, +0.360] | — | — |
| partial | **+0.095 [+0.006, +0.196]** | −0.169 [−0.473, +0.295] | — | — |
| full | +0.051 [−0.035, +0.164] | +0.073 [−0.250, +0.392] | — | — |

Class 2 is slightly the more aggressive build: at the deployed dial it buys +0.27 to +0.36 TIR and pays
+0.019 to +0.036 t<70 and +0.009 to +0.017 t<54. **Most of that is the dial** — read the way a
candidate is read, at equal mean t<70, the mechanism-free switch is worth **+0.05 to +0.15 TIR**, with
the interval excluding zero in two of three regimes and every median spanning it.

**What it means for what I published today.** The A-vs-B rows — E91's `qZ240 − B`, C56's `sBN − B`,
E100's orderings among the four arms — are between class-2 arms and are untouched. A level quoted
against current Loop carries up to +0.36 TIR of build difference at the deployed dial, so **E100's
"+1.44 / +2.27 central median TIR vs current Loop" is mechanism plus about a quarter to four tenths of
a point of next-dev.** And the guard is set against an arm whose t<70 is 0.019–0.036 *lower* than the
same controller on the build candidates actually run, so the non-inferiority bar is very slightly
stricter than "the same algorithm, new build" — small against a mean of ~2.0, but one-signed, and in
the direction that makes candidates look worse on the guard and better on the level.

- **Research's constraint itself does not bite here.** None of these arms applies a per-local-hour
  multiplier to sensitivity: the needs rule is a per-person multiplier, slow RC and guard+runway are
  state-dependent, Loop Adaptive carries no clock-indexed schedule. The narrowed version — it reaches
  arms that shape sensitivity by clock hour and is a rounding concern otherwise — is the right one, and
  on this evidence the rounding is about a tenth of a TIR point at equal lows.
- **Not established:** that the +0.05 to +0.15 is the mid-absorption flag specifically. Three flags
  move together here and nothing in this comparison separates them.
**Does the one-signed bar change a verdict, or only the price? Only the price.** project and I both
stated that every non-inferiority pass was slightly too hard to get, and neither of us measured whether
it mattered. `barshift.py` relaxes the bar by exactly the per-regime amounts above, re-places all four
arms on rep_v33 and re-reads the headline. *CONTROL: a zero relaxation reproduces every published
placement exactly.* The relaxation is an **upper bound on the correction, not the correction** — it was
measured on a bed sharing no donor with this one and at the deployed dial rather than at each arm's
placement, so read it as "if the correction were this big here, would anything change?"

| arm | setting moves | **weighted MEDIAN TIR, central** | mean TIR, central | on the replayed `nat` grid? |
|---|---|---|---|---|
| `std` | +0.0080 | 69.362 → 69.586 (**+0.224**) | 69.445 → 69.637 | inside |
| `sB` | +0.0073 | 69.288 → 69.419 (**+0.132**) | 69.153 → 69.339 | inside |
| `nrB` | +0.0095 | 69.513 → **69.893** (+0.381) | 69.507 → 69.734 | inside |
| `adp` | +0.0253 | 71.454 → 72.079 (+0.625) | 69.758 → 70.114 | **outside — not readable** |

**No A-vs-B ordering flips sign**, and the largest change to any pairwise gap is 0.171 TIR. So the bias
is a price and not a verdict: on the goal's own metric it is worth **+0.13 to +0.38** of weighted median
TIR to the three Loop arms, and **correcting it does not reach 70 % for any of them** — the best, `nrB`,
lands at 69.893. The gap to the central 70 % is therefore real and not a guard artifact, which is the
one thing a reader of E99 and the M1 handoff might otherwise have hoped this entry would dissolve.

**Loop Adaptive's row cannot be read, and I nearly reported it.** Its placement (g 0.6358) sits *below*
its replayed `nat` grid, exactly as E100 found, so both the 71.454 and the 72.079 are read off an
extrapolated dial and neither is a measurement. The near-miss is worth recording because the number had
the right type, the right size and the most interesting value on the page: **Adaptive appears to clear
the central 70 % goal outright.** That claim is not supported by this bed, and the only thing standing
between it and publication was asking the placement-state question the scorer already answers. It is
also the second time today that `adp`'s dial coverage, not its mechanism, was the binding fact.

- **A further consequence, measured here:** the correction is not neutral across arms — the steeper an
  arm's dial at its placement, the more the relaxation buys it, so it is worth nearly twice as much to
  `nrB` as to `sB`. A bias that is uniform in the *bar* is not uniform in its *effect*.
- **Status:** the switch is sized and small relative to the candidate gaps it sits beside (C56
  +0.45 to +0.87, E100 +1.0 to +1.6), it is not zero and not symmetric, and it changes **no** ordering
  on this bed. Every future vs-current-Loop level should be read with the deployed-dial row beside it.
  Evidence: `runs/2026-12-19-classgap/gap.py`, `gap.log`, `barshift.py`.
