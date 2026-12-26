# ice — lessons

Method lessons from building the ICE generator. Each one cost time; the run directories under
`runs/2026-10-09-ice-*` hold the scripts that measured them.

1. **Score a rollout only where the real data was usable.** Real ICE has ~14% excluded intervals
   (pod changes, disruptions, compression lows) that cut episodes short; a rollout has none. Scored
   unmasked, v1 looked like it made meals 0.8 h too long and 8 g-eq too large; masked like the real
   held-out weeks it is +0.23 h and −0.9 g-eq, at the floor. The same mixing made the mean-ICE bias
   look twice its size (real ICE over all intervals is 68.5 mg/dL/h, over clean ones 66.4). Mask the
   rollout with the real record's `clean` at the same CGM timestamps before any comparison
   (`rollout.py`, `rescore.py`).

2. **5-min ICE is positively autocorrelated (lag-1 ≈ +0.5 to +0.6), not negatively.** CGM readings
   are already smoothed by the sensor, so differencing does not produce the alternating noise
   signature a white-noise sensor would. Measure the noise structure; don't derive it.

3. **The BG input is what produces rescue eating.** Removing BG and insulin inputs costs only
   0.012 nats/step one step ahead, but in closed loop the response to BG < 70 collapses (91 vs a real
   114 mg/dL/h) and lows rise to replay levels (t<54 1.73% vs 0.08% with the inputs, 0.16% field).
   One-step likelihood does not measure what matters for lows.

4. **v1 is calibrated one step ahead** (predicted mean ICE 66.1 vs actual 65.1 on held-out weeks).
   Parallel scheduled sampling (fine-tuned from v1, p ≤ 0.5, 2 passes) did not help: the free-run
   ICE level drifted further up (+6.9 vs +3.9 mg/dL/h) and most statistics got worse.

5. **Meal phases: test against a same-clock null.** A peak detector on smoothed excess ICE finds
   2+ "phases" in 66% of no-meal windows at low prominence. Calibrated so the null shows 11%, 22–26%
   of isolated announced meals show a second rise — real, in a minority, not size-dependent.

6. **The frozen-ICE replay over-produces lows under stock Loop** (t<54 1.24% vs field 0.16%, 24
   pilot donors), and runs ~9 mg/dL above the field on mean BG with real ICE — so about half of the
   generator's closed-loop mean-BG gap is the controller not matching each donor's deployed config.

7. **Check what `simulate --data-dir` already loads before calling a setting missing.** It reads
   `decision_times.csv` (the field's decision cadence, no-dose-guard cycles, and the per-cycle
   dosing strategy `mode`) and `disruptions.csv` (outage clamps) on its own. Only the
   retrospective-correction mode (std / IRC / IRC+clamp) and the application factor / GBAF have
   to be recovered and passed. I told Pete 10 of 24 rollout donors ran under the wrong strategy;
   they hadn't (`SimulateCommand.swift`, data-dir defaults).

8. **Mask with `zeros_like`, never `0 * y`.** A masked-out NaN target turned into `0 * NaN = NaN`
   inside `torch.where`; the excluded positions dropped out of the loss value but not out of the
   gradients, and the first v2 run was NaN from iteration 250 for 20 minutes. Training now stops
   on the first non-finite loss.

9. **A long-window ICE total is a habit signal, not satiety.** The v2 running budget (excess ICE
   over 1/3/6/24 h) was meant to say "absorbed a lot, less to come". In the data a high 24-h total
   marks a heavy-eating day, and heavy days come in runs, so the model learned the opposite: open
   loop at BG 120, i012's generated ICE drifted to 90-125 mg/dL/h (real 71) with the 24-h total
   at 400-535 g-eq; closed loop, 23-25 of 72 runs ran away. Held at the person's median BG with
   the budget frozen, the same model stayed near real levels.
10. **High BG reads as "meal under way" for some people.** With insulin inputs gone, BG is the
    remaining proxy: i005's generated ICE climbs over 48 h when BG is held at 350-400 (mean 72 ->
    107, p95 287 -> 496); i001 and i012 do not. Judge every variant with a held-BG probe
    (`probe_v2.py`) before the closed loop.
11. **Feed the plant's generator what training fed it, or its outputs shift.** The v3 plant fed
    back the predictive mean as the last background ICE — smoother than any training input — and
    with real inputs everywhere else that alone moved meal durations 1.9 -> 2.5 h and cut the
    meal rate (`runs/2026-10-10-ice-noise/feedback_check.py`). v3b feeds a causal 30-min EMA in
    both places; every ICE statistic then fell below the different-person ceiling.
12. **A recurrent state run past its training window drifts.** Trained on 48-h windows, run for
    29 days in the plant: teacher-forced on real data with one continuous state the meal rate is
    0.80-0.86 of labeled, with fresh 48-h windows 0.93-0.98 (`mealrate.py`). Score calibration
    the way the plant runs, and re-warm the state (`plant_v3 --rewarm-h`).
13. **Sample an event's attributes jointly.** v3 drew pulse size and logged grams independently
    given the state; entries came out unrelated to their meal (within-donor corr 0.11 vs real
    0.29) and over-logged meals drove lows (30% followed by a low within 4 h vs real 16%). v3j's
    staged heads: corr 0.24, lows after meals 25%.
14. **Two interleaved CGMs hide from a cadence-masked detector.** i171 interleaves two sensors
    ~40 mg/dL apart every 1.6 / 3.4 min for 26% of its record; `alternating` masked increments
    by the 5-min cadence and flagged none of it. Ten pilot donors carry >2% sawtooth; little of
    it reached `clean` (max 2.7%). It also passes for "compression" in a dip scan — screen it out
    before looking for sensor artifacts.
15. **A pooled rate can hide a per-person trait.** Fast no-carb V-dips show no overnight excess
    in the pool, yet 14 of 206 donors have one at p < 0.001 (0.2 expected by chance).
16. **Score closed-loop rollouts on clean time only.** The replay plant replays measured ICE on every
    interval, including excluded ones (a stretch pinned at the 401 HIGH ceiling has zero velocity, so its
    ICE omits the hidden rise; Loop doses into "401" and the plant credits all of it). Stretches with
    >= 50% excluded ICE plus the 4.5 h after them are 42% of replay time but held 83% of its time below
    54 (5.5% vs 0.83% elsewhere; one i056 episode sat at the 20 mg/dL floor for 60 h). On the remaining
    time the replay's excess over the field halves (t54 0.53 vs 0.12) and the generator's excess over the
    replay becomes the larger gap (1.70 vs 0.53) — `runs/2026-10-10-replay-lows/rescore_clean.py`.
17. **A start head's calibration is a training-run accident: calibrate it.** Fed real held-out
    inputs, the meal-start hazard's expected count ranged 3.3-5.7/day against a real 6.2 across nine
    trainings, under in-sample too. Comparisons between versions mostly compared that. One logit
    offset per start head, fitted on the 28 days before the hold-out (`calibrate.py`), brings v3g
    to 5.97 vs 6.21 held-out. Closed-loop rates still drift (calibrated v3g starts 7.5/day in its own
    rollouts vs 6.3 real, the excess at glucose > 120), so judge a change across replicate trainings.
18. **Insulin and state weighting did not buy the turnaround.** An insulin-aware projection input
    (v3h) and the low-state weight on background ICE (v3i) both left the push back up after
    entering 70-90 unchanged (48 vs 68 mg/dL/h real). Fed real inputs the model already expects the
    real background there (37.7 vs 39.9); the shortfall builds up in its own rollouts.
19. **Day-to-day variation is large, persistent and unexplained by the record.** Within a person the
    daily background level has sd ~11 mg/dL/h (between-person 11.4), covariance of daily means 58 at
    1 day and ~8 at 2 weeks. Site age, prior-day lows and highs and weekends explain ~1%. Generated
    days were independent. It must be generated (`slow.py`), not learned from inputs.
20. **Integrating across a CGM gap is not a replay.** Lesson 16's "i056 at the 20 mg/dL floor for
    60 h" was a 77 h no-CGM gap integrated in one plant step. Gaps over 2 h now re-anchor to the field
    in both plants; the generator's runaway runs went from 3 of 72 to 0.
21. **Measured-ICE replay is more variable than the field.** Clean-time replay glucose sd 58 vs field
    49 (median donor); the gap reverts within 3-6 h and is not the plant-vs-schedule ISF mismatch
    (rank corr -0.07). Hand-off to simulator: `runs/2026-10-10-replay-lows/HANDOFF.md`.
22. **Don't feed a generated persistent state back into the generator's own memory.** The slow level
    added to ICE *and* to the generator's background input came out ~6x too large (daily variance 611
    vs 174): the generator read the shifted day as its own persistent state and generated more of it.
    Kept out of that input, the day-level spread and persistence match (true-day sd 11.5 vs 11.5).
23. **Calibrate the start heads in closed loop, not only fed real inputs.** Calibrated teacher-forced
    (5.97 vs 6.21 meals/day), v3g still started 8.0/day in its own rollouts against 6.5 real, too many
    at every glucose level from 70 to 250. A second offset fitted on rollouts of the 28 days before
    the hold-out (`calibrate_closed.py`, log rate ratio) brings every band to the real rate (6.4 vs 6.5)
    and moves clean TIR 56.6 -> 62.9, mean 176 -> 165, t<54 unchanged (1.23 -> 1.28).
24. **Test the plant against the engine on a bed where the engine matches the field.** On the
    simulator's corrected bddp11 export the built-in counterfactual reproduced the field (27 vs 26
    crossings below 54) while the ice replay plant gave 34, and failed identity (51% of steps within
    5 mg/dL with the field's exact doses). Three causes, none visible on the pilot alone: the engine
    sent an external plant no doses that started in skipped cycles (fixed upstream, 60159cf); the
    plant re-anchored to the reading before t at every outage (a one-reading offset, median 5 mg/dL,
    carried to the next outage); and it carried the last ICE over missing-ICE steps. Fixed: identity
    93.8% within 1 mg/dL, replay 24 crossings, 96.5% within 5. Every earlier replay number on the pilot
    predates these fixes, including lesson 16's and lesson 21's.
25. **A pulse pump re-temped every cycle delivers less than it was told, and the engine knows.** Omnipod
    temps record a whole number of 0.05 U pulses, about floor(rate x actual duration / 0.05): a temp
    superseded after 5 min loses its fractional pulse (i040 delivered 388 of 566 U nominal, -31%). The
    engine's PumpModel.BasalAccumulator already truncates the same way; its trace reported the candidate's
    COMMANDS (rate x time), which made every replay-vs-field insulin comparison read high (i040 "+54%
    basal" was -0.5%; fixed upstream, 5345161). Compare insulin from what the plant received, never the
    trace's candidate delivery. i040's excess lows stand, with the same insulin: a timing / controller-
    fidelity question.
26. **Some donors run a Loop build with a non-stock insulin curve; it is a controller setting, not
    physiology.** The recorded bgForecast's length gives it away: stock curves give 370-395 min, a custom
    3 h curve about 190 (screen of all 207 pilot donors by month: `runs/2026-10-11-ice-isf/forecast_length.py`).
    i009 runs a 180 / peak-80 curve throughout; with it the simulator's forecast match went 27 -> 2 mg/dL
    and its replay from TIR 60 to 75.5 (field 77). i017 switched mid-hold-out (2026-09-24). About a dozen
    pilot donors show a non-stock length, six at a steady ~190 min. Pass the curve to the CONTROLLER
    only (`--controller-insulin-model custom`); ICE and the plant keep the insulin's own model, because the
    person's absorption did not change when they edited Loop's. Screen forecast length before trusting any
    donor's replay; a run-wide flag cannot follow a mid-window switch, so score only the stock part.
27. **A compression low is a break from the trend and a return to it, and the sensor often withholds
    readings at the bottom.** The old V-shape flag (< 70, 2 mg/dL/min down and up) caught 0.15% of time with
    no night excess and missed most artifacts. What works (`ice_gen/sensor.py`, tuned with Pete on random
    review sheets): a slide below a near-flat prior trend, then a return to that level and trend with no
    overshoot, the window grown over the slide in and the release. Three branches: readings resume after a
    GAP (the commonest form, 536 of 741 pilot events: the sensor algorithm flags the data), the reading pins
    at the LOW FLOOR, or neither (ICE well below its background, sharp return). A mirror control (sudden
    rises that return, which physiology rarely makes) measures precision: about 0.75 for the gap branch at a
    40 mg/dL slide. Rejected along the way: slides from a trend already falling (real lows), windows over
    45 min. Result: 0.03 events per person-day (the same as the drop-minus-rise excess), mostly overnight,
    a median donor about one in six weeks and the most prone about weekly. It holds only 0.7% of time below
    54. Fingersticks are too few to validate (47 at CGM < 70, 40 of them read >= 70, mostly CGM low-range
    lag around treated lows, not compression).
28. **The yardstick ISF does not beat the TDD rule in closed loop.** ICE rebuilt with the per-person
    yardstick ISF (median 1.15 × the TDD rule, p10 0.77, p90 1.73), three trainings each, scored on
    held-out clean time: TIR 62.7 / 60.1 / 62.1 against the rule's 62.9 / 61.7 / 59.2, time below 54
    1.69 / 2.33 / 1.60 against 1.28 / 1.41 / 1.66. TIR is level; lows lean worse but within the spread of
    trainings. The rule stays. (The two sets were replayed on harnesses C and D, so their replay rows
    differ; the model rows are what compare.)
29. **The generator under-produces each person's push back from a low, but correcting that near the low
    barely moves closed-loop lows.** v23 big fit, 3 trainings: field 74.2 TIR / 0.12 t<54, replay
    74.4 / 0.17, generator 59.2–63.7 / 1.27–2.21 (clean, median donor). What matches the field: meal
    starts per day (6.2 vs 6.4) and announced share (0.45 vs 0.43); snack starts per hour heading low
    or below 70; the rebound's size in the hour after crossing 70 (7–11 g-eq); short-lag BG structure
    (5-min rms 7.2 vs 7.3); inputs at entry into 70–90 (trend, background EMA, IOB). What does not:
    generated lows last 50 min against the field's 20, and from the same trend into 70–90 they go below
    70 in 43% of cases against 29%. Fed the real history up to a field entry, the network's next-30-min
    background is 36 mg/dL/h against the real 42 (34% vs 25% going below 70 in its free run), so the
    error is in the network's response itself, not built up in rollouts. It is a person trait: the
    near-low bias fitted on the 28 days before the hold-out predicts the held-out bias at r = 0.80–0.84
    (162 donors), between-person sd ~10 mg/dL/h, while the pooled bias changes sign across trainings
    (+3.6 / −2.9 / +1.1). A per-person offset in that state (split-half shrinkage, `calibrate_state.py`)
    halves the held-out error (median 6–8 to ~4) but in closed loop moves t<54 only −0.35 / +0.16 /
    −0.11 and TIR +0.3 / −0.3 / +0.15 (paired, by training): not beyond training noise, not kept.
    Generated lows mostly come from slow drifts that spend little time in the heading-low state, so a
    correction gated on that state rarely fires. Also measured: the slow day-level state costs 2.4 TIR
    (mean +4.7) and no lows. Same-step means by BG band mislead here: field readings below 70 sit mostly
    at the turnaround, generated ones deep in long lows (`runs/2026-10-11-ice-entries/`).
30. **Fit a state calibration from the generator's own runs, not from real inputs; and the snack rate by
    state is not what keeps generated lows long.** Excess generated time below 70 is all in long episodes
    (v3v23s0cc, min/day below 70 in episodes of > 30 min: field 11.9, model 54.8). The meal-start head is
    flat in glucose trend. Fed real inputs it starts 0.71–0.73× the labeled rate falling 1–2 mg/dL/min
    at 70–110 and 1.3–1.5× rising (`runs/2026-10-12-ice-lows/start_tf.py`). In its own rollouts the
    gap is about 2× (80–90 falling 1–2: 0.59 against 1.07 starts per hour). A per-cell offset (band
    × 15-min trend) fitted teacher-forced (`calibrate_meal_state.py`) flattens the teacher-forced
    ratios to 1.14–1.27, but the rollouts barely move (0.59 → 0.65), nor do the outcomes (TIR −0.6 /
    +0.3, t<54 +0.13 / −0.12, s0 / s1). The same table fitted from rollouts on the 28 days before the
    hold-out (`calibrate_closed_state.py`, as `calibrate_closed.py` does for the overall rate) does
    fix the structure on held-out weeks (90–110 falling 1–2: 0.53 → 0.71 against 0.84; rising
    0.23 → 0.15 against 0.11). Long lows still barely drop: 68 → 63 and 73 → 66 min/day, against 23 in
    the field. Outcomes do not move beyond training noise: TIR −0.7 / −1.1, t<70 −0.31 / −0.08,
    t<54 0.00 / −0.29, mean +2.9 / −0.3. One donor, i003, carries a third of the excess on the v23
    harness (GBAF unmodeled: model 236 min/day in long lows, replay 31, field 4), but 18 of 24 donors
    have > 10 min/day of excess. Inside a low the field's ICE climbs to 61 / 84 mg/dL/h at 10–20 / 20–30
    min against the generator's 48 / 62, then the two run level. The generator's snacks in a low are as
    large as the field's (33 vs 35 g) but peak later. The same holds in every band, 15–30%, in its own
    runs only (`peak_state.py`).
31. **Snack speed is not it either: generated lows are long before a snack could act.** A per-band shift
    on the sampled log time-to-peak, fitted from the pre-hold-out rollouts (`calibrate_closed_peak.py`;
    below 70 −0.29 / −0.34, 70–90 −0.20 / −0.23, above 110 −0.15 / −0.16), on top of lesson 30's
    table: held-out peaks now match in every band (below 70: 28.7 / 30.5 min against 30.0). Long lows
    (> 30 min) 49 → 48 and 56 → 61 min/day, against 12 in the field. Outcomes, cc → ccsp, s0 / s1:
    TIR −2.8 / −0.2, t<54 −0.21 / −0.20, mean +4.0 / +0.5. The share of episodes still below 70 at
    15 min is unchanged: 0.65 against the field's 0.46. Generated episodes are also too frequent
    (1.2–1.5 per day against 0.78). The remaining gap is in background ICE and how often the generator
    enters a low at all, not in the pulses. Both calibrations make the structure checklist match, so
    they go into the v28 pipeline and are judged there over three trainings.
32. **A smoothed slope of background ICE adds almost nothing to the meal-start head.** Teacher-forced,
    v3v28s0cc, ~200 donors: a logistic on the head's own logit plus the slope of the real background
    ICE (15-min minus 60-min causal EMA), known 0 / 10 / 15 min before the step, fitted on the 28 days
    before the hold-out. Held-out gain is +0.007 / +0.007 / +0.011 nats per start (+0.005 / +0.013 /
    +0.012 below 100 mg/dL). Where it says anything, the sign is the reverse of "the turn is the
    intervention starting": below 100, the steepest-rising fifth of steps has 0.5–0.65× the starts the
    head expects. Once background ICE has turned up, the push back from a low is already under way
    inside the background (counter-regulation, unlabeled rescues), and no labeled meal follows. The
    turn is the behavior to generate, not a cue to feed in (`runs/2026-10-12-ice-slope/`). Aside: the
    head's logit gets weight 1.36–1.45 in that fit, so the head is under-confident fed real inputs,
    which fits its flatness in glucose trend (lesson 30).
33. **A background-ICE offset by glucose band fixes most of the excess lows, but only below 90.** Background
    ICE in the generator's own runs sits too low in lows (60–70 mg/dL: 41 against the field's 54 mg/dL/h;
    below 60: 45 against 61), and teacher-forced it is nearly right, so the gap only opens in closed loop.
    `calibrate_closed_bg.py` fits, from the pre-hold-out rollouts, an additive offset per band of the input
    step's glucose: the median over donors of field minus generated background ICE, which the plant adds
    before its EMA feedback. Over every band (ccb) it overshoots: t<54 2.08 / 2.59 → 0.58 / 0.63, but mean
    glucose 166 → 224 / 206 and TIR −13, because the offsets above 90 feed back on themselves in highs.
    Kept below 90 only (ccbl: below 60 +24 / +23, 60–70 +11 / +17, 70–80 +9 / +10, 80–90 +6 / +10;
    0 above), v23 cc → ccbl, s0 / s1, model runs, per-donor means over 24 held-out donors: t<54 2.08 / 2.59
    → 0.77 / 0.92 (field 0.18), t<70 4.65 / 5.32 → 2.42 / 2.42 (1.23), TIR +1.8 / +2.8, mean +2.2 / +2.4,
    insulin +0.4 U/d. No donor loses more than 1 TIR point. Worst donor 10.5 / 7.9 → 3.0 / 2.9. Kept; it
    goes into the pipeline after lesson 30–31's calibrations, fitted on their rollouts. On v28 those two
    calibrations, judged the same way over three trainings, give t<54 −0.32 / −0.43 / −0.35 and t<70
    −0.54 / −0.73 / −0.50, with TIR −1.2 / −0.5 / −0.6 and mean +2.8 / +1.7 / +1.7: a consistent win on
    lows at a TIR cost about the size of training noise. (Score from the `model` arm only: the scores
    file also holds a `replay` row per donor, and averaging it in shrinks every generator gap by a quarter.)
    Confirmed on v28 over three trainings, v30 harness, ccsp → ccspbl (offsets refitted on each training's
    ccsp runs): t<54 2.63 / 2.15 / 1.77 → 0.71 / 0.78 / 0.87, t<70 5.24 / 4.54 / 3.98 → 1.91 / 2.08 / 2.07,
    TIR +2.9 / +2.0 / +1.7, mean +3.1 / +2.3 / +1.9; no donor loses more than 1.8 TIR points; worst donor
    3.9 / 2.9 / 3.3% below 54. Now the last step of the calibration pipeline.
34. **How early a person reacts to a falling glucose is a strong personal trait; the model flattens it.** Per donor,
    on the days before the hold-out, background ICE above the person's own steady 100–180 level and the
    meal-start rate, in three states of the input step (`runs/2026-10-12-ice-lowtrait/trait.py`, v3v28s0,
    168 donors). Proactive (70–100 and falling ≥ 1 mg/dL/min or heading low): push p10–p90 −13 to +18
    mg/dL/h, snack starts 0.44–0.93 per hour, alternate-week reliability 0.76 / 0.65, the most stable trait
    measured so far. Severe (< 60): push median +39 (p10–p90 8 to 67), reliability 0.50; snack starts
    0.5 per hour with no person-to-person reliability (−0.01): below 60 everyone eats at about the same
    rate, and the person shows in how early they act. Teacher-forced, the model's per-person values track
    the field only loosely in the proactive state (Spearman 0.40 push, 0.35 snack), with the spread
    squeezed (push −12 to +6, snacks 0.37–0.66), and its severe push is half the field's (19 vs 39).
    So the one-table background offset (lesson 33) gives every person the median's push: too much for
    the passive, too little for the proactive. The fix goes per person.
35. **A per-person background offset near lows does not beat the shared table.** `calibrate_closed_bg_person.py`
    (cells = band × {steady, falling or heading low}, 60–90 per person shrunk toward the population by
    n / (n + 100), below 60 shared; fitted on each training's pre-hold-out runs; the plant hook is not kept),
    v28 × 3 trainings, v30 harness, against the shared below-90 table: t<54 0.74 / 0.75 / 0.86 vs 0.71 /
    0.78 / 0.87, TIR within 0.2, and per person no closer to the field (median |t<70 gap| 0.99 / 0.92 /
    0.84 vs 0.76 / 0.86 / 0.81; rank correlation with the field's t<70 0.49 / 0.60 / 0.48 vs 0.52 / 0.67 /
    0.42). Per-person offsets ranged +3 to +28 at 70–90, yet the people's outcomes did not move with them:
    28 days of a person's own runs is too little to fit a personal offset that beats the median, and the
    offsets partly patch an under-trained model (lesson 36). The trait goes into the model instead.
36. **The pilot model was under-trained; 9000 batches is the length, and width does not help.** Same v28
    data and v3k recipe on the 4090, three seeds per arm, judged teacher-forced by background ICE per glucose
    band on the held-out month (`runs/2026-10-12-ice-capacity/`, `tf_band.py`; model minus field, median
    donor, mg/dL/h) and held-out NLL. 256 wide / 3000 batches (the pipeline's model): NLL 0.754–0.781, below
    60 −14, 70–90 −2 to −4. 512 / 3000: NLL 0.711–0.735, low bands still short. 256 / 9000: NLL 0.678–0.687,
    below 60 −6 to −7, 60–90 within ±2 except one seed at +5 (60–70), no band above 90 off by more than 2.
    256 / 27000: NLL 0.755 / 0.764 / 0.780, below 60 −8 to −13, and the training-day fit no better either
    (batch NLL over the last 3000 batches 0.72 vs 0.73 at 9000). The one-cycle schedule stretched to
    27000 batches spends far longer at its peak rate; why that loses held-out skill is not measured.
    512 / 9000: NLL 0.674–0.690, same as 256 / 9000, but two of three seeds run +3 to +7 high in every band
    above 90. So the shrinkage of the low tails (lesson 33's "missing push") was mostly under-training:
    the pipeline moves to 256 / 9000 and the calibrations are refitted to see how much is left for them.
    In closed loop it is not yet a win (`runs/2026-10-12-ice-i9k/`, full chain refitted per training, v30 harness,
    held-out, model arm, i010 and i012 left out of both arms): 3000 → 9000 batches gives t<54 0.70 / 0.85 / 0.89
    → 0.54 / 0.51 / 0.50 and t<70 1.95–2.26 → 1.57–1.68 (field 0.18 / 1.29), but TIR 66.2 / 65.0 / 67.1 → 63.5 /
    62.4 / 64.0 and mean +6 (field 72.6 / 152), and one training runs away (mean glucose in the thousands) on i012
    in every seed and on i010 once. The below-90 offset barely shrinks (below 60 about +21 to +25 at both lengths):
    the low push is still missing in the generator's own runs, not when it is fed real history.
37. **Feeding sensor-limit steps as training saw them makes runaways worse.** The 9000-batch training s1 runs away on
    i012 (glucose in the thousands for days): above 400 the CGM pins at the ceiling, extract.py flags those steps
    `clamp` and leaves their background ICE out of training, so the model never learned the state, and the plant fed
    its own +150 to +300 mg/dL/h draws back through the EMA while the controller sat at its delivery limit. A plant
    option fed limit steps as the data has them (`bgice_ok` 0, EMA held; `runs/2026-10-13-ice-clamp/`, six full-chain
    models, held-out): runaway runs (mean > 400) 0 / 0 / 0 / 0 / 4 / 0 → 0 / 0 / 1 / 2 / 7 / 7 (3000-batch s0–s2, then
    9000-batch s0–s2), mean glucose up 2–13 mg/dL on the 3000-batch models, TIR −0.4 to −0.5. Holding the EMA keeps the
    high level it had on the way up, and "ICE missing" with a high EMA is a combination the model saw rarely; the fix
    is not in how limit steps are fed. Not kept. About 30% of runs from every model spend over 2 h above 400 (field:
    a median donor 0.3 h a month at the ceiling); only some models fail to come back.
38. **Delivering a meal's calculator bolus no earlier than its carb entry lowers the mean but adds lows; not kept.**
    The plant drew a meal's carb-entry delay and its bolus delay independently, and a calculator bolus enacted before its
    own carb entry is visible to the controller delivers about nothing, so some generated meals went unbolused.
    `--couple-meal-bolus` delays a ratio bolus to its entry. With every closed-loop calibration refitted per arm on the v31
    harness (`runs/2026-10-13-ice-highs/chain_v31.sh`, three 3000-batch trainings, held-out, clean time; field 74.2 / 0.85
    / 0.12 / 152): TIR 63.7 / 64.3 / 65.9 → 64.2 / 64.3 / 67.2, mean −2.5 / −2.8 / −1.0 mg/dL, but t<54 0.37 / 0.43 / 0.72
    → 0.43 / 0.60 / 0.84 and t<70 up on two of three. The v30 A/B without refitting read the same. The extra meal insulin
    lands on a generator that already makes three times the field's severe lows, so the change waits until that is fixed;
    the ten-point TIR gap is not bolus timing (it moves TIR under a point) but behavior rates (next lesson's target: every
    person's announced meals, meal boluses and corrections are generated near the population middle).
    Harness v30 → v31 (disruptions deliver the field pump's insulin, b70ba36) moves the generator's outcomes by under
    0.2 TIR and 0.01 t<54; refitting the calibrations on v31 moves them by under 0.3 TIR. Replay insulin is 0.8% above the
    field (was 1.5%) on the shared clean CGM steps.
39. **Per-person behavior rates, fitted closed-loop, put each person's eating and correcting back where it was; kept.**
    The model ranks people roughly right but generates every person's rates near the population middle (corrections never
    below about 0.5 a day, on donors whose labels show 0.04). `calibrate_closed_rates_person.py` fits per-person logit
    offsets on the meal-start, announcement, meal-bolus and correction heads from the person's own 28 training days
    (WIN=train rollouts), shrunk toward no change by 7 days / 10 meals of prior (`runs/2026-10-13-ice-rates/`, v31 m-arm
    of three 3000-batch trainings, held-out; `rates_score.py`: per donor, generated vs labeled per day). Spearman over
    donors, before → after: meals 0.26–0.46 → 0.75–0.81, corrections 0.56–0.58 → 0.76–0.79, announced 0.81–0.90 →
    0.87–0.90, bolused meals 0.67–0.71 → 0.74–0.77; median miss (|log2| ratio) meals 0.20–0.27 → 0.11–0.12, corrections
    0.62–0.70 → 0.42–0.46, bolused meals unchanged. Outcomes on clean time move within training noise: TIR −0.5 / +1.2 /
    +1.2, t<54 +0.01 / +0.06 / 0.00, runaway runs 1 / 3 / 1 → 0 / 3 / 1. A second pass refitted on the calibrated model's
    own rollouts adds nothing (the rates do not feed back much through state), so one pass is the recipe. What is left:
    the top announcers still come out near 4 a day against 6 in the labels, and the worst misses are people whose rate
    changed between the training and held-out months (i010: 0.11 corrections a day in training, 1.43 held out), which
    a person's own history cannot predict.
40. **Settings edits are natural experiments only once the shift in need that prompted them is separated out.**
    Tier 3(c) test (`runs/2026-10-13-ice-change/`): 70 pilot edits that moved day-average basal, ISF or CR by >= 10% or
    the target by >= 10 mg/dL and then held 14+ days; 55 scored (on model people, replay within 10 TIR of the field's
    level). Each 13-day window either side runs with the before and the after settings (the other side's dated
    segments shifted 14 days), replay arm and the three 3000-batch v31 models with per-person rates (3 seeds); predicted
    change = after minus before in the same window. Taken at face value both arms overstate every edit 1.6-2.8x and
    get ISF raises backwards (11 edits: field mean -2.8 mg/dL, predicted +8 to +10). But edits answer a change: the
    clean-ICE level shifts with them (ISF raised: median ICE -3%, insulin -3%; lowered: +8%, +7%; i192 ISF x1.87 with
    ICE -23%), and the shift correlates -0.32 with the predicted edit effect. Regressing the field change on both,
    the edit's coefficient is about right for TIR (replay 0.79, generator 0.90) and mean (0.60 / 0.74); on the half
    of edits whose need held steady, TIR error 6.0 (replay) / 5.8 (generator) against 7.1 for predicting no change,
    slopes 1.05 / 1.46. Severe lows are where both fail: the t<54 coefficient is 0.18 / 0.25, so a predicted change in
    t<54 is 4-5x what the field shows, in the replay as much as the generator. The generator does not track the
    person's own shift from real history (its post-after minus pre-before run: r 0.43, error 12.2 vs 11.2 for no
    change); outcomes otherwise rank with replay (r 0.81-0.93). So for change prediction the generator so far adds
    little beyond replay; the t<54 response is the gap to chase. Config: donors outside config.csv run standard RC.
41. **Entries and boluses as their own events: each structural step fixed one coupling and exposed the next.**
    `runs/2026-10-13-ice-v3m/`, 3 trainings x 3000 batches on ice_v30 (PC), full closed-loop chain on the v31 harness.
    v3 tied a pulse to one summed entry and bolus, so the heaviest hands-on users were squeezed (i050: field 11 entries
    and 13 boluses a day, generated 3.7 and 5.8) and against the field record v3k generated 0.6x the entries, 2x the
    corrections and a quarter of the meal-bolus insulin (1.65 vs 6.0 U/day). In order:
    - **v3m** (entry and bolus heads apart from the pulse head, trained per-person logit offsets): held-out NLL 0.68-0.69
      vs v3k's 0.75-0.78 at the same length, entries per day right teacher-forced; closed loop 25% of entries have no
      pulse within -60/+120 min (field 16%), t<54 3.05. The field's unmatched 16-19% are labeler misses: ICE still rises
      after them, about half a matched entry's (Pete: an announced meal is almost always followed by a pulse).
    - **v3m2** (+ grams entered since the last pulse began, as input): orphans 20%, t<54 1.5 at the open-loop stage.
    - **v3m3** (an entry that starts a meal draws its pulse: delay, size | grams, peak, duration; eating-first pulses stay
      on the meal head): orphans 3%, delays / sizes / peaks / grams all within the field's quartiles. But one bolus head
      averaged over all steps learned P(bolus | entry) 0.23-0.38 where the data has 0.67-0.76 (entries are ~1% of steps),
      so 29% of generated entries were bolused vs 87%.
    - **v3m4** (bolus split: P(bolus | entry) scored on entry steps, P(bolus | no entry) on the rest, each its own trait):
      entries bolused 61%; manual insulin now matches the field (with an entry 6.8 vs 6.0 U/day, alone 2.6 vs 2.2,
      lone boluses 2.1 vs 2.0 a day); background ICE by glucose band matches (below-90 offsets 3-5 vs v3k's 13-23).
      Held-out clean t<54 still 2.38 / 2.10 (two trainings), TIR 62.4, mean 161-163. The lows sit 0-4 h after meal
      boluses (t<54 3.6-6.2% vs field 0.1%) and track the person's carb-entry ratio (Spearman 0.53): near-non-announcers
      get entries they never make (i012 212x, i056 59x, i010 11x), because the trained trait's prior (sd 1) cannot reach the
      logit offset of about -5 they need. Fixes under test: per-person closed-loop rates on top, and a prior of sd 3.
    Also found on the way: long field disruptions are Loop running with CGM and no pump (99.7-100% of cycles pump data too
    old; simulator handoff 2026-10-13-ice-pumpless-disruptions): the person dosed with a device Tidepool does not see, so
    insulin there is unknown. The extract fills them with scheduled basal (Loop's net IOB sits at 0: its assumption, not a
    measurement), the harness delivers nothing (41 pilot donors, 32,773 h; i061 262 U in its last 56 days), and generated
    glucose ran into the thousands and into every closed-loop calibration. The plant now follows the field through
    disrupted steps, and v3m4wp masks bolus targets on those runs (dataset_v3.pumpless_slots), which otherwise taught the
    behavior traits "this person does not bolus".
42. **The generator widens its own background ICE in closed loop: exposure bias through every own-ICE input.** Fed its own
    closed-loop inputs, the background-ICE head predicts a 30-65% wider spread than fed real history (median sd, v3m4:
    i001 52 vs 40, i005 103 vs 65, i022 89 vs 54; v3k smaller, 54-72 vs 53-61), so generated glucose is 1.3-2.3x rougher
    than real CGM at 5 min, crosses 70 twice as often and goes deeper. Tests (`runs/2026-10-13-ice-v3m/`, `swap_test.py`,
    `input_review.py`, plant input dump PLANT_XLOG): moving one input onto its closed-loop distribution in a real stretch,
    only the 15-min CGM trend matters (+13.8 mg/dL/h for v3m4, +5.6 for v3k; every other input < 3); meal activity and
    glucose level change nothing. A v3m5 with background ICE on its own path without the trend inputs still widened
    (60 / 84 / 75 vs 35 / 65 / 38); restoring the real 30-min background-ICE average into closed-loop inputs removed it all
    (34 / 64 / 38). Each input built from the person's own recent background ICE (trend, the EMA, the glucose sequence)
    carries the model's own near-independent draws back in generation but only real, smooth ICE in training; the model
    reads its draws as a volatile state. Removing one channel moves the loop to the next. Real hour-scale volatility
    structure is matched (persistence 0.43 vs 0.44 / 0.39, recovery after a top-10% hour alike); the fault is minutes.
    Measured with a plant factor shrinking each draw toward the predicted mean (BGICE_SPREAD, a gauge, not kept): at
    0.7 the v3k models' TIR 62 -> 66-70, t<54 0.49-0.83 -> 0.05-0.32, mean still 161-168 (field 74.2 / 0.12 / 152): about
    half the TIR gap and all the excess lows, and the low calibrations then overshoot (they were patching this).
    Correlated draws (an AR(1) quantile, BGICE_RHO) made it worse (lows x2-5): persistent errors integrate further.
    Fix to build: train the background-ICE path on its own draws (scheduled sampling), so training sees what
    generation feeds it.
43. **Training the background-ICE path on its own draws (scheduled sampling) weakens the loop but fixes nothing; not kept.**
    `runs/2026-10-14-ice-freerun/`, ice_v32, v3m4 recipe (wide trait prior, pumpless mask), 3 seeds each, held-out at the
    open-loop stage, swap test on the logged closed-loop inputs (`swap_v32.py`). FREERUN=0.5 (`freerun.py`): up to half the
    batches also run day 2 of the window on the model's own background-ICE draws (glucose = real + the running draw-minus-
    real difference, derived inputs rebuilt as the plant builds them) and score the real next value. Closed-loop / real
    predicted spread 1.41 / 1.39 / 1.28 (baseline) -> 1.24 / 1.23 / 1.14, but mostly by predicting wider everywhere (real-
    input sd 64.8 -> 70.3 on seed 0); lag-1 autocorrelation of generated background ICE 0.30-0.32 -> 0.24-0.25 (field 0.48),
    glucose 5-min sd 15.4 / 14.6 / 14.6 -> 14.3 / 13.9 / 13.2 (field 8.3); TIR 57.9 / 57.0 / 56.6 -> 56.3 / 59.1 / 56.2,
    t<54 2.06 / 1.71 / 1.20 -> 1.67 / 2.14 / 2.20 (field 74.1 / 0.12). Scored against the real next value while its own
    history has drifted, the best the model can do is trust that history less, which flattens the dependence instead of
    making it right. Real 5-min smoothness has to come from conditioning on its own previous value through a channel that is
    the same in training and generation: next, the background ICE of the last slot as an explicit input (FEATURES_M2A),
    fed back as the draw in generation.
    Also: v3m4's explicit trait offsets stayed near 0 (sd 0.02 against the 1.0-1.4 logit spread of people's entry and lone-
    bolus rates), ranked right (Spearman 0.81-0.86) but carried by the profile vector, so rates came out compressed; under
    test: traits initialized at the person's shrunk observed rates (TRAIT_INIT, sd 0.3-1.0).
44. **Initializing each person's trait offsets at their own shrunk observed rates puts per-person behavior right in the model
    itself; kept.** ice_v32, v3m4 recipe, held-out at the open-loop stage, `actions_score.py` against the field record
    (`runs/2026-10-14-ice-freerun/`). TRAIT_INIT=1: each person's meal / entry / meal-bolus / lone-bolus logit offset starts
    at logit(own rate, shrunk by 20 events toward the pool) minus logit(pool rate), then trains as before. Per-person
    Spearman, baseline -> trait init (seeds 0, 1): carb entries 0.52 -> 0.96 / 0.93, boluses 0.62 -> 0.94 / 0.90,
    corrections 0.69 -> 0.92 / 0.89; median generated / field entries 0.92 -> 1.00 / 1.04; the near-non-announcer i012
    1.96 -> 0.44 / 0.55 entries a day (field 0). This replaces the post-hoc per-person rate calibration of LESSONS 39.
    Outcomes move within training noise (TIR 63.4 / 56.5 vs baseline 56.6-57.9, t<54 1.67 / 1.62 vs 1.20-2.06, mean 164 /
    177 vs 170-174): with behavior right, the remaining outcome gap is the closed-loop widening of LESSONS 42 (spread ratio
    1.28 / 1.39, unchanged).
45. **Background ICE given its own history through one exact channel (its previous value) and no indirect own-ICE inputs:
    the closed-loop widening is gone; kept.** v3m6 (`model_v3m.ICEGenV3M6`, FEATURES_M2A): background ICE on its own
    recurrent path that sees the previous background-ICE value (the real one in training, the plant's draw in generation,
    PLANT_FEEDBACK=sample) and drops the CGM trend, 30-min projection, heading-low, minutes below 70 and the 30-min EMA;
    behavior heads keep every input. ice_v32, kept recipe (LESSONS 44), held-out at the open-loop stage, seeds 0 / 1:
    closed-loop / real predicted spread 0.95 / 0.85 (trait-init arm 1.20-1.39); background-ICE lag-1 / lag-2 autocorrelation
    0.42 / 0.10 and 0.54 / 0.25 (field 0.48 / 0.19; before 0.31-0.34 / 0.04-0.05). Per-step glucose change on clean time,
    split by source (sd, mg/dL per 5 min, median donor, seed 0): background 6.6 vs 6.2, pulses 4.5 vs 4.0, insulin 3.5 vs
    2.8, total 7.8 vs 6.8. Two half-measures before it were not enough: the exact channel alongside the indirect ones (arm a:
    the model follows its last value as real data does, slope 0.38 vs 0.38, yet closed-loop ratio 1.19-1.25), and dropping
    the trend alone (v3m5: the loop moved to the EMA). Outcomes at the open-loop stage: TIR 62.7 / 61.3, t<54 1.96 / 2.01,
    mean 164 / 167 (field 74.1 / 0.12 / 152): the excess lows are not the loop and not a missing push near lows (background
    ICE below 60: real 51, fed real history 51, generated 64); generated people spend 6.6x the field's time below 60.
46. **Two closed-loop level faults behind v3m6's remaining gap: shared random streams, and each person's background level
    drifting through the exact channel.** (a) The plant seeded every random stream from the rollout seed alone, so all donors
    on a seed shared one slow-level path and one stream of uniforms for their event draws: the slow level averaged +2.55
    mg/dL/h over 72 runs (standard error 0.26) and every generated person moved together. Seeding from seed and donor
    (plant_v3, default on): slow level -1.07 (sd 4.2 across runs); v3m6 seeds 0 / 1 TIR 62.7 / 61.3 -> 62.8 / 64.2, mean
    164 / 167 -> 163 / 161, t<54 1.96 / 2.01 -> 1.89 / 1.87 (field 74.1 / 152 / 0.12). Every earlier pooled result had 3
    shared paths per arm, not 72 independent ones. (b) Between meals generated background ICE (slow level removed) runs
    +6-9 mg/dL/h above real from 2 h after a meal on, while fed real history the model is within +2 at every interval; so
    people arrive at meals ~20 mg/dL high (165 vs 144), Loop adds automatic insulin (2.85 vs 2.51 U in the 3 h after a meal
    bolus, 27.9 vs 23.9 U/day), and the tail stacks into lows 2-4 h after meals (t<54 5.5% vs 0.06%). Reverse swap: putting
    back the real glucose level or real meal activity changes nothing; putting back the real previous background ICE
    returns the predicted mean to its real-input value for every donor (i008 47.5 -> 32.5, real 31.5; i005 42.0 -> 53.1,
    real 54.1). It is not a one-way bias: each generated person's level wanders off theirs and holds for the month (+16 to
    -12), because the model follows its own last value and was only ever shown real ones, so it never learned to pull back.
    Under test: scheduled sampling on the single exact channel (arm h).
47. **Scheduled sampling on the single exact channel trades the 5-min structure for the day level; not kept. One channel
    cannot carry both timescales.** Arm h = v3m6 + FREERUN 0.5 with the model's own previous draw in the exact channel
    (`runs/2026-10-14-ice-freerun/`, 3 seeds, per-donor random streams, held-out open-loop stage), against v3m6 seeds 0 / 1:
    day-to-day sd of the daily background level 23.5 / 18.8 -> 16.0 / 20.1 / 15.8 (field 11.1); TIR 62.8 / 64.2 -> 63.4 /
    65.4 / 66.0, mean 163 / 161 -> 162 / 156 / 160, t<54 1.89 / 1.87 -> 1.49 / 2.31 / 1.92 (field 74.1 / 152 / 0.12, all
    within training noise); but background-ICE lag-1 autocorrelation 0.42 / 0.54 -> 0.13-0.14 (field 0.48) and closed-loop /
    real predicted spread 0.95 / 0.85 -> 1.19-1.32. Taught to pull back from its own drift, it leans on its last value less,
    and the minutes structure goes. Next: an exact channel per timescale (last value; own 6-h and 24-h background means), so
    the day-level pull-back is learned from real days (1-day persistence 0.39) without touching the 5-min one.
    Dial check on v3m6 (2 seeds, `runs/2026-10-14-ice-dials/`): announcement 1 / 0.5 / 0 moves entries 5.3 / 2.5 / 0 and meal
    boluses with them, eating within 4% (279-290 g-eq/day) and day spread unchanged; compression 1 / 0 / 3 moves sensor
    events 0.52 / 0 / 2.07 per 28 days and nothing else; slow-state 0 / 1 / 2 moves day spread 20.0 / 22.8 / 25.6 and
    nothing else, but most of the (excess) day spread is the model's own. No monthly-cycle dial yet.
48. **Any input built from the person's own recent background ICE lets the generated level drift, even an exact one; the drift
    is in the model's own dynamics, not the closed loop.** Run open loop for 7 days on its own background-ICE draws with every
    other input real (glucose, meals, actions; no controller, `openloop_days.py`, 8 donors): v3m6 day-to-day sd of the daily
    level 20.2 and mean level 56.8 mg/dL/h against real 10.1 / 38.3; v3m7 (+ own 6-h and 24-h means, exact channels) 28.2 /
    76.9. Fed real history the same model predicts a mean level of 41.4 (i022); fed its own draws (wider and right-skewed:
    90th percentile 151 vs 116), the level it infers wanders day by day (25 -> 69 -> 68 -> 52 -> 70 -> 60 -> 50, real 20-51).
    Interpretation, not proven: the recurrent state estimates the person's current level from recent background ICE, and big
    positive draws read as "level up". Not kept: v3m7 (held-out TIR 64.9 / 64.7 / 65.3, t<54 1.35 / 1.57 / 2.11, day spread
    21.9 / 21.0 / 19.3, within noise of v3m6), and v3m7 + free-run scored on the day-level mean only (FR_MODE=level, weight
    30: day spread 25.8 / 23.0, t<54 2.80 / 3.61, worse). Next: background ICE from exogenous inputs and glucose level only
    (v3m8), step-to-step dependence from the plant's correlated draws fitted to real data, day level from the slow process:
    stationary by construction.
49. **Glucose history is an own-history channel too, but the lows need it; and the slow-level process now double-counts the
    day level.** v3m8 (background-ICE path from exogenous inputs plus glucose, no explicit own-history input; plant draws
    correlated by a fitted BGICE_RHO): the fitted normal-score lag-1 was only 0.07, because a recurrent net fed the glucose
    sequence recovers recent ICE by differencing it, and the closed-loop widening came back (spread ratio 1.55, t<54 4.75,
    seed 0). v3m9 (glucose out of the recurrent path, the current reading only at the output head): spread ratio 1.07, lag-1
    0.47 with the fitted draw correlation 0.40 (field 0.48), but t<54 6.16, TIR 53.8, lows lasting a median 80 min (field 35,
    v3m6 65); recovery from a low needs glucose history (how long it has been low, how fast it fell). Neither kept; v3m6
    stays. Day level, split (v3m9 seed 0, 12 donors, mg/dL/h day-to-day sd): generated total 20.7 = predicted mean on
    closed-loop inputs 9.9 + draws' deviation 10.7 + slow process 9.8; real total 12.3 = predicted mean (fed real history)
    5.8 + residual 10.5. The draws already carry the real residual day variation; the slow process, fitted when the model
    had none of its own, adds ~10 on top. Generated people's meals vary day to day as real ones do (CV 0.28 vs 0.30), and
    excluding glucose < 90 leaves the day spread unchanged, so neither behavior nor lows drive it. v3m9 run open loop with
    every input real: level 37.1 vs 38.3, day spread 6.8 (white draws, no slow process).
50. **Drop the slow-level process with the v3m6 generator; kept (harness setting).** The draws already carry the real residual
    day variation (LESSONS 49). v3m6 seeds 0 / 1 held-out, per-donor streams, slow process on -> off: TIR 62.8 / 64.2 -> 64.1 /
    65.6, t<54 1.89 / 1.87 -> 1.66 / 1.71, mean 163 / 161 -> 162 / 157, day-to-day sd of the daily background level about
    19-24 -> 18.4 / 18.9 (field 74.1 / 0.12 / 152 / 11.1). The remaining day excess is the predicted mean varying by day on
    closed-loop inputs (9.9 vs 5.8 real). Next: Pete's observation (2026-10-14) that ICE is the net of two larger streams that
    partly cancel, an outside stream that does not respond to glucose and a behavior stream that does; a model of the net
    cannot say how the cancellation shifts when the controller changes (the over-predicted edit effects of LESSONS 40 fit
    stronger real compensation). Two-stream generator: a latent outside stream with fitted persistence, generated rather than
    inferred from its own past, plus a memoryless reaction to observable state.
51. **The two-stream generator (v4) is not kept: the outside stream needs a slower component than one day-scale AR(1) can
    give.** v4 (exogenous level and scale from a recurrent net with no glucose or ICE input, a memoryless reaction to the
    observable glucose state, fast + slow latent AR(1), exact Kalman likelihood): seeds 0 / 1 held-out TIR 60.8 / 59.4, t<54
    2.22 / 2.64, day-to-day sd of the daily background level 19.5 / 19.7 (v3m6 64.1 / 65.6, 1.66 / 1.71, 18.4 / 18.9; field
    74.1 / 0.12 / 11.1). Fitted on 24-h windows the slow component cannot separate a day-to-day swing from a level offset
    between window and person (stationary sd 14.9 vs a real day-level residual of 12.1). Refitting its persistence over each
    donor's last 60 training days (networks frozen): a 5.6-h half-life, day spread 17.2, TIR 60.2, t<54 2.11, still not
    better than v3m6. Pooled real day variance against v4's predicted level: 6546 = predicted 1396 + residual 6192 + 2 cov
    -1042 (corr -0.18), a small cancellation, not the large one the two-stream idea expects at the day scale. Not pursued
    further until the shared outcome gap below is understood.
52. **Every variant shares one outcome gap (TIR 60-66 vs 74, t<54 1.5-2.6 vs 0.12, ~20% more insulin than the field); the
    plant's insulin response is not its cause.** PATIENT_INSULIN_GAIN (insulin away from the person's typical rate, TDD/24,
    acts at a gain) on v3m6 seed 0: gain 1 / 0.8 / 0.6 -> TIR 64.1 / 63.6 / 60.5, t<54 1.66 / 1.46 / 1.57, mean 162 / 164
    / 166, insulin unchanged (39.5-40.1 U/day). The overnight fasting slope of background ICE on ISF x insulin activity is
    +0.43 (163 donors), but closed-loop confounded, so not evidence of a gain below 1. What is too big is the generated ICE:
    total 9-14% above real, mostly in pulses (v3m6 seed 0, median donor-day: pulses 41.2 vs 35.4 mg/dL/h, background 34.0
    vs 32.8). By source: meal-head (unannounced) pulse starts 5.55 vs 4.21/day; entry-started 3.08 vs 2.93; size per pulse
    within ~9% once the 0.50/day labeled entries with an unfitted (unknown-size) pulse are allowed for; starts at glucose < 80
    0.62 vs 0.12 (more time low). The meal-start hazard runs ~1.3x the field at every glucose band 70-250+, so it is not the
    state distribution. Teacher-forced on real inputs the calibrated head is right (4.45 vs 4.50/day held-out), so the excess
    comes from closed-loop inputs. Swap test (meal_swap.py, 24 donors): expected starts 4.36/day on real inputs, 5.13 on
    the rollout's own; real inputs with only the background-ICE channels from the rollout 5.32. Why: the labeler starts a
    pulse where ICE begins to rise, so a real meal-head start is preceded by a background-ICE dip (-0.6 sd 10 min before
    onset, 40 donors); the behavior heads learned "dip -> meal" and in generation read it off the model's own draws.
53. **The behavior path no longer sees background ICE (v3m10); kept.** A person sees glucose, not ICE, and the only thing the
    behavior heads could learn from background ICE was the labeler's trough-then-rise onset (LESSONS 52). v3m10 = v3m6 with
    bgice / bgice_ok / bgice_ema masked from the behavior path (the ICE path unchanged). Seeds 0 / 1, held-out, kept harness:
    unannounced meal starts 4.33 / 4.43 per day (labeled 4.21; v3m6 5.55), entry-started 2.74 / 3.02 (2.93), generated
    pulse grams 241 / 236 per day (v3m6 282); calibration offsets shrink (meal +0.07 vs +0.15, entry +0.01 vs +0.16); the
    swap test's closed / real ratio 1.13 / 1.11 (v3m6 1.18), the rest from the pulse and glucose channels. Clean-time
    outcomes, v3m6 -> v3m10: TIR 64.1 / 65.6 -> 67.0 / 65.2, t<54 1.66 / 1.71 -> 1.95 / 1.58, mean 162 / 157 -> 159 / 158,
    insulin 39.7 / 37.4 -> 38.0 / 36.8 U/day (field 74.1 / 0.12 / 152 / 33.1), 5-min quantile distance 16.6 / 13.5 -> 13.8 /
    14.2, hourly 18.0 / 18.6 -> 17.3 / 17.6. Kept for the structure fix; outcome changes are within seed noise. The t<54
    gap (1.6-2.0 vs 0.12) is not from meal-start counts.
54. **Excess lows sit after boluses; refitted pulse shapes are right but not kept, and meal order is not the cause.** v3m10
    seed 0, held-out: low crossings within 3 h of a manual bolus 0.87 vs 0.39 per day, beyond 5 h 0.41 vs 0.51 (the
    generator has fewer lows away from boluses). A generated meal bolus is followed by glucose < 70 within 3 h 26% of the
    time, 8% in the field; per lone bolus 0.13 vs 0.08. Not the cause, each measured: entered grams (25 vs 25 per meal
    bolus), insulin in the first 30 min (+3.2 vs +3.1 U IOB), pulse grams per entered gram (generated 1.69, field 1.30),
    drawn pulse shapes (size-normalized mean kernel within 0.1/h of the labels at every hour), meal order (eating before
    the bolus in 27% of generated vs 26% of field meal boluses, and generated lows are 2-3x the field's in both orders).
    The labeler's pulse kernel was too slow (rebuilt from the peak and run length of 35-min smoothed excess it missed
    12 / 23 mg/dL/h at 15 / 30 min after onset; a per-meal least-squares fit leaves -2 / +3, meals.py fit_shapes,
    ice_v32f), but retraining v3m10 on those labels made outcomes worse, TIR 61.9 / 62.2, t<54 2.42 / 2.10 (v3m10 on the
    old labels 67.0 / 65.2, 1.95 / 1.58): the early meal ICE moved from background into the pulse, and the generator's
    pulses still rise no faster after a meal bolus (pulse ICE at 30 min 58-60 vs 71 labeled). The labeler keeps the fit;
    the models stay on ice_v32 until the post-bolus gap is understood. Background ICE response to glucose state (band x
    15-min trend, next 30 min) matches the field within a few mg/dL/h everywhere; total ICE quantiles match (median 58 vs
    52); the background is 5 mg/dL/h higher and wider above (90th 96 vs 87, sd of hourly means 41 vs 35), and Loop
    delivers ~15% more insulin. Excess lows come at every daily background level, not only low days (1.5 vs 0.95 per day
    in the middle half, 1.4 vs 0.65 in the 75-95th band).
55. **Background ICE needs memory, and fed its own draws the memory compounds: moving the previous value out of the
    recurrent path (v3m11) is not kept.** v3m10 is calibrated one step ahead (real values above its predicted 90 / 95 /
    99th percentiles 9.9 / 5.0 / 1.0% of the time, in every band of the previous value), but generated background stays
    correlated too long (0.08-0.10 at 35-60 min vs 0.04-0.06 real) and its hourly means spread wider (sd 41 vs 35). Swap
    test on the predicted mean (v3m10 seed 0): hourly sd 28.2 on real inputs, 33.5 on the rollout's own, 26.3 with only
    the previous value restored, 32.1 with only it taken from the rollout; the glucose, pulse, meal, entry, bolus and
    clock groups each move it < 1. v3m11 (the previous value at the output head only): seeds 0 / 1 clean-time t<54 1.24 /
    0.98 (v3m10 1.95 / 1.58), TIR 66.9 / 62.3, mean 155 / 167, but the 5-min distance fails its ceiling (36 / 41 vs
    ceiling 28; v3m10 14), the draws widen (1st / 99th percentile -124 / 192 vs -79 / 153 real), correlation is now too
    short (0.02-0.05 at 10-60 min) and hourly means spread wider still (46). Without memory the model covers what it
    cannot track with wider draws. The lows respond to the correlation structure (t<54 fell with it), so the target is
    memory that matches real persistence at 30-60 min, not less memory.
56. **The post-bolus low excess is the same in every architecture, so it is not background-ICE persistence; meal boluses
    are sized right.** Lows within 3 h per meal bolus: v3m6 / v3m10 / v3m11 / v4 0.16 / 0.16 / 0.16-0.19 / 0.17 against
    0.064 in the field, though v4 has the field's correlation at 30-60 min (0.04-0.06) and v3m11 too little. Delivered
    units per meal bolus 2.13 vs 2.22, per 10 g entered 0.95 vs 1.00 (median donor; per donor they track). Pulse grams
    track grams entered more loosely in generation (within-person Spearman 0.07 v3m10 / 0.12 v4 vs 0.19 field; sd of
    log(pulse / entered) 0.79 vs 0.65), a gap but a modest one. Shared by all: hourly-mean spread of background ICE ~40 vs
    35, and meal ICE after a meal bolus that rises slower (total ~100 vs 124 mg/dL/h at 30 min) and tails longer.
57. **Background ICE in the field is coupled to the field's own events; the early meal rise is not an insulin-timing
    artifact.** PLANT_REAL_BG=1 (diagnostic: the field's background ICE at the same time, meals and behavior generated),
    v3m10 seed 0: clean-time TIR 60.8, t<54 5.68 (generated background: 67.0 / 1.95), lows per meal bolus 0.24. After a
    generated meal bolus the real background stays flat (35 mg/dL/h), after a real one it rises to 69 at 30 min: the
    field's background carries components locked to its own meals, and with them out of step the controller fails worse.
    Not an insulin-model timing bump: after lone manual boluses (no entry within 90 min, no pulse starting -60..+120 min,
    7,793 boluses, all pilot donors) background ICE falls 20-25 mg/dL/h for 3 h after boluses under 3 U (given at highs
    that then ease) and stays near flat for larger ones; no positive bump while modeled insulin ramps up.
58. **The meal-locked rise in background ICE is learned and lost in closed loop; the loss is in the state the model brings
    to the meal, not in the meal's inputs.** Fed real held-out inputs, v3m10 predicts the rise after a meal bolus (mean 47
    -> 65 mg/dL/h by 30 min; real 45 -> 61). On its own rollout inputs it predicts 40 -> 36 at +10 min -> 52 at 30.
    Partial dependence on real events: holding glucose flat from the bolus raises the predicted rise (65 at 30 min), a
    larger pulse in progress (+0.12 scaled, the generated excess before the bolus) lowers it by 3; the same bolus and carb
    inputs move the prediction +3 from a real context and -3 from a generated one. The remaining difference is the
    recurrent state built from the model's own earlier draws (LESSONS 42-48), here at meals, where it matters for lows.
59. **Post-meal-bolus lows: not meal context, not onset timing.** v3m10 seed 0, held-out. Stratified, generated lows per
    meal bolus are 2.5-3x the field's in every stratum: pulse ICE already in progress at the bolus < 10 / 10-40 / > 40
    mg/dL/h 0.22 / 0.25 / 0.26 vs 0.09 / 0.09 / 0.08; glucose at the bolus < 120 / 120-180 / > 180 0.39 / 0.21 / 0.17 vs
    0.16 / 0.06 / 0.06. Halving the entry-to-pulse onset delay in the plant (PLANT_EOFF_SCALE=0.5, diagnostic) moved lows
    per meal bolus 0.162 -> 0.149 and clean-time TIR / t<54 67.0 / 1.95 -> 65.3 / 1.59, within noise. Drawn pulse shapes
    match their labels by source (entry-started and unannounced kernels within 0.05/h). Lone corrections (no entry within
    90 min, no pulse -60..+120 min) are not the problem: lows within 3 h 0.11 generated vs 0.16 field, background and
    glucose trajectories alike; but the generator gives 1.8x as many of them (427 vs 238 per 28-day run), a structure gap
    (corrections are rare on an automated system).
60. **Anatomy of the generated lows: a population-wide excess carried into the low by insulin, after meals; the response
    to the low itself matches.** v3m10 seed 0, held-out, per donor then median: 22 of 24 donors exceed 1% generated t<54
    (field at most 0.77% for every one; replay matches the field per donor). Per crossing below 70: chance of reaching 54
    0.45 vs 0.18, minutes below 70 30 vs 15, nadir 57 vs 62, crossings 1.08 vs 0.71 per day; at the crossing IOB above the
    overnight level 0.56 vs 0.15 U and insulin action (ISF x activity) 77 vs 57 mg/dL/h; ICE after the crossing 56 / 85
    vs 58 / 95 mg/dL/h at 0-30 / 30-60 min (the low response is close). In the 2 h before: automatic insulin over the
    overnight rate the same (+0.11 U), glucose the same (115 vs 114), a manual bolus before 40% vs 29% of lows, and ICE
    higher (48 vs 27 mg/dL/h): generated lows come after food and a bolus, field lows in quiet stretches. Per-person bar
    (field inside the range of 3 generated runs; 50% if faithful): TIR 12%, t<70 8-12%, t<54 8%, mean 21-29%, insulin 21%.
    Not a level bias: on the held-out month the model's predicted background mean is 0.2 mg/dL/h above the real one and its
    rollouts 1.4 above (median donor; real held-out 33.0, the 28 training days before it 39.1), so the extra insulin comes
    from how ICE moves, not from how much there is.
61. **Training noise of the kept recipe (v3m10, ice_v32, kept harness), three trainings.** Held-out clean-time TIR 67.0 /
    65.2 / 68.7, t<70 3.78 / 3.37 / 3.96, t<54 1.95 / 1.58 / 1.69, mean 159 / 158 / 152, insulin 38.0 / 36.8 / 37.2 U/day
    (field 74.1 / 0.86 / 0.12 / 152 / 33.1); 5-min quantile distance 13.8 / 14.2 / 12.3, hourly 17.3 / 17.6 / 17.3. Seed-
    to-seed sd: TIR ~1.8, t<54 ~0.19, mean ~4. A change is beyond training noise when it moves TIR by more than ~3 or t<54
    by more than ~0.4 on both of two seeds.
62. **Generalization check on v3m10: drawn people miss the population's tails and invert one co-variation; draw from
    real people, not a Gaussian.** DRAW_PERSON (a new person on each of the 24 hosts, 3 each, kept harness), against all
    168 trained people's field rates (held-out month): per-person entries / corrections per day, 10th / 50th / 90th
    percentile, real 0.12 / 3.09 / 6.94 and 0.10 / 1.07 / 4.25. A Gaussian over the profile and trait vectors drew 0.89 /
    2.59 / 6.14 and 0.54 / 1.71 / 5.82: the entry trait is bimodal (a group of non-announcers far below the rest), and a
    Gaussian puts drawn people in the gap. Now the plant draws a trained person other than the host, jittered by 0.3 x
    the population covariance (DRAW_MODE=kernel, the default; DRAW_MODE=gauss keeps the old draw): 0.58 / 2.88 / 5.0 and
    0.79 / 1.70 / 4.75, medians right, tails still pulled in. Co-variation among the 24 hosts: real people who enter
    more carbs have fewer severe lows (Spearman -0.31), drawn people more (+0.38 Gaussian, +0.13 kernel); drawn t<54
    median 2.2-3.1 vs 0.12. Rare correctors are not rare even for real people: teacher-forced on its own training days
    the model expects i056 (no lone boluses in 100 days) to make 0.62 a day, i033 (0.20) 0.68; the trait offset was fitted
    under a prior and step weights (LOWW) and cannot reach rare rates. Under test: traits refit by maximum likelihood on
    training days with the network frozen (fit_traits.py).
63. **Settings-edit natural experiments on v3m10 (tier 3c), two trainings, ice_v32, kept harness.** 70 edits (62 scored
    on 47 donors; 5 donors without meal labels drop out), replay + 3 runs per arm. The field's own change around a real
    edit is barely above its change around random days with no edit (TIR sd 11.4 vs 8.5, mean 16.3 vs 13.3), so per-
    edit correlations are bounded low. Predicted vs field change, seeds 0 / 1: mean glucose r 0.39 / 0.39, slope 0.85 /
    0.81 (replay r 0.32, slope 0.39); t<70 r 0.47 / 0.51, slope 0.80 / 0.73 (replay 0.48 / 0.48); TIR r 0.05 / 0.14,
    slope 0.16 / 0.52 (replay 0.24 / 0.49); t<54 r 0.21 / 0.26 (replay 0.15). With the need shift separated (field mean
    change ~ a x predicted edit effect + b x clean-ICE shift, 55 edits within 10 TIR of the field on replay): generator a =
    1.10 (replay 0.62), b ~1.0; on the steady-need half (28 edits) generator r 0.72, slope 1.46, replay r 0.71, slope 0.93.
    The generator sizes an edit's effect on mean glucose about right overall and a third small where need is steady;
    TIR and t<54 changes do not yet rank. Its own-settings level is off (TIR median -5.0 / -6.9 vs replay -0.2): the
    absolute gap of LESSONS 54-60.
64. **Refitting each person's behavior traits by maximum likelihood on their training days puts rare behavior right; kept
    (post-training step).** `fit_traits.py` (runs dir, beside calibrate_v3.py): network frozen, per person and head
    (meal, entry, b_with, b_alone) the logit shift d with sum sigmoid(logit + d) = events + 0.5 over the head's training
    steps, unweighted. Run after training, before calibrate_v3.py. Shifts are small for most people (median ~0, 90%
    within -0.4..+0.6) and large for the rare: non-announcers' entry -3 at the 5th percentile, i056's lone-bolus -4.6
    (no corrections in 100 training days, previously expected at 0.62 a day). The pooled calibration offsets then fall
    to ~0 (meal +0.03, entry 0.00, b_alone +0.05; before +0.15 / +0.16 / +0.33): what calibration did in bulk is now
    per person. v3m10 seeds 0 / 1, held-out: lone boluses per day for the rarest correctors i056 0.00 / 0.00 (field
    0.00; before 0.40), i033 0.19 / 0.12 (0.04; before 0.54), i039 0.64 / 0.52 (0.39; 1.11); outcomes within noise (TIR
    66.2 / 65.0 vs 67.0 / 65.2, t<54 1.77 / 1.52 vs 1.95 / 1.58); per-person pass rate (3 runs, 50% if faithful) mean
    glucose 29 -> 42 / 21 -> 33%, insulin 21 -> 29 / 21 -> 21%, t<54 8 -> 12 / 8 -> 12%, TIR 12% unchanged.
65. **Dial check on the kept generator (v3m10 seed 0, traits refit): all four dials move what they name.** 24 held-out
    donors, 2 runs per setting, median per day. Announcement 1 / 0.5 / 0: entries 3.90 / 1.90 / 0.00, boluses 4.65 / 3.51
    / 2.27, eating unchanged (pulses 7.2-7.3, 225-228 g-eq), day spread 20.9-22.4; TIR 66.0 / 65.6 / 61.3 and mean 160 /
    160 / 171 follow as consequences (unannounced meals go unbolused). Compression 0 / 1 / 3: sensor events 0 / 0.52 /
    2.07 per 28 days, all else within noise. Slow state off / 1 / 2: day-to-day sd of the daily background level 20.9 /
    22.7 / 25.6, behavior unchanged; t<54 1.88 / 2.19 / 3.79 (more day-level swing, more lows). Monthly cycle (new plant
    dial MONTH_CYCLE, off by default: a 28-day sinusoid in background ICE, amplitude x the person's ISF x TDD/24, random
    phase): at 0.2 the daily background level follows the cycle term (within-run correlation 0.41, sd of the term 10.5
    mg/dL/h) and so does daily insulin delivered (0.30); entries -0.04, meals -0.10, eating 218 vs 226 g-eq.
66. **Offense and defense (Pete, 2026-10-14), and the generator's missing anticipation.** Forces on glucose split into two
    teams: offense pushes glucose away from range (meals, exercise; mostly blind to glucose), defense brings it back
    (insulin, rescue carbs, a walk to bring a high down); the defense strengthens as excursions widen and how much it acts
    ahead of time is personal. Measured against that: the generator's offense matches (meal starts, sizes, shapes, timing;
    the dials leave eating alone) and its reactive defense at a low matches (ICE after a crossing below 70 close to the
    field), but its anticipatory defense is missing: generated lows start with 0.56 vs 0.15 U above basal and the model had
    no input that showed pending insulin (only glucose, its trend and a 30-min CGM projection; the old `eventual` input
    added labeled pulses still to absorb, a leak of food the person may not know of). Diagnostic PLANT_REAL_MEALS=1 (the
    person's real meals, entries and boluses replayed, background generated; v3m10 seed 0, traits refit): clean-time
    t<54 7.48, mean 125, lows per meal bolus 0.39; after a real meal bolus the generated background falls to ~2 mg/dL/h at
    60 min where the field's rises to 69 at 30: the field's background carries the defense in step with its own offense,
    and neither stream can be swapped in alone (with LESSONS 57). Under test: iob_net (ISF x IOB above the basal level,
    what Loop shows) as an input to both paths, FEATURES_M2I.
67. **Learning curve: more people do not close the outcome gap.** v3m10 kept recipe, traits refit, calibrated, scored on
    the same 24 held-out pilot donors (clean time, seeds 0 / 1). 84 donors (the 24 hosts + 60, 3k iterations): TIR 66.0 /
    64.3, t<54 2.28 / 1.68, mean 155 / 158. 168 (the pilot): 66.2 / 65.0, 1.77 / 1.52, 160 / 160. 527 (pilot + 359
    expansion donors labeled with the pilot's labeler version, 21b2c3c; 6k iterations): 60.3 / 61.8, 1.75 / 2.14, 171 /
    164 (field 74.1 / 0.12 / 152). Halving the people moves nothing beyond training noise; tripling them lowers TIR by
    4-5 and raises mean glucose by 4-11 on the pilot hosts, t<54 unchanged. Per-person pass rate on TIR 8-12% (84), 12%
    (168), 17-21% (527). Data volume is not what limits the lows; the gap is structural (LESSONS 60, 66). Expansion
    cohort (x001-x454, ETL v32, 452 exported, 359 with >= 56 clean days) is at ~/.loop-eval/ice_x32 (current labeler)
    and ice_x32o (pilot labeler); merged root ice_v32x; train_v3.py KEEP=<alias file>.
68. **Pending insulin as an input moves lows in the right direction; on both paths it is not kept.** v3m10 + FEATURES_M2I
    (iob_net to behavior and background paths), traits refit, seeds 0 / 1, held-out clean time: t<54 1.54 / 1.05 (v3m10
    refit 1.77 / 1.52), lows per meal bolus 0.138 / 0.124 (~0.16), IOB above basal at the start of a low 0.32 / 0.35 (0.56;
    field 0.15), chance a low reaches 54 0.42 / 0.40 (0.45; field 0.18); teacher-forced background NLL 0.581 / 0.551 (0.590
    / 0.591). But TIR 65.2 / 59.4 and mean 160 / 171 (v3m10 refit 66.2 / 65.0, 160 / 160): seed 1 runs high beyond
    training noise. Read as the background path taking high insulin as a reason for more ICE everywhere; under test:
    v3m12, the input on the behavior path only.
69. **The defense ramps with projected departure in everyone, and the generator squashes people toward the middle.** Per
    person, mean background ICE over the next 30 min (minus the person's mean) by PROJECTED glucose (glucose minus ISF x
    IOB above basal), held-out, v3m10 seed 0 traits refit vs field, 24 donors (defense_curves.py). Field median by band
    < 0 / 0-40 / 40-70 / 70-100 / 100-140 / 140-180 / 180-250 / > 250: +30 / +15 / +5 / -3 / -9 / -12 / -17 / -12;
    generated +23 / +14 / +7 / -1 / -5 / -8 / -12 / -10. The person-to-person spread at the low end is cut nearly in
    half: field 90th percentile person +57 / +40 / +22 / +13, generated +31 / +22 / +16 / +8. Per-person onset (highest
    projected band where the response first exceeds +20) agrees with the field at Spearman 0.25: the strong, early
    defenders are not the generator's early ones. Pete's frame (2026-10-14): how early each defense kicks in is personal,
    but with enough departure everyone's response ramps up. Next: a defense term on the background path, a learned ramp
    in projected departure that is zero heading into range or above (so it cannot become a resistance, LESSONS 68), with
    a per-person onset and strength refit by maximum likelihood on training days.
70. **Pending insulin on the behavior path only (v3m12): neutral, no regression.** Seeds 0 / 1, traits refit, held-out clean
    time: TIR 67.0 / 65.6, t<54 1.78 / 1.41, mean 157 / 160 (v3m10 refit 66.2 / 65.0, 1.77 / 1.52, 160 / 160); lows per
    meal bolus 0.145 / 0.136 (~0.16), IOB above basal at the start of a low 0.35 / 0.48 (0.56). Within training noise. The
    missing anticipation is not in logged or unannounced snacks (behavior) but in the background push (LESSONS 69); v3m13
    builds the per-person defense ramp on this base.
71. **A defense ramp keyed to projected glucose cuts severe lows by about half; kept (v3m13).** Background ICE gets a
    learned, monotone push in projected glucose (glucose - ISF x IOB above basal), zero heading into range or above, on
    top of v3m12 (pending insulin on the behavior path). Traits refit, calibrated, held-out clean time, seeds 0 / 1: t<54
    1.05 / 0.72 (v3m10 refit 1.77 / 1.52; beyond training noise on both), TIR 65.7 / 63.0 (66.2 / 65.0), mean 162 / 166
    (160 / 160), within noise though seed 1's mean is at its edge. Lows: chance of reaching 54 0.37 / 0.36 (0.45; field
    0.18), minutes below 70 20 / 20 (30; 15), IOB above basal at the start 0.06 / 0.20 (0.56; 0.15), lows per meal bolus
    0.135 / 0.135 (~0.16; 0.064). Learned ramp (seed 0): 0 at projected 120+, 4 / 7 / 14 mg/dL/h at 30 / 0 / -40. The
    median person's defense now matches the field (+32 / +31 vs +30 heading below 0); the strong end is still cut short
    (90th percentile person +39 / +42 vs +57) and the per-person onset still does not match (Spearman -0.16 / 0.05).
    The per-person onset and strength stayed at their starting values in training (rare lows, small gradient); refit by
    maximum likelihood on training days (fit_defense.py: onsets -12 to +34 mg/dL, strength 0.56-1.22) they change
    nothing beyond noise (seed 0: t<54 1.04, TIR 65.9, mean 159, 90th percentile person +38, onset agreement 0.19).
    Pete's frame (LESSONS 66, 69) holds: the missing piece was anticipation keyed to where glucose is heading. Still open:
    the individual spread of the defense, and the remaining post-bolus low excess (2x the field).
72. **After the defense ramp, the TIR gap is highs away from meals: background ICE wanders up too often.** v3m13 seed 0,
    held-out clean time, time above 180 as % of all time by context: within 3 h after an announced meal 13.1 vs 13.2
    (field), after an unannounced start 14.1 vs 14.0, otherwise 9.4 vs 4.3 (above 250: 3.9 vs 1.0). Highs that begin
    with no entry or pulse in the 3 h before: 0.71 vs 0.41 per day, median 30 vs 45 min, peak 194 vs 200, background ICE
    the hour before 46 vs 41 and during 66 vs 66 mg/dL/h, IOB above basal 0.4 vs 0.5 U. Post-meal highs match; the excess
    is the hour-scale wandering of the background (hourly-mean sd 41 vs 35, LESSONS 54-55), the model compounding its
    own draws. Under test: the two-stream generator (v4: outside stream from exogenous inputs and latent persistence, no
    own-draw memory; field persistence at 30-60 min, LESSONS 56) with its reaction seeing projected glucose (iob_net).
    Monthly-cycle dial at three settings (v3m13 seed 0, traits refit, 2 runs per setting): within-run correlation of the
    daily cycle term with the daily background level 0.34 / 0.41 / 0.81 and with daily insulin delivered 0.24 / 0.30 /
    0.67 at 0.1 / 0.2 / 0.4; with entries -0.01 / -0.04 / +0.05, meals 0.00 / -0.10 / -0.23; eating 224 / 218 / 225 vs
    228 g-eq a day at 0; day-to-day sd of the background level 19.9 / 23.1 / 30.2 vs 19.7. The dial scales and moves
    insulin need; t<54 0.93 / 1.16 / 2.26 follows as a consequence of the wider swing.
73. **The two-stream generator with a reaction that sees pending insulin (v4, FEATURES_M2V) is not kept.** Seeds 0 / 1,
    traits refit, held-out clean time: TIR 60.9 / 59.6, t<54 1.82 / 2.53, mean 167 / 168 (v3m13 65.7 / 63.0, 1.05 / 0.72,
    162 / 166). Time above 180 away from meals 7.2 / 6.6% of all time (v3m13 9.4, field 4.3) but after announced / un-
    announced meals 15.7-16.2 / 16.5-17.4 (13.1 / 14.1; field 13.2 / 14.0); lows per meal bolus 0.17 / 0.16. Background
    persistence matches the field at 30-60 min (0.04-0.07) but the 5-10 min lags run high (0.48 / 0.23 vs 0.40 / 0.11)
    and the hourly-mean sd stays wide (39.7-39.9 vs 35). Generating the outside stream without own-draw memory trims the
    non-meal highs a little; a free reaction network, even shown pending insulin, does not give the anticipatory defense
    that v3m13's shaped ramp does. v3m13 stays.
74. **Settings-edit test on v3m13 (seed 0, traits refit): on a par with v3m10, TIR changes begin to track.** Per edit,
    predicted vs field change: TIR r 0.22, slope 0.69 (v3m10 0.05 / 0.16 and 0.14 / 0.52); t<70 0.44 / 0.74; t<54 0.18
    / 0.15; mean 0.30 / 0.61 (v3m10 0.39 / 0.81-0.85). With the need shift separated: edit coefficient on mean glucose 0.87
    (v3m10 1.10, replay 0.62); the generator's own tracking run vs the field change r 0.54, slope 0.59 (v3m10 0.42 /
    0.51); steady-need half (28 edits) r 0.64, slope 1.41 (0.72 / 1.46). Own-settings level TIR -6.6 median (the absolute
    gap). One seed; a second is owed before reading the TIR gain as real.
75. **The defense's high side (v3m14) is neutral: the highs away from meals are not a weak defense.** v3m13 + a mirrored
    high-side ramp (downward push growing past projected 160-250). Seeds 0 / 1, traits refit, held-out clean time: TIR
    65.0 / 64.2, t<54 0.83 / 0.87, mean 161 / 162 (v3m13 65.7 / 63.0, 1.05 / 0.72, 162 / 166), within noise; time above
    180 away from meals 7.9 / 9.8% of all time (v3m13 9.4, field 4.3). The learned ramp acts above projected 250 (median
    -34 / -31 vs field -12 there, an overshoot) and leaves 180-250 at -12 / -14 vs the field's -17. The excess is in how
    often the background turns up away from meals (0.71 vs 0.41 episodes a day, LESSONS 72), not in how hard it is
    pushed back. v3m13 stays.
76. **The TIR gap is a closed-loop level excess of ~10 mg/dL/h, carried by the previous-value channel; it shows most
    overnight.** v3m13 seed 0, held-out. Overnight (00-06, nothing eaten since 21:00): background ICE 46.6 vs 23.7 mg/dL/h,
    glucose 164 vs 130, time above 180 29.8 vs 5.6%, night-to-night sd 31.9 vs 23.8. Time above 180 away from meals runs
    about double the field at every hour of the day. Model level on real inputs, matched steps: night 26.8 vs real 24.7,
    day 35.4 vs 36.1 (right); on the rollout's own inputs 35.2 / 46.3, the draws 34.2 / 45.0 (v3m10 alike: 33.1 / 42.3).
    Swap test on the level (matched clean steps): all real 33.9, all closed-loop 43.7; restoring the real previous
    background value alone 36.2; taking only it from the rollout 43.7; every other group (glucose, pending insulin, pulse,
    meal history, entries, boluses, clock) < 2. The model's own draws, read back as what background ICE just did, pull its
    level up (the drift of LESSONS 48, here as a steady offset). Under test: feeding back the predicted mean instead of the
    draw (PLANT_FEEDBACK=mean), to tell noise compounding from a biased mean.
77. **The level excess is noise compounding, not a biased mean.** v3m13 seed 0 with the plant feeding back the predicted
    mean instead of the draw (PLANT_FEEDBACK=mean, diagnostic): overnight background 18.8 vs field 23.7 (draw fed back:
    46.6), glucose mean 122, t<54 2.10, 5-min sd of background 20 vs 56, correlation 0.75 at 5 min and 0.39 at 30 (field
    0.40 / 0.07). Fed its mean, the model sits below the real level and turns sluggish; fed its draws, above. Its response
    to a previous value above the person's usual is stronger than to one below, so its own noise ratchets the level up.
    Under test: hiding the previous value on 30% of training steps (BGDROP), so the level is carried by context and the
    last value is only a local correction.
    Seed 1 does not confirm the TIR gain: TIR r 0.09, slope 0.29; t<70 0.32 / 0.67; t<54 0.07 / 0.07; mean 0.28 / 0.56;
    own-settings level TIR -5.2. On settings edits v3m13 is on a par with v3m10 (TIR r 0.22 / 0.09 vs 0.05 / 0.14), not
    better; the absolute level gap (LESSONS 76-77) is the larger obstacle to change prediction.
78. **Hiding the previous background value on 30% of training steps does not stop the ratchet; not kept.** v3m13 + BGDROP 0.3,
    seeds 0 / 1, traits refit, held-out clean time: TIR 63.5 / 65.1, t<54 0.96 / 0.48, mean 163 / 164 (v3m13 65.7 / 63.0,
    1.05 / 0.72, 162 / 166), within noise; overnight background 50.0 / 45.4 mg/dL/h (v3m13 46.6, field 23.7), time above
    180 away from meals 9.5 / 9.1% (9.4; 4.3). Taught to manage without its last value, the model still leans on it when
    it is there. For contrast, the two-stream generator (v4, LESSONS 73), whose outside stream never reads its own draws,
    holds the overnight background at 28.9 / 29.2 with night-to-night sd 23.2 / 25.6 (field 23.8), though its within-night
    hourly swings run wide (sd 19.7 / 22.8 vs 12.7) and its overnight glucose high (168 / 174 vs 130). Under test: v4r, the
    two-stream generator with v3m13's shaped defense ramp in its reaction.
79. **The two-stream generator with v3m13's defense ramp (v4r) is not kept.** Seeds 0 / 1, traits refit, held-out clean
    time: TIR 60.6 / 59.5, t<54 2.07 / 1.96, mean 167 / 168 (v3m13 65.7 / 63.0, 1.05 / 0.72, 162 / 166). Overnight
    background 31.0 / 35.5 mg/dL/h (field 23.7, v3m13 46.6) but overnight glucose 163 / 170 (130) and time above 180 there
    35%; within-night hourly swings 23.6 / 21.1 vs 12.7. The ramp learned weaker inside v4 (median person +22.5 / +23.8
    heading below 0 vs +32 in v3m13, field +30): beside a latent stream fitted by the Kalman likelihood, the defense
    shows up less in the background's mean. Next: v3m15, the exogenous level anchor inside v3m13.
80. **An exogenous baseline under v3m13 (v3m15) moves the level the right way on both seeds; kept as the base, a modest
    gain.** A small recurrent net on exogenous inputs only (clock, meals, entries, boluses, the person) adds a baseline to
    every background mixture mean; the background path reads its previous value as the deviation from the previous
    baseline. Seeds 0 / 1, traits refit, held-out clean time: TIR 65.2 / 66.8, t<54 0.83 / 0.95, mean 160 / 160 (v3m13
    65.7 / 63.0, 1.05 / 0.72, 162 / 166; field 74.1 / 0.12 / 152); overnight background 41.9 / 39.8 mg/dL/h (46.6; 23.7),
    overnight glucose 157 / 149 (164; 130), time above 180 away from meals 8.8 / 8.6% (9.4; 4.3); lows per meal bolus
    0.136 / 0.137; defense median +31 heading below 0 (field +30). Same direction on every level measure on both seeds, no
    regression; the TIR gain is near training noise. The level is still well above the field: the anchor holds part of it.
81. **With an exogenous baseline, taking the background's memory of its own values away fixes the level and breaks the
    5-minute shape (v3m16); not kept.** v3m15 with the previous deviation from the baseline at the output head only.
    Seeds 0 / 1, traits refit, held-out clean time: TIR 62.4 / 61.8, t<54 1.04 / 1.21, mean 165 / 164 (v3m15 65.2 / 66.8,
    0.83 / 0.95, 160 / 160). Closed-loop level excess +2.4 mg/dL/h (v3m15 +4.8, v3m13 +9.8), but the 5-min quantile
    distance 33.4 fails its ceiling (27.9; v3m15 12-14), background 5-min sd 89 vs 56, within-night hourly sd 28.7 vs
    12.7. As in v3m11 (LESSONS 55): without a memory of where the person currently stands relative to their baseline,
    the model widens every draw to cover it. Memory of the deviation is needed; it must not ratchet the level.
82. **A linear memory of recent deviations removes the level ratchet; without a deviation-aware shape the draws widen
    (v3m17); not kept, mechanism confirmed.** v3m15 with the recurrent background path blind to its own values and the last
    30 min of deviations from the baseline entering the mixture means linearly (learned AR). Seeds 0 / 1: closed-loop level
    excess +0.4 / +1.0 mg/dL/h (v3m15 +4.8, v3m13 +9.8); overnight background 28.6 / 30.4 (field 23.7), overnight glucose
    143 / 152 (130), time above 180 away from meals 6.8 / 6.8% (v3m15 8.8; field 4.3); TIR 65.8 / 65.4, t<54 1.41 / 1.09,
    mean 159 / 159. But the background's 5-min sd 110 / 99 vs 56, quantile distance 47.7 / 50.5 vs ceiling 27.9, hourly-
    mean sd 58 vs 35: blind to its own deviations, the shape cannot tell a calm stretch from a volatile one and every
    draw is wide. The ratchet is the asymmetric (nonlinear) response of the mean to the model's own values. Under test:
    v3m18, means from the exogenous path + linear memory, weights and scales from a path that sees the deviation.
83. **Means from the non-ratcheting parts but mixture weights from the deviation-aware path (v3m18): the ratchet returns
    through the weights; not kept.** Seeds 0 / 1: closed-loop level excess +4.3 / +5.8 mg/dL/h, overnight background
    45.9 / 36.1 (field 23.7); seed 0 has the shape right (5-min distance 15.9, background 5-min sd 75) but seed 1 does not
    (45.9, sd 106) and collapses (TIR 52.6, t<54 5.83); TIR 64.6 / 52.6. A mixture's mean is the weighted sum of its
    components, so a path that moves the weights moves the mean. Under test: v3m19, the mixture centred (its mean pinned
    to the exogenous mean + baseline + defense + linear memory; the deviation-aware path sets only weights, scales and
    component offsets relative to that mean, so it cannot move the level by construction).
84. **A centred mixture (v3m19) blows up in closed loop; not kept.** The mixture's mean pinned to the non-ratcheting parts,
    the deviation-aware path setting weights, scales and component offsets relative to it. Seed 0, held-out clean time:
    TIR 45.1, t<54 8.92, mean 181; background 5-min sd 275 vs 56, quantile distance 180 vs ceiling 27.9, within-night
    hourly sd 70 vs 13; closed-loop level excess +3.2. With the mean fixed the model fits the data by spreading its
    component offsets (far components at small weight), and in closed loop the deviation-aware weights move onto them.
    Summary of LESSONS 76-84: the level ratchet is the model's nonlinear response to its own recent values; a linear
    memory removes it (v3m17) but the shape then needs those values, and every route that lets them shape the
    distribution (weights, scales, offsets) has either brought the ratchet back (v3m18) or destabilized the mixture
    (v3m19). v3m15 (exogenous baseline, +4.8 residual excess) remains the base.
85. **An unsigned scale from recent deviation sizes does not narrow v3m17's draws enough (v3m20); not kept.** v3m17 + a
    common log-scale shift on every mixture component from |deviation| over the last 30 min and the recurrent state (mean
    and weights untouched by construction). Seeds 0 / 1: level holds (closed loop 30.9 / 30.8 vs real 32.7 / 33.5),
    overnight background 33.8 / 30.1 (field 23.7), time above 180 away from meals 6.3 / 7.3% (4.3); but background 5-min
    sd 81 / 102 vs 56, quantile distance 47.3 / 58.7 vs ceiling 27.9, hourly-mean sd 62 / 64 vs 35; TIR 64.7 / 65.5,
    t<54 1.54 / 1.47. The learned linear memory is moderate (lag-1 0.50, sum 0.67-0.69; correlation by lag near the
    field's), so the excess is the per-step distribution's width, not the memory. The size of recent deviations does not
    carry what the recurrent net reads from their full signed history. v3m15 remains the base.
86. **One-step self-feeding (the previous-value input replaced by the model's own draw on 30% of training steps) does not
    stop the ratchet; not kept.** v3m15 + SELFFEED 0.3. Seeds 0 / 1: closed-loop level excess +5.7 / +9.3 mg/dL/h (v3m15
    +4.8), overnight background 35.7 / 50.4 (field 23.7), overnight glucose 166 / 181 (130); lag-1 correlation of the
    background 0.28 / 0.30 (field 0.40), 5-min quantile distance 36.9 / 37.0 (ceiling 27.9); TIR 61.7 / 62.0, t<54 1.24 /
    0.70, mean 165 / 169. As with multi-step scheduled sampling (LESSONS 43): taught that its own draws are less
    informative, the model weakens the 5-minute dependence, and the level excess stays.
87. **Generalization check on v3m15 (seed 0, kernel draw): severe lows and the behavior tails much closer; one co-variation
    still inverted.** Drawn people (3 per host, 24 hosts) vs the real population, 10th / 50th / 90th: t<54 0.0 / 0.75 /
    5.2% (v3m10 draws 0.46-0.5 / 2.2-3.1 / 7.7-8.1; real 0.0 / 0.12 / 0.55); entries 0.36 / 2.66 / 6.75 a day (all 168
    trained people 0.12 / 3.09 / 6.94); corrections 0.36 / 1.38 / 5.41 (0.10 / 1.07 / 4.25); TIR 35 / 61 / 76 (52 / 74 /
    89); mean 134 / 167 / 224 (127 / 152 / 188), the level excess again. Real people who enter more carbs have fewer
    severe lows (Spearman -0.31); drawn people slightly more (+0.23).
88. **Routing the offense through the exogenous baseline only (v3m21) helps on both seeds; kept, new base.** v3m15 with
    every outside-event input (meals, entries, boluses, clock) feeding only the exogenous baseline (128 wide), and the
    recurrent background path seeing only the glucose state and its own deviation from the baseline. Seeds 0 / 1, traits
    refit, held-out clean time: TIR 66.8 / 68.4, t<54 0.66 / 0.52, mean 162 / 162 (v3m15 65.2 / 66.8, 0.83 / 0.95, 160 /
    160; field 74.1 / 0.12 / 152); closed-loop level excess +1.6 / +2.1 mg/dL/h (v3m15 +4.8, v3m13 +9.8); lows per meal
    bolus 0.104 / 0.100 (0.136; field 0.064), meal boluses followed by a low within 3 h 15.3 / 16.3% (17.8; 7.8); 5-min
    quantile distance 13.5 / 15.3 (ceiling 27.9), hourly-mean sd 38 / 39 (field 35); defense median +29 / +25 heading
    below 0 (field +30). Still short: the background's rise after a meal bolus (+12 / +13 vs +38 in the field), time above
    180 away from meals (8.1 / 7.6% vs 4.3), overnight background 37 / 44 (24). Pete's frame again: offense is exogenous.
89. **A level offset on the fed-back draw overshoots; apply it after feedback.** First calibration (v3m15 seed 0): the
    offset subtracted from each draw before it was fed back as the previous value. Round 1 measured a median excess of
    +2.9 mg/dL/h on the training window; with it applied, round 2 measured -6.8 (the correction went round the same
    previous-value channel that ratchets, with a gain well above 1), and the two-round offset added level: held-out TIR
    47.4, mean 172 (uncalibrated 65.2 / 160). Now the plant feeds back the uncorrected draw and applies the offset only to
    the ICE the body sees, so the model's own dynamics are unchanged and one measurement on the training window suffices.
90. **Level calibration (after feedback) on v3m21 changes nothing: what is left is the daily profile, not the level.**
    v3m21 seeds 0 / 1, one training-window measurement: median level excess +1.3 / -1.8 mg/dL/h (v3m15 measured +2.9),
    so the per-person offsets are small; held-out with them: TIR 66.3 / 64.1, t<54 0.68 / 0.53, mean 162 / 167
    (uncalibrated 66.8 / 68.4, 0.66 / 0.52, 162 / 162). The overall level is about right, but overnight (00-06, nothing
    eaten since 21:00) background runs 43.7 / 47.1 vs 23.7 and glucose 165 / 186 vs 130, time above 180 overnight 29 /
    46% vs 5.6%; so the daytime level runs low. The baseline's clock dependence, or the closed-loop path at night, has
    the profile wrong; a per-person offset cannot fix a profile. Calibration not kept (no gain); v3m21 stays.
91. **In v3m21 the ratchet survives at night, through the deviation channel.** Seed 0, held-out, 00-06 steps: predicted
    background mean on real inputs 27.3 mg/dL/h (real 24.7), on the rollout's own 32.5, drawn 32.3; daytime 33.6 / 35.2 /
    36.1 vs real 36.1, so over the whole day the level looks right (+1.6). Night-only swap test: restoring the real previous
    value alone 26.1; taking only it from the rollout 33.8; glucose, pending insulin, meals, entries, boluses, clock each
    move it by less than 2 the other way. The recurrent path's nonlinear response to its own deviation from the baseline
    still ratchets when nothing exogenous anchors it (no meals overnight). The open structural problem, narrowed: the
    deviation memory must be symmetric (linear, v3m17) for the level and still let the shape follow calm vs volatile
    stretches (v3m17 / v3m20 widened, v3m18 / v3m19 brought the ratchet back or blew up).
    Settings-edit test on v3m15 (seed 0, 61 edits; one lost to a killed plant process): mean glucose r 0.34, slope 0.78;
    TIR r 0.16, slope 0.56; t<70 0.32; t<54 0.02; own-settings level TIR -5.0. On a par with v3m10 / v3m13 (LESSONS 63, 74).
92. **A deviation path exactly odd in the mean, even in the shape (v3m22), does not stop the night ratchet; not kept.**
    v3m21 with the recurrent background path run twice (deviation history as is and sign-flipped): component means half the
    difference (odd), weights and scales the average (even). Seeds 0 / 1, traits refit, held-out clean time: TIR 60.8 /
    66.7, t<54 1.38 / 1.23, mean 167 / 158 (v3m21 66.8 / 68.4, 0.66 / 0.52, 162 / 162). Night (00-06) level: real-input
    prediction 25.2 / 26.5, closed loop 31.2 / 31.0 (still +5-6); overnight glucose 187 / 170 (130). The draws are skewed,
    so the deviations do not average zero, and an odd response to a skewed input still shifts the level; the symmetry also
    takes away any glucose-only push from the recurrent path. v3m21 stays the base.
93. **Clock-band level calibration (after feedback) on v3m21 changes nothing; generated nights fall too slowly, not start
    too high.** Offsets by 6-h band from training-window rollouts (median, seeds 0 / 1: 00-06 +5.8 / +4.9, 06-12 +3.6 /
    +0.9, 12-18 +0.4 / -3.6, 18-24 -3.7 / -6.6 mg/dL/h). Held-out: TIR 66.0 / 65.9, t<54 0.62 / 0.61, mean 162 / 165
    (uncalibrated 66.8 / 68.4, 0.66 / 0.52, 162 / 162); overnight background 30.4 / 35.3 (from 37-44; field 23.7) but
    overnight glucose still 170 / 160 (130). Glucose by hour (seed 0, uncalibrated): at 22:00 generated 168 vs field 177,
    then 169 / 160 / 147 / 141 at 0 / 2 / 4 / 6 h vs 150 / 142 / 129 / 128, with more insulin activity from 2 h on (1.27 /
    1.12 / 1.06 vs 1.12 / 0.98 / 0.80 U/h). More ICE than the background level shows pushes up overnight: likely the long
    generated meal tails (pulse ICE 3 h after a meal bolus 49 vs 35, LESSONS 88) from evening meals. Calibration not
    kept; v3m21 stays.
94. **Generated people eat more at night; behavior calibration by clock band fixes the entry profile but not the nights.**
    v3m21 seed 0, held-out, 00-06: meal grams 32.9 vs 23.5 g-eq a day (whole day 229 vs 196), at ordinary-to-high glucose
    (120-180: 13.2 vs 8.3, > 180: 9.3 vs 5.7; not rescues), meal starts per 6 h ~1.4x the field in every glucose band below
    180; unannounced starts 1.26 vs 0.96 a day, carb entries 0.22 vs 0.04. Night swap test: the meal head's expected night
    rate is LOWER on the rollout's own inputs (1.15 / day) than on real ones (1.28; actual 0.96), so the excess is in the
    head's daily profile, not closed-loop inputs. Teacher-forced on the 28 days before the hold-out (168 people): night
    entries expected 971 vs actual 408, meal starts 5110 vs 4904. calibrate_band.py fits pooled logit offsets per 6-h band
    for the meal and entry heads (seed 0: meal -0.04 / -0.08 / -0.05 / +0.07, entry -0.87 / -0.12 / +0.03 / +0.18); the
    plant applies them by local hour. Held-out seeds 0 / 1: TIR 67.9 / 68.5, t<54 0.64 / 0.54, mean 162 / 161 (uncalibrated
    66.8 / 68.4, 0.66 / 0.52, 162 / 162), within noise; night glucose unchanged (170 / 157 / 147 / 142 at 0 / 2 / 4 / 6 h vs
    field 150 / 142 / 129 / 128). Kept as part of the base (behavior profile closer, no regression). Overnight the excess ICE
    is split between meal pulses (20.6 vs 15.9 mg/dL/h) and background (31.9 vs 24.9).
95. **Insulin-needs dial sanity check: the generator moves the right way and is damped relative to frozen-ICE replay, as the
    field is.** Stock Loop, --candidate-insulin-needs 0.9 / 1.0 / 1.1, v3m21 seed 0 + clock-band behavior calibration (3
    runs), 24 held-out donors, clean time, median donor. Generator: TIR 63.7 / 67.9 / 70.6, t<70 1.64 / 2.16 / 2.89, t<54
    0.47 / 0.64 / 0.99, mean 166 / 162 / 155. Replay: 67.1 / 74.1 / 77.2, 0.28 / 0.99 / 3.99, 0.03 / 0.13 / 1.08, 166 / 153 /
    138. Both monotone and correctly signed; the generator responds about 70% (TIR), 50% (t<54), 40% (mean) of replay's
    amount: its person reacts to the dosing (more food, a stronger defense) where replayed ICE is frozen. The settings-edit
    test (LESSONS 63, 74, 96) puts the field's real change about where the generator predicts (slope ~0.95 for mean and
    t<70) and well below replay's prediction (0.39 / 0.48), so frozen-ICE replay likely overstates how much a dosing change
    moves outcomes. Requested via loopeval-algo with Pete's go.
96. **On real settings edits, v3m21 (+ clock-band behavior calibration) predicts the SIZE of the change about right for TIR,
    t<70 and mean glucose, on both seeds; t<54 still does not.** 61-62 edits, seeds 0 / 1, field change regressed on
    predicted change (slope 1 = right size): mean glucose slope 0.95 / 0.89, r 0.38 / 0.35 (replay 0.39, r 0.32); t<70 0.95 /
    0.91, r 0.53 / 0.43 (replay 0.48, 0.48); TIR 0.75 / 0.90, r 0.22 / 0.25 (replay 0.49, 0.24); t<54 0.22 / 0.28, r 0.22 /
    0.27, mean error 0.46 / 0.48 vs 0.30 for predicting no change (replay 0.09, 0.15). Earlier generators had slopes 0.16-0.85
    and TIR r 0.05-0.22 with seed-to-seed swings (LESSONS 63, 74). Correlations stay modest because the field's own change
    at an edit is mostly noise (sd 11.4 at edits vs 8.5 at random days); per-edit error is near the no-change baseline for
    the same reason. Frozen-ICE replay overstates every effect (slopes 0.09-0.49); with the insulin-needs check (LESSONS 95)
    this says a reacting person, not frozen ICE, is the right reference for dosing changes. Own-settings level still off
    (TIR -4.9 / -6.2 median).
97. **Per-person behavior offsets by clock band (fit_traits_band.py) are neutral; not kept. The slow overnight fall is not a
    behavior-rhythm problem.** On top of the pooled band calibration (LESSONS 94, which brought night entries to 0.08 a day
    vs 0.22 before and field 0.04, night meal grams 28 vs 33 and 23.5, but left night unannounced starts at 1.26 vs 0.96),
    each person's meal and entry offsets per 6-h band fitted by maximum likelihood on their training days. Seeds 0 / 1,
    held-out clean time: TIR 67.7 / 67.5, t<54 0.73 / 0.55, mean 162 / 161 (pooled band 67.9 / 68.5, 0.64 / 0.54, 162 /
    161); per-person t<54 pass rate 42 / 46% (50% if faithful); night glucose unchanged (168 / 155 / 146 / 143 at 0 / 2 / 4 /
    6 h vs field 150 / 142 / 129 / 128). Together with LESSONS 90 and 93 (level offsets, overall and by band): neither the
    background level nor the behavior rhythm, adjusted alone, makes generated nights fall as fast as the field's.
98. **The base had lost its closed-loop start-head calibration (LESSONS 23); restored, kept. Generated people were starting
    ~20% too many unannounced meals at every hour, and that, not the night rhythm, kept nights high.** v3m21 + pooled band
    calibration was calibrated on real inputs only. Held-out, seed 0: unannounced meal starts 4.8 vs 3.9 a day (139 vs 106
    g-eq), in every 6-h band; announced meals, pulse size, duration and peak all match. Overnight insulin effect matches
    the field (78 vs 75 mg/dL/h at 23 h); the field's glucose falls 23-02 h because evening ICE drops off (86 -> 53) faster
    than insulin, the generator's stays ~10 mg/dL/h higher (meal pulse and background both). calibrate_closed.py on
    rollouts of the 28 days before the hold-out: meal 4.80 vs 4.01 a day (offset -0.18), standalone boluses 3.48 vs 2.96
    (-0.16), entries and meal boluses within 5%. Seeds 0 / 1, held-out clean time (before -> after): TIR 67.9 / 68.5 ->
    69.0 / 69.0, t<54 0.64 / 0.54 -> 0.59 / 0.60, mean 162 / 161 -> 158 / 159, night glucose 161 / 162 -> 150 / 146
    (field 130), night background ICE 43 / 42 -> 37 / 37 (field 24). Every new base needs the closed-loop step, not only
    the teacher-forced one; the remaining night gap is in the background level (37 vs 24), not in meal counts.
    Change test on this base (tier 3c, 62 edits / 47 donors), seeds 0 / 1: slope of field on predicted change TIR 0.62 /
    1.21, t<70 0.97 / 1.00 (Spearman 0.42 / 0.41, was 0.30 / 0.30), mean 1.11 / 0.88; t<54 0.23 / 0.19, still no rank.
    Own-settings level TIR -2.2 / -6.2 (was -4.9 / -6.2).
99. **The engine stacks Loop's automatic dose on a plant bolus at the same decision; real, but not the cause of the excess
    lows after boluses.** (additive's handoff, 2026-10-15-simulator-plant-bolus-autodose.) Auto-bolus donor i001, seed 0,
    held-out: 89% of the person's calculator boluses get an automatic dose at the same decision (88 U on 265 U over 28
    days, median step total 1.38x the recommendation). Sending the bolus one step later does not help: an auto-bolus user
    gets an automatic dose at nearly every step, so the bolus always lands on a decision made without it (63 U on 209 U).
    Stopgap until the engine orders them (simulator's): auto-bolus donors ask for ratio - 0.4 (PLANT_AUTO_AF via rollout
    NET_AF; approximate for the three GBAF donors). Seeds 0 / 1, clean time: TIR 69.0 / 69.0 -> 69.1 / 69.9, t<54 0.59 /
    0.60 -> 0.61 / 0.59, mean 158 / 159 -> 159 / 159, insulin 36.2 / 36.4 -> 35.8 / 36.3 U/day; lows within 3 h of a meal
    bolus 0.354 / 0.342 -> 0.329 / 0.333 a day (field 0.214). Loop takes the extra back on the next cycles and half the
    held-out donors use temp basal. Within noise; flag off by default, not in the base. The post-bolus low excess
    (1.6x the field) is elsewhere.
100. **The change test is robust to the donors' RC mode.** simulator recovered each pilot donor's RC mode by era (handoff
    2026-10-15-frontier-rc-switches): the 24 held-out donors already matched, but 15 of the change test's 70 edits sit in an
    integral-RC or switching era that was replayed as standard. change_run.py now takes the RC mode per edit window from
    rc_mode.csv. Rerun, seeds 0 / 1: model slope TIR 0.62 / 1.21 -> 0.58 / 1.01, t<70 0.97 / 1.00 -> 0.99 / 0.86, mean
    1.11 / 0.88 -> 1.08 / 0.68, t<54 0.23 / 0.19 -> 0.17 / 0.12; replay TIR 0.49 -> 0.48. Within seed noise: both arms of
    an edit share the mode, so it cancels from the predicted change, as the handoff expected.
101. **Making the baseline explain background ICE on its own (v3m23) buys the post-bolus rise at the cost of the level; not
    kept at either weight.** Teacher-forced, v3m21's meal-locked rise sits in the recurrent path (baseline -12 at 10 min after
    a meal bolus), so closed loop loses it (total ICE at 30 min 101 vs 124 field). v3m23 adds AUX x Gaussian loss of the
    baseline alone against background ICE. Full chain (traits, band, closed loop), held-out clean time, seeds 0 / 1 (base
    69.0 / 69.0, t<54 0.59 / 0.60, lows per meal bolus 0.111 / 0.108; field 74.1 / 0.12 / 0.064):
    AUX 0.5: TIR 65.8 / 66.9, t<54 0.67 / 0.79, lows per meal bolus 0.077 / 0.099; the rise is there (background 63-64 at
    15-30 min, field 47 / 69) but post-meal background stays high (52 vs 43.5 at 3 h, afternoons 171-179 vs ~160); fed real
    inputs it overshoots after meals (66 vs 61 at 30 min, 59 vs 49 at 75): baseline and recurrent path both add the rise.
    AUX 0.1: TIR 69.0 / 69.0, t<54 0.65 / 0.77, lows per meal bolus 0.098 / 0.103, rise 51 at 30 min. The post-bolus
    lows track the rise only weakly; t<54 does not follow them.
102. **Engine 11d1b77 (plant bolus before the automatic dose, 8e86860 + f11386e) adopted as the harness; outcomes within
    noise.** Verified on i001: plant received 285.65 U = trace 285.65 U of person boluses; automatic dose at those steps
    88 -> 0.35 U; automatic boluses still reach the plant (as basal-type entries). Base v32of{0,1}TcB2C held-out: TIR 69.0 /
    69.0 -> 69.2 / 69.6, t<54 0.59 / 0.60 -> 0.63 / 0.55, mean 158 / 159 -> 159 / 157, lows per meal bolus 0.111 / 0.108 ->
    0.105 / 0.106 (as LESSONS 99's stopgap predicted).
103. **The closed-loop background offset below 90 mg/dL, applied after feedback, roughly halves the severe-low excess on the
    v3m21 base; kept.** The step kept on v23 (calibrate_closed_bg.py, offsets above 90 zeroed) had dropped out of the v3m21
    chain. Fitted from training-window rollouts on engine 11d1b77: field minus generated background ICE by input glucose,
    seed 0, <60 / 60-70 / 70-80 / 80-90: +15.4 / +4.8 / +1.7 / +0.2 mg/dL/h (seed 1 +13.4 / +6.3 / +2.6 / +0.5). Applied
    to the ICE the body sees after the draw is fed back (PLANT_BGBAND_AFTER=1; before feedback it would ride the deviation
    channel, LESSONS 89). Held-out clean time, seeds 0 / 1: t<54 0.63 / 0.55 -> 0.44 / 0.31, t<70 2.23 / 1.90 -> 1.95 /
    1.67, TIR 69.2 / 69.6 -> 69.4 / 70.1, mean 159 / 157 -> 160 / 159; chance a crossing below 70 reaches 54 0.33 / 0.33
    -> 0.25 / 0.26 (field 0.18); worst donor i003 t<54 5.2 / 6.5 -> 2.6 / 3.6. Lows per meal bolus unchanged (0.11 vs
    0.064): the offset deepens the response once low, not how often a bolus leads to one. New base v32of{0,1}TcB2CG.
    Change test on the new base (engine 11d1b77, RC per edit window), seeds 0 / 1: slope TIR 0.76 / 0.65, t<70 1.10 / 1.28,
    mean 1.10 / 0.62, t<54 0.35 / 0.32 (was 0.17 / 0.12), t<54 mean |error| 0.36 / 0.38 (was 0.47 / 0.50; predicting no
    change 0.30). t<54 changes now move with the field at a third of their size, still not ranking.
104. **The generator compresses people's background spread toward the population's; a per-person spread factor fitted on
    the training window does not fix it, not kept.** Base v32of0TcB2CG, held-out, sd of hourly-mean background ICE, generated
    / real: calm low-insulin people too wide (i050 1.28, i003 1.23, i009 1.13), volatile ones too narrow (i012 0.72, i010 0.73,
    i017 0.75); median 0.94, Spearman of the ratio with TDD -0.47, people's order kept (generated vs real 0.74). The excess
    lows after boluses sit in the same people (i003 alone ~30% of the excess, then i040, i009, i050, i054, i004; replay
    matches the field for each), and lows away from boluses match (field 0.33, generated 0.35 a day). calibrate_spread_person.py
    scales each draw's deviation from its predicted mean by real / generated on the 28 days before the hold-out (0.78-1.38):
    seeds 0 / 1 TIR 69.4 / 70.1 -> 68.0 / 66.0, t<54 0.44 / 0.31 -> 0.69 / 0.46, lows per meal bolus 0.111 / 0.107 -> 0.139 /
    0.124; the widened people became the worst (i044, i017). Real spread is a fairly stable trait (training vs held-out
    Pearson 0.71; across people sd of log 0.23, within person 0.13), but the generated / real ratio is not (Spearman 0.38
    between periods), and the draw-level factor maps onto hourly spread only loosely. The fix belongs in the model's own
    per-person scale.
105. **Each person's one-step background spread is already right; the compression toward the population is a closed-loop
    effect. v3m24 (per-person log-scale) dropped.** Teacher-forced on the base (v32of0TcB2C), the likelihood-best per-person
    shift of every component's log-sd is within +-10% for the most compressed people, training and held-out alike (i003
    0.99 / 1.03, i050 1.04 / 1.09, i012 1.10 / 1.10, i017 1.07 / 1.05, i010 1.02 / 1.05; NLL gain <= 0.005 nats a step).
    v3m24's per-person scale embedding barely moved in training (|log| <= 0.008), like every per-person scalar table here:
    each person's row gets a step only when they are in the batch. With the one-step scale right, a calm person's hourly
    spread running 1.2-1.3x real (and a volatile one's 0.7x) comes from how the generator's own deviations persist and add
    up over an hour in closed loop, not from the width of each draw.
106. **Generated background ICE keeps too much 30-min memory, most for calm people; feeding back only part of each draw
    collapses the spread instead of shortening the memory, not kept.** Base v32of0TcB2CG, held-out, autocorrelation of
    5-min background ICE at 30 min: median 0.111 generated vs 0.072 field; calm donors 0.12-0.17 vs about 0 (i050 0.12 vs
    -0.02, i003 0.12 vs 0.00, i009 0.17 vs 0.02), and the excess tracks the hourly-spread excess (Spearman 0.67). Persistence
    is only partly a trait: between people sd 0.045, within a person across 28-day periods 0.041 (period-to-period Pearson
    0.63-0.81). PLANT_FB_LAMBDA=0.5 (the background path reads back mean + 0.5 x (draw - mean), the body gets the draw):
    seeds 0 / 1 TIR 77.5 / 75.0, t<54 0.06 / 0.07, lows per meal bolus 0.060 / 0.057 (field 74.1 / 0.12 / 0.064) because the
    draws lost their spread: 5-min sd 22 / 20 vs 67 / 59 (field 56), 30-min autocorrelation 0.42 / 0.41 (field 0.07), one donor
    at TIR 18. Fed its own smoothed history, the head predicts narrower draws, which feed back smoother still. Outcome
    matches that come from a generator too smooth to hold the shape bar are not wins.
107. **Free-running training on v3m21 (FREERUN 0.5) fixes the 30-60 min memory but loses the 5-min structure, and post-bolus
    lows get worse; not kept.** v32oj{0,1} through the base's full chain on engine 11d1b77, held-out clean time, against the
    base v32of{0,1}TcB2CG: TIR 69.4 / 70.1 -> 68.5 / 72.4, t<54 0.44 / 0.31 -> 0.60 / 0.58, mean 160 / 159 -> 159 / 153,
    lows per meal bolus 0.111 / 0.107 -> 0.122 / 0.139 (field 0.064). Background-ICE autocorrelation at 30 min 0.07 / 0.04
    (field 0.07, base 0.11) but at 5 min 0.14 / 0.11 (field 0.40, base ~0.36), 5-min sd 72 / 69 (field 56): the draws became
    nearly white. Seed 1's night background fell to 31.5 (base 37.7, field 24) and its TIR rose, yet severe lows rose on
    both seeds. With LESSONS 106: the excess lows after boluses follow the 5-min structure, not the 30-min memory.
108. **The generator's plant snapped onto field glucose at every field disruption, several times a day; it now follows the
    field only through disruptions of an hour or more (PLANT_FOLLOW_MIN=60), base refit, outcomes within noise.** Generated
    5-min glucose changes had heavy tails (sd 12.3 vs field 7.3, 99th percentile |change| 35 vs 23 mg/dL; robust sd 5.6 vs 5.2)
    although the generator's own net force matched the field's (99th percentile 22.9 vs 23.0): ~5 a day (up to 25) steps
    where glucose did not follow the force, each the plant re-anchoring to the field reading on a disrupted step. 85% of
    disruption runs in the held-out windows are under 30 min (median 10, ~3.6 a day; i035 15, i006 13), short enough to
    stay inside the 30-min clean-time windows, so field glucose leaked into the scored outcomes and Loop saw the snaps as
    real moves. Following only runs of >= 60 min (the long pumpless stretches the rule was written for): without refitting,
    lows per meal bolus rose (0.111 / 0.107 -> 0.124 / 0.118) - the snaps had been pulling generated people back onto the
    field's track, not causing the lows. With the closed-loop start and low-band calibrations refit under it (v32of{0,1}TcB2FG):
    TIR 69.6 / 68.4, t<54 0.40 / 0.38, mean 157 / 158, lows per meal bolus 0.113 / 0.107 (old base 69.4 / 70.1, 0.44 / 0.31,
    160 / 159, 0.111 / 0.107). Kept as the harness: the same outcomes, now reached without borrowing the field's glucose.
109. **Generated people overshoot large bolus recommendations, but that is not what drives the lows after boluses.** Field
    calculator ratios (requested / recommended, bolus decisions) depend on the recommendation's size: rec <= 0.3 U 34% deviate
    (median deviator x6, topping up), 0.3-1 U 25%, > 2 U 14-15% (median x0.76-0.84, trimming; 95th percentile x1.17 at 2-4 U,
    x1.0 above). The ratio head never sees the recommendation: generated share > x1.5 9.3% vs field 2.2% (rec > 0.3 U), 95th
    percentile x2.43 vs x1.0. A quantile map onto the field's ratio-by-recommendation (PLANT_RATIO_MAP) was not a valid test:
    the plant knows only Loop's recommendation at the start of the step, ~35% below the one the bolus meets at the end (i001
    1.0 vs 1.56 U, i039 1.35 vs 1.99), so boluses landed in the small-rec bands and overshoot rose to 16.7%. The bound test,
    every calculator ratio capped at x1.2 (PLANT_RATIO_CAP), base v32of{0,1}TcB2FG: lows per meal bolus 0.113 / 0.107 ->
    0.118 / 0.108, TIR 69.6 / 68.4 -> 70.2 / 68.6, t<54 0.40 / 0.38 -> 0.40 / 0.33. Ruled out as the cause; a faithful
    ratio rule would need the engine to apply it at the recommendation it computes.
110. **Generated people take lone boluses at the wrong glucose: the head is flat where real people correct when high. Bolus
    heads calibrated by glucose band; kept.** Base v32of0TcB2FG, held-out: at a lone bolus (no entry within 15 min) glucose
    median 147 vs 193 mg/dL field, trend +8 vs +26 per 30 min, 19% vs 7% taken below 100; within a glucose band the chance of
    a low in the next 3 h is the field's (100-250 mg/dL), so the excess came from where the boluses fall. Fed real inputs the
    lone-bolus rate is flat across glucose (0.10-0.12 an hour at <100 / 100-140 / 140-180 / 180-250 / >250) against the
    field's 0.11 / 0.09 / 0.10 / 0.13 / 0.26. calibrate_bolus_bg.py: pooled logit offsets per glucose band on the lone- and
    meal-bolus heads, teacher-forced on the 28 days before each hold-out (lone, seed 0: -0.45 / -0.43 / +0.02 / +0.53 / +0.85).
    Held-out seeds 0 / 1: lows per lone bolus 0.138 / 0.138 -> 0.099 / 0.105 (field 0.075), t<54 0.40 / 0.38 -> 0.37 / 0.31,
    TIR 69.6 / 68.4 -> 69.0 / 70.1, mean 157 / 158 -> 156 / 157; lone boluses 2.57 / 2.6 -> 2.85 / 3.13 a day (field 2.29)
    - more time high now draws more corrections; the closed-loop count calibration is refit on top. Meal boluses unchanged:
    0.114 / 0.105 lows per meal bolus vs 0.064, at the same glucose 1.5-2x the field's.
    Closed-loop start counts refit on top (v32of{0,1}TcB2FGUC): lone boluses 2.58 / 2.66 a day (field 2.29), TIR 69.8 / 70.0,
    t<54 0.42 / 0.35, mean 156 / 158, lows per lone bolus 0.106 / 0.112, per meal bolus 0.118 / 0.111; per-person t<54 pass
    rate 50 / 54% (was 38 / 50%, 50% if faithful). New base.
111. **After a meal bolus the field's meal hits early and fades; the generator's plateaus. A closed-loop meal-response kernel
    lowers post-bolus lows only through the food it adds; not kept.** Base v32of0TcB2FGUC, held-out, event average after a
    meal bolus: total ICE 86 / 123 / 122 / 110 / 103 mg/dL/h at 0 / 30 / 45 / 75 / 105 min (field) vs 85 / 100 / 106 / 108 /
    109 (generated); insulin action within 5 (ISF x activity 107 vs 112 at 60 min); field glucose +19 at 45 min and +24 at 75,
    generated +7 and +5. calibrate_meal_kernel.py (TOTAL=1): field minus generated total ICE after a meal bolus, 28 days
    before the hold-out, applied after each generated meal bolus to the ICE the body sees. Seeds' fitted shapes differ (seed
    0: +16 at 30 min then -5..-15 to 3 h; seed 1: +25 at 30 min, zero after 60). As fitted: lows per meal bolus 0.170 / 0.079
    (base 0.118 / 0.111, field 0.064), t<54 0.65 / 0.28 - the negative tail hurts. Early positive part only (first 60 min):
    0.099 / 0.079, t<54 0.35 / 0.30, t<70 1.74 / 1.47 (base 2.07 / 1.77), but TIR 69.2 / 68.0 (base 69.8 / 70.0), mean +2 / +3.
    The same early part with its area (6 / 11 mg/dL) taken back evenly over 1-4 h: 0.109 / 0.103, t<54 0.40 / 0.33, TIR 69.7 /
    68.8 - neutral. The low reduction came from net food per meal bolus, not the timing, at a TIR cost.
112. **Change test on the honest harness: effect sizes a little larger, glucose-band bolus calibration neutral; seed noise
    dominates.** Slope of the field change on the predicted, seeds 0 / 1 (TIR, t<70, mean, t<54): v32of TcB2CG (field
    snaps on) 0.76 / 0.65, 1.10 / 1.28, 1.10 / 0.62, 0.35 / 0.32; TcB2FG (follow-min 60) 0.89 / 0.54, 0.96 / 1.18, 0.80 /
    0.45, 0.39 / 0.15; TcB2FGUC (+ bolus heads by glucose band) 0.57 / 0.65, 0.93 / 1.20, 0.74 / 0.48, 0.24 / 0.30. The
    seed-to-seed range of a slope (~0.35) exceeds the differences between the two newer bases; against the old one, the mean
    slope falls (0.86 -> 0.61-0.63 averaged) and predicted spread rises (sd 5.9-7.4 -> 7.7-8.9 mg/dL): without the snaps
    onto the field, generated effects come out larger. t<54 mean |error| 0.40-0.42 vs 0.30 for predicting no change. The
    honest harness and the bolus calibration both stay; deciding between candidates on this bar needs more seeds per arm.
    Averaging the two seeds' predictions per edit (ensemble), slope TIR / t<70 / mean / t<54: snaps on 0.81 / 1.32 / 0.92 /
    0.49; honest 0.81 / 1.22 / 0.71 / 0.39; honest + bolus 0.75 / 1.15 / 0.71 / 0.33 (replay 0.50 / 0.47 / 0.44 / 0.10).
    t<54 changes come out 2-3x too large on every base, in step with generated t<54 running ~3x the field's level.
113. **A second pass of the low-band background calibration on the current base is close to a fixed point; small gain,
    kept.** Training-window rollouts of v32of0TcB2FGUC: field minus generated background below 90 mg/dL +2.2 / -0.9 / +2.6 /
    +0.9 (<60 / 60-70 / 70-80 / 80-90), added to the table. Held-out seeds 0 / 1: t<54 0.42 / 0.35 -> 0.39 / 0.27, t<70 2.07 /
    1.77 -> 1.79 / 1.64, TIR 69.8 / 70.0 -> 69.6 / 70.4, lows per meal bolus 0.118 / 0.111 -> 0.113 / 0.114. New base
    v32of{0,1}TcB2FGUCG. The same table shows background 10-12 mg/dL/h low above 250 (37 vs 30, 44 vs 33): left out, a
    high-band offset ran glucose away before (LESSONS ~33).
114. **The generator's remaining TIR and low gap belongs to people who log carbs; drawn people with their host's settings
    match the population's spread.** (a) Drawn people (DRAW_PERSON) ran a random other person's vector on the host's Loop
    settings and ISF, so they were mis-set: t<54 10/50/90th 0 / 0.44 / 3.04 (real 0 / 0.12 / 0.55), TIR 35 / 68 / 81 (52 /
    74 / 89). DRAW_MODE=self (a new person jittered around the host, settings fitting them as a real person's do): t<54 0 /
    0.36 / 1.38, TIR 58 / 70 / 84, insulin 9.6 / 34 / 53 (9.5 / 33 / 51), and TIR-insulin / mean-insulin co-variation now the
    field's (-0.36 / +0.30 vs -0.40 / +0.32). Still inverted: carb entries vs t<54 +0.29 (real -0.31), vs TIR -0.01 (+0.36).
    (b) The same holds for the real people's own runs (base v32of0TcB2FGUCG, thirds by field entries a day): few (1.0) field
    t<54 0.30 / TIR 66.8 vs generated 0.50 / 71.8; middle (5.5) 0.09 / 78.9 vs 0.56 / 68.5; many (9.9) 0.10 / 74.5 vs 0.33 /
    66.8. TIR shortfall vs entries Spearman -0.56. Non-announcers are already slightly too easy; the whole gap is in
    announced meals (entry, bolus, and the meal ICE behind them).
115. **Announced meals arrived too late and too big for their entries; mapping the entry-to-food delay onto the field's and
    scaling each person's meal size to their own entries closes the mean and half the TIR gap; kept.** Field announced meals
    (held-out, 24 hosts): logged before eating 51% (food a median 19 min after the entry, 90th percentile 50), after 49%
    (median 20 min late). Generated: entry-started meals 62%, food a median 34 min after the entry (90th 119); entries
    joining a meal already started 17% (median 35 min late); the delay head models only offsets >= 0 and draws them wide.
    Pulse size / entered grams is a personal trait (per-donor medians 1.2 over all donors, 1.46 for these hosts) and the
    generator's runs ~1.3x it (median 1.93). PLANT_EOFF_MAP (build_eoff_map.py): drawn delay quantile-mapped onto the field's
    delays for meals logged first (pre-hold-out, median 21.6, 90th 51). Alone, seeds 0 / 1: lows per meal bolus 0.113 /
    0.114 -> 0.096 / 0.099, but TIR 69.6 / 70.4 -> 69.7 / 68.2 (meals now land on time and are too big). A pooled size map
    (all donors, median 1.18) shrank these hosts' meals too far: TIR 74.9 / 75.3, mean 148 / 150, lows per meal bolus 0.153 /
    0.129. Per person instead (PLANT_SIZE_PERSON, build_size_person.py: field / generated median ratio on the 28 days before
    the hold-out, clip [0.5, 2], median x0.95): TIR 72.2 / 72.2, mean 152 / 153 (field 152), t<54 0.36 / 0.31, t<70 1.75 /
    1.79, lows per meal bolus 0.114 / 0.106; per-person TIR pass rate 8 / 17% -> 25 / 29%. New base: v32of{0,1}TcB2FGUCG +
    PLANT_EOFF_MAP + PLANT_SIZE_PERSON. Not yet modeled: eating before logging (49% of field announced meals vs 17%).
    Change test on the new base (two seeds' predictions averaged per edit): slope TIR 0.72, t<70 1.33, mean 0.73, t<54
    0.52 (previous base 0.75 / 1.15 / 0.71 / 0.33), t<54 |error| 0.36 vs 0.30 for no change. Per-person size factors exist
    only for the 24 test hosts; the change test's other donors ran at 1.0.
116. **Turning a share of logged-first meals into eat-first meals (food now, entry and bolus after the field's lag) makes
    both highs and lows worse; not kept.** Field announced meals: 49% logged after eating starts (lag median 24 min, 90th
    percentile 62, pre-hold-out); generated 17% (entries joining a meal already started). PLANT_EATFIRST=0.35 on entry-started
    meals, new base: seeds 0 / 1 TIR 72.2 / 72.2 -> 70.6 / 70.3, t<54 0.36 / 0.31 -> 0.42 / 0.37, lows per meal bolus 0.114 /
    0.106 -> 0.123 / 0.112, mean 152 / 153 -> 153 / 155. Real eat-first meals differ from logged-first ones in more than
    timing (field, pre-hold-out, medians, logged-first vs eat-first): pulse 36 vs 37 g-eq, entry 35 vs 30 g, pulse / entry
    1.08 vs 1.31, glucose at onset 129 vs 118, peak 40 vs 50 min, bolus 3.45 vs 2.90 U - started lower, logged smaller,
    dosed less. A timing-only swap keeps the logged-first meal's entry and bolus.
117. **The remaining TIR gap is in middle loggers, with a different cause per donor; a per-person background level offset
    trades it for lows again, not kept.** New base by thirds of field entries a day: heavy loggers now match (TIR 73.7 / 75.0
    vs 74.5), few-entry people a little easy, middle (5.5 a day) 66.2 / 68.8 vs 78.9, mean 161 / 160 vs 141; replay matches
    every one. Worst three: i008 background 43.7 vs 27.5 mg/dL/h; i017 meal food 368 vs 280 g-eq a day (size factor 1.25);
    i061 carbs entered 59 vs 117 g a day. calibrate_level.py on the 28 days before the hold-out (offset median +2.2, i008
    +16.7, i061 +10.2), applied after feedback: TIR 72.2 / 72.2 -> 74.8 / 71.9, t<54 0.36 / 0.31 -> 0.53 / 0.41, lows per
    meal bolus 0.114 / 0.106 -> 0.150 / 0.134. As in LESSONS 90, lowering a person's background level buys TIR with lows.
    Some per-donor gaps are the person changing between periods: i061 entered 52 g a day in its training window (generated
    68) and 117 in the held-out month. Grams per entry match the person in the training window (Spearman 0.87 over donors,
    generated / field median 0.97); there is nothing to calibrate there.
118. **Night level offsets by clock band work once the low-band background is refit on top of them; kept, with a cost in
    time below 70.** On the new base, per-person clock-band offsets after feedback (calibrate_level_band.py, 28 days before
    the hold-out; median -7.5 / -2.6 / -1.0 / +5.3 mg/dL/h at 00-06 / 06-12 / 12-18 / 18-24) bring nights to the field's
    (2 / 4 am 142-146 / 135-138 vs field 142 / 129; base 153-158 / 147-149), but alone t<54 rises 0.36 / 0.31 -> 0.49 / 0.38:
    the low-band offsets were fitted at the old level. Two more passes of calibrate_closed_bg (below 90) on top (shift after
    the second +1..+6, offsets settle at <60 / 60-70 / 70-80 / 80-90 +21 / +10 / +8 / +8 and +28 / +8 / +5 / +5): seeds 0 /
    1 TIR 72.2 / 72.2 -> 74.1 / 72.7, mean 152 / 153 -> 148 / 151, t<54 0.36 / 0.31 -> 0.37 / 0.25, t<70 1.75 / 1.79 -> 1.87 /
    2.08, lows per meal bolus 0.114 / 0.106 -> 0.133 / 0.122; per-person pass rate mean 21 / 25% -> 38 / 42%, TIR 25 / 29%
    -> 33 / 29%, t<54 38 / 50% -> 42 / 46%. Kept on the primary pair (TIR up, t<54 level or down); t<70 and post-meal-bolus
    lows are worse. New base v32of{0,1}TcB2FGUCGLBGG (+ PLANT_EOFF_MAP, PLANT_SIZE_PERSON).
    Change test on the new base (two seeds averaged per edit): slope TIR 0.63, t<70 1.34, mean 0.62, t<54 0.48, t<54 |error|
    0.34 (previous base 0.72 / 1.33 / 0.73 / 0.52, 0.36; no-change baseline 0.30). Within seed noise of the previous base.
119. **On the new base the early meal surge still trades TIR for lows; not kept.** After a meal bolus the base now matches
    the field's insulin action (ISF x activity 106 vs 107 at 60 min) and the meal's tail, but not the early surge (ICE 98 /
    106 vs 123 / 122 at 30 / 45 min; glucose +10 vs +24 at 75 min; 22% vs 14% of meal boluses below 70 within 4 h). The
    early-positive kernel of LESSONS 111 on v32of{0,1}TcB2FGUCGLBGG: per-seed fits (6 / 11 mg/dL of food) TIR 74.1 / 72.7 ->
    73.4 / 69.7, t<54 0.37 / 0.25 -> 0.31 / 0.23, lows per meal bolus 0.133 / 0.122 -> 0.111 / 0.084; averaged kernel (8.3
    mg/dL) for both seeds: TIR 72.4 / 70.8, t<54 0.33 / 0.18, t<70 1.74 / 1.72 (base 1.87 / 2.08), lows per meal bolus 0.106 /
    0.090, mean 152 / 155; per-person TIR pass 33 / 29% -> 29 / 12%. t<54 moves toward the field and TIR away from it by the
    same food.
120. **The refitted meal-shape labels (ice_v32f) make the current architecture worse too; not kept.** v3m21 trained on
    ice_v32f (v32fl0) through the base's whole chain on the current harness, held-out seed 0: TIR 72.2 (base 74.1), t<70
    3.65 (1.87), t<54 0.64 (0.37), mean 146 (148), lows per meal bolus 0.190 (0.133). Pulse ICE after a meal bolus now rises
    early (57 / 67 / 69 mg/dL/h at 30 / 45 / 60 min) but falls off by 105 min (52), and the background carries no early rise
    (37 at 30 min): the meal's ICE ends sooner than the bolus insulin. Same direction as on v3m10 (LESSONS 54, two seeds);
    seed 1's chain was interrupted and not rerun given the size of the effect (t<70 2x, post-meal-bolus lows +43%).
121. **Generated people's eating barely responds to glucose falling, and they eat too often while it rises; the meal-start
    head calibrated by glucose band x trend in closed loop, kept.** Base v32of0TcB2FGUCGLBGG, held-out, meal starts per hour
    by glucose and 15-min change (> 10 mg/dL down / flat / up): 80-100 field 0.83 / 0.29 / 0.09, generated 0.54 / 0.34 /
    0.24; < 80 1.03 / 0.44 / 0.14 vs 0.67 / 0.50 / 0.40; 100-130 0.60 / 0.23 / 0.06 vs 0.44 / 0.28 / 0.20; 130-180 rising 0.04
    vs 0.18. Falling raises the field's rate 2.3-2.8x, the generator's 1.3-1.6x. calibrate_closed_state.py (already in the
    plant, absent from the chain): shifts on the 28 days before the hold-out, falling > 2 mg/dL/min at 70-110 +0.46-0.48,
    rising 70-110 -0.83 to -1.0. Held-out seeds 0 / 1: t<54 0.37 / 0.25 -> 0.31 / 0.21, t<70 1.87 / 2.08 -> 1.66 / 1.80, TIR
    74.1 / 72.7 -> 73.1 / 73.1, mean 148 / 151 -> 149 / 152, lows per meal bolus 0.133 / 0.122 -> 0.131 / 0.121. New base
    v32of{0,1}TcB2FGUCGLBGGS. Lows after meal boluses still ~2x: the fall-response fix helps lows elsewhere.
    A second pass does not converge (shifts again +0.40 falling / -0.84 rising at 70-90) and is within noise: TIR 73.8 /
    73.6, t<54 0.31 / 0.21, t<70 1.83 / 2.01, lows per meal bolus 0.135 / 0.123; not kept. The field's starts include
    logged meals while the offset moves only the unannounced-meal head, so the gap it measures is not all its own to close.
122. **Counting only unannounced starts on both sides gives a cleaner trend calibration but loses the low improvement; the
    all-starts version stays.** UNANN=1 (calibrate_closed_state.py): smaller shifts (fall > 2 at 70-90 +0.31, rising -0.41 to
    -0.81; < 70 already matched). Held-out seeds 0 / 1: TIR 74.7 / 73.3, t<54 0.38 / 0.24, t<70 1.96 / 2.13, mean 146 / 152
    (all-starts version 73.1 / 73.1, 0.31 / 0.21, 1.66 / 1.80; none 74.1 / 72.7, 0.37 / 0.25). The stronger shift works by
    making unannounced eating while falling stand in for falling-glucose eating the generator under-draws among announced
    snacks too; a cleaner fix would condition the entry head on trend as well.
    Carb entries are also under-drawn while falling (< 100 mg/dL: field 0.40 / 0.22 an hour falling / flat, generated 0.27 /
    0.20; 70-90 falling fast 0.89 vs 0.26). The entry head calibrated by glucose x trend (HEAD=entry; shift +1.0 / +0.87 at
    70-90 / 90-110 falling fast, plant calib_entry_state) on top of the unannounced-only meal shifts: seeds 0 / 1 TIR 73.9 /
    74.0, t<54 0.44 / 0.28, t<70 1.89 / 1.87 - TIR up, lows up; not kept. Entries made below 100 mg/dL while falling: field
    232, median 15 g, 24% with a bolus within 15 min; generated (base, seed 0) 517, 16 g, 39% bolused. More entries while
    falling add bolused ones; the bolus-given-entry head needs the same state dependence.
    The bolus-given-entry head by glucose x trend as well (calibrate_bwith_state.py; field entries made falling fast are
    bolused 13-30%, flat or rising above 90 mg/dL 75-82%; shifts -0.39 to -0.91 falling, up to +0.5 otherwise), with the
    entry and unannounced-meal shifts: TIR 73.5 / 73.5, t<54 0.39 / 0.27, t<70 2.04 / 1.95 - still behind the all-starts
    meal-head shift alone (73.1 / 73.1, 0.31 / 0.21, 1.66 / 1.80); not kept. Of the trend calibrations tried, the cruder
    one is the best on lows; the per-head versions do not add up to it.
    Change test on the new base (two seeds averaged per edit): slope TIR 0.88, t<70 1.27, mean 0.68, t<54 0.63 (Spearman
    0.32), t<54 |error| 0.33 (no-change baseline 0.30); previous base 0.63 / 1.34 / 0.62 / 0.48 (0.23), 0.34. Best t<54
    change prediction so far.
123. **On the falling-glucose meal-start base the averaged early meal surge no longer costs TIR; kept.** The averaged
    kernel of LESSONS 119 (8.3 mg/dL of food, both seeds) on v32of{0,1}TcB2FGUCGLBGGS, held-out clean time, seeds 0 / 1
    (base in brackets; field TIR 74.1, t<54 0.12, t<70 0.86, mean 152): TIR 73.4 / 72.5 (73.1 / 73.1), t<54 0.24 / 0.16
    (0.31 / 0.21), t<70 1.57 / 1.50 (1.66 / 1.80), mean 152 / 153 (149 / 152), lows per meal bolus 0.103 / 0.094 (0.131 /
    0.121; field 0.064). Per-person pass TIR 29 / 21% (29 / 33), t<54 25 / 46% (33 / 33), mean 33 / 38% (29 / 33); the
    worst TIR donor, i044 (field 83, generated 62-66), is the same in both. Change test, two seeds averaged per edit: slope
    TIR 0.91, t<70 1.29, mean 0.68, t<54 0.66 (Spearman 0.40), t<54 |error| 0.32, t<70 |error| 1.20 (base 0.88 / 1.27 /
    0.68 / 0.63 (0.32), 0.33, 1.23; no-change 0.30, 1.41). On the old base the falling-glucose eating the generator lacked
    left meal-surge food to land on top of lows; with it calibrated, the surge's food fills the early rise instead.
    New base v32of{0,1}TcB2FGUCGLBGGSKa. Ensemble scorer: runs/2026-10-13-ice-change/score_ens.py.
124. **The per-person glucose gap is persistent and pulls people toward the population, but the meal labels' blind time
    explains little of it; three corrections, none kept.** Base v32of{0,1}TcB2FGUCGLBGGSKa, held-out clean time: generated
    minus field mean glucose per person correlates 0.93 between seeds (sd 14, |gap| 10.5 mg/dL), and its train-window value
    predicts the held-out one (Pearson 0.74-0.78, slope 0.85-0.92), so it is the generator, not the person changing. It
    tracks the total-ICE gap (0.75) and the hourly ICE spread (generated / field sd of 1-h means vs glucose gap 0.47-0.53;
    across people generated on field slope 0.52-0.54), not the background level, which calibrate_level_band already
    matches. One cause found: the meal target is 0 on every slot, but meals are labeled only where ICE is observed, so
    excluded time (i056 66% of its training window, i012 49%) reads as no meal; labeled pulses on observed slots are 1.0-2.8x
    their all-time mean. (Comparing pulses on observed slots only, as a first cut did, wrongly showed most people under-fed:
    generated meal food per day matches the labels, Pearson 0.86, slope 0.84.) Tests, seeds 0 / 1, against the base (TIR
    73.4 / 72.5, t<54 0.24 / 0.16, t<70 1.57 / 1.50, |gap| 10.5): (a) per-person unannounced meal-start rate matched on
    observed slots from train-window rollouts (calibrate_meal_seen_person.py; i012 +0.68, i056 +0.47, i039 -0.47): TIR 74.0
    / 72.5, t<54 0.25 / 0.15, t<70 1.73 / 1.76, |gap| 8.9 (i012 -17 -> +6) - the cuts for mostly-observed people add lows;
    (b) the meal trait refit by maximum likelihood on observed training steps, delta added (trait_meal_seen.py; median
    +0.14, up to +1.4 for the least observed): TIR 72.1 / 71.4, t<54 0.18 / 0.20, mean 152 / 154, |gap| 9.8; (c) (b) with the
    median removed: TIR 73.2 / 71.9, t<54 0.26 / 0.23, |gap| 9.9. The proper fix (meal target unknown where ICE is not
    observed, retrain) is owed on the next retrain; on these numbers it will not close the gap.
125. **A ratio bolus meeting a zero recommendation delivers nothing; turning it into the units draw is neutral, not kept.**
    The bolus mode label is the recommendation on screen (ratio only above 0.05 U, dataset_v3m), which the bolus head does
    not see: on the base v32of0TcB2FGUCGLBGGSKa 17% of generated person boluses are ratio boluses at a zero recommendation
    and deliver 0 U (field: every recorded bolus delivers; 23% of field boluses and 20% of generated are units-mode).
    PLANT_ZERO_UNITS=1 gives those the head's own units draw. Held-out seeds 0 / 1 against the base (TIR 73.4 / 72.5,
    t<54 0.24 / 0.16, t<70 1.57 / 1.50): as is 74.4 / 71.4, 0.27 / 0.23, 1.63 / 1.74; with the low band refit under it
    (calibrate_closed_bg below 90, offsets +21 / +16 / +8 / +8 and +28 / +13 / +5 / +5) 74.1 / 72.2, 0.23 / 0.18, 1.50 /
    1.71, lows per lone bolus 0.112 / 0.144 (base 0.115 / 0.132; field 0.075). Method note: counting field boluses from
    steps.bolus_manual_u > 0 overcounts several-fold (i044 11.6 a day against 2.2 recorded decisions; i003 26.8 vs 25.7);
    against bolus_decisions.parquet generated attempts match the field per person, so the "fewer, larger boluses" seen
    with the step count was the count, not the generator.
126. **Generalization on the current base: drawn people's lows now near the real spread, one co-variation still inverted;
    the post-bolus low excess is time spent near low, not the bolus.** (a) DRAW_MODE=self on v32of{0,1}TcB2FGUCGLBGGSKa (72
    drawn per seed vs the 24 real hosts), 10th / 50th / 90th: t<54 0 / 0.23 / 0.89 and 0 / 0.12 / 1.36 (real 0 / 0.12 /
    0.55; LESSONS 114 base 0 / 0.36 / 1.38), TIR 55 / 72 / 88 and 45 / 67 / 86 (52 / 74 / 89), insulin 9.5 / 34 / 53 (9.5 /
    33 / 51); corrections a day 0.3 / 1.5 / 5.5 (0.4 / 1.1 / 3.6). Real people who enter more carbs have fewer severe lows
    and more time in range (Spearman -0.31, +0.36); drawn +0.17-0.20 and -0.08-+0.03; the hosts' own runs are in between
    (t<54 -0.06-0.04, TIR +0.21-0.25). (b) Lone person boluses (no entry within 15 min), seed 0, against bolus_decisions:
    fewer than the field in every glucose band (1.4 vs 2.4 a day), smaller (median 0.21 vs 0.60 U below 90), as often near a
    meal start (below 90: 49% vs 58% within -30..+60 min), but followed by a low within 3 h more often (below 90 58% vs 20%,
    90-120 32% vs 22%). The chance of going below 70 within an hour from a given band matches the field (70-80 0.40 vs 0.38,
    80-90 0.18 vs 0.18, 90-100 0.09 vs 0.08), while generated people spend 36% more time at 70-90. So the excess lows come
    from how often a person is near low - the calm-people spread of LESSONS 104-106 (i003 alone t<70 12.5 vs 3.6) - not from
    what a bolus does or from the defense once there.
127. **The background path's excess 1-3 h persistence is its own, not closed loop's, and it is not the previous-value
    channel feeding back draws.** Open loop (openloop_vt.py): the background path run 7 held-out days on its own draws with
    every other input real, variance-time ratio Var(sum of k steps) / (k Var) on observed slots, 24 donors, base
    v32of0TcB2FGUCGLBGGSKa, three sampling seeds: 30 min 2.25 / 2.04 / 2.04 (field 2.03), 1 h 2.74 / 2.79 / 2.67 (2.13), 3 h
    4.81 / 4.98 / 5.15 (3.60); 5-min sd 69-76 (79); closed-loop rollouts 4.65 at 3 h against the closed-loop field's 2.76.
    Per-donor values move by up to +-1.5 at 3 h between sampling seeds, so single-seed per-donor reads are noise. Feeding the
    previous-value channel the predicted mean instead of the draw (8 donors) raises the 3 h ratio from 3.9 to 8.7 and halves
    the sd (37 vs 70): the draw's noise decorrelates the path rather than building persistence. The EMA channel is not an
    input of the background path (ICE_DROP), so ema_mean equals draw exactly. The excess therefore sits in the recurrent
    state's own slow drift beyond an hour.
128. **Pre-window bolus decisions were labelled as corrections at a clamped glucose (additive handoff 2026-10-21).**
    bolus_decisions.parquet starts 7 days before the export window; meals.label turned every unmatched row before the first
    step into a correction with bg = the first step's glucose. Fixed in meals.label (unmatched rows outside the steps are
    skipped; a pre-window bolus that matches a meal still attaches). Against HEAD: meals unchanged; corrections i003 502 ->
    463, i044 123 -> 109, i012 361 -> 290 (62 rows at one bg), median correction glucose i044 151 -> 185, i012 90 -> 234.
    Takes effect on the next relabel and retrain, with the meal-target mask owed from LESSONS 124.
    The v3m21 training targets do not read the correction labels: the fix reaches only the plant and calibrate_closed.
129. **Correcting 127: feeding the background path its own draws through the previous-value input does build the excess
    persistence.** openloop_vt.py OL_MODE=tf (teacher forcing: the previous-value input gets the real value, the path still
    draws) against draw on the same base and donors: the deviation part's 3 h variance-time ratio 5.06 -> 3.01, the total
    4.81 -> 2.51 (field 3.60). The exogenous baseline alone (3 h ratio 8.77, sd 19) moves too slowly to carry it. 127's
    prev_mean test swapped the draw for the predicted mean, which removes the draw's noise as well, so it could not separate
    the two. The persistence is therefore the closed recursion through the previous value, the same family as LESSONS 86
    (self-feeding 30%) and 107 (FREERUN), both not kept; a fix has to train the path on its own draws without losing the
    level, not drop the channel.
130. **Meal-target mask (MEALMASK=1, LESSONS 124) through the full chain: not kept; change prediction worse.** v3m21
    retrained with meal = unknown wherever ICE is unobserved (v32om0/1, gamepc), then the base's 13-step calibration
    chain (side files rebuilt from om0 train-window rollouts). Held-out, clean time, seeds 0 / 1 against the base (TIR 73.4
    / 72.5, t<70 1.57 / 1.50, t<54 0.24 / 0.16, mean 152 / 153): 72.0 / 71.9, 1.47 / 1.85, 0.22 / 0.28, 152 / 150; median
    per-person |mean gap| 10.2 / 10.0 against 7.8 / 6.1. The donors it targets move unevenly: i056 -27 -> -21, i012 -16 ->
    +15; i044 +30 unchanged. Settings-edit change test (62 edits), two-seed ensemble, r against the base ensemble: TIR 0.16
    (0.27), t<70 0.51 (0.55), t<54 0.22 (0.26; Spearman 0.21 against 0.40), mean 0.30 (0.32); per seed TIR r 0.14 / 0.15
    against the base's 0.30 / 0.21. The calibration chain absorbs the meal-rate difference (generated 5.43 vs labeled 4.01
    a day before F), so what the mask changes is where meals fall, and the net loses rank on t<54. Method: the chain now
    runs on gamepc (chain_pc.sh, engine 11d1b77 built for Linux); one donor's replay reproduces the Mac's bit for bit and
    its model run within 0.001 mg/dL, so PC and Mac arms compare directly.
131. **Averaging more trainings does not sharpen change prediction: past two, the error is the model's, not training
    noise.** Two more trainings of the base recipe (v32of2/3, same v3m21 recipe, seeds 2-3) through the full 13-step chain
    on gamepc, then the 62-edit change test. Held-out clean time: TIR 74.1 / 74.6, t<70 2.04 / 1.90, t<54 0.39 / 0.35, mean
    149 / 149, |mean gap| 7.9 / 6.2 (of0/1: 73.4 / 72.5, 1.57 / 1.50, 0.24 / 0.16, 152 / 153, 7.8 / 6.1), so t<54 spread
    between trainings of one recipe is about 2x. Change test, r against the field averaged over every subset of the four
    trainings, by subset size 1 / 2 / 3 / 4: TIR 0.23 / 0.25 / 0.26 / 0.26, t<70 0.52 / 0.55 / 0.56 / 0.57, t<54 0.24 /
    0.24 / 0.25 / 0.25 (Spearman 0.30 / 0.34 / 0.36 / 0.36), mean 0.34 / 0.35 / 0.36 / 0.36; TIR slope 0.80 / 0.91 / 0.96 /
    0.99, mean |error| 7.91 / 7.86 / 7.86 / 7.85 (zero 7.78). Yet the predictions are stable: two-training averages agree
    with each other at r 0.84 (TIR), 0.87, 0.81, 0.84 (single trainings 0.69, 0.76, 0.55, 0.78). Averaging removes the
    training noise and leaves the field correlation flat at about 0.26 against a field-noise ceiling near 0.66 (LESSONS
    change-test notes), so what limits it is shared by every training of the recipe: the model's structure or calibration,
    not its seed. Two trainings stay the working ensemble; the next lever is structural (the previous-value recursion,
    LESSONS 129).
132. **Change prediction is limited by per-person level error on donors who never got a level band; and a caveat on 129.**
    (a) On the 62-edit change test (of0/1 ensemble), 57 edits are on trained donors who are not among the 24 hosts and so run
    on calib_level_band['_median']: their own-settings arm misses the field's pre-window TIR by a median 7.5 points (hosts
    3.4; replay 0.6), the miss is the same in both trainings (r 0.95 across of0/of1), and their predicted change correlates
    with the field at r 0.11 against 0.66 on the five host edits. Over all edits, |level error| and |change error| correlate
    (Spearman 0.24); the half with the smaller level error predicts at r 0.40, the other half 0.19. Edits with larger settings
    moves predict better (r 0.36 vs 0.06). Field TIR change itself tracks the edit only weakly (Spearman 0.15 with a
    more-insulin axis log basal - log ISF/2 - log CR/2, against 0.54 for the model's prediction): most of what moves the
    field across an edit is not the settings. Next: a level band for every change-test donor from their own train-window
    rollouts, as the hosts have (runs/2026-10-23-ice-lball/). (b) 129's teacher-forced comparison is weaker evidence than
    it read: fed the real previous value, the output is a one-step prediction series, whose long-lag variance is below
    the real series' even for a perfect model (the real series carries the covariance between past innovations and later
    means that independent draws drop). So tf below the field (2.51 vs 3.60) is expected, and only free-running against the
    field (4.81 vs 3.60) shows the excess; the excess is the free-running dynamics, which 129's conclusion still holds.
133. **The change test is near its noise ceiling on insulin and underpowered on TIR.** Per edit, field change in insulin
    delivered (U/day, CGM steps outside disruptions, post - pre) has sd 6.35 across the 62 edits against 5.79 across 162
    pseudo-edits on the same donors: the edits carry about 2.6 U/day of signal, so a perfect predictor correlates at about
    0.41. The base predicts it at r 0.24 / 0.32 (of0 / of1; slope 0.74 / 0.55; insulin_change.py), carbs entered r 0.07 /
    0.23 (field sd 26 g/day against a predicted 3-4: entries move with things the settings are not). TIR's ceiling is about
    0.67, and with 62 edits r has a standard error near 0.12, so variants within about 0.15 of each other cannot be told
    apart on this test. Only 5 of the 70 screened edits fall on the 38 untrained pilot donors; a sharper test needs more
    edits (a wider donor pull) or longer windows, not more seeds.
134. **A level band for every change-test donor does not fix their level or their change prediction, not kept; the
    per-person TIR bias is excess glucose variability, not a background offset.** lb_rollouts.py + lb_many.py
    (runs/2026-10-23-ice-lball/): train-window rollouts (3 seeds) for the 43 change-test donors without a band, offsets set
    as for the hosts (median shift from '_median' -0.4 / +2.7 / -5.1 / -0.3 and +4.7 / +1.5 / +0.1 / +2.0 by clock band,
    10-90% about +-15), then the change test on v32of{0,1}…SKaP. Pre-window |level error| median 7.4 -> 7.6; ensemble r
    TIR 0.27 -> 0.25, t<70 0.55 -> 0.53, t<54 0.26 -> 0.34 (Spearman 0.40 -> 0.22), mean 0.32 -> 0.36; paired bootstrap of
    the TIR gain 5/50/95% -0.15 / -0.02 / +0.10. On the 30 edits whose windows do not overlap the calibration window, TIR r
    0.41 -> 0.44, mean 0.62 -> 0.59. The bias is a stable trait (a donor's train-window TIR gap against their edit
    pre-window gap: r 0.83 / 0.79 by training) but not a level: per donor (88 donor-trainings, train window) the TIR gap
    tracks the generated-minus-field glucose sd (Spearman -0.70; generated sd a median 16% wider) and the ICE mean gap
    (-0.65), with insulin within 6-8% and carbs unrelated (+0.01). The background-ICE offset the band corrects was already
    near zero. The excess slow variability of LESSONS 127-129 is the cause to fix; under test: mean reversion of the
    background's slow drift (runs/2026-10-23-ice-damp/).
135. **Damping the background's slow drift narrows glucose a little but makes TIR change prediction worse; not kept.
    The closed-loop excess persistence is not mostly background drift.** plant_v3 PLANT_DAMP_K / _TAU / _SLOW_H
    (runs/2026-10-23-ice-damp/) subtracts kappa times an exponential mean (tau minutes) of the background's deviation from
    its exogenous base. Plain damping pulled mean glucose down about 22 mg/dL and raised lows: it removes the day-scale
    level along with the drift. The band-pass form (fast mean minus a 24 h mean) keeps the level. At kappa 0.25, tau 180,
    on the 24 held-out hosts (3 seeds, clean time), of0 / of1: TIR 73.4 / 72.5 -> 73.9 / 71.3, t<54 0.24 / 0.16 -> 0.17 /
    0.19, mean 152 / 153 -> 152 / 155 (field 74.1 / 0.12 / 152), glucose sd ratio 1.14 -> 1.09 / 1.12, closed-loop 3 h vt
    4.8 -> 4.07 / 4.41 (field 2.76). Stronger is worse: on of0, kappa 0.6 gives TIR 72.2, t<54 0.32, |mean gap| 14.5;
    kappa 1.0 gives 66.7, 0.47, 17.1, with two donors running away high (mean 305 and 325). Vt reaches only 3.8 at kappa 1.0.
    Change test (62 edits, two-training ensemble against the base): TIR r 0.27 -> 0.16 (paired bootstrap of the change, 90%
    interval -0.18 to -0.03), t<70 0.55 -> 0.55, t<54 0.26 -> 0.38 (-0.05 to +0.25), mean 0.32 -> 0.35. The TIR loss is
    outside noise, and the t<54 gain is not. The remaining closed-loop persistence (about 4 against the field's 2.76) has to
    come from elsewhere in the closed loop: behavior and defense responses, or how the model's state feeds back. Damping
    the background past what keeps the level does not reach it.
136. **A closed-loop low-response kernel brings held-out lows to the field without a TIR cost, but does not improve change
    prediction; adopted as the base (Pete, 2026-10-23).** Event average on held-out clean time after glucose enters < 70 (from
    >= 70), base v32of{0,1}TcB2FGUCGLBGGSKa: total ICE at 15 / 30 / 45 / 60 min 105 / 146 / 120 / 81 mg/dL/h (field) vs
    79-83 / 82-87 / 76-85 / 67-69 (generated), glucose at 60 min 132 vs 96-99. Same-step background ICE by glucose band
    matches the field in every band (calibrate_closed_bg on the train-window rollouts: shifts within +-6 above 60), so the
    gap is the time course: the defense ramp follows projected glucose and stops once Loop's suspension lifts the
    projection, while a rescue, once eaten, absorbs for an hour. Generated background rises about 62 at 15 min and fades;
    its pulses build to about 33 by 45 min. After a crossing of 250 the generated ICE runs about 10-20 above the field for
    3 h (glucose 200-206 vs 182 at 3 h), the smaller gap. calibrate_low_kernel.py (runs/2026-10-09-ice-gen-v1/): field
    minus generated total ICE after each entry, 2 h refractory, from the 28 days before the hold-out; both trainings agree
    (+44 / +41 and +54 / +38 at 30 / 45 min, zero after 60 min; area 25 / 21 mg/dL). The plant adds it after feedback
    (plant_v3 calib_low_kernel). Held-out clean time, of0 / of1 (base 73.4 / 72.5, 1.57 / 1.50, 0.24 / 0.16, 152 / 153;
    field 74.1 / 0.86 / 0.12 / 152): TIR 74.5 / 72.9, t<70 1.14 / 1.32, t<54 0.13 / 0.10, mean 153 / 153; glucose at 60
    min after a low 118 / 113; per-person pass t<54 25 -> 50% / 46 -> 62%, TIR 29 -> 33% / 21 -> 25%, insulin 33 -> 21%
    / 33 -> 29%. Persistence barely moves (3 h bgice vt 4.81 -> 4.69 / 4.72 -> 4.49; sd ratio 1.14 -> 1.11 / 1.13). Change
    test, ensemble (base): TIR r 0.21 (0.27; paired bootstrap of the change, 90% -0.12 to -0.00), t<70 0.57 (0.55), t<54
    0.29 (0.26; Spearman 0.38 vs 0.40), mean 0.28 (0.32). The ensemble's predicted changes correlate 0.94 / 0.89 / 0.65 /
    0.98 with the base's: a state-triggered rescue moves the level of lows, and both arms of an edit carry it. Better
    absolute fidelity on the primary safety metric, change prediction level to slightly worse (within the test's power,
    LESSONS 133); Pete chose it as the base. New base v32of{0,1}TcB2FGUCGLBGGSKaLK, checkpoints icegen_v32of{0,1}TcB2FGUCGLBGGSKaLK.pt on both machines.
137. **Strategy switches (temp basal <-> autobolus) are the generator's best change test so far: it ranks them better than
    replay, and the size of the strategy effect is right within noise; a high-side kernel is not needed.** 55 switches on 47
    pilot donors (switches.csv in runs/2026-10-13-ice-change/, from the per-cycle mode in the decision log; a switch is a
    lasting flip of the automatic-bolus share, two near an edit dropped), 37 on 32 donors scored (7 donors lack a meals
    file), same pre/post windows as the edit test. The engine takes the dosing strategy cycle by cycle from the export's
    decision_times.csv `mode` column, which overrides `--temp-basal-strategy`, so a first run predicted no change for most
    switches; each arm now gets its own copy of the export with that column set to its strategy (change_run.py
    EVENTS=switch, `_build_sw`). Field TIR change at a switch sd 14.4 vs 9.5 at 141 pseudo-switches, so the switches carry
    real effect. Predicted vs field change, two-training ensemble (replay): TIR r 0.66 (0.63), donor-cluster bootstrap 90%
    0.29 to 0.83 (0.03 to 0.82), Spearman 0.55 (0.27), mean |err| 7.75 (8.53; zero 8.30); mean glucose r 0.61 (0.49),
    |err| 12.8 (16.3; zero 13.1); t<54 r 0.24 (0.08), Spearman negative for both. Pearson is carried by one switch to temp
    basal with a field TIR drop of 69 points (both tools predict a large drop there); without it, TIR r 0.45 (0.32),
    Spearman 0.51 (0.21), |err| 6.70 (7.62). Within direction, the generator ranks switches to temp basal (r 0.60, replay
    0.28) but not switches to autobolus (0.08, replay -0.09). The level: signed strategy effect (autobolus minus temp basal, per
    switch) +4.4 TIR field vs +5.5 generated (replay +5.7); overstatement +1.0, donor-cluster bootstrap 90% -2.0 to +4.0.
    Without the largest switch, +2.6 vs +5.0 (90% -0.0 to +4.7), borderline. The simulator adds less insulin at a switch
    to autobolus than the field did (+1.0 vs +2.0 U/day, medians), so any excess gain would come from dose timing, not
    amount. Around a switch the field's behavior barely moves (manual boluses, carb entries and the share of meals bolused
    flat); the per-switch residual tracks the change in need (field minus predicted TIR vs change in mean clean ICE,
    Spearman -0.64; vs change in total insulin -0.58), lesson 40's unseen shifts again. Single trainings: TIR r 0.70 / 0.60.
    No model change follows; the switch set is a second change test beside the edits, scored the same way. Separately, a mirror of the low kernel after each crossing
    above 250 (plant_v3 calib_high_kernel, PLANT_HIGH_KERNEL_SCALE) finds no gap on the train window (area 0.7-2.6 mg/dL,
    both trainings), against the 10-20 mg/dL/h excess seen on held-out time, so it is not calibrated in; the hook stays and
    does nothing unless a checkpoint carries the kernel.

138. **Labelling every delivered manual bolus fixes the meal-bolus share but does not improve change prediction; held as a
    candidate, base unchanged.** The bolus labels came only from bolus decisions (requested > 0), so a manual bolus
    delivered with no decision near it read as "no bolus"; about a quarter of delivered manual boluses pool-wide, and
    nearly all of them for a few donors. The ice_v32b root adds each such bolus (>= 0.05 U, no decision within 15 min) as
    a decision with the delivered amount, and the base recipe was retrained on it (two seeds, same chain plus the low
    kernel). Share of carb entries bolused within 40 min on the donors where the gap was largest: field 0.91-1.00, base
    0.24-0.67, new 0.88-1.00, so the behavior now matches. Held-out clean-time level, seed 0 / 1 (base): TIR 75.8 / 74.4
    (74.5 / 72.9), t<70 1.19 / 1.38 (1.14 / 1.32), t<54 0.14 / 0.17 (0.13 / 0.10), mean 151 / 151 (153 / 153), field
    74.1 / 0.86 / 0.12 / 152; pass rates move both ways by seed, within noise. Change prediction, two-seed ensemble r
    (base): edits TIR 0.21 (0.21), t<70 0.53 (0.57), t<54 0.17 (0.29), mean 0.36 (0.28); switches TIR 0.73 (0.66),
    Spearman 0.49 (0.55), |err| 7.53 (7.75), t<54 0.14 (0.24), mean 0.57 (0.61). Paired bootstrap over edits/switches of the
    ensemble r difference, 90%: every interval spans zero (edit t<54 -0.40 to +0.06, the nearest to a loss; both seeds
    lower than both base seeds there, 0.16 / 0.13 vs 0.20 / 0.37). Not adopted: no change metric gains beyond noise and
    edit t<54 leans worse. The labels are more faithful, so the root stays available (mk_v32b.py) for a retrain once a
    larger edit pool can separate the two.
139. **The pooled change test (159 edits, then 194) and a level band for enrolled donors: the band is kept as an enrolment
    step; the generator beats replay on lows from the pre-edit window alone.** Expansion donors with a settings edit
    (edits_x.csv, screen2.py on ice_v32x: 114 edits on 95 donors) were enrolled in the frozen base v32of{0,1}…SKaLK by
    fit_many.py, a batched fit_person: network and pooled calibrations fixed; profile, trait and defense rows fitted on
    training days under fit_person's prior ratio, then the T step. Three donors were skipped for non-finite inputs (no TDD).
    97 edits scored on both trainings. (a) Enrolled donors ran high: pre-window own-settings mean glucose +15.5 mg/dL
    (median), t>180 +8 points, TIR -8 to -13, concentrated where the field is well controlled (+24 / +16 / +1 by tertile
    of field mean, cuts 127 / 144; trained donors +9 / +6 / -10). It is regression toward the population level plus an
    upward shift. Their profiles sit outside the trained cloud (Mahalanobis median 7.2 vs 3.8; enrolment has no profile
    prior), but distance tracks the bias only weakly (Spearman 0.19). (b) Per-person level band and pulse-size factor from
    train-window rollouts (lb_many.py, 3 seeds; band shift median +8 to +10 mg/dL/h, size factor median 0.87) ->
    v32of{0,1}…SKaLKXL. Two-training ensemble r, without -> with: TIR 0.17 -> 0.31 (per training 0.16 / 0.17 -> 0.28 /
    0.30), mean 0.23 -> 0.38 (0.16 / 0.30 -> 0.37 / 0.38), t<70 0.48 -> 0.46, t<54 0.32 -> 0.26 (0.18 / 0.38 -> 0.28 /
    0.21). Paired bootstrap of the r difference, 90%: TIR +0.03 to +0.23, mean +0.05 to +0.24, t<70 -0.17 to +0.11, t<54
    -0.22 to +0.10. Mean |error| TIR 6.47 -> 5.68 (zero 6.08, replay 5.76), mean 11.33 -> 9.95 (zero 10.68, replay
    11.02), t<54 0.30 -> 0.36 (+0.00 to +0.12). Level: mean-glucose bias +15.5 -> -0.7, but own-settings t<70 +1.1 and
    t<54 +0.33 above the field; the band trades the high bias for excess lows. Kept for enrolment: TIR and mean gain on both
    trainings beyond noise, the low side within it. Unlike 134 (trained donors, bias was variability), enrolled donors
    carry a real background offset. (c) Scored by window, predicted change from the pre-edit window alone (the honest
    "before trying it" case) against both windows averaged: replay gains most from seeing the post-edit window. Pre-window
    r, replay vs generator, pilot 62 edits (base): TIR 0.13 vs 0.22, t<70 0.30 vs 0.51, t<54 -0.09 vs 0.18, mean 0.27 vs
    0.34; x 97 edits (with band): TIR 0.28 vs 0.29, t<70 0.23 vs 0.45, t<54 0.06 vs 0.29, mean 0.42 vs 0.36. Field change
    at a real edit is barely wider than at a pseudo-edit (x: TIR sd 8.1 vs 9.3, t<54 0.46 vs 0.43), so per-edit r stays
    noise-limited. Next: the e-cohort edits (355 on 280 donors, ice_e32, pilot labeler 21b2c3c; enrolled in three chained
    chunks of about 94 plus the band, …SKaLKEL) for a ~500-edit pooled scorecard; then the excess lows left after the band.
    Runs: runs/2026-10-23-ice-enrol/ (fit_many.py, lb_many.py, enrol_x.sh, lb_x.sh, enrol_e.sh, change_e.sh),
    runs/2026-10-13-ice-change/ (score_pool.py, score_win.py, pboot.py, lvl.py).
140. **Glucose effectiveness, step 0 (docs/handoffs/2026-10-24-simulator-ice-mechanistic-reply.md): the base already has
    a strong restoring force near lows and almost none at high glucose; the field's insulin-free stretches cannot read SG.**
    (a) probe_bg.py (runs/2026-10-24-ice-ge/): held-out points on 60 trained donors (1,363 points), real inputs. The glucose
    input is raised D mg/dL over the last H hours, the rest held, including the teacher-forced previous value. Slope of the
    predicted mean background on glucose (1/h), D = +40, H = 3, of0 / of1, by glucose band: below 90 -0.17 / -0.16, 90-130
    -0.07 / -0.06, 130-180 -0.04 / -0.03, 180-250 -0.02 / -0.01, above 250 0.00 / -0.03. Lowering glucose (D = -40) gives
    about twice that below 130. The AR slope on the previous value is 0.37; the sustained median b/(1-a) is -0.09/h
    (0.0015/min). A linear -SG*G gives one slope everywhere; additive's prior (median 0.0045/min, UVA/Padova 0.0013-0.0047)
    is -0.27/h. The learned force is defense-shaped: large near lows, about 10x below the prior above 180. Where Loop
    doses to glucose, the TDD ISF rule likely absorbed any high-side uptake (insulin activity rises with glucose), so the
    ISF consistency check (step 0c) decides whether a literature-strength term double-counts. (b) sg_free.py: steps flagged
    no_insulin, insulin activity < 0.1 U/h, no carbs or labeled meal within 3 h, stretches >= 1 h. That is 2,503 stretches,
    19,013 h on 33 pilot donors (e: 379, 3,010 h), with median velocity 0.0 mg/dL/h at median glucose 156. A real
    zero-insulin stretch drifts up, so most of these are delivery off the record (pumpless Loop), not zero insulin. The
    within-stretch slope is -0.23/h against glucose at the same reading (biased negative by the CGM noise the velocity
    shares) and -0.69/h against glucose 15 min earlier. That this is steeper, not shallower, shows excursion dynamics, not
    uptake. No SG reading is possible from these data, so SG's prior rests on the literature. Next: step 0c, the eda ISF
    yardstick with an SG term removed.
141. **Engine basal gaps (main 8fa8411) in plant rollouts sit on no-dose-guard cycles, not on compression nulls; small,
    common to both arms of an edit.** The engine skipped steps without sending basal, so the external plant received no
    insulin over those spans. runs/2026-10-24-ice-ge/basal_gaps.py, 668 change-test rollouts (x and pilot, build 11d1b77),
    spans of 10 min or more with no basal: a withheld compression reading in 0% of gap steps. About 35 min/day (2.4-2.5% of
    time) where most field cycles are no_dose_guard. The field delivered 0.40-0.50 U/h there on average; some are truly
    pumpless (x334, 0.05 U/h), others ran the schedule. Field basal running outside guard spans: 2-3 min/day, 0.02-0.03
    U/day missed. Under 1% of TDD pooled, but 10-60 h stretches for a few donors, and both arms of an edit share them, so
    change deltas are mostly unaffected. The engine fix (last command 30 min, then schedule) would add insulin in truly
    pumpless spans; reported to simulator. Adopt with the next frozen build, not under running chains.
142. **extract.py's pumpless rule zeroed recorded basal; fixed to block only the schedule fill.** Raised by simulator from
    lesson 141: inside x334's guard span, steps.basal_u read 2.45-6.97 U/day against the record's 7.77-9.31. The rule (>=
    90% no_dose_guard cycles over >= 1 h -> basal 0) was meant to stop a schedule fill where no record exists (i061). It
    also overwrote delivery the record covers: the pump kept running and logging (suspends, boluses) while Loop read its
    data as too old. pumpless_zeroed.py (runs/2026-10-24-ice-ge): recorded basal zeroed is 0.65% of all insulin on the
    pilot, 0.80% on x and 0.17% on e. 15 / 23 / 3 donors lost > 2% of their insulin, up to 36% (x432, months of guard
    cycles). The record was real (pumpless_real.py). Inside those spans, mean ICE with the record's basal vs zeroed, against
    the person's clean mean: i126 +61 / +10 vs +79, i171 +83 / +24 vs +61, x334 +59 / +51 vs +62, and i061 (the rule's own
    case) +42 / +1 vs +70. Zeroing is the worse reading everywhere. The record is a lower bound where some doses are unseen,
    so the `unrecorded` flag and its one-insulin-duration tail stay. Re-extracting x334 / x001 / x432 with the fix leaves
    clean steps, clean ICE and TDD identical. Training targets do not move; insulin inputs (iob, activity, basal) inside
    the spans and in the lookback after them do, as does the plant's warm-up IOB. Adopt at the next re-extraction, with the
    GE base retrain, not under the running chains.
143. **The 496-edit pooled change test: on the e cohort replay beats the generator, and the loss tracks enrolment level
    error.** Base …SKaLK with enrolled donors plus level band (…LKXL, …LKEL), ensemble of two trainings. 62 pilot + 97 x +
    337 e edits; 9 e edits on unenrolled donors drop out. Pre-window r, model / replay, paired bootstrap 90% of the
    difference (pool3.py):
    - **Pooled:** TIR 0.25 / 0.27 (-0.10 to +0.05), t70 0.34 / 0.35 (-0.11 to +0.07), t54 0.15 / 0.20 (-0.13 to +0.05),
      mean 0.36 / 0.44 (-0.16 to -0.01).
    - **e alone:** TIR 0.25 / 0.31, t70 0.29 / 0.41 (-0.24 to -0.02), t54 0.12 / 0.26 (-0.23 to -0.04), mean 0.36 / 0.48
      (-0.20 to -0.03).
    - **Both windows, pooled:** replay ahead on all four (TIR 0.24 / 0.31, t70 0.36 / 0.45, t54 0.20 / 0.28, mean 0.34 /
      0.46).
    The pilot and x lead on lows (lesson 139) does not carry to e. The model's |error| is lower than replay's everywhere
    (t70 1.40 vs 2.44), but its predictions are compressed (sd 0.16-0.64 of replay's), and on t54 its |error| of 0.39 is
    worse than predicting no change (0.31). The e edits carry little signal: field TIR change sd 8.7 at real edits vs 8.3
    at pseudo-edits. **The loss tracks enrolment fidelity** (e_diag.py). By tertile of the model's own-settings pre-window
    TIR level error, t70 r model / replay is 0.57 / 0.58 (low error), 0.25 / 0.35 and 0.08 / 0.30 (high); on x 0.72 / 0.45
    down to 0.19 / 0.06. The model's level error is a median 7.4 TIR points on e against replay's 1.0, after the level band.
    Lesson 134 ties per-person TIR bias to glucose-sd excess, not offset, so this is the variability fault glucose
    effectiveness targets. The GE arm's gate now includes the e pool and, per set, the tertile split by level error.
144. **Enrolling the level on the pre-window fixes the level but not the change prediction; level corrections add lows.**
    Test of lesson 143's lead. Per edit, the model's own-settings level is shifted by Δ = d_mean / 1.40 mg/dL/h of ICE
    offset (closed-loop sensitivity, pw_sens.py: +1 mg/dL/h → mean −1.40, q10 −1.98 / q90 −0.75), measured on the 13 days
    before the edit only (LEVEL_ADD in plant_v3, pw.sh, pw_score.py; |Δ| median 7.5-8.6). The level then sits right:
    |TIR err| median 4.5 (x) / 4.6 (e), mean err median −0.3 / −0.5. Pre-window r, shifted / unshifted / replay, 90% of
    shifted − unshifted:
    - **x (97 edits):** TIR 0.25 / 0.29 / 0.28, t70 0.37 / 0.45 / 0.23, t54 0.10 / 0.29 / 0.06 (−0.35 to −0.03), mean
      0.37 / 0.36 / 0.42. |err| up on t54, 0.37 → 0.46.
    - **e (337 edits):** TIR 0.20 / 0.25 / 0.31, t70 0.32 / 0.29 / 0.41, t54 0.17 / 0.12 / 0.26, mean 0.35 / 0.36 / 0.48;
      no difference beats noise, and replay stays ahead of the shifted model on all four.
    Not kept. The level error marks the edits the model gets wrong but is not their cause. The held-out check of the level
    band (…LKX vs …LKXL, 88 x donors, 3 seeds, two trainings) reads the same way: the band takes the mean bias from +13.5 /
    +18.1 to +0.3 / +1.9 and TIR bias from −5.4 / −9.2 to −1.8 / −4.2, but t70 bias goes from −0.3 / −0.5 to +1.1 / +1.0
    and t54 |bias| from 0.23 / 0.16 to 0.44 / 0.41 (worst 29.9). Pulling a too-wide distribution down to the right mean
    pushes its lower tail into lows. Splitting the change test by the generated / field glucose sd ratio (sd_diag.py)
    finds the high-ratio third poor for replay as well (x t54 r −0.11 / −0.15), and e's model deficit in every third, so
    spread error marks hard people too, not the e gap. The x switch test (52 strategy switches) agrees: replay leads on TIR
    (0.57 vs 0.47 / 0.38) and mean (0.61 vs 0.49 / 0.43); on t70 / t54 neither predicts (r < 0), the field change at a
    switch being no larger than at a pseudo-edit.
145. **The generated person cancels a carb-ratio change: the defense reads every meal bolus as an oncoming low.** Over a
    window, the model's mean ICE change is ≈ 0.97 × the change in ISF × insulin activity for every edit kind (cancel.py);
    the generated person eats the extra insulin back. The instrument is replay's pre-window Δ(ISF·activity) (replay_dins,
    gain.py); glucose response per unit, field / replay / model: all edits −2.26 (90% −2.86 to −1.75) / −3.77 / −1.66;
    CR edits −2.28 / −3.83 / −0.63; basal −1.30 / – / −2.02; ISF −2.38 / – / −1.81; target −5.23 / – / −3.63. Replay
    overshoots everywhere; the model is close except on CR edits, where it gives a quarter of the field response.
    Cause, by ablation of the pending-insulin input the network sees (iob_net, PLANT_IOBNET_SCALE, iob.sh, iob_score.py;
    113 CR-dominant edits, x + e, pre window, two trainings agreeing within 0.1 on every figure). The v3m13 defense
    projects bg − iob_net and ignores carbs on board, so the insulin of a meal bolus looks like a low on its way. Base /
    hidden (iob0) / net of entered carbs on board (cob1, PLANT_IOBNET_COB, linear 3 h absorption at the person's g-eq):
    - **response per unit:** −0.54 / −2.46 / −1.53 (field −2.28); cancellation 0.99 / 0.68 / 0.94;
    - **pre-window r vs field:** mean 0.15 / 0.41 / 0.32, TIR −0.01 / 0.08 / 0.20, t70 0.18 / 0.35 / 0.16;
    - **|err|:** mean 10.7 / 10.0 / 9.9, TIR 6.7 / 6.5 / 6.1;
    - **own-settings level vs field pre-window (lvl_check.py):** mean bias +8.7 / −14.5 / −8.8, |.| median 13.2 / 18.4 /
      13.1; TIR bias −7.0 / −7.4 / −4.7.
    Hiding the input fixes the response but drops the level 23 mg/dL; netting carbs out keeps the level error the same
    size and gets two thirds of the response, without retraining. Not kept yet. Both are test-time edits to an input the
    network was trained on. The fix to keep is a carbs-aware projection in the dataset (dataset_v3m), retrained on both
    seeds.
    On all 434 edits (pw_score.py on the cob1 runs; x 97 / e 337 scored), cob1 against base, pre-window r:
    - **mean:** 0.41 / 0.36 (x) and 0.42 / 0.36 (e), both 90% intervals −0.01 to +0.13; |err| 9.8 / 10.0 and 10.0 / 10.5.
    - **TIR and t70:** no difference beyond noise on either set.
    - **t54:** r 0.31 / 0.29 (x) and 0.07 / 0.12 (e), but |err| rises 0.37 → 0.50 and 0.40 → 0.68. Predicting no change
      scores 0.30 / 0.31.
    - **own-settings level:** mean error median −11 mg/dL on both sets, against near zero for base.
    As a test-time switch, cob1 lowers glucose across the board and adds lows. The calibrations after training (level
    band, low band, low kernel) were fit with the old input, so they no longer offset it. Not kept as a switch. The
    retrain, with the whole calibration chain rerun on the new input, is the test (arm oc, `runs/2026-10-25-ice-cob/`).
146. **Glucose effectiveness, arm A (SG 0.0045/min, the prior median), does not beat the base; not kept.** The of recipe was
    retrained with GE_SG on both seeds (gb arm, chain_ge.sh in runs/2026-10-24-ice-ge/, frozen ice-ge). The plant subtracts
    60·SG·G and the network learns the residual. Results, gb vs of, seed 0 / 1:
    - **held-out (88 pilot donors, 3 seeds):** TIR bias −5.3 / −6.5 vs −0.7 / −3.0; t70 bias +1.24 / +1.73 vs +0.45 /
      +0.36; mean +6.4 / +3.4. Worse on both trainings.
    - **pilot change test (62 edits), model r:**

      | metric | gb | of |
      |---|---|---|
      | TIR | 0.23 / 0.21 | 0.24 / 0.16 |
      | t70 | 0.54 / 0.48 | 0.51 / 0.62 |
      | t54 | 0.51 / 0.20 | 0.20 / 0.37 |
      | mean | 0.39 / 0.36 | 0.40 / 0.17 |

      Each gap is smaller than the gap between the two of trainings (mean 0.40 vs 0.17), and the |err| figures match to
      within 0.4. The own-settings level check is worse: TIR median −4.9 / −6.2 vs +1.6 / −2.7.
    - **switch test (52 switches), model r:** TIR 0.69 / 0.65 vs 0.70 / 0.60; mean 0.49 / 0.60 vs 0.58 / 0.62; t54
      0.25 / 0.20 vs 0.20 / 0.26. No difference.
    A literature-strength SG adds a restoring force the TDD-ISF ICE already holds, as lesson 140 suspected. It pulls the
    distribution's level and tails out of place without making changes any more predictable. GE stays off (GE_SG 0, the
    default) until the ISF yardstick check (step 0c) says how much uptake the TDD ISF absorbed. The change-prediction
    gap that matters is lesson 145's cancellation, which GE does not touch.

147. **The low side of change prediction is judged on t<70; t<54 is a guard only (Pete, 2026-10-26).** On the pilot
    change test (62 edits) no model beats predicting zero change on t<54: zero |err| 0.30, of 0.33 / 0.31, oc 0.37 /
    0.33, replay 0.67. Its model r runs 0.12–0.37 and swings between two trainings of one recipe (of 0.20 / 0.37), so it
    cannot separate two models. t<70 carries signal: zero |err| 1.41, of 1.25 / 1.20, model r 0.48–0.62 on every
    training. Keep/drop and candidate ranking now read TIR and t<70; t<54 is still reported, and a change is flagged when
    it raises predicted or scored t<54 by more than the spread between two trainings. t<54 stays the safety target in
    AGENTS.md. On the switch test (52 switches) t<70 is near r 0 for replay and both of trainings, so strategy switches
    remain a gap on the low side.

148. **The carbs-aware iob_net retrain (oc) is kept: change prediction improves on both trainings and the response to
    insulin moves toward the field.** oc = the of recipe retrained with IOBNET_COB=1 (lesson 145; chain_cob.sh and
    pool_oc.sh in runs/2026-10-25-ice-cob/, frozen ice-cobt), scored against of on both trainings, seed 0 / 1, judged on
    TIR and t<70 with t<54 as a guard (lesson 147).
    - **Glucose response per unit of implied insulin** (iob_oc.py, replay d ISF·act as instrument; ensemble, s0 / s1):
      CR edits (113) −0.54 → **−1.59** (−1.77 / −1.40), field −2.28; all edits (434) −1.47 → **−1.82** (−1.91 / −1.74),
      field −2.26. The meal-bolus share of the cancellation was the defense reading a bolus as a low; with carbs on board
      netted out, about two thirds of the CR gap closes.
    - **Change test, model r, of → oc:**

      | | x (97) | e (337) | pilot (62) | switches (52) |
      |---|---|---|---|---|
      | TIR | 0.28 / 0.30 → 0.35 / 0.39 | 0.25 / 0.20 → 0.31 / 0.32 | 0.24 / 0.16 → 0.25 / 0.20 | 0.70 / 0.60 → 0.70 / 0.67 |
      | t70 | 0.50 / 0.39 → 0.48 / 0.38 | 0.30 / 0.28 → 0.29 / 0.31 | 0.51 / 0.62 → 0.57 / 0.48 | 0.07 / 0.00 → 0.29 / 0.02 |
      | mean | 0.37 / 0.38 → 0.44 / 0.42 | 0.41 / 0.28 → 0.48 / 0.38 | 0.40 / 0.17 → 0.37 / 0.38 | 0.58 / 0.62 → 0.66 / 0.57 |

      TIR |err| on e 6.18 / 6.24 → 5.89 / 5.90, below zero-change (6.21) and replay (6.27); the first TIR change
      prediction that beats both on the large pool. t<70 is flat everywhere.
    - **Guard and costs.** t<54 |err| on e 0.40 / 0.41 → 0.52 / 0.46 (zero 0.31): predicted t<54 changes spread wider
      (sd 0.46 → 0.72) with r unchanged, the expected side of a larger insulin response; flagged, not disqualifying.
      Held-out (24 donors): t70 bias +0.45 / +0.36 → +1.32 / +0.71, TIR bias −0.7 / −3.0 → −2.1 / −2.7. Own-settings
      level before the edit, TIR median, e: −3.0 / −6.6 → −6.0 / −5.3. The low-side calibrations (level band, defense
      gain) were fit on the old input; refitting them on oc is the next step, aimed at the held-out t70 bias.

149. **The generator's extra lows sit 1–4 h after meals, where the field catches its falls; next arm: the defense nets
    the meal glucose still to come (IOBNET_COB=2).** Held-out rollouts (24 donors, both trainings, 3 seeds), isolated
    meals (≥15 g, none 2 h before or 6 h after; low_where.py, abs_gen.py, meal_spread.py in runs/2026-10-25-ice-cob/):
    - **t<70 by hours since the last entry:** field is flat, 0.9–1.7 % in every bin. of reaches 3.2–3.8 % at 2–4 h and
      oc 3.5–4.9 %; beyond 6 h of matches the field (1.6 vs 1.5). The excess lows are a post-meal feature.
    - **per isolated meal, low within 1–4 h:** field 6.8 % (<54 1.6 %), of 14.5 % (4.6 %), oc 15.1 % (5.8 %). The field's
      glucose change at +2 h is wider than the generator's (q10/q90 −78/+149 vs −64/+114), so the generator's falls are
      not larger; they are caught less. Its lows concentrate where the drawn meal is small against the entry (low
      tercile of drawn size / entered g: 19–21 % vs 7–11 % in the high tercile).
    - **absorption:** field ICE excess per entered g runs about flat for 2 h and reaches zero by 3–3.25 h (per-donor time
      to 90 %, median 2.25 h), so the 3 h linear window of IOBNET_COB=1 has the right length. ICE excess per g over the
      first 3 h matches (field 3.3, of 3.4, oc 3.5 mg/dL per g); insulin activity 1.5–4 h after the meal is higher in
      the generator (per 100 g, 2.17/1.69/1.17/0.71 vs field 1.96/1.30/0.69/0.26).
    With IOBNET_COB=1 the defense subtracts the entered carbs whether or not the drawn meal delivers them, so a meal
    smaller or later than its entry leaves a fall the defense does not see; oc deepened what of already had. The arm
    under test, oq (chain_cob2.sh / pool_oq.sh in runs/2026-10-26-ice-cob2/, frozen ice-cob2 at eaa6da04): the pending
    insulin net of the glucose still to come from the meal pulses, reconstructed pulses in training and drawn pulses
    in the plant. On i001's training data it nets more than mode 1 (mean 0.29 vs 0.41, corr 0.72), since unannounced
    meals count too. (The arm name od was already taken by a 10-15 checkpoint; train_v32od0.log was overwritten.)

150. **The meal-netted defense (oq, IOBNET_COB=2) fixes the generator's lows but costs TIR change prediction beyond
    noise; not kept, oc stays the base.** Four change pools, both trainings, paired person bootstrap of oq − oc (90 %),
    mean over trainings (oq_vs_oc_boot.py in runs/2026-10-13-ice-change/):
    - **e pool (337 edits, 265 donors), the deciding test:** TIR r −0.05 [−0.10, −0.00], |err| +0.15 [+0.01, +0.29],
      worse on both trainings (r 0.31 / 0.32 → 0.25 / 0.27; zero-change |err| 6.21). t<70 r +0.05 [+0.01, +0.09],
      |err| −0.08 [−0.13, −0.03] (1.56 / 1.46 → 1.42 / 1.44, zero 1.41); t<54 |err| −0.08 [−0.12, −0.05]; mean
      glucose within noise.
    - **the other pools agree in direction:** pilot TIR |err| +0.44 [+0.11, +0.81]; switch TIR r −0.11 [−0.16, +0.07];
      x pool TIR within noise and t<70 r +0.11 [+0.01, +0.21], t<54 |err| −0.05 [−0.09, −0.01].
    - **what it changes on the low side:** held-out t<70 bias on clean time +1.01 / +0.77 → +0.39 / +0.33 and t<54
      +0.20 / +0.15 → +0.04 / +0.06; own-settings TIR level on e −6.0 / −5.3 → −4.4 / −4.9. But it does not remove the
      post-meal lows lesson 149 aimed at (meal_spread_oq.py, low_where_oq.py in runs/2026-10-25-ice-cob/): low within
      1–4 h of an isolated meal 15.1 % → 14.1 % (field 6.8 %); t<70 at 2–4 h after an entry 4.9 / 4.7 and 3.9 / 3.5
      (oc, two trainings) → 4.0 / 3.8 and 4.0 / 3.7 (field 1.3). Overall t<70 falls on training 0 only (2.88 → 2.29;
      training 1 2.37 → 2.43; field 1.41), spread over every bin. The defense's input was not what held those falls.
    - **where TIR is lost (e, by edit kind):** spread across kinds, largest on ISF-only edits (75; r 0.39 → 0.26, with
      predicted changes wider, sd 3.7 → 4.2). Basal-only edits (87) carry no TIR signal under either arm (r ≈ 0; field
      mean +2.0, predicted 0), the largest single hole in change prediction.
    A gain on one target paid for with the other is not a keep (AGENTS.md). Arm under test, or (IOBNET_COB=3, ice
    684b19d4; chain_cob3.sh / pool_or.sh in runs/2026-10-28-ice-cob3/): net of the smaller of the entered carbs still
    to add and the pulse glucose still to come, so unannounced meals net nothing, as in oc (on i001 iob_net mean 0.45,
    against oc 0.41 and oq 0.29). It tests whether oq's TIR loss came from netting unannounced meals; given the above,
    the post-meal lows need a cause outside the defense's input.

151. **Gating the netting on the smaller of entered and drawn carbs (or, IOBNET_COB=3) loses TIR change prediction as
    oq did; not kept, oc stays the base.** Paired person bootstrap of or − oc (90 %), mean over both trainings
    (or_vs_oc_boot.py in runs/2026-10-13-ice-change/):
    - **e pool (337 edits, 265 donors):** TIR |err| +0.16 [+0.03, +0.30] (r −0.03 [−0.07, +0.01]); t<70 |err| −0.06
      [−0.12, −0.01] (r −0.02, within noise); t<54 |err| −0.10 [−0.13, −0.06]; mean glucose within noise. oq had TIR
      |err| +0.15 and t<70 |err| −0.08 on the same pool.
    - **pilot, switch, x:** within noise on TIR and t<70 r. On x, t<70 |err| is −0.09 [−0.17, −0.01]; on switch, t<54
      |err| is −0.06 [−0.09, −0.02].
    - **The netting is not what costs TIR.** or nets less pending insulin than oc (on i001 iob_net 0.45 against 0.41)
      and oq nets more (0.29), yet both lose the same TIR |err| on e, on both trainings. The loss tracks a retrain
      away from oc, not the direction of the netting. Training-to-training noise in TIR |err| on e has not been
      measured against a second oc retrain at a different seed; until it is, 0.15 on e is about the smallest change a
      two-training comparison can resolve.
    - **Lows:** held-out overall t<70 2.88 / 2.37 (oc) → 2.16 / 2.29 (or), field 1.41; low within 1–4 h of an isolated
      meal 15.1 % → 14.1 %, field 6.8 %; t<70 at 2–4 h after an entry still about 3.3–4.1, field 1.3. Of these
      post-meal lows, 33 % come from entries where the generator drew no meal (25 % of entries; low rate 18 % against
      12.7 % with a meal drawn), so both kinds of entry run about twice the field's rate (ms_nomeal.py).
    - **What the meal looks like (ice_after_entry.py, ice_profile.py, runs/2026-10-25-ice-cob/):** over 0–3 h after an
      isolated entry, the ICE rise per entered gram (median 0.06), IOB at entry (2.0–2.2 U, field 2.4) and IOB at +2 h
      (3.3 U, field 3.35) match the field. On the larger field sample (1,061 meals, every day of the same donors) the
      early ICE peak is about 15 % short (+58–63 against +69 at 30–45 min) and the glucose rise at 1–1.5 h matches
      (+20–22 against +22–24). The 250-meal held-out field sample showed a 30 % shortfall that did not hold.
    - **Where the excess is (ms_cond_all.py, full field sample of the same donors, 1,067 meals):** on every day, not
      only the held-out windows, the field goes low within 1–4 h of an isolated meal on 10.5 % of meals (held-out
      windows 6.8 %), so the gap is about 1.4×, not 2×. What follows a given level at +2 h matches: from ≤90, 90–110,
      110–130 and 130–160 mg/dL the generator goes below 70 on 76 / 31 / 16 / 6 % of meals, the field 73 / 26 / 14 / 7 %.
      The falls are caught as often as in the field. The excess is in where meals start and end up: the generator
      starts 30 % of meals below 110 mg/dL (field 24 %), rises less from there (+48 against +56 at 2 h), and from a
      110–140 start goes low on 18 % of meals against the field's 9 %. The 23-meal held-out field sample had put the
      fall from 90–110 at 9 %, which did not hold.

152. **A restoring force in replay (glucose effectiveness) fixes the size of replay's TIR and mean-glucose predictions
    on real settings edits, but not its low side (Pete's ask, 2026-10-30; the open item in
    `docs/handoffs/2026-10-29-frontier-replay-truth-test.md`).** The field settings-edit study (102 edits / 72 donors,
    41 strategy switches / 37 donors; frontier harness, manual boluses verbatim) re-run on engine 7c3eae3a with
    `--glucose-effectiveness` 0, 0.003 and 0.01 (runs/2026-10-30-ice-sg-edits/, boot.py). Coefficient of the field
    change on replay's predicted change, with the ICE level shift in the regression, person bootstrap 95 %:
    - **Edits:** TIR 0.55 [0.24, 0.81] → 0.68 → 0.95 [0.38, 1.54]; mean glucose 0.33 → 0.44 → 0.68; t<70 0.13 [0.03,
      0.25] → 0.16 → 0.21 [0.03, 0.41]; t<54 0.12 → 0.14 → 0.18 [−0.28, 0.82]. SG 0.01 minus SG 0: TIR +0.40 [+0.12,
      +0.77], t<70 +0.08 [−0.00, +0.16].
    - **Strategy switches:** TIR 0.73 → 0.99 → 1.61 [1.16, 2.13]; mean 0.47 → 0.70 → 1.19; t<70 0.07 → 0.10 → 0.16.
      One SG does not size both kinds of event: 0.01 sizes edit TIR about right and overshoots switch TIR 1.6×.
    - **Low side stays overstated about 5×.** At SG 0.01, replay's t<70 |err| falls from 2.49 to 1.70 on edits and from
      2.83 to 1.38 on switches, still worse than predicting no change (1.25 / 0.86). Ranking does not improve (edit
      t<70 r 0.32 → 0.30). The same coefficient for the generator on the field edits is 1.35 [0.83, 2.23] (2026-10-21
      tool comparison), so the generator sizes the low-side change and replay with a restoring force still does not.
    - **Identity improves:** own-settings replay within 10 mg/dL and 5 TIR of the field on 84 → 93 of 102 edits.
    - On generator records (E7) SG 0.01 cut replay's t<70 overstatement from about 4.5× to 1.8×; on field records it
      cuts it from about 8× to 5×. What replay misses on the low side of real people is mostly not a missing restoring
      force. Not measured: what it is. The generator responds to state (rescue and snack behaviour from the
      counterfactual glucose); replay keeps the field's reactive intake frozen in ICE.

153. **Retrain noise in change prediction is larger than the person bootstrap shows. On it, the TIR losses that sank
    oq and or (lessons 150, 151) are noise, and or's low-side gain is not; or is the base candidate, pending a third
    training.** Four oc trainings (same recipe, seeds 0–3) on all four change pools (oc_noise.py, vsnoise.py in
    runs/2026-10-13-ice-change/):
    - **Two more oc retrains lose what oq and or lost.** On e (337 edits / 265 donors), mean(oc2, oc3) − mean(oc0, oc1):
      TIR |err| +0.16 [+0.04, +0.28], r −0.05 [−0.09, −0.01], paired person bootstrap 90 %. That is the same size and
      the same "significance" as oq (+0.15) and or (+0.16) against oc0/oc1. A person bootstrap holds the trainings
      fixed, so it does not measure training noise. oc0 and oc1 were the two best oc trainings on e TIR.
    - **Training-to-training SD (4 trainings), TIR |err| / t<70 |err| / t<70 r:** pilot 0.19 / 0.07 / 0.05; switch
      0.15 / 0.09 / 0.11; x 0.09 / 0.03 / 0.06; e 0.10 / 0.05 / 0.04. A two-against-two comparison resolves about
      2× these. These SDs come from 4 values, so a z built on one is rough, more so where the SD is tiny (switch t<54
      |err| 0.004).
    - **or against the 4-oc spread (z = difference / (SD × √(1/2 + 1/4))):** TIR |err| within noise on every pool
      (pilot +0.7, switch +0.2, x +0.9, e +1.0); TIR r within noise except switch (0.64 against oc 0.67–0.71, z −2.7).
      t<70 |err| better on x (1.28 against oc 1.32–1.38, z −3.8) and e (1.45 against 1.46–1.56, z −1.8); t<54 |err|
      better on e (0.39 against 0.46–0.52, z −4.3), x and switch. Pilot and switch t<70 within noise.
    - **oq against the same spread:** low side as good as or (e t<70 |err| 1.43, z −2.2; t<54 0.40, z −3.9), but TIR r
      falls beyond noise on pilot (0.13 against oc 0.20–0.25, z −5.0) and switch (0.57 against 0.67–0.71, z −7.4).
      Not kept.
    - **So the rule for keeping a change needs the training spread.** Compare a variant's trainings against the base's
      training-to-training SD, not against a person bootstrap of two trainings. Below 4 base trainings that SD is a
      guess. oc4 (seed 4, in progress) firms it. A third or training (or2, in progress) decides whether or replaces oc:
      or would be kept if or2 holds the low-side gain on e and x and its switch TIR r is inside the oc range.

154. **Per-edit error against zero is the wrong reading of the change test. Averaged by edit direction, the generator
    sizes the t<70 change; it is too pessimistic on TIR and about 2× too strong on t<54.** e pool, 337 edits / 265
    donors, model = mean of oc0–4, person bootstrap 90 % (dirmeans.py in runs/2026-10-13-ice-change/). Direction =
    log basal ratio − log ISF ratio − log CR ratio, + = more insulin.
    - **The per-edit slope of 0.5 is field noise, not over-response.** Predicting no change has a lower per-edit
      |err| than every model on e and switch for t<70 (e: 1.41 against oc 1.52, or 1.45), and the field-on-model
      slope is about 0.5. But the generator's predictions spread half as widely as the field changes (SD 1.15 against
      2.15) at r 0.29: each person's before/after difference carries week-to-week variation the edit did not cause,
      and any predictor at that r shows that slope. A lower |err| can also come from smaller predictions alone (or's
      t<54 |err| gain is mostly that: prediction SD 0.37 against oc 0.61 on e). Judge mean response by edit class,
      plus r and sign agreement; |err| against zero only bounds the per-edit noise.
    - **t<70 by direction:** more insulin by >10 % (161 edits) field +0.71 [+0.47, +0.97], generator +0.76 [+0.64,
      +0.92], replay +2.28; less by >10 % (139) field −0.85 [−1.19, −0.61], generator −0.71 [−0.87, −0.57], replay
      −2.26. The generator sizes it; replay is 3× too strong.
    - **TIR by direction:** more insulin field +3.73 [+2.62, +4.91], generator +2.08 [+1.72, +2.44]; less insulin field
      −1.24 [−2.26, −0.18], generator −1.87 [−2.33, −1.43]; all edits field +1.25, generator +0.20. The generator is
      1–1.5 TIR too pessimistic in both directions. Part of that may be field drift after any edit (people edit when
      things go badly); the 37 edits within ±10 % are too few to separate it.
    - **t<54 by direction:** more insulin field +0.15 [+0.08, +0.23], generator +0.32 [+0.26, +0.40], replay +1.04;
      less insulin field −0.12 [−0.19, −0.06], generator −0.28 [−0.36, −0.22]. About 2× too strong (replay 7×).
      Per-edit t<54 is still not predicted: zero beats both models on every pool and sign agreement is 0.50–0.56
      except x (0.64–0.66). One lead: on switch, or's t<54 slope is 0.57–1.13 on all three trainings against oc
      −0.19–0.31 (r 0.33 against 0.07), on 37 switches.
    - **With oc4 the oc spread widens and or's x gain goes inside noise:** oc4 x t<70 |err| 1.26 (oc0–3 1.32–1.38);
      or x 1.30 (z −1.2), or2 alone 1.34. or's switch TIR r 0.649 is inside oc 0.60–0.71. e awaits or2.
    - **Next gap:** TIR on the more-insulin edits (generator gives 56 % of the field's gain) and the 2× t<54 response.

155. **The generated person pushes back on extra insulin about 5× harder than real people: a more aggressive setting
    gets twice the field's extra insulin for less glucose drop.** e pool, edits that moved insulin more than 10 %, oc0,
    clean time (ins_change.py, pseudo_drift.py, ice_parts.py in runs/2026-10-13-ice-change/):
    - **Regression to the mean is small.** Pseudo-edits (no edit within 14 d, 827) fitted on the pre-window level predict
      a drift at the real edits' levels of −1.2 mg/dL / +0.7 TIR (more insulin) and +0.9 / −0.4 (less). Edit effect after
      drift, field: more insulin −7.2 mg/dL / +2.8 TIR, less +4.0 / −0.7; generator (oc0–4) −6.3 / +2.1 and +5.1 / −1.9.
    - **Delivered insulin and ICE:** more-insulin edits (162), absorbed U/day field +0.83 [+0.04, +1.63], generator +1.92
      [+1.65, +2.25]; mean ICE field +0.66 mg/dL/h [−0.46, +1.85], generator +3.54 [+3.07, +3.99]. Less-insulin edits
      (140): −1.15 / −1.52 U/day, ICE −1.95 / −2.91. Only the settings differ between the generator's arms, so its ICE
      change is the person's response to the new state; it raises glucose appearance enough that Loop must deliver twice
      the extra insulin. Pooled, field glucose moves about 5 mg/dL per U/day, the generator 3.3.
    - **Where:** of the +3.54, the network background gives +2.54 and meal pulses +1.00; glucose effectiveness, slow
      state and cycle 0 (off in oc). oq0 (pending insulin net of reconstructed meals) +3.88 (+2.85 / +1.04) and or0
      +2.10 U/day, −5.4 mg/dL: netting meals out of the input does not remove it.
    - **Reading:** in closed-loop data Loop raises insulin because glucose is arriving (unannounced meals, rising
      background), so high pending insulin goes with high ICE even net of entered or reconstructed meals, and the
      network learns more insulin → more glucose. Lesson 145 hid the input at test time and got the field's response
      per unit, but the calibrations, fit with the input, lost 23 mg/dL of level.
    - **Test (in progress):** arm on = oc retrained with iob_net zeroed in training, calibration, enrolment and the
      plant (FEATURE_DROP=iob_net; runs/2026-10-31-ice-noiob/, seeds 0 and 1). fit_traits.py, calibrate_band.py and
      calibrate_bolus_bg.py rebuilt inputs without the checkpoint's drop list; patched to zero it (no-op for every
      earlier checkpoint, whose list is empty). Kept if more-insulin edits get the field's extra insulin and ICE without
      losing level, t<70 sizing or TIR r beyond the oc spread.

156. **The meal-capped variant (or, IOBNET_COB=3) sizes t<54 right by responding less to everything, so the base
    stays oc.** e pool, 337 edits, direction means per training (dirspread.py, vsnoise.py in runs/2026-10-13-ice-change/;
    or0–2 against oc0–4, z on the training spread):
    - **t<54 is sized and reliable:** more-insulin edits field +0.15, oc +0.32 ± 0.04, or +0.17 (z −5.4); less −0.12,
      oc −0.28, or −0.16 (z +4.0); all three or trainings within 0.02. Per-edit |err| lower on all four pools (z −0.3
      pilot, −19.8 switch, −1.5 x, −5.5 e); switch t<54 r 0.33 against oc 0.07 ± 0.13; e r unchanged (0.13 vs 0.12).
    - **The primary measures weaken by the same move:** t<70 more +0.64 vs field +0.71 and oc +0.76 (z −2.0), less −0.59
      vs field −0.85 and oc −0.71 (z +2.0), total direction error 0.33 against oc's 0.19; TIR more +1.82 vs oc +2.08
      (field +3.73, z −1.6); mean glucose more −5.3 vs oc −6.5 (field −8.5). TIR r inside oc's range on switch, x, e.
    - **Reading:** or shrinks the generated person's whole response to a settings change, and t<54, where oc was 2×
      too strong, is the one measure that shrinkage helps. That is the case lesson 154's caveat names: lower error from
      shrinkage, not from the right mechanism. The fix for the weak TIR and glucose response is the push-back of
      lesson 155 (arm on), which should move t<54 too; or3 stopped as no longer informative.
    - **Design rule (Pete, 2026-10-31):** the person's reactive inputs are what a real person knows: entered carbs,
      Loop's insulin on board, glucose. The meal-netted and meal-capped variants netted the drawn meal, which no person
      sees, and unannounced carbs, which Loop and people underreact to. oc's netting of entered carbs is the principled
      form; arm on is a test of the push-back's cause, not a candidate base by default.

157. **Retrained without pending insulin (arm on), the generated person cancels a settings change completely; the
    push-back is not learned through iob_net, and the input reduces it.** e pool, on0–1 against oc0–4, the 331 edits
    without a blown-up run (6 edits had one run with |Δmean| > 60 mg/dL, up to −2185; dirspread_on.py,
    vsnoise_on.py in runs/2026-10-13-ice-change/; chain runs/2026-10-31-ice-noiob/):
    - **More-insulin edits:** mean glucose field −8.5, oc −5.7, on +1.1 [+0.7, +1.6]; TIR +3.7 / +2.0 / −0.4; t<70
      +0.70 / +0.77 / −0.18. Less-insulin edits mirror it (mean +5.1 / +5.1 / −0.8). Both trainings agree within 0.1 on
      every t<70 and t<54 figure. Per-edit r on TIR, t<70 and mean drops to about 0 on every pool.
    - **Meals grow without the input:** in the meal-kernel calibration the generated glucose after an isolated entry
      runs 112–142 mg/dL against the field's 76–124 (oc 89–112), so the fitted kernel is negative everywhere and
      clips to zero. Pending insulin is how the network tells a bolused meal from an unbolused one.
    - **Reading:** lesson 145's test-time hiding gave the field's response per unit because the network then saw no
      pending insulin and did not raise its defense; retrained without it, the network finds another route to the
      same push-back. Remaining candidates: the network's response to glucose itself, and the calibrations fit to the
      cross-sectional ICE-by-glucose curve (calib_bg_band +5–8 mg/dL/h below 90, the post-low kernel), which a
      settings change moves along although the field's ICE barely moves (+0.7 mg/dL/h, lesson 155). Under test: arm
      ns = oc0/oc1 e checkpoints with those removed (runs/2026-11-01-ice-stateabl/). Seed 2 of on stopped; its chain
      had waited 22 h on a partner seed (O = 1 − S; now pairs seed 2+ with 1).

158. **The state calibrations are not the push-back; they keep the low-side response in proportion. Base stays oc
    with them.** Arm ns = the oc0/oc1 e checkpoints with calib_bg_band zeroed and the low/high kernels removed at
    test time (runs/2026-11-01-ice-stateabl/abl_ns.sh), 337 e edits against oc0–4 (dirspread_ns.py, ins_change.py in
    runs/2026-10-13-ice-change/; 2 edits with a blown-up run change nothing below):
    - **More-insulin edits, unchanged:** mean glucose field −8.5, oc −6.5 ± 1.1, ns −6.5 (z −0.1); TIR +3.7 / +2.1 /
      +1.9 (z −1.1); generated ICE +3.4 mg/dL/h against oc's +3.5 and the field's +0.7; Loop delivers +1.9 U/day
      against the field's +0.8. Less-insulin mean +5.1 / +5.0 / +5.1. Per-edit r inside oc's range on every measure.
    - **The low side overshoots without them:** t<70 more +1.03 vs field +0.71 and oc +0.76 (z +3.6); t<54 more +0.55
      vs +0.15 and +0.32 (z +7.0); less −0.89 / −0.41 against field −0.85 / −0.12. Own-settings TIR level falls to
      median −8.1 vs field (oc −4.1 to −6.0).
    - **Reading:** over two-week windows glucose is stationary, so mean ICE rises with delivered insulin by
      construction; the ICE gap restates the insulin gap. The push-back is the generated person's glucose falling too
      little per unit (−3.4 mg/dL per U/day against the field's −10.2), which makes Loop add more. Neither pending
      insulin (157) nor the state calibrations carry it, leaving the network's own response to glucose and insulin
      history as the cause.

159. **The push-back is the network holding the person's usual glucose level; judging the level against an adapting
    own average removes it.** Test-time plant changes on the oc0 e checkpoint (frozen tree ~/frozen/ice-bgview on
    gamepc, plant_v3 PLANT_BGVIEW / PLANT_BGADAPT / PLANT_BGADAPT_FADE; drivers probe_bv.sh, probe_view.sh in
    runs/2026-11-01-ice-stateabl/; bv_compare.py, dirmeans_vs_oc.py in runs/2026-10-13-ice-change/):
    - **Probe:** the network shown glucose 15 mg/dL lower than real (Loop and the calibrations see real glucose), first
      80 e edits, paired by seed against oc0: ICE +3.0 mg/dL/h [+2.8, +3.3], real glucose +7.6 [+7.0, +8.2] although Loop
      adds +1.65 U/day, t<70 −2.0. The generated person cancels about half of any lasting change in its glucose level.
    - **Adapting view** (the level the network sees is bg − λ·(24 h EMA of CGM − the 14-day field mean before the run);
      first 80 e edits, 76 without a blown-up run; on this subset oc already overstates t<70: +1.11 vs field +0.63):

      | 76 edits, oc0 checkpoint | Field | oc0–4 | λ 1 | λ 1, fade 80–120 | λ 0.5, fade 80–120 |
      |---|---|---|---|---|---|
      | Mean, more insulin | −7.8 | −7.1 ± 0.9 | −11.0 | −10.4 | −8.5 |
      | Mean, less insulin | +4.5 | +3.2 ± 0.5 | +4.6 | +5.1 | +4.4 |
      | TIR, more insulin | +3.5 | +2.0 ± 0.4 | +2.9 | +3.8 | +2.8 |
      | t<70, more insulin | +0.63 | +1.11 ± 0.09 | +2.35 | +1.40 | +1.24 |
      | t<54, more insulin | +0.15 | +0.52 ± 0.04 | +1.52 | +0.75 | +0.59 |
      | Own-settings TIR vs field, median | | −4.4 to −6.9 | −12.1 | −11.6 | −8.6 |

    - **Reading:** with λ 1 the person no longer defends its level at all: glucose overshoots, the low side doubles and
      the own-settings level drifts (no homeostasis left to hold the calibrated level). The fade keeps the level
      absolute near lows (adaptation full above 120 mg/dL, none below 80), which is what tamed t<70/t<54. λ 0.5 with
      the fade matches the field's mean response in both directions; the cost is 2 points of own-settings level,
      plausibly because the level calibrations were fit without it. Physiological reading: counter-regulation and
      symptom thresholds follow a person's average glucose. Full e pool on oc0/oc1 running (launch_ba05f_full*.sh).

160. **Lesson 140a's "about twice below 130" for lowered glucose is mostly level curvature, not direction.** Re-read
    of the saved probe_bg CSVs (of0 / of1, 60 donors, 1,363 points; probe_bg_asym.py in runs/2026-10-24-ice-ge/), for
    additive (handoff 2026-11-02-additive-ice-direction-asymmetry.md):
    - At the same base glucose, H 3, D −40 against +40: below 90 −0.28 / −0.34 vs −0.17 / −0.16; 90–130 −0.19 / −0.18
      vs −0.07 / −0.06; 130–180 −0.09 / −0.08 vs −0.04 / −0.03; above 180 about equal (ratio 1.0–1.1).
    - Binned by the midpoint of the span crossed (same levels, either direction): 40–90 ratio about 1.0, 90–180
      1.3–1.6, above 180 about 1. The residual is an upper bound: the force is steepest across 90–130, so curvature
      inside a bin inflates it.
    - H 1 slopes are 1.5–2× the H 3 slopes in both directions; H 3 ≈ H 6: a recent step reads stronger, symmetrically,
      and nothing builds beyond 3 h.
    - Limit: the probe moves only the bg channel (trend, predicted glucose, low30, heading_low held), so it cannot read a
      response to rate or depth through those inputs, and the perturbed inputs are off-distribution.

161. **The learned person has no glucose-rate restoring force; what it keys on is its own recent counteraction.**
    Trend-consistent probe for additive (handoff 2026-11-02-additive-ice-rate-dependent-force.md): on oc0 / oc1 (raw
    network, no calibrations; 60 donors, 1,186 held-out points; probe_rate.py in runs/2026-11-01-ice-stateabl/), the
    last hour of glucose becomes a ramp of slope r (−2 … +2 mg/dL/min) ending at the real value, with bg_trend,
    bg_pred30, heading_low and low30 recomputed from it. Arm A holds the ICE history real; arm B moves it by the
    velocity the ramp implies (insulin unchanged), so the whole state agrees.
    - **A, glucose channels only:** in 90–180 the predicted background ICE moves by at most 2 mg/dL/h across the whole
      ±2 mg/dL/min range (±120 mg/dL/h of fall), with opposite signs in the two trainings (d ICE / d r +0.7, −0.7
      mg/dL/h per mg/dL/min). The level force while falling fast is 0.75× / 1.01× the flat one. Below 90, a fast rise
      adds +9 to +12 mg/dL/h (a treatment still acting) and a fast fall −1 to −3: no braking on the way down.
    - **B, consistent state:** about 45% of the imposed velocity carries into the next predicted ICE (d ICE / d r +26 /
      +28), the same in every band below 250 — momentum, not braking. With the fall in the ICE history the level force
      in 90–130 is 2.2× / 2.4× the flat one (−0.29 / −0.28 vs −0.13 / −0.12 per hour); 130–180 is too near zero
      when flat for a stable ratio.
    - **Reading:** what additive's rate term would have to be is not a function of the glucose rate. The donors' data,
      as the network learned it, says: a fall made by the counteraction dropping persists for a while (about half at
      the next step), and while it does the level pull toward the person's usual glucose about doubles in 90–130.
      Whether that is damping depends on the comparison: against a force that stays fully on, it is faster recovery.
      The H 1 vs H 3 recency of lesson 160 is the same recent-counteraction dependence seen through the bg channel.
    - Arm A is the weaker evidence: a state where glucose fell for an hour while the ICE history shows nothing that
      caused it cannot occur in a consistent body, so its null (and its fall/rise asymmetry below 90) is a response off
      the training manifold. Arm B is the measurement that transfers. Additive (LESSONS 643) found its body's level
      force is the same in both states by construction, near this falling value, and twice the flat one.
    - Limits: the ramp starts with a step one hour back, and the medians of small slopes are noisy; arm B's 45% is a
      one-step conditional mean, which sensor noise in real ICE also shrinks.

162. **On the full e pool the half-adapting level view closes a third of the more-insulin gap and overshoots the
    less-insulin side; not kept as is.** λ 0.5, fade 80–120, both trainings (oc0 / oc1 checkpoints), 335 scored edits,
    against oc0–4 (dirmeans_vs_oc.py, level_check.py in runs/2026-10-13-ice-change/):

    | 335 edits | Field | oc0–4 | λ 0.5, fade 80–120 | z |
    |---|---|---|---|---|
    | Mean, more insulin (n 159) | −8.60 | −5.74 ± 0.56 | −6.86 | −2.4 |
    | Mean, less insulin (n 139) | +5.05 | +5.03 ± 0.28 | +5.73 | +3.0 |
    | TIR, more insulin | +3.76 | +1.99 ± 0.19 | +2.51 | +3.2 |
    | TIR, less insulin | −1.24 | −1.87 ± 0.06 | −2.13 | −5.4 |
    | t<70, more insulin | +0.73 | +0.77 ± 0.09 | +0.84 | +0.9 |
    | t<70, less insulin | −0.85 | −0.71 ± 0.08 | −0.80 | −1.3 |
    | t<54, more / less | +0.15 / −0.12 | +0.32 / −0.28 | +0.33 / −0.31 | |
    | Own-settings TIR vs field, median | | −4.1 to −6.0 | −7.1 / −5.7 | |

    - The 76-edit subset (lesson 159) over-promised: there oc's more-insulin mean was already near the field; on the
      full pool the gap is larger and the arm closes 1.1 of 2.9 mg/dL. Per-edit correlation is unchanged (TIR r 0.29 /
      0.31 against 0.24–0.33).
    - The less-insulin side, which oc already matched on mean, now overshoots beyond noise: the adaptation is full
      above 120 mg/dL, where less insulin takes the person, so it lets the level drift up as freely as down.
    - **Not a level confound:** own-settings levels differ from oc by 1–3 mg/dL; the level correction moves the
      more-insulin response by 0.1.
    - **Where the remaining push-back is:** by tertile of the person's own level, more insulin, oc → arm → field: low
      −3.1 → −3.4 → −5.5, mid −5.3 → −6.2 → −10.0, high −8.7 → −10.0 → −9.5. The arm helps where it is least needed;
      the low and middle thirds, who spend time below 120 where the fade turns adaptation off, still cancel about
      half the change. Next arm: fade 70–100 (launch_ba05f70_full*.sh).

163. **Real donor ICE keeps a dropped counteraction with a 25–35 min half-life, the same falling or flat; arm B's 45%
    is the instrument.** For additive (handoff 2026-11-02-additive-ice-force-drop-persistence.md; ice_persist.py in
    runs/2026-11-01-ice-stateabl/). e = ICE minus the person's mean ICE in its 5 mg/dL glucose bin, points in 90–180,
    slopes b_k of e(t+k) on e(t), k = 1..6 five-minute steps:

    | | n | sd(e) | b1 | b2 | b3 | b4 | b5 | b6 |
    |---|---|---|---|---|---|---|---|---|
    | Donors, fell ≥ 20 in the last hour | 730k | 75 | 0.56 | 0.33 | 0.30 | 0.25 | 0.21 | 0.17 |
    | Donors, flat | 374k | 60 | 0.57 | 0.33 | 0.31 | 0.26 | 0.22 | 0.18 |
    | Generated (oc0, own settings), fell | 74k | 82 | 0.50 | 0.28 | 0.27 | 0.24 | 0.21 | 0.20 |
    | Generated, flat | 37k | 73 | 0.48 | 0.22 | 0.22 | 0.19 | 0.17 | 0.14 |

    - Not one AR(1) plus white noise: the drop from b1 to b2 is fast, then the decay settles at 0.84–0.93 per step. A
      slow part holds about 40% of the deviation variance and keeps 0.87–0.90 per 5 min (half-life 25–35 min); the
      rest is gone within 10 min, sensor noise included (white CGM noise makes differenced velocity anti-correlated at
      lag 1, so it pulls b1 down, not b2).
    - No state dependence in persistence: falling and flat are the same, in the donors and in the generator.
    - The generator's one-step 0.48–0.50 sits a little under the donors' 0.56; its slow part matches.
    - So the 45% of lesson 161 arm B is mostly the one-step attenuation of a noisy channel, not a fast-recovering
      force. Against additive's body (0.94–0.95 kept per step, half-life about 55 min) the real slow part recovers
      about twice as fast — a smaller gap than 0.45 suggested, but still a gap.

164. **The fast part of ICE persistence is mostly sensor noise; the slow part is mostly meals; donors decay it in
    about 26 min, the generator in about 36.** Correction to 163, whose donor rows came from the pilot pool while the
    generated rows came from the e pool, and whose "slow part matches" was read from b1 rather than from b2 on.
    Matched now: the 273 e-pool donors that have generated runs (ice_e32, clean rows, whole record) against all 346
    oc0 own-settings runs; half-life from b6/b2 (ice_persist2.py in runs/2026-11-01-ice-stateabl/):

    | 90–180 | b1 | b2 | b3 | b4 | b5 | b6 | half-life from b6/b2 |
    |---|---|---|---|---|---|---|---|
    | Donors, fell ≥ 20 | 0.56 | 0.33 | 0.30 | 0.26 | 0.22 | 0.19 | 26 min |
    | Donors, flat | 0.54 | 0.31 | 0.30 | 0.26 | 0.22 | 0.19 | 27 min |
    | Donors, fell, 00–06 local | 0.40 | 0.09 | 0.13 | 0.14 | 0.14 | 0.12 | no decay in 30 min |
    | Generated, fell | 0.50 | 0.26 | 0.25 | 0.22 | 0.19 | 0.17 | 36 min |
    | Generated, flat | 0.47 | 0.21 | 0.22 | 0.18 | 0.16 | 0.14 | 35 min |
    | Generated, fell, 00–06 | 0.39 | 0.10 | 0.10 | 0.09 | 0.07 | 0.07 | 37 min |

    - At night, with meals gone, about 90% of the deviation dies within 10 minutes, in donors and generator alike, and
      what is left (0.1) barely decays over 30 minutes. A component that large and that fast with nothing eaten is
      sensor noise (CGM noise is itself smoothed over a few readings), which the generator is trained to reproduce. It
      is not evidence of a fast-returning force.
    - The slow part that decays over 20–40 min is a daytime thing: meal-shaped. There the generator's pulses last
      about 1.35× the donors' (36 against 26 min, matched donors). A candidate shortfall in meal-pulse shape, not in
      counter-regulation; check against the meal-shape statistics before acting.
    - No state dependence anywhere: fell equals flat in both.

165. **The overnight slow counteraction is nearly right in size; what the generator overdoes at night is fast noise.**
    Lags to 3 h (ice_persist3.py), matched e-pool donors against oc0 own-settings runs, 90–180, slopes b at 5 / 10 /
    20 / 30 / 45 / 60 / 120 min:
    - Night (00–06), fell: donors 0.40 / 0.09 / 0.14 / 0.12 / 0.09 / 0.05 / 0.04, generated 0.39 / 0.09 / 0.09 /
      0.07 / 0.05 / 0.04 / 0.02. Day, fell: donors 0.56 / 0.33 / 0.26 / 0.19 / 0.12 / 0.09 / 0.07, generated 0.50 /
      0.26 / 0.22 / 0.18 / 0.13 / 0.10 / 0.08. Past an hour both are at 0.05–0.10 and agree.
    - Slopes are shares of total variance, and the generated total is larger: sd(e) at night 72 against 64 mg/dL/h
      (flat 64 against 50), by day 82 against 78. In covariance terms the overnight slow part at 20 min is 24 against
      22 mg/dL/h (fell) and 18 against 16 (flat): the generator carries about 85–90% of it. The lower slopes are mostly
      the extra fast variance, about 30 mg/dL/h sd of extra short-lived noise at night.
    - Open lead for the low side: generated CGM at night is noisier than the donors', which can make brief false lows
      and false falls the controller then reacts to. Check generated against donor night noise statistics (short-lag
      structure function) before acting.

166. **Generated CGM is about 20% too jumpy at night only, and the network's one-step spread is not the cause.**
    night_noise.py and calib_hour.py in runs/2026-11-01-ice-stateabl/; 265 matched e-pool donors against oc0
    own-settings runs, 90–180, rms change of CGM over k steps, median over people:

    | | 5 min | 10 min | 15 min | 30 min | second difference |
    |---|---|---|---|---|---|
    | Night 00–06, donors | 4.97 | 8.20 | 10.72 | 16.32 | 5.21 |
    | Night, generated | 6.13 | 9.96 | 12.81 | 19.32 | 6.95 |
    | Day 10–22, donors | 7.35 | 12.85 | 17.49 | 28.77 | 6.48 |
    | Day, generated | 7.40 | 12.79 | 17.29 | 28.51 | 7.66 |

    - By day the motion matches at every lag; at night it is 18–23% too large at every lag up to 30 min. Removing the
      compression term changes nothing. Per-person correlation of these traits is weak (0.37–0.51 at night).
    - The second difference (fastest wiggle) is too large day and night (1.18 / 1.33).
    - Teacher-forced on held-out real inputs, the network's predicted one-step spread matches the realised error at
      night (50 against 48 mg/dL/h, both trainings) and by day (58 against 59). So the excess builds up in free running
      at night: own-history feedback, plant calibrations, or the closed-loop state drifting from what the network saw.
    - Not the plant's glucose-band calibration or low/high kernels (the ns arm, which removes them: 1.19–1.21×), not
      the level adaptation (1.18–1.23×), and not meals: on quiet nights (no meal episode for 3 h, 13% of night steps in
      both) the excess is 1.13–1.20×, the same as on busy ones (night_quiet.py).
    - This is the known calm-state over-spread (LESSONS 104–106: calm people and stretches too wide; 127/129: built by
      the background path's recursion through its own previous draw, open loop as well as closed). Night is the calmest
      stretch, so it shows there; by day real volatility hides it. No new test needed; the open fix is still to train
      the path on its own draws without losing the level (43, 47, 86, 107 not kept).

167. **Donor daytime short-scale motion: raised for hours after an entry, plus a fast wiggle present only while glucose
    is steady and awake.** Two donor tables for additive (handoff 2026-11-02-additive-ice-daytime-structure-by-meal.md;
    day_by_entry.py, dd_by_rate.py in runs/2026-11-01-ice-stateabl/; 273 e-pool donors, clean rows, CGM 90–180):
    - rms of the 5-min CGM step by time since the last entered carb, day 10–22: 0–30 min 8.86, 30–60 min 8.31, 1–2 h
      7.23, 2–3 h 6.83, 3–5 h 6.65, beyond 5 h 6.21 mg/dL; within person 1.40 / 1.32 / 1.14 / 1.10 / 1.07 of their
      own beyond-5 h value. Additive's twins fall short by 1.5–1.8 in every bin up to 5 h; a slower stomach (Erlang
      order 3–4) closes most of it (their LESSONS 652).
    - The second difference grows with |rate| (4.5 to 9 mg/dL), but its day / night ratio within person is 1.24 at
      flat glucose, 1.07 at 0.5–1 mg/dL/min and below 1 above that. The daytime extra wiggle is not a rate-dependent
      sensor error: it is fast motion while steady and awake (body or wear-related sensor noise; the CGM cannot tell).
      Our generator's second difference runs 1.18 by day and 1.33 at night against these (lesson 166).
    - Caveat (additive LESSONS 654): the growth with |rate| cannot size a sensor term. Rate taken from the same CGM
      shares the sensor's wandering noise level with the second difference, so noisy stretches read as both faster and
      wigglier; in additive's twins, with no rate term in the model, CGM-binned growth is ×1.31 and true-rate-binned
      ×1.00. The day / night excess at flat glucose is the reading that survives. Our generator has no separate sensor
      path (its CGM is the generated glucose), so the same split is not available here.

168. **Moving the fade down to 70–100 helps no one; the adapting level view is closed, the base stays oc.** λ 0.5, fade
    70–100, both trainings, same 335 edits and oc0–4 reference as lesson 162:

    | | Field | oc0–4 | fade 80–120 | fade 70–100 |
    |---|---|---|---|---|
    | Mean, more / less insulin | −8.60 / +5.05 | −5.74 / +5.03 | −6.86 / +5.73 | −6.88 / +5.82 |
    | TIR, more / less | +3.76 / −1.24 | +1.99 / −1.87 | +2.51 / −2.13 | +2.32 / −2.20 |
    | t<70, more / less | +0.73 / −0.85 | +0.77 / −0.71 | +0.84 / −0.80 | +0.92 / −0.80 |
    | t<54, more | +0.15 | +0.32 | +0.33 | +0.39 |
    | More insulin by own-level third, low / mid / high | −5.5 / −10.0 / −9.5 | −3.1 / −5.3 / −8.7 | −3.4 / −6.2 / −10.0 | −3.8 / −6.1 / −9.9 |

    - The low third moves by 0.4 mg/dL, the middle third not at all; the low side and the less-insulin overshoot get
      worse. So the push-back left in low- and middle-level people is not the level-holding this view adapts away;
      the view only ever released the high third. Not a level confound (own-settings levels within 1–3 mg/dL).
    - Closed: λ 1 (lows double), λ 0.5 at either fade (a third of one direction for an overshoot in the other).
      The plant patch stays in the frozen tree only.

169. **Where the remaining push-back sits: everywhere in the day, inside each glucose band, and partly in extra
    unannounced eating.** oc0 base runs, e pool, more-insulin edits (hour_resp.py, ice_comp.py, meal_resp.py,
    parts_third.py in runs/2026-10-13-ice-change/):
    - **By hour:** the generated drop in mean glucose is 0.55–0.72 of the replay's (real ICE held fixed) in every
      4-hour block, low, middle and high thirds alike. In the middle third the field matches the replay by day
      (−9 to −12) and exceeds it in the evening (18–24: −19 against −10), beyond what fixed ICE gives.
    - **Low-side kernels are not it:** the ns arm (no low/high kernels, no glucose-band calibration) leaves the low and
      middle thirds where they were (−3.5 / −5.2 against −3.4 / −5.2).
    - **Inside the band:** mean ICE change = time moved between glucose bands + ICE change at the same glucose. Field:
      −1.7 + 2.6 = +0.9 mg/dL/h; generated −0.7 + 4.4 = +3.7. At the same glucose the generated person raises ICE
      1.8 mg/dL/h more than real people, in every third (low +4.1 against +2.2, middle +4.2 / +2.1, high +4.8 / +3.6).
    - **Eating:** after more insulin the generated person eats +6.6 ± 0.5 g/day more (unannounced +5.7 ± 0.5); the
      field +0.7 ± 3.4 (unannounced +1.5 ± 2.1). After less insulin both eat less (field −6.9 ± 3.7, generated
      −5.1 ± 0.5). Episode counts move alike (+0.11 / +0.13 a day). The more-insulin gap is under 2 se, so suggestive:
      at most about a third of the excess ICE.
    - The user-bolus inputs carry user decisions only (bolus_decisions), not Loop's automatic boluses, so they are not
      a hidden insulin channel like iob_net was.

170. **Holding the unannounced meals fixed strengthens the response both ways; it does not supply the missing
    asymmetry.** Diagnostic arm ml: the new-settings run replays the exact unannounced meals the person ate in the
    before-settings run of the same window (PLANT_MEAL_LOG, frozen tree only), so eating cannot respond to the
    change. Base recipe (oc), two trainings, e pool (334 scored edits):

    | | Field | oc (5 trainings) | Same meals (2) |
    |---|---|---|---|
    | Mean, more insulin | −8.42 | −5.57 ± 0.53 | −6.83 |
    | Mean, less insulin | +5.05 | +5.03 ± 0.28 | +6.05 |
    | TIR, more / less | +3.64 / −1.24 | +1.95 / −1.87 | +2.41 / −2.53 |
    | t<70, more / less | +0.74 / −0.85 | +0.77 / −0.71 | +0.91 / −0.68 |
    | t<54, more | +0.15 | +0.32 | +0.38 |
    | More insulin by own-level third | −5.5 / −10.0 / −9.0 | −3.1 / −5.3 / −8.6 | −3.5 / −6.2 / −10.3 |

    - Eating explains about 1.3 of the 2.9 mg/dL more-insulin shortfall, but it explains 1.0 of extra response on
      the less-insulin side too, where the base was already right. Field ratio of more- to less-insulin response is
      1.67; oc 1.11; same meals 1.13. The generated person's eating damps both directions about equally, so
      eating is not what makes the field asymmetric.
    - The fade arms (162, 168) gave the same pattern (more −6.9, less +5.7 to +5.8). Every lever tried so far scales
      the response; none gives the field's asymmetry. The low third still moves least (−3.5 against −5.5).
    - Next question: where does the field's asymmetry come from? Candidates are the field's selection (people who
      raise insulin are those running high and still falling) and what changes only after more insulin (fewer rescue
      treatments, fewer corrections). The next diagnostic compares the field's more-insulin and less-insulin edits.

171. **The generator's change error is all on the more-insulin side: it pushes back twice as hard as real people
    against added insulin, and exactly as hard as they do against removed insulin.** Push-back = arm's change in mean
    glucose minus the replay's (real ICE held fixed, the same edits and windows). oc0–4 averaged, e pool, by the oc0
    own-settings level third; person-bootstrap se (asym.py, asym3.py in runs/2026-10-13-ice-change/):

    | | Replay | Field | Generated | Field push-back | Generated push-back |
    |---|---|---|---|---|---|
    | More insulin, all (159) | −11.15 | −8.60 ± 1.14 | −5.74 | +2.55 ± 1.11 | +5.41 ± 0.68 |
    | low / mid / high third | | | | +2.8 / +1.1 / +3.4 | +5.4 / +6.0 / +5.0 |
    | Less insulin, all (139) | +9.48 | +5.05 ± 1.03 | +5.03 | −4.42 ± 1.11 | −4.44 ± 0.52 |
    | low / mid / high third | | | | −6.2 / −3.2 / −3.5 | −6.1 / −3.4 / −3.5 |

    - The replay's response is symmetric (−54 / −51 mg/dL per unit of ag); the field's is not (−41 / −22). Real
      people cancel 47 % of a cut and 23 % of a rise; the generated person cancels 47 % of both. On the less-insulin
      side the generator matches the field in every third to 0.2 mg/dL.
    - So the target is a push-back that is one-sided: something that answers more insulin in the generator and not in
      people. Lesson 170's same-meals arm removes push-back from both sides, so the eating response is not it alone.
    - Suspect under test: iob_net subtracts a fixed basal-level IOB (median absolute IOB at 02–05 over the whole record,
      dataset_v3.basal_iob), and the input is clipped at zero. In an arm with more basal the extra steady IOB reads as
      pending insulin all day, which the defense answers; in an arm with less basal the deficit is mostly clipped
      away. Loop's own IOB, what the person sees, is net of the schedule in force. Arm bi: PLANT_BASE_IOB_OWN=1, the
      baseline is the run's own 02–05 IOB over its last 3 nights (frozen tree, probe_bi.sh).

172. **Long-lag structure function (for additive): the generator matches donors by day out to 2 h and is 8–17 %
    rougher at 4–8 h; at night it is 1.19–1.21× at every lag.** rms of cgm(t+k) − cgm(t), cgm(t) in 90–180, per
    person, median over people. Pairs stay within one unbroken CGM run and one 14-day block of the record. Donors use
    clean endpoints only. e pool, 273 people; base recipe (oc) training 0, own-settings pre-window runs
    (sf_long_ice.py in runs/2026-11-01-ice-stateabl/).

    | Lag (min) | 5 | 15 | 30 | 60 | 120 | 240 | 480 |
    |---|---|---|---|---|---|---|---|
    | Donors, all hours | 6.35 | 14.83 | 23.88 | 35.00 | 43.96 | 49.58 | 53.10 |
    | Generated / donors, all | 1.09 | 1.05 | 1.04 | 1.05 | 1.09 | 1.12 | 1.14 |
    | Generated / donors, day 10–22 | 1.01 | 0.99 | 0.98 | 0.99 | 1.01 | 1.08 | 1.17 |
    | Generated / donors, night 00–06 | 1.21 | 1.19 | 1.19 | 1.19 | 1.21 | 1.18 | 1.14 |

    - The donors' day row falls from 240 to 480 min (58.5 → 52.0), because the daily cycle wraps around at that lag.
      The generator's falls less (63.3 → 60.6): its meals or day-to-day background vary more at the 4–8 h scale than
      donors' do.
    - Additive's twins are rougher than donors at 2–8 h by 13–27 % (their handoff 2026-11-03), as their gain/spread
      identity predicts.
    - On their own e-pool twins (408 people) additive's ratio is 1.03 at 5 min rising to 1.30 at 2 h at night, and
      1.00–1.03 by day at 2–4 h. Ours is flat at night from 5 min, so the two night excesses sit at different scales
      and are probably different mechanisms. The donors' clean-row filter is not a shared cause: without it, donor
      night spread rises only 2–4 % (generated/donor 1.18–1.11).

173. **Donors' lows fall at night in proportion to time; pooled and per-person shares agree** (for additive's handoff
    2026-11-03-additive-ice-night-low-share.md). Share of time-below-70 samples at 00–06 local, clean rows (filter
    off moves it ≤ 0.6 points per person). Pilot 202 donors: pooled 27.4 %, per-person median 28.1 %. e pool 273
    donors: pooled 24.7 %, per-person median 25.5 %. Night is 26.3 / 26.6 % of samples. Lows are concentrated (the top
    quarter of donors hold 56–60 % of low samples), but the night share does not rise with low count (Spearman
    −0.15 / −0.16). A per-14-day-block median reads 21–26 %, depending on the minimum low count, because blocks with
    few lows pull the median down (night_low_share.py in runs/2026-11-01-ice-stateabl/).
    - The generator, by the same rule (base recipe (oc) training 0, pre-window own-settings runs, 268 people):
      pooled 18.6 %, per-person median 18.7 %, flat in low count (Spearman −0.06; 20.0 / 17.6 / 19.0 / 17.0 by
      low-count quarter, donors 26.4 / 28.6 / 21.8 / 20.9). The structure is right, but the level is 6–7 points short:
      the generated person has too few of its lows at night, despite 1.2× the donors' night spread (lesson 172).
      Open lead for night t<70.

174. **Taking iob_net's basal baseline from the run's own nights makes the generated person respond more to both
    directions, not only to added insulin; not kept** (tests lesson 171's hypothesis). The defense input iob_net
    subtracts a fixed basal-IOB baseline (the donor's median 02–05 IOB over the whole record). In an arm that raises
    basal, the extra steady IOB reads as pending insulin. The test arm (`PLANT_BASE_IOB_OWN=1`, frozen plant only)
    replaces that baseline with the median of the run's own 02–05 IOB once an hour of night has passed. Base recipe
    (oc) trainings 0 and 1, the 335 scored e-pool edits, mean of the two trainings (oc spread over oc0–4 after ±):

    | Change in | Field | Base recipe (oc) | Own-night baseline |
    |---|---|---|---|
    | Mean, more insulin | −8.60 | −5.74 ± 0.56 | −6.53 |
    | Mean, less insulin | +5.05 | +5.03 ± 0.28 | +5.60 |
    | TIR, more | +3.76 | +1.99 ± 0.19 | +2.17 |
    | TIR, less | −1.24 | −1.87 ± 0.06 | −1.94 |
    | t<70, more | +0.73 | +0.77 ± 0.09 | +0.90 |
    | t<70, less | −0.85 | −0.71 ± 0.08 | −0.83 |

    - The more side moves 0.8 toward the field (z −1.7), but the less side moves 0.6 away from it (z +2.5), where the
      base recipe already matched. The more-to-less ratio barely moves (field 1.70, oc 1.14, test 1.17). Push-back
      against a rise falls 5.4 → 4.6 (field 2.6); against a cut it falls 4.5 → 3.9, under the field's 4.4.
    - So the fixed baseline is not what makes push-back one-sided. Like the same-meals arm (lesson 170), this change
      scales the whole response rather than its asymmetry. Level TIR median −6.3 / −5.5 (oc −6.0 / −5.1) and t<70 on
      the more side rise slightly; t<54 on the less side drops 0.09 past the base recipe's.
    - The run files were checked readable after the duplicate-launch overlap (9,748 per training, none bad).

175. **The field's asymmetry is regression to the mean. With it removed, the base recipe (oc) predicts the change
    within one standard error on mean, TIR and t<70 in both directions.** People raise insulin after a bad fortnight:
    in the 14 days before a more-insulin edit, mean glucose was 4.7 mg/dL above the 14 days before that, and TIR
    2.1 points below. Before a cut it was 0.9 lower. Some of the post − pre change would have happened with no edit.
    The generator's and the replay's changes (after − before settings on the same window) contain no such drift.
    Expected drift is taken from pseudo-edits on the same donors (967 days at least 28 days from any edit): the
    post − pre change regressed on the pre − earlier rise, with slope −0.44 for mean (−0.46 TIR, −0.39 t<70,
    −0.59 t<54). The field change minus that drift, by direction, person-bootstrap se (field_rtm.py,
    field_rtm2.py, field_rtm2.csv in runs/2026-11-01-ice-stateabl/):

    | | Field, raw | Field, drift removed | Base recipe (oc), 5 trainings | Replay |
    |---|---|---|---|---|
    | Mean, more insulin (161) | −8.47 | −6.24 ± 0.89 | −5.74 | −11.15 |
    | Mean, less insulin (139) | +5.05 | +4.49 ± 0.93 | +5.03 | +9.48 |
    | TIR, more / less | +3.73 / −1.24 | +2.36 ± 0.54 / −1.67 ± 0.58 | +1.99 / −1.87 | +2.89 / −2.12 |
    | t<70, more / less | +0.71 / −0.85 | +0.60 ± 0.16 / −0.64 ± 0.15 | +0.77 / −0.71 | +2.27 / −2.26 |
    | t<54, more / less | +0.15 / −0.12 | +0.09 ± 0.04 / −0.09 ± 0.04 | +0.32 / −0.28 | |

    - With the drift removed, real people cancel 44 % of a rise and 53 % of a cut, against the replay's response:
      symmetric, as the generated person is (47 % / 47 %). The one-sided push-back of lesson 171 was the field's
      selection, not a generator error, so lessons 170–174 chased a gap that is mostly not there.
    - The base recipe's change error is now inside the field's own uncertainty on every target outcome. What is
      left is t<54: it moves 3× the field's in both directions (a guard, but the largest relative error).
    - Limits: the drift slope treats the pre-edit rise as passing noise. Where an edit answers a lasting shift (a
      real change in needs), less of it reverts, so the true field change lies between the raw and the adjusted
      column. The slope's own uncertainty is not in the se. From here, change scores report both columns.

176. **With change prediction inside the field's noise, the largest gap is the depth of the generated person's lows:
    it enters lows as often as real people but goes deeper and recovers slower.** e pool, 337 scored edits, pre
    window with the person's own settings (level_lows.py, low_course.py in runs/2026-11-01-ice-stateabl/; base recipe
    (oc) trainings 0 / 1):

    | | t<70 | t<54 | t<54 per t<70 | TIR | Mean |
    |---|---|---|---|---|---|
    | Field | 2.45 | 0.32 | 0.13 | 78.2 | 141.4 |
    | Replay | 2.85 | 0.75 | 0.26 | 75.5 | 145.1 |
    | Base recipe (oc) | 4.54 / 4.16 | 1.67 / 1.44 | 0.37 / 0.35 | 73.0 / 73.0 | 145.3 / 146.7 |

    After glucose enters < 70 (2 h refractory), mean glucose at 15 / 30 / 60 / 120 min: field 70 / 85 / 107 / 119,
    lowest within 90 min 59.6, 21 % of entries reach < 54. Base recipe 65–67 / 78–80 / 101 / 106–109, lowest 55–56,
    31–34 %. Replay 69 / 81 / 102 / 114, lowest 57.6, 29 %. Entries per run are about the same in all three (field
    2,390, replay 2,307, generated 9,232–9,411 over its seeds), so the excess time below 70 is depth and duration, not
    frequency. The recovery lag runs past 60 min, where lesson 136's low-response kernel (fit on the pilot) ends.
    Part of the depth is the harness: the replay, with real ICE, already reaches < 54 after 29 % of entries.
    - This is also why the t<54 change is 3× the field's (lesson 175): both arms of an edit carry the deep lows.
    - Test arm lk1.5 (low-response kernel × 1.5, frozen plant `PLANT_LOW_KERNEL_SCALE`, probe_lk.sh), both trainings:
      kept only if t<70 and t<54 levels move toward the field without the change prediction leaving the field's
      noise (drift-removed field, lesson 175).

177. **The generated person's deep lows are the ones it enters with too much insulin: Loop has dosed into an ICE rise
    that then collapses. A stronger low-response kernel speeds the recovery but cannot reach them; not kept.**
    - **lk1.5 (kernel × 1.5), trainings 0 / 1, e pool:** pre-window own-settings t<70 4.54 / 4.16 → 4.26 / 3.73, t<54
      1.67 / 1.44 → 1.57 / 1.28 (field 2.45 / 0.32). Glucose 60 min after entry 101 → 109 (field 107), but at 15 min
      still 65–67 (field 70), lowest within 90 min 55–56 (59.6), 30–35 % of entries reach < 54 (21 %). Change
      prediction unchanged within the oc spread (mean more −5.89, less +5.00; t<70 +0.69 / −0.60), except TIR on the
      less side −2.04 against oc's −1.87 ± 0.06. The kernel starts at the crossing; the depth is decided before it.
    - **The approach is the field's** (low_approach.py): glucose at −60 / −30 / −15 / −5 / 0 min 111–112 / 95–96 / 85
      / 74–75 / 66 against the field's 117 / 98 / 85 / 74 / 66. Real people level off within 5 min (65, 67 at 10 min);
      the generated person keeps sliding (63, 63).
    - **By insulin on board at entry** (low_ice.py; field tercile cut points), the share of entries reaching < 54:

      | | Low IOB third | Middle | High third |
      |---|---|---|---|
      | Field | 0.14 | 0.22 | 0.27 |
      | Replay | 0.18 | 0.28 | 0.39 |
      | Base recipe (oc), training 0 / 1 | 0.18 / 0.15 | 0.27 / 0.24 | 0.57 / 0.53 |

      In the high third the generated person enters with 5.8–6.2 U against the field's 4.9 (replay 5.2), and insulin
      activity runs 2.0 / 2.9 / 3.4 / 3.4 U/h at −120 / −60 / −30 / 0 min against the field's 2.1 / 2.5 / 2.7 / 2.7:
      the extra insulin was delivered in the hour or two before the low. ICE in that hour is higher than the field's
      (79 / 47 / 26 at −30 / −5 / 0 against 49 / 25 / 14) and falls faster into the low; after entry the generated
      response matches the field's (163 at 30 min in both). In the low and middle thirds ICE, insulin and depth are
      close to the field's. So the excess t<54 is a dosing-into-a-collapsing-rise pattern, partly in the harness
      (replay 0.39) and more in the generator.

178. **The generated person's high-IOB lows follow meals that deliver less than was entered and bolused for; the
    generated meals realize about 8–16 % less ICE per entered gram than real ones.** e pool, pre window, own
    settings, base recipe (oc) training 0 (low_parts.py, low_meal.py, ice_per_g.py in runs/2026-11-01-ice-stateabl/):
    - **Parts of ICE before a high-IOB low** (IOB at entry ≥ 2.67 U): at −30 / −15 / 0 min, pulse 32 / 23 / 19 and
      background 47 / 49 / 9 mg/dL/h, total 79 / 72 / 25 against the field's 49 / 38 / 13. Glucose an hour before is a
      little lower than the field's (111 against 117), so Loop's extra insulin is not chasing a higher glucose.
    - **A carb entry in the 4 h before:** high-IOB lows 84 % in the field, 82–88 % generated, so the meal context is
      the field's. But for the generated ones the drawn meal tied to that entry is a median 0.62 (reaching < 54) or
      0.72 (not) of the entry, and 41–48 % are under 0.6, against 14 % of all generated entries (median 1.13, q10
      0.41, q90 3.62). Low and middle IOB thirds: drawn/entered median 0.96–1.31, as for all entries.
    - **Realized ICE per entered gram** (isolated entries ≥ 15 g, mean ICE over 0–3 h minus the hour before, × 3 h):
      field (1,619 meals) q10 / q25 / median / q75 / q90 −2.79 / 0.95 / 3.59 / 5.88 / 8.40, mean 3.05; generated
      (5,127) −2.76 / 0.61 / 3.03 / 5.43 / 8.13, mean 2.81. Same spread and lower tail, the body about 0.4–0.6 mg/dL
      per g lower. The per-person size scale (build_size_person.py, lesson 115) matches each person's median
      drawn-to-entered ratio to the reconstructed field meals, not the ICE those meals realize in closed loop.
    - Test arm sz1.15 (entry-started pulse sizes × 1.15, frozen plant `PLANT_SIZE_SCALE`, probe_sz.sh), both trainings.

179. **The generator does not inherit a too-fast insulin curve: against CGM, the stock Loop curve fits the response to a
    correction bolus best, so the plant keeps it.** Asked by simulator (2026-11-04): Loop's exponential curves are
    PK-shaped, and clamp GIR peaks later (about 90–134 min, 5–10 % of action left at 6 h; additive evidence §3.1), so
    ICE (= velocity + ISF × modelled activity) could carry a curve artifact.
    - **Where the curve is used.** Extraction (`extract.py`, the donor's Loop preset: adult 75 / child 65 / ultra-rapid
      55 min peak, 6 h, 10 min delay), so the training targets too; the plant body (`plant_v3.Insulin`, same presets),
      so replay identity holds; the person's pending-insulin input (plant IOB minus the basal IOB, same curve and net
      convention as Loop's IOB). Curve-free: ISF_tdd (688 / TDD^0.74, from total daily delivery). GE is off in the base
      recipe (oc) (`ge_sg` 0). The meal, low and band calibrations are fitted in closed rollouts through the same
      plant curve, so they are consistent with it.
    - **Fasting corrections, ice data** (fasting_corr*.py in runs/2026-11-04-ice-curve/; manual boluses ≥ 1 U, no
      carbs from −3 h to +6 h, no other manual bolus; 1,213 events in 207 e-pool donors, 347 with steady glucose
      before). Raw event means are set by the trigger: ICE is +27 mg/dL/h in the 15 min before (a rise being
      corrected), and every curve shows the same fall afterwards. Regressing ICE on dose × ISF_tdd within donor, with
      pre-bolus velocity and glucose as controls, a bigger correction raises ICE in proportion to the modelled
      activity under every curve tried (peak 75 / 100 / 120 / 140 min). The residual area is 68–88 % of the expected
      fall. Confounding by indication dominates: bigger corrections go to bigger unrecorded rises. The test cannot
      tell the curves apart, and under the stock curve it shows no late negative lobe, which a curve that acts too
      early would leave.
    - **Shape fit, simulator** (runs/2026-11-04-plant-curve-ice/; 440 steady-high carbless corrections, 72 v32 donors,
      shape and scale fitted together with a per-event drift). For rapid-acting donors, peak 75 fits best; peak 100 is
      +5.5 % SSE [+0.7, +10] and peak 120 clearly worse. A 7–8 h tail is about 0.5 % better. For ultra-rapid donors,
      peak 75–100 beats the 55 preset (+4.5 %). On the stock curve the mean residual is −11 mg/dL at 60–90 min and +5
      at 3–4 h: the free-living CGM response comes early and partly rebounds. Clamp GIR measures action with glucose
      held flat; the free-living response includes the body's restoring force.
    - **So** a slower plant curve with ICE re-extracted on it is not supported, and the full rebuild (re-extraction of both
      pools plus a 12 h chain on gamepc) was not run. Two small leads remain: the ultra-rapid preset (55) may be
      too fast for the body (about 4 % SSE), and if GE is ever turned on in the plant it would double-count the
      rebound that stock-curve ICE already carries.

180. **Drawing entry-started meals 15 % larger (sz1.15) is not kept: realized ICE per gram reaches the field's, but the
    lows barely move and level TIR gets worse.** e pool, both trainings, against the base recipe (oc) (probe_sz.sh,
    wait_sz.sh; runs/2026-11-01-ice-stateabl/):
    - **Per gram:** median 3.28 / 3.19 and mean 3.03 / 3.04 mg/dL per g against oc 3.03 / 2.81 and the field's
      3.59 / 3.05.
    - **Level lows** (field 2.45 / 0.32): t70 4.33 / 3.93 against oc 4.54 / 4.16; t54 1.58 / 1.34 against 1.67 / 1.44.
      The high-IOB third's < 54 share is unchanged (0.57 / 0.52 against 0.57 / 0.53).
    - **Level TIR median** against the field: −7.5 / −6.5, against oc −6.0 / −5.1. The five oc trainings span −4.1 to
      −6.0, so this is a regression; mean level rises 146 → 149 mg/dL.
    - **Change prediction** stays within noise of oc: more insulin TIR +2.21 against +1.95 (field +3.63); less TIR
      −2.04 against −1.87 (field −1.24, z −3.6); t70 +0.67 / −0.65 against +0.74 / −0.71.
    - **Why it can't work:** the field's reconstructed announced meals (158,302 meals, 468 donors) have a size-to-entry
      ratio of median 1.11, q10 0.39, q90 3.26, with 22 % under 0.6. The generator draws median 1.13 with 14 % under
      0.6. So meals that deliver less than was entered are at least as common in the field, and a uniform size scale
      only adds glucose everywhere.
    - **ICE after isolated entries, by IOB 15 min before** (ice_course.py; field cuts 1.52 / 2.79 U):
      - High-IOB third: field and generated agree (+31 / +33 / +31 against +31 / +38 / +35 mg/dL/h at 15 / 30 / 45
        min, with the same fall below zero after 3 h).
      - Low-IOB third: the generated peak is short (66 against 88 at 30 min, 59 against 90 at 45 min). That is where
        the per-gram shortfall sits, not in the meals before the high-IOB lows.
    - **Method trap:** binning by IOB *at* the entry step mixes conventions. In the field the meal bolus is already in
      that step's IOB; in the plant log it lands a step later. Binned that way, generated high-IOB entries look rare
      (235 against 540) and seem to collapse to −50 mg/dL/h. Bin on IOB before the entry.

181. **Before the generated high-IOB lows, the extra insulin is Loop's automatic delivery, not the person's boluses;
    generated background ICE is noisier at short lags than the field's.** e pool, pre window, own settings, base
    recipe (oc) training 0 (runs/2026-11-01-ice-stateabl/):
    - **Small entries are not missing** (entry_rate.py, entry_bg.py, entry_near.py). The field logs 6.18 entries a day
      against 5.20 generated, all of the gap in entries of 15 g or less (2.83 against 1.72 a day; carbs a day 149
      against 140). But 72 % of the field's small entries sit within 30 min of another entry: one meal entered in
      pieces. Isolated small entries are more common generated (1.12 against 0.79 a day).
    - **Size against entry by pre-entry IOB** (meal_by_iob.py): the generated draw is close to the reconstructed field
      meal in every IOB third (median 1.32 / 1.13 / 1.02 against 1.58 / 1.26 / 0.93).
    - **Insulin in the 3 h before crossing 70** (low_dose.py; person boluses = engine boluses within 2 min of a plant
      bolus action):

      | IOB at crossing | Person boluses, field / gen | Loop automatic (boluses + basal), field / gen | < 54 share, field / gen |
      |---|---|---|---|
      | Low third | 0.25 / 0.15 U | 1.11 / 1.03 U | 0.14 / 0.18 |
      | Middle | 1.06 / 0.80 | 2.20 / 2.42 | 0.22 / 0.27 |
      | High third | 4.49 / 4.69 | 3.18 / 4.80 | 0.27 / 0.57 |

      The person doses as in the field; Loop delivers 1.6 U more in the high third. IOB at the crossing is
      4.92 / 5.19 / 5.82 U for field / replay / generated, so about a third of the excess is the harness and two
      thirds the generator. Loop doses into the higher generated ICE of the half hour before (79 against 49 mg/dL/h
      at −30 min), mostly background (47).
    - **Background persistence** (bg_acf.py; 15-min ICE means with no entry in the 3 h before): the mean after a
      15-min ICE above +40 is the field's (63 / 56 / 49 / 52 against 61 / 56 / 51 / 53 at 15 / 30 / 60 / 90 min).
      But the generated sd is 57.8 against 53.5, and autocorrelation at 15 / 30 min is 0.29 / 0.16 against 0.39 /
      0.21: about 22 mg/dL/h of extra uncorrelated spread. Momentum and retrospective correction dose on that noise.
    - Test arm sp0.9 (background-ICE draws shrunk ×0.9 toward the predicted mean, `BGICE_SPREAD`, probe_sp.sh), both
      trainings. Keep only if the short-lag spread and autocorrelation move toward the field's, the high-third
      automatic insulin and < 54 share fall, and change prediction stays within noise.

182. **Shrinking the background-ICE draw ×0.9 brings the absolute level close to the field's but dulls the response to
    a settings change: not kept; ×0.95 under test.** Arm sp0.9 against the base recipe (oc), both trainings, e pool,
    333 scored edits (runs/2026-11-01-ice-stateabl/probe_sp.sh, `BGICE_SPREAD=0.9`):
    - **Level, own settings, pre window** (field / oc trainings 0–1 / sp0.9 trainings 0–1): t<70 2.45 / 4.54, 4.16 /
      3.63, 3.41; t<54 0.32 / 1.67, 1.44 / 1.19, 1.02; TIR 78.2 / 73.0, 73.0 / 76.7, 76.9; mean 141.4 / 145.3, 146.7 /
      141.4, 142.3. Median per-person TIR level −2.0 / −0.9, against −4.1 to −6.0 across five oc trainings. The
      largest level gain of any arm so far.
    - **Background overshoots:** sd 47.8 / 47.0 (field 53.5, oc 57.8); autocorrelation at 15 min 0.48 / 0.50 (field
      0.39, oc 0.29). Shrinking the draw 10 % cut the sd 17 %: fewer lows, fewer rescue swings. So ×0.9 is too far.
    - **High-IOB lows:** < 54 share in the high-IOB third 0.51 / 0.46 (oc 0.57, field 0.27). Loop's automatic insulin
      in the 3 h before crossing 70 is 4.6 / 4.7 U (oc 4.8, field 3.2). It moved only a little, so background noise is
      a small part of the extra automatic insulin.
    - **Change prediction** (more-insulin / less-insulin edits; field, oc mean ± sd over five trainings, sp0.9):
      - mean −8.46 (−6.24 drift-removed) / −5.50 ± 0.53 / −4.79; +5.05 / +5.03 ± 0.28 / +4.43 (z −2.6);
      - TIR +3.68 (+2.36) / +1.95 / +1.72; −1.24 / −1.87 / −1.80;
      - t<70 +0.72 (+0.60) / +0.74 ± 0.10 / +0.51 (z −2.8); −0.85 / −0.71 / −0.52 (z +2.8);
      - t<54 +0.14 / +0.31 / +0.17; −0.12 / −0.28 / −0.20. t<54 change moves to the field's.
      - Per-edit correlation with the field: t<70 0.20 / 0.15 against 0.22–0.31 for oc; mean 0.41 / 0.36 against
        0.39–0.48.
      The generated person responds less to a settings change in both directions. With a quieter, more predictable
      background, Loop absorbs more of the change. The less-insulin response falls short of the field's, where oc
      matched it.
    - **Verdict:** fails the keep bar (change prediction regresses beyond noise on the less side and in t<70
      correlation), though it fixes most of the level gap. The overshoot in sd and autocorrelation says the field sits
      between ×0.9 and ×1. Arm sp0.95 (both trainings, pinned to CPUs 4–15) tests whether half the shrink keeps most of
      the level gain without losing the response.

183. **Shrinking the background-ICE draw ×0.95 is kept: the background's spread and persistence match the field's, the
    level gap narrows beyond training noise, and change prediction holds.** New base = oc with `BGICE_SPREAD=0.95`
    (sp0.95). Both trainings, e pool, 334 scored edits (probe_sp.sh, wait_sp95.sh):
    - **Background shape** (bg_acf.py; field / oc / sp0.95 trainings 0–1): sd 53.5 / 57.8 / 52.0, 51.0;
      autocorrelation at 15 / 30 / 60 min 0.39 / 0.21 / 0.09 against oc 0.29 / 0.16 / 0.07 and 0.39, 0.41 / 0.21, 0.20 /
      0.09, 0.10. The mean after a 15-min ICE above +40 is unchanged and still the field's.
    - **Level, own settings, pre window** (field / oc 0–1 / sp0.95 0–1): t<70 2.45 / 4.54, 4.16 / 3.95, 3.67; t<54 0.32
      / 1.67, 1.44 / 1.35, 1.17; TIR 78.2 / 73.0, 73.0 / 74.8, 75.3; mean 141.4 / 145.3, 146.7 / 143.9, 143.9. Median
      per-person TIR against the field −3.6 / −2.6, outside the five oc trainings' −4.1 to −6.0. High-IOB third < 54
      share 0.54 / 0.49 (oc 0.57 / 0.53, field 0.27).
    - **Change prediction** (field, drift-removed in brackets where known / oc mean ± sd of five / sp0.95):
      - mean, more insulin −8.53 (−6.24) / −5.62 ± 0.53 / −5.40; less +5.05 / +5.03 ± 0.28 / +4.74 (z −1.3);
      - TIR +3.74 (+2.36) / +1.99 / +1.98; −1.24 / −1.87 / −1.91;
      - t<70 +0.72 (+0.60) / +0.74 ± 0.10 / +0.58 (z −2.0); −0.85 / −0.71 ± 0.08 / −0.57 (z +2.0);
      - t<54 +0.14 / +0.31 ± 0.04 / +0.22; −0.12 / −0.28 ± 0.04 / −0.23. Both closer to the field.
      - Per-edit correlation with the field: TIR 0.23 / 0.28, t<70 0.25 / 0.24, mean 0.42 / 0.38, all inside oc's
        range (0.23–0.32, 0.22–0.31, 0.39–0.48) bar mean training 1 at its edge.
    - **Verdict:** kept. TIR change is unchanged. t<54 change and the level move toward the field beyond noise. t<70
      change on more insulin moves to the drift-removed field (+0.58 against +0.60) but undershoots on less insulin by
      the same amount (−0.57 against −0.85). Summed t<70 change error is unchanged, 0.28 against 0.30. The remaining
      cost is a slightly dull less-insulin response (mean +4.74 against +5.05), within 1.3 sd.
    - Lesson 182's ×0.9 overshot both shape statistics (sd 47, autocorrelation 0.49) and dulled the response further,
      so the field sits near ×0.95. The level lows that remain (t<70 3.8 against 2.45) are not background noise. They
      sit in the high-IOB third, where Loop's automatic insulin before crossing 70 is still 4.6 / 4.7 U against 3.1 (oc 4.8).

184. **The ×0.95 background shrink does not hold on trainings 2–3: the level gain repeats, but the response to a
    settings change dulls beyond noise, so lesson 183's keep is withdrawn and the base recipe (oc) stays the base.**
    Trainings 2 and 3, e pool, 335 scored edits (probe_sp_oc.sh, wait_sp95b.sh):
    - **Level, own settings, pre window** (field / oc 2–3 / sp0.95 2–3): t<70 2.45 / 4.37, 4.70 / 3.74, 4.00; t<54 0.32
      / 1.51, 1.69 / 1.18, 1.29; TIR 78.2 / 74.3, 72.6 / 76.3, 74.4; mean 141.4 / 144.1, 146.3 / 142.1, 145.2. The same
      gain as trainings 0–1 (t<70 about −0.6, TIR about +1.9). Median per-person TIR against the field −1.9 / −3.9.
    - **Background shape:** sd 52.8 / 53.5 (field 53.5); autocorrelation at 15 / 30 / 60 min 0.35, 0.36 / 0.17, 0.18 /
      0.06, 0.08 against the field's 0.39 / 0.21 / 0.09, slightly under where trainings 0–1 matched.
    - **Change prediction** (field, drift-removed in brackets / oc mean ± sd of five / sp0.95 2–3):
      - mean, more insulin −8.60 (−6.24) / −5.74 ± 0.56 / −4.84 (z +1.9); less +5.05 / +5.03 ± 0.28 / +4.62 (z −1.8);
      - TIR +3.76 (+2.36) / +1.99 ± 0.19 / +1.62 (z −2.3); −1.24 / −1.87 ± 0.06 / −1.98 (z −2.4);
      - t<70 +0.73 (+0.60) / +0.77 ± 0.09 / +0.63 (z −1.8); −0.85 / −0.71 ± 0.08 / −0.54 (z +2.5);
      - t<54 +0.15 / +0.32 / +0.20; −0.12 / −0.28 / −0.20;
      - per-edit correlation with the field: TIR 0.26 / 0.24, t<70 0.19 / 0.23, mean 0.41 / 0.39, at the low end of oc's
        range.
    - **Verdict:** not kept. Over four trainings every response measure except t<54 moves the same way, away from the
      field: the generated person reacts less to more or less insulin. TIR and the less-insulin t<70 change lose about
      2 sd on trainings 2–3. Two trainings were not enough to see it; lesson 183 read a 1–2 sd dulling as noise.
      Change prediction is the use case, so the level gain does not pay for it.
    - **What it says about the lows that remain:** in the field, the more-insulin edits add t<70 equal to about 29% of
      the starting level (0.72 on 2.45). The generator adds about 16% under both recipes (0.74 on 4.4; 0.60 on 3.8).
      The generator's surplus lows barely respond to insulin, and shrinking the background removes responsive and
      unresponsive lows alike. The next fix should take out lows that do not move with insulin and leave the
      insulin-driven ones.
    - Watcher pitfall: level_lows.py names each run dir by its training (`rd[8:11]`), so a base and an arm of the same
      training overwrite each other in one call. Run it once per dir.

185. **Most generated low time does not move with a settings change: about 80 % falls at the same moments under both
    settings. Those shared lows are the deep ones, entered through a sharp ICE drop. The drops themselves have the
    field's size; the generator has more entries, recovers more slowly in the first minutes, and more of its entries
    go below 54.** Base recipe (oc) training 0, e pool, scored edits (runs/2026-11-01-ice-stateabl/low_pair.py,
    low_dip.py):
    - **Pairing:** each edit's before-settings and after-settings rollouts share window and seed. Low time (< 70) is
      split into shared (low in the other arm within ±15 min), only-before and only-after. More-insulin edits: low
      minutes +19 %, of which shared stay level and only-after time almost doubles the only-before time (274 k against
      144 k). Less-insulin: −15 %. Training 1 is the same (+15 %, −12 %).
    - **Shared against unshared lows** (more-insulin edits, after arm): lowest glucose 52.6 against 59.4; least ICE
      within 30 min of entry −72 against −62 mg/dL/h. The 2 h before is alike: background ICE 33.5 / 35.0, meal pulse
      28.6 / 25.5, IOB 3.27 / 3.03 U, insulin activity 1.87 / 1.95 U/h, glucose 2 h before 120 / 122, night share 0.27
      / 0.31. Compression dips are rare (comp below −5 in few entries) and do not explain them.
    - **ICE drop at entry, field / generated / replay:** least ICE within 30 min, 10th / 25th / 50th / 75th percentile
      −170 / −105 / −52 / −14 against −173 / −112 / −55 / −14 and −173 / −104 / −52 / −13. The size of the drops is
      the field's. But the generator enters 70 about 30 % more often per run (9,613 entries over three seeds against
      2,453), and more entries reach < 54 even without a sharp drop (0.32 against 0.17 where the least ICE stays above −100).
    - **ICE just after entry** (low_ice.py): +5 min 36 against the field's 54 mg/dL/h (low IOB third 8 against 26, high
      third 71 against 89); 75–90 min 61 / 53 against 74 / 71. By 15–30 min it is the field's. The generated rescue
      starts about 5 min late and fades earlier.
    - **Reading:** the excess lows are not the insulin-responsive kind. Removing background noise (lessons 182–184)
      takes out lows that move with insulin and lows that do not, alike. The levers left are how often the person
      drifts down to 70 and how fast the response starts once there. The share of lows that respond to insulin falls
      with them: field t<70 rises 0.72 on 2.45 under more insulin (24 % drift-removed), the generator 0.74 on 4.4 (17 %).

186. **Starting the low response at 75 instead of 70 changes nothing; not kept. Correction to lesson 176: the
    generator enters lows about 30 % more often than the field, not as often.** Arm lk75 (frozen plant
    `PLANT_LK_THR=75`, probe_lk.sh), trainings 0 and 1, e pool, 335 scored edits:
    - **Change prediction** (field / oc mean ± sd of five / lk75): mean, more insulin −8.60 / −5.74 ± 0.56 / −5.91;
      less +5.05 / +5.03 ± 0.28 / +5.04; TIR +3.76 / +1.99 ± 0.19 / +2.09, −1.24 / −1.87 ± 0.06 / −1.82; t<70 +0.73 /
      +0.77 ± 0.09 / +0.76, −0.85 / −0.71 ± 0.08 / −0.71; t<54 +0.15 / +0.32 / +0.34, −0.12 / −0.28 / −0.29. Every z
      within ±1. Per-edit correlation TIR 0.31 / 0.31, t<70 0.27 / 0.28, mean 0.49 / 0.42, oc's.
    - **Level, own settings, pre window, training 0:** t<70 4.49 (oc 4.54), t<54 1.68 (1.67), TIR 72.9 (73.0), mean
      145.8 (145.3). Training 1's level table was lost to a gamepc reboot; its median per-person TIR is oc's (−5.1).
    - Moving the trigger 5 min earlier does not reach the depth, as lesson 177 found for a stronger kernel: the low
      is set before the response starts.
    - **Correction:** lesson 176 compared entry totals (generated 9,232–9,411 against field 2,390) as if per run, but
      the generated total is over three seeds. Per run the generator enters < 70 about 3,100 times against the
      field's 2,400, +30 % (lesson 185 has the same from low_dip.py: 9,613 / 3 against 2,453). The excess time below
      70 is frequency as well as depth.

187. **The extra entries below 70 are the generator's, not the harness's, and they start from glucose already under
    120 with ICE pushing up.** Entries per person-day, pre window, own settings, clean rows, 2 h refractory (base
    recipe (oc) training 0; low_rate.py in runs/2026-11-01-ice-stateabl/):

    | | Field | Replay | Generated |
    |---|---|---|---|
    | All entries | 1.14 | 1.10 | 1.41 |
    | IOB at entry, low / middle / high third (field cuts) | 0.38 / 0.39 / 0.38 | 0.34 / 0.38 / 0.38 | 0.50 / 0.41 / 0.50 |
    | Glucose 60 min before < 90 / 90–120 / 120–160 / > 160 | 0.19 / 0.42 / 0.30 / 0.23 | 0.20 / 0.41 / 0.27 / 0.22 | 0.31 / 0.55 / 0.33 / 0.23 |
    | Mean ICE 60–30 min before < 0 / 0–40 / 40–80 / > 80 | 0.21 / 0.38 / 0.26 / 0.30 | 0.17 / 0.36 / 0.26 / 0.31 | 0.20 / 0.45 / 0.34 / 0.42 |
    | Night (22–6) / day | 0.32 / 0.83 | 0.29 / 0.81 | 0.40 / 1.01 |
    | Share reaching < 54 | 0.22 | 0.29 | 0.34 |

    - With the measured ICE the harness enters lows at the field's rate (1.10 against 1.14), so the +24 % is the
      generator. Its share reaching < 54 adds to it: the replay's 0.29 is the harness, the rest the generator.
    - The excess starts low and slow: all of it from glucose under 120 an hour before, none from above 120; none
      where ICE was falling (< 0) an hour before, all where it was positive. The generated person drifts across 70
      from the 80–120 range while counteraction is pushing up. Real people in that state mostly stay above.
    - It is spread over night and day in proportion, and over both the low and high IOB thirds (not the middle).
    - Next: compare time spent in 70–120 and the glucose and ICE course in it, field against generated, to see
      whether the generated person spends longer there or crosses from it more often per hour spent.

188. **The generated person does not spend longer near 70; it falls fast through 80–120 more often, and each fast fall
    looks like a real one. Judged against the drift-removed field, lesson 184's background shrink is a trade, not a
    loss.** Base recipe (oc) training 0, pre window, own settings (low_rate.py):
    - **Hours a day in 70–80 / 80–90 / 90–100 / 100–120:** field 0.90 / 1.52 / 2.05 / 4.83, replay 0.86 / 1.39 / 1.90 /
      4.55, generated 0.97 / 1.51 / 1.90 / 4.14. **Share of that time falling faster than 30 mg/dL/h:** field 0.22 /
      0.22 / 0.23 / 0.25, replay the same, generated 0.26 / 0.26 / 0.28 / 0.30.
    - **During fast falls in 80–120,** ICE now / 30 / 60 min before 21 / 46 / 56 field, 22 / 47 / 56 replay, 26 / 48 / 55
      generated; insulin activity 1.37 / 1.34 / 1.30, 1.38 / 1.34 / 1.29, 1.41 / 1.36 / 1.29 U/h. The mechanism is the
      field's: a counteraction that fades over the hour, with the insulin of the moment. The generator only has more of
      these fades, which is the excess short-lag background spread of lesson 181.
    - **Lesson 184 re-read against the field's own target.** The z-scores in 182–184 measure distance from the base
      recipe, not from the field. Against the drift-removed field (lesson 175, its person-bootstrap se), error / se of
      oc against sp0.95 (four-training mean): mean more 0.56 / 1.26, less 0.58 / 0.20; TIR more 0.69 / 1.04, less 0.34
      / 0.48; t<70 more 1.06 / 0.03, less 0.47 / 0.57. Summed 3.70 against 3.58. The t<54 change, the largest relative
      error, falls from 3.4× the field's to 2.3×. So the shrink trades a duller more-insulin response in mean and TIR
      for better t<70 and t<54 change and level. Lesson 184 stands as not kept on the rule (response measures moved
      beyond training noise), but the response error against the field did not grow overall.
    - **Test arm spown:** shrink ×0.95 plus lesson 174's own-night iob_net baseline (`PLANT_BASE_IOB_OWN=1`), which
      strengthened the response both ways by about as much as the shrink weakens it. All four trainings (0–3,
      probe_spown.sh, 0 and 2 then 1 and 3 in sequence, CPUs 4–15). Kept if the level and t<54-change gains of the
      shrink hold and the mean, TIR and t<70 change stay within the base recipe's training spread or move toward the
      drift-removed field.

189. **The background shrink ×0.95 combined with the own-night insulin-on-board baseline (spown) keeps the shrink's
    gain in level lows and restores the change response in mean glucose, t<70, and TIR when insulin increases. It loses
    the shrink's t<54-change gain, and it overstates the TIR loss when insulin decreases by about 0.1 point on all four
    trainings. Not kept on the rule; the trade is put to Pete.**
    Trainings 0–3, e pool, 333 scored edits (probe_spown.sh, score_spown.sh):
    - **Level, own settings, pre window** (field / oc 0–3 / spown 0–3): t<70 2.45 / 4.54, 4.16, 4.37, 4.70 / 3.96, 3.66,
      3.72, 4.07; t<54 0.32 / 1.67, 1.44, 1.51, 1.69 / 1.36, 1.18, 1.21, 1.37; median per-person TIR against the field
      −6.0, −5.1, −4.1, −5.7 / −4.0, −3.2, −2.7, −4.2. These are the same gains as the shrink alone (lessons 183–184).
    - **Change prediction** (field, drift-removed in brackets / oc mean ± sd of five / spown four-training mean, z
      against oc's spread):
      - mean glucose: more insulin −8.46 (−6.24) / −5.50 ± 0.53 / −5.51 (z 0.0); less +5.05 (+4.49) / +5.03 ± 0.28 /
        +5.09 (z +0.3);
      - TIR: more +3.68 (+2.36) / +1.95 ± 0.18 / +1.91 (z −0.4); less −1.24 (−1.67) / −1.87 ± 0.06 / −1.98 (z −3.0).
        Per training −1.90, −2.01, −2.03, −1.99 against oc's −1.80 to −1.94;
      - t<70: more +0.72 (+0.60) / +0.74 ± 0.10 / +0.73; less −0.85 (−0.64) / −0.71 ± 0.08 / −0.69;
      - t<54: more +0.14 / +0.31 ± 0.04 / +0.29; less −0.12 / −0.28 ± 0.04 / −0.30. The shrink alone gave +0.20 / −0.20.
        The own-night baseline gives back all of that gain;
      - per-edit correlation with the field: TIR 0.23–0.27, t<70 0.24–0.31, mean 0.38–0.46, all inside oc's range.
    - **Against the drift-removed field,** error / se summed over mean, TIR, and t<70 in both directions (same 333 edits):
      oc 3.86, spown 3.97. Change prediction is unchanged within noise.
    - **Verdict:** not kept on the bar set in lesson 188. The level gain holds. The t<54-change gain does not. The TIR
      change when insulin decreases moves away from the field: 0.11 point, beyond oc's training spread of 0.06 but 0.2
      of the field's se. This is the first arm that lowers level lows on four trainings without dulling the response in
      mean glucose, TIR when insulin increases, or t<70. Whether a realism gain in level that leaves change prediction
      the same is worth keeping is a question of what the generator is for, so it goes to Pete.
    - The own-night baseline strengthens every response, the t<54 one included. So it cannot both offset the shrink's
      dulling and keep the shrink's t<54 gain. A fix aimed at the fast-fall excess of lesson 188 has to act on the
      short-lag spread alone, not on the whole background.

190. **A fifth training confirms lesson 189: the background shrink plus own-night baseline (spown) overstates the TIR loss
    when insulin decreases on every training, so on the rule it is not kept.** Training 4, e pool, 333 edits, five
    trainings of spown against the base recipe's (oc) five (score_spown5.sh):
    - TIR change, less insulin: spown −1.90 / −2.01 / −2.03 / −1.99 / −1.95 against oc −1.80 to −1.94 (field −1.24,
      drift-removed −1.67); z −3.0 unchanged. Every other change measure is inside oc's spread: mean −5.63 / +5.08, TIR
      more +1.96, t<70 +0.74 / −0.68, t<54 +0.28 / −0.28 (|z| ≤ 0.8).
    - Error / se against the drift-removed field, summed over mean, TIR and t<70 in both directions: oc 3.86, spown 3.74.
    - Level, training 4: t<70 3.62, t<54 1.07, TIR 75.2; median per-person TIR against the field −3.5 (oc4 −5.2).
    - So the trade stands as lesson 189 put it: level lows closer to the field on five trainings out of five, change
      prediction unchanged against the field, one change measure 0.1 point further from it. Pete's call.

191. **New base recipe (Pete, 2026-11-08): the base recipe (oc) with the background draw narrowed ×0.95
    (`BGICE_SPREAD=0.95`) and the own-night insulin-on-board baseline (`PLANT_BASE_IOB_OWN=1`).** Adopted on lessons
    189–190. Low time is closer to the field on all five trainings; change prediction against the drift-removed field is
    unchanged (3.74 against 3.86). The cost is that it overstates the TIR loss on less-insulin edits by 0.1 point.
    Its five trainings are runs_v32oc{0-4}TcB2FGUCGLBGGSKaLKELsp0.95own_v32st_noslow_e; later arms are built on it and
    scored against those five. Probes already running on the old base (the announcement and clock tests of lessons
    192 on) are paired within it, and any fix they keep is re-checked on the new base before it is frozen for frontier.

192. **Per-edit skill is real but modest, and replay ranks edits better than the generator on time below 70 and mean
    glucose. The generator's lead is size, not ranking.** e pool, 333–337 edits, five trainings averaged, predictions
    from the pre-edit window alone (score_change.py `SC_WINS=pre`; peredit.py, field_rtm2p.py in
    runs/2026-11-01-ice-stateabl/). Pearson r of predicted against field change, drift removed (lesson 175), 90% bootstrap:
    | | TIR | t<70 | mean |
    |---|---|---|---|
    | New base (lesson 191) | 0.30 [0.21, 0.39] | 0.27 [0.14, 0.38] | 0.39 [0.30, 0.52] |
    | Old base (oc) | 0.33 [0.24, 0.42] | 0.20 [0.07, 0.33] | 0.40 [0.30, 0.52] |
    | Replay | 0.30 [0.20, 0.39] | 0.38 [0.25, 0.50] | 0.47 [0.40, 0.54] |
    - Removing the drift barely moves r, so the skill is not regression to the mean lining up with edit direction.
    - Within one direction the generator's r drops: TIR 0.17 (more) / 0.22 (less), t<70 0.17 / 0.04, mean 0.20 / 0.22.
      Replay holds t<70 at 0.27 / 0.42 and mean at 0.36 / 0.17. The generator knows the size of a type of change; it ranks
      edits of the same type less well than replay does, most of all on the low side.
    - Averaging in the post-edit window (the scorer's default) changes nothing material: replay's lead is not from seeing
      the future.
    - The "noise ceiling" from real-edit against pseudo-edit spread (TIR 7.49 against 7.07, so r ≤ 0.33; t<70 0.34; mean
      0.45) is not a ceiling: replay's mean r exceeds it. Pseudo-edit change is not a clean stand-in for the noise at a
      real edit, so it cannot bound skill. Lesson 139's "near the noise ceiling" reading is withdrawn.
    - What this sets as a target: per-edit ranking within a direction on t<70 and mean, where replay is ahead while
      overstating size about 2×. The generator's person reacts to the new settings; replay keeps the old disturbance. Why
      the frozen disturbance ranks better is the next question.

193. **Feeding a dropped carb entry back to the person as eaten (PLANT_SHADOW_ENTRY=1) brings back only a quarter of
    the background food lost when entries are switched off, and costs another 3.8 TIR points.** oc0, e pool, pre-edit
    window, own settings, 1,023 runs per arm (runs/2026-11-07-ice-habit/ann_parts.py). With ANNOUNCE=0 each entry the
    person would have made is dropped from Loop; under the shadow arm the person still counts it as food in their own
    inputs. Medians per run:
    | | entries on | entries off | off + shadow |
    |---|---|---|---|
    | ICE per day | 1699 | 1404 | 1471 |
    | meal-pulse ICE per day | 723 | 792 | 689 |
    | background after a meal | 42.5 | 21.2 | 31.9 |
    | meals per day | 6.6 | 7.2 | 6.5 |
    | mean glucose | 146 | 155 | 163 |
    | TIR | 72.7 | 68.9 | 65.1 |
    | t<70 | 3.6 | 2.3 | 1.5 |
    - With entries off, the person draws more and larger meal pulses (7.2 a day), which hides part of the background loss.
      The shadow puts the meal count and pulse size back to the entries-on level and recovers half of the after-meal
      background, but the total stays 228 mg/dL·day short of entries-on.
    - Same-clock habit of the background (sk_rest) stays at 0.13 against 0.25 with entries on: the entry was carrying the
      daily rhythm, and the shadow doesn't bring it back.
    - Which no-entry TIR is right (−3.8 or −7.6 against entries on) cannot be read off these runs: no-entry candidates
      need a real-data anchor (days or people with few entries, matched on intake) before the shadow is frozen for
      frontier. Kept off by default until then.

194. **A per-person clock on meal-start timing alone halves the habit-predictability gap without new lows; the clock's
    background and meal-size parts add lows and are dropped.** oc0, e pool, pre-edit window, own settings, 220 rollouts
    paired with the same people's real days (runs/2026-11-07-ice-habit/build_clock.py, meal_eval.py; frontier's
    meal_stats detector). Simulated minus own real days, mean ± bootstrap se:
    | | base | full clock | meal timing only |
    |---|---|---|---|
    | habit_skill | −0.103 ± 0.013 | −0.085 ± 0.015 | −0.051 ± 0.013 |
    | habitual_excess | −0.104 | −0.091 | −0.100 |
    | meals per day | +0.77 | +0.65 | +0.64 |
    | meal_jitter_min | +7.5 | +6.2 | +7.1 |
    | level t<70 / TIR | 3.61 / 75.0 | 4.26 / 73.6 | 3.32 / 74.8 |
    - These clocks were fitted on all of each person's real days, the scored days included. A refit leaving the scored
      days out (`HELDOUT=1 MEAL_ONLY=1`, on the new base for trainings 0 and 1) agrees with the in-sample offsets at
      r 0.86; its runs are the test that decides it.
    - The meal clock moves the average daily profile, not the day-to-day repetition: habitual_excess (habit against a
      clock-shuffled null) is unchanged. The remaining habit gap needs meal times that follow the person's own previous
      days, which a fixed profile can't give.
    - Showing the person's model the meal bolus that a dropped entry would have carried (PLANT_SHADOW_BOLUS=1, not
      delivered) changes nothing beside lesson 193's shadow entry (ICE 1480 against 1471 per day, TIR 65.1 both). The
      missing bolus input is not why no-entry food stays short.

195. **Fitted on held-out days, the meal-timing clock closes a sixth of the habit gap, not half: most of lesson 194's
    gain was in-sample fit. Not added to the base.** New base (lesson 191), trainings 0 and 1, pre-edit window, own
    settings, 220 rollouts; clock refitted with each person's scored days left out (build_clock.py `HELDOUT=1
    MEAL_ONLY=1`, clock_ho_meal_s{0,1}.json; probe_spck.sh). Simulated minus own real days:
    | | training 0: base → clock | training 1: base → clock |
    |---|---|---|
    | habit_skill | −0.076 → −0.064 (se 0.013) | −0.070 → −0.057 |
    | habitual_excess | −0.090 → −0.085 | −0.095 → −0.091 |
    | meal_jitter_min | +8.0 → +6.5 | +8.7 → +8.0 |
    | level t<70 / TIR | 2.90 / 76.3 → 2.78 / 76.1 | 2.48 / 76.1 → 2.60 / 76.5 |
    - Same sign on both trainings, no lows cost, but small, and it moves the average daily profile only. The new base is
      already nearer the field on habit than oc was (−0.076 against −0.103), and its meal count is close (+0.1 to +0.2 a
      day against +0.8).
    - What's left is repetition: habitual_excess, habit against a clock-shuffled null, is a third of the field's on every
      arm. Closing it needs meal starts that follow the person's own previous days (a model-side memory), not a fixed
      profile. Recorded as the meal-rhythm target; change prediction (lesson 192) stays first.

196. **The no-entry background drop is food tied to carb entries, plus a glucose push, both multiplied about fourfold
    by the model's own persistence. It is not a response to insulin.** oc0, first 60 e edits, pre window, inputs logged
    every step (PLANT_XLOG=1), 177 matched run pairs; the network teacher-forced day by day as the plant runs it (24 h
    re-warm), one input group at a time taken from the entries-on run (runs/2026-11-07-ice-habit/swap_inputs.py).
    Share of the background gap each group closes (off with on's group / on with off's group):
    | group | entries off (gap 395/day) | shadow entry (gap 216/day) |
    |---|---|---|
    | own recent background (bgice_ema, bgice) | 77% / 75% | 80% / 73% |
    | entry inputs (carbs, since_entry, unbolused, entered_unabsorbed) | 10% / 15% | −6% / −6% |
    | glucose (bg, trend, forecast, low flags) | 7% / 1% | 23% / 11% |
    | net IOB, bolus, meal | ≤ 3% each | ≤ 7% each |
    - Per run, the ICE drop with entries off is 95% of the withheld insulin's nominal effect (ISF × −5.6 U/day, r 0.81),
      but that is coincidence: people with more entries lose both more insulin and more entry-tied food. The net-IOB input
      carries almost none of it.
    - With the shadow entry, the entry inputs are restored, and what's left is higher glucose (163 against 146) lowering
      the background, amplified by persistence. Whether that is right depends on the real glucose effect on background
      ICE at matched state, which is not yet measured. The fourfold multiplier is how much the model leans on its own
      recent background, not proof that its persistence is wrong: lesson 183 found background persistence at the
      field's under the ×0.95 shrink. Whether it explains the day-level spread excess (bg_day_sd +0.9 to +1.8, lesson
      195) is untested.

197. **The generator's per-edit misses track its own level miss in the pre-edit window. Knowing the person's real
    recent level would lift within-direction ranking on TIR and mean by about 0.1 r.** New base, five trainings, pre
    window, drift removed (runs/2026-11-01-ice-stateabl/peredit_why.py, peredit_lvl.py, blend.py).
    - Residual of the field change after the generator's prediction correlates with the generator's level miss (arm with
      own settings minus field TIR, same pre window): TIR +0.30 (more) / +0.34 (less), mean −0.35 / −0.27, t<70 ~0. A
      person generated too well controlled gains too little from more insulin and loses too little from less.
    - The generator with its level miss as a second predictor, cross-fitted by person (5 folds): TIR 0.17 → 0.27 (more)
      and 0.22 → 0.35 (less), mean 0.20 → 0.29 and 0.22 → 0.28. The pre-window field level is known before the edit, so
      this is usable information, not a peek.
    - The miss is partly a person trait (r 0.57 with the same person's miss at their other edits, 134 edits), but the
      other-edit miss does not help as a predictor: the window's own level is what counts.
    - Blending replay and generator gains little (50/50: TIR 0.34, t<70 0.37, mean 0.47 against replay 0.30 / 0.38 /
      0.47): on t<70 and mean, replay's ranking already holds most of what the generator adds.
    - Shifting the level to the pre-window field was already tried (lesson 144: level right, change prediction no
      better, lows up). So the level miss marks the edits the generator gets wrong rather than causing them; read as a
      regression term, it is a calibration of the prediction, not a plant fix. What both point at is the generated
      person's glucose spread and response at their real operating point, the same fault lessons 134 and 143 found.

198. **Background ICE by glucose matches the field up to 220 mg/dL and collapses above 260.** Same people and pre-edit
    windows, new base training 0, entries on, seed 0; away from meals (outside detected meal events plus 2 h, no entry in
    the 3 h before); per person, ICE minus the person's own mean, median over people (runs/2026-11-07-ice-habit/
    bg_by_glucose.py). Both sources carry the same confound (food raises glucose), so the comparison is like for like:
    | glucose | <80 | 80–100 | 100–120 | 140–160 | 180–220 | 220–260 | ≥260 |
    |---|---|---|---|---|---|---|---|
    | real (250) | −14.5 | −8.9 | −4.0 | +8.1 | +14.4 | +19.7 | +33.6 |
    | generated (301) | −14.7 | −8.4 | −2.5 | +7.0 | +13.9 | +14.6 | +0.1 |
    - Per-person slope from 90–130 to 180–260, per 100 mg/dL: real +24.7 (IQR 10.8–44.7), generated +22.2 (6.8–36.8).
    - Above 260 the generated person's background is ~33 mg/dL/h below a real person's at the same glucose. Not the
      plant's add-ons: the ns arm (oc0 with calib_bg_band zeroed and the low/high kernels removed, 276 people) reads
      +15.6 / +12.2 / +6.2 in the top three bands, the same collapse.
    - Not the network fed real history either: teacher-forced on 60 trained donors' held-out tails
      (runs/2026-11-01-ice-stateabl/calib_glucose.py), the background head's mean error is −0.4 to −2.6 mg/dL/h in every
      band, −2.4 at ≥260 (real 51.9, predicted 53.1). The collapse exists only in closed loop. The generated person
      reaches 260+ by a different route than the field, through their own generated history, with less food behind the
      high. Generated highs then fall back faster than real ones, the high-side twin of lesson 188's fast falls through
      80–120.
    - For lessons 193 and 196: the glucose channel that lowers the shadow-entry background is right in the 140–220 range
      where most of that arm's time sits. So the shadow arm's extra TIR loss is not a glucose artifact there, and above
      260 the generator understates the background, if anything.

199. **The generator's weak low-side ranking is its per-person low exposure, not its response: it gives lows to the
    wrong people.** New base, e pool, pre window, drift removed (runs/2026-11-01-ice-stateabl/peredit_noise.py,
    pre_lows.py, spread_sens.py).
    - Not simulation noise: r of the average over k of the five trainings rises only 0.27 → 0.30 (TIR), 0.24 → 0.27
      (t<70), 0.37 → 0.39 (mean) from k = 1 to 5; training-to-training r 0.72–0.77, so infinitely many trainings would
      reach 0.31 / 0.28 / 0.43.
    - The field's t<70 change on less-insulin edits follows the person's pre-window t<70: r −0.53 (136 edits); more
      lows, more to lose. On more-insulin edits, −0.09.
    - The generator's own logic is right: its predicted t<70 change on less-insulin edits follows its own pre-window
      t<70 at r −0.67 (replay −0.62). But its pre-window t<70 tracks the field's at only r 0.39 per edit, 0.43 per
      person (replay 0.77), so its predicted change carries none of the field's signal (r with the field change 0.00).
    - A uniform spread change does not fix who has lows: person-level r with field t<70 is 0.45 / 0.46 / 0.48 at
      background spread ×0.9 / ×0.95 / ×1.0 (oc0). Spread moves a person's lows by a median 8.5 points of t<70 per
      unit (IQR 2.8–14.8). The generator's people have more lows than the field (median 3.2 against 1.9) and less TIR
      (73.9 against 80.1) in the same windows.
    - Under test: a per-person spread fitted so each person's generated pre-window t<70 matches the field's
      (build_ps.py, calib_bg_spread_person in a copy of the checkpoint, probe_ps.sh, pre window both settings).
200. **A per-person spread fitted to each person's lows fixes who has lows and the low-side ranking, but costs the
    more-insulin ranking: the generator's lows are wrong apart from its highs, so one spread number cannot fit both.**
    Training 0, e pool, 337 edits, pre window, drift removed; spread s = 0.95 + (field − generated pre-window t<70) /
    slope, clipped to [0.6, 1.2] (83 of 265 people at a clip; median 0.85) (runs/2026-11-01-ice-stateabl/build_ps.py,
    probe_ps.sh, ps_eval.py, ps_split.py).
    - Who has lows: person-level r with field t<70 0.47 → 0.69 (log scale 0.49 → 0.71); median t<70 3.17 → 3.51
      (field 1.9), TIR 73.9 → 74.9 (field 80.1).
    - Per-edit r, base → per-person spread (90% of the difference), replay beside it: t<70 on less-insulin edits
      0.10 → 0.32 (+0.07 to +0.34; replay 0.42), TIR on less-insulin 0.15 → 0.25 (+0.01 to +0.19). On more-insulin
      edits TIR 0.13 → 0.02 (−0.27 to +0.04) and mean 0.29 → 0.17 (−0.20 to −0.01); mean over all 0.45 → 0.40.
    - Not leakage from a person's other edits: on the 203 edits of single-edit people, t<70 on less-insulin edits goes
      0.10 → 0.40 (+0.11 to +0.49).
    - The cost comes from the 134 people whose spread was narrowed. Their generated time below 70 falls only 4.8 → 3.7
      (field 1.4) while time above 180 falls 20.6 → 15.5, past the field's 17.1, and their predicted TIR gain from more
      insulin drops to +0.6 against the field's +2.4. The 79 widened people match on lows (1.7 → 4.0, field 3.1) but
      their highs, already too many, rise (24.8 → 27.4, field 15.3).
    - Not kept. The low side needs its own per-person lever. Under test: the closed-loop low-response kernel
      (calib_low_kernel, a lift for about an hour after each drop below 70) at strength ×2 and with its trigger moved to
      80 (probe_lk.sh, training 0), to measure how each moves each person's lows, then a two-number fit per person:
      spread to the highs, low response to the lows.
201. **Real days show no distinct meal-timing types, only a weak weekday/weekend difference, which the generator lacks.**
    Meals from meal_stats.events on ICE (same detector both sources); per day a load-weighted onset density on the 24-h
    circle; two-group clustering share of variance against "blended" days (each day keeps its meal count, onsets resampled
    from the person's pooled meals) (runs/2026-11-08-ice-daytypes/day_types.py, e pool, base arm training 0).
    - Distinct types: none beyond the blended null. Excess −0.029 ± 0.006 real, −0.023 ± 0.005 generated (163 two-week
      windows, 133 people); on full real records (263 people, median 68 days) 2% of people beat the null at p < 0.05,
      below the 5% expected by chance.
    - Weekday vs weekend: real same-kind day pairs are more alike by 0.021 ± 0.008 cosine (full records 0.026; 21% of
      people above 0.05); generated 0.000 ± 0.004, although the network is fed the weekday.
    - Day-to-day persistence, weekday held: real 0.011 ± 0.009, generated −0.003 ± 0.006; none in either.
    - Person-level agreement real vs generated is near zero on all three (−0.12, 0.14, 0.05).
    Limits: the ICE detector is noisy, two weeks is short, and rare regimes (travel) would not show as a second type. Day
    types are not worth building on this evidence; the weekday difference is a small, specific gap.
202. **The low-response kernel cannot set a person's lows; the per-person anticipatory defense is collapsed to one
    person.** Training 0, e pool, own settings, pre window (runs/2026-11-01-ice-stateabl/probe_lk.sh, lk_sens.py).
    - Low kernel ×2 cuts a person's time below 70 by a median 0.25 points (IQR 0.06–0.61), about a tenth; triggering
      it below 80 instead of 70 moves 0.08. Person-level r with field lows stays 0.49–0.50. The field gap is about
      1.3 points (generated median 3.17, field 1.90). Lows are set by how often a person approaches one, not by recovery
      once below 70.
    - The network's anticipatory defense (v3m13: a ramp on background ICE keyed to projected glucose, with a per-person
      onset and strength) has both per-person rows at zero in every person (10th–90th percentile within ±0.01): the
      prior collapsed them, so every generated person defends identically, against the field's personal onset
      (lesson 69, memory "low response is a personal trait").
    - Under test: the defense moved for everyone, onset 20 mg/dL earlier and strength ×2 (build_def.py, probe_def.sh),
      to measure how each moves each person's lows and highs before a per-person fit.
    - Result of the defense arms (def_sens.py): strength ×2 cuts a person's lows by a median 0.89 points (IQR 0.40–1.90;
      median 3.17 → 1.92, field 1.90) and adds 2.6 points above 180; onset 20 mg/dL earlier cuts 0.63 and adds 1.5.
      Spread moves both the same way (per +0.1: lows +0.85, highs +2.4). The defense trades lows for highs and the
      spread moves them together, so the two set a person's lows and highs separately. Under test: both fitted per
      person to the field's pre-window lows and highs (build_psd.py: spread median 0.83, defense ×0.94 median, IQR
      ×0.25–×2.97, 121 of 265 at a limit; probe_psd.sh, training 0).
203. **Fitting spread and defense strength per person sets the levels and the low-side ranking but makes the generator
    resist insulin: the defense is triggered by insulin on board.** Training 0, e pool, pre window, drift removed
    (runs/2026-11-01-ice-stateabl/build_psd.py, probe_psd.sh, psd_post.sh).
    - Levels: TIR level error median |.| 7.6 → 4.4; median lows 3.17 → 2.73 (field 1.90), highs 21.7 → 20.1 (field
      17.0); person-level r with field lows 0.49 → 0.66.
    - Per-edit r, base → fitted (90% of the difference): t<70 on less-insulin edits 0.10 → 0.33 (+0.07 to +0.36; single-
      edit people 0.10 → 0.35); TIR within noise everywhere; mean 0.45 → 0.27 (−0.27 to −0.11), more-insulin mean 0.29 →
      0.11 (−0.29 to −0.05).
    - The pooled response breaks: on more-insulin edits the predicted mean-glucose change shrinks from −6.30 (base) to
      −3.39 against the field's drift-removed −6.24, and the TIR gain from +2.20 to +1.13 (field +2.36). The defense acts
      when glucose minus insulin on board points low, so extra insulin sets it off and it cancels part of the insulin;
      at the strengths the fit asked for (121 of 265 people at ×0.25 or ×4) it is a resistance. Spread alone (lesson 200)
      shrank the same change less (−5.09).
    - Not kept. Under test: a low-side spread, an extra factor on the background draw's glucose-lowering deviations only
      (BGICE_SPREAD_LO, calib_bg_spread_lo_person in plant_v3), which trims the low tail without reacting to insulin on
      board; ×0.8 for everyone first (probe_slo.sh, slo_post.sh), to measure its effect on lows, highs and the pooled
      response before a per-person fit with the spread.
204. **A low-side spread cuts lows without the defense's resistance, but alone it raises highs and overstates the
    response to insulin.** Training 0, e pool, pre window, drift removed: the background draw's glucose-lowering
    deviations ×0.8 for everyone on top of the base (runs/2026-11-01-ice-stateabl/probe_slo.sh, slo_post.sh, slo_sens.py).
    - Levels: median lows 3.17 → 1.17 (field 1.90), highs 21.7 → 30.6 (field 17.0); TIR level error median −4.0 → −8.1.
      Per person it cuts lows a median 1.70 points (IQR 0.86–2.92) and adds 6.9 above 180 (IQR 3.3–11.8): per unit it
      moves highs about four times as hard as lows, against the spread, which moves them the same way. The two are
      well conditioned for a per-person fit.
    - The response grows instead of shrinking: on more-insulin edits the predicted mean-glucose change is −14.3 against
      the field's drift-removed −6.24 (base −6.30), and the TIR gain +4.03 (field +2.36). The cause is the level: the
      generated people run higher, so the controller and the edit act on more time above range. The defense (lesson
      203) damps the response and this lever amplifies it, so the response tracks how high the person runs, not the lever.
    - Per-edit r, base → arm: t<70 0.23 → 0.11 (−0.17 to −0.07), more-insulin t<70 0.08 → −0.08; mean 0.45 → 0.26; TIR
      0.25 → 0.30 (0.00 to +0.11).
    - Not kept as a uniform factor. Under test: spread and low-side spread fitted per person to the field's pre-window
      lows and highs (build_pss.py: spread median 0.83, IQR 0.69–0.93; low-side median 1.01, IQR 0.84–1.20; 79 values
      at a limit; linear prediction lows 2.05, highs 18.6), which brings the level back, to see whether the response
      returns to the field's with it (probe_pss.sh, pss_post.sh, training 0).
205. **Fitting spread and low-side spread per person sets the levels and keeps the response to insulin: the first fit
    that does both.** Training 0, e pool, pre window, drift removed (runs/2026-11-01-ice-stateabl/build_pss.py,
    probe_pss.sh, pss_post.sh, pss_sens.py).
    - Levels: TIR level error median |.| 7.6 → 4.5; median lows 3.17 → 2.92 (field 1.90; the linear step predicted
      2.05, so lows respond less than linearly to the cut), highs 21.7 → 18.4 (field 17.0); person-level r with field
      lows 0.49 → 0.80 (spread + defense: 0.66).
    - Pooled response: mean-glucose change on more-insulin edits −6.49 (field drift-removed −6.24, base −6.30), on
      less-insulin edits +4.41 (field +4.49, base +5.25). TIR gain on more-insulin edits +1.78 (field +2.36, base +2.20);
      t<70 change unchanged from the base (+0.87 / −0.77 against the field's +0.60 / −0.64).
    - Per-edit r, base → fitted (90% of the difference): t<70 on less-insulin edits 0.10 → 0.33 (+0.07 to +0.36); TIR on
      more-insulin edits 0.13 → 0.30 (0.00 to +0.34); TIR on less-insulin edits 0.15 → 0.04 (−0.23 to +0.02); mean 0.45
      → 0.32 (−0.17 to −0.03), its loss on less-insulin edits (0.21 → 0.07). TIR and t<70 over all edits within noise.
    - Under test: the same fit on training 1 (its own base levels, training 0's per-person effects), and a second
      linear step on training 0 from the fitted point (pss2: spread median 0.72, 98 of 265 at the 0.6 limit), to see
      whether closing the remaining lows gap helps the ranking.
    - Training 1 repeats it (90% of the difference): t<70 on less-insulin edits 0.11 → 0.33 (+0.06 to +0.37), TIR on
      more-insulin edits 0.05 → 0.27 (+0.09 to +0.36); mean on less-insulin edits 0.26 → 0.01 (−0.37 to −0.11), TIR on
      less-insulin edits 0.27 → 0.16 (−0.23 to +0.01). Pooled mean change −5.51 / +5.96 (field −6.24 / +4.49).
    - The second step (pss2) is worse on every ranking and doubles the more-insulin response (−10.2): dropped.
    - The cost sits with people fitted to a low-side factor below 0.9 (pss_split.py): when they cut insulin the field's
      mean glucose barely moves (−0.4 and −1.5 drift-removed, n 40 and 29), but the fit predicts +7.1 and +13.9 (base
      +5.5, +5.3). With the glucose-lowering swings trimmed, nothing offsets the insulin removed. Under test: the
      low-side factor floored at 0.9, spread refit by least squares where floored (pssq9, 88 and 73 people), trainings 0
      and 1.
    - Floor at 0.9 (pssq9), trainings 0 / 1, base → floored (90% of the difference): t<70 on less-insulin edits 0.10 →
      0.30 (+0.06 to +0.32) / 0.11 → 0.28 (−0.02 to +0.33); TIR on more-insulin edits 0.13 → 0.24 / 0.05 → 0.21 (+0.05 to
      +0.28); mean over all edits back within noise (0.45 → 0.40, 0.39 → 0.34); still lost on less-insulin edits: mean
      0.21 → 0.09 (−0.23 to −0.02) / 0.26 → 0.11 (−0.25 to −0.06), TIR 0.15 → 0.06 / 0.27 → 0.14 (−0.26 to −0.02).
      Pooled mean change −5.39 / +4.03 and −5.29 / +4.24 (field −6.24 / +4.49); TIR level error |.| 4.5 / 5.4 (base 7.6
      / 6.9). Under test on trainings 2 and 3.
    - Trainings 2 / 3 (pssq9), base → floored: t<70 on less-insulin edits −0.03 → 0.27 (+0.10 to +0.45) / −0.06 → 0.33
      (+0.20 to +0.58); t<70 over all edits 0.22 → 0.29 / 0.22 → 0.36 (+0.05 to +0.22); TIR on less-insulin edits 0.21 →
      0.02 (−0.31 to −0.03) / 0.20 → 0.08 (−0.20 to −0.03); TIR on more-insulin edits +0.05 / +0.10 (inside noise); mean
      within noise. The pooled response to added insulin is dulled on these two: mean change −4.09 / −3.96 against base
      −5.71 / −5.95 and field −6.24; TIR gain +1.24 / +0.99 against base +1.88 / +1.72 and field +2.36. Level error |.|
      4.9 / 5.0 (base 6.9 / 7.6).
    - Four trainings, then: the low-side change ranking on less-insulin edits gains +0.20, +0.17, +0.30, +0.39 (beyond
      noise on three) and level error falls on all four; the TIR ranking on less-insulin edits loses 0.09, 0.13, 0.19,
      0.12 (beyond noise on three), and on two trainings the response to added insulin is a third too small. Not kept
      on the rule; the trade is put to Pete. Training 4 under test to complete the five.
    - Training 4 (pssq9): t<70 on less-insulin edits 0.05 → 0.38 (+0.08 to +0.55); but TIR over all edits 0.33 → 0.20
      (−0.19 to −0.07) and on more-insulin edits 0.30 → 0.14 (−0.27 to −0.05), where trainings 0–3 gained; mean within
      noise; pooled mean change −7.88 / +4.63 (base −8.76 / +5.16, field −6.24 / +4.49); level error |.| 5.1 (base 6.8).
      Over five trainings: low-side ranking on less-insulin edits +0.20 to +0.39 on all five (beyond noise on four),
      level error lower on all five, TIR ranking lower somewhere on four of five (all edits −0.01, 0.00, −0.07, −0.05,
      −0.13). Not kept on the rule; with Pete.
    - Spread rescaled to the base median 0.95, between-person differences kept (pssq9r, trainings 2 / 4): t<70 on
      less-insulin edits still gains (−0.03 → 0.29, 0.05 → 0.43), but TIR on less-insulin edits still loses (0.21 →
      −0.02, 0.16 → 0.03, both beyond noise), TIR over all edits on training 4 0.33 → 0.23 (−0.16 to −0.04), the t<54
      change inflates to ±0.47–0.53 (field ±0.09–0.12, base ±0.20–0.28), and half the level gain goes (|.| 5.5 / 5.8).
      So the narrowed median spread is not the cost; the TIR loss is the per-person low-side fit's own.
206. **Why the per-person low-side fit costs the TIR ranking: it sets each person's response with the wrong sign.**
    In the field (pss_split.py, lesson 205) the people whose real lows exceed the generator's (fitted low-side factor >
    1.1) lose the most TIR when they cut insulin (−3.4 / −3.6 drift-removed) and the people with fewer real lows (< 0.9)
    lose none (+0.5); the fit predicts −0.3 / −1.2 and −2.4 / −2.3, the reverse. More glucose-lowering background swings
    stand in for the lows but make the person respond less to the insulin removed. A person who is more sensitive to
    insulin than the population rule (ISF from TDD) would have both: more lows and a larger response. Under test: the
    plant's existing insulin-response gain (PATIENT_INSULIN_GAIN, insulin away from the person's typical rate TDD/24 acts
    at the gain; lesson 52 tried it on levels only), ×0.8 and ×1.25 for everyone on training 0 (probe_ig.sh, ig_post.sh,
    ig_sens.py), to measure its effect on each person's lows, highs and response before a per-person fit.
    - Result, training 0, for everyone (base → gain ×0.8 / ×1.25; 90% of the ×1.25 difference): per-edit r TIR 0.25 →
      0.21 / 0.30 (+0.01 to +0.10), mean 0.45 → 0.38 / 0.50 (+0.02 to +0.08), more-insulin mean 0.29 → 0.22 / 0.38 (+0.03
      to +0.17); t<70 0.23 → 0.20 / 0.19 (inside noise), more-insulin t<70 0.08 → −0.02. Pooled change, more insulin:
      mean −6.30 → −5.16 / −8.04 (field drift-removed −6.24, raw −8.47), TIR +2.20 → +1.65 / +3.17 (+2.36, raw +3.73);
      less: mean +5.25 → +3.83 / +6.39 (+4.49); t<54 ±0.33–0.35 → ±0.25 / ±0.52 (field ±0.09–0.12). Levels: lows 3.09
      / 3.63, highs 24.6 / 20.4 (base 3.17 / 21.7), TIR level |.| 9.0 / 7.1 (base 7.6). The ranking rises with the gain:
      the edit's own effect grows against the rollout's noise. The response overshoots the drift-removed field by a third
      and the t<54 change grows.
    - Per person the gain moves lows weakly and unevenly (+0.98 per unit, IQR −0.71 to +4.16; highs −4.9), so fitting it
      to a person's lows sends most people to a limit (170 of 265 at 0.6 / 2.0 with per-person effects; 223 of 265 at 0.7
      / 1.6 with pooled ones). Not a per-person lever on lows; no per-person fit run (build_psg.py kept in the run dir;
      plant_v3 reads calib_ins_gain_person, inert without it).
    - Trainings 1 and 2 (base → ×1.25; 90% of the difference): mean-glucose ranking 0.39 → 0.46 (+0.04 to +0.10) and 0.40
      → 0.43 (−0.00 to +0.08); more-insulin mean 0.20 → 0.32 and 0.19 → 0.28 (both beyond noise); TIR over all edits 0.26 →
      0.29 and 0.26 → 0.27 (inside noise); less-insulin TIR 0.27 → 0.24 and 0.21 → 0.13 (−0.15 to −0.00); t<70 inside
      noise. So the mean ranking gain replicates on three of three, the TIR gain only on training 0. The response
      overshoots on both sides: more-insulin mean −7.1 (field drift-removed −6.24), less-insulin mean +6.0 / +6.3 (+4.49),
      less-insulin TIR −2.5 / −2.8 (−1.67 ± 0.58); t<54 change ±0.35–0.46 (field ±0.09–0.12). Not kept on the old base;
      tested on the new base (lesson 207).
207. **The floored per-person fit (pssq9) is the base from 2026-11-10 (Pete).** Kept against the strict rule, as lesson 191
    was: per-person lows match the field (r 0.80 against 0.49), the time-below-70 ranking on insulin cuts gains on all
    five trainings, and the TIR level error falls, at a TIR ranking cost on four of five (lesson 205). New arms are built
    on the pssq9 checkpoints (icegen_v32oc{S}TcB2FGUCGLBGGSKaLKELpssq9.pt, BGICE_SPREAD and BGICE_SPREAD_LO unset,
    PLANT_BASE_IOB_OWN=1) and scored against its five runs (runs_v32oc{S}TcB2FGUCGLBGGSKaLKELpssq9_v32st_noslow_e).
    - Under test: pssq9 + insulin-response gain ×1.25 for everyone on all five trainings (lane_pg.sh), to see whether the
      gain's TIR ranking gain (lesson 206) offsets the fit's TIR ranking cost.
    - Result, trainings 0–3 (pssq9 → pssq9 + gain ×1.25; ps_eval.py PS_BASE=pssq9; 90% of the difference): mean ranking
      0.40 → 0.47, 0.34 → 0.46, 0.37 → 0.46, 0.38 → 0.43, beyond noise on all four; TIR 0.24 → 0.30 (−0.00 to +0.13), 0.26 →
      0.28, 0.19 → 0.27 (+0.02 to +0.14), 0.20 → 0.24; t<70 0.30 → 0.34, 0.27 → 0.30, 0.29 → 0.30, 0.36 → 0.40; no ranking
      worse beyond noise anywhere. Change size moves onto the field for TIR and mean: more-insulin mean −5.4 / −5.3 / −4.1 /
      −4.0 → −6.8 / −6.3 / −5.8 / −5.4 (field drift-removed −6.24 ± 0.89), TIR +1.4 / +1.3 / +1.2 / +1.0 → +2.1 / +1.9 / +1.8 /
      +1.3 (+2.36 ± 0.54); less-insulin TIR −1.0 / −1.4 / −1.1 / −1.1 → −1.4 / −1.8 / −1.8 / −1.6 (−1.67 ± 0.58), mean +4.0 /
      +4.2 / +4.0 / +4.0 → +5.4 / +5.2 / +5.4 / +4.9 (+4.49 ± 0.93). The cost is the low side's size: more-insulin t<70
      +0.88 / +0.52 / +0.74 / +0.81 → +1.13 / +0.97 / +1.04 / +1.07 (+0.60 ± 0.16), less −0.87 / −0.64 / −0.82 / −0.82 → −1.18 /
      −0.90 / −1.03 / −0.97 (−0.64 ± 0.15), t<54 change ±0.22–0.41 → ±0.45–0.67 (±0.09–0.12). Levels unchanged (TIR |.| 4.5–5.5).
      Together the two fix each other's response size on TIR and mean, but the lows respond about 1.7× the field. Training 4
      and a middle gain ×1.12 (lane_pg2.sh, trainings 0–1) under test; the trade goes to Pete.
    - Training 4 replicates: TIR ranking 0.20 → 0.27 (+0.02 to +0.13) and mean 0.18 → 0.27 (+0.03 to +0.12), both beyond
      noise; t<70 0.35 → 0.37. Change sizes: more-insulin TIR +1.45 → +2.05, mean −7.9 → −8.2, less-insulin TIR −1.29 →
      −1.70, mean +4.6 → +5.5; t<70 +0.78 → +1.11 and −0.73 → −1.07, t<54 ±0.32 → ±0.54. So on five trainings the mean
      ranking gains beyond noise on all five, TIR on two (up on all five), and the low-side change is 1.7× the field on all
      five.
    - Middle gain ×1.12 on trainings 0–1 (pssq9 → ×1.12, against ×1.25): mean ranking 0.40 → 0.45 (+0.01 to +0.08) and
      0.34 → 0.43 (×1.25: 0.47, 0.46); TIR 0.24 → 0.29 (+0.00 to +0.11) and 0.26 → 0.32 (×1.25: 0.30, 0.28); t<70 0.30 →
      0.35, 0.27 → 0.28; nothing worse beyond noise. Change sizes: mean −6.0 / −6.1 and +4.8 / +4.8 (field −6.24, +4.49),
      TIR +1.6 / +1.9 and −1.3 / −1.7 (+2.36, −1.67); t<70 +1.00 / +0.75 and −1.02 / −0.71 (×1.25: +1.13 / +0.97, −1.18 /
      −0.90; field +0.60, −0.64), t<54 ±0.31–0.48. ×1.12 keeps nearly all of the ranking gain, puts mean change on the
      field, and cuts the low-side overshoot to 1.2–1.6× (training 0's pssq9 alone is already 1.4×).
    - ×1.12 on trainings 2–4 does not hold that up: mean ranking 0.37 → 0.43 (+0.02 to +0.09), 0.38 → 0.37, 0.18 → 0.23
      (−0.01 to +0.08); TIR 0.19 → 0.21, 0.20 → 0.22, 0.20 → 0.22, all inside noise. Over five trainings ×1.12 gains mean
      ranking beyond noise on two (×1.25: five) and TIR on one at the edge (×1.25: two). Change sizes averaged over five:
      mean −5.8 / +4.8 (field −6.24 / +4.49), TIR +1.5 / −1.4 (+2.36 / −1.67), t<70 +0.91 / −0.90, about 1.45× the field
      (×1.25 about 1.7×, pssq9 alone about 1.25×). Only ×1.25 passes the keep rule on ranking; its low-side change is
      overstated. The choice between them goes to Pete.

208. **frontier's held-out gen.py donors had no per-person fit; two steps of the pssq9 recipe, fitted on the 28 days
    before each scored window, bring their levels to the field on the unseen window.** The checkpoint fit (lesson 207)
    covers the e pool only, so gen.py's 166 i-donors ran at BGICE_SPREAD 0.95 with lows about twice the field's.
    runs/2026-11-12-ice-ifit/ (gamepc; fit_i.py, compare.py, lane*.sh): gen.py with the window moved back 28 days
    (WIN_SHIFT_DAYS) as the fit window; field = clean-masked CGM, as score_change.field; generated = non-compression CGM,
    two seeds. Slopes are the e pool's medians (pss_sens.pkl), what a person with no slopes of their own gets after
    shrinkage; QMIN 0.9, floored refit weight 3, s clipped [0.6, 1.2]. 156 donors fitted; 10 without a week of clean data
    in the fit window keep 0.95 / 1.0. Scored window (not used in fitting), 152 donors, training 0 / 1, base → step 1 →
    step 2, field in brackets:
    | | median | median abs. error per donor | mean bias |
    |---|---|---|---|
    | t<70 [1.12] | 2.32/1.72 → 2.10/1.66 → 1.71/1.35 | 1.17/0.91 → 0.94/0.93 → 0.81/0.73 | +1.31/+0.63 → +1.90/+1.30 → +0.84/+0.37 |
    | >180 [19.9] | 22.8/22.6 → 21.0/21.8 → 20.2/20.1 | 6.84/5.38 → 4.59/4.69 → 4.49/4.22 | |
    | TIR [78.2] | 74.3/75.1 → 75.5/75.4 → 77.0/78.5 | 7.03/5.44 → 4.25/4.94 → 4.01/3.95 | −1.69/−2.08 → −2.17/−2.78 → −0.45/−0.21 |
    | mean [145.0] | 149.1/148.6 → 144.0/144.8 → 143.8/143.5 | 9.65/8.18 → 7.45/7.44 → 7.46/6.26 | |
    - One step with median slopes sets highs and TIR but not lows: on the low side the median slope is too weak for the
      low-prone people, and lows rose for those whose low-side spread went above 1. The second step, from the measured
      fit-window levels, fixes most of it. Donors over 4% t<70: field 15, base 40/22, step 2 23/21.
    - Left: median t<70 still 0.2–0.6 above the field; training 0's worst donor (+16.2 over field) is worse than at base
      (+11.8). Step 2 puts spread at the 0.6 floor for 40/27 donors and low-side at the 0.9 floor for 68/45: the spread
      range, not the step count, now limits the low-prone people.
    - Checkpoints: gamepc ~/frozen/gen-v32-ifit2/icegen_v32oc{0,1}TcB2FGUCGLBGGSKaLK.pt (md5 bde1bce9 / 5eb456e8; the rest
      of the dir links ~/frozen/gen-v32). Run with that GEN_DATA, PLANT_BASE_IOB_OWN=1 and no BGICE_SPREAD (it overrides
      the per-person values).

209. **The base from 2026-11-13 (Pete): pssq9 plus insulin-response gain ×1.25 (PATIENT_INSULIN_GAIN=1.25).** Chosen
    over ×1.12 (lesson 207): only ×1.25 gains ranking of edits beyond training noise (mean glucose on five trainings of
    five, TIR on two), and puts the mean and TIR change sizes onto the field. Its known cost, reported beside every
    result: the change in time below 70 is about 1.7× the field's, in both directions, so insulin-adding candidates look
    worse on lows than they are and insulin-cutting ones look better. Scored runs: suffix `pssq9ig1.25_v32st_noslow_e`,
    five trainings. gen.py donors: the lesson 208 fit with the gain added; levels re-checked in runs/2026-11-12-ice-ifit
    (arm fit2g) before frontier rebuilds on it.

210. **On frontier's gen.py donors the gain ×1.25 lifts absolute lows off the field, and the spread fit cannot take it
    back: keep the lesson 208 fit (ifit2) under the gain.** runs/2026-11-12-ice-ifit, 152 donors scored, trainings 0 / 1.
    - ifit2 → ifit2 + gain, scored window: median t<70 1.71 / 1.35 → 2.52 / 2.12 (field 1.12); donors over 4% 23 / 21 →
      40 / 40 (field 15). TIR 77.8 / 79.1 (field 78.2), highs 18.3 / 17.9 (field 19.9), per-donor TIR error 4.2 / 3.9:
      everything but the lows stays on the field.
    - A third step refit with the gain on (ifit3, fit_i.py STEP=3) does not help: median t<70 2.57 / 2.34, donors over
      4% 40 / 38, per-donor t<70 error 1.26 / 1.19 against 1.17 / 1.10. The step's slopes were right (low-side change
      per unit spread 9.9 / 7.4 against the assumed 8.5), but of the ~100 donors whose lows had to fall, half sit on the
      floors (spread 0.6, low-side 0.9) and moved −0.06 / −0.13 against −1.7 / −1.5 wanted; the ~20 whose lows were too
      low rose as asked, so the median went up.
    - The floors stay: below 0.9 the low-side factor and a deeper spread step cost change prediction on insulin cuts
      (lesson 207). So with the gain, absolute time below 70 on these donors reads about 1.4 points high at the median,
      and over twice the field's count of donors exceed the 4% budget. Matters for the per-person low budget that sets
      the operating point: the generator will pick operating points more cautiously than the field would support.

211. **The gain's excess lows come from lows that last too long at high insulin-on-board; applying the gain to sustained
    insulin only (PATIENT_INSULIN_GAIN_TAU=24) puts levels back on the field but gives up most of the ranking gain.** Put
    to Pete. runs/2026-11-12-ice-ifit (lowanat.py, compare_g2.py), runs/2026-11-01-ice-stateabl (lane_gtau.sh, ps_eval.py
    with PS_BASE).
    - Anatomy, gen.py donors' scored window: field ~1.0 lows a day, mean 25 min, 8% an hour or longer, insulin-on-board
      at entry 1.8 U. ifit2 without gain: same count, mean 34–39 min, 14–16% over an hour. With gain ×1.25: mean 43–45
      min, 21–22% over an hour, entry IOB 2.6–2.8 U. The count is right; the duration and the IOB are not.
    - Cause: the gain acts on every deviation from the typical rate (TDD/24), boluses included, though the generator
      learned ICE around boluses at gain 1. A gain anchored to field insulin at the same clock time is not possible:
      generated insulin correlates 0.28 with the field's (0.34 over 3 h); meals are drawn.
    - PATIENT_INSULIN_GAIN_TAU=<h>: the gain applies to the person's own insulin activity averaged over ~tau hours
      (exponential) against the typical rate; each bolus pulse acts at gain 1. Default off.
    - gen.py donors (ifit2, trainings 0 / 1): median t<70 1.81 / 1.34 (field 1.12, gain 2.52 / 2.12, no gain 1.71 /
      1.35), donors over 4% 17 / 17 (field 15, gain 40 / 40); low anatomy back to the no-gain shape.
    - e pool, five trainings, against gain ×1.25 (paired): mean-glucose ranking −0.02, −0.05, −0.01, −0.03, −0.05
      (beyond noise on 1 and 4); TIR and t<70 ranking within noise. Against no gain, the more-insulin mean ranking gain
      holds on 2 of 5 (×1.25: 5 of 5), about where ×1.12 sat. Change sizes, mean of five: mean glucose −6.20 / +5.02
      (field −6.24 / +4.49; ×1.25 −6.49 / +5.25); t<70 1.55× / 1.43× the field (×1.25 1.77× / 1.61×); TIR on added
      insulin +1.66 (field +2.36; ×1.25 +1.83).

212. **Real carb-free corrections favour today's linear insulin effect (ISF × Loop's curve) over the additive body's
    structure, so ICE is not recomputed with it.** Test before a rebuild (Pete, 2026-11-15). runs/2026-11-15-ice-insmodel
    (insmodel.py; events as runs/2026-11-04-plant-curve-ice/fit.py, rapid-acting only: 278 corrections, 53 donors, all
    starting at 160 or above). Insulin absolute, timing fixed at 360/75, per-event drift removed, one global scale.
    - Every variant fits worse than linear (donor-weighted SSE, donor bootstrap 95%): uptake on observed glucose κ 0.15
      +8.8% [+5.9, +11.9], κ 0.3 +15%, Bergman κ 1 +30%. A separate slower liver-suppression arm, capped at 2× basal or
      not, +6.4% at best (half share, rate 0.03/min) up to +29% (share 0.8, the additive's rate 0.012). The cap does not help.
    - Starting glucose barely moves the response: scale 0.70 / 0.73 / 0.84 at 160–200 / 200–250 / 250+, intervals
      overlapping; per-event slope +0.036 per 50 mg/dL with dose held, the size κ 0.15 predicts, and too small to matter.
      Dose size does not move it (0.80 / 0.82 / 0.79 at 1–2 / 2–4 / 4+ U).
    - What sinks κ: corrections whose glucose stayed high responded less (scale 0.55 when the 6-hour mean is above 200,
      0.93–0.98 below 160). Insulin on observed glucose credits those events with the most effect. An ICE extraction
      would face the same thing.
    - Not tested: insulin's effect near and below 100 (15 events). The night-time slope of background ICE on insulin
      (+0.43, lesson 52) is closed-loop confounded and was not used.
    - So the boost's mismatch (extraction at gain 1, plant at 1.25; lesson 211) stays to be fixed another way.
    - Against the TDD rule ICE uses (isfcheck.py): the rule sits at 1.04× the scheduled ISF (IQR 0.81–1.14), and
      insulin acted at 0.86× it [0.71, 1.02]. Per donor (25 with 4+ corrections) median 0.74, IQR 0.58–0.99, unrelated to
      TDD (r −0.08). So the rule looks 15–25% too strong on these corrections, with a wide personal spread.

213. **The generator's direct insulin input gives back only a small share of a sustained insulin change, so it does not
    explain why the plant needs the ×1.25 boost.** runs/2026-11-15-ice-insmodel (iobprobe.py, pairprobe.py), pssq9 seed 0,
    teacher-forced on 177 logged closed-loop rollouts (40 people), one input moved, all else fixed.
    - Pending insulin (iob_net, ISF_tdd × IOB above the night level): +20 mg/dL where insulin is pending raises
      background ICE +0.55 mg/dL/h, all of it through the defense term; ×1.25 → +0.98, ×0.86 → −0.44, removed → −1.52.
      Over a mean IOB life of 2.0 h that hands back 7–18% of a sustained change's plant effect. Concentrated near lows:
      +2.06 below 90 mg/dL, +0.6 above 140.
    - Glucose input 20 mg/dL lower: background +1.61 mg/dL/h (defense +0.68, the rest the recurrent path). On a more-insulin
      edit (glucose −4 to −6 mg/dL) that is about 10% of the plant effect.
    - Bolus inputs do not move with settings: they carry only the person's own boluses, ratio boluses at a fixed 2 U.
    - Paired before/after arms (same draws) show generated ICE rising 0.97× the extra insulin's plant effect, but that is
      bookkeeping: over a long run glucose returns, so mean ICE equals mean insulin effect in each arm whatever the
      generator does. Of it, meal pulses +0.22, background +0.75. The direct inputs above account for about a quarter;
      the rest runs through glucose history, rescues and the plant's low-band offsets.

214. **ISF ×0.86 in both the ICE extraction and the plant, with no boost, sizes the change in t<70 like the field and
    improves levels, but the TIR and mean gain from more insulin stays at about half the field's.** gamepc
    runs/2026-11-15-ice-isf86: roots ice_v32s86 / ice_e32s86 (persons.isf_tdd ×0.86, ice = v + 0.86·ia, meals relabeled:
    +9% meals, since g-eq sizes grow), full chain retrained to pssq9 on two trainings (arm k86), 337 edits.
    Per training 0 / 1, drift-removed field in brackets:
    | | base, gain 1.25 | base, no gain | k86, no gain |
    |---|---|---|---|
    | ΔTIR, more insulin [+2.36] | +2.12 / +1.92 | +1.44 / +1.34 | +1.18 / +1.35 |
    | ΔTIR, less insulin [−1.67] | −1.43 / −1.84 | −0.96 / −1.40 | −1.12 / −1.62 |
    | Δt<70, more [+0.60] | +1.13 / +0.97 | +0.88 / +0.52 | +0.65 / +0.69 |
    | Δt<70, less [−0.64] | −1.18 / −0.90 | −0.87 / −0.64 | −0.60 / −0.70 |
    | Δmean, more [−6.24] | −6.83 / −6.25 | −5.39 / −5.29 | −4.22 / −4.36 |
    | Δt<54, more [+0.09] | +0.59 / +0.55 | +0.36 / +0.31 | +0.32 / +0.25 |
    | r with field edits, TIR / t<70 / mean | .30 .34 .47 / .28 .30 .46 | .24 .30 .40 / .26 .27 .34 | .23 .29 .40 / .23 .35 .34 |
    | level TIR error, median abs. | 4.6 / 5.5 | 4.5 / 5.4 | 4.2 / 4.3 |
    - Against the gain base: ranking of mean glucose worse on both trainings (diff 90% −0.13..−0.02 / −0.18..−0.05), TIR
      ranking worse but inside noise, t<70 ranking mixed. Against the no-gain base: no ranking change beyond noise.
    - So a weaker ISF fixes the size of the low-side response, which the gain overshoots ~1.7×, but not the high-side
      response to more insulin. The field gets twice the TIR from added insulin that the generator does; the cause is on
      the high side, not in ISF strength. A candidate: behaviour that changes with the edit (lesson 213).
    - Follow-up running: k86 with gain ×1.25 and ×1.16 on top (lane_g.sh).

215. **No sign that people pay more attention after a settings edit. The TIR gap on more-insulin edits is the
    generated person pushing back too hard: its ICE rises 2.3× the field's, all of it in the background level.**
    gamepc runs/2026-11-15-ice-isf86 (attn.py, attn86.py, gendelta.py, genparts.py), 275 edits that moved insulin ±10%
    (247 donors) against 960 pseudo-edits (no edit within 28 d). Windows and the regression-to-the-mean term as
    field_rtm2.py.
    - Any edit, either direction, minus pseudo-edits (90% person bootstrap): carbs entered +0.7 g/day [−3.0, +4.5], carb
      entries −0.02/day, manual bolus U +0.3 [−0.2, +0.8], manual bolus count 0.0, meal-pulse rate and grams, unannounced
      meals, rescues, share announced: all inside noise. Only bolus timing moves, by 1.7 min [0.6, 2.9]. Nothing like
      extra attention.
    - What changes with direction looks like the new settings and the new glucose, not effort. On more-insulin edits:
      carb entries −0.23/day, manual bolus count −0.64/day while manual units rise +0.8, rescues +0.06/day. Less-insulin
      edits show the opposite on each.
    - Insulin and ICE after − before, with ISF ×0.86 units on both sides:
      | | delivered U/day, gen / field | ICE mg/dL/h, gen / field [90%] |
      |---|---|---|
      | more insulin (146) | +2.49 / +2.30 | +3.64 / +1.55 [+0.71, +2.45] |
      | less insulin (129) | −1.73 / −1.23 | −2.65 / −2.19 [−3.35, −0.96] |
      Of the generator's +3.64, background level +2.96, meal pulses +0.69. Bases oc0 pssq9 without and with the gain:
      ICE +3.64 / +3.76, insulin +2.14 / +1.80. The gain only adds insulin strength on top of the same push-back.
    - So the generator delivers the right extra insulin and then cancels too much of it, on the more-insulin side
      only. That is where TIR and mean go missing, and why ×1.25 sizes TIR while overshooting lows. Lesson 213 puts a
      quarter of the background rise on the direct insulin input; the rest is glucose history, rescues and the plant's
      low-band offsets. Next: find which part, per state band.

216. **ISF ×0.86 with a gain on top does not beat the base either; keep the base (lesson 209).** lane_g.sh, k86 pssq9,
    two trainings, 337 edits, against the base (oc pssq9 ×1.25), field drift removed in brackets:
    | | base | k86 ×1.25 | k86 ×1.16 |
    |---|---|---|---|
    | ΔTIR more [+2.36] | +2.12 / +1.92 | +1.81 / +1.68 | +1.54 / +1.32 |
    | Δt<70 more / less [+0.60 / −0.64] | +1.13 −1.18 / +0.97 −0.90 | +0.97 −1.05 / +0.93 −0.93 | +0.90 −0.83 / +1.03 −0.92 |
    | Δmean more [−6.24] | −6.83 / −6.25 | −5.80 / −5.51 | −5.13 / −5.13 |
    - Ranking of mean glucose is worse than the base beyond noise for ×1.25 on both trainings and ×1.16 on one; t<70
      ranking better for ×1.16 on one (+0.02..+0.14). The gain brings back the low-side overshoot in proportion to the
      TIR it buys, as lesson 215 predicts: it scales the insulin that survives the push-back, not the push-back.
    - Lead for the push-back (bandsplit.py, bandsplit_tot.py; field raw, not drift-adjusted): on more-insulin edits the
      ICE rise at the same glucose is close to the field's (+4.6 vs +3.6 mg/dL/h, excess spread over 110–250, not near
      lows), and the generated meal pulses grow +0.69 mg/dL/h while field meal grams do not move (+0.2 g/day). The
      generated person's highs shrink less: time above 180 20.9 → 19.3% against the field's 24.3 → 20.0%.
    - The meal lead is weak (mealdelta.py): the generator draws +0.11 meals/day and +5.3 g/day after more-insulin edits
      (−0.11 / −5.2 after less), a 2% change. The field's more-insulin change, +0.2 g/day [−4.7, +4.9], does not
      exclude it, and its less-insulin change (−5.6 g/day) matches. So the excess push-back is in the background level
      (+2.96 vs about +1.5 in the field), not in meals.

217. **Both the pending-insulin input and the model's feedback on its own background carry the push-back, the
    feedback more. Cutting them puts the mean-glucose change on the field, but the extra effect lands on lows, not
    highs.** k86 pssq9, 146 more-insulin edits, pre window, after − before, trainings 0 / 1 (lane_h.sh, ablsum.py; frozen
    tree ~/frozen/ice-bgview-hold: PLANT_IOBNET_SCALE=0 hides iob_net, PLANT_HOLD_OWNBG=1 holds the bgice and bgice_ema
    inputs at the person's real mean over the 24 h before the run):
    | arm | insulin U/day | ICE | background | Δmean | ΔTIR | Δt<70 | level mean bg |
    |---|---|---|---|---|---|---|---|
    | full | +2.49 / +2.30 | +3.64 / +3.38 | +2.96 / +2.57 | −3.6 / −3.9 | +1.0 / +1.3 | +0.57 / +0.57 | 142 / 144 |
    | insulin input hidden | +1.71 / +1.73 | +2.25 / +2.34 | +1.90 / +1.68 | −5.7 / −5.5 | +1.0 / +0.9 | +1.54 / +1.41 | 133 / 134 |
    | own feedback held | +1.47 / +1.54 | +2.07 / +2.08 | +1.14 / +0.95 | −6.3 / −7.1 | +1.1 / +1.2 | +1.54 / +1.59 | 138 / 139 |
    | both | +1.25 / +1.26 | +1.52 / +1.45 | +0.84 / +0.66 | −6.8 / −7.1 | +0.8 / +0.8 | +2.03 / +1.99 | 133 / 133 |
    | field, drift removed | +2.30 | +1.55 | | −6.2 | +2.4 | +0.60 | |
    - Without the push-back glucose falls as far as the field's, Loop then delivers less extra insulin, and the drop
      shows as lows (2.5–3.4× the field) instead of fewer highs: TIR does not move. Cutting either channel also lowers
      the person's level (−5 to −10 mg/dL), which puts more time near lows; that confounds part of the t<70 rise.
    - So the generated push-back is wrong in where it acts, not only in size. Real people's added insulin comes off
      the highs while lows stay defended; the generator's push-back acts at every glucose. Lesson 213 already showed
      the insulin input's effect concentrated near lows; the self-feedback is not.
    - The own feedback held only at glucose ≥ 140: lesson 218.

218. **Holding the model's feedback on its own background only while glucose is at or above 140 puts all three
    more-insulin changes on the field.** Same set-up as lesson 217, arm holdhi (PLANT_HOLD_OWNBG_ABOVE=140: bgice and
    bgice_ema held at the person's 24 h mean when bg ≥ 140, live below), trainings 0 / 1:
    | arm | insulin U/day | ICE | background | Δmean | ΔTIR | Δt<70 | level mean bg |
    |---|---|---|---|---|---|---|---|
    | full | +2.49 / +2.30 | +3.64 / +3.38 | +2.96 / +2.57 | −3.6 / −3.9 | +1.0 / +1.3 | +0.57 / +0.57 | 142 / 144 |
    | held ≥ 140 | +1.89 / +1.89 | +2.81 / +2.85 | +1.92 / +1.75 | −5.9 / −6.4 | +2.26 / +2.25 | +0.71 / +0.62 | 146 / 149 |
    | field, drift removed | +2.30 | +1.55 | | −6.2 | +2.4 | +0.60 | |
    - TIR, t<70 and mean change all land on the field on both trainings; the ICE rise is still about 1.8× the field's.
    - So the excess push-back is the self-feedback acting on highs. Left live near lows it keeps the defence; held on
      highs, the added insulin comes off the highs as in the field.
    - Cost: the level rises 4–5 mg/dL (the held value is a 24 h mean, lower than the live background on highs, so
      highs run longer). Level fidelity and the less-insulin side are untested here.
    - On all 337 scored edits against the gain base (lane_i.sh, arm pssq9hh140, ps_eval_k), trainings 0 / 1:
      | | field | gain base | held ≥ 140 |
      |---|---|---|---|
      | ΔTIR more | +2.36 | +2.12 / +1.92 | +2.24 / +2.19 |
      | ΔTIR less | −1.67 | −1.43 / −1.84 | −2.13 / −2.46 |
      | Δt<70 more | +0.60 | +1.13 / +0.97 | +0.75 / +0.65 |
      | Δt<70 less | −0.64 | −1.18 / −0.90 | −0.70 / −0.66 |
      | Δt<54 more / less | +0.09 / −0.09 | +0.59 / −0.67, +0.55 / −0.45 | +0.32 / −0.27, +0.19 / −0.27 |
      | Δmean more / less | −6.24 / +4.49 | −6.8 / +5.4, −6.3 / +5.2 | −6.0 / +5.1, −6.6 / +5.6 |
      | ranking TIR / t<70 / mean | | .30 .34 .47 / .28 .30 .46 | .21 .37 .42 / .25 .39 .40 |
      | level TIR error, median abs | | 4.6 / 5.5 | 6.7 / 7.9 |
    - Without the gain it sizes the low-side change like the field on both edit directions (the gain base
      overstates it about 1.7×) and gets the more-insulin TIR right; the less-insulin TIR drop overshoots
      (−2.1/−2.5 vs −1.67). Rankings are within noise of the base (mean ranking lower, CI touching 0).
    - It is not kept: level TIR error rises about 2 points on both trainings, beyond noise. The held value (24 h
      mean) sits below the live background on highs, so highs persist and the level runs high.
    - Held at ≥ 180 instead (arm pssq9hh180): change sizes as good or slightly better (ΔTIR more +2.22 / +2.14,
      less −2.13 / −1.96; Δt<70 more +0.77 / +0.70, less −0.69 / −0.71; Δmean more −5.8 / −6.2, less +4.8 / +4.5).
      The level bias is gone (median −0.5 / −0.9) but the median absolute level TIR error is still 6.1 / 7.1
      against 4.6 / 5.5: the hold adds person-to-person scatter, not a shift. One day's mean is a noisy hold value
      for a 14-day run.
    - Hold value from the 14 days before the run (PLANT_HOLD_DAYS=14, arm pssq9hh180d14): level TIR error
      5.1 / 6.1 against the base's 4.6 / 5.5, most of the scatter gone. Change sizes: ΔTIR more +1.92 / +2.11,
      less −2.21 / −2.46 (field −1.67); Δt<70 more +0.80 / +0.69, less −0.79 / −0.67 (field ±0.60); Δt<54 about
      half the base's error. Rankings within noise of the base (mean 0.44 / 0.44 vs 0.47 / 0.46).
    - Not kept as a plant switch: the less-insulin TIR drop overshoots (error 0.5–0.8 vs the base's 0.2) and level
      fit is still 0.5 worse. The model was trained with its live own-background input, so holding it in rollouts
      alone is out of distribution; the learned form is lesson 219.

219. **Learned hold (running).** Retrain with the bgice and bgice_ema inputs replaced, wherever glucose ≥ 180, by
    the person's trailing 14-day mean background, in training (dataset_v3m/v3m3) and in every rollout and
    calibration step (plant_v3), so the model learns to predict background on highs without its own recent
    background and every closed-loop calibration fits to that. ISF ×0.86, no gain, otherwise the k86 recipe. Frozen
    trees ~/frozen/ice-cobt-hold and ~/frozen/ice-bgview-holdt (mkhold_t.py), env PLANT_HOLD_OWNBG_ABOVE=180
    PLANT_HOLD_DAYS=14, run dir runs/2026-11-17-ice-hold, arm k86h, trainings 0 and 1. Checked: on one person the
    build changes the inputs only on the 14% of steps at ≥ 180, targets unchanged.

220. **Per-person level fidelity on the current base: slope 0.9 on mean glucose, not 0.5.** adaptive's handoff
    (docs/handoffs/2026-11-17-ice-person-level-compression.md) found slope 0.45–0.55 and r 0.50/0.63, but on the
    pre-per-person-fit bed (…LK, no pssq9; own-entry arms, stock and gr at ×1.0, announce 100). Same check
    on the base (pssq9 + own-night IOB + gain ×1.25): own settings, 14-day pre-edit window vs field, 268 edit-pool
    people, trainings 0 / 1 (levelslope_ice.py in the change dir):
    | | r mean | slope mean | bias | SD diff | > 20 off | r TIR | slope TIR |
    |---|---|---|---|---|---|---|---|
    | generator | 0.88 / 0.79 | 0.90 / 0.88 | −5 / −3 | 12 / 16 | 9% / 17% | 0.78 / 0.73 | 0.70 / 0.73 |
    | measured-ICE replay | 0.95 | 1.04 | +4 | 8 | 6% | 0.93 | 0.99 |
    | hold ≥ 180, 14 d (lesson 218) | 0.78 | 0.79 | −4 | 16 | 16% | 0.64 | 0.58 |
    - The plant does not compress; what is left enters in generation, mostly people in the 170–190 band (generated
      median 161 against replay 179). The plant-only hold compresses the top more (> 190 band 174 vs 198), one more
      reason it was not kept; the learned hold (219) must be checked on this table too.

221. **The Nightscout user's bed rebuilt on the current base reads her level on the unseen weeks; lows read high, as on
    the pool.** adaptive's ask (Pete-approved, 2026-11-18). Fresh Nightscout export through 11-17 (root ice_ns3n, pool
    labeler 21b2c3c; on the overlap with the October root glucose identical, ICE r 0.99999). Enrolled onto the ifit2
    checkpoints (fit_person → level band + pulse size → the ifit2 two-step spread fit on the 28 days before the held-out
    28), run dir gamepc runs/2026-11-18-ns3-ifit (ns3b.sh, fit_ns3.py, ns3_run.py with NS3_CUR), bed on the Mac at
    ~/frozen/gen-v32-ifit2-ns3. Held-out 28 days, stock class-1 Loop, gain 1.25, 10 seeds, trainings 0 / 1:
    | | TIR / mean, all time | TIR / mean, clean | t<70 clean | insulin U/d |
    |---|---|---|---|---|
    | field | 65.7 / 156.8 | 73.1 / 146.5 | 0.89 | 37.3 |
    | generated | 65.7 / 161.3, 66.9 / 152.4 | 66.3 / 161.0, 67.4 / 153.5 | 1.95 / 4.29 | 37.7 / 36.9 |
    | measured-ICE replay | 63.8 / 158.6 | 71.2 / 148.6 | 1.31 | 37.1 |
    - One person's two-step fit is noisy on 4 seeds: training 0's second step overshot inside the fit window (mean 169
      against 155) yet lands close on the unseen window. Read her results averaged over both trainings.
    - Not run: her current setup (class 2 + gr + slow RC): no gamepc engine has --candidate-slow-rc-schedule-feed.

222. **Training with the own-background inputs held at the 14-day mean above 180 (lesson 219) over-responds: not kept.**
    k86h (ice-cobt-hold / ice-bgview-holdt, PLANT_HOLD_OWNBG_ABOVE=180 PLANT_HOLD_DAYS=14 in training and plant),
    337 edits against the gain base, trainings 0 / 1 (run dir gamepc runs/2026-11-17-ice-hold):
    | mean change, drift-removed | field | base | learned hold |
    |---|---|---|---|
    | TIR, more insulin | +2.36 | +2.12 / +1.92 | +4.03 / +4.73 |
    | TIR, less insulin | −1.67 | −1.43 / −1.84 | −2.75 / −3.32 |
    | t<70, more | +0.60 | +1.13 / +0.97 | +0.91 / +0.98 |
    | t<70, less | −0.64 | −1.18 / −0.90 | −0.87 / −0.82 |
    | mean BG, more | −6.2 | −6.8 / −6.3 | −18.4 / −28.9 |
    | mean BG, less | +4.5 | +5.4 / +5.2 | +8.0 / +11.8 |
    - The base already gets the glucose-level change right; the learned hold triples it (more TIR and mean change than
      the field on both trainings) while the low-side gain is small (t<70 change 1.7× → 1.5× field). Mean-change
      ranking r drops (diff 90% CI −0.37..−0.11 / −0.42..−0.22); TIR / t70 ranking unchanged. Level TIR error
      5.2 / 5.5 against 4.6 / 5.5: no gain.
    - Taking the own-background feedback out above 180 removes the push-back the field shows, not only the level pull.
      The hold line (218–222) is closed; the low-side overstatement is not in this feedback.

223. **The generated person's extra lows are lows that last twice as long, not more of them; the insulin boost acting at
    low glucose is the visible cause. Each extra low then costs twice the time, which is why the change in t<70 reads
    about 1.7× the field.** gamepc runs/2026-11-19-ice-lowedit (lowedit.py, lowrec.py), scored edits, base oc pssq9 gain
    1.25, trainings 0 / 1. Field: pre d−13..d vs post d+1..d+14, clean only, minus the pseudo-edit drift fit as attn.py.
    | pre window, more-insulin edits | field | generated |
    |---|---|---|
    | approaches below 90 per day | 3.1 | 3.1 / 3.2 |
    | share of approaches that go below 70 | 0.34 | 0.44 / 0.43 |
    | lows per day | 1.37 | 1.78 / 1.73 |
    | mean low duration, min | 21 | 50 / 44 |
    | share of lows ≥ 60 min | 6% | 26% / 23% |
    | IOB at entry, U | 2.8 | 3.6 / 3.6 |
    | t<70 % | 2.6 | 5.9 / 5.3 |
    - Change after − before: lows per day more +0.18 field [90% +0.08, +0.28] / +0.27, +0.21 generated; less −0.43
      [−0.55, −0.30] / −0.27, −0.24. The generator gets the count change about right or small; at twice the duration the
      same count change gives 2× the time below 70 (more +0.39 field / +1.07, +0.85; less −1.00 / −1.28, −1.05).
      Approaches below 90 change +0.59 field / +0.36 generated on more-insulin edits.
    - Field lows stay short when the cleaning flags are ignored (mean 29 min, 11% ≥ 60 min), so it is not the flags.
    - In the first hour after entry the generated ICE (the person's rescue and counter-response) is the field's size
      (median 88 / 93 against 87–93 mg/dL/h), but glucose climbs 24 mg/dL against 37–39: implied insulin effect 64–68
      against 48–56 mg/dL/h, the ×1.25 boost's size. The response is right; the insulin it answers is too strong.
    - Arm running: the boost ramped from 1 at glucose ≤ LO to 1.25 at ≥ HI (PATIENT_INSULIN_GAIN_BG_LO/HI, frozen tree
      ~/frozen/ice-bgview-glo), 70–120 and 90–160, trainings 0 / 1, lane_glo.sh.

224. **On the window the per-person fit was made on, the generator has the field's bad days; frontier's missing third is
    on unseen weeks.** frontier handoff 2026-11-19 (generator TIR < 50 on 7.5% of days against 11.7%, held-out 28 days,
    gen.py donors). Same count on the edit pool's pre windows, own settings, base oc pssq9 gain 1.25, 208 people
    (baddays.py, runs/2026-11-19-ice-lowedit):
    | | days TIR < 50 | SD of daily mean ICE, median | SD of daily TIR | mean TIR |
    |---|---|---|---|---|
    | field | 10.9% | 12.1 | 11.2 | 75.2 |
    | generated 0 / 1 | 9.0% / 11.2% | 14.5 / 14.6 | 11.2 / 11.6 | 74.5 / 73.7 |
    - Bad days come from the same thing on both sides: daily mean ICE +9.0 (field) / +8.2 (generated) mg/dL/h above the
      person's mean day, insulin barely up (+0.25 / +0.17 U/h). Not missed boluses or less insulin.
    - Per person, the day-to-day ICE spread is ranked poorly: r 0.16 / 0.17 with the field, though its size is right.
    - The pssq9 spread is fitted to each person's lows and highs on this window, so the match here is partly by
      construction. The gap frontier sees is generalization of the per-person day-to-day spread to other weeks: the fit
      sets the size for the window it sees and the model does not carry who is variable.

225. **The boost faded out below 160 to none at 90 mg/dL brings the predicted change in t<70 toward the field on all five
    trainings, without a cost elsewhere: kept, new base.** PATIENT_INSULIN_GAIN_BG_LO=90 PATIENT_INSULIN_GAIN_BG_HI=160 on
    top of the base (oc pssq9, gain 1.25, own-night IOB), 337 edits, lane_glo.sh, runs/2026-11-19-ice-lowedit. Trainings 0–4:
    | mean change, drift-removed | field | base | ramp 90–160 |
    |---|---|---|---|
    | t<70, more insulin | +0.60 | +1.13 +0.97 +1.04 +1.07 +1.11 | +0.99 +0.67 +0.86 +0.76 +0.87 |
    | t<70, less insulin | −0.64 | −1.18 −0.90 −1.03 −0.97 −1.07 | −0.96 −0.67 −0.85 −0.90 −0.84 |
    | t<54, more insulin | +0.09 | +0.59 +0.55 +0.55 +0.58 +0.54 | +0.40 +0.32 +0.42 +0.36 +0.36 |
    | TIR, more insulin | +2.36 | +2.12 +1.92 +1.79 +1.25 +2.05 | +2.13 +2.04 +1.69 +1.55 +2.24 |
    | mean BG, more insulin | −6.24 | −6.83 −6.25 −5.80 −5.39 −8.19 | −6.26 −5.82 −5.22 −4.99 −7.72 |
    - The low-side change falls from 1.7× to 1.4× the field (mean of five, more insulin; 1.6× → 1.3× on less). TIR
      and mean-glucose change sizes hold. Ranking against the field: no difference beyond noise on TIR, t<70 or mean on any
      training (one borderline, mean on more-insulin edits, training 1: −0.07..−0.00). Level TIR error unchanged (median
      |.| 4.6–5.4 against 4.6–5.5).
    - Ramp 70–120 (trainings 0 / 1) moved t<70 on one training only (+1.11 / +0.64); not taken.
    - Absolute lows improve only part way: mean low 49 / 46 → 44 / 41 min (field 21–29), ≥ 60 min 26 / 25% → 21 / 20%
      (field 6–11%). With less insulin to answer, the generated counter-response in the first hour drops (ICE 88 / 93 → 76 /
      79 mg/dL/h) and the climb out is no faster (bg +25 in an hour, field 37–39). The rest of the duration gap sits in the
      learned response, not in the plant.
    - Plant: PATIENT_INSULIN_GAIN_BG_LO / _HI in plant_v3 (ice branch). Frozen trees: gamepc ~/frozen/ice-bgview-glo; Mac
      runs/2026-10-30-gr2-gen/plant_pss_glo (plant_pss plus this switch only).

226. **What the boost stands in for: generated high time is the wrong shape. Real highs are mostly short excursions that
    added insulin prevents; generated highs are fewer, long elevations that added insulin only trims.** Pete asked whether
    the boost and its fade can be fixed at the source (2026-11-20). runs/2026-11-19-ice-lowedit (bandpb.py, highpb.py,
    highshape.py), edit pool, pre windows; generator trainings 0 / 1.
    - A per-glucose-band "push-back share" (ΔICE / Δinsulin effect at the same glucose, bandpb.py) is ~1 everywhere, field
      and generator alike: averaged over time in a band, ICE minus insulin effect is the band's mean glucose velocity, so it
      cannot show push-back. Not a usable measure.
    - Highs (above 180, ≥ 15 min), own settings, pre window:
      | | episodes / day | min above 180 / day | median duration | median peak | < 60 min / day | ≥ 3 h / day | share of high time in ≥ 3 h |
      |---|---|---|---|---|---|---|---|
      | field | 4.1 | 279 | 45 | 228 | 2.5 | 0.28 | 27% |
      | gain 1 | 2.2 / 2.2 | 275 / 294 | 75 / 70 | 218 / 217 | 0.9 / 1.0 | 0.47 / 0.48 | 59% / 61% |
      | new base | 2.2 / 2.3 | 266 / 283 | 70 / 70 | 217 / 216 | 0.9 / 1.0 | 0.44 / 0.46 | 56% / 58% |
      Same total high time, half the episodes, twice the share in long elevations. The rise into an episode is the same
      (+45–48 mg/dL in the hour before).
    - After more-insulin edits (field drift removed, ≥ 30 min episodes, highpb.py): the field loses highs (−0.38 / day of
      2.8, peak −3.5) with duration and fall rate unchanged (−2.4 min, +0.4 mg/dL/h); during the fall ICE rises as much as
      the extra insulin (+5.2 vs +5.1). The generator keeps its highs (−0.01 to −0.09 / day) and shortens them (−14 to −16
      min) with a faster fall (+2 to +3). Time 180–250 −1.9 field vs −1.0 / −1.2 gain 1; > 250 −1.7 vs −1.0 / −0.8.
    - So real added insulin works by preventing excursions, Loop catching the rise; it does not speed the fall of one
      already underway. The generator's high time sits in long elevations that prevention cannot reach, so its TIR gain
      from added insulin is short and the boost makes it up by making insulin stronger everywhere. The fix belongs in the
      generated ICE's hour-scale shape (too much persistent elevation, too few short excursions), not in insulin's
      strength. Field short episodes include CGM jitter across 180; the long-episode share does not depend on it.

227. **The generated ICE is as variable as the field's hour to hour but twice as persistent; the background draw carries
    most of it.** persist.py, persist2.py (runs/2026-11-19-ice-lowedit), pre windows, own settings, hourly mean ICE minus
    the person's hour-of-day mean:
    | | SD of hourly ICE | autocorrelation 1 h | 2 h | 3 h | 6 h |
    |---|---|---|---|---|---|
    | field | 43.7 | 0.14 | 0.09 | 0.03 | 0.03 |
    | gain 1, trainings 0 / 1 | 43.9 / 43.4 | 0.33 / 0.35 | 0.18 / 0.19 | 0.08 / 0.08 | 0.00 / 0.02 |
    | new base | 44.7 / 43.9 | 0.34 / 0.36 | 0.21 / 0.20 | 0.09 / 0.09 | 0.01 / 0.02 |
    - Generated parts (gain 1, training 0): background draw 1-h autocorrelation 0.39, meal pulses 0.30. Meal durations
      match the field's labeled meals (median 1.84 against 1.75 h, p75 2.64 against 2.67), so meal shape is not the cause.
      During generated long highs (≥ 3 h) the background supplies 41 of 96 mg/dL/h against 30 of 98 in 1–3 h highs.
    - Reading (not yet tested): the network is trained one step ahead on real past ICE and runs free on its own draws, which
      it is fed back (bgice, bgice_ema). The same self-feedback carried most of the push-back (lesson 217). A background
      that holds its level for hours makes long elevations (lesson 226) that added insulin cannot prevent, which is what
      the boost compensates for. Next: field background persistence with labeled meal pulses taken out, then the
      teacher-forced vs free-running persistence of the same network to see whether free running adds it.

228. **Insulin's strength differs between people but no state we can see predicts it moment to moment; single corrections
    measure it too noisily to find within-person variation. Correction to lesson 212.** Pete asked whether training can
    pick up a changing ISF (2026-11-20). ivar.py, ivar2.py (runs/2026-11-19-ice-lowedit): carb-free corrections as lesson
    212 from both pools (ice_v32, ice_e32; rapid-acting adult only), 328 events, 90 donors; per-event scale against the
    TDD rule × Loop's curve, weighted by the model's size.
    - Pooled scale 0.85 (lesson 212: 0.86). Per donor (≥ 4 events, n 26) median 0.80, IQR 0.62–1.00; between-donor SD
      0.38; 39% of the weighted variance is between donors.
    - Within a donor (donor intercepts, 90% donor bootstrap): 6-h mean glucose before, +50 mg/dL −0.01 [−0.09, +0.14];
      night (0–6 h) −0.18 [−0.41, +0.14]; morning −0.11 [−0.32, +0.32]; a low in the 10 h before +0.15 [−0.02, +0.32];
      starting glucose −0.01; dose (×2) −0.04; site age ≥ 2 days +0.18 (e pool, 77 events, no interval). None beyond noise.
    - Per-event measurement SE (residual, effective n = bins / 6) is ~1.2, against an observed within-donor SD of 0.84:
      single corrections cannot resolve within-person variation, whatever its size.
    - Correction: lesson 212's "scale 0.55 when the 6-hour mean is above 200" split on glucose in the 6 h AFTER the bolus,
      which is partly the outcome (a weak response leaves glucose high). Split on the 6 h before, the pooled scale rises
      with glucose (0.71 below 170 → 0.95 above 200), and within donors it does not move. There is no evidence here that
      insulin works more weakly during sustained highs.
    - So a learned, state-dependent insulin factor would have nothing in these data to pin it, and in closed-loop data it
      would absorb the controller confound. What is measurable is a per-person level (0.6–1.0 of the rule), which the
      plant does not use (everyone gets the rule × gain; the person's own level sits inside their ICE).

229. **Lesson 227's persistence is the long-known free-running drift of the background path (lessons 42–48, 107, 127–135);
    what is new is its link to the boost (226).** Already established: the excess hour-scale persistence is made by the
    background path feeding its own draws back through the previous-value input (129, 132b); three free-running
    trainings scored on the real next value (43, 47, 107) each lost the 5-minute structure ("taught to trust its own
    history less"); damping the slow drift in the plant cost TIR change prediction (135), and the closed-loop excess is
    not mostly the background drift. So the teacher-forced vs free-running test planned in 227 is not needed. Untried: a
    free-running objective that scores the free run's hour-scale statistics (variance-time at 1–3 h, high-episode
    shape) against the real windows, beside the unchanged teacher-forced likelihood, so the 5-minute fit is kept while the
    drift is penalised.

230. **The gain ramp (225) lengthens lows when people make no carb entries; candidate fix: ramp only insulin above the
    typical rate.** frontier job 421 (runs/2026-11-18-real-vs-sim, per_person{,_noentry}{,_glo}.csv), 166 gen.py donors,
    both trainings, stock Loop, ramp against no ramp: with entries t<70 −0.24, t<54 −0.39, TIR unchanged; with no entries
    t<70 +0.75 (median +0.34, IQR +0.10 to +0.81), TIR −0.8, mean −2.3. The gain scales act − act_typ both ways, so at ×1.25
    a suspension raised glucose faster; the ramp takes that away at low glucose, and with no entries lows come mostly from
    automatic dosing and end in suspension. The 337-edit test runs people with their entries, so it could not see this.
    PATIENT_INSULIN_GAIN_BG_POS=1 (plant_v3, default off; gamepc ~/frozen/ice-bgview-glo and Mac plant_pss_glo patched in
    place, behaviour unchanged without it) ramps only act > act_typ. Running: change test on trainings 0 / 1
    (lane_glo.sh POS=1); frontier asked to rerun 421 with it.

231. **The statistic-matching free-run objective (229) removes the hour-scale drift without losing 5-minute structure,
    at a cost in held-out one-step fit.** Fine-tunes of v32oc0 / v32oc1 (500 iterations, lr 3e-4, free-run every batch;
    runs/2026-11-19-ice-lowedit, train_v3_ft.py, frozen ice-cobt-vt FR_MODE=stats) scored open-loop on 24 hosts × 3 seeds
    (ol_eval.sh), medians of the three seeds, field in brackets:

    | | variance-time 12 steps (2.13) | 36 steps (3.60) | lag-6 autocorr (0.09) | SD (78.6) | lag-1 (0.44) | held-out NLL |
    |---|---|---|---|---|---|---|
    | base v32oc0 / oc1 | 3.10 / 2.98 | 5.65 / 5.35 | 0.18 / 0.15 | 78.9 / 76.2 | 0.39 / 0.39 | 0.602 / 0.610 |
    | fine-tune, no stats term | 3.25 | 5.86 | 0.18 | 78.5 | 0.41 | 0.600 |
    | weight 3 | 2.45 / 2.28 | 4.11 / 3.04 | 0.11 / 0.09 | 75.5 / 73.4 | 0.34 / 0.39 | 0.630 / 0.657 |
    | weight 10 | 2.24 / 2.08 | 3.70 / 2.60 | 0.09 / 0.08 | 79.0 / 76.5 | 0.34 / 0.38 | 0.685 / 0.705 |

    Fine-tuning alone changes nothing, so the stats term does the work. Weight 3 lands on the field at both hour scales; 10
    overshoots on training 1. Unlike the earlier free-running trainings (43, 47, 107) the 5-minute SD and lag-1 hold. Cost:
    held-out teacher-forced NLL +0.03 / +0.05 at weight 3 (between-training spread 0.008). Not yet known whether the
    outcome predictions improve; that is the stage 2 test (full chain, change test without boost / fade).

232. **The positive-side-only ramp (230) is the base: it removes the extra lows without entries and costs nothing on
    change prediction.** PATIENT_INSULIN_GAIN_BG_POS=1 with gain 1.25, ramp 90–160: a cut or suspension keeps the full gain
    at every glucose, only extra insulin is faded. 337-edit change test on all five trainings (runs/2026-11-19-ice-lowedit
    eval_pos_vs_glo_s*.txt; trainings 2–4 run on workmac, scored on gamepc), per-edit correlation with the field, fade base
    → fix:

    | training | TIR | t<70 | mean | Δt<70 when insulin is added (field +0.60) | own-settings TIR minus field, median / median abs |
    |---|---|---|---|---|---|
    | 0 | 0.31 → 0.32 | 0.32 → 0.31 | 0.47 → 0.47 | 0.99 → 0.98 | −0.4 / 4.6 → +0.3 / 4.6 |
    | 1 | 0.30 → 0.31 | 0.32 → 0.36 | 0.44 → 0.47 | 0.67 → 0.68 | −0.7 / 5.4 → 0.0 / 5.3 |
    | 2 | 0.26 → 0.27 | 0.31 → 0.28 | 0.44 → 0.47 | 0.86 → 0.86 | +0.6 / 4.9 → +1.1 / 4.4 |
    | 3 | 0.25 → 0.26 | 0.36 → 0.40 | 0.42 → 0.42 | 0.76 → 0.80 | −0.1 / 5.4 → +0.4 / 4.8 |
    | 4 | 0.27 → 0.29 | 0.37 → 0.39 | 0.26 → 0.27 | 0.87 → 0.85 | −0.2 / 4.9 → +0.3 / 4.6 |

    Every difference sits inside its 90% interval; none is a regression. The fade's gain on the size of the low-side change
    (1.7× → 1.4× field, 225) is kept. Frontier job 427: t<70 with entries 2.49 → 2.05 (field 1.79), no entries 1.92 → 1.11
    (old no-ramp body 1.17). Adaptive job 426 (ns3): Loop Adaptive vs gr2 unchanged. Ported to plant_v3 (default off).
    Method note: workmac's scipy 1.13 raises on the three edits with no clean field window, where gamepc's 1.15 prints nan;
    the per-person scorer (ps_eval_k, 337 edits) drops them on both.

233. **The statistic-matching model (231), run through the full base flow with no boost or fade, ranks edits a little
    better on TIR but worse on lows and mean glucose, and predicts changes far too large; not kept.** Stage 2: weight-3
    fine-tunes v32vt0–4 → i-pool chain → e enrol → level band → per-person spread (pssq9), 337-edit change test, no
    insulin gain (runs/2026-11-19-ice-lowedit eval_vt_vs_*_s*.txt; edit tests on workmac). Per-edit correlation with the
    field, base (POS, 232) → stage 2:

    | training | TIR | t<70 | mean | ΔTIR when insulin is added (field +2.36) | Δt<70 (+0.60) | Δmean (−6.2) | own-settings TIR, median abs error |
    |---|---|---|---|---|---|---|---|
    | 0 | 0.32 → 0.31 | 0.31 → 0.31 | 0.47 → 0.27 | +2.19 → +3.61 | 0.98 → 1.42 | −6.6 → −14.6 | 4.6 → 5.6 |
    | 1 | 0.31 → 0.35 | 0.36 → 0.31 | 0.47 → 0.44 | +2.17 → +3.32 | 0.68 → 1.17 | −6.1 → −9.1 | 5.3 → 4.6 |
    | 2 | 0.27 → 0.32 | 0.28 → 0.26 | 0.47 → 0.41 | +1.91 → +3.43 | 0.86 → 1.53 | −5.6 → −10.1 | 4.4 → 5.6 |
    | 3 | 0.26 → 0.32 | 0.40 → 0.29 | 0.42 → 0.46 | +1.69 → +2.06 | 0.80 → 1.36 | −5.5 → −7.0 | 4.8 → 5.3 |
    | 4 | 0.29 → 0.32 | 0.39 → 0.30 | 0.27 → 0.17 | +2.23 → +3.13 | 0.85 → 1.41 | −7.6 → −13.2 | 4.6 → 5.1 |

    Against the same flow without the new objective (pssq9, no gain) the TIR correlation gain is clear (0.19–0.26 → 0.31–0.35,
    90% interval above zero on 3 of 5). So the free-run objective does what the boost was added for: the model now answers
    an insulin change by itself, with no gain on the plant. It overshoots: the TIR change runs 1.4× the field, the t<70 change
    2.3× (base 1.4×), the mean change 1.7×. The t<70 ranking is worse on 4 of 5 (interval below zero on training 4), and the
    own-settings level is worse on 4 of 5. Next: the same models with a weaker plain gain (0.8 workmac, 0.67 gamepc;
    vtg_mac.sh, lane_vtg.sh).

234. **A weaker plain insulin gain does not fix the stage-2 overshoot (233): it shrinks the TIR change but leaves the low
    and mean-glucose changes too large, and drops the own-settings level.** Same v32vt0–4 pssq9 models, PATIENT_INSULIN_GAIN
    0.8 (vtg_mac.sh on workmac; evals runs/2026-11-19-ice-lowedit eval_vtpssq9ig0.8_vs_{pos,vt}_s*.txt), gain 1 → 0.8:

    | training | TIR corr | t<70 corr | mean corr | ΔTIR, more insulin (field +2.36) | Δt<70 (+0.60) | Δmean (−6.2) | own-settings TIR minus field, median |
    |---|---|---|---|---|---|---|---|
    | 0 | 0.31 → 0.32 | 0.31 → 0.22 | 0.27 → 0.24 | +3.61 → +2.93 | 1.42 → 1.37 | −14.6 → −14.6 | −2.4 → −5.8 |
    | 1 | 0.35 → 0.29 | 0.31 → 0.33 | 0.44 → 0.42 | +3.32 → +2.90 | 1.17 → 1.02 | −9.1 → −8.0 | +0.3 → −1.3 |
    | 2 | 0.32 → 0.32 | 0.26 → 0.30 | 0.41 → 0.37 | +3.43 → +2.44 | 1.53 → 1.49 | −10.1 → −9.0 | −0.1 → −2.4 |
    | 3 | 0.32 → 0.29 | 0.29 → 0.32 | 0.46 → 0.43 | +2.06 → +1.20 | 1.36 → 1.34 | −7.0 → −5.4 | +0.6 → −1.5 |
    | 4 | 0.32 → 0.21 | 0.30 → 0.32 | 0.17 → 0.12 | +3.13 → +1.60 | 1.41 → 1.37 | −13.2 → −12.1 | +0.4 → −2.4 |

    The t<70 change barely moves, so the oversized low response is the network's own, learned through the free-run
    objective, not the plant's. Gain 0.67 (gamepc) was stopped at a third of the way. Next: a lighter statistic-matching
    weight. Fine-tunes at weight 1 cost about half the held-out fit of weight 3 (median-donor NLL 0.614 / 0.625 / 0.620 on
    trainings 0–2, against 0.630 / 0.657 / 0.651 at weight 3 and 0.602 / 0.610 for the base).

235. **A lighter statistic-matching weight does not fix the stage-2 overshoot (233, 234): at weight 1 and 0.5 the low and
    mean-glucose changes stay about twice the field's, nearly as large as at weight 3; the stage-2 fine-tune is not kept.**
    Same stage-2 flow (233) on fine-tunes at free-run weight 1 (v32vl0–4) and 0.5 (v32vh0–4); evals
    runs/2026-11-19-ice-lowedit eval_{vl,vh}_vs_pssq9ig1.25gl90_160p_s*.txt (edit tests on workmac and gamepc). Medians over
    trainings 0–4 (range in brackets), base = POS (232):

    | | held-out NLL | TIR corr | t<70 corr | mean corr | ΔTIR, more insulin (field +2.36) | Δt<70 (+0.60) | Δmean (−6.2) | own-settings TIR, median abs error |
    |---|---|---|---|---|---|---|---|---|
    | base | 0.602–0.610 | 0.29 | 0.36 | 0.47 | +2.17 | 0.85 [0.68–0.98] | −6.1 | 4.6 |
    | weight 3 | 0.630–0.657 | 0.32 | 0.30 | 0.41 | +3.32 | 1.41 [1.17–1.53] | −10.1 | 5.3 |
    | weight 1 | 0.614–0.625 | 0.32 | 0.35 | 0.31 | +3.55 | 1.22 [1.02–1.48] | −11.6 [−10.0 to −26.4] | 5.7 |
    | weight 0.5 | 0.608–0.621 | 0.31 | 0.34 | 0.31 | +3.03 | 1.20 [0.95–1.27] | −9.7 | 5.4 |

    Cutting the weight six-fold buys back most of the held-out fit but only a sixth of the t<70 overshoot, and the mean
    correlation drops at both lighter weights. Without the plant gain the fine-tunes still overshoot (mean change −9 to −16
    against −4 to −8 for the base flow at gain 1), so the overly strong insulin response is learned by the network
    through the free-run objective at any weight: the objective matches statistics under the donor's own settings and
    nothing in it pins how glucose answers a change in insulin. Weight-1 training 0 also runs 7 TIR points low on own
    settings. Next: measure the learned insulin response directly before another fix (a fixed insulin step on training-window
    days, base against fine-tune), then decide whether the free-run objective needs a change-response term from
    training-window natural experiments (never the 337 held-out edits).

236. **A second low-response kernel, chosen by how hard insulin is acting when glucose crosses below 70, shortens generated
    lows and brings the change in t<70 after settings edits closer to the field on all five trainings; kept in the base.**
    Train-window rollouts of the base (28 days before the hold-out, 3 seeds, runs/2026-10-09-ice-gen-v1
    rollouts_v32oc{S}…pssq9ig1.25gl90_160p_cfg_v32st_noslow_train) against the field over the same days. Grouped by insulin on
    board at the crossing, the generated rescue in the first hour is already within a few mg/dL/h of the field's, so an
    IOB-keyed kernel adds little (areas 3–25 mg/dL). Grouped by insulin action at the crossing (ISF × activity), the gap
    shows: low and moderate action (< 60 mg/dL/h) occur about as often as in the field, strong action (> 100) about 1.8×
    as often per run; in the strongest group the generated person dips to 58 (field 64) and is at 90 an hour later (field
    118), and in every group the generated rescue sags at 75–90 min (5–25 mg/dL/h against 40–60). The kernel
    (calibrate_low_kernel_iob.py BY=effect, edges 30/60/100 mg/dL/h; per group the median over donors of field minus
    generated ICE after the crossing, nothing added in the first 15 min, cut once it returns near zero past 60 min) adds
    12–37 mg/dL per low, mostly in the first 90 min. Change test: all 337 edits, evals
    runs/2026-11-19-ice-lowedit eval_lki_vs_base_s*.txt; low diagnostic lowpp.py on the edits' pre windows.

    | training | Δt<70, more insulin (field +0.60) | Δt<54 | t<70 level (field 2.16) | lows ≥ 60 min (field 9%) | t<70 corr | TIR corr |
    |---|---|---|---|---|---|---|
    | 0 | 0.98 → 0.83 | 0.43 → 0.35 | – → 2.79 | – → 16% | 0.31 → 0.32 | 0.32 → 0.34 |
    | 1 | 0.68 → 0.65 | 0.26 → 0.29 | – → 2.73 | – → 17% | 0.36 → 0.34 | 0.31 → 0.30 |
    | 2 | 0.86 → 0.80 | 0.41 → 0.36 | 3.04 → 2.63 | 19% → 15% | 0.28 → 0.32 | 0.27 → 0.29 |
    | 3 | 0.80 → 0.68 | 0.44 → 0.30 | 3.49 → 2.84 | 25% → 18% | 0.40 → 0.36 | 0.26 → 0.26 |
    | 4 | 0.85 → 0.79 | 0.36 → 0.32 | 2.98 → 2.56 | 20% → 16% | 0.39 → 0.33 | 0.29 → 0.30 |

    Glucose 30 min after the entry rises +10 to +12 (base +7 to +8, field +17). Mean-glucose change and correlations
    and own-settings TIR error are unchanged within noise (own-settings TIR median bias +0.3 → +0.9). Rebound peak rises
    ~3 mg/dL (153–157 against field 142). Not fixed: generated people still enter about 1.8× as many lows with strong
    insulin acting, and approach 90 less often (3.4–3.8 a day against 5.05); the extra strong-action lows point at how much
    insulin reaches the person above 160 (the gain), which is part of A (high shape). Base arm suffix now
    pssq9lkiig1.25gl90_160p (checkpoints icegen_v32oc{S}TcB2FGUCGLBGGSKaLKELpssq9lki.pt, frozen tree ice-bgview-lki).

237. **Generated highs come at the field's rate and shape once both sides use the same clean mask; what is missing is
    spike mass and the background rise into highs, not episodes.** Diagnostics that mask each side with its own clean
    column are unfair: the field is unclean 17% of the time (23% inside highs: disruptions, site changes) and generated
    runs carry almost no flags, so masking chops field highs and lows into short fragments. Among 60 sampled edit windows,
    field highs above 180 for 15 min or more read 4.5 a day masked by the field's own flags, 3.5 a day unmasked, and 1.5 a day
    when the hour before must be clean; generated 2.4–2.5 under all three. The A0 shape gap (field 4.1 highs a day,
    median 45 min, against generated 2.3, 65 min) was mostly this. Under the field mask on both sides
    (runs/2026-11-19-ice-lowedit highdecomp.py, lowpp.py; trainings 3–4, base with the 236 low kernel, own settings, pre
    windows), fully clean highs: 1.02 a day field against 1.00–1.04 generated, in every duration class (< 60 min 0.59 / 0.57–0.60,
    1–3 h 0.35 / 0.35–0.36, ≥ 3 h 0.08 / 0.08), median 45 against 50 min, peak 204 both. The glucose gap is real: TIR 75.0
    against 76.9–77.2, t>180 22.1 against 18.5–19.1, t>250 6.0 against 4.3–4.5, mean 145 against 140–141 (per person r 0.80 /
    0.74 / 0.84). Split of ICE (30-min smoothed; background = 4-h rolling 25th percentile, spikes = the rest; on generated runs
    the spike part tracks the drawn meal pulses at r 0.72 and reads 8% over their area): spikes 7.0–7.2 a day against 8.5, a
    little smaller (area 70–72 against 77 mg/dL), so about 20% less spike glucose a day; background level and the share of
    hours with a raised background match (0.18 both). Inside highs (60 min before to the end) the background rise above the
    person's level is about half the field's (short 2–3 against 10 mg/dL, 1–3 h 18–23 against 36, ≥ 3 h 91–97 against 138),
    spikes 5–10% smaller, and insulin acting against them 10–15% less. Lows under the field mask: approaches below 90 match
    (4.8–4.9 a day against 5.05, not 3.4–3.8 as 236 read with own masks); the 236 kernel still shortens lows (≥ 60 min
    23% / 19% → 17% / 15%, field 9%; rise 30 min after entry +8 / +9 → +11 / +13, field +17; t<70 3.33 → 2.62 on training 3,
    field 2.16), rebound 142–145 → 146–148 (field 142). Next for A: the spike rate (and the small background rise before
    highs), calibrated per person on training-window days, tested with and without the gain.

238. **A per-person meal-rate shift brings generated glucose levels about halfway to the field and leaves lows as they
    were, but ranks TIR changes a little worse on all five trainings (beyond noise on two); not kept on the strict rule,
    put to Pete as a realism trade. Without the insulin gain it ranks clearly worse, so the gain keeps its place.**
    Each person's meal-start logit is shifted so that their generated meal rate on training-window days matches the rate
    the labeler finds in their field data (calibrate_meal_rate_labeled.py, runs/2026-11-19-ice-lowedit; checkpoints
    icegen_v32oc{S}…pssq9lkim.pt = the 236 base plus calib_person["meal"]). Change test on all 337 edits against the 236
    base (eval_pssq9lkim{ig1.25gl90_160p,}_vs_lki_s*.txt):

    | training | TIR change corr, base → with gain → no gain | mean change corr | TIR change, more insulin (field +2.36) | own-settings TIR, median minus field |
    |---|---|---|---|---|
    | 0 | 0.34 → 0.32 → 0.25 | 0.46 → 0.48 → 0.40 | 2.39 → 2.44 → 1.89 | +1.0 → −0.5 → −1.9 |
    | 1 | 0.30 → 0.27 → 0.26 | 0.46 → 0.45 → 0.29 | 2.33 → 2.04 → 1.75 | 0.0 → −0.4 → −1.7 |
    | 2 | 0.29 → 0.23 → 0.15 | 0.45 → 0.42 → 0.36 | 1.99 → 1.81 → 1.29 | +1.1 → +0.3 → −0.1 |
    | 3 | 0.26 → 0.25 → 0.21 | 0.39 → 0.38 → 0.34 | 1.77 → 1.76 → 1.07 | +0.9 → 0.0 → −0.9 |
    | 4 | 0.30 → 0.23 → 0.22 | 0.27 → 0.27 → 0.18 | 2.22 → 2.33 → 1.61 | +0.9 → −0.7 → −1.6 |

    t<70 change correlation and sizes are unchanged within noise with the gain. Under the field mask (highdecomp.py,
    lowpp.py, pre windows, trainings 3–4 with the gain): TIR 76.0 / 75.2 (base 76.9–77.2, field 75.0), t>180 19.7 / 20.6
    (18.5–19.1, field 22.1), t>250 4.6 / 5.1 (4.3–4.5, field 6.0), mean 142 / 144 (140–141, field 145), per-person r
    0.82 / 0.74 / 0.82 (unchanged); clean highs 1.08 / 1.02 a day (field 1.02). Lows: t<70 2.53 on training 3 (base 2.62,
    field 2.16), lows ≥ 60 min 17% / 15% (unchanged, field 9%). Without the gain (training 4) levels land on the field
    (TIR 74.5, mean 144) but per-person r drops to 0.74 / 0.66 / 0.68 and the change in TIR shrinks by a third. The meal
    shortfall is not the stored training labels: today's labeler on the same 168 pilot donors finds 6.09 meals a day
    against 5.99 stored (rescues 0.21 / 0.19; duration 1.52 / 1.83 h from the per-pulse shape fit), and on e donors over
    the calibration window 6.0 against 5.6. The calibration's 8.0 comes from how it counts (per clean day, which divides by
    0.86 of the days, and labeled without entries or boluses), the same way on both sides, so the generated shortfall it
    measured stands; relabel and retrain is not a fix for it (runs/2026-11-25-ice-relabel, new labels in ice_v32r).

239. **The "meals missing at high glucose" behind 237–238 is mostly a counting mismatch: with the same labeler on both
    sides the generator makes 84% of the field's meal-like rises above 250; about two thirds of them come through the
    background-ICE path, not the meal output. Matching a statistic by glucose band in a fine-tune, or weighting the
    likelihood terms in a full training, moves the meal output but not outcomes beyond training noise.**
    Field meal starts are labeler output; generated "meal-head starts" counted only the network's own meal draws.
    Labeled the same way (hi_mix.py, training-1 control, raw network, train windows), starts per 24 h above 250 are
    field 7.16 / generated 5.98; by minutes since the last meal start 0–60: 2.44 / 1.39, 60–120: 6.75 / 6.64, 120–240:
    8.66 / 8.22, >240: 26.5 / 10.1. Generated time above 250 more than 4 h after any meal is 9.5% labeled (25% by meal
    draws) against the field's 7%: more of the generated highs are slow background rises. Field starts labeled above
    250 show no rise in the 30 min before the labeled onset (median 0 mg/dL), so the labels are not late; with the
    training labels (ice_v32) the field rate above 250 is unchanged (5.42).
    - Statistic matching by band in a 500-step fine-tune (statw.py, runs/2026-11-26-ice-statw, trainings 0–2, scored
      at TcB2): meal-start or meal-mass matching raises meal draws above 250 by +0.8–1.4 a day, carb-entry matching
      raises entries +0.1–0.4 a day; each costs +0.6–1.2 points of t>250 and up to −2.7 TIR. Background-ICE matching:
      TIR −8 to −13, t<70 +2, held-out fit worse (0.626 vs 0.600). Parity check: the workmac mirror reproduces gamepc's
      rollout scores exactly for the same checkpoint (120 of 120 runs).
    - Likelihood weighting in full trainings (train_tw.py, runs/2026-11-27-ice-tw, ×3 on one term, or ×3 on meal /
      meal+entry starts at real glucose ≥ 180): teacher-forced on held-out months, predicted meal starts above 250 rise
      from 0.6× to up to 0.85× the actual rate (background ×3 steadiest, 3.54 / 3.20 / 3.35 against control 2.84 / 2.32
      / 3.02), held-out fit unchanged except the high-glucose meal weight (mixed). In generation the raw network's meal
      draws above 250 barely move (control 2.13 / 2.41, best 2.50 / 2.69); TIR and t<70 move ±1–2 against control in
      different directions on different trainings. "bolus:3" matched no term (m21 scores b_with / b_alone) and came
      out bit-identical to the control: a training seed reproduces exactly.
    Next: judge the weighting rounds on outcomes and on labeler-on-both-sides statistics only; the high-side target is
    the background path's slow rises far from meals (and spike mass, 237), not the meal output's rate.

240. **Likelihood weighting is closed: background ICE ×3, the steadiest arm of the screen, predicts the 337 held-out
    edits no better than the base through the full chain, and worse on TIR and mean glucose. The reason is that the
    network already matches the field's background ICE in well-covered states when fed the real history; the outcome
    gap is in lows, in sparsely covered states and in free-running drift, which a one-step likelihood weight cannot reach.**
    - Coverage (support2.py, training-1 control, runs/2026-11-27-ice-tw): state = glucose band × insulin on board × 30-min
      change, scored against the person's own first half. Generated time in states the person never visited 7% (their
      real second half 2%); in states visited under 1 h 31% (21%). Generated people stay mostly on their recorded path.
    - Teacher-forced vs free-running (tf_state.py, same training, states with ≥ 5 h of the person's field data, about half
      of generated time): background ICE mg/dL/h field / network fed the real history / rollout — 70–120: 28.2 / 28.6 /
      30.4; 120–180: 27.5 / 28.0 / 29.0; 180–250: 33.1 / 32.3 / 30.2; >250: 37.3 / 38.3 / 34.7. Same with the state
      taken 15 min earlier. A first version binned each step by glucose at the same step, which already contains the ICE
      being measured, and showed a false 2–11 mg/dL/h gap: bin by the state when the prediction is made. No low state
      reaches 5 h of field data per person even in the field (0.74% of time below 70): lows are learned by pooling.
    - Screen at TcB2, change vs control on 5 trainings: background ×10 TIR +1.6 (per training +4.4 −0.2 −0.7 +1.4 +3.0),
      t<70 −0.1; background ×9 TIR +0.5, t<70 −0.5, noise; meal ×9 at glucose ≥ 180 TIR +1.6 (+4.1 +0.5 +0.3 −0.6 +3.8),
      t<70 −0.5. None beat background ×3, so only it went on.
    - Full chain (all_twg.sh / twg_mac.sh, runs/2026-11-29-ice-twg, as the base was built: chain to LK, e enrollment,
      level band, own-settings spread fit q 0.9, gain 1.25 ramped, low kernel keyed on insulin action) against the base
      (oc + same chain; twc0 = oc0 to the decimal on train-window TIR). Change-prediction correlation, new minus base,
      trainings 0 / 1 / 2 / 3 / 4: TIR −0.08 −0.01 −0.04 −0.01 −0.03 (mean −0.03, 5 of 5 below); t<70 +0.04 +0.02 +0.02
      −0.04 +0.01 (+0.01, noise); mean glucose −0.01 −0.04 −0.06 −0.20 −0.15 (−0.09, 5 of 5 below). Mean predicted
      change after edits adding insulin: mean glucose field −6.2, base −5.3 to −7.6, new −5.8 to −10.9; level TIR
      (own settings minus field) unchanged (median +0.6 to +1.3 against +0.9 to +1.1). Not kept; the base stays.
    - Compute: the own-settings change run ran about 8× slower on gamepc (3 lanes × 3 workers on 12 CPUs) than on workmac
      (7 workers), cause not found; gamepc's WSL disk is capped at 1 TB, old change-test arms now live on D: behind
      symlinks.
    Next: the low side, where the gap is largest and the field thinnest — lows and the approach to them, generated
    against field, and how the low response is shared across people.

241. **Each generated person now eats at their own hours: per-person mealtime offsets, refit once without smoothing on
    top of the base's rollouts, plus meal size by hour, lift the match of the person's hourly insulin need to the
    field from 0.44–0.48 to 0.66–0.70 on all 5 trainings (meal part 0.24–0.32 to 0.59–0.63; perfect generator at this
    data ≈ 0.8). Change prediction stays level on TIR and median glucose and slips slightly on t<70 (−0.03); Pete
    accepted that cost on 2026-12-03 for the daily pattern, so this is the base recipe ("mu").**
    - Need = ICE by local hour / ISF_tdd; personal shape = the person's hourly profile minus their own mean minus the
      population shape; match = per-person correlation with their full field record (clean days, held-out post windows
      out), median over 268 people (need_full.py / need_score.py, runs/2026-12-01-ice-levels, job 548).
    - Recipe: PLANT_HOUR_PERSON = per-person hour-of-day logit offsets for the meal and entry heads (fit_hour.py,
      SMOOTH=0 CLIP=2.5, from the base's own-settings pre-window rollouts of the same training: field share / generated
      share by hour, shrunk to the population with K 20, centred so the daily total is unchanged); PLANT_SIZE_HOUR =
      per-person meal size by hour (size_hour.py), centred so the person's overall size is unchanged. Off for drawn
      people. Files hour_person_mu_s{S}.json, size_hour_s{S}.json in runs/2026-12-01-ice-levels.
    - The plant code is plant_v3.py on this branch; ported from the tested tree and checked bit for bit (288 of 288
      rollout files identical, training 3, 24 edits).
    - Need rows, base → mu, range over 5 trainings: mealtime rhythms 8 h / 6 h 0.10–0.21 / 0.02–0.07 → 0.65–0.68 /
      0.63–0.66 (field repeat 0.88 / 0.87); total run-to-run repeat 0.45–0.50 → 0.54–0.57 (field at 13 days 0.60);
      meal run-to-run repeat 0.22–0.29 → 0.31–0.35 (field 0.49). Background personal swing at equal data (one 13-day
      seed vs the field scaled to 13 days, noise from odd/even halves; bg_swing13.py) 0.95–1.03× → 1.00–1.08×, night
      1.01–1.06× → 1.00–1.11×. Against the field's full ~91-day record it read 1.3–1.5×: a shorter record's shape is
      noisier and so looks bigger. Compare amplitudes at equal data.
    - Change prediction (ps_eval_k, 337 held-out edits, drift-removed field), mu minus base, trainings 0–4: TIR −0.02
      −0.01 −0.08 0.00 +0.03; t<70 0.00 −0.02 −0.04 −0.07 −0.02; median glucose −0.01 −0.03 −0.03 +0.02 0.00. Pooled
      over trainings, t<70 0.36 → 0.34. The per-edit mu-minus-base difference does not repeat between trainings (0–1 vs
      2–4 correlation 0.03) and is smaller than the base's own spread between trainings (SD 0.37 vs 0.42), so the slip
      is diffuse, not a group of edits mu gets wrong; basal edits carry most of the squared-error loss (−0.25 per edit
      against −0.05 for ISF and −0.02 for CR). Level TIR unchanged.
    - An earlier smoothed fit (mhghs, ±1 h) reached total match 0.58 on training 3; smoothing blurred the 6–8 h
      mealtime rhythms the field shows.
    Next: a version that also gains on t<70. Not the background swing (on field at equal data); next the day-to-day
    scatter of meal timing (meal repeat 0.33 vs field 0.49).

242. **Flat vs own schedules: replay's TIR cost (−2.1) does not appear on the generator, base or mealtime refit (+0.04
    [−0.15, +0.24], frontier job 561, 5 trainings). The held-out edits do not contradict the generator: on real edits
    that mostly reshape the day's basal, the field moved about a quarter of what replay predicted (0.25 [−0.01, 0.61])
    and the generator predicts about 0.4 of replay. People compensate for how insulin is spread over the day; replay,
    which holds the measured ICE fixed, cannot.**
    - Frontier 561 (runs/2026-12-03-ownflat-mu): 341 edits from 268 people, pre window, 3 seeds, flat minus own, 95%
      CIs over people. Lows 03–08 h move the replay's way but smaller (mu +0.65, base +0.62, replay +2.55). Per edit
      the generator's TIR change correlates 0.07 (mu) / 0.10 (base) with replay's. Matching each person's hourly need
      (LESSONS 241) did not bring the cost back.
    - Held-out edits (shape_edits.py, runs/2026-12-01-ice-levels, 295 edits with a basal schedule, 5 trainings pooled):
      reshaping share = mean |hourly change − its mean| / (that + |mean change|), thirds. Slope of the drift-removed field
      change on replay's predicted change, and the generator's predicted change as a fraction of replay's:
      TIR mostly level 0.34 [0.12, 0.55] / 0.58–0.60; mixed 0.41 [0.26, 0.57] / 0.18–0.19; mostly reshape 0.25
      [−0.01, 0.61] / 0.37–0.42. t<70: 0.10 / 0.22, 0.20 / 0.15, 0.15 / 0.22. Edits that reshape with almost no level
      change are rare (11), too few to tell whether the field keeps more of replay's change there than the generator.
    - ICE follows scheduled insulin with an instrumented slope of 0.65 [0.37, 0.88] in the field and 0.78 in the
      generator: inside the field's interval, on its upper side.
    A flat schedule reshapes more than any edit in the data, so the generator's ~0 is an extrapolation. The field
    bounds it only loosely: a quarter of replay's −2.1 is about −0.5, inside the uncertainty of both.

243. **Real mealtimes are a fixed daily habit, not a memory of yesterday, and sharpening the generator's mealtime peaks
    overshoots without helping change prediction. Not kept.**
    - Same labeler, same 13-day pre windows, training 3 (meal_regular.py / meal_regular2.py, runs/2026-12-01-ice-levels,
      meals ≥ 15 g on clean days): nearest meal at the same clock the next day field 54 min, base 65, mu 63; 3–6 days
      later 54 / 65 / 65. Neither the field nor the generator has day-to-day persistence beyond habit. Against meals
      drawn from the person's own hour mix the ratio is field 0.81, generator 0.83–0.84: the gap is in how concentrated
      meals are in the person's hours (field 1.47, base 1.32, mu 1.31; 1 = flat). Who eats regularly is not reproduced
      (per-person correlation −0.01 to +0.13).
    - mu15 = mu with each person's mealtime offsets ×1.5 (job 563, 5 trainings). Total need match 0.66 against mu's 0.70
      (training 3); run-to-run repeat 0.70, above the field's 0.60 at 13 days; shape size 1.58× field against 1.25×.
      Change prediction, mu15 minus mu, trainings 0–4: TIR −0.06 +0.04 +0.03 −0.02 −0.08; t<70 −0.06 −0.01 −0.01
      +0.04 −0.01; median glucose within ±0.02.

244. **A second per-person pass of the mealtime fit (mu2) lifts the hourly-need match a little but leaves mealtime
    concentration and regularity where they were, and costs a little TIR change prediction. Not kept.**
    - mu2 = fit_hour.py re-run on mu's own rollouts (PREV = mu offsets, SMOOTH 0, CLIP 2.5, K 20), job 564, 5 trainings.
      Total-need match, mu → mu2, trainings 0–4: 0.69→0.72, 0.69→0.73, 0.66→0.70, 0.70→0.71, 0.69→0.71; meal-need match
      0.60→0.63, 0.62→0.63, 0.59→0.63, 0.59→0.62, 0.63→0.65. Run-to-run repeat and shape size unchanged.
    - Training 3, same labeler as 243: hour peakedness mu 1.31, mu2 1.31 (field 1.47); next day 63 / 64 min (field 54);
      against own-hour-mix 0.84 / 0.81 (field 0.79); who eats regularly still not reproduced (corr +0.01 / −0.07).
      The second pass corrects each person's hour shares by a shrunk ratio, which moves the need profile but not how
      tightly meals cluster in those hours: concentration is not set by the per-hour logit offsets at this shrinkage.
    - Change prediction, mu2 minus mu, trainings 0–4: TIR −0.05 −0.01 +0.02 −0.03 −0.07 (two with 90% intervals below
      zero); t<70 +0.01 −0.03 +0.02 +0.06 +0.02; median glucose within ±0.02. A +0.03 need gain does not pay for a
      TIR slip of that size. Mealtime regularity stays open; day-to-day drift (TARGETS lag-1 0.42 vs 0.05) is next.

245. **The day-to-day drift gap (field lag-1 0.42 vs generator 0.05) was a measurement mismatch: the field's persistence is
    a weeks-to-months level drift, and within the generator's 13-day windows the field has almost none.** drift.py /
    drift_full.py (runs/2026-12-01-ice-levels). Field daily need over the full record (275 people, median 54 complete days),
    lag-1 / 2 / 7 / 14 / 28 by how days are demeaned: per person +0.40 / +0.30 / +0.24 / +0.19 / +0.12; per 91-day block
    +0.32 / +0.20 / +0.14 / +0.08 / +0.04; per 28-day block +0.19 / +0.06 / +0.01; per 13-day block +0.05 / −0.09 / −0.02.
    On the edits' 13-day pre windows (170 field windows, mu training 3, 3 seeds), days demeaned per window, lag-1 field /
    mu: need +0.08 / −0.02, background +0.09 / +0.03, meal pulse −0.01 / −0.02, glucose +0.07 / +0.17; no weekday or trend
    structure beyond chance in either. Each generated window starts from the person's real history, so it inherits the
    level of the moment; the slow drift between windows matters only for runs much longer than two weeks. What does
    differ at this scale is spread: within-window CV of daily need field 0.15, mu 0.22 (meal pulse 0.22 vs 0.33,
    background 0.26 vs 0.34). Generated days are about 1.5× as variable as real ones and just as independent.

246. **The generator's extra day-to-day spread of daily need is mostly background, not meals; real people show no daily
    intake regulation the generator lacks.** Training 3, mu, the edits' 13-day pre windows, days demeaned per window
    (spread.py, spread2.py, intake*.py, night.py; runs/2026-12-01-ice-levels). Variance of daily need (U/day)², field / mu:
    42 / 86. Split with the same labeler on both (labeled meals ≥ 15 g at TDD/500 U per g; rest = need − meals): meals
    16.7 / 27.6, rest 37.4 / 51.8, twice the covariance −11.9 / +6.4. The field's negative meal–rest covariance does not
    reach the night (a day's meals vs that night's 00–06 need −0.04 / −0.02), so it is most likely how the labeler splits
    daytime ICE, not physiology; not built on. Meals: per-meal log-size SD within a window 0.46 / 0.48, meals-per-day SD
    1.41 / 1.45, count–size coupling −0.25 / −0.24, a meal's size against grams eaten so far today vs usual −0.05 / −0.04;
    daily grams CV 0.25 / 0.29, a small excess. Background: overnight (00–06) need varies night to night SD/mean 0.37 /
    0.49 with no meals in it, and follows the day's glucose less (+0.37 / +0.20). The excess day-scale background
    variation of LESSONS 47–50 and 127–135 is still the gap; band-pass damping (135) cost TIR change prediction.

247. **The generator's excess day-to-day spread does not hurt change prediction, so it is parked.** spread_err.py
    (runs/2026-12-01-ice-levels): per edit, generated / field SD of daily need within the pre window (training 3, 3 seeds;
    median 1.44), against mu's change prediction pooled over 5 trainings (164 edits with ≥ 8 complete days). Tertiles of
    the ratio, low / mid / high (0.96 / 1.44 / 2.23): TIR correlation +0.23 / +0.43 / +0.38, median |error| 3.2 / 2.9 / 2.3;
    t<70 +0.40 / +0.50 / +0.55. Spearman of |error| on the ratio: TIR −0.14 (the same as |field change| on the ratio, −0.14),
    t<70 +0.01. The same holds for the glucose-SD ratio. The day-level fix (a slow state learned from real days, a
    retraining project) waits; work goes back to the hourly pattern (mealtime concentration, LESSONS 243–244).

248. **Mealtime concentration is already right at the event level after the first fit pass (mu); the labeled-meal gap
    (1.31 vs 1.48, LESSONS 243–244) is mostly how the labeler reads generated pulses.** Training 3 (hour_conv.py,
    peak_true.py, peak_fitdef.py, peak_record.py; runs/2026-12-01-ice-levels). Per person, the fit's own events over the
    record (unannounced pulse starts, carb entries), concentration 24·Σp² unbiased for sample size, field / base / mu:
    meals 1.11 / 1.01 / 1.12, entries 1.65 / 1.35 / 1.56; hour-share distance to the field 0.23 → 0.13 (meals, sampling
    floor 0.14) and 0.23 → 0.10 (entries, floor 0.10). Habits do not shift over the record (full record 1.45, pre windows
    1.46, 13-day stretches 1.44 on the same events), so fitting the record is right. On generated rollouts the labeler
    lowers concentration from true onsets 1.38 to 1.31 (labeled onset a median 29 min from the nearest true one); on the
    window measure that mixes both heads the generator is 1.32 against 1.44, the remainder being entries a little short
    and a slightly larger share of the flatter unannounced meals (40% vs 35% of events). A second pass (mu2) had nothing
    left to correct beyond sampling noise, which is why it moved the labeled numbers by nothing (244).

249. **Tier-1 outcome levels for mu: TIR and median glucose on the field, lows 1.6× (t<70) and 4.5× (t<54) the field's.**
    scorecard_mu.py / score_sum.py (runs/2026-12-01-ice-levels): the edits' 13-day pre windows, own settings, field clean
    mask on both sides, 247 people, 313 windows, 5 trainings × 3 seeds. TIR 77.9 vs 77.9 (bias −1.2..+0.3 by training),
    median glucose 131.6 vs 133.1, both well inside the field's week-to-week variation (half-window SD median 3.2 TIR,
    5.7 mg/dL). t<70 4.12 vs 2.55 (+1.45..+1.73 on every training; field below the window's 15-run p10 in 33% of
    windows, above p90 in 6%); t<54 1.55 vs 0.34. The pre-mu base has the same excess (training 3: t<70 +1.57, t<54
    +1.22), so it is not from the mealtime refit. Coverage of the field by the 15-run p10–p90 is 60–68% (80% if the run
    spread were right and unbiased). Anatomy (per person medians): lows a day 1.03 vs 0.85, duration 29 vs 25 min,
    insulin activity at the crossing 1.97 vs 1.26 U/h, back to 90 in 62 vs 49 min; next-hour glucose change per SD of
    insulin activity −4.1 vs +3.3 mg/dL (in the field insulin mostly arrives with food that outweighs it; generated
    insulin outruns what it meets). This is the gain's known cost (209–211, 225, 236): lows entered with strong insulin
    action, from how much insulin reaches the person above 160.

250. **The generator's extra lows come after meal boluses: more insulin reaches the person than in the field, and the gain
    adds to it. Food is not too small.** runs/2026-12-01-ice-levels (lowsrc.py, lowbolus.py, eaten_entered.py, mealpath.py,
    mealgain.py), mu training 3, the edits' 13-day pre windows, field clean mask on both sides.
    - Lows by insulin activity at the crossing (× typical, TDD/24), field / generated per day: ≤ 1× 0.66 / 0.61,
      1–1.5× 0.28 / 0.33, 1.5–2.5× 0.20 / 0.36, > 2.5× 0.03 / 0.14. The excess is all insulin-heavy lows; of those, after a
      meal bolus with carbs entered 0.18 / 0.39, a bolus without carbs 0.04 / 0.07, no manual bolus in 4 h 0.01 / 0.04.
    - After a meal bolus (≥ 30 g entered within 15 min; 4,273 field, 8,579 generated, people medians), glucose 0 / 60 /
      120 / 180 / 240 min: field 141 / 157 / 154 / 153 / 148, generated 141 / 146 / 126 / 125 / 133; a low within 5 h 30% /
      48% (starting < 100: 48% / 69%). ICE (food and the rest) after the bolus is as large or slightly larger in the
      generator (2.84–3.01 vs 2.49–2.81 U/h-eq at 30–120 min), raw insulin activity 12–15% higher (2.03 vs 1.79× typical
      at 60 min). Over 4 h, insulin above typical is worth 222 vs 176 mg/dL (mean), and the gain (ramped 90–160) adds
      28 mg/dL more on the generated side: the two together outweigh the slightly larger meals and leave glucose ~25 lower.
    - Grams eaten vs entered per entry are too loosely tied on both sides to build on (within-person log correlation 0.17 /
      0.07; the field labels find no meal after 30% of ≥ 30 g entries); the generator eats more per entered gram (1.45 vs
      1.30) and boluses less per entered gram (1.19 vs 1.54 g-eq, corrections included).
    - Next: why more raw insulin follows a generated meal bolus (the person's bolus or Loop's automatic dosing on the
      generated glucose and ICE), which decides the fix.

251. **The extra insulin after a generated meal is Loop's bigger meal recommendation, taken in full and delivered up front.
    It is neither the person over-bolusing nor extra automatic dosing.** runs/2026-12-01-ice-levels (mealsplit.py,
    mealrec.py, mealrec2.py), mu training 3, the edits' 13-day pre windows; generated delivery from the rollouts'
    doses.json (a generated bolus within 6 min of a person's bolus action counts as manual), field from steps and
    bolus_decisions.
    - Delivered after a meal bolus (≥ 30 g entered within 15 min), per 50 g entered, fraction of TDD, field / generated:
      2 h before 0.076 / 0.084, the bolus (−5..15 min) 0.116 / 0.135, 15–60 min 0.027 / 0.030, 1–2 h 0.033 / 0.028,
      2–4 h 0.087 / 0.076. Total insulin per entered gram is about equal (0.252 vs 0.276 of TDD per event, 46 vs 50 g
      entered). The generator delivers it earlier: in the bolus and before the meal, where the field gives more later
      (automatic boluses as glucose rises). Its automatic insulin plus basal matches the field's (0.090 vs 0.096) while
      its glucose runs ~30 lower.
    - The person matches the field: both take Loop's recommendation in full (median ratio 1.00; < 0.9 in 4% of events
      on both sides). Loop recommends more: 0.84 vs 0.76 of the carb part (entered grams / scheduled CR), per-person
      medians. The rest of the recommendation (forecast correction less insulin on board) is −0.16 vs −0.25 of the carb
      part.
    - Entry timing explains part of it. Generated carbs go in with the bolus in 79% of meal boluses vs 32% in the field.
      The field enters carbs earlier in 26% (recommendation then 0.43 of the carb part, the meal partly covered already)
      or splits entries. At the same entry timing the generated recommendation is still higher (0.98 vs 0.89).
    - Corrects 250's "boluses less per entered gram": that used insulin-on-board jumps for ratio boluses. Delivered
      doses give 1.25 vs 1.02 g-eq per entered gram for the meal bolus itself.
    - Glucose and ICE at the moment of the bolus match (141 vs 141; ICE 1.9 vs 1.7 U/h-eq). Field carb absorption times
      are 3 h in 75% of ≥ 30 g entries, the same as the generator's fixed 3 h, so that isn't the cause.
    - Next: why Loop's forecast before a generated meal sits higher (less negative correction), and whether drawing the
      field's carb-entry timing (early entries, split entries) brings the front-loading and the after-meal lows down.

252. **Moving the gain's glucose ramp up removes only a sixth of the excess lows: the gain is not the main cause. Not
    kept.** Job 572 (runs/2026-12-01-ice-levels, scorecard_arms.py, score_sum2.py), mu with ramp 130–200 and 160–250
    instead of 90–160, trainings 0–4 × 3 seeds, own-settings pre windows of the 337 held-out edits.
    | | mu (90–160) | 130–200 | 160–250 | field |
    |---|---|---|---|---|
    | t<70 pooled | 4.12 | 3.94 | 3.87 | 2.55 |
    | t<54 pooled | 1.55 | 1.48 | 1.45 | 0.34 |
    | TIR pooled | 77.9 | 77.7 | 77.0 | 77.9 |
    | per donor, field t<70 inside generated p10–p90 | 62% | 64% | 68% | |
    | per donor, field TIR inside generated p10–p90 | 61% | 62% | 62% | |
    - Change prediction (ps_eval_k against mu): no difference beyond noise on 9 of 10 training × arm pairs. On 160–250
      training 4 the TIR correlation fell (−0.13..−0.04) and the t<70 correlation rose (+0.02..+0.10).
    - 251's open-loop estimate (the gain adds ~28 mg/dL after a meal) overstated its closed-loop share: Loop answers the
      lower glucose. Turning the gain off below 160 takes t<70 from 1.62× to 1.52× the field and t<54 from 4.5× to 4.3×.
    - The 80% per-donor bar on t<70 (milestone 2026-12-05) is held back by per-person error, not by pooled bias or narrow
      runs (covcheck.py, mu). Per person, the SD of generated runs is 1.32 points of t<70 (field half-window noise 0.73),
      but the field-minus-generated difference has an SD of 3.18 across people. Scaling the generator to the field's
      pooled t<70 lowers coverage (62% → 55%); removing each person's own bias would give 100%. TIR is the same: no
      pooled bias, run SD 4.3, per-person difference SD 7.0, coverage 61%. Passing the bar means getting each person's
      low level right, not the pool's.

253. **The per-person t<70 error is concentrated in tightly controlled people, whose generated glucose varies more than
    theirs does. One quarter of people carry most of the excess.** runs/2026-12-01-ice-levels (persondiff.py,
    persondiff2.py, persondiff3.py), mu, 15 runs per person, the edits' pre windows, 247 people.
    - Generated vs field per person, Spearman: t<70 0.74, TIR 0.80. Field − generated t<70 is roughly additive across
      field low levels (median +0.4 to +0.9 points in each field t<70 quartile). The log ratio is largest for people who
      are rarely low; that is mostly the floor.
    - By quartile of the person's error (generated − field t<70), the top quarter (error > 2 points): field median
      glucose 117 (others 129–136), field TIR 85. Their generated median is 3.6 lower and their CV 0.05 higher. They
      have 1.1 more lows a day, of every kind: per 13-day window, +4.5 after meal boluses, +1.9 after corrections,
      +3.4 with no bolus in 4 h. The bottom quarter has fewer lows than the field. The error tracks excess CV
      (Spearman 0.51) more than a lower median (−0.28).
    - Traits explain little of the error on their own (multivariable R² 0.27 on the log ratio). Announcing more goes
      with more excess (announced-share quartiles: +1.15 / +1.34 / +1.48 / +2.45 points per window); so does TDD (0.20).
      Schedule-to-yardstick ISF ratio does not (−0.08).
    - So the 80% bar needs each tight person's variability right. This ties to 246 (excess day-to-day spread of
      background ICE, parked because it does not hurt change prediction): it now matters for absolute lows. Open
      question: whether these people's field lows are avoided by anticipatory action (eating or suspending while falling
      through 100–130) that the generator lacks for them, or whether their generated background is simply too variable.

254. **For the people with the most excess lows, the generator lacks the field's response when glucose falls through
    110: field ICE rises, generated ICE does not.** falls.py, runs/2026-12-01-ice-levels, mu training 3, edits' pre
    windows, field clean mask on both sides. A fall = glucose crossing below 110 with a 15-min slope ≤ −1 mg/dL/min.
    | per fall | top-error quarter, field | top-error quarter, generated | rest, field | rest, generated |
    |---|---|---|---|---|
    | falls per 13-day window | 13.8 | 17.9 | 12.1 | 9.7 |
    | low within 60 min | 25% | 48% | 27% | 29% |
    | median nadir in 60 min | 83 | 71 | 83 | 82 |
    | ICE change, 30 min after vs before (U/h-eq) | +0.18 | −0.06 | +0.26 | +0.20 |
    | insulin activity at the crossing (× typical) | 1.08 | 1.22 | 1.01 | 1.21 |
    | carbs entered within 30 min | 13% | 13% | 13% | 12% |
    - For the other three quarters, the generated defense matches the field (+0.20 vs +0.26) and so does the share of
      falls that turn into lows.
    - Entered carbs don't differ, so the missing response is unrecorded: eating without logging, or the body's
      counter-response, as the learned defense ramp (71) models it.
    - Top-error people are tight (field median 117, 253). Their field response starts above the range where the
      generator's defense acts for them. Next: these people's learned defense against the field's, by glucose and
      slope; then a per-person fit of the defense onset (low_response traits).

255. **Correction to 254: the generator's defense against falls is not missing. The top-error people's spread fit is
    held at its floor.** runs/2026-12-01-ice-levels (defcurve2.py, fallcurve.py, fallact.py, respins.py, floorck.py),
    mu, edits' pre windows, field clean mask on both sides.
    - 254 compared ICE 30 min after the fall with 30 min before. The generated falls start from higher ICE, so the
      difference looked like a missing response. Averaged over events, total ICE after a fall through 110 is as high as
      the field's or higher (top-error quarter, 30–60 min: generated 2.4–2.6, field 2.0–2.2 U/h-eq; field events from
      days outside every edit window). At the crossing, field ICE dips (−0.8): field falls are mostly ICE drops.
      Generated ICE stays high (+0.65): generated falls are mostly insulin.
    - By projected glucose, the low side of the defense matches or beats the field in both groups (total ICE, heading
      below 0: 3.0 vs 2.7). Background ICE looked too low at projected 100–160 in the top quarter, but on total ICE most
      of that gap disappears. The rest is how meal tails are split between pulse and background.
    - Generated falls in the top quarter turn into lows more often at every level of insulin activity (≤ typical: 35%
      vs 19%; 1.5–2.5×: 59% vs 32%). Their 30-min falls are sharper than the field's (5th percentile −40.8 vs −36.0
      mg/dL), while the other quarters' are gentler (−35.6 vs −40.0). CV 0.367 vs 0.315.
    - Response to insulin (resp_ins, next-60-min change per SD of activity) is +3 in the field and −3 to −6 in the
      generator for everyone. Its per-person gap barely tracks the t<70 error (Spearman −0.20). Excess CV (0.51) and
      sharper falls (−0.42) do.
    - The per-person spread (pssq9, 205–207) sits at its 0.6 floor for 30–39% of the top-error quarter on all five
      trainings, against 2–13% of the other quarters. The low-side floor (0.9) is spread evenly (16–39% in every
      quarter). Median excess t<70 (training 4): +0.56 off both floors, +0.55 at the low-side floor only, +1.86 at the
      spread floor only, +4.54 at both. The fit wants these people narrower than the clip allows. 208 found the same
      for frontier's held-out donors.
    - Caution from 205: a second linear step that let spread fall further (pss2, 98 people at 0.6) was worse on every
      change ranking and doubled the response to added insulin. Lowering the floor has to be judged on the change bar,
      not only on levels. The pssq9 fit uses the pre-window levels, so per-donor coverage on those same windows is
      partly in-sample. A fit for the absolute bar should come from the 28 days before (208's WIN_SHIFT_DAYS).
    - Next: refit spread below 0.6 only for people at the floor, fitted on the 28 days before each pre window. Score on
      5 trainings: per-donor t<70 coverage on the pre windows, and the change ranking against mu.

256. **Refitting the per-person spread below 0.6 for the people held at the floor does not lower their lows. The floor
    marks where the earlier fit ran out of room, not the cause of the excess. Not kept.** gamepc (runs/2026-12-01-ice-levels:
    prep_fl.py, fit_fl.py, eval_fl.py, lane_fl.sh), trainings 0–4, mu otherwise unchanged.
    - Who: people whose pssq9 spread sits at 0.6, 35–44 per training (49–58 of the held-out edits). Fit out of sample on
      the 13 days before each scored pre window (window start ≥ 2026-06-02; 31–38 people per training have one). Field
      t<70 there vs runs at spread 0.6 and 0.4 (2 seeds), secant to the field, clipped 0.3–0.6; 0.6 kept unless t<70
      falls from 0.6 to 0.4 by > 0.5 point per unit spread and the field window has ≥ 5 clean days. One fit window
      (e121_0709) fails in the plant on every training and is left out.
    - Narrowing the spread does not move their lows. Fit windows, median person, generated t<70 at 0.6 → 0.4 by training:
      5.16 → 4.91, 4.15 → 4.91, 4.97 → 4.75, 3.82 → 4.30, 4.03 → 3.81; field 1.99–2.54. Only 12–13 people per training
      pass the slope test, and most of those go to 0.3 (7–10 per training).
    - Scored pre windows, floored people, median t<70 mu → refit: 4.72 → 4.93, 5.24 → 5.29, 5.02 → 5.00, 4.90 → 4.56,
      4.40 → 4.59. Per-donor coverage of field t<70 in the generated p10–p90: 62% → 63% of 245; TIR 61% → 61%; pooled
      t<70 1.62× → 1.62×, t<54 4.54× → 4.54×.
    - Change ranking (ps_eval_k against mu, 337 edits): no difference beyond noise on any training for TIR, t<70 or
      mean (largest: training 1, t<70 "less" −0.08..+0.00).
    - Reading of 255: the floor occupancy tracks the excess lows because the pssq9 fit tried to remove them by narrowing
      the spread and hit its limit. Spread is not the lever for these people.
    - Next: the per-person source of the excess. 251 left one open: generated people enter carbs with the bolus in 79%
      of meal boluses against 32% in the field, so Loop front-loads the meal insulin and lows follow. Test first whether
      each person's entry-timing gap (share of meal boluses with carbs entered at the bolus, field minus generated, and
      the recommendation per carb part) tracks their excess t<70 across people on training 3; if it does, draw each
      person's field entry timing (early and split entries) in the generator and score coverage and change ranking
      against mu on 5 trainings.

257. **The carb-entry timing gap of 251 is large but the same for everyone, so it cannot explain who has the excess lows.
    Not pursued as the per-person cause.** mealrec2.parquet (251) and scorecard_572 (mu training 3, the edits' 13-day pre
    windows), 245 people; excess t<70 = generated minus field, per person.
    - Share of meal boluses (≥ 30 g within 15 min) with carbs entered at the bolus: field 0.33, generated 0.79 (per-person
      medians); the gap is the same in every quartile of excess t<70 (generated 0.78–0.80, field 0.32–0.35). Spearman with
      excess t<70 across the 227 people with ≥ 3 field meal boluses: entry gap −0.03, Loop's recommendation per carb part
      +0.01, grams per entry −0.01.
    - Neither does the plant's ISF rule: schedule ISF over the TDD-rule ISF (median 1.22) has Spearman −0.03.
    - What does track the excess: excess CV +0.43 (253), deeper generated low nadirs −0.40, TDD +0.18, meal boluses per day
      +0.20, and the gap in the response to insulin (resp_ins, generated minus field, median −8.0) −0.18. The 17 people with
      fewer than 3 field meal boluses carry more excess (median 1.46 vs 0.49).
    - The timing gap can still raise the pooled level (251's front-loading); it does not set the per-person error that
      holds back the 80% bar (252).

258. **The generator's ICE answers insulin as the field's does; the whole gap in the glucose response to insulin is the
    plant's 1.25 gain. The gain is the same for everyone, so it sets the pooled excess of lows but not who has it.**
    respice.py (runs/2026-12-01-ice-levels; simbox job 595, field and mu trainings 0–4, the edits' 13-day pre windows,
    field clean mask both sides, compression artifacts out). resp_ins's regression (30-min trend and level controlled)
    with three outcomes over the next 60 min: glucose change, ICE (mean over the hour), insulin effect (ISF_tdd × mean
    activity; generated also with the plant's gain: 1.25 on activity away from TDD/24, the part above typical ramped
    on glucose 90–160). Per SD of insulin activity, mg/dL, median person:

    | | field (247) | mu, trainings 0–4 (245) |
    |---|---|---|
    | ICE | +39.7 | +38.3 to +39.4 |
    | insulin effect, raw | 35.3 | 35.1 to 36.9 |
    | insulin effect with the gain | – | 41.2 to 43.0 |
    | glucose | +3.3 | −3.4 to −4.3 |

    - The split is exact: field glucose = ICE − insulin to −0.03; generated to +0.03 once the gain is counted (−5.8
      without it).
    - So the learned coupling of ICE to insulin (meals absorbing under meal boluses, and whatever else rises with
      dosing) survives the rollout, and generated insulin varies as much as the field's. 209's trade is the whole
      open-loop gap; 211 (gain on sustained insulin only) already showed that removing it from bolus pulses restores lows
      and costs the ranking.
    - Per person (Spearman with excess t<70, trainings 0–4): the gain's share is flat across people (+0.01..+0.07; about
      6 per SD in every quartile). The per-person excess tracks the coverage gap, ICE minus insulin generated minus field
      (−0.20..−0.26), mostly through generated insulin swinging more than the person's field insulin (+0.09..+0.30; top
      quarter +4.6 per SD, bottom +1.9) and people whose field insulin swings more (+0.11..+0.26). Direction not known:
      more variable generated glucose (253, excess CV +0.43) also draws more variable dosing.
    - A floored-people-only first pass (gamepc, arm fl runs) read ICE +50.7 vs insulin 48.2: that subset is not the cohort.

259. **The top quarter's extra insulin swing is Loop's automatic delivery, not the person's boluses: in the generator,
    automatic insulin rises with insulin activity where in the field it barely moves.** respsrc.py (runs/2026-12-01-ice-
    levels, simbox; field and mu trainings 0–4, the edits' 13-day pre windows). Each source's delivery convolved with Loop's
    exponential curve for the person's insulin, then 258's regression on each source's insulin effect over the next hour;
    the sources add to the total (rebuilt total 32 vs logged 35 per SD, mean activity ratio 1.00). Generated doses.json logs
    all automatic delivery as one 5-min volume per cycle, so automatic boluses and temp basal are counted together on both
    sides ("automatic"); boluses within 6 min of a person's bolus action count as the person's.
    - Pooled, per SD of insulin activity, mg/dL, median person: the person's boluses field 29.7, generated 26.4–28.4;
      automatic field +0.6 (automatic boluses +1.4, basal −0.8: Loop cuts basal while boluses act), generated +3.5–4.4.
      Delivery by source matches (automatic 0.58 vs 0.60 of TDD; the person's boluses 0.41 vs 0.33–0.35).
    - By quartile of excess t<70 (median person, mean over trainings), automatic field / generated: 2.4 / 3.0, 1.3 / 3.2,
      0.7 / 4.4, 1.6 / 6.2; the person's boluses 27.2 / 25.3, 27.8 / 28.4, 32.2 / 27.8, 32.7 / 29.1. The top quarter's
      +2.9 extra total swing is +4.6 automatic and −2.4 the person's.
    - Spearman with excess t<70, trainings 0–4: automatic gap +0.16, +0.16, +0.18, +0.27, +0.28; the person's-bolus gap
      +0.02, −0.13, −0.05, −0.15, −0.07. Delivered amounts by source do not track it (|ρ| ≤ 0.13).
    - Read: in the people with the most excess lows, generated Loop keeps adding automatic insulin while earlier boluses
      act, where the field's Loop holds back. This is the same controller and settings on both sides, so the difference is
      in what Loop sees: generated glucose, trend, carbs on board or insulin on board at those moments. Not yet shown which.
    - One person fails in the generated pass (AttributeError on the actions log) and is left out.

260. **Correction to 259: at the same glucose, trend and insulin on board, generated Loop gives the same automatic insulin
    after a person's bolus as the field's Loop. The dosing path is not the difference.** autostate.py (runs/2026-12-01-ice-
    levels, simbox; mu training 3, the edits' 13-day pre windows, clean mask both sides). Each 5-min cycle in the 90 min
    after a person's bolus: automatic delivery (× typical, TDD/24), glucose, 30-min trend, IOB (× typical); cells of glucose
    × trend × IOB bands with ≥ 20 cycles on both sides, generated minus field weighted by field cycles (all covered).
    - Top quarter of excess t<70: matched-state gap −0.04× typical (raw 0.49 generated vs 0.57 field); the rest +0.00
      (0.46 vs 0.46). By minutes since the bolus, top quarter field / generated: 0–30 0.61 / 0.56, 30–60 0.52 / 0.44, 60–90
      0.57 / 0.46.
    - State after the bolus, top quarter field / generated: glucose 145 / 138, trend +2.4 / −0.8, IOB 3.32 / 3.36: the
      generated glucose falls after a bolus where the field's still rises, at the same insulin on board.
    - So 259's automatic coefficient is not Loop adding insulin while boluses act. A regression on total insulin activity
      also counts automatic insulin's own part of that activity: in the generated top quarter more of the high-activity
      moments come from automatic dosing away from the person's boluses (Loop answering rises nobody bolused for) and
      fewer from boluses. To check: high-automatic episodes with no person bolus in the 2 h before, per day, and the lows
      after them, field vs generated, top quarter vs rest.

261. **In the top quarter, generated rises that nobody bolused for start lower and turn over sooner; a third of them end
    in a low against an eighth in the field. They make up about a third of that quarter's excess lows.** unbol.py
    (runs/2026-12-01-ice-levels, simbox job 601; mu training 3, the edits' 13-day pre windows, clean mask both sides).
    Episode: 30-min mean automatic delivery ≥ 2× typical (TDD/24), no person bolus in the prior 2 h, 2 h refractory; a
    low follows if glucose < 70 within 3 h. Per person per clean day, median person, field / generated:
    | | episodes / day | share ending in a low | lows after episodes / day | lows / day | lows with an episode in the prior 3 h |
    |---|---|---|---|---|---|
    | top quarter | 1.09 / 1.79 | 12% / 32% | 0.11 / 0.51 | 1.13 / 2.28 | 13% / 21% |
    | rest | 1.09 / 1.24 | 6% / 9% | 0.09 / 0.10 | 1.09 / 0.85 | 8% / 13% |
    - Episode start, top quarter field / generated (mean): glucose 161 / 140, 30-min rise +37 / +40, IOB 2.35 / 1.72×
      typical, automatic 2.37 / 2.65×; nadir in the next 3 h 108 / 83. The rest: 177 / 160, +41 / +37, nadir 120 / 113.
    - Per-person gap in episode rate tracks excess t<70: Spearman +0.34 (247 people). At 1.5× typical the same picture
      (share ending in a low 12% / 27% top, 8% / 8% rest; ρ +0.24).
    - Read: Loop answers these rises the same way on both sides (lesson 260). The generated ones in the top quarter start
      from lower glucose and do not carry on: glucose turns down while the automatic insulin is still acting, so the dose
      that matched the rise becomes a low. That accounts for about 0.4 of the 1.15 extra lows a day. Not yet shown whether
      the generated rise is shorter in ICE (a smaller or briefer unannounced meal) or the same ICE starting lower. Next: ICE
      over the 3 h after each episode start, field vs generated.

262. **Without the 1.25 plant gain the generator ranks settings edits worse on TIR and has more lows, not fewer. The gain
    stays until a training-side change replaces it.** Simbox job 602: mu with PATIENT_INSULIN_GAIN=1 (g1) against mu, the
    same five trainings, 341 edits (pre windows), 313 field windows / 247 people.
    | | mu (gain 1.25) | g1 (no gain) |
    |---|---|---|
    | per donor t<70 field inside gen p10–p90 | 62% (below 33%, above 5%) | 65% (below 34%, above 1%) |
    | pooled t<70 gen / field | 1.62 | 1.74 |
    | pooled t<54 gen / field | 4.54 | 4.50 |
    | TIR gen mean (field 77.9) | 77.9 | 77.0 |
    | median glucose bias, mean of trainings | −1.2 | −4.4 |
    - Edit ranking, Spearman with the field's change, all edits, by training 0–4: TIR mu +0.32 +0.29 +0.21 +0.26 +0.33,
      g1 +0.26 +0.26 +0.16 +0.23 +0.19 (lower on 5 of 5; 90% CI of the difference excludes 0 on trainings 0 and 4).
      Mean glucose lower on 4 of 5. t<70 mixed: g1 higher on 1, 3, 4, lower on 0, about equal on 2; beyond noise only
      for edits that cut insulin on training 4.
    - Size of the change, edits that cut insulin, mean TIR change: field −1.67 (drift removed), mu −1.80 to −2.13,
      g1 −1.27 to −1.53. Without the gain the generator under-answers a settings change.
    - Why lows rise without the gain: the gain multiplies insulin below the person's typical rate by 1.25 too, so the
      plant's glucose answers Loop's suspensions more strongly. Removing it removes that defense; the t<70 coverage gain
      to 65% comes from the generated spread moving up (above 5% → 1%), not from the bias closing (pooled 1.62 → 1.74).
    - Read: the gain is doing two jobs, a larger glucose answer to settings-driven insulin changes (ranking, change
      size) and a stronger answer to suspensions (lows). Neither is the cause of the top quarter's excess lows (L261).
      Next, on the training side: whether generated ICE rises when an edit adds insulin (same pre window and seed,
      before vs after settings), which would cancel part of the edit's effect and explain why a plant gain was needed.

263. **The top quarter's generated unbolused rises are not shorter in ICE. They start from lower glucose with less insulin
    on board, Loop then delivers more, and the low comes from insulin. The field's lows after such rises come from a drop
    in ICE instead.** unbolice.py (simbox job 606, the episodes of L261; mu training 3; ICE, glucose and insulin effect =
    isf_tdd × activity, generated with the plant gain; 15-min bins; median person, mean over that person's episodes).
    Top quarter, field / generated:
    | minutes from start | −60 | −15 | 0 | 30 | 60 | 90 | 120 | 165 |
    |---|---|---|---|---|---|---|---|---|
    | glucose | 112 / 101 | 142 / 122 | 161 / 146 | 160 / 160 | 148 / 148 | 143 / 133 | 142 / 122 | 135 / 116 |
    | ICE | 75 / 56 | 154 / 138 | 120 / 110 | 67 / 82 | 68 / 78 | 84 / 81 | 92 / 91 | 80 / 89 |
    | insulin effect | 82 / 68 | 65 / 51 | 63 / 49 | 80 / 77 | 93 / 103 | 96 / 111 | 92 / 103 | 83 / 90 |
    - ICE after the peak is as large or larger in the generated rises; the meal pulse stays at ~40 mg/dL/h for 3 h. The
      generated net (ICE − insulin effect) runs about −30 at 75–90 min against about −12 in the field.
    - Before the rise the generated top-quarter person sits ~10–20 mg/dL lower and Loop has cut insulin (effect 49–68 vs
      63–82). Starting with less on board, Loop delivers more into the rise (L261: 2.65 vs 2.37× typical).
    - Episodes that end in a low, top quarter: field ICE falls to ~7 at 30 min and recovers by 2 h (an ICE dip with glucose
      from 145); generated ICE stays at 57–64 and the low comes from glucose starting at 130 and insulin. The rest of the
      cohort shows the same contrast (field ICE ~9 at 30 min; generated 61).
    - Part of the generated insulin excess at 60–120 min is the plant gain (ramp ~1.2 at these glucose levels); rough
      estimate, not separated here: about half of the ~10–15 mg/dL/h gap.
    - Read: the episode itself is reproduced; what differs is the state it starts from (lower glucose, less insulin) and
      Loop's larger answer from that state. This points back at the generated top quarter's lower glucose level between
      meals (L249–L257), not at the rise. The field's ICE dip after rises is a separate feature the generator lacks.

264. **For edits that add insulin, generated Loop delivers about twice the field's extra insulin and glucose falls less;
    the generated background ICE rises to absorb it. This is a learned reaction in the generator, and it is what the
    plant gain has been offsetting.** editins.py (simbox job 611; 341 holdout edits; field = post 14 d − pre 13 d on clean
    steps; generated = pre window, after − before settings, same seed, mean over five trainings; insulin effect = isf_tdd ×
    activity, mu with the plant gain). Edits grouped by the sign of their insulin change in mu.
    | | Δ insulin effect | Δ ICE | Δ mean glucose | Δ TIR | glucose per unit insulin | ICE per mg/dL glucose |
    |---|---|---|---|---|---|---|
    | more, field | +1.86 | +1.19 | −7.05 | +2.98 | −3.8 | −0.17 |
    | more, mu | +4.01 | +3.92 | −5.74 | +1.90 | −1.4 | −0.68 |
    | more, g1 | +3.80 | +3.68 | −4.78 | +1.32 | −1.3 | −0.77 |
    | less, field | −2.59 | −2.16 | +4.01 | −0.84 | −1.5 | −0.54 |
    | less, mu | −3.19 | −3.11 | +4.90 | −1.89 | −1.5 | −0.63 |
    | less, g1 | −3.05 | −2.99 | +4.19 | −1.36 | −1.4 | −0.71 |
    - Over two weeks mean ICE equals mean insulin effect up to the glucose drift, on both sides, so job 607's slope of 0.98
      (ΔICE on Δinsulin) was an identity and says nothing. The informative part is the split: how much glucose moves for
      the insulin delivered.
    - Training 3, same seed: the generated ΔICE for insulin-adding edits is +1.1 meal pulse and +3.4 background (ge and
      slow are off in mu). The background stream, which is conditioned on glucose / IOB / ICE history, answers lower
      glucose and more insulin with more ICE; Loop then delivers more, and the edit's glucose effect is diluted.
    - Field caveat: post − pre includes drift and regression after the edit (people edit after a bad stretch), not
      removed here. The field "less" side matches the generator; only the "more" side differs, by 4× in ICE per mg/dL.
    - Per-edit Spearman of generated with field change (training mean): Δinsulin +0.25 / +0.23, Δglucose +0.45 / +0.42,
      ΔTIR +0.25 / +0.19 (mu / g1).
    - Drift-free version: the edit's direction (set by its settings alone, read from mu) as the instrument, more − less
      edits, so drift common to both cancels; 90% CI by bootstrap over edits. ICE per mg/dL of mean glucose: field −0.30
      [−0.54, −0.12], mu −0.66 [−0.76, −0.58], g1 −0.74 [−0.89, −0.63]. Insulin effect per mg/dL: field −0.40 [−0.67,
      −0.22], mu −0.68, g1 −0.76. Glucose difference more − less: field −11.1, mu −10.6, g1 −9.0. So the field moves
      glucose as far with about 60% of the insulin, and its ICE answers a lower level about half as strongly.
    - What in v3m21 can answer the level: the recurrent background path sees glucose (bg, bg_ok) and its own deviation
      from the exogenous baseline; the defense ramp reads projected glucose bg − iob_net, so it sees insulin directly. The
      exogenous baseline and the behavior heads (meal pulse +1.1 of the +3.9) see neither level nor pending insulin
      except through behavior inputs.
    - Read (hypothesis to test): the generator learned a correlation that runs the other way in the field (insulin follows
      rises), and in closed loop it acts as a cause. The training-side candidate is to cut that path: train the
      background stream without insulin-history inputs (keep glucose, entered carbs and boluses), five trainings, then
      judge ranking and t<70 coverage with gain 1.0 and 1.25.
265. **On real inputs the generator's background ICE answers a lower glucose level only weakly, but it carries about 73%
    of its own previous deviation into the next step, so in closed loop a sustained response grows about 3.7-fold. That
    amplified response explains about half of the closed-loop −0.66 per mg/dL and follows it across trainings; a
    near-constant ~0.3 per mg/dL is still unexplained.** levelsens.py / levelsens2.py (simbox jobs 612, 614), mu
    checkpoints, five trainings × 80 people, teacher-forced over the last 60 days, read over the last 28, per 10 mg/dL.
    | Training | defense | recurrent rest | bg-band calibration | meals/day | previous value +10 → next | amplified, per mg/dL | closed loop, per mg/dL |
    |---|---|---|---|---|---|---|---|
    | 0 | +0.61 | +0.05 | +0.28 | +0.08 | +7.52 | 0.29 | 0.60 |
    | 1 | +0.58 | +0.71 | +0.51 | +0.10 | +7.09 | 0.50 | 0.71 |
    | 2 | +0.61 | +0.23 | +0.40 | +0.03 | +7.12 | 0.33 | 0.72 |
    | 3 | +0.68 | +0.37 | +0.44 | +0.06 | +7.31 | 0.44 | 0.78 |
    | 4 | +0.63 | −0.06 | +0.56 | +0.14 | +7.44 | 0.28 | 0.53 |
    - Static arm "both": glucose input −10 and pending insulin (iob_net) +10 at every step, previous value kept real. The
      exogenous baseline does not move (it sees neither). About half the defense's +0.6 comes through pending insulin.
    - Persistence: the previous-value input +10 at every step (teacher-forced, so the recurrent state accumulates it)
      raises the next mean by 7.1–7.5, s = 0.71–0.75. In v3m21 that input is the previous draw minus the previous
      baseline, so it carries the previous step's defense and rest; with `PLANT_BGBAND_AFTER=1` the bg-band offset and
      the low kernels are added after the draw is fed back and are not amplified. Amplified = (defense + rest) / (1 − s)
      + bg-band, read as linear.
    - This is not double counting by construction: fit teacher-forced, the explicit defense is learned as about (1 − s)
      of the total, and the feedback restores the rest. Lesson 183 found the background's 15–60 min autocorrelation at
      the field's, so the amplifier itself is not shown to be wrong. The amplified total, 0.37 on average, sits inside
      the field's instrumented −0.30 [−0.54, −0.12] (264).
    - Closed loop per training is the instrumented ratio from 611 (more − less edits). The amplified ranking follows it
      (Spearman 0.7 over five), and the gap is 0.21–0.39 in every training.
    - Ruled out: the exogenous baseline does not respond to Loop's automatic insulin. Its bolus inputs are the person's
      own bolus decisions only.
    - Correction to 264: the behavior heads do see glucose and pending insulin (meal starts +0.03 to +0.14 a day per 10
      mg/dL in the "both" arm).
    - Next: the unexplained ~0.3 per mg/dL. Candidates are the meal pulse (+1.1 of +3.9 in 264) and the low-side terms
      that act only near lows (bg-band offsets, low kernels), which a uniform −10 shift on real data barely reaches.
      editpulse.py (job 618) splits the field's change after each edit into meal pulse and background, as 264 did for
      the generator.
266. **About 0.14 of the 0.36 per mg/dL excess is meals: after insulin-adding edits the generator starts +0.29 more meals a
    day at 90–140 mg/dL, where the field starts none. Below 90 and above 140 its meal response matches the field's. On real
    inputs meal starts answer pending insulin, not glucose.** editpulse.py and mealresp.py (simbox jobs 618, 621), 341 e
    edits, more − less by the edit's direction in mu, 90% bootstrap CI over edits; field labeled meals and pulses from the
    training labels (dataset_v3m3.build), generated from the pre-window runs of the five mu trainings.
    | more − less | field | mu |
    |---|---|---|
    | total ICE, mg/dL/h | +3.20 [1.52, 5.05] | +7.04 |
    | meal pulse | +0.37 [−0.66, 1.37] | +1.77 |
    | background | +2.83 [1.34, 4.19] | +5.27 |
    | meal starts/day, all | +0.12 [−0.07, 0.34] | +0.29 |
    | starts at < 90 / 90–140 / ≥ 140 | +0.44 / +0.04 / −0.37 | +0.38 / +0.29 / −0.39 |
    | grams/day, all | +3.0 [−3.2, 8.9] | +12.0 |
    | grams at < 90 / 90–140 / ≥ 140 | +14.1 / −0.9 / −11.3 | +12.2 / +9.4 / −9.5 |
    - Per mg/dL of the ~11 mg/dL glucose difference: meal pulse field 0.03, mu 0.17; background field 0.26 [0.12, 0.38],
      mu 0.50. Of mu's background 0.50, about 0.37 is the compounded static response of 265; ~0.13 is left (low side).
    - The field's shifts below 90 and above 140 are where its time moves, so most of its band change is relabeling;
      its total starts barely move. The generator's total rises, all of it at 90–140.
    - Teacher-forced on real inputs (612 arms), meal starts/day per 10 mg/dL: pending insulin +10 → +0.05 to +0.10 in
      all five trainings; glucose −10 → −0.07 to +0.05, mixed sign. In the field, pending insulin rises before labeled
      onsets (pre-boluses, and Loop already dosing a rise the labeler dates later), so the behavior path can learn
      "pending insulin → a meal is coming". In closed loop Loop's extra insulin then calls up meals. This is the causal-
      direction failure of 155/157 on the meal heads, not the background.
    - Lesson 157 removed iob_net everywhere and meals grew (the background could no longer tell a bolused meal); the
      behavior path still has the person's own boluses (bolus, since_bolus, bolus_3h) and entered carbs.
    - Test-time check first (job 622): iob_net hidden from the behavior path only (plant PLANT_BEH_IOBNET_SCALE=0, frozen
      tree ice-mu-bi on the simbox), five trainings, gain 1.25. If the extra 90–140 meals go and ranking holds, retrain with
      iob_net in the behavior path's drop list (training side), five trainings.
267. **Hiding pending insulin from the behavior path at test time removes about a third of the extra meal pulse but
    only 0.05 of the 0.36 per mg/dL excess; the extra 90–140 meal starts mostly stay. Not worth a retrain on its own.**
    Simbox job 622: mu with iob_net zeroed in the behavior path only (plant PLANT_BEH_IOBNET_SCALE=0, frozen tree
    ice-mu-bi), five trainings, gain 1.25, 341 e edits, more − less by direction (editpulse.py, mealresp.py, ps_eval_k).
    | | field | mu | behavior path without iob_net |
    |---|---|---|---|
    | ICE per mg/dL, pooled | −0.29 | −0.66 | −0.61 |
    | ICE per mg/dL, trainings 0–4 | | −0.60 −0.71 −0.72 −0.78 −0.53 | −0.54 −0.63 −0.67 −0.75 −0.48 |
    | meal pulse, mg/dL/h | +0.37 | +1.77 | +1.12 |
    | meal starts/day, all / 90–140 | +0.12 / +0.04 | +0.29 / +0.29 | +0.22 / +0.26 |
    | meal grams/day, all / 90–140 | +3.0 / −0.9 | +12.0 / +9.4 | +7.5 / +7.7 |
    - Ranking (per-edit r against mu, five trainings): TIR all −0.01, +0.02, +0.04, +0.02, −0.06; t<70 all +0.03, −0.06,
      +0.02, +0.01, +0.01. Within training noise.
    - Level gets worse, as expected when an input the calibrations were fit with is hidden: pooled t<70 1.62 → 1.80× the
      field, per-donor t<70 coverage 62% → 55%, mean glucose −2.3 mg/dL.
    - Reading: the meal heads' read of pending insulin carries part of the meal excess, but most of the extra 90–140
      starts come from elsewhere. Candidates: the meal-state calibration (calib_meal_state, meal-start offsets per glucose
      band × trend, fit after training) and the glucose inputs. The bigger shares are still the compounded background
      response (265) and the ~0.13 low-side part.
268. **Registered before running (2026-12-07): mu against two field targets of the edit anatomy.** Targets from
    runs/2026-12-06-edit-anatomy (analyze.py section 3, 436 edits, field days 1–14 against the 13 days before):
    (a) delivered insulin, slope of Δ log TDD on the settings' implied change dI = Δlog basal − Δlog ISF − Δlog CR:
    field 0.14 (basal 0.18, CR 0.17, ISF 0.10); (b) manual boluses per day, drift-adjusted: −0.78 after insulin-adding
    edits, +0.73 after insulin-cutting ones. Generator side (gentdd.py): the five mu trainings and g1, pre window, after −
    before settings, same seed; delivered insulin as Δ log of mean absorbed insulin (no plant gain; over 13 days absorbed ≈
    delivered); manual boluses = the generated person's bolus actions per day. Field recomputed on the same 341 e edits.
    - Predictions: (a) mu slope well above 0.14, about 2× (Loop delivers 2.2× the field's extra insulin, 264); g1 similar.
      (b) the generated person's bolus count should move little: before and after share the seed and the behavior path
      sees only glucose, insulin and its own actions, so a fall like the field's would have to come from state.
    - Read: if (a) holds and (b) does not, the field's insulin response is partly behavior (people bolus less after
      adding insulin) that the generator lacks, so its extra delivery is in part a missing behavioral response, not
      only the push-back. Which behavior inputs carry it is the next cause.
    - **Result (gentdd.py, run directly on the simbox, 339 e edits with runs):**
      | | field, all anatomy edits | field, same e edits | mu (trainings 0–4) | g1 |
      |---|---|---|---|---|
      | slope d log TDD on dI | 0.14 (n 515) | 0.16 | 0.23 (0.22–0.24) | 0.26 |
      | basal / ISF / CR edits | | 0.18 / 0.12 / 0.21 | 0.22 / 0.20 / 0.30 | 0.25 / 0.23 / 0.33 |
      | delivered U/day, adding edits | | +0.75 (pre 42.0) | +2.08 (pre 38.5) | +2.38 |
      | delivered U/day, cutting edits | | −1.55 (pre 39.5) | −1.53 (pre 36.9) | −1.71 |
      | manual boluses/day, adding | | −0.66 adj (−0.62 raw; pre 8.2) | −0.26 (pre 7.2) | −0.20 |
      | manual boluses/day, cutting | | +0.91 adj (+1.04 raw; pre 6.7) | +0.25 (pre 6.3) | +0.19 |
    - (a) held in direction but not size: the slope is 1.4–1.6× the field's, not 2×. The excess is one-sided: on
      insulin-cutting edits generated delivery matches the field's (−1.53 vs −1.55 U/day); on insulin-adding edits it is
      2.8× (+2.08 vs +0.75). By kind the largest relative excess is ISF edits (0.20 vs 0.12). The plant gain lowers
      the slope (mu 0.23 vs g1 0.26).
    - (b) did not hold as predicted: the generated person does change bolus count in the field's direction, but by about
      a third of the field's response (−0.26 vs −0.66 after adding, +0.25 vs +0.91 after cutting). Same seed in both arms,
      so this comes from state (glucose, insulin) through the behavior path.
    - Count is not units: on the same field edits manual bolus units rose slightly after adding edits (+0.4 U/day on
      clean time, editdeliv.py) while the count fell, so the missing bolus response does not by itself carry the 1.3
      U/day excess. The field's +0.75 is spread across basal (+0.3), automatic (+0.2) and manual (+0.4); the generator's
      extra is mostly Loop's automatic delivery (259/260).
    - Next: the excess is on the insulin-adding side only, where generated Loop adds automatic insulin that the field's
      Loop does not. Compare automatic, basal and manual units per side for mu, from the runs' doses.json.
269. **The generator's extra insulin after insulin-adding edits is about 1.0 U/day of Loop's automatic delivery and 0.4
    U/day of the person's manual boluses; after insulin-cutting edits both are close to the field's.** gendose.py
    (simbox, 341 e edits; field from step records, all time, 14 d after − 13 d before; mu pre window, after − before
    settings, five trainings; Loop automatic = basal incl. temps + automatic boluses, because the generated dose records
    file most automatic delivery as basal; manual = a bolus within 6 min after a person bolus action). U/day, 90%
    bootstrap CI over edits:
    | | Loop automatic, adding | manual, adding | Loop automatic, cutting | manual, cutting |
    |---|---|---|---|---|
    | field | +0.62 [0.11, 1.11] (pre 23.0) | +0.06 [−0.51, 0.58] (pre 17.7) | −0.72 [−1.62, 0.11] | −0.41 [−1.14, 0.43] |
    | mu | +1.58 [1.32, 1.86] (pre 24.1) | +0.45 [0.31, 0.61] (pre 13.9) | −1.17 [−1.35, −0.99] | −0.36 [−0.51, −0.21] |
    - Every training agrees within 0.15 on the automatic change (+1.45 to +1.67 basal-side) and 0.13 on manual.
    - Manual: the generated person keeps bolusing at its usual rate, and a ratio bolus scales with the new settings, so
      manual units rise. Field people bolus less often after an insulin-adding edit (268: −0.66/day vs −0.26) and their
      manual units stay flat. That is about 0.4 of the 1.35 U/day excess, a behavior the generator lacks.
    - Automatic: about 1.0 U/day is generated Loop fighting the generated person's rising ICE, the push-back of 264/265.
    - Generated people also give about 3.8 U/day fewer manual units at baseline (13.9 vs 17.7) with about the same
      automatic, a level gap noted here, not chased.
270. **Registered before running (2026-12-07): cut pending insulin from the defense ramp at test time, aimed at the ~1.0
    U/day automatic push-back of 269.** In v3m21 the recurrent background path drops iob_net (ICE_DROP since v3m12), so
    pending insulin reaches background ICE only through the defense ramp, which reads projected glucose bg − iob_net
    (265: about half the defense's +0.6 per 10 mg/dL comes that way, amplified ~3.7× by the 73% carry-over). Job 622
    took it out of the behavior path; this arm takes it out of the defense only (plant PLANT_DEF_IOBNET_SCALE=0, frozen
    tree ice-mu-di; mu checkpoints, gain 1.25, five trainings, 337 e edits). The carry-over itself is left alone:
    cutting it with PLANT_FB_LAMBDA collapsed the draws' spread (106) and 183 found it at the field's.
    Scored on: (a) slope of d log TDD on implied dI (field 0.16 on these edits, mu 0.23); (b) Loop automatic and manual
    U/day after insulin-adding edits (field +0.62 / +0.06, mu +1.58 / +0.45); (c) ICE per mg/dL, more − less (field 0.30,
    mu 0.66); (d) Δt<70 and ΔTIR on insulin-adding and insulin-cutting edits and per-edit ranking against mu (ps_eval_k);
    (e) the tier-3 scorecard (t<70 inside p10–p90, mu 62%).
    Expected: (a) 0.19–0.22, (b) automatic +1.2 to +1.4, (c) 0.50–0.60. The defense then no longer sees a bolus's insulin
    coming, so lows rise: pooled t<70 above mu's 1.62× and coverage below 62%, as in 145's level drop when iob_net was
    hidden everywhere. If (a) reaches ≤0.20 in at least four trainings with ranking held, the training-side change to test
    is a defense ramp on glucose alone (or net of entered carbs on board), retrained five times; if (a) barely moves, the
    pending-insulin link is not the push-back and the carry-over is next.
    **Result (simbox job 625, editins_di.py; gendose/editpulse labels "mu" in the log are the di arm).** Pending insulin in the
    defense carries about half of the push-back, and the ICE response to a lower glucose level drops to about the field's,
    but removing it at test time lowers the person's whole glucose level, so lows are far too many and the low-side
    response to an edit doubles. Passes the registered rule (slope ≤0.20 in every training, ranking held).
    | | field | mu | di |
    |---|---|---|---|
    | (a) slope of d log TDD on dI (by training) | 0.16 | 0.23 (0.22–0.24) | 0.19 (0.17–0.20) |
    | ... ISF / basal / CR edits | 0.12 / 0.18 / 0.21 | 0.20 / 0.22 / 0.30 | 0.16 / 0.20 / 0.22 |
    | (b) Loop automatic, adding edits, U/day | +0.62 | +1.58 | +1.23 |
    | (b) manual, adding edits, U/day | +0.06 | +0.45 | +0.27 |
    | (c) ICE per mg/dL, more − less | 0.29 | 0.66 | 0.37 (0.27–0.44) |
    | meal pulse, more − less, mg/dL/h | +0.37 | +1.77 | +1.77 |
    | adding edits: Δ insulin effect / Δ mean glucose | +1.86 / −7.05 | +4.01 / −5.74 | +2.85 / −7.08 |
    | adding edits: ΔTIR / Δt<70 | +2.98 / +0.60 | +1.90 / +0.74 | +1.60 / +1.44 |
    | cutting edits: ΔTIR / Δt<70 | −0.84 / −0.79 | −1.89 / −0.72 | −1.43 / −1.41 |
    | (e) t<70 inside p10–p90 / pooled gen÷field | | 62% / 1.62 | 33% / 2.87 |
    | own-settings mean glucose bias by training | | −0.5 to −3.2 | −6.4 to −10.0 |
    - di − mu on adding edits: ΔTIR −0.30 [−0.46, −0.13], Δt<70 +0.70 [+0.57, +0.84]; cutting edits mirror it. Every
      training agrees (Δt<70 on adding edits +1.24 to +1.68).
    - Ranking (ps_eval_k vs mu, five trainings) within noise on TIR, t<70 and mean. Per-edit Spearman with the field: TIR
      0.21 vs 0.25, t<70 0.35 vs 0.28, mean glucose 0.48 vs 0.45.
    - The glucose fall on adding edits is now the field's (−7.1) for 1.5× the field's insulin (mu 2.2×). The rest of the
      excess sits in the meal pulse (unchanged, behavior path; 622 cut a third of it) and in the carry-over.
    - Reading: the trained network was fit with the defense seeing pending insulin. Hiding it at test time removes that
      part of the defense from every step, not only from the response to an edit, so the level falls by 5–7 mg/dL, as in
      145. A lower level puts more of each fall below 70, which is why Δt<70 doubles while ΔTIR shrinks. The
      response result is a reason to retrain, but the absolute numbers say nothing about a retrained model.
    - Next, per the rule: retrain with the defense reading glucose alone (pending insulin kept in the behavior path, where
      157 showed meals need it), five trainings through the mu chain; judge (a)–(e) at gain 1.25 and 1.0. Risk from 157:
      the network may find another route to the same push-back.
271. **Registered before running (2026-12-07): retrain with the defense ramp reading glucose alone (arm dn).** From
    270: at test time, pending insulin in the defense carries about half the push-back, but hiding it from a network
    trained with it lowers the whole level. Training-side version: the oc recipe (chain_cob.sh) with the defense's
    projected glucose = bg instead of bg − iob_net (model_v3m DEF_NOIOB=1, frozen tree ~/frozen/ice-dn on gamepc =
    ice-cobt + that switch; run dir runs/2026-12-07-ice-defbg/). Pending insulin stays in the behavior path, where 157
    showed meals need it, so this is not 157's retrain (iob_net hidden everywhere).
    Stage 1 (this entry): trainings 0 and 1 through the oc chain and the e-pool enrollment and change test (pool_dn.sh),
    against oc0–4 at the same stage (runs_v32oc{S}TcB2FGUCGLBGGSKaLKEL_v32st_noslow_e), no plant gain, as in 157/158.
    Scored on: (a) TDD slope on dI; (b) Loop automatic and manual U/day after insulin-adding edits; (c) ICE per mg/dL;
    (d) ΔTIR / Δt<70 by direction and per-edit ranking against oc; (e) own-settings level and absolute t<70 against the
    field. Expected if the defense's pending-insulin link is the cause: (a) and (c) move as in 270 (slope about 0.04
    lower than oc, ICE per mg/dL down by a third or more) with the level within 2 mg/dL of oc, because training refits the
    defense to the level. 157's risk: the network finds another route and (a)/(c) do not move. Go on to stage 2 (five
    trainings through the mu stages: pss q9, lki, per-person meal hours, gain 1.25 and 1.0) only if (a) and (c) move
    beyond oc's training spread with the level and ranking held.
    **Result (2026-12-09, gamepc, scored in runs/2026-12-09-ice-l271score/): stage 1 fails its rule; no stage 2.** dn0–1
    against oc0–4, same EL stage, no gain, 337 e edits:

    | | field | oc (5 trainings) | dn (2 trainings) |
    |---|---|---|---|
    | (a) TDD slope on dI, by training | 0.16 | 0.24 0.27 0.27 0.26 0.23 | 0.23 0.22 |
    | ISF / basal / CR edits | 0.12 / 0.18 / 0.21 | 0.23 / 0.26 / 0.28 | 0.20 / 0.23 / 0.24 |
    | (b) adding edits: delivered U/day (basal incl. automatic temps / manual) | +0.69 | +2.13 (1.67 / 0.42) | +1.79 (1.48 / 0.28) |
    | (c) ICE per mg/dL, by training | 0.29 | 0.62 0.77 0.74 0.64 0.45 | 0.50 0.46 |
    | meal pulse, more − less | +0.37 | +1.80 | +1.82 |
    | adding: ΔTIR / Δt<70 | +2.98 / +0.60 | +1.82 / +0.73 | +1.91 / +1.16 |
    | cutting: ΔTIR / Δt<70 | −0.84 / −0.79 | −1.74 / −0.66 | −1.59 / −1.04 |
    | (e) own-settings mean glucose / TIR bias | | +4.6 / −5.1 | +5.1 / −6.5 |
    | (e) t<70 inside p10–p90 / pooled gen÷field | | 46% / 1.72 | 36% / 2.03 |

    - (a) moved 0.03, to the bottom edge of oc's training range (0.23), not beyond it. (c) moved a quarter (0.63 → 0.48),
      inside oc's range (training 4 is 0.45). Mean glucose held (+0.5 mg/dL), but time below 70 rose: pooled ratio
      1.72 → 2.03, coverage 46% → 36%, t<54 4.6× → 6.0×.
    - Ranking held: per-edit Spearman TIR 0.23 vs 0.27, t<70 0.36 vs 0.29, mean glucose 0.48 vs 0.45; ps_eval_k
      differences straddle zero on TIR and mean glucose in both trainings, t<70 better in training 0 (+0.04..+0.22).
    - The lows response got worse, not better: Δt<70 grows by half in both directions (adding +1.16 vs field +0.60;
      cutting −1.04 vs −0.79), as in 270 at test time. A defense that only reads glucose starts later on a fall that
      pending insulin would have predicted, so more of each fall crosses 70 even with the level held.
    - Reading: the pending-insulin link in the defense carries part of the push-back, but it is also how the generated
      person heads off insulin-driven lows. Removing it trades push-back for lows, at training time as at test time. The
      push-back left (slope 0.22, ICE 0.48 per mg/dL) sits in the carry-over (265) and the meal pulse, which dn leaves
      as it was. Not kept. Next target: the carry-over and the meal pulse, with the defense's insulin link kept.
272. **The generator on the shared change scoreboard (TIDEPOOL-221, 2026-12-10, measurement for replay).** These are
    replay's 82 pilot edits and 41 switches (change_scoreboard.py). The generator's change runs cover 66 of the 123
    events: oc LK stage, five trainings, no gain, both windows averaged, in-sample. The cells give the coefficient of the
    field change on the predicted change (1 = right-sized), generator vs replay v3 on the same events.
    - Edits (37): t<70 0.63 vs 0.58; mean 0.67 vs 0.41; p25 0.66 vs 0.31; p2 0.05 vs 0.15.
    - Switches (29): t<70 0.13 vs 0.08; TIR 1.30 vs 1.42.
    - Neither model beats predicting no change on t<70 for switches. Both predict t<70 rising with autobolus, while the
      field falls slightly.
    - Reading: on edits the generator sizes the middle of the distribution better than replay and the low tail about
      the same, with wide intervals. 152's 1.35 low-side coefficient does not carry to quantiles on this event set.
      Strategy switches are the weak spot for both. The table is on TIDEPOOL-221; scripts and predictions are in
      runs/2026-12-10-ice-scoreboard/ on gamepc.
273. **Registered before running (2026-12-10): mu with the meal-state calibration off at test time, aimed at the extra
    90–140 meal starts after insulin-adding edits (266/267).** calib_meal_state adds a meal-start logit offset per
    glucose band × trend, fit teacher-forced after training (183). In all five mu checkpoints it raises starts while
    glucose falls at 90–140 (+0.2 to +0.6) and lowers them while it rises (−0.5 to −0.95). An insulin-adding edit puts the
    generated person in the falling cells more often, so the offset can call up meals the field does not start (field
    +0.04/day at 90–140, mu +0.29; 267 showed pending insulin in the behavior path carries little of it). Arm nms:
    plant `PLANT_NO_MEAL_STATE=1` (frozen ice-mu + that switch), five trainings, gain 1.25, 337 e edits, simbox, scored as
    270 (editpulse, mealresp, gentdd, gendose, ps_eval_k, scorecard).
    Expected if the calibration is the cause: meal starts at 90–140, more − less, fall from +0.29 toward the field's +0.04;
    the meal pulse from +1.77 toward +0.37; ICE per mg/dL down about 0.1. The level moves too, since the offset acts on
    every falling step: fewer meals on falls means deeper falls, so t<70 rises unless rising-cell starts fall as much.
    This is a diagnostic, not a candidate for keeping: if it holds, the training-side change is to fit the meal-start
    response to glucose state inside training (or drop the per-cell table and refit the starts rate), not to switch the
    table off.
274. **Derived files rebuilt from replay's v35 pools (2026-12-10): ice_e35 and ice_x35 match v32 closely.** Steps, persons
    and meal labels (labeler 21b2c3c, as v32) from runs/2026-12-10-ice-v35rebuild/rebuild.sh, on the Mac. Side tables
    (time zones, site events, Loop IOB, bolus decisions) are Databricks pulls reused from v32: the per-day time zone
    agrees with v35's utcOffsetTimeline on 59,419 of 59,453 e-pool days. e: 478/478 donors, TDD equal (1 donor moves
    > 5%), clean fraction +0.017 on average (66 donors move > 5%), meal count ratio median 1.00 (12 of 477 outside
    0.9–1.1). x: 452/452 built, 445 with meal labels, same pattern (clean fraction +0.012, 18 of 444 meal counts outside
    0.9–1.1). The v32 checkpoints stay valid on v35 inputs; the next training or enrollment uses v35.
    **Result (simbox jobs 663/664; the scorers' "mu"/"di" labels are the nms arm): the meal-state calibration is not the
    cause. Nothing in the response moves.**
    | | field | mu | nms |
    |---|---|---|---|
    | meal starts/day more − less, all / 90–140 | +0.12 / +0.04 | +0.29 / +0.29 | +0.30 / +0.30 |
    | meal grams/day more − less, 90–140 | −0.9 | +9.4 | +9.3 |
    | meal pulse, more − less, mg/dL/h | +0.37 | +1.77 | +1.79 |
    | ICE per mg/dL, by training | 0.29 | 0.60 0.71 0.72 0.78 0.53 | 0.61 0.69 0.71 0.69 0.53 |
    | TDD slope on dI | 0.16 | 0.23 | 0.23 |
    | adding edits: Loop automatic / manual U/day | +0.62 / +0.06 | +1.58 / +0.45 | +1.57 / +0.49 |
    | t<70 inside p10–p90 / pooled gen÷field | | 62% / 1.62 | 63% / 1.64 |
    | own-settings mean glucose bias, by training | | −2.0 to −0.5 | −2.2 to +0.9 |
    - Ranking (ps_eval_k vs mu) within noise; t<70 slightly better in 3 of 5 trainings, TIR slightly worse in training 4.
    - Reading: the per-cell table shifts the level by about 1 mg/dL and nothing else. The extra 90–140 starts after
      insulin-adding edits come from the network's own meal head, not from a calibration on top of it, and 267 showed
      little of it runs through pending insulin. What is left for the meal head is its glucose and recent-ICE inputs.
      The meal excess (~0.14 of the 0.36 per mg/dL) is therefore a training-side target: what the meal-start head
      learns from glucose falling at 90–140, which in the field is confounded with pre-boluses and with Loop already
      dosing a rise that the labeler dates later (266).
275. **Registered before running (2026-12-10): which input makes the meal-start head start more meals at 90–140?**
    273 put the extra starts in the network's meal head. Teacher-forced on real inputs (mealsens.py, levelsens2's
    setup: five mu checkpoints, 80 people, last 28 of 60 days), expected meal starts/day by the step's real glucose band
    under: glucose −10 (bg and its 30-min extrapolation), falling 0.5 mg/dL/min faster (trend and extrapolation),
    pending insulin +10. In closed loop an insulin-adding edit lowers mean glucose about 11 mg/dL and makes falls
    steeper. Expected: the trend arm dominates at 90–140 (one-person smoke test: +0.48/day at 90–140 vs +0.06 for
    glucose −10, +0.03 for pending insulin). If so, the training-side change is the meal head's view of the glucose
    trend above 90: in the field a labeled start often follows a fall that a pre-bolus or Loop's own dosing caused,
    or a trough the labeler dates the meal from (comment on v3m10), so the head learns "falling → meal" without the
    falls causing the meals. Candidate: hide trend and extrapolation from the meal head above 90 mg/dL (rescue
    behavior below 90 kept), retrained through the mu chain.
    **Result (simbox job 665, mealsens_sum.py): the glucose trend drives it, in all five trainings.** Change in expected
    meal starts/day against real inputs, 80 people per training (real level 3.4–4.3 starts/day):
    | training | glucose −10, all / 90–140 | falling 0.5 mg/dL/min faster, all / <90 / 90–140 / ≥140 | pending insulin +10, all |
    |---|---|---|---|
    | 0 | +0.12 / +0.05 | +1.01 / +0.14 / +0.48 / +0.39 | +0.05 |
    | 1 | +0.18 / +0.08 | +1.37 / +0.17 / +0.62 / +0.58 | +0.09 |
    | 2 | +0.15 / +0.07 | +1.65 / +0.21 / +0.75 / +0.69 | +0.10 |
    | 3 | +0.13 / +0.06 | +1.28 / +0.15 / +0.59 / +0.53 | +0.08 |
    | 4 | +0.15 / +0.07 | +1.10 / +0.14 / +0.49 / +0.47 | +0.09 |
    - A steeper fall adds 30–40% more meal starts, nearly all above 90 mg/dL; the level and pending insulin add a tenth
      of that. The shift is applied at every step, so these are sensitivities, not the closed-loop effect of an edit.
    - Training 2, the largest trend response, also has the largest meal pulse in 264/273; training 0 the smallest
      response here and a mid pulse, so the order only partly follows.
    - Reading: the meal head treats a fall above 90 as the cue for a meal. That fits how starts are labeled (a meal
      pulse is placed at the trough before the rise, and pre-boluses and Loop's own dosing make the glucose fall
      before eating), not a causal response: in the field, an insulin-adding edit makes falls more common and meal
      starts at 90–140 do not rise (+0.04/day, 266). Next: register the retrain that hides the glucose trend (and the
      30-min extrapolation) from the behavior path above 90 mg/dL, keeping it below 90 for rescue behavior.
276. **Registered before running (2026-12-10): retrain with the behavior path blind to the glucose trend above 90 mg/dL
    (arm bt).** From 275: the meal head reads a steeper fall above 90 as a meal cue (+1.0 to +1.6 starts/day per 0.5
    mg/dL/min), and after insulin-adding edits that cue adds meals at 90–140 that the field does not start. Training-side
    change: model_v3m `BEH_TREND_HI=90`. In the behavior path's input, wherever glucose is at or above 90, bg_trend is
    zeroed and bg_pred30 is set to bg. Below 90 both are kept, so rescues and snacks on a fall toward a low are
    unchanged. heading_low and low30 are kept. The background and defense paths are untouched. Set in every process
    (training, calibrations, enrollment, plant), as DEF_NOIOB. The meal-state table (calibrate_meal_state) would put the
    trend back after training, so the arm runs with `PLANT_NO_MEAL_STATE=1`. Its comparator is the same base with the
    table off (273's nms on mu; for stage 1, oc0–1 EL replayed with the table off).
    Stage 1: trainings 0 and 1 through the oc chain and the e-pool enrollment and change test, no gain, as 271.
    Scored on: (a) meal starts and grams/day at 90–140, more − less (field +0.04 / −0.9, mu +0.29 / +9.4); (b) meal pulse
    (field +0.37, mu +1.77) and ICE per mg/dL (field 0.29); (c) TDD slope on dI (field 0.16) and Loop automatic U/day
    after insulin-adding edits; (d) ΔTIR / Δt<70 by direction and per-edit ranking; (e) own-settings level, absolute t<70
    and the shape of generated meal timing (starts/day overall and by band, on own settings, against the field labels).
    Expected if the trend cue is the cause: (a) falls to within the field's CI, (b) the pulse drops by at least half and
    ICE per mg/dL by about 0.1, with the overall meal rate held (the meal-rate calibration refits it). Risk: meals start
    at the wrong moments (no cue left above 90 but the clock, entries and boluses), seen as a worse meal-timing match or
    a larger post-meal excursion. Go to stage 2 (five trainings through the mu stages, gain 1.25) only if (a) and (b)
    move beyond oc's training spread with level and ranking held.

    **Result (2026-12-12): fails the rule; no stage 2.** Trainings bt0–1 against nms0–1 (oc0–1 EL, table off), 337 e
    edits, pre window, all four arms run on one host (the box, after the GPU stages on the PC). (a) Meal starts at
    90–140, more − less: bt +0.23/day vs nms +0.25 (field +0.04, 90% CI −0.07..+0.16); grams +7.3 vs +8.2 (field −0.9,
    CI −5.1..+2.8). Moves about a tenth of the way to the field, inside the field-excluded range. (b) Meal pulse more −
    less +1.56 vs +1.72 (field +0.37); by training +1.01 and +2.10 — the training spread is larger than the arm effect, so
    "halved" holds for one training only. ICE per mg/dL 0.58 vs 0.67 (the expected ~0.1 drop). (c) Delivered after
    adding edits: basal +1.62 vs +1.70 U/day, Loop automatic +0.04 vs +0.03 (field +0.47): unchanged. (d) Ranking worse
    in both trainings (ps_eval_k, arm − base): t<70 −0.04 (90% −0.13..+0.04) and −0.12 (−0.19..−0.05), TIR −0.06 and
    −0.06. (e) Own-settings level unchanged within training noise (TIR bias −4.6/−6.1 vs −6.2/−5.8); t<70 coverage 42% vs
    38% of donors (EL stage, no gain, so below mu's 62%).
    Reading: the trend cue above 90 is not what keeps meal starts high at 90–140 after insulin-adding edits. Teacher-
    forced, it moved starts (275), but in closed loop the other cues (clock, glucose level, pending insulin, entries)
    carry the same starts, and removing the cue costs ranking. The model's extra "more" response sits in the meal path,
    but not in this one input. Not adopted. Next on the training side: the staged body's low-only pull as a sweep
    0 / 0.1 / 0.2 / 0.4, registered separately. Runs: box runs/2026-10-13-ice-change
    runs_v32bt{0,1}…EL and runs_v32oc{0,1}…ELnms; scoring runs/2026-12-10-ice-behtrend/727.log.

277. **Registered before running (2026-12-13): a pull toward the person's own level, below it only (the staged
    body), strength sweep on mu.** The staged body gets t<70 +0.00 against mu's +0.77 from a pull
    below the person's mean glucose plus a CGM-triggered low response; its pull shrinks t<70 lifts to ~0.3× without
    reordering arms. L146's glucose effectiveness failed, but it was symmetric and absolute (60·SG·G). This one is
    one-sided and measured from the person's level. plant_v3 `PLANT_PULL_LO` / `PLANT_PULL_HI` (1/h): ICE +=
    lo·(ref − bg) below ref, hi·(ref − bg) above; ref = the person's mean field CGM before the rollout start (causal).
    Stage A (plant-only, a probe, not a candidate for adoption): mu (pssq9lki, gain 1.25 ramped, personal mealtimes and
    size by hour), PULL_LO 0.1 / 0.2 / 0.4, PULL_HI 0, trainings 0 and 1, 337 e edits, pre window, on the box against
    mu's own runs there. Scored as 273 (scorecard per-donor t<70 coverage and pooled ratio, TIR and mean bias,
    ps_eval_k ranking vs mu, editpulse/mealresp, gendose). Reading agreed with the staged-body harness: if the level falls first (t<70
    coverage up, pooled ratio down, ranking held), mu lacks counter-regulation; if the "more" side of the change
    contrast shrinks first while the level holds, the gap is in mu's disturbance, not the body.
    Go to stage B only if some strength raises per-donor t<70 coverage by ≥10 points over mu (62%) with TIR bias within
    ±1 of mu and ranking not worse beyond its 90% interval in either training. Stage B is the training-side version at
    that strength: the dataset adds the pull's term to the background ICE target (as GE_SG did), so the network learns
    the remainder and the plant adds the pull back. Trainings 0 and 1 through the mu chain. A plant-only pull on top of
    a network that already learned field counter-regulation counts it twice, so stage A sizes the effect and stage B
    is the test.

    **Result (2026-12-13): fails the bar; no stage B.** Trainings 0 and 1, 337 e edits, pre window, all on the box
    (runs 748, scoring 749 and 752). Per-donor t<70 coverage (field inside generated p10–p90, 245 donors): mu 51%,
    pull 0.1 53%, 0.2 46%, 0.4 36%. Mu's 51% here is the same scoring of the same runs as the arms, so it is the
    reference; the registered 62% came from a different scoring, and the bar fails against either. The pooled level
    moves as expected: gen/field t<70 1.58 → 1.27 → 1.05 → 0.74, t<54 4.36 → 3.36 → 2.68 → 1.78. TIR bias by training
    −0.05/−1.20 (mu), +0.66/−0.53, +1.00/−0.11, +1.42/+0.45 (0.4 is outside ±1). Mean glucose rises +1.5 / +3.6 at
    0.2 / 0.4. Ranking (ps_eval_k, arm − mu) holds at 0.1 and 0.2 in both trainings. All metrics are within the 90%
    interval of zero there: t<70 +0.02 / −0.06 at 0.1 and 0.00 / +0.01 at 0.2. At 0.4 t<70 ranking is worse: −0.06
    (−0.14..+0.01) and −0.18 (−0.35..−0.01). Change sizes move toward the field at 0.2. Mean t<70 change on "more"
    edits is +0.56 / +0.46 against mu's +0.90 / +0.57, with the field at +0.60. The t<54 change is +0.21 / +0.17 against
    +0.38 / +0.25, with the field at +0.09. The meal side does not move: meal starts at 90–140 more − less +0.34 (mu
    stage +0.36), and the pulse is +1.41–1.57 (field +0.37). Delivered basal after adding edits is +1.6 U/day at every
    strength (field +0.16).
    Reading: neither of the registered readings, cleanly. The level falls first, as for missing counter-regulation.
    But a pull of one strength for everyone, measured from each person's mean, does not put people in their own range:
    at 0.2 the field sits above the generated range for 35% of donors and below it for 20% (mu 9% / 40%). The low
    excess is not one missing restoring force at a common gain. It differs from person to person, and the pull
    overshoots the people mu already had right. The meal and basal contrasts are untouched, so the "more"-side excess
    in the change test is not the body. A pull calibrated per person was not tried. It would be a fitted gain per
    donor, close to the post-training gain hack Pete ruled out. Not adopted; plant_v3 keeps the switch, default off.
    Next: find what sets the per-person low level that mu gets wrong. Split the 245 donors by where the field sits
    against mu's range (below / inside / above). Compare their traits (announcing, strategy, low-response traits from
    the rescue model, TDD, mean glucose) to see which person-level input the network under-uses.

278. **Diagnostic (2026-12-13): what sets mu's per-donor low miss.** Measured on 749's scorecard: mu, trainings 0
    and 1, 3 seeds each, 313 pre windows, 245 donors. Field t<70 sits below mu's p10–p90 for 90 donors, inside it for
    137 and above it for 18. (1) The miss is low *frequency*. Per-donor gen − field t<70 tracks gen − field low
    episodes per day (Spearman 0.89; 0.92 at pull 0.2), barely tracks low duration (0.14) or time back to 90 (0.15),
    and does not track delivered insulin (0.03). Recovery is slow for everyone (time to 90 +13 min inside, +18 below),
    but that is not what separates the donors. (2) No field trait predicts it. Field mean, CV, TIR, low rate, recovery
    time, TDD and insulin at low crossing all have |ρ| ≤ 0.2 with the miss. (3) The miss belongs to the window, not
    the person. It agrees across trainings (0.61 per donor, 0.63 per window) but not across a donor's two windows
    (0.19, 57 donors). The field's own window-to-window t<70 is less stable than mu's (ρ 0.62 vs 0.83). Yet the miss
    does not follow the field window's deviation from the person's all-time level (−0.09). That deviation is also not
    persistent: the prior 30 days predict it at 0.08. So it is not slow drift that a fixed person vector misses. The
    generator makes window-specific lows from that window's own inputs (settings in force, start state, entered
    carbs and boluses). (4) Why the pull lost coverage while centering better: the median |field − gen median| fell
    from 1.02 to 0.87, but the restoring force narrowed the run-to-run p10–p90 from 2.45 to 1.56 points (within one
    training 1.46 to 0.88). With 6 runs per window, coverage is set as much by spread as by level.
    Next: find which window inputs drive mu's extra low episodes. Candidates are the settings' aggressiveness relative
    to the person's own typical settings, which ties to the change test's overstated t<70 response (+0.90 vs field
    +0.60 on "more" edits), and the start state. Count episode starts by trigger (post-bolus, overnight basal,
    post-exercise-like fall with no insulin) in gen vs field per window.

    **Low starts by context (2026-12-14, job 753; mu trainings 0/1, 3 seeds, 313 pre windows, field's clean mask).**
    A low start is the first reading below 70 after at least 30 min at or above 70. Starts per clean day:

    | Context | Field | Mu |
    |---|---|---|
    | Within 3 h of a manual bolus | 0.57 | 0.75 |
    | Other | 0.39 | 0.43 |
    | Night, 0–6 h, no bolus | 0.21 | 0.17 |
    | Total | 1.18 | 1.35 |

    The pooled excess is post-bolus. All three contexts carry the window-to-window miss: the per-window excess
    correlates with the total at 0.73 for post-bolus, 0.69 for other and 0.56 for night. At a post-bolus start mu
    has more insulin on board (median 3.46 vs 2.89 U) and a much larger ICE over the hour before (71 vs 44 mg/dL/h).
    Its meal arrives bigger and ends sooner than the bolus does, so the insulin tail outlasts it. This matches mu's
    over-strong meal pulse in the change contrast (L276: +1.6 vs field +0.37).
    **First change to make (named for the prediction scoreboard): the meal pulse's shape after a manual bolus.**
    Compare mu's generated meal duration and peak timing (actions peak_h / dur_h) with the field-labeled meals at the
    same entered grams and bolus. If mu's meals are shorter and peakier, the fix is on the training side. The meal-head
    target gets duration conditioned on the bolus and grams entered, so the meal and the insulin end together as they
    do in the field. Register before running.
    Prediction-scoreboard baseline (job 754, held-out e32 people, 80 people / 101 edits, trainings 0–4):
    - ΔTIR bias −0.68, r +0.24 [−0.06, +0.50].
    - Δt<70 bias +0.31, r +0.41 [+0.17, +0.60].
    - Low episodes per week: predicted +0.45, field −0.59.
    - Hourly RMSE 24.6 (field sd 25.4).

279. **Pre-check before registering the meal-duration change (2026-12-14): it is falsified, so the change is not
    run.** Same 313 pre windows; mu training 0 (and 1 for shape), before-settings runs; field = labeled meals with
    rescues excluded. Median duration and peak time, generated vs field, per size bin:

    | Size | Generated dur / peak, h | Field unannounced | Field announced |
    |---|---|---|---|
    | ≤15 g | 1.28 / 0.58 | 1.58 / 0.67 | 1.00 / 0.50 |
    | 15–30 g | 1.65 / 0.67 | 1.67 / 0.75 | 1.25 / 0.58 |
    | 30–50 g | 2.06 / 0.76 | 1.92 / 0.75 | 1.92 / 0.75 |
    | 50–80 g | 2.51 / 0.85 | 2.33 / 0.92 | 2.67 / 0.83 |
    | >80 g | 3.09 / 0.98 | 2.92 / 1.33 | 3.08 / 1.00 |

    Generated meals are neither shorter nor peakier than the field's at the same size. The L278 reading ("the meal
    ends before the insulin does") does not hold as a shape error.
    What does differ:
    - Meal rate: 7.2 meals/day generated vs 5.9 field.
    - Bolus vs recommendation: more frequent modest over-boluses. The ratio is >1.1 for 12.7% of generated boluses
      vs 7.4% of field boluses, but the field's over-boluses are larger (mean 4.8× vs 2.8× when >1.1), so the means
      are similar (1.20 vs 1.26).

    The larger ICE before a post-bolus low (71 vs 44 mg/dL/h) is therefore more meals plus the plant gain, not
    longer meals. The gain is 1.25, ramped over 90–160 mg/dL, which is exactly the band where post-bolus falls
    happen. Next: split the post-bolus excess between the gain and the meal rate. Rerun 753's low-start breakdown on
    the gain-1.0 mu arm (archived on the NAS, `…pssq9lkimuig1pB…`) against gain 1.25. If the gain carries it, the
    fix belongs in what the gain stands in for: the missing level response the base recipe added as a
    post-training gain (L241). That would be a training-side replacement for it, registered before running. The
    meal-rate excess (+23%) is the other candidate, and the L275/276 meal-start work already covers it.

    **Gain split (2026-12-14).** Same breakdown, same 336 windows, trainings 0/1. Mu at gain 1.0 (the archived
    `…muig1pB…` runs, extracted from the NAS) vs gain 1.25. Low starts per clean day:

    | Arm | Night | Other | Post-bolus | Total |
    |---|---|---|---|---|
    | Field | 0.21 | 0.40 | 0.57 | 1.18 |
    | Gain 1.0 | 0.27 | 0.56 | 0.69 | 1.52 |
    | Gain 1.25 | 0.17 | 0.43 | 0.75 | 1.35 |

    The gain is not the cause. At 1.25 it removes night and other lows and adds only +0.05/day after a bolus. Of
    the post-bolus excess of +0.18, +0.12 is already there at gain 1.0. So is the bigger ICE in the hour before
    those lows: 62 mg/dL/h at gain 1.0, against 71 at gain 1.25 and 44 in the field.
    What is left is the meal side. Mu makes 23% more meals, and each meal's surge before a post-bolus low is
    larger, while meal shape per gram matches the field. Next: test whether the extra meals and the extra
    post-bolus lows come from the same windows and hours. If they do, the fix is the meal-start hazard (the L275/276
    line, which lost the trend cue but not the rate), retrained with the rate held to the field's per person,
    registered first.
    **Meal count vs post-bolus lows, per window (340 windows, mu trainings 0/1).** Mu makes +1.26 meals/day over the
    field. Almost all of them are small: meals of 30 g or more are only +0.09/day. Entry-paired meals are +0.72/day.
    Across windows the meal-count excess hardly tracks the post-bolus low excess (Spearman 0.20; 0.19 for ≥30 g
    meals, 0.11 for entry-paired meals). So extra meals are not the main source either. Three causes are now ruled
    out: meal shape, the plant gain and meal count. Still open is the size of each bolus against what the meal
    actually delivers. Generated boluses run >1.1× the recommendation more often than the field's (12.7% vs 7.4%).
    Generated entered grams also sit closer to the true meal size than field entries do, so the recommendation
    itself is larger. Next: for each post-bolus low, compare bolus units ÷ (meal grams the plant delivered ÷ CR),
    generated vs field.
    **Bolus vs delivered meal (2026-12-14).** For each entry-paired meal of at least 10 g, I took the manual bolus
    within 60 min (generated: the actions' bolus matched to the delivered bolus in doses.json; field: the labeled
    meal's bolus_u) and divided it by the grams the meal delivered. Mu gives about 7% more insulin per gram
    (median person ×1.07, IQR 0.91–1.28; 61% of 266 people above the field). Per window this does not track the
    post-bolus low excess (Spearman −0.03). Windows where mu over-boluses by more than 15% have the same excess
    (0.16 vs 0.19/day).
    Four causes are now ruled out for the post-bolus excess: meal shape, the plant gain, meal count and bolus size.
    The excess is uniform, about +0.18/day in every kind of window, and the ICE in the hour before is higher at
    every gain (62–71 vs 44). Next: decompose that pre-low ICE in the rollout logs into its parts (`bgice`, `pulse`,
    `slow`, `cycle`, `ge`) around post-bolus starts, against the field ICE at its own post-bolus starts. That shows
    whether the meal or the background carries the extra rise before the fall.
    **Pre-low ICE decomposed (training 0, all windows).** Median ICE, mg/dL/h, before low starts:

    | | 60–120 min before (field / mu) | Last 60 min (field / mu) | Mu's last 60 min split | IOB at start (field / mu) |
    |---|---|---|---|---|
    | Post-bolus | 76 / 78 | 44 / 69 | background (`bgice`) 39, meal pulse 25, slow, cycle and ge ≈ 0 | 2.9 / 3.3 U |
    | Night | 42 / 43 | 16 / 17 | | |
    | Other | 52 / 54 | 18 / 28 | | |

    Mu matches the field until an hour before the low. Then the field's ICE tapers, while mu's stays high and must
    fall away abruptly at the low. Loop delivers against the late rise and the insulin stays on board when it ends.
    That is the post-bolus excess, and the "other" lows show it in smaller form. The background network carries more
    of the late ICE than the meal pulse does. Next: ICE profile from −180 to +60 min around each post-bolus start,
    generated vs field, split by part. If the background's tail is a cliff where the field tapers, the fix goes in
    the background head's training target or its low-glucose conditioning (the network sees glucose falling and
    should taper its rise), registered before running.
    **ICE profile around post-bolus low starts, and the cause (training 0).**

    | Minutes from the low start | −180 | −120 | −75 | −45 | −30 | −15 | 0 |
    |---|---|---|---|---|---|---|---|
    | Field ICE, mg/dL/h | 68 | 72 | 70 | 54 | 38 | 23 | 52 |
    | Mu ICE | 51 | 65 | 85 | 78 | 68 | 51 | 59 |
    | Mu background | 28 | 34 | 44 | 46 | 43 | 35 | 43 |
    | Mu meal pulse | 12 | 18 | 31 | 23 | 16 | 11 | 10 |

    The glucose paths match to within 2–6 mg/dL. In the field the rise is already under way 3 h before the low and
    tapers from about −60 min. In mu it builds after the bolus, peaks at −75 and falls later. Loop meets mu's late
    rise with more insulin (IOB at the start 3.3 vs 2.9 U), which is still on board when the rise ends.
    The timing behind it is bolus lead, meal onset minus bolus, for entry-paired meals:

    | Percentile | 10th | 25th | 50th | 75th | 90th |
    |---|---|---|---|---|---|
    | Field, min | −49 | −29 | +4 | +25 | +48 |
    | Mu, min | +1 | +7 | +19 | +37 | +50 |

    Field: 12,999 meals, labeled `bolus_lead_min` with the sign flipped. Mu: training 0, 37,309 meals. About 45% of
    field meal boluses come after the meal has begun; mu almost never boluses late. This is L116's gap seen from the
    outcome side: 49% of field announced meals are eaten first, 17% of generated ones. L116 showed a timing-only swap
    (PLANT_EATFIRST, the dial mu leaves at 0) makes lows worse, because eat-first meals differ in more than timing:
    they start lower, get a smaller entry and a smaller bolus, and peak later. The fix belongs on the training side
    in the meal-event structure, the subject of this card. Next, a diagnostic before any registration: why does
    training give 17% eat-first when the data holds 49%? Check how dataset_v3 assigns an entry to "starts a meal"
    (e_new) vs "joins a meal already begun" (the meal head's m_ann / m_entry path), and the teacher-forced shares of
    each against the labels.
    **Correction: bolus timing is not the cause (2026-12-14).** The bolus-lead table above compared different
    meals. The field side took every bolused meal, eat-first ones included. The mu side took only meals started by
    an entry, which are the pre-bolused kind by construction. Like for like (`bolus_lead_min` = bolus − onset;
    336 pre windows; mu at gain 1.0, trainings 0–1; generated bolus = the nearest bolus action from 120 min before
    to 60 min after onset):

    | Meals | Field: n, median, share bolused >5 min after onset | Mu: n, median, share |
    |---|---|---|
    | Started by an entry | 6,397, −19 min, 8% | 41,802, −11 min, 16% |
    | Eaten first, entry joins | 4,197, +27 min, 90% | (in the next row) |
    | Begun by the meal head | 2,353 unannounced, −9 min, 41% | 21,026, −5 min, 45% |
    | All | 12,947, −4 min, 41% | 62,828, −11 min, 26% |

    For entry-started meals, mu pre-boluses less than the field does, not more. The eat-first gap is real but
    smaller than L116's 17% vs 49%. Applying the training labels' rule (dataset_v3m3) to field entries gives, per
    day: 6.0 entries, of which 2.3 start a labeled pulse, 1.1 have no pulse, 0.9 join a meal already eaten (eat-first)
    and 1.7 are second entries. Mu gives 5.5 entries, of which 3.6 start a meal and 0.6 join one begun by the meal
    head. On the edit windows the field has 1.0 eat-first meals per day and mu 0.6. Mu turns roughly 0.3 a day of
    eat-first meals into entry-started ones.
    That deficit does not track the post-bolus low excess. Across 334 windows, Spearman 0.01. Splitting the windows
    by the size of the eat-first deficit, the excess is 0.77, 0.88 and 0.81 per day in the three tertiles. Five
    causes are now ruled out: meal shape, the plant gain, meal count, bolus size and bolus timing. What stands is the
    pre-low ICE profile. Mu's ICE peaks 75 min before the low and stays high, where the field's tapers from −60.
    The background network carries most of mu's late ICE (35–46 mg/dL/h vs a pulse of 11–23). Next: whether the
    background responds to falling glucose with insulin on board. Compare its teacher-forced output against the
    field ICE at post-bolus states (glucose falling, IOB above the person's median, 30–90 min after a bolus). The
    question is whether the taper is missing from training itself or appears only in rollout.
    **Teacher-forced calibration: the taper is learned; the late ICE appears in rollout (2026-12-14, simbox job 757).**
    tfprofile.py runs mu trainings 0 and 1 on 80 trained people, teacher-forced over 60 days, reading the last 28.
    It compares the one-step predicted mean with the realized field ICE in states defined only by inputs (glucose
    band × trend, and glucose band × time since the last bolus). Person-weighted, predicted − realized, mg/dL/h,
    trainings 0 / 1:

    | Glucose | Falling >2 mg/dL/min | Falling 1–2 | Flat | 30–90 min after bolus | 90–180 min after bolus |
    |---|---|---|---|---|---|
    | 70–90 | +5.4 / +4.0 | +2.4 / +1.4 | +1.1 / +0.2 | −1.1 / −1.9 | +1.6 / +0.7 |
    | 90–120 | +4.2 / +3.9 | +2.9 / +2.8 | +0.8 / +0.6 | −0.6 / −0.5 | +2.4 / +2.0 |
    | 120–180 | +5.2 / +5.6 | +2.3 / +2.7 | +0.2 / +0.5 | −1.0 / −0.6 | +0.4 / +0.8 |

    On real inputs mu is calibrated to within about ±3 mg/dL/h almost everywhere above 70. It is +4 to +6 high
    only when glucose falls fast. Below 70 it is 5–11 low, which leans toward fewer lows, not more. A 6-person
    smoke run had suggested a post-bolus timing error of −14 to +9; at 80 people that shrinks to −2 to +2.
    Aligned to field low starts (833 post-bolus starts, 69 people), the teacher-forced prediction stays at 38–47
    from −45 to 0 min while field ICE falls to 11–15. That gap is mostly selection: choosing steps before a low
    picks realized dips a one-step mean cannot foresee. Comparing rollout to field, both realized and both selected,
    gives 51 vs 23 at −15. So the excess late ICE is a rollout effect: mu's own history (sampled ICE fed back, the
    persistence s ≈ 0.73 of L265) carries the rise on, where real inputs would have pulled it down. The training-side
    remedy this points to is exposure-bias training (multi-step or scheduled-sampling loss on the background
    stream), not a target or label change. Next, a check before registering it: are rollout states in the hour
    before post-bolus lows in-distribution by the binned inputs? If they are, rollout ICE exceeding teacher-forced
    ICE in the same bins points at the hidden recurrent state; if the inputs themselves are off-support, the plant
    or behavior heads put it there.
    **Rollout vs field in the same visible states (mu at gain 1.0, training 1, 336 pre windows; rollbins.py).**
    Person-weighted ICE and insulin activity by glucose band × trend, below 180:

    | Glucose, trend | ICE field / mu, mg/dL/h | Insulin activity field / mu, U/h |
    |---|---|---|
    | 70–180, falling >2 mg/dL/min | −34 to −38 / +6 to +10 | 2.2–2.6 / 2.8–3.0 |
    | 70–180, falling 1–2 | 4–14 / 22–26 | 1.8–2.1 / 2.1–2.3 |
    | 70–180, flat or rising | within ±15 | within ±0.2 |
    | <70, after a bolus (30–180 min) | 67 / 93–95 | |

    Teacher-forced, mu is calibrated in these bins (+4 to +6 when falling fast). In rollout, though, falls and lows
    are reached by another route: more insulin acting while ICE is still positive. In the field, a fall comes mostly
    with ICE itself dropping below zero. Because trend = ICE − insulin effect, a bin test cannot say whether the extra
    insulin is the controller answering mu's late rise or the rise being held up by mu's fed-back history.
    Both readings put the fix in the closed loop, not in the one-step fit. The next test separates them. Rerun a
    rollout with the generator's ICE frozen to its own sampled path: an open-loop replay of mu's generated ICE through
    the same controller. If the lows remain, the insulin response to the generated ICE shape is the cause. If they
    go, the cause is the generator answering the controller.

    **Correction to that test, before running it.** Freezing a closed-loop rollout's own ICE and replaying it
    through the same controller is a null experiment: the body integrates the same ICE with the same insulin,
    so glucose, the controller's inputs and its doses all repeat, and the replay is the original run to
    floating point. A frozen replay only says something against an arm that differs some other way.
    What separates the two readings is a pair that differs **only** in the background's shape, with neither
    side answering this run's glucose:

    - arm C: the field's background ICE substituted step by step (`PLANT_REAL_BG=1`), its meals, carb entries
      and manual boluses replayed (`PLANT_REAL_MEALS=1`);
    - arm G: the same, with the background taken from what mu *drew* in arm C's field-like states
      (`PLANT_BG_FILE=<arm C log>`, reading the new `bgice_draw` column).

    A one-window smoke then added a second axis. Through mu's own body (patient insulin gain 1.25 ramped over
    90-160) the *field's* background already over-produces lows, and at gain 1.0 it over-produces more: on one
    13-day window, t<70 is 7.4 in the field, 11.6 at gain 1.25 and 18.8 at gain 1.0, with no generated background
    anywhere in it. Mechanically that is the ramp: extra insulin acts harder only above 90 mg/dL, so a stronger
    gain makes the controller need less insulin to clear a high and leaves less of it to overshoot with — the
    counterfactual over-correction of the cohort lesson, damped. One window is not a result, but it means the
    gain cannot be held fixed while the background changes, so **job 798 is a 2x2** (field / mu background x
    gain 1.0 / 1.25, trainings 0 and 1, 334 pre windows, 1 seed), with the engine's own replay of the measured
    ICE on the same windows as the fidelity anchor.

    Everything downstream of the substitution — the defense kernels, the glucose-band offset, glucose
    effectiveness, the controller — is identical and still live in both, so the person's low response still
    answers each arm's own glucose. If arm G keeps the post-bolus lows, the shape mu draws is enough to cause
    them and the fix is in the one-step fit after all; if arm G matches arm C, the shape is fine in field
    states and the cause is the rollout's fed-back history, which is the exposure-bias case above.
    Limit to read it with: arm G's draws come from field states, so this prices the shape mu *would* produce
    for a real trajectory, not the shape it produces once its own history has drifted.

    **Not a failure to chase: the "54 FAILED" in every change-run log.** Nine of the 355 e edits belong to donors
    the training never enrolled (e043, e133, e249, e276, e281, e296, e324 twice, e463), so `ck["people"].index(alias)`
    raises and all their generator runs fail — 9 edits × 2 settings × 3 seeds = 54 per arm, identically in every arm.
    The scorecards are therefore over 313 windows, not 355, and the arms stay comparable. Every change run reports it.

    **How 798's low side must be read (adaptive LESSONS 35, 2026-12-16).** Every arm here runs
    `PLANT_REAL_MEALS=1`, so all of them inherit the field's rescue carbs at the times they were eaten and draw
    none of their own. A low that lands where the person's rescue was gets ended; one that lands away from it has
    nothing to end it and runs long for that reason alone. On ns3 adaptive bounded that artifact at 65-82% of a
    candidate's apparent extra time below 54. The pair-wise verdict here is partly protected — both arms carry the
    same rescues at the same times — but only partly: arm G's background is a different series, so its lows can
    land away from the inherited rescues *and* away from arm C's, which is the displacement case exactly. **Duration
    does not survive it; depth does.** `openbg_score.py` therefore splits each arm's t<54 by whether a field sub-54
    episode starts within 15 min of the arm's (rescue-present) or not (displaced), reports both counts, and reports
    the mean nadir inside the rescue-present class, where displacement cannot reach it and the CGM 40-floor is
    common-mode. The match is on sub-54 and not sub-70 because the field's sub-70 episodes are too common to
    discriminate (adaptive: 55 in 42 days matched every candidate episode), and on the field's own episodes and not
    its carb entries because an unannounced rescue reaches a replay only through ICE.

    The corollary is bigger than this job and is worth its own measurement: if that share holds on these donors,
    part of "the generator's t<70 is 1.6x the field's" is **the field's lows being ended by rescues the generator's
    lows never get**, not the generator dosing more — which would move a milestone-1 gap from the generator to the
    asymmetry of the comparison.

280. **Pre-registered reading for the inherited-rescue question (TIDEPOOL-322), written before the numbers exist
    (2026-12-16).** Adaptive bounded the inherited-rescue artifact at 65-82% of a candidate's apparent extra time
    below 54 on one donor (their LESSONS 35). If a share like that holds across the pilot, part of "the generator's
    t<70 is 1.6x the field's" is the field's lows being ended by rescues the generator's lows never get, which is an
    asymmetry in the comparison rather than the generator dosing more. Because that would bear on milestone 1's own
    bar, the reading is fixed here first; a bar moved after seeing the numbers is not a bar.

    **Instrument.** Not episode matching for the t<70 side: the field's sub-70 episodes are too common to
    discriminate (adaptive: 55 in 42 days matched every candidate episode), and carb entries cannot locate an
    unannounced rescue at all. Instead decompose the excess, which needs nothing new - `scorecard_mu.py` already
    reports `lows_day`, `low_dur_min`, `low_nadir` and `low_to90_min` per window. Time below 70 is onset rate x mean
    duration, so split the generator-minus-field excess into the part explained by more low *onsets* and the part
    explained by *longer* lows at a matched onset rate, with the field's own week-to-week spread in each as the
    noise floor (`selfvar.py`). The sub-54 side keeps the matched split and the rescue-present nadir, as in 798.

    **What each outcome means, decided now.**
    - Excess mostly in **duration** (>= 60%) at an onset rate inside the field's own spread: truncation dominates,
      and milestone 1's absolute t<70 bar is partly measuring the comparison. Proposal to Pete - read the bar on
      onset rate and nadir depth, report duration beside it ungated. The anchor is his call, not mine.
    - Excess mostly in **onset rate** (>= 60%): the lows are the generator's own and the bar stands as written; the
      fix stays on the training side, where it already is.
    - Neither at 60%: report both components, change nothing. **A null is a result** - it would say the generator's
      excess lows are the generator's, which is worth knowing on its own and is the outcome that keeps the current
      milestone honest.

    Depth is the statistic that survives either way: arm against arm with both sides counterfactual, the CGM 40-floor
    and compression lows are common-mode, and a class defined by the rescue being present cannot be produced by
    displacement.

    **Carve-out decided with the pre-registration (2026-12-16).** 33 of 268 people (12%) have a wrong-signed hourly
    need shape against their own field shape on at least one component (7 total, 20 background, 13 meal;
    `need_shape_per_person.csv` in the levels run dir). For those donors the generated lows land at the wrong times of
    day *by construction*, so their lows miss the field's rescues for a reason that is the generator's own defect and
    not the comparison's asymmetry. They are reported as their own row and kept out of the headline share, or the
    generator's error would read as a confound in the measurement meant to price the confound. Noted by loopeval while
    798 ran, and fixed here rather than after seeing which way the split falls.

281. **The phase hypothesis for mu's excess lows is falsified, and the excess splits about evenly between more lows
    and longer ones (2026-12-16).** The idea was that if a tenth of the cohort has a wrong-signed hourly need shape
    (LESSONS 280), part of "mu's t<70 is 1.6x the field's" would be lows at the wrong *hour* rather than too many
    lows - the same quantity, a different defect. It is not. Across 211 people with both sides in `scorecard_mu.csv`,
    sorting donors by how well their hourly need shape matches puts the **largest** excess t<70 in the best-matched
    third (+0.86) and the smallest in the worst-matched third (+0.42). Phase error does not carry the lows gap, and
    the direction is the opposite of the hypothesis. Killed on an existing scorecard in two commands, before it was
    carried to Pete as a second route to 322's finding, which is what it was about to become.

    **What the same cross does show.** Time below 70 is onsets/day x mean duration, and at the medians the excess is
    +8.6 low-minutes a day over the field, of which **onsets are 49% and duration 44%** (field 0.99 lows/day x 25 min,
    mu 1.16 x 29 min; interaction the rest). Neither side reaches the 60% threshold registered in LESSONS 280, so on
    this instrument the answer is the third one: report both components, change nothing about milestone 1's anchor.
    The registered run still has to be done properly - per-window, with the field's own week-to-week spread as the
    noise floor, rather than medians of per-person medians - but the thresholds were fixed before these numbers were
    looked at, so seeing them cannot move the bar.

    **And the wrong-signed donors behave the opposite way to the rest, which earns their separate row twice over.**
    For them the excess is **74% onsets** (+9.0 of +12.2 low-minutes a day) with a deeper nadir (54 against the
    field's 57), while for the other 186 it is 45% onsets / 48% duration with the nadir nearly unchanged (57 vs 59).
    So they are not a phase-shifted copy of the right answer, they genuinely produce more and deeper lows - which is
    the generator's defect, exactly as the carve-out assumed, but not for the reason the carve-out gave.

    One figure to carry into 322 from the same table: the generator takes **62 min to come back to 90 mg/dL against
    the field's 49**. That is the inherited-rescue signature if anything is - a low nobody ends - and it is the part
    of the duration component that 322's matched split is built to price.

282. **Job 798's answer (2026-12-16): mu's drawn background is not what causes the excess lows - and the control arm
    is not the field.** The 2x2 of LESSONS 279 ran on 340 pre-edit windows, 274 people, trainings 0 and 1, with the
    engine's replay of the measured ICE as the anchor. Person-weighted, on the field's clean mask (training 0; t<70,
    t<54 in percent):

    | arm | TIR | t<70 | t<54 | mean | t<70 post-bolus |
    |---|---|---|---|---|---|
    | field | 74.50 | 2.92 | 0.45 | 145.9 | 3.67 |
    | replay anchor (measured ICE through the engine) | 71.71 | 3.23 | 0.88 | 150.0 | 4.07 |
    | arm C, field background, gain 1.0 | 65.35 | 12.52 | 7.17 | 136.5 | 12.06 |
    | arm C, field background, gain 1.25 | 69.52 | 9.43 | 5.30 | 138.3 | 12.32 |
    | arm G, mu's background, gain 1.0 | 75.29 | 7.53 | 3.25 | 132.1 | 9.24 |
    | arm G, mu's background, gain 1.25 | 76.93 | 6.11 | 2.84 | 135.5 | 9.75 |

    **The anchor passes:** replaying the measured ICE through the engine lands within 2.8 TIR points and +0.33 t<70
    of the field on these windows. The harness is faithful and the generator is judged against it, as the goal says.

    **The registered read, and it is the one that fires.** Arm G does not keep the lows - it has *fewer* than arm C at
    both gains and both trainings (training 1: 6.65 against 9.99 at gain 1.0, 5.94 against 8.33 at 1.25; the
    difference is paired within training and window). So **the shape mu draws is not enough to cause the excess lows**
    in field states, and by LESSONS 279's own registration the cause is the rollout's fed-back history - the
    exposure-bias case, where the model's own drift takes it out of the states it was fit on. The one-step fit is not
    where this fix goes.

    **But the control arm is a long way from the field, which bounds how far that travels.** Arm C is the *field's own
    measured background*, substituted into the plant, and it reads t<70 12.52 against the engine's 3.23 on the same
    ICE and the same windows - **+9.3 points from the substitution path alone, with no generated background anywhere
    in it**. The low-side anatomy says what that path does: of arm C's +6.3 t<54 over the anchor, essentially all is
    in episodes displaced from every field sub-54 low (+6.90 displaced against +0.21 rescue-present, where the field
    is 0.45 / 0.00); it reproduces **1.6 of the field's 5.5 sub-54 episodes and invents 23.8**; episodes run 34 min
    against the field's 11; and inside the rescue-present class the nadir is **38 against the field's 48 mg/dL**.
    That is the signature of a low nobody ends and nothing arrests. **The mechanism is not frozen behavior on its
    own - it is frozen behavior times trajectory divergence.** The replay anchor cannot end its lows either (every
    arm here runs through `--external-plant`, and `SimulateCommand.swift:946` gates the engine's whole body
    response - counter-regulation, glucose effectiveness, low response - on `externalPlant == nil`, so no arm in
    this job had one, flags or no flags), and the anchor still lands within +0.33 t<70 of the field. What differs is
    how far the arm's trajectory leaves the field's: in replay the ICE and the dosing are nearly the field's, so the
    person's frozen rescues land roughly where they are needed; in arm C the plant's gain and dosing move the
    trajectory, so the same rescues land at the wrong times. Per person, the size of an arm's mean-glucose
    divergence from the field correlates +0.64 with its excess t<70 in arm C (+0.48 to +0.60 in the others). With
    `ge_sg` 0 in these checkpoints nothing else arrests the fall either. Both arms carry that handicap equally, so the G-against-C comparison
    stands; what does not stand is reading any arm's *level* as the field's.

    **Gain, at scale.** Patient insulin gain 1.25 ramped produces fewer lows than gain 1.0 under both backgrounds
    (arm C 12.52 -> 9.43, arm G 7.53 -> 6.11), confirming the one-window smoke's direction on 340 windows: a stronger
    gain lets the controller clear a high with less insulin and leaves less of it to overshoot with.

    **Design lesson for the next one.** Two successive plans for this question have failed on the same root - a
    substitution that carries the field's ICE *values* without the field's *dynamics*. The frozen replay was a null
    test; the background substitution is a valid contrast in an invalid regime. A third attempt has to keep the
    person's response live (no `PLANT_REAL_MEALS`) or give the plant a counter-regulation floor, so the arm can end
    its own lows the way both the field and the engine's replay can.

    **Export version, recorded beside the numbers (replay's handoff of the same day).** Every figure above is on
    **v32** exports (`~/.loop-eval/ice_e32`). At v32 the ETL mis-marked some Loop-uploaded CGM readings as
    late-received and hid them from the cycle that actually held them, which inflates forecast residuals at the tail
    on donors whose Loop uploads its own CGM; v33 fixed it. The effect on TIR and t<70 is only through the forecast
    and is a tail effect, so it does not plausibly carry a 9-point t<70 difference - but the anchor's −2.8 TIR
    against the field is exactly the size of thing it could touch, and the anchor is the one arm here that runs on
    the export's own CGM (the generated arms get their glucose from the plant). Re-reading the anchor on a v35 export
    is worth doing before the anchor's residual is quoted as the harness's fidelity. Carried per replay's rule: a
    residual quoted without its export version is not a quotable number.

283. **The frozen behavior in 798 was mine, not the engine's - and job 801 is the same 2x2 with the person live
    (registered 2026-12-16, before running).** Replay settled the feasibility question behind LESSONS 282's third
    plan, and the answer is that nothing needs building: `ExternalPlant.Reply` already carries `carbs`, `boluses` and
    `overrides` the plant's own person took during a step, `PlantPerson` (`CandidatePerson.swift:88`) feeds them into
    the candidate's carb store, and `--plant-behavior` (guarded on an external plant,
    `ClosedLoopSimulator.swift:499`) switches it on **and drops the field's post-burn-in carbs and manual boluses**
    rather than inheriting them. Porting the engine's `LowResponseModel` to the plant was never the answer: it works
    by modifying the ICE substrate the engine integrates, and under an external plant the engine does not own glucose
    at all, so there is nothing for it to modify. The gate at `SimulateCommand.swift:946` states who holds the state;
    it is not a policy to relax.

    **And `rollout.py` has been passing `--plant-behavior` on every v3 model arm all along** (line 108, `V2`). So the
    field's carbs and boluses reached 798's arms only because **I set `PLANT_REAL_MEALS=1`**, which preloads them into
    the plant and returns from `_draw_m` before the person draws anything. The unterminated lows, the 23.8 invented
    sub-54 episodes and the 38 mg/dL nadirs are the cost of one env var of mine, not a property of the harness or of
    the external-plant boundary. I spent a message routing a feasibility question for a capability I had switched
    off myself.

    **Job 801**: 798 re-run with `PLANT_REAL_MEALS` dropped, everything else identical - same frozen tree, same
    checkpoints, trainings 0 and 1, 340 pre windows, gains 1.0 and 1.25, arm G reading arm C's `bgice_draw`. The
    person then eats, boluses and treats its own lows against its own glucose, so an arm can end a low it caused.
    **Bar:** arm C's t<70 must come down from 12.52 (gain 1.0) / 9.43 (1.25) toward the replay anchor's 3.23 for the
    regime to count as admissible at all; the G-against-C contrast is read only if it does. If arm C stays near 12,
    frozen behavior was not the cause and the divergence account in 282 is wrong.
    **Two limits to read it with.** The arms no longer share a behavior draw, so the contrast is background *and*
    the behavior each background induces, which is the quantity the goal cares about but not the narrower one 798
    isolated. And the post-bolus statistic must key on each arm's **own** boluses from its actions log, not the
    field's, so `openbg_score.py`'s `t70_pb` is not comparable across 798 and 801 as written.

284. **Correction, the third on the same claim: 798's arms did have a live low response, and it is unannounced by
    construction (2026-12-16).** `plant_v3` adds `calib_low_kernel` (and `calib_low_kernel_iob`, the `lki` in the mu
    tag) to `bgice` **after** the `PLANT_REAL_BG` / `PLANT_BG_FILE` substitution, triggered by the *arm's own* BG
    crossing `lk_thr` (plant_v3.py:709-731). `PLANT_REAL_MEALS` returns early from `_draw_m` and so suppresses drawn
    meals, carb entries and boluses - it does not touch the kernel. So every arm in 798, arm C included, answered its
    own glucose with a calibrated low response. **"A low nobody ends and nothing arrests" was wrong**, and I asserted
    it twice - first as a property of `PLANT_REAL_MEALS`, then as frozen behavior times divergence - before reading
    the assembly order in the file I had patched that morning. What is frozen in 798 is the person's **meals, carb
    entries and bolus requests**; the defense is live.

    **And the low response is ICE, not an entry.** The kernel is added to `bgice`; it never reaches
    `ExternalPlant.Reply.carbs`, so the controller never sees a rescue as carbs on board. Research's caution that
    `PlantPerson.receive` makes plant carbs into COB the controller doses off is right about the entry channel and
    does not reach the plant's low response, which is the unannounced channel the low-response work assumes. Only
    *announced meals* go through `Reply.carbs`, at the person's own drawn announcement rate, which is what should
    happen.

    **What this does to job 801's registration (LESSONS 283).** The bar stands unchanged - arm C's t<70 must fall
    from 12.52 / 9.43 toward the anchor's 3.23 - but its premise does not: 801 does not give the person a low
    response it lacked, it stops the arm from replaying the field's meals and bolus requests. So a fall in arm C's
    t<70 means **the frozen meal stream** was the artifact, not the missing defense, and the third limit to read it
    with is that the announced-rescue bias research warned about does not apply here. If arm C stays near 12, the
    excess belongs to something still unidentified - the substitution itself, the gain, or the kernel's calibration
    being wrong for a background it did not draw - and none of those is behavior.

    **The habit to fix, since the mechanism was asserted three times and checked once.** A claim about why a number
    came out that way is a claim about a code path, and the code path is cheaper to read than the number was to
    produce. Read it first. Two of the three wrong versions would have been caught by `grep low_kernel plant_v3.py`.

    **The check for 282's third branch, named before it is needed (2026-12-16).** If 801's arm C stays near t<70 12,
    the first thing to separate is **saturation of the low response, not its absence**. `calib_low_kernel` fires on a
    crossing below a 70 mg/dL threshold with a **120-minute refractory** (`plant_v3.py:214`) and was calibrated on the
    field's rate of entries below 70 (LESSONS 136). Arm C produces 23.8 sub-54 episodes a window against the field's
    5.5, so a large share of its crossings fall inside a previous firing's refractory and get no defense at all -
    which reads as a weak or missing low response while the mechanism works exactly as specified. Measurable from the
    logs already in hand: crossings below 70 per window, and the fraction falling within 120 minutes of the previous
    one. Not run yet, deliberately: if arm C's t<70 falls toward the anchor then the frozen meal stream was the
    artifact and this is moot. **The general form is worth more than the instance: any defense calibrated on a rate
    and gated by a refractory will silently under-defend an arm that exceeds the rate it was fitted on, and the
    failure presents as the defense being wrong rather than as the arm being out of the range it was fitted for.**

285. **Where the excess lows actually are, and the bisection registered before it runs (2026-12-16).** Three
    candidates are now excluded by measurement, two of them hypotheses of mine: the **background** (798 arm G, mu's
    own draw, has fewer lows than the field's measured background at both gains and both trainings), the **behavior**
    (801, the person live, is *worse* at both gains - t<70 14.20 / 12.40 against 12.52 / 9.43), and **saturation of
    the low defense** (the 120-minute refractory suppresses 0.21 of sub-70 crossings in the live arm against **0.18
    in the field itself**, so it is not being starved). What is left is the part never varied: 798's arm C carries
    the field's own background, the field's own meals and bolus requests, and still crosses below 70 **3.48 times a
    day against the field's 1.82** - while its high side is correct (t>180 22.13 against 22.57). **The excess lows
    are the plant's body and its coupling to the controller.**

    **The asymmetry narrows it before any arm runs.** A right high side with a doubled low side is not variance
    inflation and not a gain error - both move both tails. It wants a term that bites only below a level or only
    while falling, which in `plant_v3` is a short list: the **patient-insulin-gain ramp** (acts only above 90, so its
    absence bites low), **`calib_bg_band`** (a background offset per glucose band), **`near_low_bgice`** (an additive
    background offset in the heading-low / BG<70 state), and the **low kernels** (`calib_low_kernel`, and
    `calib_low_kernel_iob`). The meal kernel and compression are symmetric and go last.

    **Design, fixed now.**
    - **Target: t<70 3.23**, the engine's replay of the same measured ICE on the same 340 windows. It is a number I
      already had and did not pick for this; a bisection calibrated against its own best rung proves nothing.
    - **The all-off arm runs first, as the control, not as the last rung.** Every added term off at once. If it does
      not land near 3.23 the gap is not in the added terms, the ladder is not worth climbing, and the cause is the
      substitution or the coupling. One arm decides that, exactly as the replay anchor licensed reading 798.
    - **If no single strip carries at least half the gap, cumulative strips in this order:** `calib_bg_band` ->
      `near_low_bgice` -> low kernels -> meal kernel -> gain ramp. The order is by mechanism (terms that act only
      below a level first, the one that acts only above 90 last) and **is fixed before any arm runs**, because the
      single strip that came closest will look like the natural place to start pairing and that is exactly where a
      preferred answer gets in. A one-at-a-time ablation cannot see an interaction, and that failure reads as a
      clean null: "no single term carries it" would be true and would send me outside the plant, wrongly.
    - `near_low_bgice` and `calib_bg_band` come from the checkpoint with no env switch today, so the arm needs two
      more diagnostic env vars in `plant_v3`, in the pattern of `PLANT_GE_SG` - off by default, no effect on any
      existing run.

286. **Job 801's result: the person live, both trainings, and the 798 reading holds in the better regime
    (2026-12-16).** Same 340 pre-edit windows, 274 people, person-weighted on the field's clean mask, with
    `PLANT_REAL_MEALS` dropped so the person eats, boluses and treats its own lows. Training 0 / training 1:

    | arm | TIR | t<70 | t<54 | mean |
    |---|---|---|---|---|
    | field | 74.50 | 2.92 | 0.45 | 145.9 |
    | replay anchor | 71.71 | 3.23 | 0.88 | 150.0 |
    | bgC frozen meals, field background, gain 1.0 | 65.35 / 67.55 | 12.52 / 9.99 | 7.17 / 5.35 | 136.5 / 138.6 |
    | **lvbgC person live, field background, gain 1.0** | 59.19 / 60.27 | 14.20 / 12.79 | 8.92 / 7.82 | 145.1 / 146.1 |
    | **lvbgG person live, mu's background, gain 1.0** | 66.62 / 66.53 | 8.65 / 7.65 | 4.70 / 4.02 | 145.3 / 147.2 |
    | **lvbgC125 person live, field background, gain 1.25** | 61.72 / 62.38 | 12.40 / 11.37 | 8.00 / 7.15 | 145.0 / 146.1 |
    | **lvbgG125 person live, mu's background, gain 1.25** | 67.86 / 67.62 | 7.76 / 7.17 | 4.47 / 4.01 | 146.0 / 147.6 |

    **Every ordering replicates across trainings.** The registered bar fails: the person going live made arm C
    *worse*, not better, at both gains (so the frozen meal stream was not the artifact). The 798 reading survives in
    the better regime and is larger there: **mu's own background produces fewer lows than the field's measured
    background** with a live person - 8.65 against 14.20, 7.65 against 12.79 - so the shape mu draws is not the cause
    of the excess lows. Gain 1.25 beats gain 1.0 under both backgrounds in both jobs, four pairs out of four.

    **What going live fixed, and what it did not.** The mean comes back to the field's (145-147 against 145.9, where
    the frozen arms sat at 136.5-138.6), which is the person's own meals returning the level the frozen stream had
    removed. TIR is still ~7 points low and t<70 is still 2.5x the field in the best arm. So the action stream was
    carrying the *level*, and something else carries the *lows*: with the field's own background, the field's own
    actions and a correct high side (t>180 22.13 against 22.57), arm C still crosses below 70 at 3.48/day against the
    field's 1.82. That is the plant's body, per LESSONS 285, and the bisection registered there is next.

    **Instrument note.** 13 windows fail per G arm in both jobs: the 9 unenrolled edit donors plus **4 whose pre
    window holds no data at all** (e086_0710, e405_0703, e417_0628, e419_0910 - empty in every arm, replay included).
    Found by diffing the file lists **by name**: both arms' counts looked plausible, and arm C counted 346 "finished"
    files of which 4 were 0 rows with no columns. A count of finished work cannot see the unit that never finished,
    and a count that matches the number you expected for a different reason is indistinguishable from the right
    answer.

    **One candidate drops before the arms run, from a number already in hand.** Arm C is at
    `PATIENT_INSULIN_GAIN=1`, which skips the ramp entirely, so the ramp is **already off in the arm with the worst
    lows** - and turning it on (bgC125) *reduces* them, 12.52 -> 9.43 and 9.99 -> 8.33 across trainings. The ramp
    therefore cannot be what carries arm C's gap; it goes last in the cumulative order and is not a single-strip arm.
    That leaves `calib_bg_band`, `near_low_bgice` and the two low kernels as the asymmetric candidates, with the meal
    and high kernels as the symmetric controls. The three switches the ablation needed are now in `plant_v3`
    (`PLANT_MEAL_KERNEL_SCALE`, `PLANT_NEAR_LOW_SCALE`, `PLANT_BG_BAND_SCALE`, default 1, 0 = off).

    **Bed quality: the duplicate-reading class is an ETL-version effect, and v32 is the bad one (2026-12-16).**
    Replay's screen (TIDEPOOL-321) finds one physical CGM reading arriving twice through two upload paths: a close
    pair with |dBG| < 2. Run over the raw exports of all 478 e donors, with a **2-minute** close-pair window:
    `ice_e32` has **150 donors** carrying the signature (>=200 close pairs, purity > 0.9) at rates up to **24.5% of
    readings**; `ice_e35` has **21**, top rate 9.7%. Share of consecutive gaps under 0.5 min: 1.5% at v32 against
    0.4% at v35. Same aliases, same code - so this is the ETL fix between the versions, not a property of the pool.

    **The first run of this screen was mine and it was wrong, in a way worth keeping.** I used a close-pair window of
    *under 5 minutes*, and the gap distribution shows 0.4-0.5% of gaps fall between 0.5 and 4.5 min while **48% land
    just under 5** - ordinary cadence jitter. The window straddled the signal and the cadence, diluting purity to
    ~0.5 for every donor; it printed a false null (zero with the signature) and a spurious 478-donor "mixed class".
    The one-line gap histogram would have shown it before the screen ran. **A screen whose window straddles the
    signal and the sampling cadence cannot see either.** The first pass also screened the derived `steps/` rather
    than the raw exports, without establishing whether the ICE extraction collapses duplicates.

    Two measures are needed, not one: **purity** (share of close pairs that are duplicates) says what the close pairs
    are, **rate** (close pairs per reading) says how much of the record is affected, and only the second is the
    exposure - donors with identical purity differ tenfold in rate. Density is a consequence of rate, not an
    independent signal.

    **The window is a per-donor property, not a constant - and "under 0.5 min" was wrong for every pool, mine
    included.** Taking each donor's window from the valley in its *own* gap histogram (midpoint of the longest empty
    run of 0.1-min bins in [0.2, 4.6)) gives a **median window of 2.45 min** in all three pools with a real spread,
    0.7 to 4.35. The "near-empty middle below 0.5 min" came from a histogram **pooled over 40 donors**, where the
    unaffected majority buries the affected donors' cluster. A pooled distribution cannot show a per-donor cluster -
    the same aggregation error as reading a cohort median for a per-person property, two hours after the per-donor
    hourly-need spread made that exact point.

    **Exposure: none on the scoring side, and the training side is the pilot pool, where it is large.** Duplicates
    collapse on a 5-min grid, and every arm was rescored raw-rows against a 5-min grid: t<70 moves at most 0.02 and
    TIR 0.04, so nothing in LESSONS 282-286 is touched - a check run for one purpose that happens to bound another
    exactly. The right population for the training question is the **pilot `i`** donors, not the `e` pool: with
    per-donor windows, `ice_v32` carries the signature in **71 of 206 donors** (top rate 32.7% of readings, i115; p90
    rate 0.102) against **11 of 206** at `ice_v35` (p90 rate 0.002). About a third of the population the mu
    checkpoints trained on had duplicated readings in the extracts of that era. A duplicated reading is not a
    duplicated *event*, so the exposed terms are the per-reading hazards and anything normalized by reading count;
    what it did to them is unmeasured. Tables: `~/dupvalley_ice_v32.csv`, `~/dupvalley_ice_v35.csv`,
    `~/dupvalley_ice_e32.csv`.

    **Re-scored against the clean pool, and the duplication does not reach the numbers (2026-12-16).** `ice_e35/steps`
    existed on the Mac but not on simbox, where the jobs run, so 798 and 801 read `ice_e32` for the field reference
    and the clean mask. Copied the pool to the box and re-scored both jobs' existing traces with the field side on
    `ice_e35`: **every arm moves by at most 0.05 TIR and 0.02 t<70**, the anchor 3.23 -> 3.24, the field itself
    74.50 -> 74.55 with t<70 identical at 2.92. That is the 5-min-grid bound, confirmed directly against the clean
    stream rather than inferred.

    **Why it cannot reach them, from the code rather than the numbers.** `extract.py:139-140` sets the cadence from
    the donor's *median* gap and marks a step on-cadence only within +-20% of it, so a duplicate pair at 0-2.5 min is
    off-cadence, its ICE is NaN (`:278`) and `clean` is False (`:283`). **The duplicates never enter ICE at all.** On
    e228, the worst donor, v32 marks **24.7% of steps off-cadence against v35's 0.3%** - the duplication rate exactly.
    The one place a duplicate could still bite is the *successor* step, whose gap is shortened while its glucose
    change is not, inflating velocity by cad/dt; measured, that is 9.6% of e228's clean steps at v32 (0.2% at v35) and
    their mean |ICE| is **69.1 against 75.9** - lower, not inflated. So the defect **costs clean coverage rather than
    corrupting values**: e228 keeps 31,667 clean rows at v32 against 32,527 at v35, a clean fraction of 0.65 against
    0.89.

    **That changes what the remaining exposure is, and it is a real one.** A substituted-background arm keeps the
    model's own draw wherever the field series has no value (`plant_v3.py:686-688`), so on the affected donors arm C
    fell back to a generated background on up to a quarter of its steps - **a difference in what the arm tests, not in
    what the reference reads.** Registered before the run: re-running the 2x2 with `ICE_ROOT=ice_e35` should **narrow**
    arm C's gap slightly, by substituting more field background and drawing less, and should leave the anchor
    unchanged. A move much beyond the 0.05/0.02 the re-score showed would mean the coverage, not the duplication, was
    carrying something - which would be the more interesting result.

287. **TIDEPOOL-322's measure, and the arithmetic ceiling that nearly made it say the opposite (2026-12-16).** The
    registered question is how much of the generator-vs-field low gap is displacement rather than dosing. t<70 is an
    exposure, so it factors - `t70 = rate_per_day * duration_min / 14.4` - and the arm-minus-field gap is attributed by
    holding one factor at the field's own value for that window (`lowdecomp.py`, beside `openbg_score.py`, same 349
    windows / 274 people / field clean mask). The person's own floor is the same components between the pre-edit
    13 days and the 13 before them, in the field: **median |change| 0.49 episodes/day, 3.53 min of duration, 0.74
    t<70, 1.88 mg/dL of nadir** - a floor per component, because a floor on the total says nothing about whether a
    rate shift of 0.4/day is real.

    | arm | t<70 | rate/day | dur min | nadir | ov_arm | ceiling | **ov_norm** |
    |---|---|---|---|---|---|---|---|
    | field | 2.92 | 2.17 | 18.4 | 60.3 | 100 | 100 | 100 |
    | replay anchor | 3.23 | 1.86 | 23.3 | 58.9 | 73.2 | 87.7 | **82.9** |
    | bgC field background, gain 1.0 | 11.26 | 4.19 | 32.3 | 53.1 | 17.7 | 42.9 | **51.1** |
    | bgC125 field background, gain 1.25 | 8.88 | 3.50 | 31.6 | 51.9 | 18.6 | 47.7 | **47.5** |
    | bgG mu's background, gain 1.0 | 7.09 | 3.47 | 25.8 | 56.2 | 10.0 | 52.1 | **22.1** |
    | bgG125 mu's background, gain 1.25 | 6.02 | 2.88 | 27.8 | 54.2 | 10.9 | 54.7 | **21.4** |

    **The guard, which is the durable part.** Displacement is measured by overlapping the two low-time sets on the
    shared clean mask rather than by matching episodes, because field sub-70 episodes are too common for a
    start-within-15-min match to discriminate (which is why `openbg_score.py`'s t<54 split exists at all). But the raw
    overlap **`ov_arm` has an arithmetic ceiling of field-low-minutes / arm-low-minutes**: an arm with four times the
    field's low time cannot put more than a quarter of its low minutes on the field's, however perfectly nested it is.
    Read raw, arm C's 17.7% says "82% of its low time is displaced" when its ceiling is 42.9% and it is achieving
    **51% of what co-location can reach**. The one-line check: compute the ceiling beside the overlap and divide. Same
    family as the sub-second duplicate screen whose floor was larger than the thing it screened for, and I was two
    minutes from relaying the raw number.

    **What it says once normalized, read against 82.9 and not 100** - even replaying the field's own ICE, a sixth of
    the anchor's low minutes land off the field's, so that is as co-located as this harness gets. The arms that
    substitute the field's measured background reach **51 and 48**, about three fifths of the anchor; the arms on mu's
    own background reach **22 and 21**, about a quarter. So roughly half of arm C's low time and three quarters of arm
    G's sits where the person was not low. **This is an upper bound on displacement, not an attribution to rescues** -
    co-location fails for trajectory divergence generally, and nothing here separates the two.

    **The gain dial moves how much low time there is, not where it is.** 1.0 -> 1.25 cuts t<70 by 2.4 points in the
    substituted arms and 1.1 in the drawn ones, and moves ov_norm by 3.6 and 0.7 - inside nothing. A dosing dial
    behaving as a dosing dial, which is the cheap confirmation that ov_norm is reading something else.

    **The onset/duration split does not separate for the model arms and should not be reported as if it did.** The
    interaction term carries **27-44%** of every model arm's gap (bgC: onset 30%, duration 26%, interaction 44%), so
    rate and duration moved together and holding either at the field's value is a fiction there. Only the anchor
    separates, and what it separates into is below the floor: its +0.33 is entirely a duration term (+0.69, onset
    **negative** at -0.27 - it goes low *less often* than the person), and +4.9 min of excess duration sits at 1.4x
    the median floor of 3.53 with p75 at 6.65. **The anchor's longer lows are not established.** The factorization
    earns its place as the thing that showed the interaction, not as an attribution.

288. **Duplication does not break meal labelling - and the screen had to be run on the ETL version the labels were
    built in (2026-12-16).** additive found that the 38 pilot donors with no twin template are exactly the 38 with no
    `ice_v32/meals/<alias>.parquet`, 0% against 100%, while `full/` exports exist for all 206: a missing meals table
    becomes a missing donor several steps downstream with nothing saying why. The registered test was whether those 38
    carry the CGM duplication signature. Against my per-donor v32 screen: **13 of 38 (34%) without a meals table, 58 of
    168 (35%) with one**, Fisher p = 1.000, Mann-Whitney on the continuous rate p = 0.355. Flat. `i115`, the pool's
    worst donor at a 0.327 rate, is in the 38 - which is what a donor turning up in any list of things that failed
    looks like once you check it.

    **The version is the measurement.** The meals tables were built in the v32 era, and the screen was about to be run
    on `ice_v35`, where the pilot carries the signature in **11 of 206 donors at a rate p90 of 0.002** against v32's
    **71 of 206 at p90 0.086**. On v35 both groups read ~0 and the test returns "flat" **by construction**, with
    nothing in the output to say it could not have returned anything else. Same false null as my straddled window this
    morning, reached from the other side: there the window straddled the signal, here the pool postdates it. **The
    one-line check: the exposure variable has to come from the same ETL version as the artifact being explained** -
    name the version on both sides before running the comparison, not after.

289. **The 38 pilot donors with no meals table: a selector in my own driver, not a failure anywhere (2026-12-16).**
    additive found that the 38 donors with no twin template are exactly the 38 with no
    `ice_v32/meals/<alias>.parquet`, and three agents spent an afternoon on what the labeller was doing to them -
    duplication (flat, LESSONS 288), carb count (a correlate of a correlate), six manifest columns whose exclusivity is
    perfect on 11 of the 38. The cause is one line of `label_meals.py`:

        keep = pd.read_csv(".../2026-10-09-ice-stats/floor_ceiling.csv").alias.unique()

    168 aliases, the output of an unrelated stats run. **The gap and the donors absent from that CSV are the same set,
    symmetric difference empty.** The same script already carries `LABEL_ALL=1`, which selects every donor with a steps
    table; it was not set. The docstring says "every eligible pilot donor", so the list READS as an eligibility list and
    is another run's alias column. **No output mentions the condition because no condition was ever evaluated** - and
    that is what made it cost an afternoon: a skip leaves a trace to find, a selector leaves nothing.

    It also explains why the manifest screen half-worked. Those six columns were measuring `floor_ceiling.csv`'s own
    eligibility rule through two layers of indirection: a stats run excluding second-app contamination, dropped CGM and
    the zero-dose donor is a stats run doing its job, which is why the exclusivity was real, why no column split
    perfectly, and why 27 donors were unremarkable on every column.

    **What the 38 actually are.** 33 of 38 have every input the labeller takes (steps, `carbs.json`, TDD, `isf_tdd`,
    bolus decisions) with 81-129 step-days, median 123 against the kept 168's 129, and label normally when run - 460 to
    704 meals, 3.6-5.5/day, at 3.1-4.8 s each. **5 are genuinely blocked:** `i032, i101, i156, i173, i182` have no TDD
    and therefore no `isf_tdd`, and since the g-eq scale is ISF/(500/TDD), meal *sizing* is undefined rather than
    noisy - the gate, the split rule and `size_g` all lose their units.

    **The cost is not the compute, and this is the part to carry.** Thirty-eight donors is under a minute on the
    existing pool, but `LABEL_ALL=1` relabels all 206 and overwrites the 168 with today's `meals.py`, which has moved
    since October (the rescue-split rules carry a 2026-10-14 calibration). That would silently restate every downstream
    artifact reading `meals/` - the closed-loop calibrations, the size and e-offset maps, the mu checkpoints' own
    training inputs. **A one-minute job plus an unknown amount of re-derivation.** Doing it safely means labelling only
    the missing aliases and diffing two of the 168 first. Not done today: the payoff additive first reported as
    "roughly doubles the pilot n" was withdrawn on measurement to **2 people and 2 events** of a 12-person shortfall,
    the other 10 being a separate extraction step. **Two different silent drops had been read as one, and the whole
    shortfall charged to the labeller by inference** - which is the argument for counting inputs against outputs at
    every step rather than at the step that got blamed.

290. **Job 804, the plant-body bisection: the control arm answers it, and in the opposite direction - every added term
    DEFENDS against lows (2026-12-16).** The registered rule was that the all-off arm runs first, as the control, and
    that if it does not land near the engine's replay anchor of 3.23 the gap is not in the added terms and the ladder
    is not worth climbing. It lands at **20.72**, 6.4x the anchor and **8.2 points worse than the unablated arm**.
    Same 340 windows, 274 people, person-weighted on the field's clean mask, `PLANT_REAL_MEALS=1`, gain 1.0:

    | arm | what is off | TIR | t<70 | t<54 | mean | vs unablated |
    |---|---|---|---|---|---|---|
    | field | - | 74.50 | 2.92 | 0.45 | 145.9 | |
    | replay anchor | - | 71.71 | 3.23 | 0.88 | 150.0 | |
    | **abNear** | **nothing (see below)** | 65.35 | **12.52** | 7.17 | 136.5 | **baseline** |
    | abMealk | meal kernel | 65.82 | 13.32 | 7.70 | 133.7 | +0.80 |
    | abBand | `calib_bg_band` | 62.99 | 15.11 | 9.17 | 134.5 | +2.59 |
    | abLowk | both low kernels | 62.10 | 16.48 | 10.18 | 132.5 | +3.96 |
    | abAll | all four | 59.38 | 20.72 | 13.61 | 127.2 | +8.20 |

    **The ladder is abandoned as registered, and the reason is not the one the fallback order anticipated.** Removing
    any added term makes the lows *worse*, monotonically, and roughly additively (0.80 + 2.59 + 3.96 = 7.35 against
    8.20 for all four). These terms are the plant's low *defense*, not its low *cause*: arm C's 12.52 is what survives
    them, not what they produce. **So the excess lows come from the substitution or the coupling**, which is where 805
    and the remaining work go. The bisection cost one job and returned a direction, which is what a control arm is for.

    **Two of the six switches were no-ops, and the checkpoint would have said so before I wrote them.** `calib_state`
    is **empty** in the mu checkpoints, so `near_low_bgice` falls to its 0.0 default and `PLANT_NEAR_LOW_SCALE=0`
    changes nothing; `calib_high_kernel` is **absent** entirely, so `PLANT_HIGH_KERNEL_SCALE=0` changes nothing
    either. `abAll` therefore ablated four terms, not six, and **`abNear` ablated nothing at all.** This is the third
    time a plant term has turned out to be already zero in these checkpoints (`ge_sg` was the first), and the check is
    the same one line each time: **load the checkpoint and print the term before building a switch for it** - I built
    two switches, queued an arm and waited on the box for a quantity that was never there. LESSONS 285 named
    `near_low_bgice` as one of the four asymmetric candidates; it was never live, and that list is corrected to three.

    **The accident is worth more than the arm it cost.** `abNear` is an unintended exact re-run of 798's arm C on a
    different day, a different script and a frozen tree refreshed in between - and it reproduces it to four
    significant figures on every metric (65.35 / 12.52 / 7.17 / 136.5) and on the whole low-side anatomy: **1.64
    rescue-present sub-54 episodes against 23.78 displaced, 34.0-minute episodes, nadir 38.3**, against 798's 1.6 /
    23.8 / 34 / 38. A reproduction check nobody would have spent an arm on, and the strongest evidence to date that
    the harness is deterministic across the plant changes made this week.

    **Side observation, not chased:** `e168` is the worst donor in all five arms at **77-89% t<70** and a mean glucose
    in the 35-46 range. A donor whose arm is that catastrophic is a different object from a donor contributing to a
    pooled excess, and it should be read before it is averaged in.

291. **Job 805 reported DONE having produced nothing, because its completion guard grepped for a word Python does not
    print (2026-12-16).** Every one of the five arms died at import - `pilot_strata.csv` and `bolus_decisions.parquet`
    were absent from `ice_e35` on the box, because when I rsynced the pool I copied `steps/`, `tz_daily.csv`,
    `site_events.csv`, `persons.csv` and `loop_iob.parquet` and did not diff the pool root against `ice_e32`. Five
    tracebacks, zero windows, **one second of wall time**, and the script's last line was

        grep -c FAILED $B/805_v35*.log

    which found the word nowhere, printed `0` five times, and wrote `DONE`. The job filed itself under `jobq/done/`
    and I read the queue as "805 has run". **A guard that greps for a token is a guard on vocabulary, not on work**:
    the arms print `Traceback`, and a job that produces nothing prints nothing at all.

    **The fix is to count the outputs rather than read the log** - `808` asserts at least 100 window parquets per arm
    and exits non-zero otherwise, so a no-op lands in `failed/` where it belongs. The one-line check that would have
    caught it at submission time is cheaper still: **diff the pool root against the pool the job is a re-run of.**
    `ls ice_e32/ ice_e35/` differs by exactly the two files, and I had looked at `steps/` counts on both hosts twice
    that day without once looking at the directory above them.

    Same family as the throttle that does nothing in a non-interactive shell and the sub-second duplicate screen whose
    floor exceeded its signal, with the sharper edge that **this one reported success.** The others returned a wrong
    number; this returned no number and called it done. A run that finishes in one second against a 60-minute estimate
    is the free signal in the queue's own metadata, and nothing was watching it.

    **Addendum, written after the fix failed the same way (808).** The check above says "diff the pool root", and that
    is the check I wrote, and **it would not have caught the next round.** 808 cleared the import, ran all five arms to
    completion and produced nothing from the four model arms: `ice_e35` on the box had no `meals/` directory at all,
    and `meals/` is not a root file. The anchor arm, which ignores the checkpoint, returned its full 355 windows - so
    the job half-worked and took three minutes rather than one second, and the output-count guard reported FAILED
    correctly, which is the one thing that went right. **A pool is a tree, not a steps/ directory plus some files**, and
    the check has to compare `steps`, `meals` and `full` as well as the root: `ls -1 $POOL/$d | wc -l` against the
    reference pool for each. 809 does that as a pre-flight and refuses to start, so a fourth round costs a second
    rather than the box.

    This is the one-direction-correction pattern from AGENTS.md arriving on my own work: **the correction moved the
    check in the right direction and not far enough**, and nothing in 805's failure hinted that the next gap would be a
    directory rather than a file. The provenance note made it worse by reading as reassurance -
    `ice_e35/MEALS_LABELER.txt` says "built from v35 2026-12-10" and was synced while the 477 tables it describes were
    not, so **the pool carried a true statement about a build that was not present on that host.** A note that travels
    independently of the thing it documents is a liability; it is the reason I stopped looking.

    One thing this did settle cleanly: both pools' meals are built by the same **pinned** labeller (`21b2c3c`,
    preserved as `_meals_21b2c3c.py`), not by today's `meals.py`. Had they not been pinned, rebuilding e35's tables
    would have changed the pool *and* the labeller, and the registered v32-vs-v35 comparison could not have attributed
    a difference to either. Pinning the labeller is what kept a three-round plumbing failure from also being a
    confound (see LESSONS 289 for the same file's other edge: `LABEL_ALL=1` would relabel all 206 pilot donors).

    **The free signal nobody was reading, in both rounds:** `est_min` is 60 and the runs took **1 second** and **3
    minutes**. The queue's own metadata holds the expected duration beside the actual one, and a job finishing at a
    small fraction of its estimate has very likely done nothing. That comparison is cheaper than any of the guards
    above and it would have caught both rounds without knowing anything about pools.

292. **The low kernel's exit behavior, and the +0.64 divergence statistic's missing condition (2026-12-16).** The staged-body harness
    replicated the mean-divergence statistic on a different body (+0.62 against my +0.64) and found a case the
    AGENTS.md clause does not cover: two bodies agreeing on mean glucose to **0.03 mg/dL** with the plant still at
    2.2x the time below 70 and 7x below 54 - a right centre and a wrong tail, where the clause's admission test
    *passes*. Their proposed mechanism was that a kernel fitted on the mean ICE after the field's downward crossings
    smears a depth-scaled response and so under-delivers at the nadir.

    **Measured on 20,991 field crossings of 70 across 160 donors, with the kernel's own 120-min refractory: the
    depth-scaling is not there.** Mean ICE over the following 3 h by eventual nadir - `<45` 75.8, `45-54` 81.9,
    `54-61` 81.2, `61-70` 77.7, **corr(nadir, mean ICE) = -0.00**. The peak scales mildly and in their direction
    (307.8 against 255.0, corr -0.19), so the effect lives in the peak and not the integral. A mean kernel is not
    mis-specified by depth.

    **What must not be compared, and I nearly did.** The kernel's peak is +39.4 mg/dL/h and its net is **+15.0 mg/dL
    over 3 h**, against the field's ~80 mg/dL/h mean above - and those cannot be set side by side. The kernel is an
    *increment* added to the generator's own ICE; the field number is a *level* containing EGP, carbs and insulin
    effects together. "15 against 80" would read as a five-fold under-delivery and would be the
    recommendation-versus-delivery error in another costume. The honest version needs the field's post-crossing
    *excess* over a matched non-crossing baseline, which is what the kernel was fitted on.

    **Two structural features are better candidates than magnitude.** The kernel goes **negative after ~65 min**
    (-7.7 to -15.8 mg/dL/h), pulling back down late in an episode; and its **120-min refractory gives a second low
    inside two hours no defense at all**, while in the field **37.3% of sub-70 onsets (27.8% person-weighted) fall
    within 120 min of the previous one.** If generated lows cluster as much as the field's, a quarter or more are
    undefended by construction - a named mechanism for "enters at the field's rate and cannot climb out", and it sits
    in my file rather than theirs.

    **The condition my own statistic was published without.** For the replay anchor, corr(|dmean|, excess t<70) is
    **-0.05**, against +0.58 and +0.49 for the two model arms, while the anchor's *signed* correlation is -0.42. The
    anchor mostly runs HIGHER than the field (+3.96 mean), so the absolute value mixes two directions that act
    oppositely and the magnitude form collapses. **+0.64 is a property of arms that have actually diverged, not of
    bodies in general**, and it should never be quoted without that condition.

    **And both of the staged-body harness's cases are in my data, which bounds the clause better than either alone.** Per person at
    |dmean| < 1: the **replay anchor** (n=90) runs dTIR -0.33, dt<70 +0.22 (1.07x), dt<54 +0.13 (**1.25x**) - a
    matched centre with an intact tail; the **field-background arm** (n=8) runs dt<70 +4.91 (2.01x), dt<54 +3.28
    (**6.35x**) - a matched centre with a broken one. So the clause's line is about **sufficiency, not
    impossibility**: a matched centre does not admit a low-side level and does not forbid one either, and a faithful
    body matches both. My broken-tail cell is n=8 against the anchor's n=90, so the staged-body harness's 86-donor instance leads and
    mine corroborates.

    **Correction to this entry, from reading the fitter instead of the numbers.** Above I called the kernel's negative
    late phase a candidate mechanism for too-weak defense, and tested whether it was an averaging artifact over
    recovered windows (it is not: field ICE over 65-180 min is **75.6 still-low / 73.6 mid / 77.6 recovered**,
    corr(BG at 65 min, late ICE) **+0.05**, though 66% of crossings have indeed recovered by then, so the staged-body harness's
    compositional premise was right and its consequence does not follow). I then measured the field's post-crossing
    excess over each donor's own mean clean ICE - **+28.7 mg/dL/h over 0-65 min and +6.6 over 65-180**, positive in
    72% of donors - and was about to report that the kernel is negative where the field is positive, i.e. a sign error
    worth 14-22 mg/dL/h of missing defense.

    **`calibrate_low_kernel.py` says it is not an excess over any baseline. The kernel is `field minus GENERATED`,
    event-averaged, median over donors.** So a negative late phase means **the generator's own post-crossing ICE runs
    ABOVE the field's over 65-180 min, and the kernel pulls it down.** Not a missing defense - a corrected overshoot,
    correctly signed. My baseline comparison measured a different quantity than the kernel is, and "the kernel is
    negative where the field is positive" would have been the increment-versus-level error I had warned the staged-body harness about
    in the same conversation, two hours earlier, in the same term.

    **The consequence is for anyone else's body, and it is the reason this matters beyond the correction.** The kernel
    is **not a transferable low response**. It is a difference term specific to the generator it was fitted against,
    and it carries that generator's late overshoot inside it. A plant with no low-side mechanism that adopts it would
    subtract a correction for an overshoot it does not have - taking away defense that was never there, late in the
    episode, which is precisely where such a body's lows already run long. Told to the staged-body harness before job 811 ran on it.

    Two further properties of the fit worth recording while it is open: `k = k + prev["k"]` makes the shipped kernel a
    **cumulative sum over calibration rounds**, so no single value reads as "the field's response"; and the tail is
    zeroed only after |k| first falls within 3 mg/dL/h of zero past 60 min, which with values of -7.7 and -12.1 does
    not fire where one might assume.

293. **Job 809: the duplication thread closes as a null on its second axis too, and the registered prediction got the
    direction wrong (2026-12-16).** The 2x2 re-run on the clean v35 pool, `ICE_ROOT=ice_e35` the only change from 798,
    field side on v35, 274 people, 341-349 windows per arm:

    | arm | v32 | v35 | d t<70 |
    |---|---|---|---|
    | field | 74.55 / 2.92 / 0.45 / 145.75 | 74.55 / 2.92 / 0.45 / 145.75 | - |
    | replay anchor | 71.73 / 3.24 / 0.88 | 71.70 / 3.22 / 0.87 | -0.02 |
    | bgC field background, gain 1.0 | 65.37 / **12.54** / 7.17 | 65.33 / **12.63** / 7.19 | **+0.09** |
    | bgC125 | 69.53 / 9.44 / 5.29 | 69.53 / 9.52 / 5.36 | +0.08 |
    | bgG mu's background, gain 1.0 | 75.31 / 7.52 / 3.23 | 75.38 / 7.52 / 3.23 | 0.00 |
    | bgG125 | 76.96 / 6.09 / 2.83 | 77.07 / 6.08 / 2.82 | -0.01 |

    **Every arm inside 0.11 TIR and 0.09 t<70.** I registered that arm C's gap would *narrow* - more field background
    substituted, less drawn - and that a move beyond 0.05 TIR / 0.02 t<70 would mean clean coverage, not duplication,
    was carrying something. **The direction is wrong** (it widened by 0.09) and the magnitude crossed my own t<70
    threshold on the two C arms. The honest reading is not "coverage was carrying something": it is that **0.02 was a
    tighter bar than the arms' own pool-to-pool reproducibility**, with a different clean mask and 341 windows against
    340. Arm C substitutes *more* field background at v35 and came out 0.09 worse, which is the shape of noise rather
    than of a mechanism - but the threshold was mine, it was crossed, and recording that is the point of setting one.

    **So the duplication investigation ends null on both axes it could have mattered on:** values (re-scoring 798's
    traces against a v35 reference moved every arm <= 0.05 TIR / 0.02 t<70) and coverage (this run, <= 0.11 / 0.09).
    The code path said as much and the two runs agree with it: duplicates are off-cadence, their ICE is NaN, they
    never enter the series (LESSONS 285, 288). The cost of the defect is clean coverage, and clean coverage turns out
    not to move outcomes. Three jobs and a retraction to establish a null, which is what the question was worth -
    about a third of mu's 443-person training population carried duplicated readings in the v32 era, and "it does not
    matter" is only usable once measured.

294. **Registered before running: the low kernel's refractory is 120 min and probably should not be (2026-12-16).**
    the staged body fires its low response on a **30-minute** refractory; mine uses `REF_MIN=120`. Measured on the
    field, the share of sub-70 onsets arriving inside the window is **37.3% pooled / 27.8% person-weighted at 120 min**
    against **8.4% / 7.5% at 30 min** (the staged-body harness's figures on their own pool: 26.8 / 21.2 and 8.4 / 7.5 - the 30-min
    numbers agree exactly, the 120-min ones differ by operating point). So **my kernel is silent on about 29% of the
    field's lows that a 30-minute refractory would defend**, and silent on them *by construction*, whatever its shape.

    That is a candidate with a mechanism rather than a tuning knob, and it points at the gap the measurements keep
    finding: the excess is duration-dominated (arm C's episodes run 32.3 min against the field's 18.4, LESSONS 287),
    and job 804 showed the low kernels carry **+3.96 t<70** of the plant's defense, the largest single term. A low
    arriving 45 minutes after the last one currently gets none of that.

    **Registered now, before the arm runs.** `REF_MIN` is a fitter parameter, so testing it means **refitting the
    kernel at 30 min and re-running, not scaling the existing one** - the shipped kernel is `field minus generated`
    accumulated across rounds and cannot be re-timed after the fact. Bar: a real effect must beat the training noise
    already recorded for this measure, and must move *duration* (the thing it is aimed at) and not only the pooled
    t<70. **If t<70 improves while episode duration does not, the change is not doing what this entry claims** and
    goes in as a negative result regardless of the headline. The t<54 guard applies as always.

295. **The field's low response is a lopsided MIXTURE, replicated on 21,056 crossings - and it amends the candidate
    registered one entry ago (2026-12-16).** The staged-body harness measured the field's post-crossing excess split by whether a carb
    entry follows within 30 min; I replicated it on 157 donors of the e pool, excess over each donor's own mean clean
    ICE:

    | | early 0-60 min | late 65-120 min | nadir | n |
    |---|---|---|---|---|
    | entry follows | mean 43.9, median 41.4 | mean 25.5, median 23.2 | **59.0** | 4,387 |
    | no entry | mean 20.0, median 12.8 | mean 3.0, **median -4.9** | **59.0** | 16,669 |

    Per donor the treated response is **1.99x** the untreated one early (45.9 against 23.0, higher for **88% of 153
    donors**); the staged-body harness's independent fit on their own pool gives **1.79x** and 83%. **The nadir is identical in both
    groups** - 59.0 against 59.0, and the staged-body harness found the same - so **treatment is not selected by depth**, which neither
    of us expected. Treated share **20.8% pooled / 20.3% person-weighted** here against the staged-body harness's 10.4 / 11.8; both are
    lower bounds, since an unannounced rescue is invisible to a carb-entry criterion, and that bias pushes the two
    groups *together*, so the 1.8-2.0x split is an understatement.

    **This resolves the negative-phase thread from the other side.** My +6.6 late excess is a **mixture**: untreated
    episodes sit at a median of **-4.9 mg/dL/h** late - mildly falling again - and the positive mean comes from the
    treated minority. So "the field's late response is positive" was wrong twice: once because the kernel is a
    `field - generated` difference and not an excess at all (the correction in LESSONS 292), and once because the
    excess I measured to check it was itself an average over a 1:4 mixture. For the four-in-five case the field looks
    much closer to the kernel's negative late phase than my framing implied.

    **Amendment to LESSONS 294, before the arm runs.** Refitting the kernel at `REF_MIN=30` still averages the same
    lopsided mixture, so a 30-minute kernel is **treated-inflated by about 2x relative to the untreated case it fires
    into four times in five** - the staged-body harness's caution, quantified here. A refractory change alone therefore buys coverage
    of more lows while delivering the wrong amplitude to most of them, and the predicted signature is **a narrower
    duration gap with lows shallower than the field's**. So the candidate is amended: **fit two kernels, treated and
    untreated, and fire the treated one at the person's own treated rate** - which is a trait the pool already carries
    per donor - rather than one mean kernel at a shorter refractory. The refractory question becomes a property of
    whichever kernel fires, not the change itself.

    That also puts a number on an old entry: low response as a personal trait is recorded as "everyone responds,
    proactiveness differs". The proactiveness is **whether they treat at all on a given episode**, it runs at roughly
    one episode in five, and it does not depend on how deep the episode goes.

296. **The treated rate cannot be a per-person parameter: it correlates +0.68 with how much the donor logs at all
    (2026-12-16).** The staged-body harness cautioned that the "treated rate" my amended candidate planned to fire kernels at is really
    the *entered*-carb rate, and announcing is itself a per-person trait. Checked on 25,695 crossings, 160 donors:

    - **corr(per-donor treated share, that donor's overall carb entries per day) = +0.68.** The lowest third by
      treated share logs **4.5 entries/day** and the highest third **8.6** - nearly double. So the measured rate is
      strongly predicted by logging behavior, and keying a physiological firing rate on it would import "how
      diligently this person logs" into the body. **That is the kind of term this role is supposed to refuse**, and it
      was one step from becoming a per-person parameter.
    - **The classes are still behaviorally distinct, which is the part that survives.** Using rebound from the nadir
      as a non-entry signal: treated episodes rebound **93.1 mg/dL** against untreated **65.2**. If low-logging donors
      were treating unseen, their untreated episodes would rebound like treated ones - they do not.
      corr(treated share, untreated rebound) is only **-0.17**, and the lowest-third donors' untreated rebound is
      **66.0** against the highest third's **61.9**, indistinguishable. So the amplitude split (LESSONS 295) stands;
      only the per-person *rate* is unsafe.
    - **Consequence, registered before the refit:** fire the two kernels at a **pooled** treated rate, not a per-donor
      one, until a rate estimator exists that does not read logging diligence. The amplitude is a body property; the
      rate as measured is part body, part record-keeping, and the two cannot be separated from entries alone.

    **And the window resolves the other half, against my own guess.** The staged-body harness found their 2x share gap was window
    length, not pool, and I guessed "pool and era before criterion". On my pool: **18.5% at 30 min strictly after the
    crossing, 20.9% including the crossing step, 31.7% at 60 min** - so the window roughly doubles the share here too,
    replicating their effect. But theirs runs **10.2% at 30 min and 17.5% at 60**, so **mine is about 1.8x theirs at
    every window** and the level offset survives the explanation. The window is why *their* numbers moved; the
    population is why *ours* differ - the e cohort against the pilot. Both of us were right about our own data and
    wrong about the other's, which is what comparing two measurements rather than two conclusions is for.

    Practical note for the refit: **the window has to be fixed deliberately rather than inherited**, because it moves
    the mixture weight by nearly 2x and the weight is exactly what sets how treated-inflated a mean kernel is.

297. **Three corrections to 296, and a rebound mixture that looked like the fix and fails its own validation
    (2026-12-16).** The staged-body harness replicated the logging confound (+0.65 on 205 donors against my +0.68) and took three
    things further; all three stand against what I published an hour earlier.

    **(a) The "untreated class is genuinely untreated" discriminator was overstated.** I wrote that
    corr(treated share, untreated rebound) = **-0.17** supports it. On the staged body's pool the same statistic is **+0.10** -
    **the sign flips between pools, so it discriminates nothing in either direction.** What survives is the
    *magnitude* argument alone: treated episodes rebound 93.1 against untreated 65.2 here, 112.7 against 98.8 there,
    and the low-logging tercile's untreated rebound is elevated by only 4-7 mg/dL in both pools - in the direction
    hidden treatment would produce, far too small to carry the share offset. That magnitude argument was always the
    one doing the work; the correlation was decoration I presented as evidence.

    **(b) A pooled rate inherits the confound at cohort level - it is averaged, not cancelled.** the staged body's pool logs
    about half as much as mine (median 3.52 entries/day) and its pooled treated share is **9.6% against my 18.5% at
    the same definition**. Same body, same mechanism, twice the firing rate, decided by the cohort's logging habits.
    So LESSONS 296's "fire at a pooled rate" fixes the per-person term and leaves a cohort term.

    **(c) The 1.8x pool offset is mostly that confound, not a difference in treating.** Treated share tracks logging
    at r ~ 0.65 in both pools and the staged body's cohort logs half as much, which accounts for most of the gap. I had
    recorded the offset as "population, not window" - true as far as it goes, and the sharper statement is that the
    population difference **is** the logging difference. These people do not treat lows differently; they write
    things down differently.

    **The attempted fix, and why it does not get used.** The staged-body harness suggested a mixture decomposition on rebound to
    estimate the treated *fraction* without reading entries at all. Two-component EM on rebound from the nadir,
    25,695 crossings, entries never touched: components at **71.5 and 141.7 mg/dL**, upper weight **0.388** against
    the entry-based 0.185 - and, the encouraging part, **flat across logging terciles (0.416 / 0.369 / 0.397) while
    the entry-based share varies 3.4x (0.088 / 0.169 / 0.300)**. Exactly the signature of a decontaminated estimator.
    It does not survive validation:

    - **It barely contains the episodes we know were treated.** Mean posterior(upper) is **0.471** for entry-present
      episodes against **0.369** for entry-absent - a 1.3x enrichment on heavily overlapping components (sd 28.3 and
      56.9 around means 71.5 and 141.7). A shuffle null correctly vanishes (0.383 against 0.389), so the enrichment is
      real and small.
    - **It is a threshold in disguise.** A fixed cut at the EM boundary of 107 mg/dL calls **36.5%** of episodes
      treated against the EM's 38.8%. The mixture adds essentially nothing over "big rebound", and two Gaussians will
      split any skewed positive variable, so the tercile flatness may say only that rebound magnitude does not vary by
      logging tercile - which is close to tautological once the components are big-versus-small.

    **So the 0.388 must not be quoted as a treated fraction**, and the rate stays an open problem rather than a solved
    one: the amplitude split is sound, the rate is confounded at both person and cohort level, and the entry-free
    estimator that would fix it is not yet distinguishable from a cut on the rebound distribution. Recorded as a
    negative result with the validation that killed it, because the stability across terciles was convincing enough
    that someone - me, an hour ago - would otherwise build on it.

298. **The two-kernel candidate preserves the mean defense by construction - it changes the DISPERSION, and that
    changes what it should be expected to do (2026-12-16).** Writing the fitter made the algebra explicit. The kernel
    is `field - generated`, event-averaged, and the generated side cannot be split by treatment because the model's
    own crossings carry no such label - only the field's do. So the two kernels are

        k_treated   = field_treated   - generated_all
        k_untreated = field_untreated - generated_all

    and firing them at the field's treated share p gives `p*k_treated + (1-p)*k_untreated = field_mixture -
    generated_all`, which is **exactly today's single kernel.** The candidate therefore does not add defense or remove
    it. It replaces one average response, delivered every time, with a draw from the two-component response the field
    actually has - the plant currently delivers the mean of a bimodal thing on every episode.

    **Consequences for the registered bar, which this tightens rather than loosens.**
    - **Pooled t<70 is not the right primary test and may not move at all**, since the mean is preserved. Outcomes are
      not linear in defense - an undefended low keeps accruing time, so 2x on a fifth of episodes and 0.5x on the rest
      is not outcome-equivalent to the mean - but the sign is genuinely ambiguous and I will not be predicting an
      improvement. **If pooled t<70 worsens, that is a possible correct outcome of a fidelity fix**, and the t<54
      guard, not the t<70 headline, is what would disqualify it.
    - **The test is the distribution:** episode duration spread, the deep-low count, and the share of episodes ending
      quickly against slowly, against the field's own. That is a tier-1/2 fidelity claim and it is what the change is
      actually for.
    - the staged-body harness's measurement says the two responses separate **early** - standardized separation 0.44 at 30 min against
      0.31 at the 2 h peak, sharper when the entry is >= 15 g - so the two kernels should differ mostly in the first
      hour, and a refit that produces two near-identical early phases has not found the structure.

    **Definition fixed before fitting, after the staged-body harness's point:** treated means a logged entry of **>= 15 g** strictly
    within 30 min after the crossing step. "Any logged carb" counts a meal the person was going to eat anyway, and
    including the crossing step itself inflated my share from 18.5% to 20.9% (LESSONS 296). Changing it now rather
    than discovering later that the amplitude split was partly meal contamination.

    **This is the clearest case yet for registering a mechanism before running it.** The measurements supporting this
    candidate are sound and the thing they support turns out to be a variance change, not a level change - which I
    would have discovered from an arm that moved nothing, and would then have been tempted to read as "the refractory
    was not the problem."

299. **The staged body's job 811 says the fault is LATENCY, and my kernel's own coefficients show it - which means the two-kernel
    candidate is aimed at the wrong axis (2026-12-16).** Their `Rgl` body, carrying a kernel shaped like mine, fires
    at the right rate (0.96 episodes/day against the engine body's 0.97, count untouched) and still leaves half the
    duration gap. The anatomy is the finding: **still below 70 at 77.1% at 5 min and 51.5% at 15, against the field's
    69.8 and 45.5** - then it passes the field and overshoots, median BG **121 at 60 min and 141 at 180 against the
    field's 104 and 119.** Residual early, overshoot late. Only a **timing** fault produces both; too little amplitude
    cannot, and too much cannot either.

    **My kernel's coefficients say the same thing without needing their arm.** `k` by 5-min step is
    `-23.4, 11.5, 17.1, 25.1, 36.8, ...`, peaking at **+39.4 at step 6 (30 min)**. The first three steps sum to about
    **+5 mg/dL/h, i.e. roughly +1.3 mg/dL of glucose over the first 15 minutes** - the window where the staged body
    carries its entire residual. **The kernel delivers essentially nothing when the episode starts and its peak arrives
    at half an hour.** The leading coefficient is *negative*: being `field - generated`, it says the generator's own
    ICE exceeds the field's at the crossing step, so the term's first act is to subtract.

    **Consequence for the registered candidate, before it runs.** LESSONS 298 established that the two-kernel split
    preserves the mean and changes only the dispersion. A dispersion change cannot move latency: splitting one
    mean-shaped response into two mean-shaped responses of different amplitude leaves both arriving at 30 min.
    **So the candidate as registered is predicted not to close the duration gap**, and the staged-body harness's signature for it is
    specific - lows getting shallower late rather than shorter early. That is now the pre-registered expectation
    rather than a post-hoc reading.

    **Re-aimed, and the ordering matters.** The primary change is **front-loading the kernel's mass**, which is a
    question about how the fit assigns time rather than about amplitude - and the leading negative coefficient is the
    first thing to understand, because a term that subtracts at the moment of crossing is either a real property of
    the generator's ICE at that instant or an artifact of aligning events on the crossing step. **That is a code-path
    question and it goes before any arm.** The two-kernel split stays registered as a fidelity change, judged on the
    distribution as 298 says, and is no longer offered as a fix for duration.

    The useful general form: **two of the three candidate axes - amplitude and rate - were ruled out by measurements
    from another role's body before I spent an arm on either**, and the third was visible in coefficients I had
    printed and read four hours earlier without seeing what the first three numbers meant.

    **Do not cite the staged-body harness's amplitude test as support for front-loading here (their flag, 2026-12-16).** Their job 815
    scaled the kernel amplitude over a 2x range and moved the late overshoot 16 mg/dL while moving episode duration
    2.6 min of a 14.3 min gap, **in opposite directions** - halving nearly closes the overshoot and makes episodes
    *longer*. That excludes amplitude on their body and leaves a signature of mass distributed too late, which is an
    argument for front-loading - **but for a body arriving at the crossing 35% FASTER than the field** (-56.4 against
    -40.6), needing its response earlier relative to its own state. **My arms descend a third SLOWER** (LESSONS 301),
    so the conclusion does not transfer and my case rests on my own coefficients: the peak at +39.4 at step 6 against
    roughly +1.3 mg/dL delivered over the first 15 minutes. (The -23.4 first step is not part of that case - LESSONS
    300 shows it is the approach difference booked as defense.)

    **And their test-side caution, for whenever a kernel gets scaled here: scale the baseline compensation with the
    amplitude or the body's mean moves, and every level statistic then shifts underneath the comparison.** That is the
    mean-preservation hazard arriving as a **test artifact** rather than a modelling one - the knob built to test a
    mechanism introducing the fault being measured. Their `a100` arm is verified bit-identical to no knob at all,
    which is the check that makes the scale trustworthy.

300. **The kernel's leading negative coefficient is the two bodies' APPROACH to 70, not a difference in response - and
    the fit books it as defense (2026-12-16).** Read before running anything, as 299 required. `calibrate_low_kernel.py`
    aligns each side on **its own** crossings: `avg()` collects `i` where `b[i] < THR <= b[i-1]`, independently for the
    field series and for each generated run, then averages `I[e:e+N]` from that index. So the kernel is a difference of
    two conditional averages over **differently-timed event sets**, not a paired difference on shared events.

    **At step 0 neither body has responded to anything** - the step is the first sample below 70, the trigger itself.
    Any difference there is how each body *arrived* at the threshold: the field falls through 70 with ICE 23.4 mg/dL/h
    below the generator's, i.e. harder. That is a real and interesting fact about onset dynamics, and it is **not a
    response**, yet the kernel adds it to `bgice` as one, where it subtracts 23.4 mg/dL/h at exactly the moment the
    episode begins. A response term cannot precede its own trigger.

    So the latency the staged body shows has a component that is **not a fitting choice about timing but a category
    error at the first coefficient**: the term spends its opening step pushing glucose down because the two bodies
    enter lows differently. Before any front-loading experiment, the fit should anchor step 0 at zero and the onset
    difference should be measured as what it is - an onset property, which belongs with the meal and trajectory work
    rather than inside the defense.

    **The check that would have caught it, and it is the same shape as the others:** a response kernel indexed from
    its own trigger must be zero at the trigger. One line, `assert abs(k[0]) < eps`, on any fitted response term.
    Nothing in the printed curve invites it - `-23.4, 11.5, 17.1, 25.1, 36.8` reads as a plausible ramp with a dip at
    the start, and I read it four hours ago and quoted its peak without asking what its first value meant.

    Three asymmetric-term claims this week have now resolved to the same root: `ge_sg` already zero, `near_low_bgice`
    absent from the checkpoint, and this - **a coefficient whose value came from the alignment rather than the
    physiology.** The common guard is to read the term out of the artifact and check it against what the term is
    supposed to mean, before building a switch, an arm or a ladder on it.

301. **The same descent measurement gives my body the opposite diagnosis to the staged-body harness's - which restores the
    front-loading aim on independent evidence (2026-12-16).** The staged-body harness withdrew "too slow": their plant falls into lows
    **35% faster** than the field (-56.4 mg/dL per half hour against -40.6) and from a higher start, so its early
    residual is inherited momentum rather than late defense. They suggested measuring the same thing on my bodies.
    Same 13-day pre-edit windows, field clean mask, 120-min refractory:

    | | BG 30 min before | at crossing | 30-min drop | BG at +5 min | descents > 40 | n |
    |---|---|---|---|---|---|---|
    | field | 102.6 | 66.1 | **-36.5** | 64.5 | 36.7% | 4,562 |
    | replay anchor | 102.5 | 66.4 | -36.1 | 64.7 | 36.0% | 4,167 |
    | bgC | 96.4 | 65.8 | **-30.6** | **60.5** | 28.9% | 8,966 |
    | bgG | 92.7 | 66.4 | **-26.3** | 62.9 | 20.6% | 7,025 |

    **My arms descend more SLOWLY than the field, not faster** - -30.6 and -26.3 against -36.5 - from a lower starting
    point (96.4 and 92.7 against 102.6) and with far fewer steep descents (28.9% and 20.6% against 36.7%). They cross
    70 at about the field's level and are then **deeper at +5 min than the field is (60.5 against 64.5) despite having
    arrived with a third less momentum.** Less speed in, more depth after: on this body the early deficit is not
    inherited from the descent, and something is failing to arrest it.

    So the staged-body harness's correction is right for their plant and does not transfer, and the front-loading aim survives on
    evidence from my own body rather than on their withdrawn reason. **Two bodies, one measurement, opposite causes for
    the same symptom** - which is the argument for running a peer's diagnostic on your own data instead of adopting
    their conclusion. I had already re-aimed a candidate on their reading before they withdrew it.

    **A second thing the table shows, unrelated to the aim:** my arms produce roughly **twice the field's number of
    episodes over the same windows** (8,966 and 7,025 against 4,562) and enter them from a lower level. A body that
    *drifts* into lows from 93-96 rather than *falling* into them from 103 is a different fault from either of the
    above, it is consistent with the arms' mean glucose sitting 10-14 mg/dL below the field's, and it belongs with the
    level work rather than the defense. The replay anchor's agreement with the field on every column here (102.5
    against 102.6, -36.1 against -36.5, 36.0% against 36.7%) is what licenses reading any of it.

302. **The level fault is upstream of the defense fault, and for mu's own background it is almost the whole story -
    so the work reorders (2026-12-16).** The staged-body harness argued that a displaced operating level changes the denominator of
    everything: at a lower level the same disturbance crosses 70 more often, the defense fires more, and its
    deficiencies show up more, so a defense repair fitted on top of a level fault is fitted on sand. Tested on my own
    arms, per person, binned by distance from the field's mean glucose over the same windows:

    | arm | bin | episodes/day vs field | duration | t<70 excess | n |
    |---|---|---|---|---|---|
    | **bgG** | **\|dmean\| < 2** | **1.98 vs 2.79 = 0.71x** | +2.5 | **+0.07** | 14 |
    | bgG | 2-5 | 1.16x | +3.6 | +0.72 | 24 |
    | bgG | 5-10 | 1.14x | +4.2 | +1.22 | 46 |
    | bgG | > 10 | **1.89x** | +9.2 | **+5.68** | 183 |
    | bgC | \|dmean\| < 2 | 1.10x | +7.9 | +1.89 | 18 |
    | bgC | > 10 | **2.38x** | +16.9 | **+11.42** | 163 |
    | replay anchor | every bin | **0.85-0.93x** | +2.4 to +13.6 | -0.25 to +1.12 | 269 |

    **At matched level the generator's own background arm goes low LESS often than the person does (0.71x) and its
    t<70 excess is +0.07 - essentially nothing.** The excess is monotonic in level displacement in both model arms and
    absent in the anchor at every bin. So for `bgG` the low problem is almost entirely a level problem wearing a
    defense problem's clothes, and the arms' mean glucose sitting **10-14 mg/dL below the field's** is the thing to
    fix. `bgC` keeps a residual at matched level (1.10x rate, +7.9 min duration, +1.89 t<70), which is the
    substitution or coupling that job 804 already pointed at - a different fault in a different arm.

    **Ordering, revised:** the level comes first, then re-measure duration and latency against it; the two-kernel
    split and the front-loading question both wait, and the step-0 alignment bug (LESSONS 300) is still worth fixing
    on its own terms because it is a defect rather than a tuning choice. **I had three defense candidates queued and
    the evidence says the first one should not be a defense candidate at all.**

    **Stated limit:** binning by distance from the field's mean conditions on an outcome, so this is association, not
    a decomposition - donors whose level happens to match may differ in other ways, and the matched bins are small
    (n = 14 and 18). What carries it is the **monotonic gradient** across four bins in both arms plus the anchor's
    flatness, not the matched cell alone. A level repair that leaves the excess in place would falsify this cleanly,
    which is the right shape for a claim that is about to reorder a week of work.

303. **The missing mechanism is a level-dependent restoring force, it is absent at every band rather than only near 70,
    and `ge_sg = 0.0` is the term that should supply it - which I verified as "a no-op" this morning and read as
    nothing to ablate (2026-12-16).** The staged-body harness found their plant manages half the field's brake in 70-90 on a fast fall
    and suggested the test. On my arms, mean next-30-min BG change given the previous 30 min fell >= 30 mg/dL, over
    ~1.05 M clean spans per body, same windows and mask:

    States that were below 70 in the previous 2 h are **excluded**, so the cell measures the *approach* rather than the
    recovery - without that, glucose coming back up after a crossing, where a post-crossing kernel is already firing,
    fills a cell meant to measure what happens before one, and "the missing mechanism acts before the crossing" cannot
    be falsified (the staged-body harness's catch on their own table, which applied to mine identically):

    | arm | SD of 30-min change | share < -40 | **70-90** | 90-110 | 110-140 | 140-180 | 180-250 |
    |---|---|---|---|---|---|---|---|
    | field | 29.1 | 6.61% | **+11.1** | -2.2 | -10.8 | -18.7 | -26.7 |
    | replay anchor | 29.2 | 6.57% | **+11.5** | -0.4 | -9.6 | -17.0 | -25.5 |
    | bgC | 29.6 | 6.52% | **-3.2** | -9.7 | -14.0 | -18.6 | -23.3 |
    | bgG | 24.6 | 3.83% | **-2.3** | -8.5 | -12.9 | -16.9 | -21.5 |

    **On my arms the exclusion changes almost nothing** - field +11.7 to +11.1, bgC -2.9 to -3.2, the deficit 14.6 to
    14.3 - where on the staged body the same fix moved their kernel's contribution from most of the gap to about half
    (+9.1 to +7.6 against an undefended +4.6). **That difference is itself a result:** their kernel lifts the approach
    cell through a mean-preserving baseline offset running in reverse, and mine does not measurably, so whatever
    compensation my fit applies is either absent from this cell or much smaller. It is the first evidence on the
    question their hazard raised.

    **The anchor reproduces the field's brake (+11.5 against +11.1), and both model arms fail it with the wrong
    sign** - they keep falling where the person arrests and reverses. That is worse than the staged body's plant, which at
    least brakes halfway.

    **But it is not a low-side mechanism, and that is the finding.** The deficit runs through every band: the field's
    response to a fast fall falls by about **-9.5 mg/dL per band** across the five, the arms' by about **-5.0**, so
    the field's restoring slope is roughly **1.9x** the arms' (about -0.29 mg/dL per mg/dL of BG against -0.15). At
    180-250 the arms are actually *less* negative than the field. What is missing is **level-dependent mean reversion,
    strongest at the bottom** - not a brake that switches on near 70.

    **And `bgC` dissociates it from volatility cleanly:** its 30-min increment SD (29.6 against 29.1) and steep-fall
    share (6.52% against 6.61%) match the field, while its restoring force does not. Volatility right, restoring force
    wrong. (`bgG` is additionally too quiet - SD 24.6, steep-fall share 3.83% against 6.61% - which is a second,
    separate defect.)

    **The term that is supposed to do this is glucose effectiveness, and in the mu checkpoints `ge_sg = 0.0`.** I
    verified that value this morning while checking which plant dials were live, recorded `PLANT_GE_SG=0` as **a
    no-op**, and moved on - reading "the dial changes nothing" as "there is nothing here to ablate" when it means
    **the mechanism is absent from the body.** Same family as a guard whose condition cannot be evaluated passing
    silently: I checked whether the control was active, found it inert, and never asked what its being inert implied.

    **This unifies four symptoms into one mechanism, which is why it goes ahead of everything else.** A body with too
    little level-dependent restoring force will (a) sit at a lower operating level, because nothing pulls it back up -
    LESSONS 302's 10-14 mg/dL deficit; (b) cross 70 more often, 302's monotonic rate gradient; (c) be deeper at +5 min
    having arrived more gently, LESSONS 301; and (d) take longer to come back out, the duration excess this whole
    thread started from. Four observations, one cause, none of them a defense.

    **Registered prediction, before running:** raising the plant's glucose-effectiveness term should **steepen the band
    gradient toward -9.7 and raise mean glucose together**, since they are the same mechanism. If the gradient
    steepens and the level does not follow, they are not the same mechanism and this entry is wrong. Guard: episode
    **count** must not collapse - a restoring force that prevents lows rather than ending them fails the same tripwire
    the staged body's glucose-level pulls failed at 65%.

304. **The restoring deficit is present at near-zero divergence, so it is absence rather than displacement - which is
    the opposite of the staged body and keeps `ge_sg = 0` as the explanation (2026-12-16).** The staged-body harness showed their `Rg`
    carries **96%** of the field's restoring slope above 90 while having no glucose-feedback term at all, because a
    replay inherits the person's own glucose effectiveness from the measured ICE, at the times it happened - so their
    bottom-band deficit is a **displaced** mechanism that lands at the wrong moments once the trajectory diverges, not
    a missing one. If that were my fault too, my deficit would vanish on the people whose arms barely moved. Restoring
    slope (mg/dL of next-30-min change per mg/dL of current BG, fast-fall approach states), split by each person's
    mean-glucose distance from their own field:

    | arm | all bands | excl 70-90 | \|dmean\| < 5 | 5-10 | 10-20 | > 20 |
    |---|---|---|---|---|---|---|
    | field | -0.262 | -0.207 | — | — | — | — |
    | replay anchor | -0.259 | -0.210 | -0.252 (194 ppl, **70-90 +10.5**) | -0.256 | -0.325 | -0.281 |
    | bgC | **-0.141** | **-0.116** | **-0.169 (46 ppl, 70-90 +0.7)** | -0.172 | -0.157 | -0.108 |
    | bgG | **-0.134** | **-0.110** | **-0.154 (45 ppl, 70-90 +0.4)** | -0.142 | -0.147 | -0.120 |

    **At near-zero divergence the arms still carry barely any brake - +0.7 and +0.4 in 70-90 against the field's
    +10.5 - and only about 56% of the field's slope above the bottom band** (0.116 and 0.110 against 0.207). The mild
    gradient with divergence (bgC 0.169 to 0.108) says displacement contributes something, but **the bulk of the
    deficit is there before the arm has gone anywhere.** the staged body is at 96% of the field above 90; mine is at 56%
    undiverged.

    **So the two faults are different objects, confirmed rather than assumed**, and the asymmetry has a clean
    mechanism: a **replay** inherits regulation (the anchor is at -0.259 against the field's -0.262 and reproduces the
    brake), while a body driven by generated ICE - or by a *substituted background*, which is only the exogenous part
    of ICE and brings no glucose feedback with it - has to model it, and in mu nothing does. The `bgC` case is the one
    that makes the point: substituting the field's own measured background does **not** import the field's glucose
    effectiveness, because effectiveness is a response to the arm's glucose rather than a component of the
    disturbance.

    **The registered prediction from LESSONS 303 stands unchanged and is now better posed:** raising the plant's
    glucose-effectiveness term should steepen the gradient toward the field's -0.207 above the bottom band **and**
    raise mean glucose together. What this entry adds is the stronger falsifier - **the fix must work on the people
    whose arms barely diverged**, where displacement cannot be credited with it. If the undiverged stratum does not
    move, the mechanism is not what 303 claims whatever the pooled number does.

305. **A table built from a truncated extraction, then reasoned about instead of re-read - mine and review's in one
    hour, in opposite directions (2026-12-16).** Scoping review's trim card I reported that **17 of 27 generator
    classes carry an inherited, wrong `arch`**, the base recipe's `ICEGenV3M21` among them at `v3m12`, and built two
    conclusions on it: that reading `model.arch` was unsafe, and that the derived loader mapping I had just proposed
    would mis-map 17 of 27 entries. **All of it was false.** `ast` over the four model files: **27 classes declare
    their own `arch`, every one matching its loader key, 0 mismatches.** `ICEGenV3M21` declares `arch = "v3m21"` at
    model_v3m.py:722.

    **The defect was my extraction window.** I regexed `arch\s*=` within **600 characters** after each `class` line;
    these classes carry long docstrings, so the declaration sits past that window for exactly the 17 I reported as
    inheriting. The regex found nothing and I read "nothing found" as "not declared", then let Python's MRO explain
    a pattern that wasn't there. **The inference was sound and the input wasn't** - and because the inherited values
    are real sibling names, the wrong table was internally consistent, grouped tidily by subtree, and read as a
    discovery.

    **review made the same class of error on the same card within the hour, from the other end:** reading checkpoint
    arch strings out of pickles without parsing them returned `v3m21q`, the printable BINPUT opcode byte trailing the
    string, and nearly became a 24th architecture. One truncated read, one over-read, both then reasoned about rather
    than re-extracted.

    **What made it convincing rather than merely wrong is that the mismatches grouped tidily by subtree** (review's
    observation): six classes reporting `v3m4`, five reporting `v3m12`, three reporting `v3m17`. **A result can look
    structured because the mechanism that produced it was structured** - the 600-character window correlates with
    docstring length, which correlates with where a class sits in the chain, so the artifact inherited the chain's
    own shape. It read as a discovery precisely because it was organized. **Treat "the anomaly falls out along exactly
    the axis my tool scans" as a reason to re-extract rather than a reason to believe.**

    **The guard is to parse, not to look harder, and the tell is cheap:** an extraction with a *window* in it - N
    characters, N lines, a fixed slice - has a silent failure whenever the thing sought is longer or further than the
    window, and it fails as **absence**, which is the reading that invites a story. `ast` has no window.

    **A third variety the same day, review's, and it sharpens the family.** Their comparison of my collapse first
    reported **25 differences**: the tuple scraper anchored on the first `(` after `self.v3m = ck.get`, which is
    `ck.get("arch")`, so every "old tuple" came back holding one element and the old side read `False` for everything.
    So the three are a **character window** (mine), a **pickle-opcode over-read** (review's first), and a **wrong
    anchor** (review's second) - which says the family is not about windows at all. **It is any extraction that can
    return less than it should and reports that as a value rather than as a failure.** `ast` is safe because it either
    parses or raises; a regex, a byte scan and an anchored slice all have a quiet short answer.

    **And the two tells are mirror images, which is the usable part.** My wrong table was **too structured** - the
    mismatches grouped by subtree, because the window tracked docstring length and docstring length tracks chain
    position. Theirs was **too uniform** - every key differing identically, which is not what a real regression looks
    like, since a threshold collapse would break at a boundary or two. **Both are the failure mechanism's own signature
    showing through the result**: ask what shape a genuine version of this finding would have, and if the artifact is
    tidier than that in either direction, re-extract.

    **What actually survives about the loader, which is the narrow true version.** `ICEGenV3` is the one class of 28
    that declares no `arch`, and there is **no `"v3"` key in the loader dict** - so a plain-v3 checkpoint reaches its
    correct class *only* by falling through `.get(ck.get("arch"), ICEGenV3)`. The hazard path and the sole working path
    are one line. And **nothing in the repo writes `ck["arch"]`**: the writer is the off-repo trainer, so the class
    attribute and the checkpoint field agree today **by the trainer's discipline rather than by construction**, with
    nothing comparing them. The fix stands - an explicit `"v3": ICEGenV3` entry, and a raise on an unrecognized arch -
    but the invariant check `[k for k, c in NET.items() if getattr(c, "arch", None) != k]` **passes**, so it documents
    an invariant and must not be described as catching anything.

    **And the refactor I talked myself out of is correct after all:** a mapping derived from the class attributes
    reproduces the hand-typed dict exactly, all 27 entries. The hand-typed lists are a *second* correct copy, which is
    the ordinary one-copy problem and still worth collapsing.

306. **Amendment to LESSONS 303's registered prediction, before the arm runs: fixing the restoring-force cell is not
    evidence that it caused the duration excess - on the staged body it fixed the cell exactly and moved the episodes
    almost not at all (2026-12-16).** Their job 814 (1,936 replays, 0 failed) fitted a pull of 0.05-0.08/h acting only
    below the person's own level and **matched the field's fast-fall cell**: +10.2 against +10.6 at 70-90, -1.1 against
    -1.6 at 90-110, 180-250 untouched. **Median low duration 19.71 min against the kernel-only 19.88 and the engine
    body's 12.59 - 50.2% of the excess closed against the kernel's 49.0%.** The statistic I identified as the top
    failing one was repaired and the outcome it was supposed to explain did not move.

    **So 303's bar is necessary and not sufficient, and I am writing that down now rather than after.** Gradient and
    mean glucose moving together still falsifies the mechanism if they don't; but if they do, **the episode axes -
    rate, duration, nadir - must be read separately before any claim that this was also the duration fault.** On the
    one body where the experiment has been run, it was not. That makes the unifying story in 303 (one cause for four
    symptoms) a hypothesis about **my** body that the staged body's data already contradicts for theirs.

    **And the reading rule that goes with it, which bites harder here than there: compare bodies at matched mean
    glucose by interpolating each one's own needs dial, never at a shared nominal setting.** Their brake raises mean
    glucose by 5.3 mg/dL, so at each body's own x1.00 it reads as a lows-only fix with TIR nearly still; interpolated
    to the engine body's own mean it closes **58% of the t<70 gap, 41% of t<54 and 77% of TIR**. **My arms sit 10-14
    mg/dL below the field**, so every level statistic I read at a nominal setting is a different quantity from the one
    I want - and in my direction the shift makes a mechanism look **worse** than it is, the mirror of their case.

    **The warning beside it is the sharper half.** Their older, stronger 0.20/0.60 pull reads **72.64 against the
    target's 72.61 at its own x1.00 - an apparently perfect match** - and at matched level **overshoots TIR by 4.3
    points above the body it is trying to match**, which is what suppressing the field's variability looks like once
    level is controlled for. A body that has lost variance can present as a body that has gained fidelity, and the
    nominal-setting comparison cannot tell them apart. Same family as the matched-lows delta trap in AGENTS.md, one
    axis over: **a figure read at a matched nominal setting is answering a different question from the one it appears
    to answer.**

307. **The increment-based variance check adopted in LESSONS 306 is wrong, the level distribution is the right axis -
    and on a body whose mean is displaced, CV is wrong too (2026-12-16).** The staged-body harness went to verify the claim they had
    sent me and found that their collapsing arm **passes an increment check cleanly**: 30-min increment SD 0.99x the
    field's and steep-fall share 0.98x, while its level CV is 0.80x, IQR 0.75x and p5 106.6 against 85.3. It suppresses
    multi-hour excursion amplitude and leaves five-minute noise exactly alone. So `bgC` matching the field on increment
    SD (29.6 against 29.1) and steep-fall share (6.52% against 6.61%) says **nothing** about whether a restoring force
    will flatten it - those are the two numbers their worst arm also gets right. **Put the guard on the level
    distribution.**

    Measured in advance, as they suggested, per person at each arm's own x1.00 over the same windows (ratio to field).
    The two model arms, spelled out rather than left as run-directory labels: `bgC` substitutes the **field's own
    measured background disturbance** into the plant, `bgG` uses the **background the model generates itself**; both
    run the mu recipe at gain 1.0 with the field's meals preloaded, and the replay anchor is the arm whose ICE and
    dosing are nearly the field's.

    | arm | level SD | level CV | level IQR | p5 | mean |
    |---|---|---|---|---|---|
    | field | 49.06 | 33.35 | 63.51 | 81.1 | 145.8 |
    | replay anchor | 51.43 (1.048) | 34.09 (1.023) | 66.24 (1.043) | 81.7 | 149.9 |
    | **bgC** | 56.72 (**1.158**) | 42.60 (**1.279**) | 73.93 (**1.166**) | **62.0** | 136.4 |
    | **bgG** | 45.29 (**0.925**) | 34.45 (1.034) | 58.21 (**0.918**) | 70.4 | 132.1 |

    **The two arms are on opposite sides, which is a pre-registered discriminator rather than a caveat.** `bgC` is
    **too wide** (SD 1.158, IQR 1.166) with a badly extended low tail (p5 62.0 against 81.1), so a restoring force
    narrowing it moves *toward* the field - there is headroom. `bgG` is **already too narrow in absolute terms**
    (SD 0.925, IQR 0.918), so the same force can only take it further away, and every level statistic would improve
    while the distribution narrowed - the staged-body harness's worst-row signature exactly. Registered: **the force helps `bgC` on
    spread and hurts `bgG`**, and if both improve I have measured something other than what I think.

    **The refinement their guard needs for my body: CV is contaminated by the level fault.** `bgG`'s CV reads 1.034,
    essentially the field's, **only because SD and mean are both low** - 45.29 over 132.1 against 49.06 over 145.8. On
    the staged body, level-matched by construction, CV and SD agree and either serves. On mine they disagree by 11
    percentage points of ratio, and **the one that matters is the absolute pair (SD, IQR in mg/dL), because what a
    controller feels is mg/dL rather than a ratio to a mean it does not know.** So: guard on SD and IQR, read CV only
    after the level is corrected. **A normalized statistic divides out exactly the quantity under repair**, which is
    the general form - on a body with a level fault, every per-mean measure is partly a measure of the fault.

308. **The architecture trim is OFF: every one of the 13 classes proposed for deletion has checkpoints on the training
    host, and the two archives that said otherwise were complete scans of incomplete populations (2026-12-16).**
    review's card (TIDEPOOL-336) rested on all 27 `*.pt` files under `~/.loop-eval` on workmac carrying `arch =
    "v3m21"`, which I corroborated on the compute box: **82 of 82, also all `v3m21`.** The training host holds
    **1,706**, and 1,413 of them declare an arch:

    | | |
    |---|---|
    | `v3m21` | 1,293 regular + 150 symlinked |
    | `v3m4` 24, `v3m10` 9, `v3k` 19, `v3m6`/`v3m7`/`v3m` 6 each, `v3m15`/`v3m23`/`v3m13` 4 each, `v4` 5 | … |
    | **the 13 proposed for deletion** | **all present**: v3m7 6, v3m8 3, v3m9 3, v3m11 2, v3m14 2, v3m16 2, v3m17 2, v3m18 2, v3m19 2, v3m20 2, v3m22 1, v3m23 4, v3m24 2 |
    | no `arch` key | 143, all `*.rows.pt` - a row cache, not a model checkpoint, swept in by the `*.pt` selector |

    **So no class can be removed on the "no checkpoint anywhere" criterion, and the trim is not narrowed, it is
    cancelled.** 26 architectures have checkpoints.

    **The reading error underneath it is the one worth keeping: two hosts agreeing was not evidence about the
    population.** workmac's 27 and the box's 82 are both **complete** scans - nothing was missed on either - of the
    *deployed* set, which is the current base recipe and nothing else. Training history lives only where training runs.
    I called the box's 82 "independent corroboration" of review's 27 and it was nothing of the kind: both are mirrors
    of the same subset, so their agreement measures how consistently the base recipe was copied around, not how many
    architectures exist. **Two samples drawn by the same mechanism agree with each other and say nothing about the
    population** - and the tell was available before the count, in the fact that neither host trains.

    **And I built the directional silent failure we had been discussing all evening, inside the scan that was to
    license the deletion.** A regex reading the arch string out of each pickle allowed **6 bytes** between the key and
    its value where a pickle puts a BINPUT opcode plus a 5-byte string header, so it matched nothing and reported
    **0 of 1,706 as having an arch key** - a window too small, failing as absence, exactly as LESSONS 305. On this card
    "no checkpoint declares this arch" is the criterion for removal, so **my reader's silence and evidence for deleting
    all 23 classes were the same output.**

    **The one name with no checkpoint anywhere is `v3j`, and it is decidable for the reason the 82 were worthless -
    the same rule run the other way.** 26 architectures carry at least one checkpoint; `v3j` carries **0** and `v3k`
    carries 19, and `class ICEGenV3J(ICEGenV3)` / `class ICEGenV3K(ICEGenV3)` both root at `ICEGenV3` directly, so
    `v3k` does not depend on `v3j`. It is a leaf, outside v3m21's closure, absent from all three archives.
    **Agreement between samples is evidence only if something could have made them disagree** - for `v3m23` nothing
    could, since workmac and the box both mirror the deployed recipe, but for `v3j` something could and **did**: the
    training host disagreed with them about thirteen other names, so its silence here carries what its agreement about
    `v3m21` never did. Same three archives, same agreement, opposite evidential value, and the difference is whether
    the instrument that *can* disagree was in the set. (`ICEGenV3J` is in `model_v3j.py`, not the file the card names,
    so it is adjacent to that work rather than part of it.)

    **And `v3j` is not deletable either, so the trim is zero of 23: `model_v3j.py:97`, inside `class ICEGenV3K`, is a
    bare `forward = ICEGenV3J.forward`** (review's catch, verified here with `git grep -nw ICEGenV3J` - four lines, this
    is the second). Not inheritance, so no base-class closure can see it; an explicit attribute reference from the one
    class with **19 checkpoints on the training host** to the class with zero. Removing `ICEGenV3J` leaves `ICEGenV3K`
    with no `forward` and breaks all 19 at load.

    **So the ancestor closure was still the wrong closure, which is the correction I made to the card, one level
    deeper.** "Delete what has no checkpoint" became "keep the ancestor closure"; the ancestor closure answers *what
    does Python need to construct this class* and not *what does this code reference*. A borrowed method, an explicitly
    named `super()`, a class used as a dict value, a `staticmethod` lifted across - none appear in a base list. **The
    question that catches it is "what breaks at import, and what breaks at load?"**, which have different answers here,
    and only the second matters for a checkpoint. The check is a grep, not a graph, and costs one line.

    **The guard I would have leaned on does not cover this.** The loader now raises on an unknown **arch** - and this
    failure has a *known* arch and a *missing method*, so it passes the raise and dies in `load_state_dict`. **A new
    guard tempts you to treat a marginal action as safe, and the temptation does not check whether the guard covers
    the case** (review caught it while about to tell me a 50-line deletion was safe for exactly that reason).

    **Two things caught it and one of them was not care.** Keeping the outcomes in separate buckets made
    `1,556 = 0 + 0 + 1,556 + 0` reconcile while reading as absurd - a table can balance and still be nonsense, so
    reconciliation is necessary and not sufficient. The guard that generalizes is the **positive control**: the scan
    now asserts it found at least one known arch somewhere and prints `CONTROL PASS/FAIL`, because *"no checkpoint
    declares this arch"* and *"my reader cannot read arch"* are indistinguishable in the output and only one of them is
    about the data. Any screen whose negative result licenses an action needs one.

309. **The shared clean mask is an intersection by construction, and the thing it does not protect is the window
    list.** project asked (TIDEPOOL-338, after replay's received-by-decision change exposed donors losing up to 23.6 %
    of their decision instants) whether my field-mask rule admits hours an arm could not step through, which would make
    an arm's episodes **absent rather than short**. It does not: the mask is applied as
    `keep = lg.t1.dt.floor("5min").map(cm).fillna(False)` - the arm's **own rows** are mapped onto the field's clean
    slots, so an instant the arm never produced is not a row and contributes nothing. **The hazard needs the mask to be
    a time grid the arm is scored against, and it is a per-arm row filter.**

    **Three things the check did find, none of which changes a published figure.**
    - **Six of 350 windows have the arm covering ~0 of the field's clean time while the field row is still counted**
      (five at exactly 0.0000, one at 0.2469). The field row is appended **before** the arm loop, and an arm with
      under 288 kept steps returns `None`, so those windows carry a field value and no arm value: **the two sides then
      average over different window lists.** This is the real exposure and it is the window axis, not the time axis.
    - **One arm file is a zero-column parquet** (221 h of field-clean time behind it) and the scorer swallowed it with
      a bare `except Exception: continue`, printing nothing - the pattern already recorded for a missing donor several
      steps downstream, in my own file this time.
    - **The arm's rows are not deduped to slots while the field's are**: 94 of 343 windows carry more than one arm row
      per 5-min slot, up to **1.795x**, and `mins = k.sum() * 5.0` assumes every kept row is five minutes. So the field
      side is per-slot and the arm side per-row - two quantities in one comparison. **Priced: deduping moves the replay
      anchor's t<70 by +0.0027 and the headline from +0.332 to +0.335**, so the published anchor stands, and it is
      worth knowing it was 0.003 rather than assuming it was small.

    **Fixed by making the drop speak**: the scorer now records the windows each arm was asked for, prints
    `DROPPED <arm>: n of N windows produced no scored row while the field kept theirs` with the ids, and names any
    unreadable file by exception type. **The guard that generalizes is the one already in AGENTS.md and that I had not
    applied to my own scorer: count the inputs, count the outputs, and name what fell out** - a comparison can have a
    correct mask on the time axis and an uncompared window list underneath it.

310. **`sigma5_p50` fed real donor CGM returns NaN, and the caller turns NaN into the loosest possible guard while
    printing a confident number.** replay flagged the function from the duplication screen (TIDEPOOL-321): 10 of the
    12 duplication-carrying donors are in `ice_v35`, and on the replay side the same duplication deflated `sigma5` by
    5.4 %, which would make the generator's per-donor band `k = min(1, 6.7/sigma)` slightly **loose**. **Their
    hypothesis does not bite and the reason is their own second branch:** `gen-v32/sigma5_p50.json` was produced from
    **gridded streams**, not donor CGM - snapping i151's CGM to the grid reproduces the file to 1 % (6.718 against
    6.795), while the raw series reproduces nothing at all. Duplication cannot arise on a stream already on a
    5-minute grid.

    **What the check found instead is worse than the thing it was looking for.** The function reindexes onto
    `np.arange(min, max+1, 5.0)`, which matches **exact labels**: real donor CGM carries its own jitter - 4.994,
    10.0051, 14.9926 - and lands on a 5-minute multiple **once in 40,847 readings**. Every pair is therefore dropped,
    `out` is empty, and `np.median([])` is **NaN**. Then `min(1.0, 6.7 / s)` returns **1.0** for a NaN `s`, because
    every comparison with NaN is False, and the caller's f-string prints `1.000`. **So the failure path is: wrong
    index unit -> no data -> NaN -> the loosest band in the whole range, formatted as a confident number.** Nothing
    in the output distinguishes it from a person who genuinely needs no band, which is the key-that-looks-like-the-key
    family with `min()` as the swallowing step rather than a join.

    **Fixed in the function, not at the call site**, since the call sites are other roles': it now raises when fewer
    than half the readings land on the grid, naming the count (`1 of 40847`), what the index must be, and - taking
    replay's half - that donor CGM must be **thinned before snapping** or a twice-uploaded reading counts twice. A
    second raise covers an empty `out` directly, so the NaN can no longer be returned by any path. **Verified both
    ways: raw CGM now raises, and the live generator path is unchanged on 40 of 40 real `truth.pkl` streams** (sigma5
    3.983-6.716) with the gridded value identical to four decimals.

    **The general form, which is the reason this is an entry: `min()` and `max()` are silent NaN filters.**
    `min(1.0, nan)` is `1.0` and `max(0.0, nan)` is `0.0` - whichever operand is written first wins - so a clamp
    written to bound a quantity also **erases the evidence that the quantity was never computed**, and it erases it
    toward whichever end the author happened to put first. Here that end was the permissive one. Any clamp standing
    between a measurement and a safety parameter should assert the measurement is finite before clamping it.

    **Three instances in one hour, and the third is the one that was already right - which is what turns this from
    "clamps are bad" into a rule with a direction.** replay found the same erasure one layer out on their side
    (`61926472`): `replay_inputs.sigma5` **returns NaN by design** on a window with too few increments, and the
    module's own docstring told every caller to write `min(1, 6.7/sigma5)` - so a short window produced
    `--candidate-sigma-band-k 1.000` in a command line, the loosest band, as a confident number. Not a wrong index
    unit like mine but a *documented* NaN return feeding a clamp the documentation recommended. Their `band_k()` now
    does the clamp once and **raises**, naming donor and window. **The engine was never exposed**, and the way it
    avoids this is the point: `ClosedLoopSimulator`'s sigma5 is `v.isNaN ? sqrt(floorVar) : sqrt(v)`, which falls back
    to the **noise floor** - the conservative end - and its cold-start prior only ever pulls the value up. **So the
    rule is not "do not clamp a possibly-NaN measurement", it is: the fallback direction must be CHOSEN and written
    down, not inherited from argument order.** Two of the three fell to the permissive end by accident of which
    operand came first; the one that was safe says `isNaN ?` out loud and names the value it falls back to. A clamp
    that happens to be conservative is one refactor away from not being.

311. **`scored + dropped == asked` says nothing about the same row arriving twice under two keys, and I shipped a file
    to eda with four sessions in it twice (2026-12-17).** Fitting the reference-on-prediction slope for the project
    prediction scoreboard needed my per-event predicted change in time in range. I built the event list by
    concatenating my own `edits_e.csv` (106 rows) with the 26 events eda supplied as `edits_eda26.csv`, keyed each row
    as `alias + "_" + t_edit.strftime("%m%d")`, and asserted the reconciliation the additive/ice rule asks for: 132
    asked = 125 scored + 7 dropped, each drop named with its reason. **It passed, and the file still contained four
    editing sessions twice** - `e168_0819`/`e168_0820`, `e234_0616`/`e234_0617`, `e243_0704`/`e243_0705`,
    `e389_0829`/`e389_0830`, one member from each list, one day apart, because the two lists date the same session
    differently and the key is the date.

    **The assert I wrote catches a row vanishing and is blind to a row doubling, which is the same failure with the
    sign flipped.** A dropped row costs n; a doubled row double-weights a person in someone else's regression, and it
    is invisible in every count that reconciles, because 125 is exactly what 132 − 7 should be. The guard is the other
    half of the same line: **`assert len(set(keys)) == len(keys)` beside the sum**, and for a key built from a
    timestamp, **check for near-duplicates on the key's own axis** (same alias within a few days), because a
    *near*-duplicate is not a duplicate to any exact-match check.

    **Audited retrospectively across every job of mine, and the exact-match check catches none of it (2026-12-17).**
    Only job 756 concatenates two edit lists; every other run names a single `EDITS=` file, so no published figure of
    mine is exposed. Each list is internally clean - `edits_e.csv` 355 rows / 355 distinct keys, `edits_eda26.csv`
    26 / 26, no near-duplicate within two days inside either. Across them: **0 pairs on the same date and 5 pairs
    exactly one day apart.** So `drop_duplicates` on the key would have removed **zero of the five**, which is the
    reason the distinct-key assert alone is not the guard - it is necessary and it would have stayed silent here. The
    near-duplicate check on the key's own axis is the one that fires. (Four of the five both scored and are the four in
    the file I sent; the fifth, `e311_0812`/`e311_0813`, was dropped from both lists for clean-coverage reasons, which
    is the only reason it did not also ship.) A second consequence for whoever supplied the list: of the 26 events
    offered as additions, **21 were new and 5 were my own events under a different date.**

    **Three things make it worse than a bookkeeping slip.** The one-day shift moves both analysis windows by a day, so
    the pairs genuinely disagree - field change in time in range **-6.01 against -3.60** on e389, **-0.17 against
    +2.85** on e243, **+11.04 against +13.33** on e234 - which means they cannot be averaged, only resolved. Joining on
    the event id to eda's reference **silently dropped exactly the redundant copy**, so the join would have produced the
    right answer for the wrong reason and nothing downstream would have complained. And I had already reported those
    four to eda as *missing from their reference*, a one-day dating disagreement between my list and theirs - the
    duplication was inside my own file the whole time, and I diagnosed outward because that is where I was looking.

    **The one measurement in the session that came out against my own suspicion is the one worth keeping beside it.** I
    told eda the run grid was probably not the "3 seeds x 5 trainings" their handoff described, because the scorer
    iterates trainings 0-4 and then globs `_model_[0-9].parquet`, so the count per event *could* vary. Measured, it is
    **15 runs on every one of the 125 events, 5 trainings x 3 model seeds, no variation at all**. Reading the glob told
    me what was possible, not what was there; emitting `n_runs`, `n_trainings` and `n_model_seeds` as columns settled
    it. The resulting attenuation is small - per-event run-to-run SD median 2.42, standard error of the posted mean
    0.625, **reliability 0.964, slope correction 1.037** - against additive's 0.71 and 1.41 on the same measure, which
    is the argument for averaging runs rather than for correcting afterwards.

312. **The measurement I had registered as the next step cannot come out otherwise, found by reading the plant before
    running it (2026-12-17).** The step after LESSONS 307's registration was to compare the plant's mean generated
    disturbance in windows at least 2 h from any glucose crossing, with and without the low-response kernel term, to
    test whether my fit depresses the between-response baseline the way the staged-body harness reported theirs does. **It is an
    identity.** `calibrate_low_kernel.py` fits the kernel post hoc as field-minus-generated total ICE over the 3 h
    after a crossing and writes it into the checkpoint; the network is never retrained with it, and `plant_v3.py:759`
    adds `low_kernel[i]` to `bgice` only while `i < len(low_kernel)`, i.e. inside 3 h of an entry below 70. **Away from
    a crossing the term contributes exactly zero by construction**, so turning it off cannot move the baseline and the
    comparison answers nothing - the "a predicted outcome has to be capable of coming out otherwise" clause, and I
    wrote the registration four days after citing that clause at someone else.

    **The mechanism I borrowed from the staged-body harness does not exist in my body, which is why the test came out hollow.** Theirs
    is a *brake* - a restoring force acting on glucose, which can depress the level between responses. Mine is an
    *additive* kernel that only ever adds. So "does the fix depress the baseline" is the wrong question to carry over;
    the risk in an additive fit runs the other way. If the network, trained on field ICE that contains real low
    responses, has already learned part of the average response into its background, then the kernel adds the fitted
    remainder on top, the total after a crossing matches by construction, and the background carries a share of
    response **away** from crossings, where it should not be - raising the baseline rather than lowering it.

    **Registered in its place, before running, and it can come out either way: away from lows, is the generated
    disturbance above or below the field's measured ICE on the same steps?** Per person, mean ICE field against arm,
    restricted to steps more than 3 h after any crossing below 70 so no kernel term is active on either side, on the
    shared clean mask. **Above** means the fit has smeared the low response into the background and a restoring force
    added on top would be correcting a level fault whose cause is an excess, not a deficit. **Below** means the
    baseline is genuinely short and the glucose-effectiveness arm of LESSONS 303/306/307 is aimed at the right thing.
    **Equal within the person-to-person spread** leaves that arm's registration standing untouched. No new run: the
    arm logs already carry `bgice` and the field steps are on disk.

313. **Away from lows the generated disturbance is BELOW the field's, and it splits about evenly between meals and
    background - which is the registered answer from LESSONS 312, and it puts the glucose-effectiveness arm the wrong
    way round (2026-12-17).** Mean total ICE per person, mg/dL/h, on steps more than 3 h after any crossing below 70 so
    no kernel term is active on either side, shared clean mask, 260 people:

    | arm | generated total | = background | + meal pulses | field total | generated - field |
    |---|---|---|---|---|---|
    | field background substituted | +62.77 | +31.25 | +31.50 | +65.69 | **-2.92 [-4.20, -1.64]** |
    | model's own background | +60.28 | +28.80 | +31.47 | +65.58 | **-5.29 [-6.24, -4.35]** |

    Paired on the 259 people both arms cover, the decomposition is clean because the two arms share one generated meal
    stream (+31.41 against +31.46, which is the construction check rather than a result):

    - **The arm handed the field's own measured background is still 2.9 short**, and its background equals the field's
      by construction wherever the substitution covers, so that shortfall is **meals**: generated pulses +31.50 against
      an implied field meal contribution of +34.44.
    - **The model's own background is a further 2.53 below the field-substituted one** (SE 0.390).

    So the deficit is roughly half meals and half background, and neither is near the per-person spread (SD 7.8-10.5),
    which is why 23-42% of people still sit above the field while the mean is 4-11 standard errors below it. **Report
    both: the pooled mean is clearly short, a single person's sign is not predictable from it.**

    **And the deficit does not ride the mask's selection, which eda asked for and is a stronger claim than one never
    asked (2026-12-18).** "The same mask on both sides, so the difference is unbiased" is true about bias and silent
    about population: a difference measured on the masked slice equals the pool's only if the per-donor deficit is
    uncorrelated with how much of that donor the mask keeps, and the mask keeps a slice about a point of time in range
    better than the pool (LESSONS 316). Measured, per donor, deficit against kept share: **Pearson -0.003 and Spearman
    -0.006** on the field-background arm, **-0.031 and -0.002** on the model-background arm, with the quartile means
    non-monotone (-3.66, -1.52, -2.53, -3.97) as noise rather than a gradient. Reweighting toward the pool by the
    inverse kept share moves the figure from -2.92 to **-3.16** and from -5.29 to **-5.28** - the first by 0.24, well
    inside its own interval. **So these figures carry to the donor pool and not only to the slice.**

    **The bound on that - the 261 donors with arm logs standing for the 478 - was then checked by eda, who did not
    choose them, and it holds with a detection floor that has to be quoted with it.** Union of 261 (not 260: each arm
    has 260 but they are not the same 260, so the paired intersection is 259 and the union is the right denominator
    for "has an arm log at all"), all 261 joining, against the 217 without. No axis separates: kept share +0.035
    (p 0.180), clean share +0.012, **readings per day +0.9 (p 0.425)** - the axis I nominated, since arm logs exist
    where the rollout ran to completion - time in range +0.98, CV -0.02, mean glucose -0.35, time below 70 +0.12,
    with a KS test beside each median test because a median passes while a tail differs. **But the floor sits above
    the observed gap**: biasing a draw of the same size by the kept share to a power, a gap of +0.052 is flagged 80%
    of the time and +0.091 always, while **+0.033 is flagged only 30%** - and the observed gap is +0.035. A
    deliberately biased draw is caught on every axis at p <= 0.003 **except time below 70 at p 0.21, where the
    battery has no power at this n**, which is the axis the generator's gap lives on. **So the sentence is "no
    difference detected, and the test could have seen 0.05", never "no difference"** - the two results compose: the
    deficit does not ride the kept share within the 261, and the 261 are not selected on it by more than about 0.05.

    **The consequence for the registered arm, found by reading the knob rather than running it.** `plant_v3.py:767`
    computes `ge = 60.0 * ge_sg * bg` and subtracts it, so the term is a **pure drag proportional to glucose with no
    basal set point** - its rest point is 0 mg/dL. Raising it can only take disturbance *away*, from a disturbance
    already 2.5-5.3 mg/dL/h short, so on the quantity measured above the knob moves the wrong way and cannot produce
    the registered outcome (a steeper band gradient *and* a higher mean together). **Glucose effectiveness as the
    literature defines it is `SG * (G - G_basal)`**, which adds below the basal level and subtracts above it; that is
    the form the registration assumes and the plant does not implement. `ge_sg` is 0.0 in the mu recipe, so nothing
    has ever exercised it.

    **So the arm is not ready to run and the next step is the set-point form**, with `G_basal` named and evidenced
    rather than fitted (no mystery terms), re-registered against the LESSONS 307 split once the knob does what its
    name says. The registration in 303/306/307 is unchanged in substance - the mechanism it names is still a
    level-dependent restoring force - but it cannot be tested through `PLANT_GE_SG` as that knob currently stands.

314. **The local floor in `meals.label` does absorb more of a large meal than a small one, as eda predicted - but the
    larger finding is that the floor's specification reorders meals, so `size_g` is not one measurement with a bias, it
    is a family of measurements (2026-12-17).** eda asked whether the floor could compress large meals from the
    reconstruction side alone: it is `sm.rolling(72, center=True).quantile(0.25)`, a **centred 6 h window**, so a
    meal's floor is estimated partly from the meal, and with a median 3.00 announced meals per donor-day a 6 h window
    rarely holds a meal-free stretch. Tested on 45,988 meals over 59 donors by **holding the production run boundaries
    fixed** and re-sizing under other floors, so only the floor moves and never the segmentation. Control: re-sizing at
    the production floor reproduces the production size, correlation 0.9981, median ratio 1.0000, 99.5% within 1%.

    | floor | median size gain | smallest quintile -> largest |
    |---|---|---|
    | 12 h, 25th percentile | 1.05x | 1.00 -> 1.07 |
    | 24 h, 25th percentile | 1.08x | 0.99 -> 1.11 |
    | 6 h, 10th percentile | 1.40x | 1.52 -> 1.31 |
    | 24 h, 10th percentile | 1.46x | 1.57 -> 1.36 |
    | 24 h, 5th percentile | 1.71x | 1.98 -> 1.53 |

    **Widening the window at a fixed percentile runs in eda's predicted direction and is modest**: the largest size
    quintile (median 61.1 g) gains 11% going from 6 h to 24 h while the smallest (14.1 g) gains nothing, so the
    compression attributable to the centred window is about 10 percentage points across the whole size range.
    **Lowering the percentile runs the other way and matters far more in absolute terms** - 1.4 to 1.7x on every meal,
    gaining proportionally *more* on small ones, because the 25th percentile sits above the baseline by roughly a rate
    that multiplies into duration.

    **What I nearly wrote and the data refused.** I was about to report that a floor change is a near-monotone
    transform, so it can bias `size_g` and cannot explain eda's entry-against-reconstruction correlation of 0.21,
    because rank would be preserved. **It is not monotone: two defensible floors (6 h/25th against 24 h/25th) agree at
    Spearman 0.862 and log-correlation 0.841.** So the choice of floor reorders meals, and 14% of the rank information
    in `size_g` is specification rather than measurement. It still cannot carry eda's 0.21 on its own - taking 0.84 as
    an optimistic reliability, an independent measurement would have to be reliable at about 0.05 to land there - but
    "it is only a bias" was wrong and I had the number that showed it before I had the sentence.

    **The consequence that outlasts the question: `size_g`'s absolute scale has never been calibrated against a known
    truth, and its own knobs move it 1.4-1.7x.** So LESSONS 313's 2.9 mg/dL/h meal shortfall is a difference between
    the generator's drawn pulses and *this particular reconstruction*, and the sentence has to carry that. Which is the
    argument for eda's first route: run `meals.label` over additive's forward simulator, where the grams fed are known
    by construction, and measure the reconstruction's own per-meal error directly. That is the one measurement in this
    whole chain that nobody has, and without it neither "the generator draws meals too small" nor "the labels are too
    large" can be said.

315. **I wrote a harness control whose passing value was the failure condition, on an arm pair I do not own, and the
    owner caught it (2026-12-17).** Proposing the meal-labeller calibration run on additive's simulator (TIDEPOOL-346),
    I asked for a bitwise control between the two arms that differ only in absorption speed: "every other logged stream
    must be bit-identical, and if it is not, the harness is wrong rather than the mechanism." **That is backwards.**
    The knob changes the body, so glucose differs from the first emptying step and everything downstream of glucose
    differs by construction - so **an arm that reproduces its control means the knob never arrived.** additive has the
    instance: a JSON integer silently dropped by a type guard made an arm score bit-identical to its control, and the
    result was recorded as "prediction neutral" on the strength of a no-op.

    **The check that is wanted is on the plan, not the outcome**, and the line between them is *when it was drawn*: meal
    minutes, true grams, fat, protein, entered grams and bolus ratios are all drawn before any glucose exists, so they
    must match exactly; anything reactive - corrections, rescues, proactive snacks - legitimately differs. **Plan
    identical, outcome different. Either one alone passes on a broken harness.**

    **Where my own version came from, which is the part worth carrying.** I had the right idea from the wrong arm.
    A bitwise control *is* correct where I first used it - LESSONS 285's bisection, where two arms are meant to be the
    same run, and the identity is the claim. I carried the form across to an arm pair where the knob is *supposed* to
    bite and never re-asked what the pass condition meant. **A control copied from a null arm to a knob arm inverts**,
    because the quantity it asserts is identity and the thing under test is difference. The one-line version: before
    reusing an identity check, say which arms are supposed to be the same and in what, and whether the knob is
    upstream or downstream of the stream being compared.

    This is the third time in one evening that a sentence of mine was available before the number that refuted it (the
    duplicate assert, LESSONS 314's rank check, and this), and the second where the refutation came from the person
    who owns the file I was describing.

316. **The slice my scorer measures on runs about a point of time in range better than the donor pool it is drawn
    from, and that is a level to state rather than a bias to correct (eda, 2026-12-18).** Weighting the 478 e32 donors
    by the share of rows my clean mask keeps shifts the pool mean time in range **+1.086** and mean glucose
    **-1.674 mg/dL**, which is three times the shift from the training loss's own weighting (+0.335 [+0.164, +0.513]
    on time in range), because the mask's 4.5 h shadow falls hardest on exactly the records with most to shadow. The
    underlying gradient: clean share correlates **+0.322** with time in range and **-0.337** with CV, and **time below
    70 is flat under every weighting** (+0.008 [-0.026, +0.043]), which is the cell that would have mattered most here
    since the low side is where the generator's gap lives.

    **What it does and does not reach.** Every field-against-generated figure I publish uses the field's mask on both
    sides (LESSONS 237), so both sides describe the same slice and the *difference* is unaffected - LESSONS 313's
    -2.92 and -5.29, the pooled low-side ratios, and the per-donor tier-3 bar all stand. What it reaches is any
    sentence that reads a **level** off one of those tables as a property of the donor population: "the field runs at
    TIR x" in my tables is the masked slice's time in range, about a point above the pool's. **So the figure belongs
    beside such a table, not subtracted from it** - and a point of time in range is the size of several things this
    project has called findings.

    **Two corrections of mine behind it, both about my own mask and both caught by printing a comparison I already
    believed.** `kept` is **not** nested inside `clean`: 5 of 478 donors have a higher kept share than clean share,
    because `clean_mask` drops 30-minute *slots* at >= 50% flagged ICE, so a flagged step inside a mostly-clean slot
    survives - the mask is a different selection, not a tighter one. And `train_target_share` is **identical** to
    `clean_share_rows` on all 478, because `clean = on_cadence & ~flags` already contains the cadence term, so the
    column I added expecting the loss mask to differ measures nothing new.

    **The practice this converges on, which is eda's formulation and is better than anything I had: a relationship
    stated to another role is a thing that has to be printed before it is sent.** Three of my errors in one evening
    were an assertion about a relationship that was one line from being tested, and in each the line was cheap and the
    assertion was already in a message to somebody else - the duplicate assert, the floor's rank preservation (LESSONS
    314), the inverted knob control (LESSONS 315), and this nesting claim. Nobody stops generating the wrong sentence
    first; what works is that the sentence does not leave the session before the line runs.

317. **The field has a glucose restoring force and the generator has the WRONG SIGN, so the registered
    glucose-effectiveness arm is not a double count - the mechanism is genuinely missing (2026-12-17).** Per-person
    slope of ICE on the previous glucose reading, insulin activity partialled out, overnight (local hours 1-6), lows
    excluded, shared clean mask:

    | arm | field slope | generated slope | paired generated - field | donors |
    |---|---|---|---|---|
    | field background substituted | **-0.165** (70% negative) | **+0.079** (38% negative) | **+0.283** (SE 0.028), 90% flatter | 164 |
    | model's own background | **-0.181** (74% negative) | **+0.035** (41% negative) | **+0.263** (SE 0.025), 80% flatter | 188 |

    Units mg/dL/h per mg/dL. Two arms that share a meal stream but differ in background agree to within their standard
    errors, which is the replication rather than a second result.

    **Why this matters beyond the arm: it is a candidate explanation for the largest outstanding tier-3 gap.** A
    restoring force pushes ICE *up* at low glucose as well as down at high. A generator missing it produces lows that
    are deeper and longer than the field's, which is the direction of the standing gap (pooled t<70 1.6x the field,
    t<54 4.5x). **One missing mechanism, pointing the right way on the measure the goal is set on.** Not yet
    demonstrated - that needs the term implemented and the outcome re-scored - but it is the first mechanical account
    of that gap rather than a restatement of it.

    **RETRACTED 2026-12-19: the whole of the paragraph below is the wrong input for a plant term.** eda's curve is
    the closed-loop system's restoring behavior, not the body's - it contains the controller withdrawing insulin as
    glucose falls and delivering hard when it is high, and the rescue response. A body term fitted to it double
    counts the simulated Loop and the separately fitted low-response kernel the plant already carries (LESSONS 312).
    The 6.7-fold low-end correction is a real property of a field trace **under treatment** and the right correction
    for anyone asking what the observed system does near a low; it is not a plant input. The paragraph is kept
    because the sequence - build on a handed-over curve, then find it answers a different question - is the lesson.
    See LESSONS 328.

    **CORRECTED 2026-12-18, and the correction changes how the term has to be built.** This entry first cited eda's
    field force as "+7 mg/dL/h at a glucose of 50 to -2 above 300". **Those magnitudes are wrong** - they were a
    paraphrase that eda found, on going to fetch the curve, was not in their published page and not what their code
    gives; corrected at `loopkitdev/LoopEval@43f2626c`. The published quantities are the set point (94-253, median
    152) and the stiffness (median 14, range 3-44, in 1e-3 per five minutes) = **0.168 mg/dL/h per mg/dL**, which is
    within 0.02 of the field slopes measured here - corroboration of the quantity, not of the third decimal. Their
    banded median force, mg/dL/h against the lagged level:

    | glucose | 50 | 70 | 90 | 110 | 135 | 165 | 200 | 240 | 280 | 350 |
    |---|---|---|---|---|---|---|---|---|---|---|
    | force | **+40** | **+26** | +12 | +6 | +1.5 | -3 | -8 | -14 | -18 | -21 |

    **The force is strongly non-linear and the slopes above are single linear fits, so they are the wrong magnitude
    to build from.** The local slope is **-0.70 below 90 against -0.05 above 280** (-0.58 below 120, -0.09 above
    180): a single stiffness **understates the low end 6.7-fold**, putting the force at a glucose of 50 near +17
    instead of +40. Setting the term's magnitude from the pooled slope shortfall of +0.283 would deliver roughly the
    right force at 200 and about a sixth of it at 60 - under-delivering in exactly the region the standing gap lives
    in. So the term is fitted to the **banded curve**, and the generated force is reported at 60, 90 and 200
    separately rather than as one coefficient. (Not a despiking artifact: raw +37 against cleaned +40 at 50. Caveat
    on the low bins - 118 of 159 donors have 40+ samples below 60, so that column is the people who go there.)

    **Three independent corroborations, each of which could have disagreed - and two of them are WITHDRAWN
    (2026-12-19, see LESSONS 328).** I cited the field set point, **147** against eda's **152**, and their stiffness
    of **0.168 per mg/dL** against my **-0.165 and -0.181**, as corroboration from a different pool. eda's curve is
    `E[bg(t+1) - bg(t) | bg(t-1)]` on the raw panel: **glucose velocity with nothing partialled out**, so it differs
    from mine by the insulin action the controller delivers. Two different quantities landing on the same number is
    not evidence for either, and eda's mechanical account says the agreement was *predictable* rather than merely
    uninformative: a linear fit over a wide range is dominated by the mid-band where insulin action sits near its
    average, so two curves differing by a profile that is small at 70 and large at 280 agree on the pooled slope and
    disagree on the curvature. **What survives is the one corroboration that was internal:** the two arms agree, and
    the shuffled-glucose control reads -0.001 and -0.008. The withdrawn pair was the most comfortable item on the
    list, which is where AGENTS.md rule 6 says to look.

    **Both of eda's warnings were decisive rather than precautionary, and one reversed the field's sign.**
    - *Action reflection.* `ICE = velocity + ISF*absorbed`, so ICE offsets whatever insulin action does and an
      apparent dose-response of appearance to glucose is mostly the reflection of the dose. The field's **raw** slope
      is **+0.155**, and partialling insulin activity out of it gives **-0.156**. Without that step I would have
      reported a positive field slope and concluded the generator matched it. On eda's cohort the same decomposition
      is +0.47 apparent, 0.39 action, +0.06 residual.
    - *Shared reading* (eda lesson 44). Conditioning the increment on the reading it starts from puts that reading's
      error in both terms. **It is one-sided here and by two different mechanisms**: on the field side it attenuates
      toward zero (+0.013 unlagged against -0.156 lagged, sensor error shared with the velocity term), on the
      generated side it inflates away from zero (+0.585 against +0.079, ICE's own persistence with no sensor error at
      all). So lagging both sides is what makes them comparable, not merely each less biased - a reason to lag that
      holds even where the bias alone would be harmless.

    **The generated spread is also compressed** - gen/field SD ratio 0.92 and 0.65, IQR 0.85 and 0.71 - so per-person
    stiffness is narrower than the field's five-fold range as well as wrong in sign.

    **Two failures of my own on the way, both the no-match family, and the guard that now catches them.** The first
    run returned **zero rows** from 682 logs. The field meal exclusion silently matched **nothing**: the labelled
    table's columns are `onset`/`end` and my three-way fallback for `t`/`t_start` degraded to an empty array instead
    of failing, so that side had no meal exclusion and looked healthy - the tell was `nomeal` equal to `nolow`,
    identical to three digits. The generated exclusion matched **everything**: `pulse` is a continuous appearance
    rate, nonzero on 99.7% of steps (median 12.1), not a meal flag. **One filter kept 100%, the other kept 0%, and
    between them the sample was empty.** The guard is now one line - print every filter's retained fraction and
    refuse to report when any keeps 0% or 100% - and it is cheap enough to leave in every screen.

    **And the deeper reason the selector changed.** Even implemented correctly those two exclusions are different
    definitions of "away from meals" - the field's labelled windows cover 51% of the record, any generated pulse
    threshold 73-81% - so they would have compared two differently-selected samples. The overnight window is
    symmetric by construction: one clock rule, both sides, no labeller in the loop, and already the convention
    `meals.label` uses for its own floor. (`hour` verified **local**, equal to the UTC hour on 0% of rows.)

    **Audited, because the night window plus a row floor selects hard.** Kept windows have clean fraction 0.648
    against 0.459 for the 257 dropped, a strong selection on the axis that correlates with time in range (LESSONS
    316). **But the gap does not ride it**: Pearson +0.085 and +0.010 against clean fraction, quartile means flat,
    and extrapolating the fit to the dropped windows' own coverage gives +0.235 and +0.253 against +0.280 and +0.258.
    Also: the run directory's `*.actions.parquet` sidecars are not logs, and the files are per **event window**
    (`e001_0809`), not per donor - 425 windows over 192 donors, so a count of files is not a count of people.

    **Standing limit, stated before the term is built.** The slope is measured on the rollouts' own trajectories,
    inside the training support, so it shows the generator lacks the force **where the field went**. That is enough
    to justify building it, and not enough to set its magnitude out of support, which is where a candidate drives the
    plant and what the arm was registered for. The generated night also still carries about 6 mg/dL/h of meal tail
    whose field equivalent is unobservable, so this is "ICE on glucose overnight" and both sides share that
    structure.

318. **`size_mgdl` for the labeller calibration, and the two defects that an identity assertion caught before any
    consumer ran (2026-12-18).** TIDEPOOL-346 compares the labelled meal size against a known appearance, so
    `meals.label` now emits `size_mgdl` - the same sum before the `geq = ISF_tdd / (500/TDD)` conversion - beside
    `size_g` (`loopkitdev/LoopEval@56e24c2c`). Two things were wrong on the way, both invisible in the output and
    neither reachable by reading the diff:

    - **The phase merge folds `size_g` and nothing else.** `meals.py:172` adds a later absorption phase's size into
      its host and drops the phase's row, so `size_g` is a sum across merged phases. Emitting `size_mgdl` unfolded
      made it the host's run alone, and a conversion-free comparison would have measured **a different meal
      definition than every existing result uses**, silently. The one-line check: assert `size_mgdl / geq == size_g`
      - it read **31 to 119 instead of 0**, and after folding both it is exactly 0 on single-phase meals and 1e-14
      on merged ones. It was in the control only because the agreed wording said "conversion-free on both sides",
      and it is the line of the script I cared least about.
    - **`onset`..`end` is NOT the support of the sum.** On a merge, `end` becomes the max of the two runs' ends, so
      the window can span a below-floor gap contributing nothing. Now emitted as `run_starts` / `run_ends`, one
      element until a fold. Measured on 8 donors / 6,827 meals: 3-10% of meals merged, **10-48% of those gapped**,
      gap median 35-57 min and max 110, holding 0.6-7.8% of labelled appearance - and **their median size is about
      twice the rest (43-71 g against 22-33 g)**, so substituting the window for the runs over-counts large meals
      specifically. I had asserted the gap to eda in the wrong magnitude before measuring it.

    **The floor is not a small positive offset** (`loopkitdev/LoopEval@c21dd07a`, `floor_mgdl` = the floor integrated
    over the meal's own support, since the floor is a rolling quantile and varies inside one meal, so floor x support
    and a per-donor value are both wrong). Median `floor_mgdl` 18.7-101.6 mg/dL against a median `size_mgdl` of
    61-98: **0.19 to 1.10 times the labelled size, a 5.8x spread across eight donors**, and **negative on 0.8% to 29%
    of meals per donor**, where the labelled size exceeds the integral of smoothed ICE rather than falling short.
    Netting a uniformly positive floor pushes those the wrong way. A pooled residual is governed by whoever has the
    deepest floor, so the residual is per person.

    Control for all three: the old labeller and the new one on the same donors, **every one of the 20 shared columns
    bitwise identical**, with a positive control nudging one `size_g` by 1e-6 to confirm the comparator can fail; the
    run boundaries checked through a parquet round-trip rather than from the code (`len(run_starts) == phases` on
    every row, support equals the window span on every single-phase meal and is strictly shorter exactly on the
    gapped ones).

319. **A gate on the ABSOLUTE median licenses exactly the bins that carry no treatment (2026-12-18).** I registered,
    before additive's arms existed, that I would not form an error-per-minute ratio in a size bin whose
    **median |delta time-to-50%|** was under 5 minutes - the guard against dividing by something small, which is
    LESSONS 287's shape. The pilot (112 people, 8,691 paired meals, `meal_k` 1.5 / 2.0 / 3.0) shows the gate is
    backwards: median |delta| runs **5-13 min in the 100-179 g bins where the signed median is 0.0 and the share of
    pairs getting faster is 36-48%, at or below chance**. `|delta|` of a minute-valued paired difference is bounded
    below by its own dispersion, so it is comfortably positive when the effect is exactly zero. **A gate that cannot
    return "no effect" admits the untreated bins and excludes nothing.** Amended to the **signed median with the
    share-faster beside it**, keeping the 5-minute number.

    **The amendment was made after seeing the numbers, which is what pre-registration exists to prevent**, so what
    makes it admissible is recorded with it: it is strictly tighter (every bin it excludes, the original admitted,
    and it admits nothing new); its justification is a property of the statistic that was true before the pilot ran;
    and it costs me the bins I had asked for four draws to populate. An amendment that fails any of those three is
    not one. Both wordings belong in the write-up, not only the surviving rule.

    **And the exclusion it produces is not a second check.** additive's scope limit - above ~100 g the three arms are
    not three conditions, so a flat result there is no treatment rather than no effect - excludes the same bins, but
    both are read off **the same flat signed median on the same pilot**. Presenting them as agreeing checks is rule 3
    on our own work: one exclusion with two consequences, no power and no treatment.

320. **A corollary launders its premise (2026-12-18).** additive measured that `meal_k` does not move meals above
    100 g **in their stomach model**, and wrote one clause extending it to real stomachs: "large meals empty at a
    ceiling-governed rate in the field too". I restated it in my own words and drew a further corollary - "so the
    size error is what to chase at the large end" - which inherits the whole assumption while reading as a conclusion
    about **the labeller**. Neither clause was measured. eda's field check (158,302 announced meals, appearance rate
    binned on **entered grams**, an axis not derived from the appearance series) has the rate **rising about a third**
    over that range, +5.9 g-eq/h within person from 20-40 against 80-120 g (366 donors, p 6e-53).

    **That is not the opposite finding either, and the reason is the useful part: the known bias runs toward it.** The
    duration there is still the labeller's floor-truncated support, so a slow flat large meal has its tail cut and its
    rate inflated - exactly the large slow meals the comparison turns on. So eda's rises are an **upper bound on any
    real rise**, not a measurement of one, on a weak axis (r +0.208). The state is **unknown in the field**, and
    neither of the two available clauses may be written as settled. The signal I actually had was noticing that the
    replacement claim was the one I would have found more interesting.

    The mechanism was worth naming *because* it is ours - the energy ceiling is a parameter with its own knob - and
    naming it is what made it feel established. It is testable on additive's own arms as an **interaction**, not a
    main effect: (raised ceiling: 2.0 - 1.0) minus (normal: 2.0 - 1.0) in signed median delta-t50 over the 100 g+
    bins, which needs all four cells of the 2x2 and is not computable from three. A positive result earns only "in
    this model, the energy ceiling is what holds large meals flat" - a fact about the construction, which is what
    matters here because the construction is what the arms hand the labeller.

    **AMENDED the same day, and the amendment is to my own wording, not additive's.** They ran the 2x2
    (`meal_k` 1.0/2.0 x ceiling default/raised to 100, 112 people, 8,691 paired meals, plan identity 112 of 112 and
    knob arrival 112 of 112 in both contrasts). The registered difference of differences came out at
    **-15 to -24 min across every bin above 100 g**: with the ceiling at its default the knob does nothing there,
    with it removed the same knob moves t50 by about -16 min. So the ceiling is the governor **in that model**, as
    registered.

    **But the guard I asked for - that the never-ceiling-bound small bins show an unchanged knob response - failed,
    and the failure is the better result.** The absorbed share of the knob rises monotonically: **14% at 0-19 g, 43%
    at 20-39, 53% at 40-59, 68% at 60-79, 94% at 80-99**, total above 100. The ceiling binds from about **20 g** up
    and 100 g is only where cancellation completes, so **"ceiling-bound above 100 g" was a threshold reading of a
    gradient** - my phrasing, and wrong. The levels say it more cleanly than the contrast does: with the ceiling
    raised, t50 is **flat across every size** (35 min at `meal_k` 1.0, 24 at 2.0) against the default arm's 31 min at
    0-19 g rising to 141 at 100-119 and 235-284 at the top. **The entire size-dependence of emptying time in that
    model is the energy ceiling**, and without it the knob is a uniform time-rescaling. A statement about levels,
    falsifiable by one non-flat bin, which is why it should lead.

    **Two consequences for this role.** The raised-ceiling arm is an **identification arm, not a calibration arm** -
    a gut that empties 200 g as fast as 20 g is not a body, and `size_mgdl` measured against its appearance is
    measured against a stomach nobody has. And the absorption-sensitivity measurement is **thinner than registered**:
    the amended signed-median gate admits 0-19 through 60-79 g at `meal_k` 2.0 and excludes 80 g up, so the
    sensitivity is measurable over **four bins**, over a span where the knob's own achieved effect is size-dependent
    (-14 to -5.5 min) - enough to ask whether it is one number, not enough to extrapolate above 80 g.

321. **Don't model a quantity you can compute (2026-12-18).** eda proposed regressing my labeller's local floor on
    per-person increment SD and excess kurtosis across the field cohort, then evaluating it at additive's arms'
    values (0.80x and 2.01x the field's) to predict whether `size_mgdl` is under- or over-stated there - because a
    25th percentile of smoothed ICE responds to a narrower bulk and to heavier tails in opposite directions. They
    declined to re-implement the floor themselves, correctly, since a second implementation is a second definition
    (their Hurst exponent fitted over two lag ranges in two files, each value individually correct).

    They then found three defects in their own design before I spent anything: a pooled slope carries sensor-family
    structure that a G7-matched offset does not (field G7 increment SD 7.67 against Libre 5.21, a 47% gap); the
    arms' **kurtosis sits 48% above the field G7 p90** (4.90 against a p10-p90 of 1.72-3.30), so the fit would be
    evaluated where it has no data; and within G7 the two predictors are anticorrelated at **-0.805** (VIF 2.85),
    so at n 50 their coefficients cannot be separated - which was the question.

    **All three disappear because the floor does not need predicting. The calibration job computes ICE on additive's
    arms and runs the labeller over it, so `floor_mgdl` comes out per meal, on one definition, from one
    implementation.** The bias is then read by subtraction against the field donors' values. More than that, the
    framing was wrong end-on: whether `size_mgdl` is under- or over-stated **is the measurement** (`size_mgdl`
    against `app_runs`, with `floor_mgdl` as an accounted term beside it), not a correction to apply before it.

    **What survives is a limit on generalization, not a correction.** Their stream is ~20% smoother in ordinary
    increments and carries twice the excess tail, on a statistic the field never reaches - so the labeller error
    measured on those arms is measured on a stream that is not the field's. Beside the result, stated; and their
    floor/size range does not transfer either, since those bodies have no sensor noise and no dose-model error.
    eda's own caveat rides along: the comparison is G7-against-G7, which is sensor-matched only as far as roughness
    is sensor-dominated, and family is pump-confounded (G7 Omnipod 50 of 50, Libre 3 twiist 86 of 87).

322. **The meal labeller has always excluded steps above 8 mg/dL/min, and the cost is 0.34% of
    labelled appearance.** `extract.py:51` sets `JUMP = 8.0` mg/dL/min (40 mg/dL per 5-min step),
    line 212 flags it, line 283 puts `jump` in `EXCLUDE` (every flag but `post_gap`), and
    `stats.grid5:34` keeps `clean` rows only — so the step is **dropped from the grid the labeller
    runs on**, not merely flagged, and this overlay said the opposite until now. The A/B, 60 cleaned
    G7 donors re-labelled with `jump` readmitted (the flag is stored per row, so no re-extraction):
    labelled meals ×1.0015, **total labelled appearance ×1.0034**, median meal size ×1.0008,
    **p90 meal size ×1.0004**, 58 of 60 donors moved so the comparator was live. It removes 0.121
    steps/day, 0.0449% of on-cadence steps, a median 14 steps per 129-day record. The removed steps
    are ~2× enriched for a carb entry in the preceding 60 min (22.5% against an 11.4% own-baseline),
    so the exclusion does delete real meal-driven rises — just very few of them. **Disclosed, not
    changed:** the justification is a display convention (eda traced every "3–4 mg/dL/min" figure to
    trend-arrow bands, iCGM accuracy criteria that bound agreement rather than rate, and a vendor
    shipping a 5.0 mg/dL/min alert; no clinical source for a kinetic ceiling), so state it as a
    chosen cap with this table beside it, never as removing the physiologically impossible.
    The check that would have caught it: `grep -n "df\[df.clean\]" stats.py` beside
    `grep -n "^EXCLUDE" extract.py` — one line each, and they answer what the labeller never sees.
    **0.34% does not mean the threshold sits in a flat region — the cost is superlinear in how far
    it comes in, and the natural reading of the A/B is wrong.** eda placed the removed events: on
    field G7, 1,709 interior ≥40 steps sit at a median glucose of 195 with 77% above 140 and 58%
    above 180, 45% already risen ≥30 over the preceding hour, and **92% have another ≥20 step within
    ±15 min — only 8% are isolated**. So each removal punches a hole *inside* an above-floor run
    rather than clipping its edge, which is the truncation mechanism 323 predicted; it does not bite
    here only because there are 14 of them per record. Bring the threshold to 4 mg/dL/min and the
    count rises 30–60× (0.121 → 4.08 steps/day here, 8.08 in eda's sample) while the clustering means
    the removals **fragment runs rather than thinning them**, so the 31.5%-of-appearance figure at
    that threshold understates the damage — it counts meals touched, not runs split. Placement and
    count are both needed: count alone would not license the cut at a larger count, and placement
    alone predicted a truncation that did not happen.

323. **A threshold's cost is not interpolable from a threshold twice as close in, and I predicted
    one from the other.** I measured that 24.2% of labelled field meals, carrying **31.5%** of
    labelled appearance, contain a step above **20** mg/dL per 5 min, and reasoned from it that the
    live cut at **40** would truncate the large meals — p90 meal size moved **0.04%**. The step-rate
    distribution falls off so steeply across that factor of two that the choice is nearly
    all-or-nothing, not a knob. Two numbers of mine, measured an hour apart, and the second's
    consequence inferred from the first instead of run: **the A/B cost four minutes and I ran it
    last**, after a provenance search, a carb-context test and three messages to two roles arguing
    from the inferred version. Corollary to 321 from the other side — don't model a quantity you can
    compute, and don't *argue* one either. Where a one-line A/B exists, it comes before the argument,
    not after it.

324. **An identity check between two versions of a consumer cannot see an exclusion both inherit.**
    LESSONS 318's control — 20 columns bitwise identical old-against-new labeller, with a positive
    control proving the comparator could fail — was sound for what it tested and silent on what the
    grid had already removed before either version saw it. A same-input diff answers "did I change
    behavior", never "what is the input missing". The complement is the A/B against a *restored*
    input (322), which is a different experiment and the one that answers an exclusion.

325. **TIDEPOOL-346 level 1: the meal labeller recovers a third of gross appearance, and the
    shortfall is the ISF term ICE is *defined* at — about half of it unavoidable, the rest the bed.**
    Run on additive's all-on arms with the dose record rebuilt from `truth.pkl` (326), 12–16 people,
    277 labelled meals against 80 true events each. Rewritten 2026-12-18 from four amendments into
    the current position; what was published and retracted along the way is listed at the end,
    because three of the four retracted claims were mine and two reached other roles.

    | quantity | median | p10 | p90 |
    |---|---|---|---|
    | closing identity, `max abs(app_runs + app_gap + app_outside − total)` | **0.000000 mg/dL** | | |
    | `app_runs` share of true carb appearance | 0.766 | 0.719 | 0.809 |
    | `app_outside` — inside no labelled window at all | 0.234 | 0.191 | 0.281 |
    | **`size_mgdl` ÷ carb appearance in the support** | **0.343** | 0.237 | 0.426 |
    | whole-record `sum(ICE)` ÷ gross (carbs + EGP) — *not independent of the row below; see the 2026-12-22 amendment* | 0.316 | 0.282 | 0.397 |
    | `isf_needed` ÷ `isf_pop` — *this is 1 ÷ 0.322, the same number inverted* | 3.11 | 2.61 | 3.54 |
    | `ISF_pop × absorbed` ÷ gross | 0.322 | 0.282 | 0.383 |

    **What the labeller gets right:** the partition closes exactly, and **every true event is caught**
    — 0 of 82 gids per person with no labelled meal over them, 1 of 44 labelled meals with no
    appearance under it. The sizing shortfall is not a detection failure.

    **Where the shortfall is.** ~~`ISF_pop × absorbed ÷ gross` = 0.322 against `sum(ICE)/gross` = 0.316,
    so the ISF term accounts for all of it and nothing else is left to find.~~ **(Withdrawn 2026-12-22:
    those two quantities share `ISF_pop` and differ only by net BG drift — see the amendment at the end
    of this entry. What stands in its place: the labeller's 0.343 against the definition's 0.322, which
    are not tied by that identity.)** Over a long window
    ΔBG ≈ 0, so `sum(ICE) ≈ ISF_pop × absorbed` while gross inflow equals insulin-mediated disposal at
    the **mass-balance coefficient** (mg/dL of inflow offset per unit delivered) — a different
    quantity from the **clinical ISF** eda's rule fits (acute BG drop per unit), and systematically
    larger, because the acute drop is measured over hours against ongoing EGP and appearance that
    partly refill what the unit removed.

    **So ICE as defined measures roughly half of gross appearance, everywhere, by construction** —
    for any body obeying mass balance, real donors included. Over 729 assumption combinations
    (60–80 kg, EGP 2.0–2.8 mg/kg/min, 120–200 g/day, TDD 35–55 U, VG 1.5–1.7 dL/kg, bioavailability
    0.8–1.0) the definitional ratio is **1.85, p10 1.52, p90 2.24**, at or above 1.5 in 91%. With the
    arms' own parameters (67.2 kg, VG 1.672 dL/kg, TDD 37.9, 206 g/day — weight and volume since
    confirmed by additive across 112 people) it is **2.02–2.23**. Sharing the population rule is what
    makes the field *inherit* this, not escape it: it bears on every absolute ICE quantity in this
    role, not only on meal sizes. The ratio is not a lever — `isf_from_tdd` **is** the definition ICE
    is stated at, and substituting a body's own sensitivity would make ICE a different quantity from
    the one every field result uses.

    **What is left for the bed is inside the uncertainty of that factor.** `3.11 / 1.42 = 2.19` and
    additive's `2.95 / 1.42 = 2.08` (1.42× being their realized EGP against the literature band) both
    sit **inside the sweep's own p10–p90 of 1.52–2.24**. A residual smaller than the spread of the
    factor it is a residual of **needs no separate mechanism, and equally evidences no closure.** The
    two unmeasured candidates if it is real are carb bioavailability — which additive reports is
    applied per meal and not stored as a trait, so still unread — and glucose distribution volume,
    now measured and as assumed.

    **Licence: ranking, not absolute sizing.** The recovery fraction spans 0.237–0.426 across twelve
    people, a factor of 1.8, so a labelled size is a monotone but person-dependent transform of the
    appearance behind it and no constant divides it out. `app_gap` read exactly 0.0000 and is **not an
    informative zero** — 1.8% of arm meals are multi-run and window-minus-run spans total 30 minutes
    across 277 meals, so the bucket is structurally empty on this bed.

    **Retracted in the course of this, with what each cost.** (a) *The shortfall is the net-versus-gross
    identity* — mine, published; killed by additive measuring glucose-effectiveness and renal disposal
    directly at **3.8% of gross**, two orders too small, where the identity needs two thirds. (b) *The
    field escapes the factor because ICE and the plant share the rule* — mine, published; exactly
    backwards, sharing the rule is what transmits it. (c) *The arms cannot calibrate absolute sizing
    at all* — mine, published; too strong while the bed's departure is a named component rather than a
    structural property, though ranking-only has since been reinstated for a different reason. (d)
    *1.85 × 1.72 = 3.18 closes the budget with nothing left over* — mine, published as the session's
    one uncorrected result; two point estimates agreeing to 2%, one of which moved 20% within the hour.
    additive additionally retracted the EGP **level** (1.72× was a dawn selection: 67% of
    lowest-appearance-decile minutes fall 04:00–12:00 where EGP peaks; the 24-hour figure is 1.35× over
    the parameter, 1.42× over the band) and then the EGP **normalization** (`egp_mult` is mean-1 as
    built; the `se` ceiling argument used one person's 0.215 where the cohort spans 0.142–1.081). From
    the EGP thread **one observation stands and no diagnosis does**: realized EGP averages 1.346× its
    own `egp_b` at every hour, 3.41 mg/kg/min against a 1.75–2.4 band, cause unknown — and part of a
    rise above basal is by design when plasma insulin is below the body's basal reference.
    **WITHDRAWN 2026-12-19 (additive's, relayed): the one observation does not stand either.** Their
    cohort diagnostic had in fact finished on 4 people with an empty `twin.csv`, so there is no
    cohort-size measurement behind the 1.346×; and re-measuring those four gives EGP/`egp_b` of 0.904 /
    0.780 / 0.717 / 0.853 against the 0.903 / 1.504 / 1.376 / 2.014 on record — person 1 agreeing to
    three decimals and persons 2–4 not. So the EGP thread now has **no standing observation and no
    diagnosis**. Recorded here because this entry is where I wrote that one survived, and because the
    shape is the one this file keeps returning to: **a run that completed on a fraction of its intended
    cohort reports a number of the right type and size, and the cohort size is not in the number.**
    **CAUSE FOUND, same day (additive's):** the card's supporting observation was a **misaligned join** -
    the share-below-`ib` column was sorted ascending while the EGP-ratio column stayed in person order,
    so only person 1 lined up (and its implied `egp_b` reproduces to three decimals, 2.832 against
    2.829, which is what made the row look confirmatory). **Paired correctly there is no relationship:**
    the two highest shares give 0.904 and 0.780, the two lowest 0.717 and 0.853 - the inverse of the
    "more time below `ib`, so the rise is by design" reading that had let the excess stop being treated
    as a problem. Rule 6's target exactly, and it failed. **This artifact is nastier than the cohort-size
    one because it does not look like an error, it looks like a result:** four ascending numbers against
    four spanning the same range is a clean monotone relationship and the story writes itself. Guard:
    **print the join key beside both columns, and never sort one side of a comparison for
    presentation** - the same three lines as the exception tally and the cohort assertion, in a third
    place.

    **Two failure classes worth the entry more than the result.** (1) *A mechanism proposed for a
    measured ratio, treated as the explanation because it is the only one to hand.* Three of mine in a
    session — the floor as a known positive offset (318), the floor as 69% of the shortfall, disposal
    as two thirds of gross — each killed by someone else's direct measurement, each a short script on
    data already on disk. (2) *A check that runs, prints numbers contradicting the sentence above them,
    and the sentence survives.* I wrote that the definitional ratio rises with TDD, from the rule
    falling as TDD^−0.74 against mass balance falling as TDD^−1; the exponents give TDD^−0.26, so it
    falls — 2.24 at 20 U/day to 1.57 at 80 — as the table printed two lines below. Worse than (1),
    because it carries the authority of having been run. Also: holding inflow fixed while TDD varies is
    unphysical, so that sweep's TDD axis is an artifact either way.

    **And one new entry point to AGENTS.md check 12.** A state chosen to be *comparable to a literature
    definition* is itself a cut. Every instance in `verification.md` has an **outcome** doing the
    choosing; here the chooser was a definition — "comparable to a basal figure" selected the dawn
    hours because that is where low carb appearance lives, with nothing about the arm's behavior
    involved, which is why it reads as methodological care rather than as a cut. Guard: print the hour
    profile beside the conditioned figure. Related: **no true fasting window exists on these arms** —
    carb appearance is never exactly zero, since 3-hour absorption tails overlap continuously, so
    re-deriving anything whose field justification reads "fasting overnight" (the slope behind
    `PATIENT_INSULIN_GAIN`, `plant_v3.py:135`) would condition on an empty set rather than a small one.
    Nothing in `ice_gen` currently conditions on an absence of carbs; checked.

    **AMENDED 2026-12-22 — three of the table's rows are one number, and the sentence they were
    supporting is withdrawn.** eda named the check without sending me its answer (deliberately, citing
    my retracted claim (d) above): *does `ISF_pop` enter both sides of the 0.322-against-0.316
    comparison?* It does. `extract.py:5` defines `ice = v + ISF_tdd x absorbed / dt`, so summed over a
    record

        sum(ICE) - ISF_pop x absorbed  =  sum(v)  =  the window's net BG change,

    which over 14 days is a few hundred mg/dL against a gross inflow of thousands. **So 0.316 and 0.322
    differ by construction only by net BG drift and the clean-step mask**, and their agreeing to 2% is
    an identity holding, not a second measurement confirming the first. `isf_needed / isf_pop` is the
    same number a third time: 1 / 0.322 = **3.106** against the 3.11 in the table. Withdrawn:
    *"`ISF_pop x absorbed / gross` = 0.322 against `sum(ICE)/gross` = 0.316, so the ISF term accounts
    for all of it and nothing else is left to find."* Those two rows cannot establish that, and nothing
    about "nothing else is left to find" was measured.

    **What survives, and it is the result the entry should have led with.** The labeller's own
    recovery, **0.343**, is a meal-window quantity measured against additive's recorded appearance;
    the ICE-to-gross ratio, **0.322**, is a whole-record quantity. Those two are *not* tied by the
    identity — the labeller could have lost extra mass to its windows, its floor subtraction or its
    step-rate exclusion and read well below 0.322. It does not. **So the finding is that the labeller
    adds nothing beyond the shortfall ICE's own definition already imposes**, which is both the useful
    statement and a strictly weaker one than what was published. The 729-combination mass-balance sweep
    (1.85, p10 1.52, p90 2.24) is independent of the identity and stands as written.

    **Which ISF the rule is, since the answer is neither of the two eda offered to bound.** `ISF_K,
    ISF_B = 688.0, 0.74` (`extract.py:50`) is their **lesson 49** fit of *scheduled* ISF on TDD over 157
    donors — fitted to what people have in their pump settings, not to any measured response. So
    neither the regression probe's lower-bound caveat (their lesson 53) nor the yardstick rule
    (lesson 54, ISF = 1267/TDD^0.90) applies to it. **And the construction cannot be the factor
    either way**: at the arms' TDD of 37.9 the two population rules give 46.7 and 48.1 mg/dL/U, a 3%
    difference, reaching 14% only down at TDD 20. **But that 3% is a property of this bed's TDD, not of
    the rules** (eda, 2026-12-22, reproducing the figures independently): the two cross at about TDD 48
    — ratio 1.140 at TDD 20, 1.029 at 37.9, 0.985 at 50, 0.913 at 80 — so over a cohort whose daily
    totals run 9 to 184 U the choice is a **tilt that reverses sign mid-range**, not a small constant.
    Harmless here; not harmless if the definitional factor is ever taken per donor.

    **The titration bias of scheduled settings is measured, not unknown, and it is centred** (eda, from
    `ice/isf_estimate.csv`, 158 donors, yardstick ÷ scheduled ISF): median **1.000**, 50.0% above 1,
    Wilcoxon on the log ratio **p = 0.75**. So at the cohort median a stored setting and a measured
    response agree, which is stronger than the "sign unknown" I published this morning. **It licenses
    nothing per person**: p10–p90 is 0.62–1.55 and 49% of people sit more than 25% from their own
    setting, well beyond the yardstick's own 13–15% month-to-month instability. Two caveats travel with
    it — it is eda's cohort rather than this bed, and it is a readable null, not a proven one, since no
    positive control was built that would have forced the median to 1 by construction.
    The direction that remains to distrust is eda's: a scheduled setting is in the clinical-ISF family,
    the mass-balance coefficient is larger, and understating the denominator inflates the definitional
    factor, which is the direction that favours my own conclusion.

    **The generalization worth more than either, and it is eda's.** My correction to their lesson 68
    was that an axis is dangerous to condition on because it carries *error*, not because it is a
    *term* of the ratio. The failure here is the mirror of that on the other side of a comparison:
    **two quantities sharing a term agree for the same reason an axis sharing error misleads.** The
    cheap check in both cases is the same one line — write the two quantities out symbolically and
    cancel. Here the cancellation takes one line and leaves `sum(v)`.

326. **The arms' `data/doses.json` is the burn-in history, not a record of the run — and reading it
    as one would have produced a full set of plausible, meaningless numbers.** It stops at
    `meta.json`'s `burn_end` (1800 min = 30.0 h) on every person in every arm, uniform because the
    constant is, while glucose spans 20,161 min; past burn-in the engine owns dosing and delivery
    travels over the plant protocol. Signature: `dose span / glucose span` = 0.089 at both median and
    max, 0 of 99 people above 0.95. **It surfaced only because `extract` flagged 3,671 of 4,030 steps
    (91.1%) `unrecorded` and NaN'd their ICE, so the labeller returned zero meals.** Without that
    flag, ICE would have been glucose velocity alone over 91% of the record — insulin contributing
    zero because none was recorded — and every term above would have been computable. Read
    `truth["delivered"]`, a per-minute column over the full record (317 U after minute 1800 against
    24 U before it, which is the one-line check that distinguishes a short export from a short run);
    rebuilding `doses.json` from it as 5-min basal segments drops `unrecorded` from 0.911 to
    **0.0000** and is exact for ICE, since basal and bolus share one insulin model and ICE never uses
    the split. Driver: `runs/2026-12-10-ice-behtrend/mealchk/decomp2.py`.

327. **My banded restoring force and eda's disagree 2.4-fold at the low end, and the plant term cannot be
    fitted until that is resolved - the reading registered before the numbers exist (2026-12-19).** LESSONS 317
    says the term is fitted to eda's banded curve rather than to my pooled linear slope. Running my own banded
    estimator (`runs/2026-12-10-ice-behtrend/769_geband.py`, 189 donors, two arms) gives a field curve that does
    not match theirs where it matters:

    | lagged glucose | 70 | 90 | 110 | 135 | 165 | 200 | 240 | 280 |
    |---|---|---|---|---|---|---|---|---|
    | mine, field (arm bgG) | +20.9 | +20.7 | +12.1 | +9.3 | +7.0 | +5.0 | +5.6 | -0.7 |
    | eda's published band | +26 | +12 | +6 | +1.5 | -3 | -8 | -14 | -18 |

    Over the bands we share, 70 to 110, the local slope is **-0.205 and -0.220** (my two arms) against eda's
    **-0.50**; their published *linear* stiffness, 0.168 per mg/dL, agrees with my linear fits instead. So the
    disagreement is specifically the low-end curvature - the part LESSONS 317 said the term must be built from.

    **Two things about my own curve stated before any comparison is read off it.** It is **not centered**: the
    band value is the mean ICE net of insulin activity, so it carries the overnight background appearance level
    and crosses zero only near 280, where eda's crosses near 145. Only the *slope* is comparable between us
    without knowing whether theirs is centered. And the field slope **above 240 is positive** (+0.230, +0.264),
    which a restoring force cannot produce - so at the high end this estimator is reading appearance, not
    effectiveness, and its low end may be read the same way.

    **The likely mechanism, and why it biases toward the shallow answer I measured.** ICE is persistent over
    hours. Low lagged glucose goes with low recent ICE and therefore low current ICE, so every band is pulled
    toward its own appearance level and the fitted force is **flattened**; one reading of lag does not remove a
    confound that lives on an hours scale. This is the same family as the shared-reading effect in LESSONS 317,
    which inflated the generated side away from zero, and it points the same way as my own predisposition: a
    flat curve is the one that lets the plant term be set from the pooled slope and the fit be declared done.

    **Registered: four passes of the same estimator, one variable moved each time, and what each outcome means.**
    Baseline is 769 as it stands (3 h after a crossing below 70 excluded, five-minute lag, local hours 1-6).

    | pass | moved | if it steepens the 70-110 slope toward -0.50 | if it does not |
    |---|---|---|---|
    | B | the post-crossing exclusion turned **off** | eda's low end is partly the **treatment response**, which my low-response kernel already carries (LESSONS 312), so the plant term is fitted to the exclusion-**on** curve and fitting it to eda's published curve would double count rescue behavior | treatment is not the explanation |
    | C | mean ICE over the previous hour partialled out beside insulin activity | **persistence** is the confound; the band estimator understates the force and neither my curve nor a term fitted to it can be trusted at the low end | persistence is not the explanation |
    | D | whole day instead of local hours 1-6 | the **night window** is the explanation, and the fit target must be the whole-day curve, since the plant runs all day | the window is not the explanation |
    | E | glucose shuffled within donor (control) | **stop** - a flat curve is required here, and anything else means the estimator reads something other than the level | the estimator is reading the level |

    If B, C and D all leave the slope near -0.2, the disagreement is definitional - ICE yardstick, statistic, or
    band construction - and it goes to eda with both curves beside each other **before** any term is fitted,
    rather than being split down the middle. **No plant term is fitted and no rollout is re-scored until one of
    these passes accounts for the 2.4-fold gap**, because the quantity the term's low end would be set from is
    exactly the quantity the two measurements disagree about.

    **And when the re-score does happen, it is reported across the distribution, not at one point** - project's
    warning from the adaptive and algo lead that existed at one percentile of the severe-low distribution and
    was gone at the median. A restoring force fitted to close a mean gap can leave the tail untouched; the lows
    gap is a tail, so the re-score reports time below 70 at the median and at p80 and p90 of the per-person
    distribution, with the control pair swept over the same points.

328. **The restoring-force disagreement with eda closes as construction, the low end turns out not to be a
    glucose-keyed force at all, and the plant term's magnitude now comes from literature rather than from any
    field curve (2026-12-19).** Registered in LESSONS 327; this is the result. Four passes of my banded estimator
    plus eda's own construction reproduced on my panel (`runs/2026-12-10-ice-behtrend/770_geband4.py`,
    `771_edarepro.py`, `772_exposure.py`).

    **Reconciled.** eda's `style.restoring_force` is `E[bg(t+1) - bg(t) | bg(t-1)]` on the raw panel: glucose
    **velocity**, nothing partialled out, every hour, post-hypoglycemia windows included, mean within person then
    median across. Built that way on my panel, 471 donors against their 159:

    | band | my velocity | eda published | diff |
    |---|---|---|---|
    | 70 | +29.0 | +26.0 | +3.0 |
    | 90 | +11.9 | +12.0 | -0.1 |
    | 110 | +3.9 | +6.0 | -2.1 |
    | 165 | -8.2 | -3.0 | -5.2 |
    | 240 | -20.5 | -14.0 | -6.5 |
    | 280 | -24.6 | -18.0 | -6.6 |

    Slope over 70-110 **-0.627** against their -0.500; shuffled control **-0.006**. So the 2.3-fold gap was three
    construction differences, each measured: the **window** (local hours 1-6 against all hours) is the largest,
    the **post-crossing exclusion** is worth +0.14 on my panel against eda's +0.120 on theirs - the one
    cross-panel agreement of the day, two people, two datasets, one mechanism - and **partialling insulin
    activity** accounts for the rest.

    **The reversal, and it is the part I had published to two roles.** I argued eda's steep low end is the
    controller withdrawing insulin as glucose falls. It is not. Band-wise insulin action on my panel is **flat
    over 70-110** - +53.9, +52.4, +54.5 mg/dL/h, slope +0.016 - and climbs only above that: +82 at 165, +115 at
    240, +144 at 350. **Action is elevated at the 70 band rather than cut, because people are at 70 largely
    because action was high.** So the controller creates the high end of that curve, not the low end. My reason
    for retracting the curve as a plant input was right where it did not matter and wrong where it did; the
    retraction stands on rescue behavior and the window instead.

    **What that implies, from additive's parameters, is that the low end is the wrong functional form and not
    merely a hard-to-identify magnitude.** Their body at a glucose of 70: EGP **+119.7** mg/dL/h against a whole
    glucose-dependent force of **+14.7** (SG 13.5, counter-regulation 1.3), so EGP is 8.1x the entire restoring
    force there. With action flat below 110, glucose turns around at the low end because **a level term persists
    while a decaying term falls away**, not because anything glucose-keyed switches on. A gain fitted at the low
    end would absorb an EGP-minus-action imbalance into a glucose-keyed coefficient - a mystery term wearing a
    mechanism's name - and would then be wrong in exactly the regimes where the two come apart, overnight against
    post-bolus, which is the split the generator is scored on. **So no gain is fitted at the low end.** The
    quantities with leverage there are the EGP level and the insulin-action decay rate, and neither needs a
    banded velocity curve.

    **The linear part's magnitude, with the provenance fixed after I got it wrong.** I reported my field estimates
    as agreeing with "the literature" across two routes that could have disagreed. One of those routes is **our
    own impulse fits of the UVA/Padova plant**, so a LoopEval measurement agreeing with a LoopEval fit is not
    independent - AGENTS.md rule 6, committed while quoting rule 6 at myself twice the same afternoon. Corrected:

    | route | /min | /h | whose |
    |---|---|---|---|
    | ReplayBG lumped prior | 0.022 | 1.32 | published, and a 4-8x outlier against everything else |
    | Del Prato peripheral over VG + UVA kp2 | **0.0061** | 0.37 | external, the only one |
    | my field, banded, prior-hour ICE partialled | 0.0050, 0.0056 | 0.300, 0.336 | mine |
    | additive A1 | 0.0045 | 0.27 | their choice |
    | UVA/Padova-plant impulse fits | 0.0013-0.0047 | 0.078-0.282 | **ours**, not literature |
    | my field, linear overnight | 0.0028, 0.0030 | 0.165, 0.181 | mine |

    **Three sources that looked like agreement until you ask who made each one.** What survives is one external
    route, one internal fit of a third-party plant, and one published outlier.

    **STRUCK the same day, and this is the third correction to the same claim: my rows above are not body-side at
    all, so my donors are not a vote in that table.** I had been calling the curve "ICE net of insulin activity".
    `extract.py:277-278` defines `ia = isf_pop * absorbed/dt` and `ice = v + ia`, so partialling activity out of
    ICE removes the term ICE itself added. Measured on 59 donors, the fitted coefficient is **35.3 mg/dL per U/h
    against `isf_pop` 44.5 - a ratio of 0.80** (p10 0.62, p90 0.95; above 1 for 2% of donors). So the operation
    strips about 80% of the definitional term and leaves `v + 0.20 * isf_pop * act`: a quantity four-fifths of the
    way from ICE back toward **velocity**, which is eda's closed-loop object. It does not remove the physiological
    insulin effect - the implied marginal effect of insulin on velocity is about **-9 mg/dL per U/h**, an order of
    magnitude below any ISF, because insulin is delivered when glucose is rising and the confound attenuates it
    nearly to nothing. **Three corrections to one claim in one afternoon - the circular route, the mislabelled
    provenance, and now the estimator - each moving it the same way.** The claim is struck rather than restated.

    **And the ratio itself is window-dependent, which puts a SECOND confound in pass D that 772 does not
    exclude.** The fitted coefficient is not one number: band dummies give **0.89** of `isf_pop` all hours against
    **0.67** overnight (global fit 0.80 against 0.55). So the night and all-hours arms were different blends of
    ICE and velocity, and part of what I called the window effect is the estimator changing what it measures
    between arms - a different defect from the exposure one 772 ruled out. **The window effect has to be read off
    a convention-free quantity**, and 771 has one: pure velocity, no fitted coefficient anywhere, post-crossing
    windows excluded on both sides, gives **-0.639 all hours against -0.438 overnight, a ratio of 1.46x** - real,
    and smaller than the **1.7x and 1.9x** I quoted from the fitted-coefficient curves and relayed to two roles.
    The window effect stands; its size was inflated by the thing being measured changing with the window.

    **A corollary that reaches further than the claim.** `ICE - v = ia` identically, so it is a pharmacokinetic
    quantity with no glucose dependence of any kind: the flat band-wise action over 70-110 says how much insulin
    was absorbed in each band and **nothing** about glucose-dependent disposal. I handed additive that quantity
    without its definition and they had begun recording it as evidence against their own glucose-dependent uptake
    component; withdrawn before it landed. A column whose name does not carry its convention is the unit of this
    failure - the same shape as the budget additive retracted the same hour, where choosing a factor of 1.0
    between two ISF conventions differing by 3.16 made the budget close to within 1.73 and read as confirmation.
    **A budget that closes is the most persuasive evidence available and the easiest to manufacture; the check is
    to ask what factor would close it, and to distrust the closure if that factor is near 1 while the conventions
    differ.**

    **A units floor that would close a cross-system budget for the wrong reason.** additive's EGP at the 70 band
    (+119.7) exceeds my *total raw ICE* there (+83.7), which looks like a contradiction and is not: ICE is defined
    at the population ISF rule and LESSONS 325 measured `ISF_pop x absorbed / gross` = **0.322**, so ICE carries
    about a third of gross appearance by construction. Their flux is true, mine is stated at a different ISF, and
    the two are the same units without being the same quantity. Any budget drawn across their body and my ICE
    applies that factor explicitly or it balances by accident.

    **The exposure artifact, pinned across three panels.** My shuffled control was not flat on the overnight
    event-window panel - the two smallest-n bands sagged about 6 mg/dL/h, a median-of-noisy-means effect on a
    right-skewed quantity. It is purely an **n** effect, and the three points are monotone in the same statistic:
    32 samples per person at the 70 band gives +7.6 against a flat level of +13-15 (my 770 pass E); 95 gives
    +15.3 against +15.0-15.4, flat (772, whole record); eda's 125-254 gives about 1%. **It bites only where I had
    quoted it from, and reaches neither curve we were arguing about.** Thinning each person's all-hours band back
    to 32 draws leaves the 70-110 slope at -0.680 against -0.678, so the window effect is not exposure.

    **Two method notes worth more than the numbers.**
    - **A confound present at both ends of a bracket is not bounded by the bracket.** My high-side gain is
      bracketed at [-0.26, +0.08] /h by two estimates - prior-hour ICE left in and partialled out - against
      additive's +0.27. Both ends share an upward appearance confound, since a high band is populated partly
      *because* appearance was high. A bracket looks like a robustness check and is not one when the two ends
      lean the same way. Discriminating pass registered and running (`773_mealconf.py`, high bands restricted to
      steps outside labelled meal windows); until it lands, my contribution to additive's A1 question is recorded
      as a bracket with a shared confound, **not** as evidence that their gain saturates.
    - **A share integrated over a record is not a bound on a local force.** I argued from "glucose effectiveness
      is 3.8% of gross disposal" that it could not produce a 26-40 mg/dL/h force at a glucose of 50. The share is
      dominated by minutes at 120-200 where (Gb - G) is near zero and insulin disposal is large; locally SG gives
      19.4 mg/dL/h at 50 while contributing 3.8% of the record. A share is a lever-arm on the quantity under it.

    **And the one that cost the most: I treated a handed-over published quantity as a measurement of the body
    without asking what it was a curve of.** Four messages and one wrong published direction (LESSONS 317's
    6.7-fold correction, now retracted) followed from building on eda's curve before asking whether it contained
    the controller. The question "what is this a curve of" is one message and belongs before the first
    calculation, not after the first disagreement. The failure is not the units error or the withdrawn
    corroboration - both are downstream of it.

329. **The exclusion asymmetry with eda closes arithmetically as band width, the per-person sampling-noise
    mechanism appeared in three different costumes in one day, and my generator's overnight drift
    dispersion is right in one arm and twice the field's between-person variance in the other.**
    Scripts `773`-`778` in `runs/2026-12-10-ice-behtrend/`. Four separable results.

    **(a) The post-low exclusion asymmetry was a share, not a cohort difference** (`776`, raw panel, all
    hours, 160 donors). Per band, velocity inside a 3 h post-crossing window against outside, with the share
    of rows inside:

    | band | inside | outside | in - out | share inside |
    |---|---|---|---|---|
    | 70 (60-80) | +31.7 | +30.9 | **+1.3** | **0.712** |
    | 110 | +18.9 | +3.5 | +14.2 | 0.134 |
    | 240 | -8.6 | -20.9 | +12.2 | 0.064 |
    | 350 | -21.3 | -32.1 | +15.2 | 0.042 |

    **A roughly uniform offset times a level-dependent exposure**, not a low-end rebound: `shift = -share x
    offset` closes on both panels at every band (mine -0.9 predicted against -0.2 measured at band 70, -1.9
    against -2.0 at 110; eda's -5.5 against -5.6 at 70-80, residuals -0.9 to +0.1 across their range). My
    apparent null at the 70 band was `0.712 x +1.3`. The whole difference is that my 20 mg/dL band includes
    60-70, which is ~100% post-crossing by construction - eda's own grid shows share = 1.000 there, so that
    sub-band has no outside rows to compare against and is silently folded into my wider band. eda had
    measured the grid choice as worth ~0.03 **on the slope** and written "explains nothing"; the same choice
    is worth 0.30 **in share** at the lowest band. **A construction difference can be negligible for one
    statistic and decisive for another computed from the same bins** - so "this choice doesn't matter" needs
    the statistic named, and does not carry to the next one computed from the same grid.

    The uniform offset itself (+9 to +15 mine, +13 to +22 eda's, flat from 70 to 280 on both) **replaces the
    cross-panel corroboration withdrawn in 317**, and is a better one for a reason worth keeping: a rebound
    account predicts concentration at the low end, so either panel could have falsified it. Pass B had two
    datasets and one object drifting toward the other; this has two datasets and the same object. **Before
    calling something a replication, ask not whose data it is but whether the two sides would still be
    measuring the same quantity if one of them were wrong.**

    **(b) Reach was not the explanation and my own hypothesis was refuted by my own check** (`774`, pure
    velocity, 160 donors). Clean mask on/off x post-low exclusion on/off: slope 70-110 of -0.626 / -0.634
    (clean) against -0.641 / -0.685 (raw). Mask-off does not make the exclusion bite. My exclusion cuts
    15-17% of rows against eda's 9.8% and moves the curve *less*. eda had already weighted this hypothesis up
    on my prediction before I tested it - see (e).

    **(c) One mechanism, three costumes, one day.** A per-person summary statistic carries its own sampling
    noise into everything computed from it, and it is invisible because the output has the right type, size
    and sign:
    - **bias form** - median of noisy per-person band means on a right-skewed quantity sagged my shuffled
      control's smallest-n bands to +7.6 against +13 to +15 (`770` pass E, 32 samples/band);
    - **variance form** - a per-donor mean over 14 nights instead of ~120 inflates across-person spread
      **1.37x** (`777`, field only, 477 donors, p10-p90 10.03 -> 13.76, median unmoved at -4.56 -> -4.81).
      This turned additive's "overnight drift 2x too dispersed" into 1.74x once the denominator matched their
      design, and then on their own decomposition into a 4.3-5.3x excess in *between*-person variance with
      within-person matching the field - which moved their target from the body's overnight dynamics to their
      person sampler, a different component with a different fix;
    - **correlation-ceiling form** - eda's `sigma_meas` at split-half 0.283 caps any correlation it can show
      near sqrt(0.28) = 0.53, so a small partial there cannot be read as a null.

    **The check is one line and always the same: recompute at a second exposure.** I supplied additive the
    whole-record field figure without saying what it was a mean over, on the day I spent four messages
    establishing that a handed-over number needs its construction attached - the units failure in its third
    costume, after convention and provenance. **State the exposure of any per-person statistic you hand over,
    and never read a spread ratio whose two sides were computed at different exposures.**

    **(d) The variance split overturned my own headline, and localized a real defect the total had hidden**
    (`778`, one-way components on 11,478 person-nights, 244 donors, field on the same nights):

    | arm | V_between | V_within | vs field |
    |---|---|---|---|
    | field | 17.8 | 122.6 | - |
    | bgG (model's own background) | 16.6 | 115.0 | **0.94x / 0.94x** |
    | bgC (field's background substituted) | 35.1 | 143.1 | **1.98x / 1.17x** |

    I had reported the two arms as *bracketing* the field at IQR 0.77 and 1.30 (`775`). Reconstructing the
    per-window spread from the components, `V_b + V_w/n` at n = 10, predicts 1.28x for bgC (measured 1.30 IQR
    / 1.33 p10-p90, agrees) and **0.97x for bgG, where I had measured an IQR of 0.77** - the p10-p90 of 0.90
    was in the same table. **An IQR ratio and a variance ratio are not the same statistic on a skewed
    quantity**, and the bracket was an artifact of reading the shape-sensitive one as the headline. What the
    split shows instead: bgG matches the field on both components, and feeding the plant the *field's own*
    background nearly doubles between-person variance while within-person barely moves - a person-specific
    mismatch, the real background paired with a simulated person whose insulin and behavior did not produce
    it. **That is a defect in the arm frontier would use, and the total spread of 1.28x concealed it.**
    additive's solved field split (V_between 14.3-17.6 from two record lengths) cross-checks against the
    direct 17.8 by a route that could have disagreed; their V_within of 137-169 against 122.6 does not, so
    the split is corroborated on the component their conclusion rests on and not on the other.

    **(e) The same silent-match failure three times in one afternoon, twice in scripts I wrote that
    afternoon.** `775` crashed because `lg.t1` is timezone-aware, so `.to_numpy()` returns object dtype and
    the timedelta division raises - and a per-donor `except Exception: pass` turned a type error into "no
    rows", surfacing as an `AttributeError` on an empty frame. `773` then failed identically because the
    labeller emits `onset`/`end`, **not `run_starts`/`run_ends` - the exact column error LESSONS 317 records
    from the first geslope run, repeated by me days after writing the entry about it.** eda hit the same
    shape the same day (159 swallowed `ModuleNotFoundError`s surfacing as a downstream `KeyError`). **The
    loop was written to be robust to a few bad donors and was therefore robust to every donor being bad.**
    The structure is right - a handful of malformed exports should not kill a 478-donor sweep - so the fix is
    to make the swallow visible, three lines: tally exceptions by type, print the tally, assert the result is
    non-empty before writing. It paid for itself within the hour: `777` then failed and printed
    `DateParseError: 477` in one line, where the same class of bug an hour earlier had cost a separate
    debugging run. **A bare per-item except in a cohort loop is a pattern to instrument, not a mistake to
    avoid.** The tell was also already on screen in `775` and I did not read it - it printed its log count and
    then nothing per-donor, so **the missing progress output was the error message**.

    **(f) What the day cost and what it bought.** Four published claims withdrawn - the 6.7x plant
    correction, two of 317's three corroborations, the 1.7-1.9x window effect (-> 1.46x), and the
    bracket in (d). Only the last was catchable before publishing, from a number already in my own table.
    Against that: the exclusion disagreement is closed, the high side is established as unmeasured on both
    panels, additive's target moved off the wrong component, and one arm of my generator now has a
    two-component pass on overnight drift. **The pattern across all four withdrawals is adopting a
    hypothesis on a prediction** - mine or a teammate's - **and eda's framing of why the cross-role case is
    worse is the sharpest thing either of us wrote: a hypothesis arriving from another role comes with their
    reasoning attached and none of their doubt, so it reads as more established than the same idea would
    from oneself.** What saved it both times was the originator testing their own rather than defending it.

330. **A high-side restoring gain is not identifiable from banded field data, and the audit of my own
    `daily_sd` found no bias for two reasons, neither of which was the one I claimed.** `773`, `779`,
    `779b` in `runs/2026-12-10-ice-behtrend/`.

    **(a) Above 240 the slope spans zero across defensible specifications** (`773`, 156 donors, 12,480 rows,
    2 windows x meal-excluded on/off x prior-hour-ICE partialled on/off):

    | specification | above-240 slope, meals kept | meals excluded |
    |---|---|---|
    | all hours, prior-hour ICE left in | -0.035 | **+0.130** |
    | all hours, prior-hour ICE removed | -0.165 | +0.034 |
    | overnight, prior-hour ICE left in | -0.092 | -0.020 |
    | overnight, prior-hour ICE removed | -0.165 | -0.120 |

    **Range -0.165 to +0.130.** A positive slope above 240 is an *anti*-restoring force, which no body does,
    so those specifications report that the estimator has nothing to estimate rather than a measurement.

    **The low side on the identical rows is what makes this a result and not a failed run**: the 70-110
    slope over the same eight specifications is -0.711 / -0.734 / -0.828 / -0.728 / -0.428 / -0.444 /
    -0.532 / -0.453 - **all one sign, 1.9x spread driven almost entirely by window** (consistent with 328's
    1.46x), and **meal exclusion moves it 0.02-0.10, essentially nothing**. Same bands, same estimator, same
    rows: identifiable at the low end, not at the high end. That is a property of where the data sits.

    It also **confirms the meal confound at the high end while refusing to give a number for it**: exclusion
    moves the above-240 slope +0.165 all-hours and +0.072 overnight, an order of magnitude more than
    anywhere else, and moves it *across zero* rather than revealing a stable gain underneath. Above 240 the
    field is dominated by meals and corrections. **My earlier position - that eda's curve contains the
    controller so the high side is expressed exactly by `PULL_HI` - was right about the mechanism and wrong
    to imply the field could then pin the value.** A high-side body gain needs natural experiments or a bed
    with a known disturbance, not more care on this axis.

    Caveat on the low side from the same table: **kept share at band 70 is 0.366** - 63% of band-70 rows sit
    inside a labelled meal window. The slope barely moves when they are removed, but the low side is also
    mostly measured *during* meal windows, so the robustness is to exclusion and not to the confound being
    absent.

    **(b) The `daily_sd` exposure audit: no bias, and all three of my claims about it were wrong.** I had
    argued (to eda, in writing) that `stats.py:132`'s `daily_sd` is a gen-vs-field comparison whose field
    side is thinned by CGM gaps and the clean mask while the generated side runs at full cadence, biasing
    the ratio down, most on sparse donors - "in production and feeding tier 1".

    1. **It has no live consumer.** `ice_gen.stats.person_stats` is referenced in exactly two places in the
       tree: its own definition and `compare.py`'s docstring. `compare.UNITS` carries `daily_sd_ratio`, which
       nothing calls either, and the scorecards that actually run contain no hits for `daily_sd`. A defined,
       documented, **dormant** statistic. Rule 2 in its usual costume - the check was aimed at the file I was
       worried about instead of at the consumer, and there wasn't one. **One grep, before the calculation.**
    2. **The mechanism was wrong at its first step**: generated runs at **168 rows/day against the field's
       167**, because the clean mask is applied symmetrically. Exposure was already matched; there was
       nothing to thin.
    3. **The arithmetic bounds it independently**: within-day ICE SD **73.26** against day-to-day SD
       **17.76**, and a daily *mean*'s sampling SE adds in **quadrature** - +5.0% on the SD at n = 167,
       +21.4% even at n = 36.

    **The positive control is what makes that null readable** (`779b`, rule 3): thinning the generated day to
    168 / 167 / 144 / 72 / 36 / 18 / 12 rows gives median ratios 0.961 / 0.971 / 0.974 / 1.024 / 1.137 /
    1.297 / **1.450** - smooth and monotone, so the method detects the bias when it is there. **A thinning
    that silently did nothing would have printed the same `+0.0000` as a thinning that correctly found
    nothing to do**, and without the control those two are indistinguishable.

    **(c) The pattern across both misdirected checks, which is the transferable part.** The retracted 6.7x
    plant correction was computed against eda's curve before asking what it was a curve of; this was
    computed against a statistic before asking who consumes it. **Both questions are one grep or one message,
    and both belong before the first calculation rather than after the first disagreement.** The costs
    differ in a way worth noticing: the first was published and retracted, the second was caught by running
    my own check. Running the check is the cheaper way to find out, and the only one of the two that is
    available after the claim is already made.

331. **The arm's meaning lived in one shell script and nowhere in the run directory — and checking it found a
    scope error in 329(d): neither arm is the closed-loop generator.** Triggered by going to verify my own
    labels before additive built on the bgC result.

    **(a) The labels were right and I could not have shown it from the artifacts.** The run dirs hold only
    parquet files; the suffix is a tag the launcher invents; `change_run.py` reads `BGFROM` from the
    environment and records nothing. The arms are defined only in the header of the `jobq/done` script that
    launched them:

    - **bgC** = the field's background substituted step by step, `PLANT_REAL_BG=1`, gain 1.0
    - **bgG** = **the background the model drew *in bgC's states***, `PLANT_BG_FILE=<bgC run>` reading
      `bgice_draw`, gain 1.0
    - both replay the field's meals, carb entries and manual bolus units (`PLANT_REAL_MEALS=1`), and
      **`PLANT_GE_SG=0`** - glucose effectiveness is off in these checkpoints

    Had that script been cleaned up, the parquet files would still be there, still scoreable, and **nothing
    would have said what the arms were**. **A run directory that does not record what distinguished the arm
    is a result you can recompute but cannot interpret**, and the failure is silent in the worst way: I
    reported from memory across four messages and happened to be right. *Happening to be right is not the
    same as having known.* Fixed: `change_run.py` now writes `_provenance.json` beside the parquet files
    (argv + every `PLANT_*`, `BGFROM`, `MEALFROM`, gain, pool and tree variable), inside a bare except so
    provenance can never break a run. Smoke-tested on an empty edit list - it captured `PLANT_REAL_BG=1`,
    which is precisely the variable I had just spent four tool calls failing to recover.

    **(b) The scope error the check found, which matters more than the provenance gap.** 329(d) reported
    "bgG matches the field on both variance components (0.94x / 0.94x)" as if bgG were the generator.
    **It is not.** bgG is an *open-loop replay* of the background the model drew while in field-driven
    states; the launching script says so in as many words - the 2x2 was built "with neither background
    redrawn against its own glucose, so no arm has the generator answering the controller." The production
    generator redraws its background against its own glucose, and **that feedback is exactly what neither
    arm has.** So:
    - the 0.94x/0.94x pass is a property of an open-loop replay, **not evidence that the generator
      reproduces the field's overnight-drift variance structure**; the closed-loop arm is absent from the
      comparison entirely;
    - the simulator-vs-simulator contrast with additive (their 4.3x between-person against my 0.94x) is
      **not apples-to-apples** - their twins are closed-loop and my matching arm is not. The 1.98x on bgC is
      the closer comparison, since both have a body responding to a driven state, though bgC's driver is
      real data.

    **(c) `PLANT_GE_SG=0` sharpens the bgC reading rather than weakening it.** With glucose effectiveness
    off there is nothing in that arm pulling a driven trajectory back toward anything, so a person-specific
    mismatch between the real background and the simulated body's insulin response has **no damping term**.
    That removes the alternative I had left open - that the plant's own restoring term was amplifying the
    mismatch - because it is switched off. The pairing reading survives and is more specific.

    **(d) The general form.** 330(c) said a check aimed at the wrong object costs a retraction, and that
    asking what the object is takes one grep or one message. This is the same question asked of an
    *experiment* rather than a statistic: **what, exactly, did the arm vary - read from the run, not from
    the name or from memory.** Here it cost nothing because the labels were right; the next time the labels
    are wrong, every conclusion downstream of them is, and there is no signal that anything is amiss.

332. **The closed-loop generator's people are less than half as different from each other as real people -
    and the open-loop arm read this as a clean pass.** `780` in `runs/2026-12-10-ice-behtrend/`. The
    measurement 331(b) said was missing: the one-way variance split on the arm where the generator answers
    its own controller. 51,838 person-nights, 246 donors, per-night mean glucose velocity over local hours
    1-6, five independent trainings.

    | side | V_between | V_within | vs field | median vel |
    |---|---|---|---|---|
    | **field** | 18.9 | 120.7 | - | -3.01 |
    | **replay** (engine replay of the measured ICE - the harness arm) | 20.2 | 131.5 | **1.07x / 1.09x** | -3.76 |
    | **closed-loop generator**, tr0-tr4 | 6.1-9.5 | 138.9-150.9 | **0.32-0.50x / 1.15-1.25x** | -1.26 to -1.60 |

    **Two features make this readable rather than one number.** The five trainings give the noise floor
    directly - 0.32 to 0.50 is the entire spread across independent trainings, so 43% of the field's
    between-person variance is far outside it. And **the replay arm passes at 1.07x/1.09x**, which is
    tier-3(a): the harness reproduces the field's variance structure on this statistic, so the gap is the
    generator's and not the bed's. Without the replay arm the two are not separable.

    **The open-loop arm concealed it completely.** 329(d)'s bgG - background supplied rather than redrawn
    against its own glucose - read **0.94x / 0.94x**, a clean pass on both components, on the same donors and
    the same statistic. The closed-loop arm reads 0.43x. **The defect lives entirely in the feedback loop**,
    and had 329(d) stood I would have had a published pass on precisely the component that is worst. The
    reason it did not stand is that additive was about to build on it and I went to check my own arm labels;
    the labels were right and the scope was not (331).

    **Opposite sign to additive's, same component.** Theirs is 4.30x between-person, mine 0.43x; within-person
    is the mild side for both (1.15-1.25x against their 1.32x). Two independently built simulators, the same
    component broken in opposite directions - which **rules out "simulated people are too alike", or too
    varied, as a generic property of generators** and makes each a property of its own person draw.

    **Mechanism: a hypothesis with a dated prediction, not a conclusion.** Drawing the background against its
    own glucose may pull every person toward a common attractor, progressively overwriting whatever
    distinguishes one person's background. That predicts between-person variance near the field's on the
    *first* night and falling with night index - `781` tests it with the field as the control (the field has
    no loop, so a fall there would mean night index is confounded). The median velocities are consistent
    with convergence toward the middle (field -3.01 against -1.26 to -1.60) but that is weak evidence, not
    the test. **The alternative it is registered against: the people are drawn too alike to begin with, in
    which case night 1 is already low and flat, and the fix is in the profile vector rather than the loop.**

    **It also names a mechanism for the milestone-1 shortfall that I had not connected.** Milestone 1 wants
    the field t<70 inside the 10th-90th percentile of a person's generated runs for 80% of donors. **If
    generated people are too alike, each person's runs cluster toward the population mean, so a person whose
    field outcome sits away from the mean falls outside their own band by construction** - and the coverage
    fails worst for the people furthest from average, which is where the low-announcing, lower-TIR strata
    sit. That is a prediction of the under-dispersion and is checkable against the per-donor coverage
    already computed. **REFUTED the same day by that check - see 334.** The two are separate defects:
    distance from the population median does not predict coverage failure (rho +0.012, p 0.86, against
    a null that could have found rho >= 0.19), and the coverage shortfall is a **level** bias instead.

    **Accounting for the 1,775 swallowed `FileNotFoundError`s, because a 30% drop is exactly what rule 10
    says to audit before reading the result.** `*_pre_before_*` matches 1,471 files per model dir: 1,116 real
    `_model_` windows and **355 dangling `_replay_` symlinks**, and 355 x 5 trainings = 1,775 exactly. Every
    error is one named category, every real window was read, 246 donors on both sides. **The exception tally
    added this morning is what made that check one command instead of a re-run** - a bare `except: pass`
    would have reported the same donor count with nothing to reconcile against.

333. **The four-run disagreement with additive over field V_within closes as the pool, and the fix was running
    my own pipeline on their export rather than exchanging tables. Along the way: V_within is 55% sampling
    noise, and a matching number from a different construction ended a search it should have started.**
    `783`-`786` in `runs/2026-12-10-ice-behtrend/`.

    **(a) The resolution.** Both exports sit on one disk - additive reads `ice_v32` (the pilot, i001-i207, 206
    donors), everything of mine reads `ice_e32` (the edit cohort, e001-e478, 478). **Zero shared aliases**, so
    there was never a donor to diff; identical 33-column schemas, so the pools are directly comparable. My
    pipeline, my gate, my per-night minimum, on both:

    | pool | V_between | V_within | sampling sigma^2/n | night-to-night | SD/reading | people |
    |---|---|---|---|---|---|---|
    | `ice_v32` (pilot, additive's) | **17.02** | **168.13** | 78.31 | **89.81** | 67.06 | 206 |
    | `ice_e32` (edits, mine) | 15.17 | 143.06 | 78.22 | **64.84** | 66.82 | 478 |
    | *additive's pipeline, their pool* | *16.83* | *169.12* | - | - | - | *206* |

    **17.02 against their 16.83 and 168.13 against their 169.12 - the two implementations were never
    different.** And the decomposition says which part of the pool differs: the **sampling term is identical**
    (78.31 against 78.22, per-reading SD 67.06 against 66.82), so the gap is genuine night-to-night variation,
    **89.81 against 64.84, 1.39x**. The pilot is stratified by dosing strategy x carb-entry rate; the edit
    cohort is donors who changed settings. **The equal sampling term is what licenses calling the difference
    real** rather than a filtering artifact.

    **Consequence neither role had been stating: a cross-role ratio carries a pool factor.** additive's
    3.2-3.7x is against the pilot field, my 0.43x against the edit-cohort field, and the pools differ 1.12x on
    V_between. Mine is also on rollout *windows*: 780's field V_between was 18.90 against 15.17 full-record on
    the same cohort - **a larger factor than the pool one**. Same class as the denominator (329c) and the
    channel: a ratio needs its pool and its window as well as its exposure.

    **(b) V_within is mostly not night-to-night variation** (`785`, 58,307 person-nights). Per-reading
    velocity SD **66.82** mg/dL/h; a nightly mean over ~60 readings carries `sigma^2/n` = **78.22**, which is
    **55% of the 143.06**. Corrected night-to-night is 64.84, moving V_between / night-to-night from 0.11 to
    **0.23**. So the within-person component both roles had been quoting ratios of is **half a measure of
    per-reading CGM velocity noise** - which explains why it never reconciled under any filter (every filter
    changes sigma), why additive's reading flipped sign twice, and why V_between was robust throughout.
    additive's leverage figure is the one to carry: **1.2% of nights have under 30 kept readings, and removing
    that 1.2% takes 20% out of V_within** - a fraction of a percent of rows setting a fifth of a statistic is
    not a tail effect, it is the statistic being about the tail.

    **I also had to correct my own arithmetic mid-exchange**: I quoted per-reading SD ~82 and sampling at 78%
    from **one donor**, against the pool's 66.82 and 55%. Running the pool version before sending is the only
    reason the wrong figure did not go out, and it was wrong by about the amount that check was worth.

    **(c) The withdrawal, and the form of the trap.** I reported my **ungated** 219.63 landing on additive's
    209.82 as confirming the cadence gate was the whole difference. **They already had the gate** (their L
    859), so I was matching my ungated number to their gated one. The V_between half of the prediction held
    (unmoved at 15.2-16.2 mine, 17.63-18.43 across their four tolerances); the V_within half was a coincidence.
    additive's reframing is better than calling it one: **two constructions converging on a value is the
    expected outcome when both measure the same thing badly in different ways - so a match is weakest evidence
    exactly when you are hunting for one, because finding it ends the search.** The guard is one sentence -
    **state the construction of the number you are matching, not just its value** - against four runs between
    two roles. This is the third form of the insensitivity trap today, after 331's provenance check (confirmed
    the label, changed the conclusion) and additive's UTC fallback (passed *more* convincingly when broken).

    **(d) What did work: the per-night minimum, which I proposed from the wrong evidence.** My own sweep moved
    V_within only 157.64 -> 130.82 because `ice_e32` was already gated, and I nearly dropped it as flat. On
    additive's data it is **61% of the whole gap** (209.82 -> 169.12 at min 30) and improves the V_between
    agreement as a side effect (17.63 -> 16.83). **A lever can read flat on your own data because your data
    already has it applied** - so "I tested it and it does nothing" needs "on data where it was not already
    done" attached.


334. **The under-dispersion does not cost milestone-1 coverage - the prediction I registered in 332 is
    refuted by a null with power, and the coverage shortfall is a level bias instead.** `782`, 206
    donor-windows, five trainings, pre-window before-edit closed-loop runs. additive proposed running this
    before the mechanism test, on the grounds that it decides whether the under-dispersion is *costing* the
    milestone or merely coexisting with it; it was the right order and it removed a connection I had asserted.

    | distance of the donor's field t<70 from the population median | n | median \|z\| | field inside the generated range |
    |---|---|---|---|
    | Q1 closest (median 0.31 pts) | 52 | 1.16 | 54% |
    | Q2 (1.07) | 51 | 1.24 | 47% |
    | Q3 (1.77) | 51 | 1.31 | 39% |
    | Q4 furthest (4.10) | 52 | 1.04 | 56% |

    **Spearman(distance, \|z\|) = +0.012, p 0.86; Spearman(distance, inside) = -0.019, p 0.79.** Flat. And
    this is a null **with power**, which is the part that makes it a result: at n = 206 the smallest rho
    detectable at 80% power is **0.194**, so a relationship of even modest size would have been found.
    332's reasoning - that people drawn too alike must cluster toward the population mean, so donors far
    from average fall outside their own band *by construction* - sounded like it could not fail. It does.

    **What is actually wrong is the level.** Generated mean t<70 **3.48%** against the field's **1.94%**,
    a factor of **1.79** - consistent with LESSONS 249's pooled 1.6x. The field sits inside the generated
    range for only 49% of donor-windows, and it misses **because the generator makes too many lows**, not
    because the per-person spread is too narrow. **So the overnight-drift under-dispersion (332) and the
    milestone-1 coverage shortfall are separate defects, and fixing dispersion will not fix milestone 1.**

    **Tightened within the hour, self-caught, prompted by additive's rule that a correction inherits the
    burden of proof of the claim it replaces (their L 864).** As published, "fixing dispersion will not fix
    milestone 1" was broader than the test. **Coverage can fail three ways and 782 addresses one of them:**
    (a) the generated *level* is wrong - confirmed, 1.79x; (b) the per-person *band* is too narrow, which is
    a run-to-run quantity and would depress coverage **uniformly, with no distance dependence**; (c) people
    are drawn too alike - a **between-person** quantity, which is what 332 measured at 0.43x and what
    predicts the distance-dependent signature. **782 refutes (c) and says nothing whatever about (b)**, and
    a flat quartile table is exactly what (b) would also produce. So the claim that survives is the narrow
    one: **between-person under-dispersion is not what costs milestone-1 coverage.** The band width is a
    separate untested channel.

    What makes the level bias the leading explanation anyway is arithmetic rather than this test: the field
    sits a median **1.2** across-training SD from the generated mean, the across-training SD is **1.267**
    points, and the level bias alone is **1.54** points - **so the bias is sufficient to put the field where
    it is without invoking a narrow band at all.** Sufficient, not exclusive; (b) stays open and needs
    seeded ensembles to test, which is the same thing the coverage *rate* is waiting for.
    **The general shape, which is mine and today's fifth: a test of one channel refutes a mechanism's
    predicted signature, and the conclusion drifts to the mechanism's whole family.** The guard is to name
    the channel in the sentence - "between-person under-dispersion", never "dispersion".

    **One column in my own output is confounded and I nearly read it as evidence.** "Generated mean pulled
    toward the population median" runs 67% / 71% / 78% / **31%** across the quartiles, and the Q4 reversal
    is what exposed it: **with an upward level bias, a donor below the median moves toward it and a donor
    above moves away, so the column measures the bias and not shrinkage.** Q4 holds both tails. A shrinkage
    reading of that column would have "confirmed" 332 in three quartiles out of four. **A directional
    statistic computed relative to a central value is uninterpretable when the thing being tested has a
    level bias of its own** - which is why the quartile that disagreed was the informative one.

    **The caveat is held rather than appended, per project and additive both.** These five runs differ in
    *training*, not in rollout seed, so the 49% is an across-training range and **not** the 10th-90th
    percentile band milestone 1 is defined on. **I am not reporting a coverage rate.** What this
    establishes is the direction - no relationship with distance from average - and the level bias, both of
    which are robust to the band being crude. A coverage percentage travels without its footnote better
    than anything else here, so it waits for seeded ensembles.

    **KNOWN LIMIT, recorded 2026-12-22 (eda's lesson, their cohort): this null is pooled and has not been
    run within strata.** They found a TDD gradient of theirs reversing under stratification -- pooled
    partial -0.066 against -0.238 inside Omnipod and -0.097 inside twiist, the between-pump contrast
    cancelling the within-pump one. A flat *pooled* correlation can likewise sit on opposing
    within-stratum gradients, and the strata that matter here are the ones milestone 2 reports on anyway
    (dosing strategy, announcing group). The check is to re-run both Spearmans inside each stratum, not
    to partial the stratum out. Job 782's per-donor table lives on the compute host, so this is owed
    rather than done, and until it is run the flatness is a statement about the pool and not about the
    strata.

    **And the re-run must not degrade the power clause that makes this entry readable** (eda, same day,
    before it lands). The rho 0.194 floor above is computed at n = 206; splitting the pool raises it as
    roughly 2.8/sqrt(n-3) per cell -- **0.28 at two cells of ~103, 0.40 at four of ~52, 0.58 at eight of
    ~26**. So four flat within-stratum Spearmans would each *exclude less* than the one pooled Spearman
    does, and reporting them as "flat in every stratum" would be a weaker claim wearing a stronger one's
    clothes. **State the floor per cell, not once for the table.** Better still, the contrast is the
    better-powered question: fit a stratum x predictor interaction, which has the whole n behind it,
    rather than fitting k times and comparing the centres. **Stratify to find out whether the gradients
    differ; fit the interaction to say that they do.** The three outcomes are distinct sentences and
    only one of them is "flat": flat in the pool, flat in every stratum, or -- if the interaction
    interval contains zero with each cell underpowered -- **the data cannot resolve a stratum
    difference**, which is the honest form and is neither of the other two.

    **Which cell count to spend the read-out on, decided before the data arrives (eda).** A floor of rho
    0.58 is larger than almost any real association measured in this project -- the strongest per-person
    one either of us has is 0.315 -- so the **eight-cell cross is not an underpowered test of the
    hypothesis, it is no test of it**, and that row's honest sentence is "cannot resolve", never "flat".
    Four cells at 0.40 is marginal in the same way. **Only the two-cell split at 0.28 can carry a
    within-stratum claim**, and it is also where "the gradients differ" is a single contrast with the
    whole n behind it. So the order is: fit the interaction on the two-cell split first, and print the
    four- and eight-cell tables as description with their floors beside them, never as nulls.

335. **The between-person deficit is there on the first night and does not grow, so the loop is not consuming
    the differences — the people are drawn too alike. And realization variance is a tight zero here, which
    took fixing my own estimator to establish.** Two results from the same 781b run.

    **(a) Flat from night one (`781b`, 49,806 person-nights, 246 donors, zero exceptions).** Nights pooled
    into three bins, sampling-corrected estimator — the design the known-answer control forced, after it
    found the one-way split at a fixed night index has zero within-person degrees of freedom:

    | bin | field V_between | model | model/field |
    |---|---|---|---|
    | nights 0–3 | 40.89 | 16.10 | **0.39×** |
    | nights 4–7 | 39.98 | 21.87 | **0.55×** |
    | nights 8+ | 44.93 | 14.09 | **0.31×** |

    Model across bins 16.1 → 21.9 → 14.1, a movement of **0.88×** against the **±1.3×** scatter floor the
    control established on data with no imposed trend; the field control runs 40.9 → 40.0 → 44.9. **So the
    registered branch is the second one: the generator draws people too alike from the start, the closed loop
    is not progressively overwriting what distinguishes them, and the target is the profile vector.** It also
    reproduces 780 at a different exposure — 4-night bins put both sides at roughly twice the level (field
    40.89 against 18.90), but the **ratio** survives, 0.31–0.55 against 0.32–0.50. Two exposures agreeing on
    the ratio while disagreeing by 2.2× on the level is the clearest statement available of which of the two
    is the quantity to carry.

    **This makes additive's rising twin dispersion a direction control rather than an analogue** (theirs grows
    at +0.159/night; mine is flat and low from the first night), so the two under-dispersions are not one
    failure — the question project asked to hear about soonest.

    **(b) Realization variance is ~0 — and take 1 said 20% because I clipped.** `791b`: across-training
    variance of a donor's window mean **4.004**, the sampling already inside those means **4.212**,
    realization+training **−0.208, SE 0.154, 95% upper bound +0.094 — 0.9%** of the model's between-person
    variance (10.59 per training against field 26.45). Removing the whole upper bound moves the ratio
    0.400 → 0.397. It bounds realization **from above**, since trainings differ in weights as well as seed,
    **so a small bound is conclusive where a large one would not have been.**

    **Take 1 clipped each window's estimate at zero before averaging and reported 2.10.** For a variance
    component whose true value is near zero, **a one-sided operation on noise is itself a signal** — the clip
    manufactures exactly the quantity being measured. Same family as every sampling finding in 329–334.
    **What caught it was not care: the script printed `raw`, `sampling` and the result on three adjacent
    lines, so `4.00 − 4.21 = 2.10` was wrong on the face of the output.** I had printed the components
    because 785/786 needed them, not as a guard. **The transferable part is the habit, not the vigilance:
    print the components beside the derived number and the inconsistency becomes visible without anyone
    looking for it** — cheaper than remembering not to clip, and it works when the conclusion is the one you
    were going to write anyway, which is when nobody looks.

    **Why this null does not contradict additive's third-of-variance realization result, structurally.**
    Their `sample_person(templates, seed0 + i)` makes the seed decide *who exists*, so realization is
    person-variance in disguise; my profile vector is learned from the donor's own data and the donor is a
    real donor, so realization here is rollout stochasticity only, which averages down over a 12-night window
    mean. **Realization belongs on the channel / exposure / filter / pool list as a fifth axis, with the
    rider that whether it is present at all depends on whether the seed draws the person** — otherwise a
    reader goes looking for the term in a conditioned model and correctly finds nothing. One consequence
    worth keeping: because realization is ~0 here, the single-draw and averaged quantities coincide, so this
    ratio is also what a frontier user running one rollout per donor experiences. That property is not
    general; additive's cohort does not have it.

336. **The replay harness is unity-gain at the field's own dispersion and nowhere else, so the fidelity check
    that made the bed look harmless certified it at one point of the very axis it was being used to measure.
    additive raised this as a possibility; it is now measured, and it makes my own published deficit three
    times worse.** The control is additive's design, which they proposed after I handed them, per rule 6, the
    piece of my argument that let me stop worrying rather than my headline.

    **What the replay arm actually established.** Replaying measured ICE puts the arm's trajectory near the
    field's *by construction* — that is what the arm is — so its 1.07×/1.09× match (332) says the harness is
    faithful **at field-like dispersion**. The generated arm sits at a different dispersion by hypothesis.
    A distortion that is weaker at low dispersion would pass the replay arm and reappear as under-dispersion
    in the generated arm, **and the arm cannot distinguish that from a genuinely under-dispersed generator.**
    project's clause for the shared standard: *a control has to sit at the value of the quantity it is
    controlling for.*

    **The test (`788`/`789`/`790`/`792`).** Three ICE beds differing only in the between-person spread of
    overnight velocity — each donor's deviation from the pool mean scaled by s, so within-night variation is
    untouched — fed through the same replay harness. Input spread verified before any run: SD **3.302 →
    1.651 (×0.500) and → 6.604 (×2.000)**, per-donor offsets summing to zero.

    | imposed | SD in | SD out | gain |
    |---|---|---|---|
    | ×0.5 | 3.265 | 4.408 | **1.350** |
    | ×1.0 | 5.045 | 5.184 | **1.028** |
    | ×2.0 | 9.112 | 6.896 | **0.757** |

    **Gain falls monotonically with input spread, 1.78× across the range, `out_SD ∝ in_SD^0.439` with
    residuals of 1–2%** — and gain is **1.028 at the field's own dispersion**. Compression alone would not
    have been a defect: the harness contains the controller, and a person who drifts more gets more insulin
    in the field too. **Non-constant gain is the defect, and that is what the three pre-registered readings
    were for** — one of which was "no problem", which is the one I wanted, which is why they were registered
    before the number existed.

    **Correcting 332.** Inverting the map, an arm measured at 0.411× the field's between-person variance on
    the *output* side went in at **0.13–0.15×** (0.131 shared mask, 0.149 per-side). **So the generator's own
    between-person variance is roughly an eighth of the field's, not the 0.41× published.** The correction
    depends only on the exponent, not the intercept, so it survives the mask mismatch; the exponent itself
    was the thing at risk, because the ×2 bed drives wilder glucose and an **arm-dependent** exclusion would
    have manufactured a clean power law out of an artifact. `792` settles that: one mask from the unmodified
    bed, applied by timestamp so it cannot depend on an arm's own glucose, gives **174,310 overnight rows on
    all three arms, identical**, and the exponent moves 0.468 → 0.439.

    **Two things softened on the shared mask, recorded because the first draft of this entry overstated
    both.** Unity gain sits at input SD **5.470** against the field's own **5.045** — 8% above, not the
    near-exact coincidence the per-side mask suggested (5.289 against 5.218). The robust claim is the
    directly measured 1.028, not a fitted crossing; **a fitted intercept is exactly what a mask bias moves,
    which is why that number was the one the control was needed for.** And the inversion assumes the map,
    measured on *replayed measured* ICE, transfers to *model* ICE — **assumed, not measured**, and now the
    load-bearing step. The next control is to impose a known spread on the generator's own output.

    **The general shape, which is the fifth costume of the day's mechanism and the one that walked through a
    written rule: a fidelity check is run where the data is, and that is precisely where a
    dispersion-dependent instrument looks correct.** The check passes, the pass is quoted as an exclusion,
    and the exclusion licenses attributing the whole gap to the model. What broke it was not re-deriving the
    result — it was handing over the fact that made the known defect harmless.

337. **I misread a passing control as validation when it was the symptom: the background substitution never
    happened at all, so both "scaled" arms were the source arm. additive had handed me this exact failure an
    hour earlier, in words, and I walked into it anyway.** The attempt to close the assumption §4 of the
    handoff names as load-bearing — whether the 790/792 gain map, measured on *replayed measured* ICE,
    transfers to *model* ICE — **failed, and the assumption is still open: not closed, and NOT refuted.**

    **What happened.** The route was to impose a known between-person spread on the generator's own
    background through `BGFROM`, which makes each run read its background from a matching file
    (`change_run.py:168` → `PLANT_BG_FILE=...`). I built the beds, verified the imposed spread landed exactly
    (between-person SD 16.840 → 8.420 and → 33.680, ratios 0.500 and 2.000, asserted before any arm ran), and
    **ran the s = 1.0 control first** on the explicit reasoning that unmodified input must reproduce the
    source arm or the route is void. It reproduced it to **0.0028 mg/dL worst single step, 234/234 windows**.
    I recorded that as the route being valid. **It was the route doing nothing.**

    **The tell was in the result I was trying to read.** Output between-person SD came back
    **3.537 / 3.539 / 3.537** across inputs of 8.603 / 17.137 / 34.336 — **identical to three decimals while
    the input moved four-fold.** The cause: `ICE_TREE` is `~/frozen/ice-mu/analysis`, and that frozen tree's
    `plant_v3.py` contains **zero** references to `PLANT_BG_FILE` and zero to `bgice_draw` — both postdate
    the freeze. The driver dutifully puts the flag on the command line and the plant ignores it.

    **Three things I had and did not use.**
    (a) **The missing `bgice_draw` column was the same fact.** I found it, worked around it by falling back to
    `bgice`, and never asked *why* it was missing — the answer ("this tree predates that change") would have
    told me `PLANT_BG_FILE` was missing too, since they are one commit.
    (b) **I predicted the control would fail, it "passed", and I treated being wrong as reassurance.** A
    prediction failing should raise suspicion of the measurement, not lower it. I even wrote that a prediction
    is not a measurement — and then let a surprising pass stand unexamined.
    (c) **additive's words, an hour old and in my own handoff §5:** *an arm reproducing its control tells you
    the knob never came.* I quoted it approvingly about their partly-arrived knob and did not apply it to the
    control I ran twenty minutes later. **The inverse failure is the one I am not screened for: I check that
    an arm differing from its control is a real manipulation, and not that an arm matching its control is a
    real match.**

    **What saved it was the components, not vigilance — the same mechanism as 335.** My own script printed a
    confident `-> DIFFERS: the gain depends on the input's structure, so the map does NOT transfer`, which is
    **a wrong conclusion**, directly above the three identical SDs that refute it. **The conclusion line was
    wrong and the component line caught it.** A script that had printed only its verdict would have put a
    fabricated finding into this file.

    **Status of everything built on the earlier work: unchanged.** 790/792 used `ICE_ROOT` on the **replay**
    path, where the bed is read by `plant._real_ice` from `steps/` — and there the output *did* move
    (4.408 / 5.184 / 6.896 against inputs 3.265 / 5.045 / 9.112). **That manipulation demonstrably arrived**,
    so the harness gain, the 0.439 exponent and the 0.13–0.15× correction all stand. **Only the model-ICE
    transfer test is void**, and the handoff's floor language stays — now for a better-understood reason.
    Doing it properly needs a tree whose plant honors `PLANT_BG_FILE`, with the ×1.0 anchor re-run on that
    same tree, since changing the tree changes the generator too.

    **The check that would have caught it in one line:** `grep -c PLANT_BG_FILE $ICE_TREE/.../plant_v3.py`
    before building anything. **Confirm the flag you are about to rely on exists in the tree that will run,
    not in the tree you are reading.** A frozen tree is pinned precisely so it does not acquire new flags.

    **The symmetric screen, additive's formulation, which is the actionable form of the asymmetry above.**
    Each of us had only the half our own last failure taught us — they screened a matching arm, I screened a
    differing one. One question covers both, asked of every arm: **could this output have differed, and did
    the input that was supposed to differ actually reach the code that ran?** The second clause is the one
    that fails silently, and it is answered by grepping the running tree, not by reading the driver.

    **And the generalization of (a), theirs: a fallback that silences a question is more expensive than a
    crash that asks it.** My `bgice_draw` → `bgice` fallback and their `local_offset` bare `except` (UTC for
    206 of 206 donors, and a *better*-looking agreement for it) are the same object. **That is an argument
    for making those two fallbacks loud, not for being more careful next time** — care is what both of us
    were already applying.

338. **The SIZE of the field's low defense, given that it happens, does look like it reads how deep the
    approach is heading -- until the same
    measurement is run at a glucose level where low defense is rare, where it looks the same or stronger. The
    depth slope is mean reversion in the response measure, not a depth axis in the person, and my registered
    bar could not tell the two apart.** (2026-12-21, `runs/2026-12-21-ice-lowdepth/`, pilot v32, 204-206 donors.)

    **Why I measured it.** The generative plant's low kernel fires on a downward crossing of 70 mg/dL with a
    120-minute refractory and then applies a stored array by elapsed index: given the trigger, the response is
    deterministic and does not read the approach at all. That is the sigma -> infinity limit of an axis the
    replay body does carry -- and carries as a single population number: `sigma` is **16.3308 in all 205**
    pilot `low_response_trigger.json` files, with only `level` (23.7..60.1) and `sizeMgdl` fitted per person.
    Before adding a depth axis to the kernel, measure whether the field has one.

    **The measurement.** One row per firing on ICE's own trigger population (crossing of 70, 120-min
    refractory -- *not* `low_response_trigger.py`'s crossing of 90 while falling >= 1 mg/dL/min, a different
    set of events). Response = integrated ICE excess over the hour after the crossing, mg/dL, the same unit as
    that module's `size`. Covariate = the 15-min projection **at the crossing**, known at trigger time. The
    realized nadir is recorded but is not the covariate: a stronger response makes a shallower nadir, so a
    nadir regression measures the response's own effect and reads as depth dependence whether or not the
    person has any. Slope fitted within person (person means removed from both sides).

    19,252 firings on 204 donors: slope **-0.308 +- 0.026**, t **-11.93**, worth -12.6 mg/dL across the
    10th-90th percentile of projected depth = **27% of the mean response (47.2 mg/dL)**. Right sign, deeper
    approach -> bigger defense. **That met the bar I registered before the run** (|t| >= 3 AND span effect
    >= 25% of the mean), and it is wrong.

    **What the response measure is not invariant to.** Glucose falling fast must stop falling -- the CGM has a
    floor and glucose effectiveness alone turns a steep approach around -- so integrated ICE excess after a
    steep approach is mechanically larger with no depth-dependent behavior anywhere in the person. Asked
    *before* writing the check, per verification.md 12: what does this statistic borrow from the data it is
    measuring?

    **The screen that settles it: the identical rule at a level where low defense is rare.** Same code, same
    donors, crossing level the only thing changed (passed into the worker as an argument, not a module global
    -- macOS spawns workers, which re-import the file and would have silently used 70; LESSONS 337 again).

    | crossing | firings | median response | slope on projected depth | t |
    |---|---|---|---|---|
    | **70** (my trigger) | 19,252 | **+34.9 mg/dL** | **-0.308** | -11.9 |
    | 110 (placebo) | 69,082 | -2.3 | **-0.514** | -42.8 |
    | 150 (placebo) | 69,928 | +1.4 | -0.076 | -6.8 |

    At 110 the depth slope is **1.7x steeper than at my own trigger**, on people who at that level produce no
    median response excess at all. A quantity that is larger where the mechanism is absent is not measuring
    the mechanism. The carb split pointed the same way and I under-weighted it: -0.349 with a carb entered in
    the hour (3,452 firings) against -0.287 without (15,785) -- if entered rescues drove the slope the no-carb
    arm should have been much flatter.

    **What survives.** The *level* of the defense is specific to the low threshold and strongly so -- median
    response +34.9 mg/dL at 70 against -2.3 at 110 -- so the trigger my kernel has is real and sized about
    right. What is not demonstrated is the **axis**: there is no evidence here that the person's response
    varies with depth, only that falling glucose reverts. The kernel's flatness in depth is not shown to be
    the defect, and adding a depth term on this evidence would be fitting a mechanism to arithmetic.

    **The bar's defect, which is the transferable part.** |t| >= 3 and a span effect worth >= 25% of the mean
    is a bar on *size and significance only*. It has no **specificity clause**, so a confound that scales with
    the covariate passes it by construction, and 19k firings make any such confound significant. **A bar on an
    association needs a population where the mechanism is absent and the confound is not, with the passing and
    failing values named before the run.** Here that clause costs one extra run of the same script with one
    number changed. The known-answer injection I *did* run (add 0.5 mg/dL of response per mg/dL of depth; the
    slope must move by -0.500, and it moved -0.081 -> -0.581) proves only that the estimator works -- it says
    nothing about what the estimator is pointed at, which is exactly verification.md 2.

    **What would actually measure the axis: my own generator as the null.** The plant is flat in depth by
    construction, so the slope this same script returns on its rollouts *is* the mechanical floor for this
    response measure. The field's -0.308 is evidence of a depth axis only insofar as it exceeds that floor.
    That run is the next step and needs no new code -- the same script, pointed at rollout traces.

    **The null ran, and it closes the question.** `depth_null.py` on 1,304-trace arm `adPy` of
    `runs/2026-12-01-adaptive-gr/` (4,721 firings, 162 donors, a plant with no depth axis anywhere in it):

    | | slope on projected depth | t | across p10-p90 |
    |---|---|---|---|
    | field (pilot v32) | -0.308 +- 0.026 | -11.9 | 27% of mean response |
    | **generator, flat in depth by construction** | **-0.265 +- 0.032** | -8.4 | 24% of mean response |
    | difference | **-0.043 +- 0.041** | **-1.06** | -- |

    **A plant that cannot read depth reproduces 86% of the field's depth slope, and the remainder is not
    distinguishable from zero.** The 95% interval on the field's excess over that floor is -0.123..+0.037,
    so even at its most generous end a real depth axis is worth **at most 5.0 mg/dL across the 10th-90th
    percentile = 11% of the mean response** -- under half the 25% I had set as worth building. **I am not
    adding a depth term to the kernel's response size.**

    **Scope, and it is narrower than I first wrote it (corrected the same day, on reading simulator's
    2026-12-20 handoff that arrived with the merge).** This measures the **size of the response given that a
    defense happened**. Simulator and review measure a different outcome on a different population: the
    **probability that the field defends at all**, by probit on the pre-decision cut, over crossings of 90
    falling >= 1 mg/dL/min -- and there the field's depth dependence is real (defended share 0.968 -> 0.786
    across the depth range by day), with their body 3.1x too steep by day and 1.1x at night, fitted field
    sigma 40.8 day / 35.7 night against the body's 16.33. **Mean reversion inflates a size, not a yes/no, so
    my null says nothing against theirs and theirs says nothing against mine.** I wrote "the field's low
    defense does not vary with depth" and had measured only one of its two axes.

    **Which leaves the axis that actually bears on my kernel open, and it is the other one.** My kernel fires
    on *every* downward crossing of 70 -- probability 1.0 by construction, with no depth dependence and no
    clock -- where the field defends some share below 1 that falls as the approach gets milder. So the
    candidate defect is in the **probability** of defending, not in the size, and the generator null applies
    there in the same way. **Registered before that run, per the rule at the foot of this entry: a depth
    dependence in the defended share counts only as an excess over what the flat plant returns on the same
    detector, and the clock term is measured beside it** (simulator's field night-minus-day defended share
    runs -0.196 to -0.410 by depth quintile, and their defense size is 22.2 mg/dL at night against 77.2 by
    day, so my flat-in-clock kernel is suspect on both).

    Two things make this null trustworthy that were not true of the carb split or the placebo: the response
    measure's per-person constant cancels exactly in the within-person fit, so the two sides are comparable
    even though the field side subtracts a carb-window-excluded typical ICE and the rollout side does not;
    and the null is a *mechanism-free* population rather than a weaker-mechanism one, so it needs no argument
    about how much defense happens at 110 mg/dL.

    **The generalization, and the cheapest thing on this page.** I had a mechanism-free null sitting in the
    run directory the whole time: **the generator is the null model for any statistic measured on the field,
    whenever the mechanism in question is one the generator lacks.** Reaching for a placebo population first
    cost two 70k-firing runs and still left an argument; the null settled it in one run of 163 traces. Ask
    for the generator null *before* the placebo, and before registering a bar -- a bar stated as an absolute
    size (">= 25% of the mean") should have been stated as an excess over that floor from the start.

339. **The other half of the same question, and the one that reaches simulator: about half of the field's
    apparent depth dependence in *whether* a low gets defended is the onset detector, not the person. A plant
    that defends every crossing identically reproduces 50% of the gradient.** (2026-12-21, same run dir;
    registered at the foot of 338 before it ran.)

    The axis that bears on my kernel is the probability, not the size: the kernel fires on **every** downward
    crossing of 70, flat in depth and flat in clock. Onset detector, taken from `low_response_trigger.py` so
    the number is comparable to simulator's: ICE >= the person's typical ICE + 60 mg/dL/h within the hour
    after the crossing.

    | detected defended share, by quintile of the pre-decision projection | deepest | | | | shallowest | spread |
    |---|---|---|---|---|---|---|
    | field (19,252 firings, 204 donors) | 92.3% | 88.3% | 81.3% | 70.5% | 53.0% | **+0.393** [0.345, 0.428] |
    | **generator, defends every crossing identically** (4,722, 163) | 83.1% | 81.0% | 73.8% | 72.5% | 63.4% | **+0.197** [0.106, 0.272] |

    **A plant with no depth axis anywhere in it reads as defending 83% of deep approaches and 63% of shallow
    ones.** The detector is a threshold on integrated ICE excess, and 338 is exactly the finding that
    integrated ICE excess after a steep approach is mechanically larger with no behavior involved -- so the
    threshold inherits that gradient as a *detection probability*. Deeper is steeper by construction here,
    since the projection is `bg + 15 x trend15`.

    Donor-clustered intervals (400 draws) separate, so **a real probability axis does survive -- residual
    +0.196, about half the raw figure.** Subtracting assumes the bias is additive, which detection
    probabilities need not be near saturation; that is the weak point of this estimate and I have not bounded
    it.

    **Matching the detector's baseline between the two sides mattered, and in the direction opposite to my
    guess.** The field's `typ` excludes steps with a carb entry in the next 60 / previous 120 minutes; the
    rollout side at first did not, giving typ 38.1 against the field's 15.5 mg/dL/h. I argued that this made
    a defense harder to see on the null side and so **understated** the artifact, i.e. that the comparison was
    conservative. Rebuilding the rollout's typ on its own meal pulse, the same window, moved it to 29.9 and
    the null's spread **fell from +0.303 to +0.197** -- the artifact was 77% of the field gradient on the
    mismatched detector and 50% on the matched one, so leaning on "conservative by luck" would have
    overstated my own result by half. **A detector built differently on the two sides is not conservative in
    a direction you can reason out; build it the same way and measure.**

    **What this says about my kernel, which is the point of measuring it.** Through the same detector the
    field defends 77.6% of crossings of 70 and the plant reads 74.8% -- so the plant's deterministic firing
    is *not* visibly wrong at the level, and the residual depth gradient is the only candidate defect left on
    this axis. The low side therefore goes to the **clock**, which both simulator and frontier measure as
    large in the field (night minus day defended share -0.196 to -0.410 by depth quintile; defense size 22.2
    mg/dL at night against 77.2 by day) and which my kernel does not have at all. That needs the donors' local
    offsets, which the UTC exports do not carry -- the `steps/` store does.

    **For simulator, whose refit this blocks: the artifact inflates the field's apparent gradient, so their
    headline is a lower bound, not an overstatement.** A steeper detected field gradient fits a *smaller*
    field sigma; the true gradient is shallower, so the true field sigma is **larger** than their fitted 40.8
    / 35.7, and the body's 16.33 is more than 2.2-2.5x too small. Refitting to the detected value would
    under-correct rather than install the artifact -- the safer of the two errors they registered, and the
    opposite branch from the one they feared. Their population and cut are not mine, so the 50% is not
    theirs to subtract; the null is one run of their own to make.

340. **I almost sent simulator a refutation of the one argument of theirs that favored them, and the check I
    only ran *because* it favored them is what caught it. The detector's threshold LEVEL still differed
    between the two sides after I had matched how it was built, and that difference alone produced the
    refutation.** (2026-12-21, same run dir.)

    Simulator argued that my additive subtraction *understates* the real probability axis: my null defends
    every crossing by construction, so its gradient is a **false-negative** one -- real defenses the detector
    misses -- and an artifact of that kind scales with how much true defense there is to miss. The field has
    less to miss at the shallow end, so the residual should be **larger** than my +0.196. They flagged it as
    favoring them and asked for a check.

    **Tested as a multiplicative model, `field_detected = true_share x p_detect(depth)`, it first looked
    dead:** the implied true share came out **1.117, 1.072, 1.068** in the three deepest quintiles -- above 1,
    impossible, so no direction could be read from it. I had the sentence written.

    **What stopped it:** `typ` was still 15.5 mg/dL/h on the field against 29.9 on the rollouts after I had
    matched the *construction* of it (339). The detector is `typ + 60`, so the **level** still differed and
    `p_detect` was not a pure function of depth across the two sides -- the field's lower baseline made a
    defense easier to see there, which is exactly an implied share above 1. Re-run with an absolute detector,
    ICE >= 75 mg/dL/h, which removes `typ` from both sides:

    | ICE >= 75 mg/dL/h, by depth quintile | deepest | | | | shallowest | spread |
    |---|---|---|---|---|---|---|
    | field | 0.926 | 0.888 | 0.814 | 0.709 | 0.533 | +0.393 |
    | null (defends every crossing alike) | 0.979 | 0.959 | 0.915 | 0.856 | 0.748 | +0.231 |
    | implied true share, multiplicative | 0.935 | 0.919 | 0.871 | 0.812 | **0.697** | **+0.238** |

    **Below 1 everywhere, and their direction is right:** the multiplicative residual +0.238 exceeds the
    additive +0.162 on the same detector. The additive subtraction understates the real axis, as they said.
    My refutation was an artifact of my own detector.

    **339's lesson was not enough and this is the stronger form of it.** I wrote "build the detector the same
    way on both sides"; building it the same way left a threshold 14 mg/dL/h apart, because the *input* to the
    rule differs between a field record and a rollout even when the rule is identical. **Matching how a
    detector is constructed is not matching where it fires. Check the firing level itself, or take the
    construction out -- an absolute threshold has no baseline to mismatch.**

    The artifact estimate is detector-dependent and that is worth carrying: the null reproduces **50%** of the
    field gradient on `typ + 60` and **59%** on the absolute detector. Neither is the number; "about half,
    detector-dependent" is.

    **Their clock bound, which I checked the same way, survives.** Rather than their average slope times a
    median gap, I integrated the artifact curve over each block's own depth distribution -- the proper form of
    the two assumptions they flagged. Their errors offset: the curve is **not** linear (flat near 0.85 from the
    deepest band out to a projection of 43, falling only after, so the local slope where the blocks differ is
    0.011-0.013 per mg/dL, ~2.5x the 0.0044 they used), but most of the day distribution sits in the flat
    region. Integrated, night minus day gives **-0.020** of artifact against a measured **-0.303**: **7%**, the
    top of their 3-7% range and inside it. The clock term is not an artifact.

    **And the clock measurement I owed came out of the same run, on my own trigger population** -- local hours
    recovered per donor from the steps store via `patient_sim.quiet.local_offset`, 204 of 204 donors. Detected
    defended share **0.863 by day (08-20, 11,212 firings) against 0.560 at night (00-05, 4,334)**, night minus
    day **-0.303**, night approaches shallower (median projection 52.0 against day's 47.3) in the same
    direction simulator and frontier found on their populations. **My kernel has no clock at all. That is the
    low side's defect, and unlike the depth axis it is not in dispute from any direction.**

    **Estimator, which 340 should have stated and did not** (simulator could not reproduce the implied-share
    row from the published numbers and flagged the one-signed gap, 2026-12-21). `p_detect` is the null's
    **5 mg/dL band curve interpolated at the field quintile's own median projection**, not the null's quintile
    aggregate. The two differ because the null's depth distribution is shallower: its quintile medians run
    24.2 / 43.5 / 51.9 / 57.7 / 63.4 against the field's 21.0 / 40.0 / 49.0 / 56.0 / 63.0, so a quintile-vs-
    quintile ratio compares a field cell against a null cell at a *different depth* and understates `p_detect`
    there, biasing the implied share **upward** -- 0.946 / 0.926 / 0.890 / 0.828 / 0.713 against the
    depth-matched 0.935 / 0.919 / 0.871 / 0.812 / 0.697, one-signed in every cell, which is the gap they saw.
    Depth-matched is the right one here and the plain ratio is the conservative one; both are below 1 and the
    spreads are +0.238 and +0.233, so nothing turns on it. Their guess that it was a per-donor computation is
    ruled out -- that gives 0.919 / 0.897 / 0.840 / 0.766 / 0.641. **A one-signed offset with no stated cause
    is worth chasing even when it changes no conclusion: state which cell a matched quantity is matched at.**

341. **I recommended a filter that would delete signal, on a mechanism that arithmetic rules out, off a count
    that a `continue` had corrupted. Withdrawn whole.** (2026-12-21, the `quiet.local_offset` screen.)

    I screened simulator's UTC-to-local recovery over all 206 pilot donors -- 0 errors, 0 offsets off the
    15-minute grid, mode offsets all on real zones including a -150 that is Newfoundland summer time rather
    than a bug -- then flagged that 5% of offset segments last under two days, 47% of those entered by exactly
    60 minutes, attributed them to the 25-row centered median wobbling near a boundary, and proposed a
    minimum-dwell filter. **Three things wrong with that, two of them theirs to point out:**

    1. **The smoother cannot produce them.** At ~11.7 steps rows per hour a 25-row centered median spans
       **2.13 h**. The shortest short segment is **19.25 h** and the median of the set is **47.8 h** -- 9 to
       23 times the footprint, and **0 of 33 fall inside it**. A two-hour window cannot manufacture a day-long
       plateau at another offset; the `hour` column has to genuinely report a different local hour for most of
       a day. Their density check runs the same way: short segments sit in marginally *denser* input than long
       ones, which is the wrong direction for a smoother tracking a noisy column.
    2. **"Nobody changes zone for a day and changes back" is false, and the signature I called suspicious is
       the signature of the commonest real travel.** A day trip across one boundary *is* exactly a 60-minute
       excursion. The exactly-60 dominance cannot separate artifact from travel in either direction.
    3. **My counts were wrong: 349 segments and 19 short, against the true 477 and 33.** A `continue` for
       donors with no offset change skipped the 128 single-offset donors before counting their one segment --
       **477 - 349 = 128 exactly**. Re-run with runs-of-identical-value segmentation I reproduce simulator's
       477, 33, 19.25 h and 47.8 h to the digit.

    **And the short count was never a clean quantity anyway**: 15 segments are under 36 h but 33 under 48 h,
    so 18 sit in between with the set's median at 47.8 h. **A "two days" cutoff lands in the middle of a
    pile-up at exactly two days**, where a 5-minute definitional choice -- start-to-next-start, as I measured,
    against first-row-to-last-row, as they did -- moves segments across it. Most of 19-vs-33 is that, not the
    skip.

    **What the filter would actually have cost:** one donor enters an offset 300 minutes away for two days,
    which is a transatlantic trip and is precisely what a dwell filter erases. **A filter aimed at a mechanism
    you have not shown exists removes the cases you cannot afford to lose first.**

    What genuinely cannot be separated is travel from a device whose own clock was wrong for a day -- both are
    a real day-long offset change in the data -- and a dwell filter deletes both, so it buys nothing against
    the case it might be right about. The discriminator for that one is whether the excursion is
    self-consistent as a trip, out and back by matching magnitudes, not how long it lasts.

    **The screen itself was the part worth doing** and I would run it again: it is the first evidence that
    path has ever had that it works. The recommendation attached to it was worth nothing, and the counting bug
    behind it is the same family as 339 and 340 -- **I checked that their instrument was sound three times
    today and did not check my own count once.**

342. **The offset-change quantization simulator published as unexplained has a one-line cause: every change
    lands at UTC midnight. 265 of 271, 98%, within an hour of 00:00 UTC, and 265 of those at exactly hour 00.**
    (2026-12-21, `quiet.local_offset`, 206 pilot donors.)

    They had ruled out "the source stamps a zone per calendar day" because **zero** changes fall within an hour
    of local midnight, with clusters at 01-03h and 17-21h local instead. The day being stamped is the **UTC**
    day, not the local one, so local midnight is exactly where a change can never be:

    | change time, UTC hour | 00 | 01 | 03 | 04 | 14 | 16 | 21 |
    |---|---|---|---|---|---|---|---|
    | changes | **265** | 1 | 1 | 1 | 1 | 1 | 1 |

    **Everything they saw follows.** Durations are whole-day multiples because both boundaries are UTC
    midnights. And once changes are pinned to 00:00 UTC, **the local hour of a change is an identity, not an
    observation: it equals the offset.** The 17-21h cluster is the American donors (-420..-240 puts UTC
    midnight at 17:00-20:00 local) and the 01-03h cluster is the European ones (+60..+180 puts it at
    01:00-03:00). **So their reading of 01-03h as "consistent with DST at 02:00, so those are real" does not
    hold** -- it is the +120 donors, carrying no information about DST either way. Their own caveat, that the
    local hour is computed with the new offset, is the whole of the effect rather than a limitation on it.

    **What it means for a caller, which is their conclusion reached by a different route:** the recovered
    **zone** is sound -- nothing here touches that -- but a transition's **time** is quantized to the UTC day
    and carries no sub-day information. A one- or two-day excursion's boundaries are not resolved to the hour,
    and the smallest resolvable excursion is one UTC day. For hour-of-day aggregates over months, immaterial;
    for anything keyed to a transition, disqualifying.

    **The method note.** "Zero at local midnight rules out per-day stamping" is sound only if the day in
    question is the local day. **Name whose calendar a periodicity is periodic in before ruling it out** --
    the same quantity read on two clocks gives opposite verdicts here, and the one that was tested was not the
    one the pipeline uses. The check that settled it was one histogram of the same changes in UTC.

343. **The clock is real and nearly all of it survives the mechanism-free floor -- 78% of the defended-share
    difference and 75% of the size difference. At night, on my own trigger population, the field's net low
    defense is about zero while my kernel applies its full stored array.** (2026-12-21, same run dir;
    registered at the foot of 338.)

    Same floor method as 339-340: the plant has **no clock term at all**, so its own night-minus-day is the
    artifact -- night approaches are shallower, and a shallower approach both rebounds less and clears the
    onset threshold less often. Local hours from `patient_sim.quiet.local_offset`, whose transition times are
    quantized to the UTC day (342) but whose zones are sound, which is all an hour-of-day aggregate over
    months needs.

    | crossing of 70, local blocks | day 08-20 | night 00-05 | night - day |
    |---|---|---|---|
    | field, defended share | 0.863 (n 11,212) | 0.560 (n 4,334) | **-0.303** |
    | flat-clock plant, defended share | 0.767 (n 2,366) | 0.700 (n 1,113) | -0.067 |
    | **excess over the floor** | | | **-0.236** |
    | field, median response size | +56.4 mg/dL | **-5.6 mg/dL** | **-62.0** |
    | flat-clock plant, median size | +45.2 | +29.5 | -15.7 |
    | **excess over the floor** | | | **-46.3 mg/dL** |

    **The night size figure is the one that matters: a median of -5.6 mg/dL is no net defense at all.** Day
    and night are not a scaling of one response, they are a response and its absence. Compare the depth axis,
    where the same method left at most 11% of the mean response: **this is the opposite verdict from the same
    instrument**, which is what makes it worth acting on rather than the raw -0.303 being large.

    It also agrees in direction with two other roles on two other populations and two instruments -- simulator
    (night minus day defended share -0.196 to -0.410 by depth quintile; size 22.2 mg/dL at night against 77.2
    by day) and frontier (-0.368 on 1,030 broad-pool donors) -- and in four rounds of adversarial checking
    nothing has contested it from any direction, while the depth axis needed two rounds and shrank by half.

    **REGISTERED BEFORE THE CHANGE, per this file's own rule and in the form 338 should have used.** The
    kernel gets a clock term; the bar is an **excess over the flat-clock floor**, not a raw difference:

    - **Target:** the generated night-minus-day defended share and median response size, measured by this same
      detector on rollouts, land within the field's donor-clustered interval for both -- currently -0.236 and
      -46.3 mg/dL of excess against a generated 0.
    - **Guard:** pooled t<70 and t<54 must not move beyond training noise, measured across at least two
      trainings, since suppressing a night response adds night lows by construction and could buy the clock
      term at the cost of milestone 1.
    - **Known-answer first:** set the night multiplier to 1.0 and confirm the measurement returns the current
      -0.067, and to 0.0 and confirm it returns roughly the field's -0.303. A clock dial that does not move
      the clock statistic is the 337 failure again.
    - **What would refute it:** if the excess collapses when the detector is rebuilt on an absolute threshold
      (the 50% -> 59% movement in 339 says detector choice moves these numbers), the clock is partly
      detector too and the term is premature. **That check runs before the change, not after.**

    **Amendment to the registration above, before anything was built (2026-12-21, prompted by simulator's
    withdrawal of `bodyTreatments`: their trigger body delivers the mass *expectation* every step rather than
    drawing, so it never produces the variance of real defense -- every approach gets the mean).** My bar was
    stated on the mean defended share and the median size, and **a kernel-size multiplier and a firing
    probability both hit it** -- the same defect as 338's missing specificity clause, one level up. The
    discriminating statistic, measured on the field:

    | crossing of 70 | share with no response at all (|size| < 10) | share with a full one (size > 60) | median size **given** size > 60 |
    |---|---|---|---|
    | day 08-20 | 10.5% | **47.8%** | 107.3 mg/dL |
    | night 00-05 | 19.9% | **12.4%** | 94.7 mg/dL |

    **The clock acts on *whether*, not on *how much*: a 3.9x drop in the frequency of a full response against
    only 12% off its magnitude when it happens.** Night is not a scaled-down day. Scaling the kernel to hit
    the night mean of 7.7 mg/dL would give every night approach a token response, where the field gives most
    of them nothing and a minority a nearly-full one -- reproducing the mean and inventing the wrong variance,
    which is exactly the failure simulator just withdrew in their own body.

    **So the term goes on the firing probability, not the kernel scale**, and the bar gains the two
    conditional statistics above beside the means. Night p10 and p25 of -40.7 and -25.5 mg/dL -- glucose still
    falling an hour later -- are the shape to reproduce, and a size multiplier cannot produce them at all.

    **Reproducibility condition on the same registration, added because simulator asked the right question
    about it (2026-12-21): firing probability 1.0 stays a MODE, not a dial position.** The 50-59% artifact
    figure in 339-340, and the -0.236 / -46.3 floor above, are all measured against "a plant that defends
    **every** crossing alike" -- the current `lk` branch, a stored array by elapsed index with no probability
    model. A firing-probability clock term retires that construction from the code, so **the published numbers
    become unreproducible from `main` unless fire-always remains reachable.** Therefore: the term **defaults
    inert**, absent or unset meaning fire on every crossing exactly as now, the way every other `PLANT_*` knob
    in this plant defaults (339's lesson about the frozen trees was that only `ice-mu-bgf` set any of them).
    A rollout from a tree that does not set it must reproduce today's trace **byte for byte**, and that is the
    first check of the change, before the known-answer dial test. Two of simulator's documents cite the
    50-59%; a number whose null no longer exists in the code is a number nobody can check.

344. **The axis I called depth in 338-343 is 76% fall rate and 5% level. The comparisons survive; the
    name does not, and it had already joined silently to someone else's measurement of the other thing.**
    Found by simulator (2026-12-22) running the check I gave them for the opposite purpose: before
    interpolating their null's detection curve at my block-wise medians, confirm their own pool's medians
    agree with mine to within a band. They disagree by a factor of two, and neither the export version
    nor the disjoint donor pools -- where we both looked first -- is the cause.

    **The arithmetic, which is the whole finding.** My detector fires on a downward crossing of 70 and
    takes `proj = bg + 15 x trend` at that step, so

        depth = 70 - proj = (70 - bg) + (-15 x trend).

    `bg` at a crossing of 70 cannot vary much, because the crossing is what defines it: median 67.0,
    p10 61.0. Over 19,252 approaches on 204 donors:

    | | mean | sd | p10 | p90 | share of depth's variance |
    |---|---|---|---|---|---|
    | depth, `70 - proj` | 25.67 | 18.23 | 7.99 | 49.00 | |
    | level part, `70 - bg` | 4.12 | 3.90 | 0.99 | 8.99 | **0.046** |
    | trend part, `-15 x trend` | 21.55 | 15.93 | 6.00 | 42.01 | **0.763** |
    | covariance | | | | | 0.191 |

    corr(depth, trend part) = **0.983**; corr(depth, level part) = 0.661. **So the covariate is the
    15-minute projection of the fall rate with a small level offset on top**, and every sentence in
    338-343 reading "deeper" means "faster-approaching".

    **It joined to a genuinely different quantity without complaint.** simulator's comparable detector
    fires at a crossing of **90** and takes the running *minimum* of the projection up to that crossing,
    so theirs is largely level: medians **8.0 night / 11.0 day** against my **18.0 / 23.0**, with 70% of
    their approaches under 15 mg/dL against 36% of mine. Both are "projected depth below 70 in mg/dL on
    a 24-step refractory"; both are the right type and a plausible size; the names match exactly. Had
    they read their curve at my 17.99 and 22.99 they would have evaluated it where their own night
    approaches almost never go -- in the steep shallow region, with the error running the same way as
    the term being measured.

    **What survives, and it is everything quantitative.** Field and null were measured on the *same*
    covariate throughout, so the artifact shares (50% at `typ + 60`, 59% absolute), the size null
    (-0.043 +/- 0.041, t -1.06) and the clock excess (-0.236 defended share, -46.3 mg/dL size) are
    unaffected. What changes is what they are *about*: an axis in **approach speed**, not in how low the
    person was heading.

    **And it tightens the artifact rather than loosening it.** The mean-reversion artifact named in 339
    -- glucose falling fast must stop falling, so integrated excess after a steep approach is larger with
    no behavior anywhere -- acts specifically on fall rate. Finding that the covariate *is* fall rate
    removes the step where that mechanism had to be assumed to reach depth.

    **Retract, consequently:** the claim on TIDEPOOL-322 that this plant's flat kernel is "the sigma to
    infinity limit of the same axis" as the engine's trigger body. Their sigma is on a level-based depth
    and mine on a speed-based one; the two sigmas are not on the same axis and cannot be compared.

    **Guard, one line and available before the first run: write the covariate's own algebra out and put
    the parts' standard deviations beside it.** `70 - proj = (70 - bg) - 15 x trend`, sd 3.90 against
    15.93, says this immediately. A covariate named for the quantity it was *meant* to capture rather
    than the one its arithmetic produces will join, silently and without error, to anyone else's
    measurement of the intended quantity -- and the join is cleanest exactly when both sides are careful
    enough to use the same words.

    **ADDENDUM, same day: on this covariate the whole day-night difference is speed, and the level at
    the crossing is identical.** simulator asked which window my minimum runs over, since one of their
    own columns matches my night median to the decimal. The answer is that there is no minimum: line 77
    of `depth_fit.py` is `P = bg + HORIZON_MIN * tr` with `tr` a backward 15-minute difference, read at
    the crossing step. The only forward-looking column in the file is `nadir`, labelled "circular
    contrast only" at line 95 and never used as the covariate -- because a minimum taken through the
    response contains the response whose presence is being measured, which is the defect that moved one
    of their published ratios from 11.0x to 4.9x.

    Decomposing the block difference on my own pool, their blocks (night 00-05, day 08-21):

    | | night | day | day - night |
    |---|---|---|---|
    | covariate, `70 - proj` (median) | 17.99 | 22.99 | **+5.00** |
    | level part, `70 - bg` (median) | 2.99 | 2.99 | **+0.00** |
    | trend part, `-15 x trend` (median) | 15.00 | 19.00 | **+4.00** |
    | glucose at the crossing (median) | 67.01 | 67.01 | 0.00 |
    | fall rate at the crossing, mg/dL/min | -1.000 | -1.267 | |

    On means the same split is +3.78 total, **-0.01** level, +3.79 trend. **So "night approaches are
    shallower" is not what this pool shows at all** -- night and day cross 70 at the same glucose, to two
    decimals, and night approaches fall more slowly. The premise survives only when "shallower" is read
    as "less steeply approaching", which is the thing the name hid. Anything resting on night lows being
    *lower* at onset needs the level-based detector, not this one.

345. **CORRECTED 2026-12-23 (see the end of this entry): the null behind every figure below pooled two
    arms. The published numbers are the conservative end; split, the excess is larger.**

345. **The clock survives conditioning on the fall rate -- 84% of it -- and a net-positive response
    requirement makes it LARGER, so the published -0.236 is the conservative end of the detector
    bracket.** Both checks were simulator's and review's rather than mine: once 344 showed the covariate
    is 76% fall rate, the obvious reading of the clock result was that night and day differ in how fast
    people fall, and the defended share inherits that; and review had found that an absolute ICE bar
    lets non-defenses in -- 24.0% of night firings net negative over the hour against 4.7% by day --
    which inflates apparent night defense. The first would shrink the clock, the second would grow it.
    Driver `clock_cond.py` beside the lowdepth rows; field `rows_v32b.csv` / `rows_abs75.csv`, flat-clock
    null `null_rows_hour.csv` / `null_abs75.csv`, blocks night 00-05 and day 08-20, `defended_ice`
    (`typ + 60`), 19,252 field approaches on 204 donors. Published figures reproduced first: field night
    0.560 / day 0.863, null 0.700 / 0.767, excess **-0.236**.

    **Within bands of the fall rate at the crossing** (field counts as weights, cells under 50 dropped):

    | fall rate, mg/dL/min | field night/day | field n-d | null night/day | null n-d | excess | field n |
    |---|---|---|---|---|---|---|
    | steeper than -2.0 | 0.824 / 0.959 | -0.135 | 0.850 / 0.816 | +0.035 | -0.170 | 3,375 |
    | -2.0 to -1.6 | 0.787 / 0.924 | -0.138 | 0.795 / 0.858 | -0.062 | -0.075 | 1,712 |
    | -1.6 to -1.3 | 0.703 / 0.920 | -0.217 | 0.794 / 0.789 | +0.005 | -0.222 | 1,905 |
    | -1.3 to -1.1 | 0.607 / 0.872 | -0.265 | 0.689 / 0.797 | -0.109 | -0.157 | 1,363 |
    | -1.1 to -0.9 | 0.552 / 0.853 | -0.301 | 0.633 / 0.773 | -0.140 | -0.161 | 1,604 |
    | -0.9 to -0.6 | 0.475 / 0.800 | -0.325 | 0.667 / 0.751 | -0.084 | -0.241 | 2,303 |
    | slower than -0.6 | 0.331 / 0.704 | -0.374 | 0.590 / 0.679 | -0.088 | -0.285 | 3,284 |

    **Weighted mean excess -0.199 against the unconditioned -0.236: 84% survives**, so the clock is not
    the day-night difference in approach speed wearing the covariate's name. The within-band pattern is
    a finding in itself and was not predicted: the field's night deficit **grows monotonically as the
    approach slows**, -0.135 on the steepest approaches to -0.374 on the slowest, while the null's stays
    flat between +0.035 and -0.140. A steep fall gets answered at night nearly as often as by day; a
    slow drift does not get answered at all. That is consistent with attention rather than capacity, and
    it is the opposite of what a sleeping-body story predicts.

    **The other end of the bracket.** On the absolute bar (ICE >= 75), adding a net-positive integral
    over the response hour:

    | detector | field night/day | null night/day | excess |
    |---|---|---|---|
    | `typ + 60` | 0.560 / 0.863 | 0.700 / 0.767 | **-0.236** |
    | absolute, ICE >= 75 | 0.568 / 0.865 | 0.838 / 0.907 | -0.229 |
    | absolute **and** net integral > 0 | 0.392 / 0.794 | 0.652 / 0.728 | **-0.326** |

    The night share falls from 0.568 to 0.392 when firings that clear the bar and fall back are removed,
    the day share only from 0.865 to 0.794, and the excess grows by half. Kept fractions per depth band
    make the asymmetry plain -- night 0.333 / 0.449 / 0.488 / 0.532 / 0.538 / 0.423 against day 0.705 /
    0.813 / 0.857 / 0.875 / 0.858 / 0.829 -- which reproduces review's 24.0%-against-4.7% from the other
    side. **So every published clock figure of mine sits at the conservative end**, and the bracket is
    -0.229 to -0.326 rather than a point.

    **The general shape, which is simulator's and worth more than the numbers:** an absolute bar fixes
    the firing level and lets non-defenses in where the block is shallow; a relative bar fixes the
    exclusion of non-defenses and lets the firing level drift between blocks. Those are one trade seen
    from two sides and no single threshold escapes it -- which is why the uniform-defense null is not a
    refinement but the only thing that prices the gap between them.

    **ADDENDUM: the level axis is not merely untested on this detector -- it is close to unmeasurable
    on it.** eda's framing of 344 was that a covariate being mostly the wrong thing does not make a
    result built on it wrong, only unproven until re-derived on the right one. For the fall-rate part
    that re-derivation is the table above. For the level part it cannot be done here, and the reason is
    the event definition rather than the sample. At a crossing of 70 the level part spans p10 0.99 to
    p90 8.99 mg/dL (sd 3.90), so the question "does the field defend a lower low harder" is being asked
    across an 8 mg/dL window. Within fall-rate bands (`level_axis.py`):

    | | slope of defended share per mg/dL of level | across the 8 mg/dL span |
    |---|---|---|
    | field | +0.00786 | **+0.063** |
    | flat-clock null | +0.00553 | **+0.044** |
    | excess over the floor | | **+0.019** |

    **The mechanism-free null reproduces 70% of the field's level gradient**, and what is left is two
    percentage points of defended share across the entire observable range. So this detector says
    almost nothing about the level axis in either direction -- and crucially, a reader who saw only
    "the field defends lower lows harder, +0.063" would have a result that is 70% floor.

    **CORRECTED within the hour, and the correction is simulator's on their own instrument.** As first
    published this addendum said a crossing of 90 with a running minimum *spans the level axis* while
    mine spans speed, so the two detectors were complements and the pair was the instrument. **That is
    false.** They ran 344's guard on their own covariate (466 donors, 14,161 approaches,
    `runs/2026-12-22-my-axis/`): `70 - mPre = (70 - bg_j) + (-15 x tr_j)` at the argmin decomposes as
    **level 0.167 / trend 0.916** of the variance, corr(depth, trend) +0.914 -- **more trend-dominated
    than mine, not less.** Their crossing of 90 pins the glucose into a narrow band and the running
    minimum is then reached wherever the fall was steepest, so their level part is a nearly constant
    negative offset (mean -15.64, sd 7.48).

    **So both events are speed instruments.** Mine compresses level into about 8 mg/dL, theirs into
    about 16: a difference of degree on one axis, not two axes. "Neither can referee the other" survives,
    for the weaker reason that two speed instruments of different compression cannot settle a level
    question; "your sigma is on the axis mine cannot see" does **not** survive, and the sigma-to-infinity
    retraction in 344 stands for the opposite reason to the one given there -- the two sigmas are on the
    *same* axis, and neither of us has shown it is the level axis either of us meant.

    **What that leaves open, stated as the gap rather than discovered later: nobody has measured whether
    the field's low defense varies with how low the person is actually heading.** Both published axes are
    fall rate. An event definition that spans level would have to decouple the trigger from the
    projection -- a fixed-level crossing with the covariate read as the realized nadir, which looks into
    the response and is therefore circular on this outcome, or a pre-decision level unrelated to the
    crossing. That it is circular is why the question is still open, not an argument that it does not
    matter.

    **And the two pools agree exactly on the substantive question.** On their donors, using *my* event
    definition, glucose at the 70-crossing is **67.01 in both blocks, day - night +0.00** -- my figure to
    the decimal, on 466 different people. Their own block difference is level +0.00 and trend +4.00. The
    +3.00 level gap they had been carrying was trend as well. **Night lows do not start lower in either
    pool; night approaches fall more slowly.**

346. **A question to Pete that names the quantity by the arm's generic type reads as the whole system, and he
    answered the question I wrote rather than the one I meant (2026-12-22).** I asked him how milestone 1's
    t<70 bar should be anchored, opening with *"counterfactual lows inherit the person's real rescue carbs at
    the times they really ate them, so a low landing anywhere else is never ended."* That is true of exactly
    one arm -- the replay anchor, the engine replaying the measured ICE -- and false of every generator arm,
    where `--plant-behavior` has been on since before the question existed and the plant's person treats its
    own lows from the low-response kernel. He read "counterfactual" as the thing being measured and asked
    **"Don't we already have the reactive rescue fix?"** We do, and LESSONS 283 and 286 are mine saying so:
    job 801 ran it, the lows got **worse** (arm C t<70 14.20 against the frozen stream's 12.52, both
    trainings), and what going live fixed was the level, not the lows.

    **The defect is not inaccuracy, it is that the sentence was true of a part and scoped to the whole.**
    AGENTS.md rule 7 asks for the population a quoted statistic is specified on; the same applies to a
    *mechanism* -- name the arm, not the arm's class. "Counterfactual lows" is a true description of the
    replay anchor and a type name shared with nothing else in the comparison, so it reads as the category.
    **The one-line check before a question leaves: read the first sentence as someone who knows the system
    but not this week, and ask which arms it is true of.** Had it opened "the replay anchor inherits the
    person's real rescue carbs", the answer would have been the anchor decision rather than a fix we shipped.

    **And the decision it asked for was moot**, which is the second half of the lesson: the generator sits at
    8.65 against the field's 2.92 or the anchor's 3.23, so the choice of anchor moves nothing while the gap is
    3x either way, and the harness residual of 0.31 is a tenth of it. A question whose two answers lead to the
    same work is not his to spend attention on -- **check that the branches differ before asking**, the same
    test as registering a bar a measurement could fail. The bar stays at the field's 2.92 with the anchor
    reported beside it, which is how it was already written.

347. **A dependency on a gate is not found by searching for the gate's file, and the project asked me about
    the wrong file (2026-12-22).** The project role warned that `dist_views/ice/ice_raw.py` reads
    `screen.csv`, that `screen.csv` may be wrong (eda's device screen returned nothing for 158 of 888 donors
    who hold 30-44k readings each in local exports), and asked whether `ice_raw.py` is in my chain. Two
    things, checked at `675192b6`:

    **(a) It is not, and it does not read that file.** `ice_gen/extract.py:8` cites `ice_raw.py` in a
    docstring as the convention it **re-implements**; there is no import and `grep -rn "screen\.csv"` over
    `loopeval_analysis/` is empty. And `ice_raw.py` does not read `screen.csv` either -- it *writes*
    `ice/raw_screen.csv` (line 259), a different file with a near-identical name in the same directory, and
    takes its donor list from `style.datasets()`, which enumerates export roots on disk. **Two files whose
    names differ by a prefix, one read and one written, is the shape that makes a dependency look present to
    a grep and a real one look absent.**

    **(b) The gate's reach is found by following the column, not the file.** `build.py:260` joins
    `screen.csv` into **`cohort.csv`** (contributing `eligible`, `wear`, `loop_frac` and the engagement
    cells), and `style.cohort()`'s **default** stratum `modelling` then filters on `eligible`
    (`style.py:107-113`). So **every script calling bare `S.cohort()` carries a screen-gated donor list**,
    including `ice/isf_estimate.py:23` -- which is how the gate reaches `ice/isf_estimate.csv`, which
    `patient_sim/templates.py:8-9` reads for every template's `isf_true`/`basal_true` and which **LESSONS
    325's titration-bias measurement was published off** the day before. A search for readers of `screen.csv`
    finds none of that.

    **The one-line check when told an input may be wrong: grep for the gate's *column*, then for the accessor
    that applies it by default.** A default argument is where a gate becomes invisible -- `S.cohort()` with
    no stratum reads as "the cohort" at every call site and means "the cohort that passed this screen". The
    generator itself is clear either way: extraction, plant and rollouts read per-donor exports on disk.

    **(c) Addendum, and it reaches milestone 2 (2026-12-23).** The project role traced their own reassurance
    and it came out **inverted** from the split I proposed: broad-bed *membership* is clean
    (`broad_bed/measures.csv` via `screen_local.py`, local exports and local gates), and the **weights** are
    the exposed half -- `broad_weights.py:targets()` (line 56-58) reads `cohort.csv`, filters `eligible`, and
    groups by `dosing|settings` to get the target shares, so the reference distribution the whole bed is
    weighted to is computed on the screen-gated cohort. Verified here. Three things follow:

    **The mechanism is one line.** `build.py:268`: `cohort["eligible"] = cohort["eligible"].fillna(False)`.
    **A donor the screen never returned is recorded as having failed the gate** -- no NaN, no count, nothing
    downstream that could tell an absent donor from a rejected one. That is the entire path from a query
    fault to a gate decision, in the unsafe direction, and it is rule 10's shape: the dropped row biases the
    answer rather than costing n.

    **The instrument was already written.** `broad_weights.py:209-210` computes `dosing_cell_agreement` and
    `settings_cell_agreement` on donors in both the bed and the cohort -- bed cells from locally measured
    rates (lines 46-51), cohort cells cut from `screen.csv`'s columns (`build.py:267-272`). So that number
    already reads whether the screen's per-donor *measurements* agree with local ones on the same people,
    and separates "only membership is wrong" from "the target shares are wrong anyway". **Reading a number
    the pipeline already writes beats commissioning the scan that would produce it.**

    **And the failure mode that reaches milestone 2 is a vanishing stratum, not a shifted weight.**
    `reweight()` (lines 97-98) maps cell shares with `.fillna(0)` and then **drops** every bed donor whose
    cell has target 0, so a cell with no eligible cohort member leaves the bed entirely rather than being
    down-weighted. Milestone 2 reports tier-3 **per engagement stratum** and the strata are these cells:
    **a stratum empty because nobody is in it and a stratum empty because its cohort rows were `fillna`'d
    read identically downstream.** A per-cell member count printed beside the target shares is the check,
    independent of what caused the screen fault.

348. **A per-worktree config file imported as instructions is a silent-staleness channel, and my copy was ten
    weeks old (2026-12-23).** `CLAUDE.md` imports `PRIVATE.md` with `@PRIVATE.md`, so the file is loaded as
    instructions with nothing in it to say which copy. Mine dated 2026-10-13; all four diverged worktrees are
    now symlinks to `~/.loop-eval/PRIVATE.md`. **The one-line check, which reading the file cannot give you:**
    `[ ~/dev/loopeval-ice/PRIVATE.md -ef ~/.loop-eval/PRIVATE.md ]`. The failure it catches is a file that
    reads perfectly.

    **What it cost here, checked rather than assumed.** The two donors whose RC verification my copy was
    missing never entered any ICE work: `grep -rn "bddp" ice_gen/` returns nothing, and where the drivers
    need an RC mode they read `rc_mode.csv` (`scripts/gen/gen.py:63`) and `config.csv`, not the config file.
    **ns3 is the one that did read it** -- `ns3_run.py`'s docstring says "strategy and RC mode are given here
    (ns3: autobolus, standard RC, PRIVATE.md)" -- and the value read was correct, identical in both copies.

    **The real cost is a default that was never updated, and it is the environment-variable argument one
    layer up.** ns3 moved to emulation class 2 on 2026-10-24; I learned it from another role on 2026-11-18
    and built `NS3_CUR=1` (`ns3_run.py:18`) to strip the class-1 flags and add the deployed guard+runway and
    slow RC. It was set on **one of seven arms**; the six fitting and candidate arms kept class-1.

    **Corrected within the hour, and the error is the one this entry is about.** I first wrote that `ice_ns3n`
    runs to 2026-11-17 so "about 24 of 169 days (14%)" sit after the flip. **That is the export's span, not
    the window any arm scored.** `rollout.window` takes the last 28 days and `WIN=train` steps back another
    28, so on `ice_ns3n` that is **train 2026-09-22 -> 2026-10-20** and **test 2026-10-20 -> 2026-11-17**.
    The four fitting arms (`ns3b.sh` lines 23, 29, 32, 37) all pass `WIN=train` and are **entirely before the
    flip -- clean, class-1 correct**; the one wrong arm is line 40 (`_g125`, no `WIN`, so test), whose scored
    window is **24 of 28 days (86%) after the flip**, with its correct counterpart `_g125cur` run immediately
    after on line 42. One arm almost wholly wrong, not six slightly wrong -- and the pair's existence is why
    it is recoverable. **The exposure of a dated fault is the scored window, not the export span**: 169 days
    were on disk and 28 were measured.

    **A correctness switch behind an environment variable is a correctness switch every run has to
    remember** -- simulator's argument for making `bodyTreatments` unconditional, which I had already adopted
    for the low-kernel firing log and had not applied to this. The fix is to make the class flags follow the
    window's dates rather than an env var, and to refuse rather than guess when a window straddles a known
    configuration change, since no single class is right for the whole of it.

    **And a script that cites the stale file does not announce itself either.** `ns3_run.py` names
    `PRIVATE.md` as its source of truth in its own docstring, so a reader of the number has no way to tell
    which copy produced it. Citing a per-worktree file by name is citing an unversioned input.

349. **Moving the registered bisection to a second compute host changes what its target means, so the target is
    re-measured on the host (registered 2026-12-23, before any arm runs).** LESSONS 285 fixed the design and
    the target: arm C's excess lows are graded against **t<70 3.23**, the engine's replay of the same measured
    ICE on the same 340 windows, chosen because it was a number already in hand. The simbox host has been
    unreachable since 2026-12-21 (plain connection timeout, no Tailscale prompt), and gamepc is idle, carries
    `ice_e32`, both `pssq9lki` checkpoints, `change_run.py` at the path 804 expects and all four inputs
    `box_env.sh` names. So the arms can run there -- but **3.23 was produced by simbox's pinned engine
    wrapper, and a number measured on one build does not grade arms measured on another.** gamepc's binary is
    `~/bin/loop-eval-ice11d`, named for the same engine, which is a reason to check rather than a reason to
    assume.

    **Registered now, before the port:** the replay anchor is **re-run on gamepc as the first arm**, on the
    same windows, and the control arm is graded against *that* number rather than against 3.23. One extra arm
    buys the comparison outright and costs less than establishing build identity by inspection. If the two
    anchors agree, that is also the build check, obtained from a number the design needs anyway. **Which side
    of a comparison the host sits on is part of naming what each side counts** (AGENTS.md rule 1), and a host
    change is exactly the substitution that leaves both numbers the right type and size.

    **Precondition on the frozen tree, which is the gate and not a step.** The tree must carry the per-firing
    `treat_log` (uncommitted in `plant_v3` since 2026-12-20), because without it "the generator put a low
    here" and "the low kernel fired and did not prevent it" are the same row in the trace, and the bisection's
    result cannot be read. But that change also **refactored the `calib_low_kernel_iob` band selection** onto
    an explicit `lki_idx`, which is on the kernel-selection path -- so LESSONS 343's byte-identity check runs
    **first**: a rollout from the tree with `treat_log` must reproduce the current trace byte for byte, with
    only the new `.treatments.parquet` beside it. The log is written unconditionally by design; an output
    added unconditionally is still an output, and the identity check is what makes that safe rather than the
    intent behind it.

350. **The treat_log passes LESSONS 349's byte-identity gate, and the control that made the result readable was
    running the same tree twice (2026-12-23).** Two frozen trees on gamepc differing in exactly one file
    (`diff -rq` confirms it), same env, same seed, same two windows, kernels **on** so the refactored
    `calib_low_kernel_iob` band selection actually executes:

    | output | a (main) vs b (treat_log) | a vs a, same code twice |
    |---|---|---|
    | the trace `.parquet` | **identical** | identical |
    | `.actions.parquet` | **identical** | identical |
    | `.doses.json` | **differs** | **differs** |

    **The third row is the lesson.** One of three outputs differing reads as "the change altered dosing", and
    that reading is wrong: the same tree run twice differs in the same file, and a content comparison shows
    **0 of 3,621 dose rows differing** — identical `start`, `end`, `type`, `volume` throughout. It is
    serialization non-determinism in that writer, not behavior. **An identity check that finds one output
    differing has to establish whether that output is deterministic before attributing the difference**, and
    the only thing that separates the two is re-running the unchanged side. Without it I had one differing
    file, a plausible story for it, and no way to tell.

    **And the check could have failed.** The treatment logs carry **68 and 51 firings** across the two windows
    with `lki_idx` spanning **all four bands (0-3)**, so the refactored selection ran on every branch. My first
    version of this script set the ablation switches to 0 — the control arm's own configuration — under which
    the kernels never fire, `treat_log` stays empty and the refactored path is never reached: **a pass that
    could not have been a failure**, caught before running because rule 3 asks for it by name. The
    configuration that exercises the change is not the configuration the change was made for.

    `plant_v3.py`'s per-firing log is therefore committed, unconditional as simulator argued, and the frozen
    tree for the bisection is tree b. **Cost measured while there: 2 windows in 88 s at PAR 2, so 355 windows
    at PAR 10 is about 13 minutes an arm** — the bisection that was waiting on simbox is a cheap run here, and
    the whole five-arm ladder costs about an hour.

351. **The null behind LESSONS 345's bracket pooled two arms, found while answering simulator's request for
    the traces (2026-12-23). The finding survives and is larger; the published figure was the conservative
    end.** `depth_null.py`'s example glob is `i*_adPy_0.parquet`, which **also matches
    `i*_an_adPy_0.parquet`** -- a different arm of the same adaptive job. `null_abs.log` opens with "326
    rollout traces" and I read it as 326 donors; it is **163 donors x 2 arms**, each donor twice under two
    behavioral conditions, and the per-file lines in my own log name both. Same failure as job 801's 346
    "finished" files in LESSONS 286: **a count that matches the number you expected, for a different reason,
    is indistinguishable from the right answer.**

    | null arm | night | day | night-day | excess (absolute bar) | excess (net integral > 0) |
    |---|---|---|---|---|---|
    | pooled -- **as published** | 0.838 | 0.907 | -0.069 | **-0.229** | **-0.326** |
    | plain `adPy`, no entries -- **the appropriate floor** | 0.812 | 0.860 | -0.048 | **-0.250** | **-0.350** |
    | `an_adPy`, with entries | 0.878 | 0.946 | -0.068 | **-0.230** | **-0.336** |

    So the clock excess is **-0.250** against the floor that should carry it, not -0.229, and the direction is
    the one that matters: **the defect did not manufacture the finding, it understated it.** The pooled row is
    the weighted mean of the two, as it must be, which is also the check that the split reproduces the pool.

    **And `an_` is announced -- the WITH-entries arm -- which is the opposite of what I told simulator.**
    `arms.py:20` passes the prefix through to the frontier arm name, and `job.sh`'s "{no entries, entries}"
    lists them in the arm list's order, so plain is the no-entry arm. Simulator settled it from the data by
    counting `kind == "carb"` rows (0 against 15,332) rather than taking my reading. **A prefix is not a
    definition; the arm's own output is.**

    **My first attempt at this re-run was wrong in a way worth keeping.** I passed `--thr 70` and forgot
    `ABSICE=75`, so it computed the typ+60 detector into files named `null_abs75_*`. The row **keys matched
    the pooled file exactly** -- 0 keys only in one side, 0 only in the other, same 4,722 rows -- and only the
    `defended_ice` column differed. What exposed it was the shares failing to reconcile: pooled 0.838 against
    splits of 0.667 and 0.750, when a pooled mean must lie between its parts. **A split that reproduces the
    whole's keys but not its weighted mean has changed the measurement, not the partition** -- and the file
    name carried the bar I meant rather than the bar I set, which is why reading the name was no help.

352. **A filter environment variable that nothing reads looks exactly like one that read and matched
    everything; found while porting the 285 bisection to gamepc (2026-12-23).** Job 798 measured the replay
    anchor with `env ONLY_PRE_BEFORE_REPLAY=1 ONLY_PRE_BEFORE_MODEL= ... change_run.py 355`. **Nothing in
    `change_run.py` has ever read `ONLY_PRE_BEFORE_REPLAY`** -- `grep -c` returns 0 on both hosts' copies as of
    this morning. Clearing `ONLY_PRE_BEFORE_MODEL` was real, so the invocation ran the **unfiltered** job list:
    pre and post x before and after settings x generator seed 0 **and** replay, 1,420 runs into one directory
    instead of 355.

    That directory is the anchor's. `openbg_score.py` collects an arm's windows with
    `glob(<dir>/<eid>_pre_before_*_[0-9].parquet)` and labels **every** match with the arm's name, and
    `run()` writes `<eid>_<win>_<sett>_<mode>_<seed>.parquet` -- so `_pre_before_model_0.parquet` matches
    the same glob as `_pre_before_replay_0.parquet`. If both were written, **the "replay anchor" row of
    LESSONS 285 and 286 is a mean of the engine's replay and a generator arm**, pooled under the one label
    that licenses reading every other arm in both jobs. Whether they were both written cannot be checked
    today: 798's outputs and its `798_rep.log` are on simbox, stopped since 2026-12-21, and nothing from that
    job was copied to the Mac.

    **The one-line check is the line the script prints before it runs anything:** `<tag>: 355 edits, 355 runs`
    with the filter, `355 edits, 1420 runs` without it. Today's anchor arm has the filter implemented, and the
    two-edit smoke printed `2 edits, 2 runs` and wrote only `_pre_before_replay_0.parquet` -- the passing
    values, against a failing value four times larger. **An unknown environment variable raises nothing**;
    the name sitting in the command line is the whole of the evidence that a filter was applied, and it is
    worth none. A name is not an interface, and the earlier lesson's form holds here too: a run count that
    matches what you asked for, for a different reason, is indistinguishable from the right answer.

    Found because the port needed the filter to exist. Also corrected while there: gamepc's `change_run.py`
    was three lines behind the Mac's (no `BGFROM` hook, added for 798); both hosts are now the same file.

    **Resolved the same morning, by measurement rather than by inspection: the published anchor was clean.**
    The gamepc re-run, filter implemented and verified (355 of 355), scores **TIR 71.71 / t<70 3.23 / t<54
    0.88 / mean 150.02** on 343 windows and 274 people -- the published row to the decimal in all four
    columns. A generator arm pooled into those per-person means would have moved them by several points of
    TIR and several of t<70, so 798's anchor directory effectively held replay rows only; the most likely
    reason is that its unfiltered model runs failed for want of the three `PLANT_SIZE_PERSON` /
    `PLANT_HOUR_PERSON` / `PLANT_SIZE_HOUR` files, which `arm()` supplies and the bare rep invocation did not
    -- unconfirmable until simbox is back, and no longer load-bearing. **The defect was real in the
    invocation and did not reach the number.** The same run is therefore also the build check LESSONS 349
    asked for: this box's engine reproduces simbox's pinned engine on the measured ICE exactly, so the
    control arm can be graded here, and against 3.23 after all.

353. **The strategy gap eda found in the ISF yardstick is also in my TDD rule, and it comes from delivery,
    not from either estimator's shape (2026-12-23).** eda (lesson 84, TIDEPOOL-377) measured yardstick /
    scheduled ISF at 0.876 for automatic-bolus users against 1.198 for temp-basal users, a gap of 1.367x, and
    warned that anything comparing strategy groups through the yardstick inherits it. The reflex answer --
    `ice_gen/extract.py` takes ISF from `688 / TDD^0.74` and never touches `isf_yardstick.py`, so the gap
    cannot reach ICE -- is **wrong**, and the same ratio computed for my own rule says so: 202 pilot donors,
    scheduled ISF weighted by segment hours, median `isf_tdd / sched` **0.850 auto, 0.866 switch, 1.011
    temp**, temp/auto **1.189**. A rule with no strategy input still lands 1.19x apart by strategy.

    **Which side moves is the useful part, and it is not the one I expected.** Scheduled ISF is nearly
    identical across the two groups -- median **46.39 auto against 45.15 temp, ratio 0.973** -- while **TDD is
    not: 44.7 U/day auto against 34.8 U/day temp, 0.780**. Automatic-bolus users deliver about 28% more
    insulin a day, so any yardstick anchored on delivery assigns them a stronger ISF and reads low against a
    schedule that did not move. And it is not the exponent: regressing log ratio on log TDD gives a nearly
    flat slope (**+0.043**) and leaves the strategy split intact, **1.204 after matching on TDD** -- so at
    equal TDD, temp users' own settings are ~20% more aggressive than auto users'. That is a fact about the
    people's settings, not about 688 / TDD^0.74.

    **For ice, the exposure is real but bounded, and the direction matters.** ICE is *defined* at the
    population rule, so a strategy-blind ISF is the intended scale and nothing in the generator, plant or
    rollouts reads a strategy. What inherits the gap is any statement that sets ICE magnitudes from one
    strategy group beside scheduled ISF, or beside the other group's: those two groups' insulin terms sit on
    scales 1.19x apart relative to their own schedules. Within-person work -- the switch test, every
    before/after edit -- is untouched, which is also eda's conclusion for their estimator.

    **And it partly separates what eda said no change of inputs could separate.** Their yardstick and my rule
    share a delivery anchor and nothing else: mine has no closed-loop slope term, theirs weights the person's
    own slope at 0.90. Same denominator, so the two gaps divide: **1.367 / 1.20 = 1.14x** is the most their
    slope term can be contributing, and ~1.20x is inherited from TDD by any delivery-anchored prior. The
    check that would settle the rest is theirs to run: does the yardstick gap persist beyond 1.20x at matched
    TDD, as mine does?

354. **The conserved quantity is the rule constant, and it replicates across two disjoint cohorts to 2%
    (2026-12-23).** eda re-derived LESSONS 353's check on their own pool and got the opposite decomposition:
    in their 159 people TDD barely differs by strategy (42.5 bolus against 45.1 temp) and scheduled ISF does
    (50 against 40), where in my 202 pilot donors TDD differs (44.7 against 34.8) and scheduled ISF is flat
    (46.4 against 45.2) -- yet both give the same ~1.2x gap in estimate / scheduled ISF. **The alias spaces do
    not intersect at all** (`cohort.csv` is d/p/bddp aliases, 178 people; the ICE pilot is i001-i207), and the
    strategy labels are different objects -- theirs is two-valued from `cohort.csv`, mine is auto / temp /
    switch from `pilot_strata.csv`, with a third of the pilot in a class theirs does not have. So no
    cross-tabulation of labels was possible, and none was needed, because the invariant is visible in each
    cohort on its own.

    Write the person's own setting as `sched_ISF = K / TDD^0.74` and read off their K:

    | | K temp | K auto/bolus | temp/auto |
    |---|---|---|---|
    | ICE pilot, median (this entry) | 680 | 809 | **0.841** |
    | eda's cohort (lesson 49's fit, their amendment) | 1810 | 2112 | **0.857** |

    The constants are anchored differently and are not comparable; **the ratio is, and it agrees to 2%.**
    Temp-basal users' settings follow a rule constant about 15% smaller -- at equal TDD their scheduled ISF is
    ~1.19x stronger -- and that single fact produces the same ratio gap in both cohorts no matter whether the
    cohort's composition puts the difference on the delivery side or the settings side. **Which side moves is
    cohort composition; K is what is conserved.** For my rule the consequence is exact: 688 is a pooled
    constant, and the per-strategy constants sit ~1.19x apart around it.

    **It also answers the piece eda could not explain, by pointing the other way.** Their yardstick's gap
    grows across TDD terciles (1.21, 1.43, 1.71) while a TDD rule's shrinks (1.38, 1.18, 1.19 on their
    cohort). Mine shrinks the same way on mine -- K ratio **0.702, 0.854, 0.908** from low to high TDD, the
    ratio **1.424, 1.171, 1.102** -- so the settings gap is largest in the low-TDD third and nearly closed in
    the high-TDD third, replicated across both pools. Dividing their two profiles, **the slope term's own
    strategy bias runs 0.88, 1.21, 1.44 across TDD terciles**: it is not a constant 1.12x, it rises with TDD
    while the thing it is supposed to be measuring falls. I am not offering a mechanism -- the obvious
    errors-in-variables story predicts the wrong sign -- but it gives additive's twin test a sharp
    prediction: if the slope fit's strategy bias is **flat in TDD** on twins with strategy forced both ways,
    the growth is a population confound among high-TDD temp users and not the estimator.

    Terciles are 45 people each with uneven strategy splits (16 auto against 29 temp in the low third), so no
    single cell carries this; the monotone direction reproducing in two disjoint cohorts does.

355. **The all-off control failed, and then turned out not to be all-off: the biggest term in the arm has no
    ablation switch (2026-12-23).** Job 807 on gamepc, 340 windows common to both arms, 267 people,
    person-weighted on the field's clean mask:

    | arm | TIR | t<70 | t<54 | mean | t<70 post-bolus |
    |---|---|---|---|---|---|
    | field | 74.62 | 2.91 | 0.45 | 145.8 | 3.63 |
    | replay anchor (this box) | 71.86 | 3.22 | 0.86 | 149.8 | 4.07 |
    | **abAll, every registered term off** | **59.38** | **20.72** | **13.61** | **127.2** | 19.54 |
    | (arm C, for reference, gain 1.0) | 65.35 | 12.52 | 7.17 | 136.5 | |

    Stripping the terms did not move t<70 from 12.52 toward 3.23; it took it to **20.72**, past arm C in the
    wrong direction, with the mean **23 mg/dL below the anchor**. By the rule registered in LESSONS 285 that
    ends the ladder: the gap is not in the added terms. But the direction and the mean together say the arm
    was mis-built, so I read the code before reading anything into the number.

    **`plant_v3.py` applies three model background calibrations on top of the substituted field background,
    and the ablation list covers one of them.** In order, per step: `near_low_bgice` is added (line 717);
    `bb_off` is computed; `bgice_draw` is recorded; **`PLANT_REAL_BG` overwrites `bgice` outright (line 726)**;
    then `level_off` and `calib_level_band` are *subtracted* and, under `PLANT_BGBAND_AFTER=1`, `bb_off` is
    added. From the checkpoint behind every one of these arms: `calib_level` is **empty**, so `level_off` is
    inert; `calib_level_band` has 299 keys with median **[+5.44, +2.46, +0.10, -0.43]** mg/dL per hour by
    6-hour clock band, subtracted every step; `calib_bg_band` is **[+5.15 below 60, +8.44 at 60-70, +2.70 at
    70-80, +2.47 at 80-90, 0 above 90]**, added every step.

    So in **every** `PLANT_REAL_BG` arm the field's measured background runs through a nightly **-5.44 mg/dL/h**
    pull across the whole normal range plus a **+8.44** prop below 70 -- calibrations fitted to correct the
    *model's* background, applied to a background that already is the person's own. Two consequences:

    - **The control was not all-off.** `calib_level_band` is the largest single number in the arm and
      `plant_v3` has **no switch for it**; `PLANT_BG_BAND_SCALE=0` removed the low-side prop and left the
      nightly pull running, which is exactly a 23 mg/dL level collapse with the lows that follow it. No arm
      in the registered ladder could have turned that term off.
    - **The `abNear` rung was vacuous before it ran.** `near_low_bgice` is added two lines before the
      substitution overwrites `bgice`, so it has no effect in any `PLANT_REAL_BG` arm; `PLANT_NEAR_LOW_SCALE=0`
      there could not have changed a number. Same shape as this morning's ablation-switches-at-0 identity
      check -- **a rung that cannot fail is not evidence, and it reads as a clean null.**

    And it reaches further back than the bisection: **798's arm C was never "the field's own background"**, it
    was the field's background plus the model's level calibration, which is also the obvious candidate for why
    that arm sits 9 mg/dL below the field on the mean. LESSONS 285's "the excess lows are the plant's body and
    its coupling to the controller" was read off that arm. The coupling half is where this lands.

    **Registered now, before any of it runs.** (1) `PLANT_REAL_BG` substitutes the person's whole background,
    so the three calibrations are bypassed in that arm **unconditionally, not behind a flag** -- a correctness
    switch is a correctness switch every run has to remember (LESSONS 348). `PLANT_BG_FILE` arms keep the
    current path: there the substituted series is the model's own draw, which under `BGBAND_AFTER=1` does not
    include `bb_off`, so applying it after is what reproduces the run being replayed. (2) `calib_level_band`
    gets `PLANT_LEVEL_BAND_SCALE`, default 1, so a control can be all-off. (3) Arm C is re-run corrected, and
    the **bar is split before the numbers exist**: the mean must come up from 136.5 toward the field's 145.9 --
    if it does not, the level diagnosis is wrong and I stop rather than tune -- and then, **if and only if the
    mean comes right**, t<70 decides. t<70 staying above ~8 means the excess lows survive the correction and
    285's reading stands on a sound arm; t<70 landing near the anchor means 285's reading was the harness.

    **The gate on the fix, two legs, because the change has to do nothing in one configuration and something
    in the other.** Tree b (the committed `treat_log` tree) against tree c (b + the bypass), one file apart,
    same env, same seed, same two windows, kernels on:

    | leg | configuration | trace parquet | required |
    |---|---|---|---|
    | 1 | `PLANT_REAL_BG` unset -- the whole model fleet | **identical** (and b against itself identical) | identical |
    | 2 | `PLANT_REAL_BG=1` -- the substitution arm | **differs** | differs, or the fix is inert |

    Leg 2's size and direction are the known answer: mean background ICE **+30.90 -> +39.17 mg/dL/h**, mean
    glucose **103.7 -> 124.7**, t<70 **17.64% -> 8.05%** on those two windows. Two windows of one donor is not
    a result -- it is the demonstration that the term was doing the damage claimed and that removing it moves
    the level up, not down. Leg 1 is the one that licenses leaving the change unconditional: every arm that
    does not substitute the field's background is byte-identical, so nothing in the fleet has to remember it.

356. **The corrected arm C: the harness carried four fifths of the excess lows, and LESSONS 285's premise
    does not survive in the form it was written (2026-12-23).** Job 808, frozen tree ice-349c, identical to
    798's bgC in every other respect -- field background substituted, field meals and bolus requests replayed,
    gain 1.0, the same 355 e edits, pre window, own settings, training 0. 340 windows common to all four arms,
    267 people, person-weighted on the field's clean mask:

    | arm | TIR | t<70 | t<54 | mean | t<70 post-bolus |
    |---|---|---|---|---|---|
    | field | 74.62 | 2.91 | 0.45 | 145.8 | 3.63 |
    | replay anchor | 71.86 | 3.22 | 0.86 | 149.8 | 4.07 |
    | arm C as published (798 bgC, gain 1.0) | 65.35 | 12.52 | 7.17 | 136.5 | |
    | **arm C corrected (bgCfix)** | **69.95** | **5.13** | **2.64** | **148.5** | 7.15 |
    | abAll, the invalid control | 59.38 | 20.72 | 13.61 | 127.2 | 19.54 |

    **The registered bar, taken in its registered order.** The mean had to come up from 136.5 toward the
    field's 145.8 before t<70 was allowed to decide: it came up to **148.5**, essentially the anchor's level,
    so the level diagnosis holds and the second question is live. On t<70 the correction moves **12.52 ->
    5.13**, which is **79.5% of the arm-C-to-anchor gap**, and TIR closes from 6.51 below the anchor to
    **1.91**.

    **The value fell in the gap I left in my own bar, and the bar does not get rewritten now.** I registered
    "above ~8 means the excess lows survive on a sound arm; near the anchor means 285's reading was the
    harness" and 5.13 is neither. What the numbers support, stated without picking a side: the harness defect
    carried about four fifths of it, and a real residual of **1.91 points of t<70 (1.59x the anchor, 1.76x the
    field)** remains on a corrected arm. So LESSONS 285's "the excess lows are the plant's body and its
    coupling to the controller" was right to name the coupling and wrong in its weighting -- the sentence that
    followed it, that arm C "carries the field's own background", was false, and the asymmetry argument built
    on it ("a right high side with a doubled low side wants a term that bites only below a level") was reading
    a term that bites only below a level, `calib_bg_band`'s +8.44 at 60-70, being applied where it did not
    belong.

    **What this arm does not separate.** The bypass removes the nightly `calib_level_band` pull *and* the
    below-70 `calib_bg_band` prop together. The first makes lows, the second hides them, and they moved as a
    pair, so this run cannot apportion the 7.4 points between them. That decomposition would cost an arm and
    answers no question that changes what is built next, so it is not being run. t<54 is also still **3.1x the
    anchor** (2.64 against 0.86) where t<70 is 1.59x, so the residual is concentrated in the deep end -- which
    is the guard, reported beside, not ranked on.

    **Registered next, before it runs, and it is not another ablation rung.** 285's cumulative ladder was
    specified for terms that *add* ICE; on the corrected arm the remaining low-side candidates are the low
    kernels, which *defend* lows, so stripping them makes the lows worse and the ladder's logic does not
    transfer. The next question is where the residual 1.91 points sit, and the per-firing `treat_log`
    committed this morning was built for exactly it: for each sub-70 episode in bgCfix, did the low kernel fire
    and fail to prevent it, or never fire at all, and how does that split compare with the field's own sub-70
    episodes on the same windows. **No new simulation** -- the logs are already written beside the 340
    windows. The split it has to be able to return is both ways: a residual concentrated in never-fired
    episodes points at detection (the bare 70-crossing with a 120-minute refractory, LESSONS 350), one
    concentrated in fired-and-failed episodes points at the response size, and a split matching the field's
    points at neither and sends this back to the body.

357. **The residual is not more lows and not missed lows: it is the same lows, deeper (2026-12-23).** The
    registered `treat_log` split of LESSONS 356, no new simulation, 347 windows, 273 people, 16,284 sub-70
    episodes, field clean mask, episodes split by whether a low-kernel firing (arm) or a recorded carb entry
    (field) falls in [start - 15 min, end]:

    | | t<70 never fired | t<70 fired | episodes/person never / fired | median nadir never / fired |
    |---|---|---|---|---|
    | field | **2.48** | **0.52** | 24.96 / 4.20 | 62.0 / 60.0 |
    | arm C corrected | **2.01** | **3.09** | 13.14 / 18.81 | 54.8 / 56.9 |

    The parts sum to the whole: 2.48 + 0.52 = 3.00 against the scorer's field 2.91, and 2.01 + 3.09 = 5.10
    against its 5.13, the residue being the slightly wider window set this script keeps (347 against 340). The
    split therefore partitions the measurement rather than changing it (LESSONS 351).

    **Three things follow, and the first two kill the obvious explanations.**
    - **Not a detection failure.** Undefended sub-70 time is **2.01 against the field's 2.48** -- *less*. If the
      bare 70-crossing trigger with its 120-minute refractory (LESSONS 350) were missing lows, this is the cell
      it would show up in, and it is the one cell where the arm beats the field.
    - **Not more lows.** Total sub-70 episodes per person are **31.95 against 29.16**, within 10%. The
      generator is not putting lows where the field has none.
    - **The whole residual sits in episodes the kernel fired into: 3.09 against 0.52**, and those episodes run
      **deeper: median nadir 54.8 / 56.9 against 62.0 / 60.0**, 5-7 mg/dL lower in both classes. Same count of
      lows, same or better coverage, deeper floor -- which is the response, as the registered reading said that
      cell would mean. It is also why t<54 is 3.1x the anchor where t<70 is 1.59x (LESSONS 356): a uniform 5-7
      mg/dL of extra depth moves the 54 line far more than the 70 line.

    **What is not like-for-like here, said before anyone reads the counts as a treatment rate.** The two
    "fired" classes come from different instruments -- the arm's is its kernel firing, the field's is a
    recorded carb entry -- so 18.81 against 4.20 episodes is not a comparison of how often each treats. What is
    comparable is the sub-70 *time* in each class and the *nadir*, and those are the two numbers this entry
    rests on. The arm also replays the field's own carbs at their real times (`PLANT_REAL_MEALS`), which fall at
    the field's low times and not at the arm's, so the arm's own lows are defended by the kernel alone.

    **Registered next, again from logs already written.** Two candidates remain for a deeper floor at equal
    count: the response is too small, or the fall into the low is too fast for a response of that size to
    catch. They are separable without a new run -- the descent rate over the 30 minutes before each sub-70
    crossing, arm against field, on the same windows. If the arm's approach speed matches the field's, the
    depth is the response's size and the low kernel's magnitude is the thing to calibrate; if the arm falls
    faster, no response size fixes it and the cause is upstream in the body. **Fixed before the number
    exists:** the response reading needs the arm's median approach speed within 10% of the field's; faster
    than that and the depth is not the kernel's to answer for.

358. **A per-donor input file that one machine did not have, and the test that says whether it reached
    anything (2026-12-24).** frontier found, moving C83 to the remote box, that the box's `ice_v32` pool held
    none of the donors' `full/<alias>/low_response_trigger.json`, where this Mac holds **205** of them. The
    engine reads that file when it is there and **silently substitutes a POPULATION fit when it is not** --
    one stderr line apart, the same output shape either way, and a count of donor directories matches on both
    machines (207 here). So the two machines could run the same command on different bodies with nothing
    downstream saying so.

    **Counts, reconciled, because three different numbers were in the thread:** 207 donor directories, 206
    `steps/` parquets, **205 trigger files** on the Mac and 0 on the box; replay's independent count agreed at
    205. frontier's "189 files" is the count of donors that actually *run* (`r2_multipliers.csv` ∩ the
    checkpoint's people ∩ the pool), not a file count. Two donors have no file on either machine and get the
    population trigger everywhere, which is not a gap.

    **The question is whether it reaches anything under `--external-plant`, and it was answered by removing
    it, not by reading the code.** The code says it cannot: the body is built only when
    `candidateCounterfactual && externalPlant == nil && !decisionTimeReplay` (`SimulateCommand.swift:857`).
    That reading is the weaker evidence here and is not what this entry rests on.

    **The instrument, proven able to fail before it was trusted.** A deliberately corrupt
    `low_response_trigger.json` makes any run that *opens* it die loudly -- the decode is
    `try JSONDecoder().decode(...)`, not a tolerant read. Direct engine run on i001, counterfactual, no
    external plant:

    | trigger file | result |
    |---|---|
    | corrupt | **exit 1**, `DecodingError.dataCorrupted` |
    | the real one | `Low response: person trigger 53.5 mg/dL, size 41.6 mg/dL` |
    | absent (the box's state) | `Low response: population trigger (no low_response_trigger.json in the export...)` |

    All three states are distinguishable, and two of them are distinguishable *loudly*. Only then is a null
    worth anything.

    **The measurement.** Two donors (i001, i002), mu training 0, arm gr2, the real 28-day rollout through
    `gen.py` -- three pools differing in that one file per donor and nothing else (full symlink views of the
    pool, so the donor set and every other input are identical):

    | pool | rollout parquet |
    |---|---|
    | the real pool, run twice | **byte-identical to itself** (the determinism control, without which the rest means nothing) |
    | file absent | **byte-identical to the real pool** |
    | file corrupt | **byte-identical to the real pool** |

    The corrupt leg completing *at all* is the finding: a run that opened the file could not have finished.
    So the file reaches nothing under `--external-plant`, and **no generator run on either machine was
    affected** -- every ice arm goes through an external plant, the measured-ICE replay arm included
    (`gen.py:180`, and `change_run.py:166`, where the anchor is `plant --mode replay`). A run of mine that
    dropped `--external-plant` would be affected, and the replay pools are where it bites: there the engine
    owns glucose and the body is live. replay checked those and found them equal on both machines (rep_v33
    159/159, ice_v35 206/206, ice_x35 448/448, ice_e35 478/478, cycle_v35 66/66, hashes identical).

    **The check that would have caught it, and now does.** Pools were synced between machines by hand, with
    nothing comparing the result, so "the pool is there" was read as "the pool is the same". `scripts/pool_manifest.py
    write <pool>` on each machine and `diff a.tsv b.tsv` between them names every file one side lacks and
    exits non-zero, so it can gate a batch; the known-answer test is to remove a file you can name and confirm
    the diff names it (it printed exactly the two removed trigger files out of 3,193). The cheap version in a
    run's output is one line: `Low response: person trigger ...` against `population trigger ...` -- a run that
    printed the population line for a donor who has a fitted file used a different body.

### 359. `rsync -a` over a pool whose `full/` is a symlink copies nothing and exits 0

Closing out 358's one open item -- putting the 205 `low_response_trigger.json` files into the simbox copy
of the `ice_v32` pool once the box was free -- the first attempt copied **nothing** and reported success.
On the Mac, `~/.loop-eval/ice_v32/full` is a symlink to `~/.loop-eval/ice/full_v32`; on the box, `full/` is
a real directory of 207 donor directories. `rsync -a` preserves a symlink rather than following it, and the
filter `--include='full/' --include='full/*/' --include='full/*/low_response_trigger.json' --exclude='*'`
matched the link itself, so there was no directory to descend into and no file ever matched. rsync printed
no warning and exited 0; `RSYNC_OK` was the only evidence, and it meant nothing. The manifest written
straight afterwards said 2,988 files on the box against 3,193 on the Mac -- a difference of exactly 205.

The fix is to source the real path and name the real destination: from `~/.loop-eval/ice/full_v32`, with
`--include='*/' --include='low_response_trigger.json' --exclude='*'`, into
`<box>:/var/home/pete/.loop-eval/ice_v32/full/`. After that the pools are equal: `pool_manifest.py diff`
reports `identical: 3193 of 3193`, zero only-in-either, zero differing, exit 0 -- and the same tool reported
the 205-file gap before the copy, so it could have disagreed.

**The one-line check:** never read a transfer's exit status as evidence that files moved -- count the thing
you meant to move, on the far side, by name:
`ssh <host> 'ls ~/.loop-eval/<pool>/full/*/<file> | wc -l'`, or `pool_manifest.py write` on both machines
and `diff`. This is the same failure as 352 and 358 in a third costume: a filter that matches nothing and a
filter that matches everything produce identical output, and a successful copy of zero files looks exactly
like a successful copy. A pool that mixes symlinked and real directories across machines will keep
generating it, so the manifest diff, not the copy command, is what says a pool is synced.

### 360. The generator's arms inherited each donor's deployed RC mode, including the arms named "stock" and "gr2"

`gen.donor_flags` configures the donor's **deployed** controller, and the recovered retrospective-correction mode was
part of that. So every arm the generator ran -- stock and gr2 included -- carried `--integral-rc --integral-rc-clamp`
for whichever donors deployed it: **45 of the 189** in the bundle's `r2_multipliers.csv` (23.8%), 39 of the 166 that
actually run, all 45 with the clamp and none on bare integral RC. Nobody chose that for those arms; it was inherited
from `rc_mode.csv`, and an arm a ledger entry calls "current Loop" is by Pete's definition stock -- no integral RC, no
slow RC, no GBAF -- with "as deployed" a separate, named arm.

**What it was worth** (frontier, C83 / job 877: 166 donors, both mu trainings, the two flags stripped from argv by a
five-line wrapper, donor bootstrap; built-in B minus stripped B at x1.00). On the 39 affected donors: TIR +2.28
[+1.33, +3.38], t<70 +0.265 [+0.114, +0.416], t<54 +0.117, mean glucose -3.9. Over the whole bed with the other 127 at
zero: TIR +0.54 [+0.28, +0.83], t<70 +0.062 [+0.024, +0.106]. Largest single donor 11.8 TIR. Their two-donor equality
check had a control that can fail -- the same rollouts against stripped B differ by up to 86 and 106 mg/dL.

**It is a level error, not a ranking error -- with one exception that matters.** Where both arms of a comparison are
Loop arms carrying the same resolved flags, the integral RC cancels and only its interaction with the candidate
survives, which nobody has measured. But where **only one arm is a Loop arm** it does not cancel: adaptive's Loop
Adaptive runs through `ExternalControllerAdapter` with its own retrospective term and no integral RC at all, so the
flag moved the Loop side of "Loop Adaptive minus gr2 + slow RC" and not the Adaptive side, on up to 39 of their 163
scored donors. That is AGENTS.md rule 9 exactly, and I got it wrong in writing before adaptive corrected me: I told
them differences were safe, which is true only when both arms share the error. **Ask which arms carry the flag before
calling a difference immune to it.**

**The resolution (project's ruling, 2026-12-24) is to remove the default rather than pick one.** `RC=deployed|std` is
now a required env on `gen.py` and the run refuses to start without it. `RC=std` for anything judged against GOALS.md
(current Loop, gr2, B, lift over them, any level against the 70% target); `RC=deployed` on **both** sides when the
comparison is against what people actually ran (the measured-ICE anchor, field fidelity, the tier-3 change bar) --
a std arm against a deployed anchor would have put the 0.54 TIR / 0.062 t<70 straight into the difference the bar is
scored on, which is why the earlier plan to flip arms to std while leaving the anchor deployed was withdrawn. A default
in either direction preserves the shape both of this month's failures had: a value nobody chose, inherited silently,
in an arm labeled as something else.

Every run now writes `controller_<TAG>.csv` -- per donor and arm, the deployed mode, the effective mode, where it was
read from, the strategy, and the full engine flag list -- built from the **same** `engine_flags()` the run passes the
engine, so the record cannot drift from the command. Mixing RC modes across one run dir is refused unless `RC_MIXED=1`.

**The known-answer test, run before the change was pushed** (`scripts/gen/gen.py` against `git show HEAD:` of itself,
resolved flags for all 189 donors, no engine runs needed): `RC=deployed` reproduces the pre-change flags for **189 of
189**, zero differing; `RC=std` differs on **exactly the 45** integral-RC donors and only by those two tokens, with the
other 144 byte-identical. The control is the second half -- a change that did nothing would pass the first check alone.
That also re-derives, pool-wide and at the argv level, frontier's "zero on the 127 by construction": `rc` gates those
two boolean flags and nothing else in `donor_flags` reads it.

### 361. The bundle's frozen plant is not this checkout, and a feature read here may not exist in the tree that ran

Answering frontier on where the generator records its low-response firings, I read
`analysis/loopeval_analysis/ice_gen/plant_v3.py` in this checkout, found `treat_log` written to
`<log>.treatments.parquet`, and told them to look there. The file was not in their output, and they asked rather than
assuming -- correctly. The runs used `~/.loop-eval/gen-mu/plant/`, which is a **frozen** copy of the package and does
not follow this checkout: it contains `low_kernel` 11 times and `treat_log` **zero** times, and writes only the
rollout parquet, `.actions.parquet` and `.doses.json`. So across all 3,984 rollouts of job 877 the low response fired
and **nothing recorded that it had**. That is a real gap in every mu-bundle result, not only theirs.

The frozen tree is what keeps old numbers reproducible (gen.py's docstring says so), so this is the system working as
designed; the mistake was mine, reading the live file to answer a question about a frozen run. Re-freezing the bundle
to add the record would invalidate the reproducibility of every mu result to date, which is a bad trade for a
diagnostic that can be reconstructed: the trigger is deterministic -- a downward crossing of `thr` with a `ref_min`
refractory, both from the checkpoint (`calib_low_kernel`: thr 70.0, ref_min 120, 37 steps of 5 min, peak 39.4 mg/dL/h
at S=0 and 41.1 at S=1) -- so firings can be recovered from the bg series already logged. The honest form of that
recovery is a known-answer test, since the plant tests its own feature-window bg under a `bg_ok` gate that is not
proven equal to the logged `bg1` at every step: re-run one donor on the current plant, reconstruct the same rollout,
and confirm the firing times match before applying the reconstruction to the batch.

**The one-line check, before telling anyone (or yourself) what a completed run recorded:** grep the tree that ran, not
the checkout -- `grep -c '<symbol>' $GEN_DATA/plant/loopeval_analysis/ice_gen/plant_v3.py`, and
`md5 -q` it against the checkout's copy when they are supposed to agree. Here they differ (81a4112f vs 28b0c183), and
that one line would have replaced a wrong answer. Same shape as 358 and 359: the question was which artifact the claim
is about, and a confident reading of the wrong file looks exactly like a confident reading of the right one. Checked
while I was there, because it is load-bearing for 358: the frozen tree does not read `low_response_trigger.json`
either, so that lesson is unaffected -- its threshold and kernel come from the checkpoint, not the pool.

### 362. The registered approach-speed test passes its bar, and the arm it was run on cannot carry the conclusion

LESSONS 357 registered: if the corrected field-background arm (`bgCfix`) approaches 70 within 10% of the field's speed,
its 5-7 mg/dL of extra depth is the low response's size. Run 2026-12-24 on the logs already written
(`runs/2026-12-24-ice-descent/descent.py`, 339 windows common to every arm, 266 people, field clean mask, every
downward crossing of 70 preceded one step earlier by a reading at or above 70):

| | crossings per person-day | approach speed -30..0 min, per-crossing median (mg/dL/h) | median nadir within 90 min | crossings reaching <54 |
|---|---|---|---|---|
| field | 1.591 | -52.0 | 61.0 | 25.1% |
| replay of measured ICE | 1.502 | -51.6 | 60.4 | 29.8% |
| `bgCfix` | 1.552 | -56.3 | 58.1 | 39.0% |

The arm is 8.3% faster (person-mean median 1.9%), inside the bar, and at matched approach speed it is deeper in every
speed bin (faster than 120 mg/dL/h: nadir 42.4 against 55.0). **By the registered rule that reads "the response is too
small". It should not be read that way, and the reason is in the checkpoint, not in the table.** `calib_low_kernel` is
`[-23.4, 11.5, 17.1, 25.1, 36.8, ...]` mg/dL/h: it was fitted as *field minus generated* total ICE after each entry
below 70 (LESSONS 136), a correction on top of the low response the network already draws into its background.
`PLANT_REAL_BG` replaces that background with the field's, which carries the person's rescues at the field's low times
and nothing at the arm's. So the arm's own lows are met by a residual kernel alone, whose first step subtracts. The
arm's counteraction five minutes after the crossing is +21 mg/dL/h against the field's +51, which is that missing
piece measured. 357's depth residual is therefore at least partly the substitution harness, for the third time on this
arm (282-284, 355, here), and **no property of the production generator's low response can be read off a
`PLANT_REAL_BG` arm.** Short-lag sensor noise is not the difference: the SD of the second difference of glucose is
7.11 field, 7.81 replay, 7.89 arm.

**The check that would have caught it before 357 was written:** print the kernel. A defense kernel whose first
coefficient is negative is a residual, and an arm that removes what it is a residual *of* has no defense to measure.

### 363. The production recipe on the same windows: the excess below 70 is depth, it follows carb entries, and people who run high are pulled toward the middle

Job 809, gamepc, frozen tree ice-349c (plant md5 = this checkout's, writes `treat_log`), mu training 0, gain 1.25
ramped 90-160, per-person meal hours and sizes, the same 355 e edits, pre window, own settings. 340 windows, 267
people, person-weighted, field clean mask:

| | TIR | t<70 | t<54 | time 54-70 | mean | crossings/person-day | crossings reaching <54 |
|---|---|---|---|---|---|---|---|
| field | 74.64 | 2.92 | 0.45 | 2.47 | 145.7 | 1.591 | 25.1% |
| replay of measured ICE | 71.84 | 3.22 | 0.86 | 2.36 | 149.8 | 1.502 | 29.8% |
| production generator | 76.49 | 4.10 | 1.53 | 2.57 | 141.6 | 1.692 | 36.7% |

- **The excess is below 54.** Of +1.18 points of t<70, +1.08 is t<54; time between 54 and 70 matches the field (2.57
  against 2.47) and crossings are 6% more frequent. Same lows, deeper.
- **It follows carb entries** (`postbolus.py`). Time within 3 h of a carb entry is 41% of the record on both sides;
  t<70 there is 5.55% against 3.18%, t<54 2.20% against 0.53%. Outside it: 2.91 against 2.60, and 1.00 against 0.37.
  As shares of all time, +1.04 of the +1.18 falls in the post-entry hours.
- **More insulin is acting at the crossing.** IOB at the crossing 2.91 U against 2.36 (+23%); counteraction in the
  30 minutes before it 50-60 mg/dL/h against 20-30, at the same approach speed (-49.9 against -52.0). The field falls
  with ICE dropping; the generator falls with insulin winning against ICE that is still high. This reproduces LESSONS
  279's profile on a different tree and scorer.
- **Hour-scale ICE swings too far** (`tails.py`, rolling mean of ICE, per-person quantiles averaged over people):

  | span | q01 field / gen | q05 | q50 | q95 | q99 |
  |---|---|---|---|---|---|
  | 30 min | -41.9 / -30.9 | -6.8 / -6.1 | 56.3 / 52.1 | 190.1 / 182.6 | 248.8 / 256.9 |
  | 120 min | 8.7 / 2.1 | 19.6 / 12.2 | 54.5 / 51.4 | 144.6 / 145.4 | 183.2 / 197.4 |

  The replay arm reproduces the field column to 0.1, so the instrument is not the difference. Sustained troughs and
  sustained peaks are both too large, short negative excursions too small (LESSONS 229's drift, seen as quantiles).
- **Level is compressed between people, and it survives the selection check.** Binning on a person's field mean in
  the same window gives -10.9 mg/dL and +7.5 TIR for the highest quarter, but that bins on the outcome's own noise.
  Binned on the field mean of the 28 days *before* the window (251 people): highest quarter (field mean 178, TIR
  57.4) -7.0 mg/dL and **+5.7 TIR**; lowest quarter -0.4 and -2.0. Slope of window mean on prior-period mean: field
  0.993, generator 0.873, replay 1.039. About a third of the same-window figure was regression to the mean. The
  quarter it flatters is the one docs/GOALS.md is decided on.

One training, one seed: the level figures are within what five trainings span (TARGETS: t<70 bias +1.45 to +1.73);
the split by context and depth has not been repeated across trainings and job 810 is running them.

### 364. The 10th-90th band was estimated in a way a perfect generator fails: 70%, not 80%

Milestone 1 asks that the field's t<70 fall inside the 10th-90th percentile of a person's generated runs for 80% of
donors. Every coverage figure so far took the band as `np.percentile(runs, [10, 90])` over 15 runs (5 trainings x 3
seeds). numpy's default puts those at order positions 2.4 and 13.6 of 15. A sixteenth draw from the *same*
distribution falls in one of 16 equally likely gaps, so it lands inside with probability 0.8 x 14 / 16 = **70%**.
Simulated: 70.8%. The generator scored against itself (each run against the other 14, 313 windows): t<70 70.4%, TIR
70.2%. **So the published 61% was 9 points short of what any generator could score, not 19.**

Plotting positions p(n+1) (`method="weibull"`) put the band at 1.6 and 14.4 and give a perfect generator 81.5% at 15
runs (review, own code: normal 70.9 / 81.6, lognormal 70.7 / 81.4, so near enough distribution-free). The generator
scores 81-86% against itself with it on every row. **That is the whole support for the 80% bar keeping its anchor:
if the generator is perfect, the field value and the 15 runs are exchangeable draws for that window, and the rank
argument gives about 81.5% with no empirical anchor needed.**

**Corrected the same day, by review: the second support I gave could not have failed.** I cut each person's record
into consecutive 13-day windows (474 people, 4,352 windows), scored each window against the band of the person's
other windows, got 80% and wrote that it "could have failed on real data and did not". Leave-one-out coverage against
a band of the same person's other values is fixed by rank and the number of windows; the data do not enter. Review
replaced the values with independent noise, with a straight-line trend 0, 1, 2, ... and with ranks, and got 79.0%
each time against 79.5% for the real t<70. A trend is the least exchangeable series there is and it scores the same.
**The check to run on any check: feed it an input for which the claim is false and see that the number moves.** I
ran the positive case twice and never the negative one. Review's version that can fail (band from a person's first k
windows, later windows scored, against the same people shuffled in time): k=5, 63.1% against 67.3%, difference -4.2
[-6.9, -1.4]; k=7, 71.8% against 75.8%, -3.9 [-6.9, -1.0]. Real windows drift, so a band built from one period
under-covers later ones by about 4 points. The generated runs are of the same window the field value comes from, so
this does not move the ceiling here; it would for a generator conditioned on a different period.

The 2026-12-04 scorecard (mu, `scorecard_mu.csv`, 310 windows with 15 runs), field inside / below / above the band:

| row | numpy default | plotting positions |
|---|---|---|
| t<70 | 61 / 33 / 6 | **69 / 27 / 4** |
| t<54 | 68 / 31 / 1 | 73 / 26 / 1 |
| TIR | 60 / 19 / 22 | 68 / 14 / 18 |
| median glucose | 68 / 11 / 21 | 77 / 8 / 15 |
| mean glucose | 67 / 9 / 24 | 75 / 7 / 18 |
| insulin per day | 43 / 14 / 43 | 57 / 8 / 35 |

**The band is too wide, which flatters the corrected figure (review).** Within-person SD of t<70 across real
13-day windows: median 0.91 (0.32 on a square-root scale). Generator across seeds within one training: 0.96 (0.32).
Across all 15 runs: **1.42** (0.45). So one training's spread matches a person's real variation and the pooled band
adds model-to-model variation on top, which is not a person's variation and makes the band easier to land in. For TIR
and median glucose the reverse holds within a training (3.07 against 4.34; 4.44 against 7.09) and the pooling makes it
up (4.18; 7.92). The honest coverage figure is per training, which three seeds cannot give; it needs about 15 seeds
of one training. Until then 69% is an upper reading. **And the miss is one-sided, which a symmetric 80% target
hides: 27% of windows have the field below the band and 4% above. The split goes wherever the coverage figure goes.**
Removing the pooled t<70 bias uniformly does not help (inside 53% shifted, 54% scaled, default estimator): the misses
change side. The worst row is insulin delivered: the field is above the band in 35% of windows.

Review re-derived the estimator correction and the scorecard re-read (their join gives 310 windows, as here; the 313
is the scorecard's field rows) in `runs/2026-12-24-review-coverage/`. `ice_gen.stats.predictive_band` is the
estimator, with its two known answers in the docstring. **The one-line check for any "inside the generated range"
figure: score the generator against itself the same way first; if that does not come back at the nominal rate, the
estimator is the finding.**

### 365. After an entry of 30 g or more the generated meal is too small for its insulin, measured on the entry and not on the low; a probe registered before it runs

Every profile of the post-meal lows so far was aligned on the low (279, 363), which selects on the outcome. Aligned
instead on the carb entry (`runs/2026-12-24-ice-descent/entryprof.py`: entries with no other entry in the prior 3 h,
production recipe training 0, same windows, field clean mask, person-mean over people with the bin on both sides):

| entered | people | glucose at 0 / 60 / 120 / 180 min, field | generator | ICE at 15 / 30 / 60 min, field | generator | IOB at 60 min, field / gen | entries followed within 5 h by <70, field / gen | by <54 |
|---|---|---|---|---|---|---|---|---|
| 15-30 g | 204 | 132 / 158 / 154 / 152 | 134 / 155 / 152 / 146 | 87 / 117 / 103 | 74 / 101 / 94 | 5.0 / 4.5 | 28.3 / 30.9 | 8.2 / 11.7 |
| 30-60 g | 206 | 137 / 166 / 162 / 160 | 130 / 149 / 141 / 138 | 100 / 139 / 129 | 80 / 115 / 111 | 6.5 / 6.3 | 27.3 / 37.6 | 7.7 / 15.1 |
| >60 g | 81 | 133 / 168 / 162 / 171 | 132 / 151 / 132 / 128 | 111 / 156 / 155 | 88 / 143 / 136 | 9.3 / 10.4 | 23.1 / 43.2 | 5.8 / 22.2 |

For the same insulin the generated glucose peaks 15-20 mg/dL lower and sits 20-40 lower two to three hours on. The
labelled size per gram entered agrees in direction (`sizeratio.py`, field labels against generated meals started by
an entry): 30-60 g, 42.9 g of meal for 45.4 entered against 36.3 for 41.4; >60 g, 49.0 for 84.0 against 40.2 for
75.8. The generator also starts more meals from entries (3.52 a day against 2.78) with the same total grams in them
(112 against 114), so each entry's meal is smaller while its bolus is sized by the entry. LESSONS 279 had the counts
and ruled the timing out on a per-window correlation of 0.01; it never looked at what follows an entry.

**An association until someone moves it (check 11), so the probe moves it.** `PLANT_ENTRY_SIZE_GAIN="15:1.15"` scales
the pulse of a meal started by an entry of at least 15 g; entry and bolus untouched. Off by default. Gate, tree
ice-349c against ice-365a (one file apart, two windows): unset, trace and actions byte-identical; set, they differ
and entry-started meals grow 34.4 -> 38.3 and 34.1 -> 36.3 g. Two arms, x1.15 and x1.30, training 0, the 355 windows.

**Registered before either runs. Baseline: glucose 120-180 min after a 30-60 g entry 138-141 against the field's
160-162; t<54 within 3 h of a carb entry 0.96% of all time against 0.23; t<70 4.10, TIR 76.49, mean 141.6.**

- *Mechanism.* Glucose 120-180 min after a 30-60 g entry rises by at least 5 mg/dL at x1.15 and 10 at x1.30. Under 3
  at x1.30 means Loop's response absorbs the extra and size per entry is not the lever, whatever the table says.
- *Outcome.* t<54 within 3 h of an entry falls by at least 0.10 at x1.15 and 0.25 at x1.30 (a third of the 0.73
  excess). Mechanism passing and this moving under 0.10 at x1.30 means the depth is not the meal's size, and the
  hour-scale trough of 363 is next.
- *Guard.* Mean no higher than 148.7, TIR no lower than 73.6.

Not a candidate for adoption either way: the network drew its background knowing its own meal sizes, so a plant-only
scale counts some of the meal twice. If both pass, the training-side target is how many entries start a meal and how
big that meal is for the grams entered, registered separately.

### 366. The probe of 365: a bigger meal per entry raises glucose after the entry as predicted and leaves time below 54 where it was. The depth is not the meal's size

Both arms of 365 ran (training 0, seed 0, 342 windows / 269 people common to all arms, field clean mask;
`runs/2026-12-24-ice-descent/probe365.log`, `probe365_bg.log`), read against the bars written before them:

| | field | x1.00 | x1.15 | x1.30 | bar | |
|---|---|---|---|---|---|---|
| glucose 120 / 150 / 180 min after a 30-60 g entry | 162 / 162 / 160 | 141 / 137 / 138 | 148 / 143 / 143 | 154 / 149 / 150 | +5 at x1.15, +10 at x1.30 | **passes** (+6, +12) |
| t<54 within 3 h of a carb entry, % of all time | 0.23 | 0.96 | 0.93 | 0.87 | -0.10, -0.25 | **fails** (-0.03, -0.09) |
| 30-60 g entries followed within 5 h by <54 | 7.7% | 15.1% | 15.2% | 14.6% | | |
| >60 g entries followed within 5 h by <54 | 5.8% | 22.2% | 20.3% | 18.6% | | |
| t<70 / t<54, all time | 2.93 / 0.45 | 4.13 / 1.53 | 4.01 / 1.53 | 3.88 / 1.48 | | |
| TIR / mean | 74.4 / 145.9 | 76.2 / 141.9 | 75.1 / 144.1 | 74.0 / 146.2 | mean <= 148.7, TIR >= 73.6 | holds |

The switch did what it says (mechanism bar), and at x1.30 the mean lands on the field's. Time below 54 after
entries fell by 0.09 of a 0.73 excess. By the reading fixed in advance: **the average meal being small for its
insulin is real and is a level error (4 mg/dL of mean, 2 points of TIR), and it is not why the lows after entries
are deep.** Raising the average by 12 mg/dL two hours after an entry while the share of entries that end below 54
stays at twice the field's means the excess sits in the spread of what follows an entry, not in its center.

The 365 table was an association that looked like a lever; intervening on its axis moved the level and not the
target (check 11). What it would have cost to skip the probe: a training-side change to meal size per entry adopted
for the lows, which it would not have fixed.

Still one training, one seed; the level shift (2.2 TIR points, 4.3 mg/dL) is well beyond the range across trainings
at fixed recipe (1.3 TIR points, 2.3 mg/dL, job 810), the t<54 shift (0.05 of all time) is inside it (0.16).

### 367. What follows an entry of 30 g or more is not more variable in the generator; it is lower everywhere, by the same factor whatever the glucose at the entry or the meal's size per gram

Follow-up to 366, which left "the spread of what follows an entry" as the reading. Measured, it is not the spread
(`runs/2026-12-24-ice-descent/spread.py`, `spread2.py`; production recipe training 0, isolated entries, pooled over
entries, not person-weighted):

- **Same spread, lower center.** Change in glucose from a 30-60 g entry to +180 min: SD 69.6 field, 67.2 generator;
  median +21 against +4, 10th percentile -54 against -71. The whole distribution sits about 17 mg/dL lower.
- **The 5-hour minimum has a longer tail.** 30-60 g: 10th percentile 55 field, 46 generator; 5th 50 against 30.
  Over 60 g: 10th 55 against 29. The field's sensor reads no lower than 40, so its tail cannot go there, but 46
  against 55 at the 10th percentile is above that floor.
- **Uniform in the state at the entry.** Entries over 30 g followed within 5 h by a reading below 54, by glucose at
  the entry (<=90 / 90-120 / 120-160 / >160): field 15.7 / 8.7 / 5.9 / 6.6%, generator 32.8 / 18.6 / 15.2 / 10.9%.
  About double in each; the share of entries made in each state is the same within 3.5 points.
- **Meal size per gram entered predicts lows in the generator and not in the field.** By labelled size over grams
  entered (no meal / 0-0.4 / 0.4-0.7 / 0.7-1.0 / 1.0-1.5 / >1.5): field 8.3 / 12.8 / 9.2 / 7.6 / 6.5 / 7.6%,
  generator 22.5 / 26.1 / 21.1 / 15.7 / 11.8 / 7.5%. The generator has more entries under 0.7 (44% against 26%), but
  putting the field's mix of ratios on the generator's rates gives 17.1% against its own 18.8 and the field's 8.3: the
  mix is 1.7 of the 10.5 points, which is why the probe of 366 moved so little. Where no meal starts at the entry the
  generator is at 22.5% against 8.3 with the same ICE summed over 5 h (490 against 495 mg/dL).

That last line is the lead: with ICE equal in total and IOB within 0.5 U, generated glucose two hours on is 125
against 152. The difference is in when: generated ICE dips at 60 min (90 against 109 mg/dL/h) while insulin pull is
9-12 mg/dL/h higher from 60 to 120 min. Not yet a cause; next is the net of ICE and insulin pull after an entry at
matched IOB, with its bar written first.

Check for this kind of claim: before saying an excess is "in the spread", print the SD on both sides. It was one line.

### 368. Coverage per training is 50-59% for t<70, and on glucose level two trainings of one recipe disagree about a person as much as either disagrees with the field (table re-derived by review)

15 seeds each of trainings 0 and 1, production recipe, 340 windows / 267 people (`runs/2026-12-24-ice-descent/
score811.py`, jobs 810 + 811, tree ice-349c). 10-90 band by plotting positions (364). Share of windows, %:

| | training | field inside / below / above | held-out seed, same training | seeds of the other training | band width |
|---|---|---|---|---|---|
| t<70 | 0 | 59 / 33 / 8 | 82 | 63 | 3.35 |
| t<70 | 1 | 50 / 37 / 13 | 82 | 57 | 2.95 |
| t<54 | 0 / 1 | 56 / 42 / 2, 58 / 38 / 4 | 84 | 74, 69 | 1.72, 1.50 |
| TIR | 0 / 1 | 54 / 26 / 19, 47 / 29 / 24 | 81, 82 | 64, 60 | 10.5, 9.6 |
| mean | 0 / 1 | 56 / 11 / 32, 46 / 19 / 35 | 82 | 53, 46 | 16.0, 14.5 |

- The held-out-seed column is the known answer: 81-84 where 80 is expected, so the scorer could have returned
  otherwise and did not.
- The band of five trainings x three seeds on the same windows gave 63% for t<70 (job 810) and the older 310-window
  scorecard 69% (364). Both were generous for the reason review gave: pooling trainings widens the band.
- **The cross-training column.** For exchangeable runs it is the same statistic as the held-out-seed column and should
  read about 80. It reads 57-63 for t<70 and 46-53 for mean. A given person is a different person in each training,
  by about as much as the generated person differs from the real one. Consequences if it survives review: a result on
  one training carries a per-person level error the seeds do not show; the pooled band's width was mostly this; and
  the milestone's band needs a stated choice between one training and the pool, which is a bar-anchor question.

**Review re-derived the table** from the scored rows with its own band code (`runs/2026-12-25-review-ice-coverage/`;
the field rows re-scored from the step tables, the generator rows not, since the outputs are not on its machine), and
corrected the reading:

- *The cross-training column is real.* Shuffling the 30 runs between trainings inside each window returns 81-84.
- *It is per person, not a shift.* Difference of the two trainings' 15-seed window means, mean glucose: average -1.2
  mg/dL, SD across windows 13.9 where seed noise alone gives 2.9. For the 63 people with two windows it repeats
  (r +0.72 mean, +0.95 t<70).
- *"As much as the field" holds for glucose level only.* Other-training minus field coverage, per person, 95%
  interval: mean -3.2 [-9.1, +2.6] and +0.2 [-5.2, +5.6]; median -8.9 and -7.2 (the field is inside MORE often than
  the other training). But TIR +9.4 [+2.9, +15.8] and +12.5; t<54 +18.0 and +11.1; t<70 +4.6 [-1.1, +10.3] and +7.0
  [+1.3, +13.2]. On TIR and the low side the trainings disagree by well over seed noise and the field is farther still.
- *The same seed number shares its noise across trainings* (residual correlation +0.42 to +0.53, against 0.00 for
  seed k with seed k+1): the plant's random streams are seeded by seed alone. No column here is biased by it, but
  pooled runs across trainings are pairs, not independent draws, and a contrast between trainings is taken per seed.
- Two trainings cannot say how wide the between-training spread is in general.

`docs/ice/TARGETS.md` now carries the per-training figures.

### 369. The day-night gap in "detected low defense" (343, 345) is the same size at a crossing of 130, where no low defense is expected. Withdrawn as a finding about low defense

Asked by project after the same control removed replay's and review's night term (TIDEPOOL-364). Same detector,
same donors, same blocks as 343/345 (`defended_ice`: ICE reaches typical + 60 in the hour after a downward
crossing; night 00-05, day 08-20; pilot v32, 204 donors; `runs/2026-12-21-ice-lowdepth/clock_ctl.py`), moved to
crossings where nobody is defending a low. The crossing-of-70 row was reproduced first (0.863 / 0.560, as published).

| downward crossing of | field day | field night | day - night | generator (clock-flat kernel) day / night | day - night |
|---|---|---|---|---|---|
| 70 | 0.863 | 0.560 | +0.303 | 0.791 / 0.756 | +0.035 |
| 110 | 0.626 | 0.301 | +0.325 | | |
| 130 | 0.592 | 0.315 | +0.277 | 0.447 / 0.271 | +0.176 |
| 150 | 0.591 | 0.367 | +0.224 | | |

Field gap at 70 minus gap at 130: **+0.026 [-0.010, +0.062]** (donor bootstrap); minus the gap at 110, -0.022
[-0.055, +0.012]. The bar is met after 59% of daytime falls through 130. The detector reads daytime ICE, which is
mostly meals, at every level; the part specific to being near 70 is +0.271 by day and +0.245 by night.

**What went wrong in 343 and 345.** The floor was the generator, whose low kernel fires on every crossing of 70 at
any hour. That saturates its detected share at 70 (0.79 / 0.76) and hides the meal clock it shows at 130 (+0.176).
So "field minus generator" at 70 was the field's ordinary day-night difference in ICE set against a floor that
could not show one there. A null that lacks the mechanism under test is the right floor only if it still carries
everything else the detector responds to at that event; mine did not. Conditioning on fall rate (345) could not
catch it: the confound is the clock's own, not the covariate's.

**What is and is not left.** On the additive scale nothing: the increment from 130 to 70 is the same by day and by
night. On the odds scale the day increment is larger (odds x4.3 against x2.8), so the question is not closed in
the other direction either; a claim either way needs a response measure that is zero away from lows, which this
detector is not. The generator's kernel never carried a clock term, so nothing is removed from the plant.

One-line check: run the statistic at a level where the mechanism is absent, on the FIELD, before pricing it
against any null. It was three runs of an existing script with `--thr`.

### 370. Where two trainings of one recipe disagree about a person: registered before the numbers

368 left this: two trainings' 15-seed window means of glucose differ with an SD of 13.9 mg/dL across windows where
seeds give 2.9, and the difference repeats for the same person. Coverage of the field by one training's band cannot
reach 80% while that stands, whatever the bias. The diagnostic uses only stored runs (jobs 810 + 811, trainings 0
and 1, seeds 0-14, 340 windows; `runs/2026-12-25-ice-trainings/tdiff.py`), no new generation.

Per window and training, the 15-seed mean of: glucose (field clean mask); background ICE (`bgice`) and meal-pulse
ICE (`pulse`), mg/dL per hour; meals per day and mean meal size from the action log; grams entered per day; IOB.
Then training 1 minus training 0 per window, and beside each difference the SD that seed noise alone gives it (the
two trainings' seed SDs over root 15, in quadrature).

Written before any of it is read:

- **Which difference is real.** A quantity counts as differing between trainings when the SD of its difference
  across windows is at least twice its seed-noise SD.
- **What carries the glucose difference.** Regress the glucose difference on the background-ICE and meal-ICE
  differences, across windows (people resampled for the interval). (a) Background ICE alone explaining half or
  more of the variance points at the network's per-person level, and the remedy to test is a per-person background
  level set from the person's own record, the same for every training. (b) Meal ICE alone explaining half or more
  points at the per-training meal calibration files (`size_person`, `hour_person`, `size_hour`), and the remedy is
  to fit those to the same per-person target in each training. (c) Both together under 30%: the difference is in
  how the generated person responds, not in how much ICE they produce, and neither remedy is worth a run.
- **A check that the regression can return something.** Insulin delivered must rise with total ICE across windows
  within one training (glucose is stationary, so ISF x insulin is close to mean ICE); if that slope is not near 1
  the ICE columns are not what I think they are and nothing above is read.
- The controller answers more ICE with more insulin, so glucose moves less than ICE does. The explained share is
  therefore of the glucose difference that is left after the controller, which is the quantity coverage is scored on.

**Result (2026-12-25; `tdiff.py`, `tread.py`, `tpred.py`, `tnight.py` and their logs in the run directory; 340
windows, 267 people; nobody has re-derived it).**

| training 1 minus training 0, 15-seed window means | SD across windows | SD seed noise gives | ratio | same person's two windows, r (55 people) |
|---|---|---|---|---|
| mean glucose, mg/dL | 13.9 | 2.9 | 4.8 | +0.86 |
| time below 70, points | 2.96 | 0.54 | 5.5 | +0.93 |
| background ICE, mg/dL per h (level 35.6) | 8.3 | 1.6 | 5.2 | +0.92 |
| meal-pulse ICE, mg/dL per h (level 31.6) | 3.0 | 1.2 | 2.6 | +0.91 |
| meals per day / mean meal size, g | 0.50 / 2.1 | 0.20 / 0.75 | 2.5 / 2.8 | +0.88 / +0.94 |
| IOB, U | 0.33 | 0.08 | 4.1 | +0.92 |

- **Bar (a) is met.** The background-ICE difference alone explains 70% [61, 80] of the variance of the glucose
  difference (1.41 mg/dL per mg/dL/h); the meal-pulse difference alone 22% [13, 32] and adds 1 point beside the
  background. For time below 70 the background explains 32% [19, 43] and for TIR 40% [22, 54]. The two trainings
  give the same person a background level that differs by 23% of its size, and partly trade it against meals (r
  -0.47 between the two differences).
- **The check.** IOB ratio on total-ICE ratio between trainings: slope 0.75, r +0.99. I wrote "near 1" and had
  forgotten the plant's gain: insulin away from the typical rate acts at 1.25, so the expected slope is 0.8. The
  columns are what I took them for.
- **The remedy I registered for (a) is predicted not to help, so it gets no run.** Shifting each training's runs by
  1.41 x (field mean ICE minus that training's generated mean ICE) leaves the gap to the field's mean glucose no
  smaller: SD of generated minus field 13.7 -> 14.3 (training 0) and 17.1 -> 15.1 (training 1) with the target taken
  from the scored window itself, and 13.2 -> 16.8, 16.9 -> 17.8 with it taken from the prior 28 days; coverage of
  the field mean 56 -> 52 / 42 and 46 -> 48 / 38. With a target both sides measure alike and that holds little
  meal (mean ICE at local hours 01-06): 13.7 -> 14.0 and 17.1 -> 16.1 in the window, worse from the prior 28 days.
  A coefficient chosen after the fact (0.5) gets 13.7 -> 12.8 in sample and nothing out of it.
- **Why: the trainings differ from each other in how much ICE the person produces; the field differs from both in
  something else.** The generated-minus-field gap in mean ICE (SD about 10 mg/dL/h, night or day) correlates +0.35
  to +0.55 with the glucose gap, and night and day ICE gaps together explain 21% and 32% of it, against 70% between
  trainings. And the target itself moves: the field's mean ICE in a 13-day window differs from the same person's
  prior 28 days with an SD of 8.3 mg/dL/h, which at 1.41 is 12 mg/dL, the size of the error it would be correcting.
- **How much of the gap to the field is the training.** Covariance of the two trainings' glucose gaps to the field
  is 145 (r +0.62), so the part specific to a training has variance 39 for training 0 (SD 6) and 143 for training 1
  (SD 12). The average of the two trainings sits 13.9 from the field, no closer than training 0 alone. Removing
  every training-specific part would leave about 12, where the field's own window against its prior 28 days is
  10.4. So training disagreement is real and worth a third of training 1's miss, and it is not what stands between
  the generator and 80% coverage: the larger part is shared by both trainings and is not an ICE budget.

**What this changes.** "Trainings agree about a person" is a fair target and background level is the handle for it,
but not by calibrating to the person's field ICE. The shared part is next: the same person, same settings, similar
ICE and insulin totals, and a mean glucose 13 mg/dL off in either direction. In a closed loop the totals are tied
together (r +0.99), so the level is set by what the controller and the person do around the target, not by the
budget; the place to look is the per-person response, not the per-person level.

One-line check for this kind of remedy: before running a calibration, apply it as a linear shift to the stored runs
with a coefficient taken from somewhere that never saw the target, and print the gap before and after. Four cheap
tables here said no to a run of several hours.

**Review re-derived 370** from the per-seed table with its own code, unit person
(`runs/2026-12-25-review-ice-trainings/`; the generator outputs were not re-read, so how `tdiff.py` builds the
columns is unchecked, and the prior-28-day and night targets were not checked). Corrections to the reading above:

- *The 70% holds* (0.70 [0.62, 0.80], slope 1.41 [1.25, 1.56]). *The slope belongs to the between-training axis
  only:* glucose on background ICE is +0.74 / +0.62 across seeds within a window, +0.07 / +0.17 across windows
  within one training, +0.34 on total ICE across field windows. It is not what a unit of ICE does to glucose.
- *The "no" is not a dead method.* With training 1 standing in as the field for training 0, the same shift takes
  the gap from 13.9 to 9.1 and coverage from 57% to 82%. Against the real field, a linear shift at ANY coefficient
  gets at most 13.7 -> 12.3 (c = 0.64) and 17.1 -> 14.2 (c = 0.91), in sample. That is the statement to keep, not
  only the 1.41 row. What a real per-person offset would do is untestable from stored runs.
- *Shared against specific.* Review gets specific variances 43 [10, 74] and 149 [90, 230] (mine 39 and 143; the
  difference is unexplained) against a shared 145 [101, 200]. "Most of the miss is shared" is true of training 0
  and not of training 1, where the two are equal. My "a third of training 1's miss" was in SD; in variance it is half.
- **My last paragraph is withdrawn.** For the 55 people with two windows, the shared miss (the two-training average
  gap to the field) correlates +0.25 [-0.04, +0.54] between their windows, where the between-training difference
  correlates +0.86 and the field's own mean glucose +0.83. The shared miss is mostly the window, not the person, so
  "look at the per-person response" has no support here: a per-person anything can reach only the part that repeats.
  The same people's two field windows differ with an SD of 14.5 mg/dL.

Check I skipped: before calling a miss a trait of the person, correlate it between the person's two windows. The
column was in the table.

### 371. The miss that both trainings share is the window: between a person's two windows the generator moves glucose with their settings, and the field moves with their insulin need

After review showed the shared miss of 370 does not repeat for the person. Stored runs only
(`runs/2026-12-25-ice-trainings/`: `twin.log`, `thalf.py`, `tsett.log`); nobody has re-derived it. The 55 people
with two scored windows, a median of 37 days apart (15 to 89), later window minus earlier.

- **The size of the change is right and its direction is not.** Mean glucose, SD of the difference between the two
  windows: field 14.5 mg/dL; one generated run per window 14.3 and 14.5 (trainings 0, 1). But the generated
  difference is 11.2 and 11.9 of fixed, seed-independent shift plus seed noise (6.3 per run), the two trainings
  agree on the shift (r +0.86), and it correlates +0.33 and +0.34 with what the field did.
- **What the fixed shift is.** Regressed on the change in the person's settings between the windows (log basal, log
  ISF, log carb ratio, target): generated R2 0.70 and 0.55 (+10% basal moves glucose -3.4 and -2.7 mg/dL, +10% carb
  ratio +2.4 and +2.7); field R2 0.26 (-1.5 and -0.5). The field coefficients are not causal: people edit settings
  because their need moved.
- **What moved in the field.** IOB changed between the windows with an SD of 16% and mean ICE with it (r +0.98);
  more insulin went with HIGHER glucose (r +0.35). In the generator IOB changed by 9%, generated ICE followed
  about half of the field's ICE change (SD 6.7 against 12.7 mg/dL/h, r +0.67), and more insulin went with LOWER
  glucose (r -0.56). The generated person has nearly the same need in both windows and answers the new settings;
  the real person's need drifted and the settings followed it part of the way.
- **A hypothesis this removed, with its bar written in the script first:** that the band is too narrow because the
  production runs carry no slow state. Inside a window (251 windows with enough complete days) the generated
  difference between days 1-6 and days 8-13 has an SD 1.29 [1.02, 1.54] and 1.07 [0.95, 1.20] times the field's,
  and the SD of daily means is 16.0 against 14.5. Bar was below 0.85 for "missing"; it is not missing at the scale
  of a week. The day-scale excess of 247 is still there.

**Reading, with its limits.** 55 pairs, all of them people who edited settings twice, so their drift in need is
likely larger than a random person's. For coverage it says: within a window the seeds are wide enough; across a
month the real person's need moves by an amount the generator's person does not, and the seeds do not stand in for
it. Residual field change after its settings fit is 12.5 mg/dL between windows (8.8 per window) against 6.3 of
seed SD. The same thing is the change bar's problem seen from the other side: a settings edit in the field arrives
together with the change in need that prompted it (197, 144).

**Not done, and what would test it:** a need level per window, drawn (to widen the band honestly) or enrolled (to
aim it), is the model change this points at. 370 already says a linear shift toward the window's own field ICE
buys at most 13.7 -> 12.3 in sample, and 144 that enrolling the level on the pre window fixed level and added
lows; so the cheap versions have been priced and are small. No run until there is a version with a predicted gain
worth one.

**Review on 371** (`runs/2026-12-25-review-ice-trainings/own371.txt`, own code on the per-seed table, 55 people).
Re-derived: the SDs (field 14.5; one run each 14.0 / 14.3; 15-seed means 11.2 / 11.9) and r +0.86 between the two
trainings' changes. **The solid result is the opposite sign on insulin:** IOB change against glucose change, in
units, field +0.36 [-0.00, +0.59], generator -0.61 [-0.79, -0.29] and -0.67 [-0.84, -0.36]. **The correlation with
the field's change is weak:** +0.33 [-0.05, +0.64] and +0.34 [+0.05, +0.64]; read it as "about a third, possibly
none", not to two digits. Not re-derived: the settings regression and the halves test. For the regression (four
terms, 55 rows) the share that survives leaving each person out is 0.65 and 0.47 for the generator and 0.10 for the
field (`tsett_loo.log`), against the 0.70, 0.55 and 0.26 printed above. Every pair has a settings edit between its
windows by construction, so this measures the generator's settings-driven change where settings changes are largest.
