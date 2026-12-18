# Lessons — earned

Numbered, newest last. Negative results, method traps, bars changed and why.

**What the body and arm names below mean.** They are `analysis/earned/plant.py` identifiers, used
in tables where the plain description will not fit a column. A claim in prose states the thing
itself; these are for finding the file.

| Name | What it is |
|---|---|
| field | The person's recorded glucose. |
| `E` | The engine's own counterfactual body, reading glucose from the trace's `counter` series and running the engine's low-response trigger. |
| `Rg` | This role's plant replaying the person's recorded disturbance gross, through their deployed controller, with **no low-side mechanism at all**. |
| `Rgl` | `Rg` plus the measured post-crossing low-response kernel (the person's own response to going below 70, fitted from the field). |
| `_kNN` | An added glucose pull of NN/100 per hour toward the person's own level, acting **above** that level. |
| `_jNN` | An added pull of NN/100 per hour **below** that level — and it is *extra*: the code adds it to `_k`, so `k20_j40` is 0.20 above and **0.60** below. Reading this as the total cost 352 replays (lesson 22). |
| `_aNN` | Scales the kernel's amplitude to NN/100 of as-fitted, with its baseline compensation, so the body's mean is preserved. Must be written **last** in a name; the suffix parsers strip from the right. |
| `gr2nNNN` | The insulin-needs dial at ×NN/100 — the arm series every body is swept over, so bodies are compared at matched mean glucose rather than at a shared nominal setting (lesson 24). |

A pull arm needs the kernel present: with no kernel the body has no reference level and raises
`AttributeError: 'Body' object has no attribute 'bg_ref'`, so "the pull without the kernel" is not
a runnable ablation as named.

1. **"Within the person's own range" is a coin flip for a perfect model (2026-12-10).** If a model's
   period is exchangeable with the person's real periods, |model − held| ≤ |early − held| holds for
   about 50% of people, so a pass bar of "≥ 80% of people within their own range" fails a perfect
   model. The individual bar is the gap ratio instead (`c2st.gap_ratio`: median |model − held| ÷
   median |early − held|, 1.0 = as good as another real period), with `share_within` reported
   beside it against its 0.5 reference.

2. **A stand-in controller can't screen body rungs (2026-12-10).** A simplified Loop in Python
   (temp basal, momentum, IOB; later with the person's manual boluses and an autobolus mode), fed
   each pilot person's own measured ICE over their held-out half, missed the field by gap ratios of
   3–17: mean +13 mg/dL, SD +28, t<70 +8 points, at matched total insulin (ratio 1.00). A controller
   that doses differently from the deployed one meets a frozen disturbance that already contains
   the field's rescues and meal timing, and diverges. Body rungs therefore run through LoopEval
   with each donor's deployed config (`earned.plant`, gen.py's `donor_flags`). The stand-in lives
   on in `runs/2026-12-10-earned-harness/` only.
3. **Within-person floor (2026-12-10, pilot, 183 people, halves of ~64 days).** A classifier on day
   windows can't tell a person's early half from their held-out half (AUC 0.515). A single statistic
   separates them at a mean |AUC − 0.5| of about 0.09–0.10. These are the floors for the
   two-sample test.

4. **In closed loop, behavior coupling is the first rung the data forces (2026-12-10; 30 pilot
   donors, held-out last 28 days, deployed config, `runs/2026-12-10-earned-rungs/`).**
   - *Harness:* gross ICE replayed through LoopEval with the person's real entries and boluses (Rg)
     sits within natural variation on the body of the distribution (gap ratios 0.35–0.63, mean
     −0.5 mg/dL) but overstates lows (t<70 +1.45, t<54 +1.2): replay's open low-tail problem
     (TIDEPOOL-221), so low-side rung results are read against Rg as well as the field.
   - *Folding behavior into a net disturbance (R) fails its own replay* (mean −17, t<70 +7): the
     disturbance carries the drop from a bolus Loop never sees, so Loop doses into the meal on top.
     Behavior stays an observed input.
   - *B0–B2 on gross ICE with real behavior crash* (t<70 +11 to +19): the person's boluses land on a
     disturbance with no meals in it. The next mechanism is the coupling of disturbance to the
     person's observed actions, ahead of the higher-order observational statistics.

5. **The low response is the second earned mechanism; symmetric noise is not the third (2026-12-10,
   same bed).** Fitted from ICE in the 2 h after the field's own downward crossings of 70 (taken from
   the step after the crossing: the crossing step holds the fall itself), fired by the model's own
   CGM. B0 + event kernels + low response (B0gel) is within about 1 point of the harness replay on
   lows: t<70 +2.4 / t<54 +1.6 against Rg's +1.45 / +1.2. TIR +1.8, mean −7. Adding symmetric
   Gaussian noise on top fails every time (B1, B2a, and B2r, an AR(1) on the residual after the
   kernels): t<70 +13, because the residual (15-min SD 63 mg/dL/h, phi 0.75 per 5 min) still
   holds the unannounced meals, which are one-signed pulses. The next mechanism is a positive pulse
   process for unannounced rises, with only a small symmetric remainder.

6. **Matching the disturbance's size is not enough: generated noise needs glucose feedback (2026-12-10,
   same bed).** One-signed pulses alone (B3pgel: about 4–9 a day, median 55 mg/dL) overshoot: SD +27,
   t<70 +7.7. The residual after the kernels isn't sensor noise. Its integrated variance grows faster
   than linearly out to 8 h, and the B2r noise matches the field's integrated SD at 5 min, 1 h, 4 h and
   8 h. Yet glucose SD is still +20. The size is right; the coupling is missing. A pull toward the
   person's mean glucose (N −= ge × (BG − mean BG), residual refitted on the exogenous part at each ge)
   closes the SD: ge 0.6/h gives +0.7. The field regression of residual ICE on BG is mixed in sign and
   confounded by dosing, so ge is chosen by closed-loop match (indirect inference), not by regression.

7. **Body sensitivity below ISF_tdd (c × ISF_tdd) is chosen the same way.** Redefining ICE at c
   (velocity + c × insulin term) shrinks the 8 h integrated disturbance by roughly a third to a half
   at c = 0.5. Replay is nearly invariant to c (Rg_c75 ≈ Rg), as it should be. On the kernel rung,
   c = 0.5 puts lows on the field (t<70 +0.1, t<54 +0.2), but the rung is too smooth (TIR +5, SD −7).
   c and ge trade off; neither is identifiable from field regressions alone.

8. **With the feedback, one-signed rises fix the low tail where symmetric noise could not.**
   B3pgel_c50_k40: t<70 −0.2, t<54 0.0, B4 gap 1.01. Symmetric noise at the same c and ge still runs
   t<70 +3.3. The new giveaway is increment kurtosis (84): the fitted rise shape is a 40-min spike,
   because the excess-run detector cuts long absorption into short pulses.
   A pooled smooth shape (gamma, peak 45 min, 3 h) plus the remainder (B3srgel_c50_k40) removes
   that: C2ST 0.979, TIR +1.25, t<70 +0.2, t<54 0.0. Fitting the remainder's AR(1) on the 5-min
   series instead of 15-min means (B3sfgel_c50_k40) restores the fast moves: increment ACF at 15 min
   0.31 against the field's 0.28 (was 0.44). Gap ratios B1 1.48, B2 1.98, B3 1.08, B4 1.38; TIR +1.5,
   t<70 +0.36, t<54 +0.11. Still missing: heavy-tailed increments (kurtosis 0.4 against 2.5) and
   some of their size (SD 5.0 against 6.4).

9. **The staged body is at or past the ice ceiling on most rungs (2026-12-10, 26 pilot donors, held-out
   last 28 days, ice's mu with fitted mealtimes, job 719).** Gap ratios staged B3sfgel_c50_k40 against
   mu: B1 1.32 / 2.06, B2 2.24 / 1.66, B3 1.10 / 1.24, B4 1.54 / 1.46, B5c 2.04 / 1.89; C2ST 0.984 /
   0.972. Outcomes against the field: TIR +0.13 / −1.68, t<70 +0.26 / +0.79, t<54 +0.05 / +0.39. The
   ceiling still wins on increment structure (B2); the staged body's giveaways are the increment tails.
   Neither passes 1.25 everywhere; every model, the replay included (0.965), sits far above the
   field-vs-field C2ST floor (0.515). Caveat: c and ge were chosen on these same donors.

10. **Matching observation is not matching intervention: the parameters that fit the statistics damp
    the response to dosing (2026-12-10, decision panel, 30 donors).** On the arms stock, gr, needs ×0.85
    and ×1.15, and fully automated, the staged body ranks the arms like the replay (Kendall τ 1.0 on
    TIR, 0.8 on t<70; lift signs 4/4 on TIR), but its lifts are 0.2–0.7× the replay's: needs ×0.85
    costs 2.8 TIR against the replay's 10.2; ×1.15 adds 0.56 t<70 against 3.47. Lower body sensitivity
    (c = 0.5) and the glucose pull both shrink the effect of an insulin change. Replay is known to
    overstate change three to five times on the scoreboard, so the truth may lie between; the change
    scoreboard, not the observational battery, has to choose c and ge.

11. **On the change scoreboard, c = 0.5 sizes the low side right and the glucose pull halves the change
    in the middle (2026-12-10, 82 settings edits, 59 people, direction contrast field/predicted, 1 =
    right-sized).** B3sfgel_c50_k40: t<70 0.74 [0.36, 1.52], LBGI 0.81, p2 0.89 — the best low side of
    any tool (replay box 0.62 / 0.58 / 0.51; gross replay Rg 0.22 / 0.23 / 0.34; B0gel at c = 1 0.25).
    t<70 MAE 1.24 against "no change" 1.08 and replay 1.29. But mean 2.34 [1.37, 3.45] and p50 2.57:
    the middle moves about twice as far as predicted. Without c (B3sfgel_k40) the low side overstates
    again (t<70 0.38). So c = 0.5 is supported by interventions as well as by observation. The pull
    (ge) is the damper: any linear pull back to the person's own level shrinks a steady-state shift by
    controller gain / (controller gain + ge). Evidence: `runs/2026-12-10-earned-scoreboard/score.txt`.

12. **The pull splits by side; the scoreboard and the battery choose c = 0.75, pull 0.2 above the person's
    level and 0.6 below (2026-12-11; 30 pilot donors for the battery, 82 edits for the scoreboard,
    direction contrast field/predicted).** A symmetric pull cannot size both ends: at c = 0.5, pull
    0 → 0.4 moves the t<70 contrast 0.32 → 0.74 and the mean contrast 1.28 → 2.34. A pull acting only
    below the person's level keeps the lows (0.75) and frees the middle (1.38), but lets the highs run
    (mean +10, SD +13, B1 gap 2.65): the pull above the level is what holds observed highs down, and
    it is also what damps a settings change in the middle. Insulin acting in proportion to glucose
    (minimal-model bilinear term) is one more pull: everything damps (mean 2.60, t<70 1.73, SD −8);
    rejected. Raising c restores the middle's response, and a strong low-side pull keeps the lows from
    following. B3sfgel_c75_k20_j40: battery t<70 +0.00, SD +0.4, TIR −1.1, gaps B1 1.72, B2 2.10, B3
    1.06, B4 1.51; scoreboard t<70 0.70 [0.34, 1.52], LBGI 0.71, mean 1.58 [0.91, 2.34], p50 1.88
    [0.99, 2.83], the first staged body with every interval covering 1 (replay box: 0.62 / 0.58 /
    1.27 / 1.34). The middle is still understated by about 1.5×. Evidence:
    `runs/2026-12-10-earned-scoreboard/score{2..6}.txt`, `runs/2026-12-10-earned-rungs/{j,j2,m,c75}.log`.

13. **Chosen by the scoreboard, the staged body ranks the policy panel like the replay and sizes the
    low-side lifts as the scoreboard predicts (2026-12-11, 30 pilot donors, held-out last 28 days,
    nine arms: stock, gr, gr2, gr2 + slow RC, gr2 at needs ×0.90 and ×1.10, needs ×0.85 and ×1.15,
    fully automated).** B3sfgel_c75_k20_j40 against gross replay Rg: Kendall τ 0.94 on TIR and 0.93 on
    t<70, lift signs 8/8 on both. TIR lifts are 0.5–1.0× the replay's; t<70 lifts 0.05–0.4×, which is
    what the scoreboard predicts (gross replay overstates t<70 change by about 4.5×, this body by
    about 1.4×). The c = 0.5, pull-0.4 body ranked as well on the five-arm panel but sized every
    lift 0.2–0.7×. So the decision weight sits on the insulin-response parameters (c and the pull),
    which the observational battery barely separates and the scoreboard does. One decision-relevant
    difference: slow RC on gr2 adds TIR on both (+0.8 here, +1.0 replay) but t<70 +0.05 here against
    +0.46 on replay. Evidence: `runs/2026-12-10-earned-panel/p2.log`.

14. **On held-out people, the chosen body keeps its outcomes and loses some distribution fit (2026-12-12;
    59 donors outside the pilot and the scoreboard; c and the pull not re-tuned; each person's last 28
    days held out).** B3sfgel_c75_k20_j40: t<70 +0.13, t<54 +0.17, TIR −0.3, mean +2.0; the share of
    people newly over 4% t<70 is +8.5% (gross replay on the same people: t<70 +2.27, t<54 +2.08, +36%).
    Gap ratios B1 1.80, B2 2.09, B3 1.33, B4 1.74, B5c 1.46 (pilot: 1.72, 2.10, 1.06, 1.51, 1.99);
    C2ST 0.992. The c 0.5 symmetric-pull body is closer on B3 and B4 (1.17, 1.36) but runs t<70 +0.62.
    The scoreboard can't be re-earned the same way: all 82 edits went into choosing c and the pull.
    One donor (i101) has no fit data before its window and is left out.
    Evidence: `runs/2026-12-10-earned-rungs/ho60/`.

15. **The held-out B4 gap is day-to-day persistence, not spread, and a random level per day does not
    supply it (2026-12-12, simbox job 728).** Median day-to-day SD of the daily mean: field 16.5, body
    16.8 (held-out), so the spread is right. Lag-1 correlation of daily means: field 0.18 (pilot
    0.21), body −0.08 (0.02). A per-day level (`_d`) with spread fitted beyond within-day variation
    (2-hour blocks shuffled across days) and its fitted day-to-day AR(1) (0.16–0.45) leaves that
    correlation unchanged. It moves B4 1.74 → 1.64 (held-out) and 1.51 → 1.26 (pilot), worsens pilot B3
    1.06 → 1.21 and leaves the scoreboard unchanged, so it is not earned. The persistence the field
    shows is slower than a day (needs drifting over weeks) and is the next B4 candidate.
    Evidence: `runs/2026-12-10-earned-rungs/box/`, `runs/2026-12-10-earned-scoreboard/box/score728.txt`.

16. **Ablation on held-out people: every part of the chosen body is still needed (2026-12-12, 59
    donors, simbox job 729; median model − field, share newly over 4% t<70).**

    | Dropped | TIR | t<70 | t<54 | new >4% | main gap |
    |---|---|---|---|---|---|
    | none (B3sfgel_c75_k20_j40) | −0.3 | +0.13 | +0.17 | 8.5% | B4 1.74 |
    | event kernels at real entries and boluses | −4.5 | +0.39 | +0.58 | 17% | clock hour 2.74 |
    | smooth unannounced rises (B2 remainder only) | −7.1 | +2.15 | +1.52 | 36% | B1 2.09 |
    | the pull (above and below) | −14.6 | +12.7 | +8.7 | 63% | B1 4.42, SD +22 |
    | reduced sensitivity (c 1) | −1.8 | +1.57 | +0.79 | 27% | B2 2.65 |

    Each part keeps the low tail or the clock-hour profile in place. Two drops lower B4 (no kernels
    1.50, no rises 1.31): the between-person and day-to-day spread is partly made by the parts that
    fix the outcomes, so B4 needs its own mechanism, not a trade. Evidence: `runs/2026-12-10-earned-rungs/box/ho/`.

17. **The field's day-to-day persistence is made in its closed loop, not supplied by a slow input, and
    three slow mechanisms fail to earn it (2026-12-12; simbox jobs 728, 730, 731; 59 held-out and 30
    pilot donors).** Lag-1 correlation of daily mean glucose over the 28 held-out days: field 0.18
    (pilot 0.21), its previous 28 days 0.18, gross replay 0.13; every generated body −0.10 to 0.02.
    Tried, each fitted per person: a random level per day (`_d`), a slow drift of needs (`_w`, AR(1)
    0.9/day, 12% of daily-mean variance from the pooled ACF of the net disturbance), and a drifting
    pull reference (`_v` 15%, `_u` 40% of daily-mean glucose variance). None moves the body's
    correlation (all ≤ 0.02, also in the model's own logged disturbance). Held-out t<70 worsens to
    +0.31 (`_d`), +0.68 (`_w`) and +0.79 / +1.21 (`_v` / `_u`); the scoreboard doesn't move. A
    simulation of 28-day windows shows why. A sample lag-1 correlation of 0.18 needs about 40% of the
    daily-mean variance in a component that persists for weeks (AR 0.9). The net disturbance has only
    about 10% that slow over its whole record (ACF ~0.07 at lags 4–8). So the field's glucose persists
    more than its disturbance: behavior, or settings that fit some weeks worse than others. That is
    for a behavior rung, not the body. All four options are removed from the code.
    Evidence: `runs/2026-12-10-earned-rungs/box/`, `runs/2026-12-10-earned-scoreboard/box/score73{0,1}.txt`.

18. **Dose ladder, rungs 1–5: a settings-free dose earns the insulin-on-board term, and its verdict
    against gr2 is set by the disturbance, not by the body's low side (2026-12-12; simbox jobs 732,
    739–743; 59 held-out and 29 pilot donors; TIR lift over gr2 on the needs dial at matched mean t<70).**
    `earned.dose` reads only pre-window TDD, glucose and the pump's limits (ISF_T = 688/TDD^0.74).

    | Rung (best gains) | Staged body c 0.75 | Staged c 1.0 | Gross replay (Rg) |
    |---|---|---|---|
    | 1 one rate | −18.3 | | −44.6 |
    | 2 + glucose level | −5.6 | | below gr2's t<70 range |
    | 3 + trend (30 min) | −3.8 | | below range |
    | 4 + insulin on board above background | **+0.1** (new >4% 3%) | −0.8 | −15; strong gains off range |
    | 5 + entered carbs on board | −1.2 | | −15 |

    Rung 5 does not earn its place on either body. Rung 4's best gains are still at the grid's edge
    (g 1.4, kg 6/h) on the staged body. Which body to believe decides the rung, so the difference was
    taken apart at c 1.0 (rung 4 vs gr2, held-out): staged body −0.8 to −1.1; without the low-only
    pull −1.0 to −1.7; without any pull −3.1 (gr2 itself then at 17–24% t<70). The recorded
    disturbance with the staged low response added (`Rgl`) −10.2; with the pulls too (`Rgl_k20_j40`,
    which double-counts regulation already in the record, gr2 at 0.5–1.2% t<70) −5.2 to −6.7. Sensitivity
    and the low side move rung 4 by a few points; swapping the generated disturbance for the recorded one
    moves it by 5–10. Something in the recorded disturbance that the generated one lacks — not yet
    identified; its timing by clock hour and its day-to-day persistence (lesson 17) are the first suspects,
    both things gr2's schedules can use and rung 4 cannot — decides the dose ladder. By this role's rule
    that is the next body rung's target: a statistic whose gap changes how dosing policies rank. A rung
    is not counted earned on the staged body until it is. Evidence: `runs/2026-12-12-earned-dose/`
    (`score.py`, `box/outcomes.csv`).

19. **On the engine's field-calibrated replay, the settings-free dose sits ~2.5 TIR behind gr2 at matched t<70, and
    insulin on board adds nothing over trend (2026-12-14; simbox job 744; rep_v33, 155 donors, trigger body, engine
    a6d41c4b, frontier's M1 per-donor commands; weighted weight_cal_dev, 145 donors).** Lift over gr2's needs dial
    (×0.85–1.15) at matched weighted t<70: rung 3 (trend) −2.35; rung 4 (+ insulin on board) −2.38 to −2.70 over its
    gains (−3.00 at the gentlest). Newly over 4% t<70: 5–7%, as gr2 at the same t<70 (6–7%); t<54 about 0.05 higher than
    gr2's at matched t<70. By stratum the gap grows with control: core −1.5 to −2.1, targeted −3.1 to −3.3; baseline TIR
    60–70 −0.2 to −1.1, 70–80 −3.1 to −3.8, 80+ −5.9 to −6.6. Below 60 the rungs run past gr2's dial (more insulin, more
    lows); no matched comparison. So on primary evidence rung 4 does not earn its place over rung 3, and the ladder as a
    whole loses most for the people already well controlled — where gr2's per-person settings carry information a
    TDD-scaled rule lacks. Both earned bodies misjudged this: the staged body put rung 4 at +0.1 (lesson 18), and the
    plant's gross replay Rg at about −15. Rg is not a faithful stand-in for the engine's replay; the R rung must be
    checked against it before it serves as a reference again. Evidence: `runs/2026-12-14-earned-dose-rep/` (`mk.py`,
    `score.py`, `stats/`).

20. **The plant's replay rung is not a faithful stand-in for the engine's replay, and the gap is the low tail
    at a matched centre, not a shifted centre (2026-12-16; simbox job 806; ice_v32, 86 of 88 donors complete,
    engine pin-a6d41c4b, both legs scored on the same clean field steps).** Same pool, window, donor set,
    controller flags, arms and engine binary; the only difference is the body — `Rg` (the plant's gross replay
    of the recorded disturbance) against `E` (no external plant: the engine's own counterfactual body). On
    gr2's needs dial, mean over people:

    | Needs | E: TIR / t<70 / t<54 / mean | Rg: TIR / t<70 / t<54 / mean |
    |---|---|---|
    | ×0.85 | 68.00 / 1.51 / 0.22 / 161 | 62.06 / 2.78 / 1.70 / 169 |
    | ×1.00 | 72.61 / 1.97 / 0.34 / 152 | 69.60 / 4.31 / 2.35 / 152 |
    | ×1.15 | 76.26 / 2.45 / 0.50 / 145 | 71.57 / 8.37 / 4.51 / 139 |

    **At ×1.00 the two bodies agree on mean glucose to 0.03 mg/dL (152.12 against 152.09) while the plant runs
    2.2× the time below 70 and 7× the time below 54.** Per person the mean-glucose divergence is unbiased
    (mean +0.03, SD 6.74) and the plant still reads +2.34 t<70 (median +1.74), lower TIR for 88% of people
    (median −2.3, tail to −13). So the plant is not running low; its distribution is too wide at the bottom at
    the same centre. That is the next body rung's target by this role's rule, and it is a statistic the ladder
    scored against without ever measuring.

    Two consequences. **The engine leg reproduces job 744 in a different bed** — lift over its own dial −2.69 to
    −3.14 against job 744's −2.35 to −3.00 — so lesson 19's verdict stands on a second pool, flag set and
    scorer. And **the plant's dial itself sits at t<70 2.78–8.37 against the engine's 1.51–2.45**, so every
    matched comparison taken on that body was made at two to four times the engine's low exposure; lesson 18's
    Rg column is a comparison between arms at a low exposure the field never ran, not a therapy number. The
    per-person form of this is the admission criterion in AGENTS.md (plant low-side fidelity): here
    |mean-glucose divergence| correlates **+0.62** with excess t<70, against ice's independently measured +0.64
    on a different body and substrate. **Scoring both legs on the same instants was necessary, not hygiene:**
    the engine's counter series skips cycles the plant fills (2,263 of one donor's clean field steps against
    2,960), and scoring each leg on its own samples moved TIR by 1.6 — the size of the effects being read.
    **The anatomy says the plant does not fail to avoid lows, it fails to end them** (same 86 people, gr2 ×1.00,
    shared grid): the median is the engine body's to 0.24 mg/dL (141.93 against 142.17) and p25 is within 1.6, but
    p5 runs 9.7 lower and **p2 16.6 lower (58.69 against 75.27)**. Episodes below 70 start at nearly the same rate
    (1.09 a day against 0.97, +12%) and then **last 2.1× as long (median 26.9 min against 12.6) and go 6.5 mg/dL
    deeper (median nadir 55.3 against 61.8), with 2.2× the episodes reaching below 54** (0.47 a day against 0.21).
    A body that entered lows too often would be a disturbance or volatility fault; one that enters them at the
    field's rate and cannot climb out is a missing low-side defense, which is a named mechanism and the thing the
    plain `Rg` rung lacks. That is the prediction job 811 tests by adding the kernel and the pulls back.
    Evidence: `runs/2026-12-16-earned-rvse/` (`rv.py`, `an.py`, `tail.py`, `paired.csv`, `shape.csv`,
    `episodes.csv`).

21. **The plant's low response closes half the duration gap and overshoots the field from 45 min on; the gap
    left at the start of an episode is the body's descent into it, not the defense's timing (2026-12-16; simbox job 811; identical commands to job 806, 86
    donors, engine pin-a6d41c4b, shared grid; bands registered before the job ran, `REGISTERED.md`).** Adding
    the kernel (`Rgl`) and then the glucose-level pulls (`Rgl_k20_j40`) to the gross replay, against the
    registered bar on median episode duration below 70 (excess to close 26.89 − 12.59 = 14.30 min):

    | Body | Episodes/day | Median duration | Median nadir | Below 54/day | Verdict |
    |---|---|---|---|---|---|
    | `E` engine replay | 0.97 | 12.59 | 61.84 | 0.21 | reference |
    | `Rg` no defense | 1.09 | 26.89 | 55.29 | 0.47 | not closed (0%) |
    | `Rgl` + kernel | 0.96 | 19.88 | 57.10 | 0.37 | **partial (49%)**, nadir and below-54 still failing |
    | `Rgl_k20_j40` + pulls | **0.34** | 15.89 | 54.92 | 0.13 | **partial (77%) — but see below** |

    **The pulls' apparent closure is not closure.** Episode count falls from 0.96 to 0.34 a day, 65% off the
    engine body's 0.97 and past the registered 25% tripwire, so it is reported as a different finding: the pulls
    do not end lows, they prevent them. At gr2 ×1.00 that body runs t<70 0.62 against the engine's 1.97 and p2
    93.4 against 75.3, with SD 42.7 against 50.9 — a body that has lost the field's variance, not one that has
    gained its defense.

    **The engine's replay body is the field here, which is what makes the rest a claim about reality.** Field
    against `E`, P(still below 70) at 5/30/60/180 min after onset: **69.8 / 26.1 / 13.5 / 7.7 against
    70.7 / 26.4 / 13.4 / 7.2**, median BG 66/85/104/119 against 66/85/106/126.

    **The overshoot is late and real; the early residual is not the defense's timing — it is the descent.**
    `Rgl` still has 77.1% below 70 at 5 min and 51.5% at 15 against the field's 69.8 and 45.5, then passes the
    field and keeps going: median BG **121 at 60 min and 141 at 180 against the field's 104 and 119**. The
    overshoot is the kernel delivering too much — the fitted +37.0 mg/dL/h over 0–60 min sits 1.36× above the
    +27.2 of the untreated episodes it fires into nine times in ten (`bimod.py`: the field's response is a mean
    over a 1:9 mixture, the treated 1.79× the untreated early). **But the early gap is momentum carried into the
    crossing, not a defense that arrives late** (`descent.py`, 9,154 onsets). BG change over the 30 min *before*
    each crossing of 70: field **−40.6**, engine body −41.6, `Rg` −50.3, `Rgl` **−56.4**; descents steeper than
    40 mg/dL on 38.8% of field onsets, 39.8% of the engine body's, 48.0% of `Rg`'s, **54.1% of `Rgl`'s**; BG at
    5 min past the crossing 67.0 / 67.5 / 61.9 / 61.6. **This body falls into its lows about 35% faster than the
    field and from higher**, so it undershoots over the next 5–10 min whatever the defense does and whenever it
    arrives. And the kernel makes the descent *steeper*, because `earned.fit` takes the kernel's mean
    contribution back out of the baseline to preserve the overall mean: the term that defends lows also lowers
    the disturbance everywhere between them. That is a property of this construction, not of the kernel's shape.
    Two corrections recorded against my own reading: the pre-registered rule ("early residual implicates
    magnitude, late implicates the negative phase") admitted no third option, and the first reading I published
    from it — "too slow and too strong" — was half wrong. **Too strong stands; too slow does not.** The next
    statistic for this rung is the descent rate into a low, not the response's timing.

    **No plant body yet substitutes for engine replay on a dosing verdict.** The one scoreable dose arm on
    `Rgl` lifts **−10.31** against `E`'s −3.14 at matched t<70, so lesson 20's warning stands for the kernel
    body too. Evidence: `runs/2026-12-16-earned-rvse/` (`rv.py`, `tail.py`, `surv.py`, `verdict.py`,
    `REGISTERED.md`, `episodes.csv`, `survival.csv`, `profile.csv`).

22. **The body's extra lows are a missing brake in the 70–90 band on a fast fall, not a wider increment
    distribution and not a weak response after the crossing (2026-12-16; job 811's logs, 86 donors, gr2 ×1.00,
    shared grid; `incr.py`, `brake.py`).** Lesson 21's descent finding localizes to one cell.

    **It is not general volatility.** The 30-min BG change over every clean step, 422,501 spans, is the field's
    on every body: SD 26.5 field / 26.6 `E` / 26.8 `Rg` / 27.8 `Rgl`; p1 −70.0 / −70.4 / −69.5 / −70.1; share
    below −40 mg/dL 5.78% / 5.76% / 5.74% / 5.94%. A body whose falls were larger would show here and does not.

    **It is a conditional failure, and the condition is "already falling fast, now in 70–90".** Mean next-30-min
    BG change given the previous 30 min fell ≥ 30 mg/dL:

    | Current BG | field | `E` | `Rg` | `Rgl` |
    |---|---|---|---|---|
    | 70–90 | **+10.6** | +10.6 | **+4.6** | +7.6 |
    | 90–110 | −1.6 | −1.6 | −2.9 | −3.1 |
    | 110–140 | −10.3 | −11.1 | −11.6 | −11.8 |
    | 140–180 | −18.7 | −18.9 | −19.3 | −19.1 |
    | 180–250 | −28.7 | −28.9 | −29.0 | −28.6 |

    Above 90 the four agree within about 1 mg/dL per half hour. In 70–90 on a fast fall **the field and the
    engine body arrest and reverse it — identically, +10.6 and +10.6 — while the plant manages +4.6**, under half
    the brake; the post-crossing kernel fills about half of what is missing (+7.6).

    **Those are approach states only.** The first version of this measurement counted any state in 70–90,
    which includes glucose coming back *up* after a crossing — where the post-crossing kernel is already firing,
    so a post-crossing term could fill a cell meant to measure the approach. Excluding states that were below 70
    in the previous 2 h moves the cell from +10.9 / +5.5 / +9.1 to +10.6 / +4.6 / +7.6 and makes the field and
    the engine body agree exactly. That the kernel still lifts the *approach* cell at all is the mean-preserving
    baseline offset of lesson 21 acting in reverse, not a defense reaching backwards in time.

    **It is not a level artifact either** — the test ice's generator work prompted, run here on my own body.
    Restricting to donors whose plant mean glucose is within 2 mg/dL of their field mean (n = 27) leaves the
    undefended body's deficit intact: field +13.3, `E` +12.4, `Rg` **+9.0**; within 5 mg/dL (n = 51) +10.6 /
    +10.2 / **+7.0**. The deficit is 3 to 6 mg/dL per half hour in every stratum, so it is not displacement of
    the operating level showing up as a defense fault — which is what the same binning found on ice's generator,
    where at matched level the low excess fell to +0.07 t<70.

    **The force is not missing from this body — it is displaced.** Above 90 the plain replay rung carries 96%
    of the field's restoring slope (−0.221 against −0.230 mg/dL of next-30-min change per mg/dL of current BG,
    bands 90–250) and at 180–250 it is slightly stronger (−29.0 against −28.7); the whole deficit is the bottom
    band. That arm has no glucose-feedback term at all, so it cannot be generating that force: it is replaying
    **measured ICE, which already contains the person's own glucose effectiveness at the times it happened**.
    The regulation is inherited from the record rather than modeled, which predicts exactly this failure — as
    the model's trajectory leaves the field's, an inherited response lands at the wrong moments, and it bites
    hardest at the bottom where the response is largest and most state-dependent. So the repair is to make the
    regulation a function of the **model's own state** rather than the record's clock, which is what the `_k`
    and `_j` pulls are for and why the plain replay rung looks respectable above 90 without them.
    (ice's generator fails the same cell with the opposite anatomy: its restoring slope is −0.15 against its
    field's −0.29 across *every* band, from a term, glucose effectiveness, that is absent — `ge_sg = 0`.)

    **The pulls as currently set are 2.3× too strong, which is why they prevented lows instead of ending them.**
    Same cell, same states: `Rgl_k20_j40` gives **+24.0** at 70–90 against the field's +10.6, **+11.4** at 90–110
    against the field's −1.6, and −2.2 at 110–140 against −10.3 — a restoring force that is wrong in strength
    and in extent, and the direct explanation of its 65% drop in episode count. Interpolating between `Rgl`
    (+7.6) and `Rgl_k20_j40` (+24.0) puts the strength that would match the field near **a fifth** of `k20_j40`.
    That is the next rung's target: the smallest state-dependent pull that reaches +10.6 at 70–90 while leaving
    110–250 unchanged, with the ablation beside it — if the pull earns its place, the post-crossing kernel may
    not (simbox job 812).

    Evidence: `runs/2026-12-16-earned-rvse/` (`incr.py`, `brake.py`, `descent.py`).

23. **The brake must act below the person's own level only — an above-level pull damages the bands the body
    already gets right; and three claims I wrote into a job header about my own plant were wrong, at a cost of
    352 of 528 replays (2026-12-16, simbox job 812).**

    **Shape before strength.** Fast-fall cell by band, with the pull strengths that exist:

    | body | 70–90 | 90–110 | 110–140 |
    |---|---|---|---|
    | field | **+10.6** | **−1.6** | **−10.3** |
    | `Rgl` (no pull) | +7.6 | −3.1 | −11.8 |
    | `Rgl_k10_j10` (0.10 above / 0.20 below) | +15.3 | +3.0 | **−8.5** |
    | `Rgl_k10_j20` (0.10 / 0.30) | +16.6 | +6.1 | **−6.8** |
    | `Rgl_k20_j40` (0.20 / 0.60) | +24.0 | +11.4 | **−2.2** |

    The plain rung is already right at 110–140 (−11.8 against −10.3) because that force is **inherited from the
    measured ICE** (lesson 22). Every above-level pull therefore spends accuracy it already had: ge = 0.10 moves
    that band to −8.5, ge = 0.20 to −2.2. So the mechanism to add is **below-level only** (`_j` with ge = 0),
    which is also the physiologically honest shape — counter-regulation is a response to being low, not a
    constant restoring force.

    **Bracketed (job 813, 352/352 replays, j-only: ge = 0, pull only below the person's own level):**

    | fast-fall cell | field | engine | `Rgl` | `j05` | `j08` | `j10` | `j12` |
    |---|---|---|---|---|---|---|---|
    | 70–90 | **+10.6** | +10.6 | +7.6 | **+10.2** | +11.2 | +11.9 | +13.7 |
    | 90–110 | **−1.6** | −1.6 | −3.1 | **−1.1** | −0.2 | +0.5 | +1.3 |
    | 180–250 | −28.7 | −28.9 | −28.6 | −28.8 | −28.7 | −28.4 | −28.8 |

    **A pull of 0.05/h below the person's own level matches the field on both failing cells and leaves the
    inherited bands alone** — the 180–250 row moves by 0.2 mg/dL across the whole series, which is what a
    below-level term should do. That is a far smaller mechanism than the one in use: `k20_j40` runs 0.20 above
    and 0.60 below.

    **The tripwire is already live, though.** The count of fast-fall observations in 70–90 falls across the
    series — field 2,510, `Rgl` 2,293, `j05` 2,108, `j12` 1,972 — so even at 0.05/h the brake is removing some
    approaches rather than only arresting them. Whether that stays inside the registered 25% band on episode
    count is what job 814 is for; `k20_j40` failed it at 65%.

    **And the harness lesson, which is the one that cost something.** The job header asserted three things about
    `analysis/earned/plant.py` — a file this role owns — without reading it:
    - *"k alone needs no low-response kernel"*: false. The whole pull block sits inside `if self.lowresp:`, and
      `bg_ref` is only set there, so `Rg_k05` crashes on `AttributeError: 'Body' object has no attribute
      'bg_ref'`. **The registered ablation "pull without the kernel" cannot be run as named**; separating them
      is a code change, not an arm.
    - *`_j` is the below-level pull*: half false. `self.ge_lo += self.ge`, so `_j` is the **extra** pull below,
      and `k20_j40` means 0.20 above / **0.60** below, not 0.40.
    - *k is a free dial*: false. The residual AR(1) is refitted per ge on a grid, `GE_GRID = (0.1 … 0.8)`, so
      `k05` dies on `KeyError: 'res_k5'`. (ge = 0 with ge_lo > 0 is fine — the refit is skipped — which is what
      makes the j-only arms runnable today.)

    Four bodies failed for all 88 donors: 352 of 528 replays. **The guard is the one from AGENTS.md that I had
    just quoted to a peer** — a claim about why a number came out that way is a claim about a code path, and the
    code path is cheaper to read than the number is to produce. `grep -n "ge_lo\|bg_ref\|GE_GRID" plant.py` is
    three lines of output and answers all three. The cost was small only because the arms failed loudly; the
    `_j`-adds-to-`_k` error would have been silent, and I would have reported a strength of 0.40 for a term
    running at 0.60.

24. **The below-level brake earns its place on the level statistics and not on episode duration — and reading it
    at each body's own ×1.00 hides half of that, because the brake spends part of its benefit as a level shift
    (2026-12-16, simbox job 814, 1,936 replays, 0 failed, engine `pin-a6d41c4b`).**

    **Read at each body's own ×1.00 the brake looks like a lows-only fix**: t<70 3.00 → 2.24 and t<54 1.54 →
    1.12 from `Rgl` to `Rgl_j08`, with TIR almost still (69.32 → 69.76) — and mean glucose rising 155.61 →
    157.46. **Interpolating each body's needs dial to the engine body's own mean glucose (152.09) tells a
    different story:**

    | body | TIR | t<70 | t<54 | needs setting to get there |
    |---|---|---|---|---|
    | engine replay (`E`, the target) | 72.61 | 1.97 | 0.34 | ×1.000 |
    | `Rg` (no low machinery) | 69.61 | 4.32 | 2.36 | ×1.000 |
    | `Rgl` (kernel only) | 70.59 | 3.54 | 1.77 | ×1.043 |
    | `Rgl_j05` | 71.45 | 3.14 | 1.54 | ×1.058 |
    | **`Rgl_j08`** | **71.93** | **2.93** | **1.40** | ×1.067 |
    | `Rgl_k20_j40` | 76.92 | 1.03 | 0.40 | ×1.129 |

    At matched level the brake closes **58% of the t<70 gap, 41% of the t<54 gap and 77% of the TIR gap** that
    the plain replay rung carries against engine replay — against 33%, 20% and 33% for the kernel alone. The
    `k20_j40` row is the warning beside it: at matched level it does not merely close the gap, it **overshoots
    TIR by 4.3 points above the body it is trying to match**.

    **That overshoot is a collapse of the glucose distribution's width, and the measure most people would reach
    for cannot see it.** Per person at each body's own ×1.00, against the field:

    | body | level SD | level CV | level IQR | p5 | **30-min increment SD** |
    |---|---|---|---|---|---|
    | field | 51.10 | 33.38 | 66.62 | 85.3 | 26.48 |
    | engine replay | 50.92 (0.996) | 33.20 (0.994) | 65.86 (0.989) | 85.7 | 26.59 (1.00) |
    | `Rg` | 56.46 (1.105) | 36.87 (1.104) | 69.77 | 76.0 | 26.77 (1.01) |
    | `Rgl_j08` | 54.68 (1.070) | 34.46 (1.032) | 67.68 (1.016) | 87.2 | 27.50 (1.04) |
    | `Rgl_k20_j40` | **42.69 (0.835)** | **26.60 (0.797)** | **49.67 (0.745)** | **106.6** | **26.34 (0.99)** |

    The strong pull holds its **increment** SD at the field's (0.99×) while its **level** CV falls to 0.80× and
    its IQR to 0.75×: it suppresses multi-hour excursion amplitude and leaves five-minute noise alone. **An
    increment-SD or steep-fall-share variance check passes it** — the measure says 0.99 and 0.98 — so the guard
    against a variance-suppressing mechanism has to be on the **level** distribution, not on increments.
    **State it as SD and IQR in mg/dL, with CV only on a level-matched body** (ice's refinement, measured on its
    own: an arm reads CV 1.034, essentially the field's, purely because SD *and* mean are both low — 45.29 over
    132.1 against 49.06 over 145.8 — so its SD ratio is 0.925 and its CV ratio 1.034, eleven points apart). A
    normalized statistic divides out exactly the quantity under repair; the two agree here only because this
    body is level-matched by construction (152.12 against 152.09), and that agreement is what makes CV look
    universal. What a controller feels is mg/dL, not a ratio to a mean it does not know. The brake moves the level spread the right way as a side benefit: SD 1.105 → 1.070, CV 1.104 →
    1.032, IQR 1.047 → 1.016, p5 76.0 → 87.2 against the field's 85.3. And engine replay matching the field's
    spread to within 1% on every one of these is a further reason to treat it as the proxy (`lvl.py`).

    **Split by group, every ratio holds to within 0.02** — engine replay SD/CV/IQR 1.002 / 0.997 / 0.995 on the
    58 later donors and 0.985 / 0.990 / 0.975 on the 30 pilot; `Rgl_j08` 1.077 / 1.032 / 1.021 against 1.055 /
    1.033 / 1.006; the strong pull 0.843 / 0.799 / 0.750 against 0.820 / 0.792 / 0.737. **What that split is and
    is not:** for engine replay nothing is fitted to anyone, so it is a consistency check across subgroups, not
    a leakage check, and it is the stronger reading for exactly that reason. For the staged bodies it is
    **neither** — their per-person parameters are fitted per person, but the pull *strength* was chosen on the
    pooled 86, so the later donors are not held out from that choice. A clean holdout for a strength needs
    people whose outcomes were not in the bracket; say which of the three a split is before quoting it.

    **It does not close the duration gap.** On the axes registered before job 811: median episode duration
    19.71 min for `j05` (50.2% of the excess closed) against `Rgl`'s 19.88 (49.0%) — i.e. **nothing beyond the
    kernel** — nadir 56.9 against the 59.8 bar, episodes below 54 0.33/day against 0.32. Episode count 0.83 and
    0.77 per day against the engine's 0.97 is −14% and −20%, inside the registered 25% tripwire that `k20_j40`
    failed at −65%. The p2 tail is where the gain is clearest: per person against engine replay, p2 runs −16.58
    (`Rg`) → −8.31 (`Rgl`) → −5.24 (`j05`) → **−3.31** (`j08`).

    **So the statistic I chose had leverage on the level statistics and almost none on the one it was derived
    from.** The brake cell now matches the field (+10.2 against +10.6) and the median low still lasts 20 minutes
    against 12.6. A statistic can be the top failing one, be fixed exactly, and not move the outcome it was
    supposed to explain — which is the case for choosing the next rung by **decision weight × gap** rather than
    by the classifier's top feature, and for scoring every rung on the registered axes rather than on the
    statistic that motivated it.

    **Reading rule this establishes for the body ladder: compare bodies at matched mean glucose, by
    interpolating each one's own needs dial, never at a shared nominal setting** (`matched.py`). A mechanism
    that changes the body's operating level otherwise gets credit, or blame, for the level shift.

25. **The kernel's amplitude is not the lever: over a 2× range it moves the late overshoot by 16 mg/dL and the
    episode duration by 2.6 min of a 14.3 min gap, in opposite directions — so no amplitude fixes both, and this
    role stops testing amplitudes (2026-12-16, simbox job 815, 264 replays, 0 failed; registered before
    running).**

    Job 814 left two failures standing together: median episode 21.1 min against engine replay's 12.6, and a
    late overshoot — median BG 60 min after onset 121.0 against the field's 104.0. An overshoot that size is
    what an over-delivered response looks like, and the kernel was fitted with **no brake present**, so the two
    now double-count the restoring force below the person's level. The knob (`_aNN`, scaling the kernel *and*
    its baseline compensation together so the body's mean is preserved; verified a no-op at `a100` by
    bit-identical traces, **88 of 88 donors**) tests it. The check is the general one worth keeping: **a knob
    must be verified to do nothing at its null setting before any of its other settings mean anything**, and it
    costs one arm (ice's formulation of a check this role ran).

    | amplitude | median BG at 60 min | median episode | P(<70) at 30 min | episodes/day |
    |---|---|---|---|---|
    | field | **104.0** | — | **26.1** | — |
    | engine replay | 105.6 | **12.59** | 26.4 | 0.97 |
    | ×0.6 | **110.6** | 23.42 | 31.9 | 0.79 |
    | ×0.8 | 115.5 | 21.88 | **27.7** | 0.78 |
    | ×1.0 (as fitted) | 121.0 | 21.09 | 29.7 | 0.77 |
    | ×1.2 | 126.5 | 20.80 | 35.2 | 0.76 |

    **The registered falsifier fired.** Halving the kernel nearly closes the overshoot (121.0 → 110.6 against
    104.0) and makes the median episode **worse** (21.09 → 23.42); raising it shortens the episode by 0.3 min and
    costs 5.5 mg/dL more overshoot. The whole 2× range buys 18% of the duration gap. So the kernel's **size** is
    not what is wrong with it.

    **What remains, and the honest bound on it.** Two candidates: the response's **shape** in time, and its
    **trigger**. Lesson 21 withdrew latency as the explanation of the early gap — the field's own response timing
    is reproduced, and the early deficit was the body's faster descent. But the amplitude trade says more mass
    shortens lows *and* overshoots, which is what a response distributed too late looks like: the same mass
    delivered earlier would shorten the low without the late excess. **That is a hypothesis with a mechanism and
    no measurement**, and it is a different argument from the withdrawn one — not that the field responds
    earlier than the model, but that a body arriving at the crossing 35% faster (lesson 21) needs its response
    earlier relative to its own state, from the same measured kernel. It is not tested here and must not be
    cited as though it were.

26. **The level-spread statistic discriminates — the faithful floor on it is ±0.04 per person — and read against
    that floor the staged body fails it in the direction opposite to the one this role retired: its glucose
    spread is too WIDE, by about twice the floor's dispersion (2026-12-17, 86 people, `lvlfloor.py`).**

    Lesson 24 reported cohort means of per-person means: the staged body with the brake at 0.08/h below the
    person's own level reads SD 1.070 of the field's and the strong pull 0.835, and called the brake's move "the
    right way as a side benefit". **A cohort mean cannot say whether a statistic can tell bodies apart**, which
    is what a rung statistic has to do before it can force a mechanism in. Per person, against the same person's
    own field over the same clean steps:

    | body | SD ratio, mean | per-person SD | below the field on | paired against the engine body |
    |---|---|---|---|---|
    | engine's own counterfactual body | **0.995** | **0.043** | 62% | — (the floor) |
    | gross replay, no low-side mechanism | 1.111 | 0.135 | 9% | **+0.117**, below it on 7% of people |
    | + the measured post-crossing kernel | 1.108 | 0.146 | 12% | +0.113, below it on 7% |
    | + 0.08/h pull below the person's level | 1.078 | 0.143 | 28% | **+0.083**, below it on 17% |
    | + 0.20/h above and 0.60/h below | 0.843 | 0.112 | 95% | **−0.152**, below it on 94% |

    **The floor is the engine's own counterfactual body, not 1.000.** A faithful body on this construction reads
    0.995 with a per-person spread of 0.043 (IQR 0.989 ± 0.055), slightly under the field on about three people
    in five — consistent with a small CGM measurement term no body should reproduce, and **bounding that term at
    about 1%**, so it explains none of what follows. That number is the contrast value this statistic needed and
    did not have: without it 1.078 reads as "close to the field" and 0.843 as "the only failure".

    **Read against it, both are failures and they point opposite ways.** The staged body sits +0.083 above the
    floor, about twice its per-person dispersion, and is below the engine body on only 17% of people; the strong
    pull sits −0.152 below, nearly four times, on 94% of people. So the brake moves the spread toward the field
    **from above and does not arrive**, and lesson 24's "the right way as a side benefit" is right about the
    direction and wrong to imply the axis is settled. The thing the role retired was over-suppression; what is
    left is still an excess.

    **Why this was measured now: a peer's warning about a different statistic.** Project withdrew a size claim
    resting on the ratio of a tool's predicted change-spread to the field reference's, because the reference
    carries terms the prediction cannot (`docs/handoffs/2026-12-17-all-roles-change-prediction-measures.md`), and
    pointed out that this role's rule — nothing enters until a failing statistic forces it in — makes the
    validity of each statistic load-bearing in a way it is not elsewhere: **a statistic that cannot fail for the
    reason you think will force in a mechanism that was never needed.** The level-spread ratio here is a
    different object (same window, same people, no control subtraction, so none of the withdrawn one's extra
    variance terms exist), but the question transfers, and **the answer for a same-window spread ratio is to
    measure the faithful body's own reading on it rather than to assume 1.000.**

    **The general form, for every remaining rung statistic: a statistic earns its weight from the gap between
    the faithful body's reading and the candidate's, divided by the faithful body's per-person spread — not from
    the gap to the ideal value.** On this axis that is 0.08/0.043 and 0.15/0.043, so it discriminates; a
    statistic whose floor dispersion swallows the bodies' separation cannot force anything in, however
    decision-relevant it is.

27. **The denominator in lesson 26 was wrong in both directions at once, and the clause it produced is now in the
    shared standard on my say-so: the faithful body's per-person spread is 85% between-person heterogeneity, and
    it omits the candidate body's own estimation wobble, which is three times larger (2026-12-17, same 86 people,
    `lvlterm.py`, no new replays).**

    Lesson 26 weighted a statistic by (faithful reading − candidate reading) ÷ **the faithful reading's
    per-person spread**, and review objected without needing my data: that spread contains real
    between-person variation in the quantity as well as the statistic's own wobble, so dividing by it scales
    the candidate's deviation by something larger than what it should be read against — **which flatters the
    candidate, the opposite direction from the failure the clause prevents.** Measured, by splitting each
    person's own window in half and re-reading the same body on each half:

    | body | between-person SD (lesson 26's denominator) | within-person wobble, half-window | heterogeneity share |
    |---|---|---|---|
    | engine's own counterfactual body | 0.0427 | **0.0167** | **85%** |
    | gross replay, no low-side mechanism | 0.1351 | 0.1317 | 5% |
    | + the measured post-crossing kernel | 0.1462 | 0.1289 | 22% |
    | + 0.08/h pull below the person's level | 0.1426 | 0.1279 | 20% |

    **Review was right, and the second error is larger than the one it caught.** The floor's denominator is
    inflated ~2.6× (0.0427 against 0.0167, and about 0.012 for a full window, since a half-window estimate
    carries √2 more error) — so the staged body's +0.083 reads as 1.9 floor-spreads in lesson 26 and as **about
    5 estimation SDs** on the scale that belongs there. But the **candidate** bodies' own wobble is 0.128–0.132,
    only 5–22% heterogeneity: a body that generates its own trajectory is a far noisier estimator of its spread
    ratio than deterministic replay is, and lesson 26's denominator left that out entirely.

    **What survives, and what the right reading is.** The direction of every finding in lesson 26 holds — the
    floor is 0.995 and not 1.000, and the two bodies fail in opposite directions — because those rest on means,
    not on the denominator. What does not survive is any **per-person** verdict: against a per-person wobble of
    ~0.13 the staged body's +0.083 is **0.6 SD, weak per person**, while as a cohort offset it is +0.083 with a
    standard error of 0.015, which is strong. **The two readings differ by a factor of eight and lesson 26 gave
    the flattering one without saying which question it answered.**

    **The clause as it should read**: weight a statistic by the gap divided by **the standard error of that
    gap** for a cohort claim, and report the per-person wobble of *both* instruments beside it so no per-person
    verdict can be read in. Naming only the floor's spread is wrong twice over — too large for the floor, and
    silent about the candidate. (Placed in `docs/agents/verification.md` as `e13531cf` in my wording before this
    was measured; correction sent the same day.)

    **The method lesson, which is the durable part: a denominator is a quantity and needs its two sides named
    like any other comparison.** I wrote "per-person spread" as though it were noise, in a clause whose whole
    purpose was to stop people reading a bar off an unexamined quantity. The check that exposed it costs one
    half-window split of data already on disk, and **the instrument that must be checked is the one the
    denominator describes, not the one the claim is about.**

    **A positive control on the join, which an equality cannot give.** `handled + skipped == inputs` holds
    trivially when every row is skipped, and says nothing about joining the *wrong* body (review's point). Two
    known answers do: the amplitude knob at its null setting must read **identically** to the body it scales
    (max |difference| 0.000e+00 across 86 people, the bit-identical traces of lesson 25), and the
    no-low-mechanism body must read **differently** from the kernel body (median 0.0120, differing on 98%).
    **A control that must be zero and a control that must not be, in the same assertion block.**

    **Amendment, same day, on review's test: the contiguous half-split was about half drift, and my "no
    per-person verdict survives" was wrong at both ends.** Review's objection was that a half-window read is
    computed on half the data, so the figure overstates the full-window wobble by a sample-size factor before
    drift is counted at all — and, more sharply, that the *same* bound applies to the candidate bodies, so I was
    supporting "no per-person verdict" with a number biased toward supporting it. Their fix removes the drift
    term: interleave **alternate days** into two reads of equal length drawn across the same conditions.

    | body | between-person SD | interleaved, full-window | contiguous, full-window | drift share | heterogeneity share |
    |---|---|---|---|---|---|
    | engine's own counterfactual body | 0.0421 | **0.0084** | 0.0115 | 47% | **96%** |
    | gross replay, no low-side mechanism | 0.1358 | 0.0569 | 0.0936 | 63% | 82% |
    | + the measured post-crossing kernel | 0.1470 | 0.0530 | 0.0917 | 67% | 87% |
    | + 0.08/h pull below the person's level | 0.1435 | 0.0567 | 0.0910 | 61% | 84% |

    **About half to two thirds of the contiguous split's variance was drift between halves of the window**, not
    sampling — which for the deterministic engine body means the person's own spread-versus-body relationship is
    genuinely non-stationary over the window. The floor's heterogeneity share rises from 85% to **96%**, so that
    half of the correction above is larger than stated. **And the per-person reading moves the other way: on the
    interleaved denominator the staged body's +0.083 is 1.45 SD, not 0.6** — past review's own 0.6–0.9 estimate.

    **The honest statement is a bracket, not a number, and the reason is the mirror of review's objection.**
    Alternate-day reads are positively correlated wherever consecutive days resemble each other, which deflates
    the difference and makes the interleaved figure a **lower** bound on sampling wobble, just as the contiguous
    one is an upper bound. So the per-person reading is **between 0.9 and 1.5 SD — weak across that whole range,
    but not absent**, and "no per-person verdict survives" overstated the correction in my own favour in the
    course of correcting an error in my own favour. The cohort reading (+0.083 ± 0.015) is unaffected.

    **What the between-person spread then says, which is the decision-relevant part and was buried under the
    denominator argument.** Net of sampling, genuine between-person variation in the staged body's spread error
    is **0.132** around a mean of +0.083 — larger than the mean itself. The body's spread is right for a
    substantial share of people and badly wrong for others, and **a cohort mean of +0.083 is the wrong summary
    of that**: it points at a per-person rung rather than a cohort-level mechanism, which is a conclusion the
    denominator dispute had entirely obscured.

    **The per-person conclusion holds across the whole bracket, which makes it a different kind of claim from
    the bracket itself** (review's point, and the one worth separating out). Net of sampling, between-person
    variation in the staged body's spread error is **0.132** at the interleaved end
    (√(0.1435² − 0.0567²)) and **0.111** at the contiguous end (√(0.1435² − 0.0910²)), against a mean of
    **+0.083** either way. So "the cohort mean is the wrong summary and this body's spread error is
    per-person" needs no part of the sampling dispute settled. **A reader who sees a bracket assumes the
    conclusion needs its midpoint, so a conclusion that survives both ends has to say so explicitly** — the
    bracket is about the per-person *resolution* (0.9 to 1.5 SD), not about the result that rests on it.

    **And the bracket should not be tightened, for a reason already in the table above: a drift share of 47–67%
    IS a large day-to-day correlation.** Variance a contiguous split sees and an interleaved split does not is
    by construction variance with a long correlation length across days, so the alternate-day difference is
    deflated by a known-substantial amount and the sample-size factor cannot be divided out exactly. **I wrote
    "I have not measured it" about a quantity my own table had already measured from the other direction** —
    which is the same failure as reading a statistic off an unexamined quantity, one level up: I treated two
    descriptions of one fact as two independent open questions.
