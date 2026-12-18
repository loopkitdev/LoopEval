# Lessons — additive role

The standing lessons: traps, method rules, Pete's rules and the dead ends not to retry. Each keeps its original
number. The full record of lessons 1–547 (the route, superseded fits, every number) is
`archive/LESSONS-001-547.md`; a citation "L N" or "LESSONS N" in code or docs resolves there. The measurements
behind each component's parameters are in `evidence/17-measured.md`, the literature in `evidence/00–16`.
New lessons continue from 548, newest last. Keep this file to what still changes how someone works; move
evidence to the evidence files.

1. **Keep unexplained terms to a minimum.** A source of variability becomes a NAMED component only once its size
   comes from its own controlled-condition evidence; free-living variability (closed-loop TDD CV 17%, overnight 31%;
   Ruan 2016) is a target the named factors must jointly reproduce, never an input. When a statistic misses, re-check a
   named component or find the missing one. Intrinsic terms that pass: day-level SI CV ~8% (repeat clamps), per-dose
   absorption jitter ~15% (Heise 2017). What the named parts cannot explain goes into one separate, labelled term —
   the data-driven residual, fitted per donor — and the work is to SHRINK that term by finding measured causes, not to
   tune the named parts until it disappears. (Pete 2026-10-15; residual layer 2026-10-27; **the rule is not exclusive
   and it is a minimisation, not a prohibition — Pete 2026-11-03**.)

4. **The measured fasting insulin rate is not the true basal.** Fasting periods carry unannounced eating and meal tails;
   taking that rate as truth left TDD − 24·basal ≈ 0 and diets of ~30 g/day. True basal comes from the TDD balance; the
   fasting rate is a validation quantity only.

10. **Ablate before tuning.** One ablation (runs/a_*) showed the S2013 hypo-risk term was nearly all of the excess lows
    (t<54 8.5% → 0.27%); λ stays 0. Switch a suspect component off on the same people before fitting anything to a miss.

17. **Read a borrowed ratio in the units it was measured in.** ice's "pulse g-eq per entered gram 1.30" uses
    g-eq = ISF_tdd/(500/TDD), not settings ISF/CR; applying it to settings overstated carb sensitivity ~1.36×. Check the
    definition behind every borrowed number, and measure the integrating behavior (glucose after a bolused meal) directly.

18. **Self-check every new physiology or behavior path: a body dosed to its own truth must sit near its rest level.**
    Truth settings, `--enable perfect_person`, every disturbance `--disable`d, internal drive, ~10 days. Test against a
    control body identical except the input, never an assumed rest level (L 6). The self-check must really switch off
    defense, grazing and fat resistance (L 40) and must use the same ISF/CSF definitions as the calibration (L 71–72). The `selfcheck.py` driver was removed
    2026-10-30 (unused since); recover it from git (b77f280a^) when a new path needs it.
    Every carbohydrate path (meals, rescues, snacks, exercise carbs) shares the person's calibrated per-gram sensitivity
    (fast glucose at f × 1.25).

19. **Reconcile the insulin that crosses every interface before reading any cohort statistic, and again after every
    engine change.** Controller → plant → pump → depot → plasma. A plant that dropped late doses delivered half of
    Loop's insulin for cohorts c1–c11; engine 8e86860 forwarded 0 of 44.8 U of person boluses (L 25). The plant's
    received-dose log and delivered/received per person (expect 0.94–1.04) catch this; a two-binary A/B on one person
    isolates it.

22. **Measure simulated and real with the same event definition, through the same pipeline.** Donor meals are timed by
    the ice labeler's pulse onset (~30 min after eating); compare simulated meals through the labeler too
    (`ice_check.py` → `meal_response.simulated_labeled`). Calibrate any labeler-measured ratio through the labeler, not
    on pre-erosion model quantities (L 27).

26. **Size a behavior's rate by the donor's exposure, not a guessed opportunity count.** A per-minute hazard while the
    qualifying condition holds, sized so the donor's measured rate is realized over the twin's own exposure; then check
    the realized rate (conditions such as "not falling, no bolus in N min" cut exposure, L 42).

30. **Look at the worst person-days, not the averages.** Two multi-day excursions were half the between-day spread and
    made a fake shared "dip". Tidepool fingerstick records are 98.7% mirrored CGM values (346 real sticks, 70 donors):
    they cannot calibrate sensor bias.

31. **Fit the sensor to sensor-only targets (FDA iCGM tables by range, two-sensor PARD), never to CGM shape.**
    Donors' 5-min roughness includes real glucose movement; a sensor fitted to it absorbs whatever the physiology lacks.
    Accuracy error without precision error needs an error common to co-located sensors (Biagi 2017). Noise must shrink
    at low glucose or a realistic noise level manufactures lows (L 29).

35. **A per-person trait read off a noisy labeler is mostly the labeler.** Run simulated people with a known trait
    through the same labeler first: it added ~0.46 log-sd of carb-count bias, all of the donors' 0.45. Person bias is
    small (Brazeau 2013 ±0.10).

36. **Count behavior from the raw record on both sides.** The labeled-pulse entry count (2.07/day) undercounted the raw
    record (2.97 entries/day, 4.59 manual boluses/day, 12.0 U/day by hand); built and validated on the undercount, the
    error was invisible.

38. **A compensation outlives its cause: re-test it when the cause is fixed.** Visentin's circadian swing had been
    halved to offset fixed-rate emptying spikes; once emptying was fixed the full swing fit (24-h amplitude 0.14 vs
    0.13).

42. **The FDA tables pin the sensor error's size, not its timescale; the CGM's own structure must pin that.**
    Stationary colored noise erased the donors' volatility clustering, Hurst and rate dispersion, which true glucose
    already carried; the noise level wanders (Facchinetti 2011).

51. **Donor exports are UTC with no zone.** Clock-hour statistics need the ice steps' local hour (`quiet.local_offset`,
    `to_local`). In UTC, day/night insulin read 1.38 (local 2.06) and an "overnight variance gap" that did not exist
    sent work toward growth-hormone pulses.

58. **Donors' night labeled "pulses" are mostly not eating.** Raw carb records show eating on 7% of nights; the labeler
    makes night pulses from post-low rebounds, sensor and drift. Snacks and grazing go in waking hours only.

63. **Cohort noise is large: a change must beat the seed-to-seed scatter.** One model on two seed sets moved mean ±3,
    between-day fraction ±0.025, Hurst ±0.015, zero-delivery ±2, night CV ±3, day/night ±0.13. KS pass/fail flips near
    p 0.05 are noise, and KS counts compare only at equal n (56 people pass more statistics than 112, L 57). Targets are
    failures that hold on both draws.

65. **Twin comparison separates model gaps from template sampling.** Compare each twin with its own donor: a cohort gap
    that vanishes twin-wise (e.g. zero-delivery time, entries per day) is which templates were drawn, not a missing
    component.

68. **Glucose effectiveness (SG) may be calibrated within its evidence range against slow structure (Pete
    2026-10-16, L 75).** It is a named parameter the evidence leaves unpinned, so choosing it inside the range is not a
    mystery term. It trades level and lows against long-range structure, so read every statistic it moves, not one:
    ×0.7 raises Hurst but worsens mean and TIR; ×1.4–2 shortens excursions, lowers Hurst and doubles t<54 (L 75, 98).
    The range in the code is UVA/Padova's 0.0013–0.0047 /min; ReplayBG's identified median 0.022 (L 75 used it as the
    top) comes from closed-loop identification, which loads unmodelled dynamics into damping (L 3).

83. **Candidate arms run paired on the same simulated people.** Same people, seeds and life events under the deployed
    controller and each candidate's flags (`cohort.py --flags-json`); σ-gated flags use each person's own σ5 median from
    the baseline run; `patient_sim/candidates.py` gives paired deltas with bootstrap CIs on CGM and true glucose and the
    lift over the insulin-needs dial (×0.95 / ×1.05). Stress scenarios inject one ground-truth event on day 4 into every
    arm (`--enable scenario_<name>`, `scenario_level`; L 85). A deep sensor false low costs pull-back candidates TIR
    (they believe it), a sensor-robustness cost replay cannot isolate (L 86).

88. **Donor quiet windows have labeler blind spots.** Half the pilot donors have a label-free stretch over 24 h (max 57
    days), holding sharp unlabeled rises. Restrict "quiet" to labeler coverage (inter-label gap ≤ 18 h).

91. **The gut alone cannot give the donors' meal shape.** Faster emptying (tracer pace, `ge_mult` ×1.4–1.6) restores the
    sharp first-hour rises but overshoots CV (39 vs 35) and the later falls; hyperglycaemic slowing of emptying at its
    published size, re-fitted through the labeler, caps highs and drops skew (L 33, 89–91). Bolus timing is ruled out
    (L 89). Any further gut change must be re-read through the labeler before scoring.

94. **Donor records hold long stretches of unknown insulin.** 5.5% of donor 3-h windows have < 2% of TDD recorded (60%
    no dose record, 40% zero temps; 58% overlap a listed disruption; 164 of 168 donors). Glucose still falls there, so it
    is unknown, not absent, insulin. Diluted by these nights, per-unit insulin at night-time highs looked 40% weaker in
    donors; with insulin recorded it matches the sim (about −8.7 mg/dL per 1% of TDD).

95. **Donor delivery statistics mask no-record stretches.** `validate.delivered_5min(..., mask_gaps=True)`: any stretch
    ≥ 30 min not covered by a basal record (zero-volume temps count as covered) is NaN; a block with no known insulin
    keeps only glucose statistics. `real_pilot.csv` is masked; `real_pilot_unmasked.csv` keeps the old version.

99. **Automatic boluses reach the plant inside that step's 5-min basal segment (engine design, not a bug).** LoopEval
    books the auto-bolus inside the temp-basal segment to keep Loop's net-basal IOB right; trace basal + trace auto =
    what the plant receives (L 11). Plant-side "bolus" counts exclude automatic boluses, and they take the basal depot's
    PK without the per-dose jitter. Shape statistics (step skew, ACF zero-crossing, day/night) do not follow the
    individual donor (rank ρ ~0.1): the sim reproduces the population spread of shape, not each person's own.

103. **`--set announce_mult=x` gives the same people announcing less, paired.** Each entry (meals and snacks) is kept
   with probability x on its own stream (seed + 1213), drawn after all other draws. A dropped meal is eaten unentered
   and unbolused, its pre-meal override goes with it, settings are unchanged. Use it for reduced-announcement candidates.

106. **The labeler cannot see within-person bolus timing; only the per-person median lead survives.** Labeled onset
   error SD 26 min makes the labeled within-person lead spread (27 min) almost all noise; ~200 meals average the median
   to ~2 min. So the bolus lead is the donor's median minus the labeler's 2-min bias (`lead_own`, default), and
   `lead_sd` 23 is set by matching the labeled lead IQR (50 vs donors 51), not measured directly.

107. **Count wear as distinct 5-min slots, and convert time with `as_unit("ns").asi8`.** 21% of G7 donors upload
   duplicate readings seconds apart, so counting readings over-states wear. `view("int64") / 1e9` assumes nanoseconds
   and gave ~10× circadian amplitudes under a microsecond pandas build.

114. **The body's insulin timing comes from clamp evidence, never from Loop's curve (Pete 2026-10-17).** p2 0.025 is
   the lispro clamp fit (15 U Humalog: 6.3% of the effect in the first hour, PMC7716902). Field correction boluses
   cannot pin p2: on steady-CGM lone corrections the signatures for p2 0.02–0.05 differ by ≤ 7 mg/dL/h per U, inside
   donor noise (`corr_ice.py`, L 113). Match counts that move 26–30 non-monotonically across a knob are noise.

117. **About four-fifths of the sim's sharp CGM rises (> 20 mg/dL / 5 min) are sensor noise.** Simulated true glucose
   rarely climbs faster than 4 mg/dL/min. Donors' extra sharp rises (+9.3 per 1,000 daytime steps, with falls
   matching) are real glucose: mostly from normal levels, sustained (81% keep climbing), mostly never labeled.

123. **`night_cv` is the night-to-night CV of overnight delivered insulin, not of glucose.** Simulated clean nights
   match the donors' glucose structure (`night_parts.py`). Measure dinner timing from entries ≥ 30 g
   (`dinner_entry.py`), not from labels: the largest labeled pulse per window mixes snacks and labeler noise.

125. **Donors' night insulin varies because their Loop trims a scheduled night basal set above need; the body's
   basal share centre is 0.42 (Pete 2026-10-17).** Loop's night gain matches (L 124). Giving each body its donor's
   night delivery (`basal_own`) made the sim's night delivery rise further. CGM t<54 is a joint test of body and
   sensor: at the time ~80% of the sim's CGM time < 54 was sensor error.

128. **Twins do not inherit their donor's variability; donor CV follows behaviour.** Twin Spearman (c135): TDD 0.90,
   mean 0.23, TIR 0.17, CV −0.06; donor CV correlates with announced share (−0.38) and rescues/day (+0.46), sim CV with
   neither. Split cohort gaps by dosing strategy: the CV gap sat with temp-basal twins, the day/night gap with
   automatic-bolus twins.

129. **Compare forecast drift like for like: donors' RC from a plain replay of their own record vs the sim trace's
   candidateRC.** It is a body statistic, not a fit to Loop (`rc_meal_donors.py`, `rc_hours.py`, `rc_since.py`).
   Donors run 3–4 mg/dL below Loop's forecast in the first 2 h after entries: real meals deliver less early than Loop
   expects.

130. **Anchor meal comparisons on carb entries, not labeled pulses** (`entry_traj.py`). Conditioning on labeled pulses
   selects meals that rose. It hid that simulated meals were over-covered while donors hold ~+5 mg/dL per 10 g for
   3–4 h. Not explained by carb counting (Brazeau regression), follow-on eating, detection, or appearance (L 101).

133. **No single ISF scalar fits both meal plateaus and levels, and dose size or bioavailability is not the cause.**
   Peak calibration got levels and over-covered meals; total-drop the reverse (L 132, 140). Heise 2017: action linear
   to 0.2 U/kg; Wilinska 2005: boluses relatively more bioavailable. A separate glucagon term would double-count the
   Romeres-calibrated EGP arm. The meal plateau and the ACF zero-crossing have separate causes.

136. **BDDP device_data holds donor evidence for life factors: `physicalActivity` (HealthKit workouts, no steps or
   heart rate) and `reportedState` (Dexcom G7 app logs of illness, stress, cycle, alcohol, symptoms).** Logs are
   voluntary and episodic, so read their effects as lower bounds. Logged workouts are not meal-coupled (L 135).

143. **The intake budget pays for all eating, grazing and hypo treatment included; total-drop ISF + `budget_all` is
   the base (Pete 2026-10-18; ac6b40e).** Donors' TDD paid for everything they ate; the old budget left the sim eating
   40–50 g/day beyond its insulin, hidden by the peak calibration's ~2.16× action (L 140). With no hidden excess, missing
   lows must come from named low-side components. `--disable isf_total,budget_all` restores the old base.

145. **A quarter of real lows start within 2 h of a carb entry** (`low_ctx.py`): donors 0.270 / 0.166 / 0.623 onsets
   per day at < 2 h / 2–4 h / 4 h + after an entry. Check per-person and per-tercile, not the cohort median: on the new
   base the meal response split by entries/day tercile in the sim but not in donors (L 144).

149. **The first-hour meal spread is within each person, and no per-meal random term sets it.** Count error, speed,
   lead, fast share, drink and emptying all leave the within-person 60-min IQR at 11.8–14.7 (donors 19.1). Insulin
   around meals already matches (L 148). Donors enter later relative to eating (22% vs 11% of entries arrive with CGM
   up > 15 mg/dL in 15 min). Do not widen a meal knob to chase it.

151. **Fat resistance is relative to the person's usual fat (`fat_rel`, default).** A12's SI dip booked on top of
   ISF / CR / TDD that were already tuned on the person's ordinary meals (mean SI × 0.92) made a day-long upward drift.
   `fat_rel` divides the term by its own mean over the planned days, so only fattier-than-usual meals dip SI (as caffeine
   treats habitual intake). (Pete 2026-10-18: `fat_rel` default.)

152. **The patient model is independent of the controller; validation runs use the donor's deployed controller.**
   Never tune the patient to close a gap that is a controller difference (e.g. integral RC donors). Validation cohorts
   run with `--enable rc_own`; the code default stays stock for candidate testing. (Pete 2026-10-18: "I want to avoid
   coupling the patient too strongly to Loop"; "keep the patient's side as accurate as possible, regardless of dosing
   method.")

157. **Insulin action matches the donors'; real rises end sooner.** Lone corrections 0.5–3 U from a flat CGM trend
   drop as fast in the sim as in donors (ΔCGM per U at 60 / 90 min −20.7 / −40.9 vs −26.1 / −35.7). The whole
   correction-timing gap is corrections given into a rise: real rises turn within ~30 min, the sim's kept climbing ~90.
   So dose-dependent absorption (`dose_beta`), a shorter action delay (p2 0.04) and a slow meal tail (L 155–156) were
   aimed at the wrong term; split correction profiles by trend at the bolus (`corr_drop.py`) before blaming insulin
   timing.

158. **Unlogged grazes absorb as liquid sugar outside the energy ceiling (`graze_fast`, default).** Evidenced form for
   the 5–15 g drinks-and-sweets share of unlogged intake (Calbet 1997, Hunt 1985); it shortens rising-trend corrections
   part of the way. A sugar-heavier snack share (`snack_fast` 0.5) did not pay. (Pete 2026-10-18: `graze_fast` default.)

160. **Real quiet daytime glucose wanders on a ~40-min scale; it is the body, not the sensor, and only while awake.**
   Quiet-period step-ACF zero-crossing: donors 40 min for G6 (37.5) and G7 (40) alike; sim CGM 20 (sensor noise; true
   glucose 130). By hour: donors night 15 / day 40, so the wander is waking-life only. Fast brief inputs do not make it:
   fragmented movement (`act_frag`), finer grazing (`graze_split` 3) and sugar-heavier snacks all leave it at 20–25
   (L 159, 161–162). Scripts `acfctx2.py`, `acfctx5.py`.

163. **Upright absorption (`posture`) and fragmented waking movement (`act_frag`) are defaults.** Clamps behind the
   sim's PK are supine; sitting cuts insulin absorption 19–44% (Hildebrandt 1985). Together they brought lows to the
   donors' at the time. Posture now runs at half its measured contrast (L 169). (Pete 2026-10-18: `posture` and
   `act_frag` default.)

167. **The sim's lows are misplaced toward the night, not too many; the cause is the overnight glucose balance.** Donors
   22% of low episodes at 00–06 h (0.16 per person-night) vs the sim ~half. Ruled out: timing of the day's insulin,
   basal share, the basal-need profile (`prof_w` 1.0), targets, circadian profile, sensor artefacts, missing night data
   (donor G7 coverage 0.971 night vs 0.948 day), night treatment behaviour, insulin delivery (night delivered ÷ scheduled
   donors 1.32, sim 1.24). On quiet nights (`quiet_nights.py`) the sim's body falls further on less insulin. Every
   night-holding lever found removes daytime lows too (L 193).

169. **Posture runs at half the measured contrast (`posture_mult` 0.5, default).** The full supine step at bedtime made
   glucose fall from bedtime (00–03 h donors +1, sim −16 vs mean) and carried the extra night lows; Hildebrandt
   compared sitting with flat supine, real evenings and sleep are not. `--set posture_mult=1.0` restores the full step.
   Self-approved (additive standing permission).

177. **The donors' extra first-hour meal variability is not the meal's own glucose.** Within-person IQR of the 0→60 min
   change is size-independent (donors ~63–69 mg/dL, sim ~50). Every meal-side lever (speed `meal_k`, `ceiling_speed`,
   `gi_cv`, fast share, drinks, count spread) adds first-hour spread only by moving the meal earlier, which empties the
   2–4 h plateau the donors keep. The sensor adds nothing in the sim (CGM 51.8 vs true 54.6) and G7 rate-dependent error
   is only ~1.15× overall (Garg 2022). Meal timing matches (time-to-peak median 101 vs 99 min, within-person SD 51 vs
   47; L 178); the gap is amplitude.

184. **Night unentered rises: donors 0.66 per night, and the sim's body makes ~0.08; the gut matches tracer data.**
   Same detector both sides (CGM +30 within 60 min from ≥ 80, no entry −60..+30 min): day rates match within 0.07/day;
   83% of the sim's night rises are sensor recoveries. Delivery disruptions explain ~0.02/night (L 190), smooth
   `sleep_util` none (L 189). Trap: donor series from `quiet._donor_series` are already local time; do not offset again.
   Scripts in `runs/2026-10-18-additive-workouts/`.

187. **Most donor "second boluses" belong to a neighbouring entry; genuine split meals are second helpings (9.5%).**
   Donors take Loop's full recommendation on a meal bolus (requested ÷ recommended p10–p90 1.00, L 186). Of two-bolus
   meals, the first came before the entry in 46% and another entry sat in the prior 90 min in 44%. LESSONS 47's
   `p_split` counts both. Giving meals the full recommendation (`split_full` v1–v3) does not add early lows; only
   insulin beyond the recommendation did.

188. **Per meal, the sim's post-bolus drop matches the donors'; the early-low shortfall is spread over several small
   parts.** 0–2 h nadir minus entry p10 / p50 / p90 −84 / −11 / +3 vs −85 / −12 / +2; between-person SD 16.7 vs 18.5.
   Shortfall parts: fewer lows per meal from ordinary starts, a higher start, fewer separate entries (donors ~0.5/day
   merged by `entries_raw`), no stacked multi-entry meals. Downward edits after entry are rare (0.4% of entries ≥ 15 g,
   L 185): real meals grow after entry rather than shrink.

193. **Every mechanism that holds the night up also removes daytime lows.** Posture off, `sleep_util`, `ge_circ`, faster
   p2E, `egp_sat` all act on falls everywhere; donors have more daytime lows AND fewer night lows. Adopting a night fix
   waits for a time-specific daytime-lows component.

195. **Compare the meal EGP nadir like for like.** Romeres 2025's 44 ± 17% is the mean of each subject's own nadir (time
   160 ± 110 min), not the minimum of a median curve; tracer EGP includes glucose-mediated hepatic suppression, which the
   sim carries inside SG (hepatic part ~0.7). Use `egp_romeres2.py` per person.

196. **Refit a drifted component to its own evidence, then refit what drifts after it.** (Pete 2026-10-18.) Doing so
   (EGP share U(0.7, 0.9), `egp_sat`) showed the old base's low count leaned on a liver too weak and too slow; matched
   count fell (40 → 28) and that is accepted.

198. **The missing meal variability is inside the meal, not the starting state.** Within-person SD of the bolused-meal
   0–2 h drop: donors 36.7, sim 26.7. Starting state (CGM at entry, trend, insulin) has the donors' spread and the same
   effect (joint R² 0.34 vs 0.41); the SD left after it is 31.5 vs ~20.5. In the sim the true SI and the eaten/entered
   ratio do not carry it within 2 h. Per-site absorption spread (`site_cv` 0.27) adds only a little (L 199).
   Scripts `meal_var.py`, `meal_var_don.py`.

204. **Insulin acts in the twins' bodies as in the donors', read by one quiet-hour regression.** Raw yardstick slope
   (hourly CGM change on Loop-absorbed insulin, quiet = no entry or user bolus in the prior 4 h; `sim_yardstick.py`,
   `don_yardstick.py`) ÷ isf_true: donors 0.56, twins 0.53. The total-drop ISF calibration is like for like with how the
   donors' ISF is measured; look for level gaps in intake vs bolus, not in the body's insulin response.

207. **B2 dawn is inert in templated cohorts.** It applies only to people without a donor basal profile (the donor shape
   carries dawn); `--disable dawn` reproduces a templated run exactly. Do not tune B2 to move a templated cohort's morning.

208. **Within-meal variability comes from named sources only (Pete 2026-10-18).** Per-meal emptying speed stays at its
   Elleri-sized lnN SD 0.4 (gi_cv 0.8 is needed to reach the donors' spread, twice the evidence); no lumped meal-state term.
   Hengist 2025's duplicate-meal ICC 0.17–0.28 is a target for the named factors together, not an input. A wider
   meal-speed spread only adds slow meals the bolus outruns, so it lowers the 3-h ending; it cannot widen both tails.
   Glucose effectiveness may be calibrated inside its evidence range 0.0013–0.0047 /min (Pete 2026-10-16).

213. **Sensors are fitted to their FDA tables on the current bodies, and the fit drifts when the bodies change.** Faster
   bodies turned the old G6 / Libre 3 / G7 fits into false lows (CGM < 54 MARD 26–31 vs FDA ~14). Refit each family with
   `sensor_fit.py` after body changes. When the FDA refit costs the donors' sensor texture (G6 step kurtosis 3.60 → 1.63),
   the FDA fit wins (LESSONS 31's rule); `trans_prop` does not separate the two, since both come from the noise-level wander.

215. **Recorded HealthKit workouts are too rare and too well managed to carry missing post-meal lows.** BDDP
   `physicalActivity` rows (duration, HKAverageMETs; `time` is `{"$date":{"$numberLong": ms}}`): median 0.03 workouts /
   donor-day; 2.5% of bolused meals overlap one, and those end < 70 no more often (9.2 vs 8.6%). Everyday movement is not
   in the record.

217. **Meal carbohydrate arrival is measured from real data with the ice labeler on both sides (Pete 2026-10-18).**
   Arrival per entered gram, time to peak, duration and their meal-to-meal spread match the donors' (`arrival.py`).
   Cohort statistics can match while individuals do not: the twin's 3-h meal change had r −0.01 with its own donor's.

219. **Per-person twin calibration through the body's ISF is the wrong lever for low-prone donors.** `--enable twin`
   (Pete 2026-10-18; off) fitted `twin_isf_mult` to each donor's time < 70; 24 of 78 hit the 2.5 cap, all low-prone, and a
   body 2.5× more sensitive than its own yardstick contradicts the measurement (donors' yardstick / settings ISF is
   unrelated to time < 70, Spearman −0.15). Keep any twin ISF multiplier inside the yardstick's uncertainty (~±25%).

223. **`bolus_decisions.parquet` holds requested, not delivered, boluses.** Rows are Loop's bolus-screen dosingDecision
   records (reason normalBolus): the person's requestedBolus and the recommendedBolus shown; cancellations count at the
   requested amount; "lone" = no carb entry within 30 min. Verified 192 / 192 rows against raw records for one donor.

225. **Correction frequency is capped by opportunity, not by the hazard.** The gates (above threshold, not falling, no
   bolus within corr_wait) bound the rate: raising `corr_p_mult` 1.32 → 2.5 left lone rate at 0.61–0.68 of the donors'.
   Raising the threshold removes opportunities. Every user-dosing behaviour (size, over-recommendation, frequency,
   stacking, top-ups) at donor size failed to make the donors' untreated daytime lows (LESSONS 223–226).

228. **Per-meal carb-count error is shaped from data: count_sd median 0.30 (Pete 2026-10-18).** Brazeau 2013's clinic
   error (log SD 0.20) cannot see meals left unfinished or added to at home; 1.5× puts the labeled arrival ÷ entry
   distribution on the donors'.

237. **`truth.pkl` `bolus_requests`: + = a ratio of Loop's recommendation, − = absolute units.** Count user boluses with
   `f > 0 or f <= −0.05`; `f > 0` drops every hand-dialled bolus (corrections, top-ups, free and stacked boluses).

240. **`meals_labeled.csv` onsets are datetimes from world.EPOCH (2026-01-05).** Convert as `(onset − EPOCH)` minutes;
   anchoring on the first onset's midnight put labeled onsets a day off in seven scripts. Like for like: donors show only
   carb entries and labeled pulses, never the sim's true eating events.

245. **Compare post-exercise glucose with a measure that does not condition on carb entries.** The sim's "entry-free"
   windows still hold ~49 g of unentered eating per session, which donors' entry-free windows cannot show. Use all
   workouts or labeled pulses around workouts. Deferring eating out of sessions (`ex_no_eat`) stays off.

254. **Daytime basal need cannot be read from delivered insulin the way night need can.** Drift-corrected need in
   entry-free daytime windows (1.25–1.42× schedule) still covers unentered eating, so it is an upper bound. Nights are the
   clean reference; the 24-h basal level stays set by the TDD balance.

256. **A per-person level cause must precede the glucose.** Donor features Loop or the person produce in answer to
   running high (night delivered / scheduled, CGM at corrections) correlate with a donor's mean but cannot carry it into
   a twin. The donors' measured ISF mismatch does not rank them by level (Spearman −0.13), so twins must not either.

257. **Ruled out for the missing fast falls:** glucose effectiveness, meal speed, early insulin action, carb sensitivity,
   formulation, counter-regulation, sensor share, per-dose absorption variability (dose_cv 0.3–0.35, Schiavon 2020, does
   nothing; stays 0.15), and too-small proactive snacks (LESSONS 236–239, 248, 257). The donors' fast falls are mostly real
   glucose; the sim's median fall rate matches, the > 3 mg/dL/min tail is a third of the donors'.

259. **The body takes the donor's data-fitted value over the entered setting: ISF_W 1.0 (Pete 2026-10-19: "Would take
   fitting to data over a users entered settings").** The data fit is the ICE yardstick × the body-model fit
   (`fit_body --regression`, Pete 2026-10-19: fit through the body's own model), not the 1800 rule on TDD that the
   templates' isf_true once held. A free 3-h replay grid on sensitivity degenerates (k at the floor): use the regression.

267. **Sensor white noise must not stand in for missing body motion.** The sim's large CGM steps had true BG moving ~6
   mg/dL; lowering the noise alone moves the CGM's motion under the donors'. Fix the body's fast motion first, then refit
   the noise to sensor evidence.

274. **Night lows end when people wake, not by faster counter-regulation.** A faster CR time constant makes night lows
   shallower but no shorter; the alarm-wake chance sets night low duration and rescue timing (p_wake_alarm N(0.72, 0.2),
   fitted to the mostly adult donors; Buckingham 2005's 29 / 53% were children and adolescents).

276. **The slow reversal (step-ACF zero crossing 50–55 vs 40 min) is in the body under Loop, not the sensor, and not insulin
   speed.** It is the same on true BG; the body's insulin action sits on the clamp literature (peak GIR ~100 min lispro, 79
   Fiasp). Turning-point counts cannot settle it, since donors' true glucose is unobserved; "more frequent small
   disturbances" is a hypothesis, not a finding.

285. **The labeler cannot size unbolused intake.** It reads an unbolused meal at ~0.43 of its grams and a bolused one at
   ~1.3, so labeled g-eq cannot recover donors' true unentered grams. The duration of unannounced rises is the like-for-like
   target. The insulin balance allows at most ~15 g/day of extra unentered intake in twins.

286. **At matched height, twins' rises peak later and fall slower than the donors', bolused or not.** Fall in the hour
   after the CGM max (40–80 mg/dL band): donors −37 / −34, twins −26 / −27. The evidenced between-person emptying spread
   (A10 `ge_var`, Samsom 2003) carries part of it but also makes lows; it stays on. Whether Samsom's delayed share fits an
   AID population is a literature question to settle before any change.

287. **Check the Elleri 2013 appearance figures before resizing the energy-limited emptying.** evidence/09 records
   56 / 100 / 153 min (25 / 50 / 75% appearance, 121 g meal), `ra_traj.py` quotes 72 / 130 / 197; the paper is paywalled.
   Appearance against meal size has no tracer measurement in T1D.

289. **Twin meal entry is drawn independently of meal size, so twins' night insulin does not follow their entered evening
   carbs** (donors +0.135 / +0.118 U per 10 g entered; twins ~0). `entry_size_b` moves it the right way but has no evidence
   of its own and removes lows; off. The donor's entry clock for snacks (`entry_clock`, `snack_entry_hours`) does not create
   evening snack entries either; off.

290. **Under Loop, faster insulin absorption removes lows; it does not make falls faster.** Heat (B15, absorption ×
     (1 + heat_a·max(0, T − 13))) at 25 °C: paired hypo-day OR 0.75 (heat_a 0.02) / 0.59 (0.04); posture off (A4b
     ablation, c297): OR 0.78, post-peak falls unchanged. So the heat–hypoglycaemia association (Diabetes Care 2026, OR 1.26
     at 25 vs 13 °C) needs another mechanism; B15 stays off and posture stays on. A candidate that speeds absorption reads
     safer here than the evidence may support.

294. **Correction-response comparisons depend on the subset; pool all lone corrections.** All lone corrections at
     150–250 mg/dL (473 twin vs 1463 donor) give change per U per ISF equal to or a little stronger than the donors' at
     60–180 min; only the flat-trend subset reads ~20% weaker. The body's insulin action is neither too late nor too small.
     Lone donor corrections are also confounded: they start in strong rises (ICE 132 vs 101; L 316).

298. **Body motion and co-located sensor error cannot be separated from CGM.** The twins' coherent fast moves (two 5-min
     steps of one sign ≥ 7 mg/dL) are within ~15% of the donors', two thirds made by the per-sensor AR(2) noise. The only
     paired-sensor record (p03, two CGMs; L 299) shares fast moves 0.75 / 0.69 vs simulated pairs 0.81 (increment r 0.60
     vs 0.65). Settling body vs sensor needs sensor-vs-reference series, not more donor CGM statistics; do not fit the
     sensor to CGM shape.

300. **`csf_w` sets the carb sensitivity's data weight separately from ISF_W, and the two use opposite conventions.** In
     `person.sample_person` ISF = settings × (data/settings)^w (w weights the data) but CSF = cal × CSF_data^(1−w) ×
     CSF_settings^w (w weights the settings). ISF_W 1.0 had silently put the CSF fully on the settings. `csf_w` default
     0.5; csf_w 1.0 (data alone) breaks the meals.

303. **Best 1981 (full text): insulin-mediated uptake is about proportional to glucose (κ ≈ 1).** The earlier 0.24 /
     0.68 / 0.78 were read from the total clearance fall, which fixed brain uptake makes; `kappa_ins` retired. κ median
     1.0. Pete (2026-10-19): weigh how important and how fundamental each match is, not the count — a sounder model may
     regress on it.

313. **Loop must be simulated exactly; a dosing difference means something is missing in the patient.** Pete
     (2026-10-19): "We should be able to simulate loop exactly ... If you see loop dosing more or less in our simulations
     than in the field, then we need to see what's missing in our simulation." Measured after meals: recorded COB and
     insulin effect match the donors'; the difference is the counteraction in hours 1–3. The replay COB over-absorption
     artefact (memory bddp07) does not apply to plant runs: the controller computes ICE live (L 307).

315. **The ice labeler's pulse g-eq under-reads long meals; use the unsegmented ICE integral.** A pulse ends early on a
     plateau, so it reads the twins' meals larger than the donors' (L 314) while the integral above the pre-meal baseline
     reads them ~15–20% smaller (donors 13.0 / 15.4 / 10.5 / 3.7 / 0.3 per 10 g over 0–6 h, total 47.4). Check the pre-meal
     baseline too (donors 53.4 vs twins 59.2 mg/dL/h; L 316).

318. **The late meal phase (TIDEPOOL-70) is this role's research, not a question for Pete.** (Pete 2026-10-19.) The gap is
     a roughly constant amount per meal across start glucose, trend and IOB (L 317–318).

330. **Score donors one 13-day block at a time, as each twin is.** A donor median over ~8 blocks has a narrower spread
     than any single window, making noisy statistics read "too wide" in the twins. `validate.compare_blocks` (used when
     `real_pilot_blocks.csv` sits beside `real_pilot.csv`): KS against one random block per donor, median p over 40
     draws. Donors' full-record TDD ac1 0.21 is 0.03–0.09 in 13-day windows.

331. **A donor's dosing strategy is per day, not per record; twins draw autobolus from `auto_day_share`.** 40 of 50
     "autobolus" donors spent ≥ 10% of days in temp-basal mode; matching strategy per day put Loop's automated total at
     1.04× the donors'. Compare dosing against the donors' same-strategy days. A noise-free sensor makes Loop's dosing
     worse, not better (the fitted noise is right for Loop).

333. **A person's level under Loop is set by what Loop aims at and cannot see in time, not by how much is eaten.**
     Cutting the low-runners' twins' intake to their donors' load (`intake_own`, Q4 meals 119 → 84 g/day) left their
     morning level unchanged (154 → 155 vs donors 124): Loop takes the difference out of the insulin.

337. **Every evidenced route to the donors' hours-2–3 meal counteraction has been tried; the late phase is the
     documented limit.** Not it (L 301–364): gastric speed and ceiling, energy accounting, fat timing and normalisation,
     protein glucose, slow share, carb sensitivity level and per donor, under-entry, unentered courses, solid speed, fast
     share, circadian classes and emptying split, activity on the gut, post-meal eating, eating by glucose, insulin speed,
     glucose effectiveness, κ, liver suppression (the twins' is shallower than Romeres', L 342). With carbs, insulin and
     labelled load matched the twins' meals still rise less (L 348). Settling it needs tracer appearance at 2–3 h for
     ordinary meals or sensor-vs-reference series. Added late glucose is answered by Loop (L 306, 320, 366).

338. **"Isolated meal" filters exclude only entered meals.** 45% of the twins' isolated breakfasts had an unentered meal
     2.5–5 h later, which made a spurious late hump. Check the truth log before reading a late meal feature.

340. **`slot_ann` is not an eating occasion's entry chance.** It is the share of the donor's labelled pulses per window
     that carry an entry, and labelled pulses include body-made rises (L 333). Calibrate entry chance on entered grams per
     window (carbs.json, both sides; `entry_win`).

359. **Refit per-donor multipliers by pooling rounds, not by iterating.** Each round re-fit on one twin's noisy ratio
     adds w × noise and widens the multipliers to the clip (naive round 2: 0.50 / 0.95 / 1.58). Pool: estimate the needed
     multiplier from every run (log(donor / twin) + log m of that run), average, clip.

363. **Fit the sensor only to sensor evidence; the FDA tables do not identify white noise or tails.** G6 FDA loss falls
     monotonically as white σ falls (set it from the donors' measurement noise, L 362); the Student-t df has no trend in
     FDA loss. The short-scale shape statistics (sd_over_mad, v_kurtosis, vol_cluster_60m, sigma_disp, acf_zero_min,
     hurst) fail together and stay the documented short-scale limit; the sensor stays as fitted (L 296–299).

364. **Spreading the same meal glucose over more hours makes meals flatter, not later.** The bolus covers the whole meal
     up front: a larger slow share or slower solid part over-covers early (lower peak, a dip), Loop doses the late part as
     it arrives, and no late rise appears (`meal_slow` 0.30 / 0.45: 3-h change ≈ 0, lows fail). The same holds for
     `ge_kcal_mult`, `ge_full_kcal` and `main_speed` (L 301, 305, 319).

368. **Loop is a fixed, known process: when patients behave differently from real life, change the patient side.** Pete
     (2026-10-19): "Loop is a fixed known process ... If patients don't behave the way in the simulator that we see in real
     life, then we need to update something on the patient side." Loop's automatic delivery / scheduled basal by CGM band
     matches the donors' (p50 0.31 / 1.06 / 1.51 / 1.84 / 2.22 / 2.62 vs 0.36 / 1.06 / 1.48 / 1.76 / 2.23 / 2.51).

370. **A fixed night term makes night insulin too regular in any form.** The donors' night need varies night to night
     with the evening (no persistence across nights, L 332); a fixed bump (`night_own`, `night_add`) or renormalised night
     level fails day / night insulin or night_cv (L 369, 373). `night_own` is off; the evening's own fat and protein
     carry the night. (fat_rel was turned off here and later restored — check current.)

376. **The donors' TDD day-to-day persistence is not in logged eating, the week or site age.** Per-day entered carbs ac1
     ≈ 0 both sides; no weekly TDD pattern; site age (3 donors with reservoirChange / prime uploads) shows no TDD trend.
     Exports carry no site-change records. TDD ac1 stays open with no named candidate (L 372, 376).

378. **The insulin budget must cover all glucose eaten.** Any glucose source added outside the intake budget (here
     protein glucose, ~12%) lifts level and TDD; `budget_pro` divides carbs eaten by (1 + pro_glc × 0.39). Add every new
     glucose source to the TDD budget.

384. **Fit a component from the literature first, then from our data (Pete 2026-10-20).** Where the literature does not
     identify a parameter (e.g. how the CGM noise level wanders over hours), fit it to the donors' data — but keep the
     component's own evidence as a constraint (see 393). (Pete 2026-10-20)

389. **The donors' 40-min CGM reversal resists every body lever tried; do not retry them.** Twins' true glucose turns at
     50–60 min whatever the body does: insulin speed (L 276), within-day SI / EGP oscillation (B4b `ultradian`, L 385),
     faster meal / bigger slow tail (L 386), longer movement bouts (L 388), loop gain (`isf_level`). The sensor's error
     processes reverse within 15 min, so cannot carry a 35-min persistence. Only a 5-min CGM-vs-YSI time series would
     decide body vs sensor.

392. **Loop sees the donors' carb absorption times.** Donor entries > 20 g: 3 h 78.6%, 0.5 h 8.6%, 5 h 5.4%; twins draw
     0.5 / 5 h on each donor's own shares (`templates.add_absorption_rates`). The 3-h meal-level gap does not come from
     Loop being told a shorter meal.

393. **A sensor fitted to donor steps must still pass its FDA accuracy tables, or it manufactures lows.** The donor-fitted
     G7 read CGM < 54 at bias −23.5 vs K213919 −9.3, so part of the matched lows were sensor error. Refit FDA-led (G7
     `hetero_q` 0.55, σ 1.3, wander 0.45, co-located σ 2.2; G6 `hetero_q` 0.6, wander 0.7 kept). A CGM that makes false
     lows biases every t < 54 comparison; check `sensor_fit` FDA cells after any sensor change.

398. **After the twins' meals Loop withholds longer; the missing lows and the low 3-h meal level are one gap.** Isolated
     bolused meals ≥ 15 g: zero-delivery 0–180 min p50 90 vs donors 65 min, Loop insulin 30–180 min 4.10 vs 4.71, low
     within 4 h 13.5 vs 16.8%. Meal glucose per entered gram and bolus per entered gram both match (L 395–396); real Loop
     runs as often after meals as at any time (decision share 0.936 vs 0.933, L 400), so it is not Loop offline. Real
     glucose 1–3 h after a meal stays higher against Loop's forecast.

402. **Adding meal glucose late does not fill the donors' 1–3 h counteraction.** Slow emptying, slow share (`meal_slow`),
     protein (`pro_glc` 0.4) all move glucose past 3 h or get answered by Loop (L 386, 399, 401–402). The tracer
     literature (Romeres 2025, Ruchi/Basu 2026) shows the liver suppressed and no late glucagon surge through 2–4 h, so no
     sized late source exists (L 403, 413).

408. **Pete: take the meal shape at the cost of the lows (2026-10-20).** The post-meal window (A12b) is on; this
     supersedes L 321 for this trade. Lows are then chased through the low-side components on their own evidence.
     (Pete 2026-10-20)

410. **A proactive defence shows as a fall that slows, not a pulse; measure it on falls (Pete).** Labelled low-side
     pulses cannot see it. On quiet falls the twins defend no more than donors; their falls reach 70 half as often
     (90–130 → < 70 in 30 min 2.0 vs 3.9%) because the fastest falls are missing (fast-fall gap, L 236–249).

416. **The fast-fall tail is not κ and not Prager's i.v. hepatic rate.** `kappa_mult` 1.5 (L 412) and `p2e_cal`
     0.025 / 0.035 leave the fall tail at p10 −25…−26 (donors −29). Prager's rates are for stepped i.v. insulin; under
     subcutaneous delivery absorption paces the hepatic signal.

434. **Once the diet is personal, every diet-driven resistance must be relative to the person's own diet.** The donor's
     TDD already paid for the donor's own diet: `macro_own` with absolute fat (or protein budget at the population ratio)
     over-reads low-carb people (mean 164.5). With `fat_rel` (and `budget_pro`, L 378) the pre-dawn trough and 24-h
     amplitude land on the donors'. Defaults on.

436. **The post-meal window likewise must move need, not add it (`ppr_rel`).** An absolute window (`ppr_a` 0.3) adds
     resistance the donor's TDD never paid for and raises the mean; normalised to mean 1 over the person's planned meals it
     gives the meal shape with the mean on the donors' (`ppr_a` 0.4 adopted).

441. **The night excess of lows is real glucose and no night-physiology lever moves it.** True glucose < 70 at 66% of
     night CGM lows (L 420). Tried and failed: night need bump `night_own` (L 421–422), GH pulses B2b (L 418, 420, 428),
     `ppr_end`, protein, evening emptying, `dawn_si` (L 439), `night_si` (L 441; adds lows). Twins' night SI climbs to 1.30
     of median by 05–06 h (no daytime resistance acts) and the night is too responsive (within-night SD 29.1 vs 23.8).
     Look at behaviour, not physiology (L 442–443).

443. **`night_pro` and `uls` are mechanisms, not fits: someone woken is awake, and Urgent Low Soon is on by default on
     Dexcom.** Without them a woken twin at 76 and falling went back to sleep (rescue only < `treat_thr` 70). With both:
     minutes per low 20 (donors 20), night pre-emptive rises 0.234 vs 0.222 per night (L 458). Defaults on.

444. **A different draw of people moves the matched count by up to 6; score close calls on two draws.** Single-draw
     differences of 1–3 are noise. An arm that changes the count or a statistic by less than the draw scatter is scored
     on seed0 1000 and 5000 before adoption; components adopted on mechanism and evidence stand on those.

445. **Twins regress toward the middle: tight-control donors' twins run 30–90 mg/dL above them on more insulin.** Twin vs
     donor mean corr ~0.4; gap rises with donor TIR (+0.50). Pooled statistics hide it because high and low gaps cancel.
     Behaviour volume is not missing (high-gap twins enter and bolus more than their donors).

451. **Donors' corrections look twice as strong as the twins' because donors correct at a peak about to end.** Donors
     correct during a rise (+14 mg/dL over the prior 15 min vs twins +5–7); Loop then withholds on the fall. Correction
     hazard by trend matches. Twins' labelled rises are ~15–20% flatter at the peak.

454. **The tight-donor level gap survives seven checks; do not repeat them.** Ruled out: per-donor body ISF (`lvl_own`,
     L 447: pins 43 of 121 donors at the 0.5 / 2.0 bounds, contradicting the yardstick), unlogged load (`unl_own`, L 448–450:
     Loop absorbs removed glucose but not added), correction rate and trend response (451), gut speed (452: twins at
     Elleri's fast end), sensor (453: noise steepens CGM climbs, ratio 1.69), the labeller's insulin term (454: the body's
     insulin acts later than Loop's model, share by 60 min 0.12 vs 0.22). Left: what donors do with no record.

455. **Score twin delivery by record rate, as eda reads the donors' records.** eda's delivery statistics read each
     record's RATE (`dists._effective_basal_rate`, `rate_uhr`), though Omnipod pods round short low temps to 0 pulses;
     `validate._record_delivery` now lays each record's rate over its span. Delivery rows in lessons 406–454 used volume
     scoring. Like for like the twins' Loop commands 8–14% more insulin than the donors'.

456. **The twins need ~5–8% more insulin than their donors; it is not meal glucose or rate-vs-volume TDD.** The ice
     extractor builds TDD from record volumes (`extract.insulin_grid`), so the body is built on what the donor received.
     `csf_lvl` 1.0 does not remove it. Open with the level gap (L 445).

457. **Persistent day-level SI (`day_rho` 0.4) does not move TDD persistence or volatility dispersion.** An 8% day-level
     SI is small next to eating in a day's insulin (same-day eaten–delivered corr 0.85). Default stays 0.

459. **Pete (2026-10-20): the simulator is usable with LoopEval.** Known gaps are documented limits, not blockers. On
     c446_npu no frontier candidate lifts (aIRC lift −0.92, C30 −0.55, C31 −0.05); handoff
     docs/handoffs/2026-10-16-additive-candidates-on-sim.md. (Pete 2026-10-20)

469. **The twins' insulin excess is small by volume and comes from the level gap.** Paired with its own donor by
   delivered volume (ice steps both sides, G7), the twin runs +3% (automatic +5.8%, manual −3.4%). The +7 / +12% read at
   record rate adds the twins' larger pulse-rounding loss (pods keep 90.5% of programmed basal vs the donors' 94.2%) and
   the draw. The intake budget closes (eaten ×1.02–1.03 of budget, L 467), and dividing out the modulators' SI mean
   (`si_norm`, L 468) lowered glucose but not insulin. So `med_nonzero`, `zero_frac` and `tdd` close with the level gap,
   not separately (L 465). Compare TDD like for like: same definition, same window.

473. **Loop's neutral glucose (where automatic delivery reaches scheduled basal) is set by the controller, not the body's
   basal need.** Fitting each body's basal share to its donor's neutral glucose (`basal_fit`, three rounds, both draws)
   drove the share to its bound with no change in the neutral gap or tracking; not adopted, switch off. The donors'
   higher, wider neutral points (128.9 / 136.8 / 142.5 by gap tercile vs twins ~117–122) are not bolus IOB, missed
   cycles, pump-clock shifts (L 474–476), and sensor noise covers 2–5 mg/dL of it (L 477). No body lever left there.

481. **The liver's meal EGP nadir and the 3-h meal level conflict; the nadir is held at ~0.84 for the meal shape.** The
   donors' post-meal rise (Pete's priority, L 408) needs meal-time resistance that reaches the liver; Romeres 2025's
   tracer nadir (0.56 at 160 min) needs the liver suppressed through the meal. Ruled out: `egp_share` 0.95 (raises
   the meal and level, L 479); `--disable egp_sat` (fixes level and TDD but discards Rizza 1981's evidenced cap, L 480);
   `ppr_periph` + `fat_periph` (nadir on time, meal tail collapses, L 481, 502); plus `meal_k` 0.7 (L 482). Switches
   kept, off.

486. **A Loop user's Nightscout record exports to the pilot spec and matches the same person's Tidepool export.**
   `loop-eval export` writes the four streams; `nightscout_export.py` adds the Tidepool-only parts (glucose
   representation, labelled temp / suspend, inferred scheduled basal marked `inferred: true`, schedules as set with
   override windows, decision times, disruptions, ICE side tables, manifest). On a two-month overlap: IOB MAE ~0.05 U,
   glucose / boluses / carbs identical, 32 of 34 donor statistics within 1%. Rules the comparison forced: keep schedules
   as set (not override-baked), trim override windows to the export window, merge contiguous equal-value schedule
   segments, keep Tidepool's mmol round trip, skip fill gaps under a minute. Nightscout reads ~⅓ more Loop-offline time
   (status uploads are not backfilled).

487. **Trap: the ICE pipeline counted a week of pre-window boluses as corrections.** pull_bolus_decisions starts 7 days
   early and the labeller clamped those rows to the first step's glucose, inflating corrections 8–20% on the pilot and
   moving the median correction glucose. Fixed in ice 9b2c009 (ice LESSONS 128) at its next relabel; the pilot
   templates' correction columns (corrections_per_day, corr_bg_med, corr_rate_d, corr_bg_d, corr_*) predate the fix.

488. **`sigma_meas` is fragile; read its KS result as weak evidence.** It is the intercept of the structure-function
   fit: dropping 9 of ~17,000 readings moves its block median by a quarter, and the mmol round trip moves it 15%.

489. **A twin can be fitted to one Nightscout user; read its meal response on like-sized entries.** Template from the
   Nightscout export, the correction fit in two rounds (L 249), 16 seeds × 14 days against the user's own 13-day blocks:
   about two thirds of statistics match. `csf_geq_mult` must compare entries ≥ 30 g: a full-meals-only user reads half
   the twins' g-eq per gram because twins also enter snacks. Age moves the twin through body weight (the U/kg prior
   changes at 18); a known weight (`bw_kg`) is better.

490. **A `--data-dir` export of a Nightscout site replays bit-identically to `--nightscout-url`.** JSONFileDataSource
   now keeps doses starting up to 2 h before the window, as the live source does. By design a data dir also loads
   decision_times.csv, disruptions.csv and carb_revisions.json. The live path's first replay differs from later ones
   (DataCache writes whole-second timestamps; IOB up to 0.1 U); `loop-eval export` keeps milliseconds.

491. **Entry chance by meal size must be normalised per eating window, not per day.** `entry_size_own` (column
   `entry_b`, off) makes entry chance ∝ (grams / usual grams for that kind and window)^entry_b, normalised once on a
   ≥ 90-day dry run of the plan; the whole-day form over-entered evenings. Off is bit-identical. Columns `bw_kg` (known
   weight, 3% spread) and `unl_mult` (per-person unlogged-eating multiplier; treat as a twin setting, not a fitted
   value). Cohort adoption needs `entry_b` fitted per donor and a two-draw check.

492. **Rank runs by the weighted gap score (`score.py`), not the KS count.** Gap = median difference in units of the
   donors' between-window spread (10–90% width / 2.563) plus half the log ratio of spreads, bootstrap SE; tiers weighted
   3 / 2 / 1 by how directly a mismatch moves a candidate's TIR / t<54 delta. The KS count's p 0.05 cut depends on
   sample size. The draw moves the score ~0.04 (tier 1 ~0.07): score close calls on two draws. The tier weights are a
   judgement; the check that would earn them is still owed.

493. **The change test: score the response to settings edits by the structural slope, not by regressing field change on
   predicted change.** OLS slope of the outcome change on the insulin index log(basal ratio) − log(ISF ratio), CR and
   target changes as covariates; on the field side also the need shift and pre level. A plain regression is attenuated
   by prediction noise and favours a noisy generator. The response is damped mainly by SG and κ (mean) and the proactive
   defence (lows). Use `beh_set` on `Person.traits` to override behaviour traits from a driver: the plant runs in its own
   process, so patching world in the driver never reaches it. Run dir runs/2026-10-22-additive-dial-damping/.

494. **The activity response is measured with Pemberton 2025's matched-window design, and the donors' workout extract
   must be deduplicated.** ΔCGM over a bout's first 20 min less matched windows of the same person (start ±15 mg/dL,
   ROC ±0.5 mg/dL/min, IOB ±0.5 U), excluding logged entries only on both sides. The extract repeats each workout up to
   7×: dedupe on (alias, start, duration). Rows `act_net20` / `act_net20_hi` (tier 1) and the life rows come from
   `lifestats.py`; they need the labelling step and `lifestats sim <run>` after a cohort. `ice_dip_*` (unexplained
   falls, 70 mg/dL/h threshold) cannot see an activity effect; fit everyday activity on the matched response rows.

497. **Activity rows: use the same IOB on both sides, and they cannot rank exercise changes on 112 twins.** The donors'
   bout IOB is the ice extractor's total IOB (basal included); the twins' must be too (bug fixed cc32d1f; Loop's
   net-of-basal `candidateIOB` halved it). The pooled rows move by their draw scatter (SE 0.2–0.4 in gap units) under
   every arm; read them pooled over both draws. Most donors with workouts record them rarely (median 0.15 / week), so
   habit rows use only consistent recorders (11 donors). Rejected or mixed: `ex_time`, a later C4 surge
   (`ex_surge_thr`), `ex_no_eat`. The twins' sessions are lifted by eating around them (60% of sessions).

499. **A change that moves its own target toward the donors often costs the outcome rows other components were fitted
   to.** Seen with `sleep_own`, `ex_time`, `ex_no_eat`, `sensor_act_k` (all off). Adopting one needs the component
   review (refit drifted components on their own evidence) before the two-draw comparison, not instead of it.

512. **The missing fast falls are on the fall side of the meal in the body, not the pulse, the sensor or a single SI
   term.** The twins' true glucose falls fast ~0.09 times a day; most of their CGM fast falls are sensor-made (they
   rebound), while the donors' are a mix, so adding sensor noise would recreate the false-lows trap (L 393, 510).
   Ruled out: single SI-chain levers (`ppr_a`, `ins_p2`, `sg_mult`, `ge_pm`, `ge_circ`, fat, `glucotox`, L 498), liver
   timing (L 502), slower late appearance (L 508), the meal end shape (L 509), exercise boost on insulin action
   (`ex_post`, L 507), `sensor_act_k` (one draw only, L 498). Matching pulse size (`csf_lvl` 1.2) raises fast falls only
   as the peak mix predicts; at a given pulse twins still fall fast half as often. The rise speed is set by the energy
   ceiling (Vmax 3 kcal/min), not the main parcel's rate constants.

513. **Twins drawing variability from cohort trait distributions put it on the wrong person; model the rest from the
   donor's own data (Pete 2026-10-27).** On lg13, cohort ICE amplitudes matched by time scale but per person only the
   level carried over (quiet mean ρ 0.85); volatility did not (block ρ 0.03, fast ρ 0.19), and volatility drives TIR and
   CV on both sides. Pete's direction: hold the well-evidenced components fixed and model the rest of the variability
   from the donors' own data, causal source or not. Matching the quiet ICE mean is no test of the level (it is mostly
   settings ISF × basal activity). Removing the replaced components barely lowers volatility: the twins' variability
   comes from the core (unlogged pulses, sensor, behaviour) (L 514). (Pete 2026-10-27.)

519. **Check per-person fits held out: fit on the donor's odd 13-day blocks, score on the even ones.** The residual level
   is a stable trait: held out, mean ρ 0.93 (ceiling 0.96; lg13 0.45), TIR 0.80. Use `LVL_BLOCKS=odd` and `heldout.py`
   before reading in-sample person-level ρ as prediction.

521. **The reference's short meal tail is a shift of the whole 3-h distribution, not a narrow spread; it trades against
   the lows.** Per-meal 3-h change on f4 sits ~10 mg/dL below the donors' at every percentile with the donors' IQR. An
   entry-anchored down drive (`resid_drop_*`, off) adds fast falls but takes the tail. Restoring A4c (L 522) or the
   replaced modulators (L 545) recovers part of the tail but pushes lows past the donors' even after a level refit:
   tail and lows trade through the same sensitivity variability. At 112 twins meal_d3h is noisy by several mg/dL (L 517):
   read it on two draws.

525. **Building twins for a new pool (x, e) takes, in order:** (1) per-donor sensor family and age from the warehouse
   (not in the ice extracts); (2) `templates.build_pilot` with the pool root; (3) the `add_*` chain on the pool root;
   (4) `fit_body --regression` and per-donor carb sensitivity (`csf_geq`, pooled over rounds); (5) the residual: a core
   run, `resid_tools/fit_resid.py`, three level rounds on two draws. Then `arm2.py` on the pool's edits. Only step 1
   needs the warehouse. (Tools: `resid_tools/pool/` — `pull_sensor_age.py`, `build_template.py`, `make_events.py`.)

531. **Trap: change-test arms must use per-event seeds.** `sample_person` jitters the donor row per seed (±10% TDD, ISF,
   …); running every event on seeds 1000–1003 gave every twin the same jitter, a common level bias (+9 to +27 mg/dL)
   that moved arms unequally. Use `arm2.py` ARM_EVSEED (seed offset by md5(eid), both arms share it) and `cohort`
   `tmpl_cycle` (twin i takes template row seed mod n) so a fitting round covers every donor once. Change tests before
   L 532 are unreliable on size and the control-level split.

540. **The twins' damped response to an edit is not their correction habit or the cohort sensitivity level.** Ruled
   out: the residual (L 532–535), gating corrections on Loop's recommendation (`corr_rec_gate`, L 538), a correction
   rate responding to the settings (`corr_x_beta`, L 539), and `isf_level` 1.3 (the intake budget is the donor's insulin
   total, so a more sensitive body eats more). The donors do hand over to Loop after a more aggressive edit (corrections
   −44% per log unit, L 537), but it is too small a share of insulin to matter. All switches off.

542. **Change-test scorer and which twin to use.** `score_change.py` adjusts the field for d_ice − 3.5·x (NEED_MECH):
   the field's need shift contains the ICE extractor's own +3–4 mg/dL/h per log unit that the twins share (ICE uses the
   settings ISF the edit changes, L 533, 541). With it (and per-event seeds, L 532), field / twin TIR per log unit is lg13
   0.95 / 0.64 / 1.03 on pilot / x / e, f4 (level-only residual) 0.76 / 1.27 on x / e, sd3 1.32 / 1.29 / 1.39. Use lg13
   for the size of a change, f4 when the twin must start at its donor's level, sd3 for each person's state and spread.
   The residual gives the control-level split the field's sign on all three pools but does not rank edits better.
   Harness in `patient_sim/resid_tools/` (arm2.py with ARM_EVSEED / ARM_EVM, score_change.py, twin_dice.py).

544. **With current components a twin's spread is carried faithfully only by meal size, and meal size damps its response
   to edits.** The twins' spread barely follows control level (tight donors' twins too wide, loose too narrow, L 528), so
   an additive per-person drive cannot fix the tight end (fast-residual CV fit L 524, `si_var_own` L 543). `csf_sd_mult`
   carries spread (SD ρ 0.92) but damps the TIR response (L 534); the hybrid keeps response and level but carries about
   half the spread (ρ 0.52). The replaced modulators carry change ranking (L 534). Next named candidate: tight donors'
   bolus timing and pre-meal dosing (F3).

547. **Fitting intake to the donor's labelled load (`intake_mult`, in1) sizes TIR and the control-level split best on
   the pilot but its lows barely answer an edit.** The twins eat 10–15% more labelled glucose than their donors at every
   control level (L 546). in1: TIR field / twin 0.84, tight − rest −1.87 (field −7.18), t54 response a tenth of the
   field's. Not adopted over sd3; a candidate twin for change work beside lg13.

**Lessons 548–579 were consolidated on 2026-11-01** (the session that produced them added 813 lines to a 734-line
file). Every standing finding and number is kept; the route was cut. Numbers merged into their neighbours, so older
citations resolve here: 549, 555 → 548 · 552 → 550 · 557 → 553 · 564 → 554 · 562 → 561 · 566 → 565 · 569, 570 → 568 ·
572, 573 → 571 · 574 → 575 · 576, 578, 579 → 577. The originals are in the commit history (548–579, 2026-11-01).

548. **Glucose effectiveness split into named parts (`ge_split`) is sounder but not adopted.** A1's lumped SG(G − Gb)
   replaced by A1a tissue uptake 0.0022 dL/kg/min both sides (Del Prato 1997 T1D at basal insulin), A1b the liver's own
   suppression above Gb only (UVA T1D kp2 lnN(0.0038, 0.40); absent at mild lows in T1D, Mevorach 2000), A1c brain uptake
   1 mg/kg/min falling ∝ G below 81 (Best 1981, Hovorka 2004). Paired on sd3: score 0.370 → 0.396 / 0.454 → 0.511; lows
   per day 1.08 → 1.38 / 1.21 → 1.58 (donors 1.00). Counter-regulation needs no refit — the share of lows reaching 54
   stays on the donors' and CRmax × 1.5 / 2.2 pushes it under. The extra lows are shallow, from the 81–Gb band, so the
   fix belongs in A1. It also read better than sd3 on the natural experiments, but that advantage does **not** survive
   the C4 fix (L 553, 556): on the new reference its cohort cost is larger (0.385 / 0.518) and its tight − rest
   contrasts are no better. Superseded; use the reference for low-side change work. Run dir
   runs/2026-10-31-additive-gesplit/. A1c ALONE is a live candidate — see L 561.

550. **Coupling audit (Pete 2026-10-31): counter-regulation and the pump / site chain are modulated by nothing but
   their own clock.** Every driver acts through a named channel; the matrix is COMPONENTS.md § Couplings. Tested and
   rejected, do not repeat: activity → emptying (`ex_gut`, L 344), hyperglycaemic slowing (`ge_hyper`, L 91 — it caps
   the peak), exercise → sensor error (`sensor_act_k`, L 498), post-hypoglycaemic resistance (L 55 — the rebound
   already matches), sleep → counter-regulation (`cr_sleep` 0.5: evidenced by Banarer 2003 but no benefit, its
   apparent tier-1 gain is in the unrankable activity rows and t54 worsens on both draws). Unmodelled and evidenced:
   exercise → counter-regulation, exercise → site failure, and the aerobic side of exercise → EGP.

551. **Entries do not measure eating during a workout, and the exercise gap is the SIZE of the fall.** Donors enter
   carbs during a workout at 0.18× the clock-hour rate (L 244), but exercise is where logging fails, so the statistic
   cannot say whether they ate. Measured on the shape every CGM shows (`donor_rev.py`, `match_rev.py`, `mets_rev.py`
   in runs/2026-11-01-additive-exeat): donors' entry-free workouts reverse after the nadir as often as the twins that
   EAT (≥ 15 mg/dL: 0.50 vs 0.52 / 0.56, against 0.35 / 0.37 for twins that eat nothing), and sessions with a logged
   entry are no different (0.56), so logged carbs are not what lifts them.
   **Match both sides or the number is meaningless** (C1's uptake is ∝ glucose). On identical filters — 25–60 min,
   3.5–7 METs, nothing eaten or entered — and twins pooled over both draws, drop to the mid-session nadir:

   | start | 70–120 | 120–160 | 160–200 | 200–400 | pooled |
   |---|---|---|---|---|---|
   | donors | 4 | **34** | 43 | 80 | **34** |
   | twins | 3 | **18** | 38 | 52 | **17** |
   | diff [95% CI] | +1 [−9, +10] | **+15 [+7, +35]** | +6 [−15, +36] | +28 [−18, +62] | **+17 [+6, +29]** |

   Insulin is not the explanation: at 120–160 delivery over the session is 1.03× usual for donors and 1.05–1.19× for
   twins, with IOB matched, so what is left is C1 / C2. By METs the gap is an INTENSITY one — none at 2–3.5
   (−8 [−22, +11]), +28 [+8, +47] at 5–7 and +28 [+8, +41] above 7. Twins also run 18% of sessions at ≥ 7 METs against
   the donors' 37%. Sizing C1 / C2 does not close it (α 2.6 leaves the pooled drop at 16 / 14, C1 × 1.5 reaches 22 / 21
   against 35; C1 ×3 and α 6 were already rejected in L 494 for breaking the measured insulin dependence).

553. **C4's surge threshold was firing at moderate effort; keyed in absolute METs at 8, with the session cap, it is
   settled.** 0.6 of VO2-reserve is ~5.8 METs at the median METmax — exactly where the twins' fall collapsed — while
   the donors' drop deepens through 7–9 METs and C4's own Pemberton table has them deepest at 6–8 (−21.5) and positive
   only at ≥ 8 (+1.2). Threshold 0.9 of reserve scored 0.353 / 0.437 against sd3's 0.370 / 0.454, better on both draws
   with no component drift. But %reserve CANNOT reproduce the ≥ 8 band once METmax is consistent (for METmax 11, 8 METs
   is 0.70 of reserve): keyed in absolute METs the sign flips, so `ex_surge_mets` 8.0 is the default. The size stays 28
   mg/kg/min — validated once the band has enough bouts (+1.8 against +1.2 at n 40); L 557's inconclusive refit was
   reading a band of 18–25 bouts whose value swings from +13 to +2 with n, not with the parameter.

554. **A quarter of simulated workouts were efforts no one can sustain.** `ex_mets` draws session METs from the donors'
   workouts but converts on THIS twin's METmax, drawn independently: 19% of sessions sat at 1.00 of aerobic reserve for
   a median 39 min, and a session that fires C4's surge does not fall at all (drop 0 against 20 below the threshold).
   `ex_cap_fit` (default) caps intensity by what a person holds for that length (`_sus`: ~0.87 at 20 min, 0.775 at 40,
   0.72 at 60) and raises METmax to what their own sessions need, since session METs are measured and METmax is only a
   prior. Capping alone leaves almost no hard session (3 bouts at ≥ 8 METs against the donors' 51 of 171), so the two
   go together. `ex_headroom` 1.5 (off) restores the session tail — tuning METmax to the MEAN clipped every session
   above it — and is needed whenever the ≥ 8 MET band is read.

556. **Adopted as one change, on soundness: `ex_cap_fit` with C4 keyed to 8 absolute METs.** Score 0.364 / 0.416 against
   st9's 0.353 / 0.437 — a wash, and neutral on the natural experiments too (t70 tight − rest +0.63 [−0.17, +1.59]
   against +0.83 [+0.11, +1.70]). Kept because it removes a demonstrated impossibility and keys a term to the units its
   evidence is measured in; the matched drop goes 20 / 16 → 27 / 24 (donors 35) with no component drift. **Pete
   2026-11-01: level on the statistics and on prediction power but better explained is a win.** The two-draw rule
   governs claims of IMPROVEMENT, not this.

558. **A12b was mis-calibrated against its own target; `ppr_a` 0.4 → 0.6.** `meal_d3_p50` is A12b's donor-fitted target
   and sat at ratio 0.58; 0.6 puts it at 0.97. meal_d3h 25 / 26 → 33 / 31 (donors 38) on both draws, bg_mean closer on
   both; 0.8 overshoots and is worse on both. **Costs TIR on both draws** (0.136 → 0.246, 0.030 → 0.181) and the net
   score is mixed (0.340 / 0.444). **Best arm of its series on change prediction**: t70 tight +1.29 [+0.68, +1.86] and
   tight − rest +1.03 [+0.40, +1.64] against the field's +4.35 / +4.27, with the pooled response slightly smaller — it
   sharpens WHO responds more than HOW MUCH. **Caveat (L 573):** the two 3-h meal statistics disagree about it — the
   scored row improves 25 → 33 toward 38 while the per-entry 3-h change moves away, 26 / 23 → 32 / 30 against the
   donors' 28, because the labeller selects meals that rose. Read the tail claim as definition-dependent.

559. **The excess time below 70 is shallow lows that linger, and the depth mix is already right.** Like for like on the
   reported CGM (`depth.py`, `recover.py` in runs/2026-11-01-additive-lows): minutes/day < 70 donors 35.0, twins
   45.0 / 56.2; excursions 1.36 vs 1.57 / 1.79; median length 17.5 vs 21.8 / 22.6; share never reaching 60 matched
   (0.60 vs 0.59 / 0.61). Matched on nadir depth the defect is confined to the shallow end: at a 60–70 nadir the rise
   30 min out is donors +26, twins +21, and the excursion lasts 10 min against 15 — **about +5 mg/dL of missing
   recovery**. At 54–60 recovery agrees; below 54 the twins rebound HARDER (+55 against +41), so rescue behaviour is
   not the lever. The fall INTO a low is gentler at every depth (L 494, 512).

560. **A9 cannot supply it, in either direction: the term is worth at most 2.4 mg/dL over 30 min.** CRmax lnN(0.137,
   0.5) mg/kg/min at FULL activation for 30 min is 0.137 × 30 ÷ V_G 1.68 = 2.4 mg/dL, against the +5 needed, and it is
   not fully activated at 60–70 at any threshold. `cr_g` 65 → 70 / 72 moves the 30-min rise +21 → +22 and leaves the
   length at 15 min; `cr_mult` 0.7 / 0.5 on top of `ge_spare` leaves `p_reach54` at 0.17–0.18 against 0.212. CRmax is
   fitted to the low DEPTHS (L 394), which match, so it is not free either. **Check whether a term is large enough
   before tuning where it switches on.**

561. **`ge_spare` (A1c alone) fixes the excess time below 70 but not the recovery, and trades duration for depth —
   PETE'S CALL.** The one part of L 548's split aimed at L 559, on the lumped SG, with the liver's support below Gb
   untouched. Sized first: 3.5 mg/dL over 30 min at G 65.

   | | Donors | ad3-era | `ge_spare` |
   |---|---|---|---|
   | t70 | 1.60 | 1.97 / 2.16 | **1.67 / 1.71** |
   | tir | 71.9 | 68.9 / 70.2 | **69.8 / 71.0** |
   | lows per day | 1.00 | 1.04 / 1.17 | 1.00 / 1.04 |
   | p_reach54 | 0.212 | 0.200 | **0.167 / 0.170** |
   | rise 30 min from a 60–70 nadir | +26 | +21 / +20 | +21 / +20 (unchanged) |

   It works for a different reason than intended — at 0.118 mg/dL/min it resists the DESCENT more than it speeds the
   climb out. Three draws favour it (better on 2 of 3 and on the mean), and A9 cannot refit the depth it costs (L 560).
   A genuine duration-vs-depth choice on the safety-relevant side, not a pending calibration. Off meanwhile.

563. **The missing shallow-low recovery is not insulin, and points at a glucose-dependent hepatic response below Gb.**
   Through the ice extractor's total IOB on both sides (`resid_tools/iob_at_peak.py` family): at a 60–70 nadir the
   donors hold 1.59 U and rise +26 in 30 min; the twins hold **1.09 U** and rise +20. With a third less insulin aboard
   they should climb out FASTER. In net appearance the gap is **0.34 mg/kg/min at G 65**. A6's EGP answers insulin only;
   nothing raises hepatic output when glucose falls below Gb, and A1b was deliberately built as suppression above Gb
   citing Mevorach 2000 — measured under a hyperinsulinaemic clamp, not at basal insulin. **Correction to an earlier
   draft:** Bruce 2025 (Diabetes 74(6):898, PMID 39508871, closed) and Del Prato 1997 (Diabetologia 40(6):687, PMID
   9222649, closed) both RAISE glucose above basal — they are A1b's and A1a's evidence and would NOT size this. It
   needs a study that lowers glucose below basal at basal insulin in T1D.

565. **C1 keyed to absolute work rate improves the 6–8 MET band but breaks the ≥ 8 one: the donors' curve is a regime
   switch smooth terms cannot make.** Muscle glucose uptake follows the work done, not the strain relative to the
   ceiling, so %reserve gave a fit person LESS uptake for the same 7 METs (×0.55 at METmax 12 against ×1.00 at 7).
   `ex_abs` (off) moves the 6–8 band −14.4 / −6.1 → −17.8 / −7.4 (donors −21.5) on both draws but drives ≥ 8 to
   −13.3 / −7.1 where the donors RISE. The donors fall deepest at 6–8 and rise at ≥ 8 — a switch inside two METs — so
   any smooth setting that deepens one deepens the other. A narrower surge ramp is the form that serves both:
   `ex_surge_width` 0.75 with `ex_abs` and `ex_headroom` reads **+0.9 against the donors' +1.2** at n 38.
   **Exercise-faithful configuration** (not the default, since every step toward C4's table costs the weighted score):
   `--enable ex_abs --set ex_headroom=1.5,ex_surge_width=0.75`. Use it whenever the response to a workout matters.
   Still short: the 6–8 band, which is C1 / C2's size at moderate intensity and needs a measured per-person capacity.

567. **Score close calls on THREE draws — seed0 1000, 5000 and 9000 — and read the mean.** Every arm of 2026-11-01
   scored better on draw 1 than draw 2, and nearly every candidate read worse on draw 1 and better on draw 2; ten
   changes failing the same way on the same draw are not ten independent facts. Draws 2 and 3 agree with each other
   and **draw 1 is the outlier** (ad3: 0.321 against 0.425 / 0.430), because the reference lineage was developed on
   seed0 1000. L 444's two-draw rule still rejects noise, but with 1000 as one of the two it also protects that fit.
   Where the three disagree, discount 1000. Several rejections of 2026-11-01 were rejecting draw-1 overfit.

568. **The residual's diurnal shape was flat and wrong; weighting it to waking hours is the reference's largest single
   gain and the only change of the day better on all three draws.** The worst tier-2 row was `ice_dip_day`
   (unexplained falls: twins 1.42 / 1.67 against 0.692) and its diagnostic was the clock — only 44.9% of the twins'
   dips by day against the donors' 66%, so the excess is at NIGHT, which rules out everyday activity (the row's
   designated target, L 494). `resid_diurnal` weights the fast and block parts by sqrt(1 + k·cos(2π(t − 15 h)/24 h));
   cos has zero mean, so **mean(w²) = 1 exactly** and each person's fitted amplitudes still hold — only WHEN the
   variance appears changes. At k 0.9 (reference **ad3**): score 0.340 / 0.444 / 0.430 → **0.321 / 0.425 / 0.410**,
   ice_dip_day → 1.42 / 1.50 / 1.33, day share 0.449 → 0.472 / 0.469 / 0.500, t70 1.97 / 2.16 → 1.72 / 1.90, tir
   68.9 / 70.2 → 69.8 / 71.1, night insulin CV 30.3 / 33.3 → 30.7 / 34.6. On the natural experiments it takes the
   tight − rest TIR and mean contrasts (−1.63, +0.93 against the field's −7.18, +1.65) with t70 +0.74 [+0.12, +1.39].
   - **Why it worked where a dozen size changes were level: it fixed a DISTRIBUTION, not a magnitude.** Nothing was
     re-sized, so nothing had to be traded. **Look for distributional errors before reaching for a size.**
   - **But the trick only reaches symmetric statistics.** Redistributing the residual across the MEAL cycle
     (`resid_meal`, off) is a null — the residual is skewed toward RISES (`resid_skew` 0.7), so moving it into the
     post-meal window makes post-meal rises, not falls, and `entry_fast_fall` is one-sided. **Check a target's sign
     structure before redistributing variance at it.** The asymmetric version, `resid_drop_p` 0.3, does move it
     (4.8 / 5.6 / 5.7 → 7.1 / 7.9 / 5.9 against 14.3) but spends ~5 points of the nearly-closed meal tail to buy ~2.4
     of it, on all three draws. L 521's rejection stands.

571. **The meal-shape gap is a SECOND WAVE, not elevation at 3 h, and it is sized.** Per carb entry ≥ 20 g over the
   following 4 h, same code both sides (`resid_tools/meal_shape2.py`; 37,694 donor entries):

   | | peak at | rise to peak | fall in the 90 min after | second rise | both limbs |
   |---|---|---|---|---|---|
   | donors | 85 min | 64.0 | **57.0** | **28.0** | **0.43** |
   | twins | 90–95 | 63 / 61 | 47 / 43 | 18 / 20 | 0.28 / 0.29 |

   The rise and peak timing already match; the second oscillation does not — donors fall 10–14 mg/dL further then rise
   8–10 further. **This dissolves the apparent contradiction** between fast falls and the meal tail: on this statistic
   the donors are NOT higher at 3 h (28 against the twins' 30–32; the scored `meal_d3h` is a per-person median over
   LABELLED meals, a different measurement), so nothing contradictory is being asked — the model needs more amplitude
   in one oscillation, and one mechanism can serve both limbs.
   - **Neither existing hook supplies it.** A10's slow share (`meal_slow` 0.30) lowers the peak to 57 instead of
     deepening the trough — mass at kmin 0.008 dribbles out under the whole curve. A10c, a delayed pulse at the MAIN
     rate (`meal_wave2`, off), preserves the peak (64) and lifts the second rise (22 / 23), and its delay must be
     sized off the measured curve — at 100 min it lands ON the peak and the 3-h change overshoots to 34 / 36, at 180
     min it lands after the trough (31 / 31). But **the trough never moves** (46 / 43), so it is not
     appearance-limited.
   - **Trap:** donor carb entries are keyed `grams` in `carbs.json`, not `carbInput`; the wrong key gives 0 g for every
     entry and a size filter then drops them all with no error.

575. **At MATCHED insulin spend the post-meal trough is a pure 75% potency gap — and the closed loop does not absorb a
   body change in that window.** Through the ice extractor on both sides (`resid_tools/iob_at_peak.py`, entries
   ≥ 20 g):

   | 90 min after the meal peak | IOB spent | fall | mg/dL per U |
   |---|---|---|---|
   | donors | **1.98 U** | **57.0** | **28.8** |
   | ad0 (`ppr_a` 0.4) | **1.98 U** | 43.0 | 21.7 |
   | pp6 (`ppr_a` 0.6) | 1.68 U | 41.5 | 24.7 |

   ad0 spends exactly the donors' 1.98 U and falls 43 against 57 — pure potency, no dose difference, at a similar peak
   height. Raising `ppr_a` (LOWERING post-meal sensitivity) made Loop spend **less**, not more, so the
   compensation hypothesis is refuted and the trough IS reachable from the body side. Ruled out in that window:
   appearance (A10c, ~1 mg/dL), A12b (a 30% effective-sensitivity swing, ~1 mg/dL), dose (matched), Loop's response.
   What remains is the body's glucose-lowering per unit of insulin ACTION — A5's disposal chain or the ISF the body is
   given. This is the quantified form of L 512, and the direction is that the twins need MORE post-meal potency.
   - **κ is NOT the channel** (diagnostic, `run_kp.sh`): κ scales insulin-mediated uptake with (G − Gb), so it acts
     only at high glucose and would have dodged the `si_norm` trade entirely. At `kappa_mult` 1.8 — an 80% steepening
     — the fall after the peak is 45 / 43 against ad3's 47 / 43 and the donors' 57, i.e. **unmoved**, while the rise to
     the peak drops to 58 / 56 from 63 / 61 (donors 64). Scores 0.353 / 0.412 / 0.414 against 0.321 / 0.425 / 0.410.
   - **The pattern across every failure on this gap, and the constraint it gives:** anything that adds glucose-lowering
     at high glucose (κ) or removes appearance (A10c, `meal_slow`) **lowers the PEAK instead of deepening the FALL**.
     A GLUCOSE-localised effect cannot steepen the descent, because it acts just as strongly during the ascent. Only a
     TIME-localised one can — more insulin action after the peak specifically. A12b is time-localised but
     mean-preserving, so Loop doses against the new baseline and it nets out (L 573). **So the remaining candidate is
     insulin action peaking LATER — A5's p2, the one lever of L 512's list never tested against this statistic.**
     p2 0.025 is the lispro clamp fit, so a slower value needs its own justification; tested as a diagnostic, 0.018 /
     0.015 leave the fall at 46 / 44 / 46 against 47 / 43 — **also unmoved**. So every candidate of L 512's list is now
     eliminated by measurement: appearance, glucose-dependence (κ), post-meal sensitivity (A12b), dose, the
     controller's response, and action timing (p2).
   - **The sensor inflates the fall on BOTH sides and does not dilute the comparison** (`resid_tools/true_vs_cgm.py`,
     `meal_shape2.py` split by family). Our sensor adds 24–35% of apparent fall (G7 most: +11.5 / +11.9; G6
     +8.5 / +4.0; twins' CGM 48 / 45 against their TRUE 37.9 / 34.2). The donors' falls show the SAME family ordering
     — G7 58.0, G6 54.0, Libre 3 45.0 — consistent with similar amplification on their side. Family-matched the gap
     is G6 10–16 and G7 9–12 mg/dL in CGM terms, and applying the twins' own per-family amplification to the donors'
     CGM puts it at 10–13 in estimated truth terms. **So the gap is real, body-side, and about the same size however
     it is read.** An earlier draft of this lesson claimed the sensor diluted a 9 mg/dL body change to ~7 and so
     explained the null levers — that was wrong: the amplification is similar on both sides, so a body change
     propagates to the CGM comparison roughly intact. The nulls are genuine nulls.
     Always split this statistic by sensor family: the twins' G7 share differs from the donors', and G7 amplifies
     about three times as much as G6 on one draw.
   - **The sharpest form: the deficit is in the fall / rise RATIO, which is invariant to every lever tested.** Donors
     fall 57 on a rise of 64 — a ratio of **0.89**. Every twin arm sits at **0.70–0.78** whatever was changed:

     | | rise | fall | ratio |
     |---|---|---|---|
     | donors | 64 | 57 | **0.89** |
     | ad3 | 63 / 61 | 47 / 43 | 0.75 / 0.70 |
     | κ 1.8 | 58 | 45 | 0.78 |
     | p2 0.018 | 61 | 46 | 0.75 |
     | `meal_k` 1.35 | 63 | 48 | 0.76 |
     | Vmax × 1.2 / × 1.35 | 68 / 71 | 49 / 51 | 0.72 / 0.72 |
     | A10c wave, 180 min | 64 | 46 | 0.72 |
     | `meal_slow` 0.30 | 57 | 43 | 0.75 |

     The energy ceiling (the lever L 512 names for the rise, and the only one that moves the fall at all) scales BOTH
     limbs, so it raises the rise past the donors' (68 / 71 against 64) and the 3-h change with it (33 / 34 against 28)
     while the ratio stays at 0.72. `meal_k` does nothing because the ceiling is rate-limiting for a normal meal, as
     L 512 already said — that run should not have been made.
     **So the missing mechanism must break the ratio: more fall for the SAME rise.** Appearance scale, emptying speed,
     uptake's glucose-dependence, insulin-action timing, post-meal sensitivity and dose are all ratio-preserving, which
     is why six families of lever each read as null. A ratio-breaking term has to act asymmetrically in TIME around
     the peak and not be mean-preserving (A12b is, so Loop doses against its baseline and it nets out). Nothing in the
     model does that. **Read this ratio, not the fall, when testing the next candidate.**
   - **Candidate physiology considered and set aside analytically, so it is not re-derived:** a meal-induced reduction
     in hepatic output confined to the post-peak window would break the ratio, and the incretin route (GLP-1 / GIP
     suppressing glucagon, peaking 60–90 min after the meal) has the right timing. But it points the WRONG way for
     T1D: post-meal glucagon is inappropriately HIGH in T1D (lost alpha-cell suppression), and with subcutaneous
     insulin there is no portal insulin gradient, so the donors should have LESS post-meal hepatic suppression than a
     non-diabetic, not more. The same objection rules out a portal-signal term. So the ratio-breaking mechanism is
     **not** identified, and the search should start from what is measurable rather than from a named hormone: the
     donors' own fall / rise ratio by meal size, time of day, bolus timing relative to the meal, and insulin type
     (the per-donor models differ, L 445's cohort). **Measured (`resid_tools/ratio_by.py`, 33,138 donor meals ≥ 20 g
     with a rise ≥ 20 mg/dL, 190 donors): the ratio is a DOSING-TIMING statistic as much as a physiological one.**

     | bolus offset from the entry | n | rise | fall | ratio |
     |---|---|---|---|---|
     | 20–60 min BEFORE | 1,477 | 63 | 59 | **0.90** |
     | 5–20 before | 906 | 66 | 59 | 0.85 |
     | at the meal (± 5) | 24,554 | 69 | 57 | 0.79 |
     | 5–20 after | 2,078 | 80 | 60 | 0.74 |
     | 20–60 after | 2,976 | 97 | 65 | 0.68 |
     | no bolus within an hour | 1,141 | — | — | **0.62** |

     Pre-bolusing raises the ratio to 0.90 and late or absent bolusing drops it to 0.62–0.68 — a spread of 0.28, which
     dwarfs the twins' 0.11–0.19 deficit. Meal size matters too (0.82 at 20–35 g falling to 0.64 above 75 g); the clock
     hour does not (0.76–0.79 throughout).
     **So before any mechanism is built, the twins' bolus-timing and meal-size distributions must be compared with the
     donors' and the ratio read WITHIN those strata.** A twin population that boluses later or eats larger meals than
     its donors would show this whole deficit with no physiological difference at all — and F3 draws bolus timing from
     each donor's measured lead, so the test is whether that reproduction is faithful in the tail, not on average.
     **Method note:** 0.89 is the ratio OF MEDIANS (57 / 64) while the per-meal median ratio here is 0.78 on the same
     donors. Both are valid, they are not the same number, and the twin comparison must use whichever is quoted —
     mixing them would invent or hide a gap.
   - **Stratified (`resid_tools/ratio_twin.py`): the gap is roughly 60% physiology and 40% a behaviour-reproduction
     defect, and the defect is specific.** Bolus-timing shares, twins against donors:

     | | pre (−60, −5] | at (−5, 5] | late (5, 60] | **none within an hour** |
     |---|---|---|---|---|
     | donors | 0.07 | **0.74** | 0.15 | 0.03 |
     | twins | 0.06 / 0.07 | 0.61 / 0.59 | 0.19 / 0.17 | 0.055 (corrected) |

     Meal size matches (34 / 33 g against 35), so size is not involved. Within the dominant "at the meal" stratum the
     twins read 0.71 / 0.67 against the donors' 0.79 — **a residual gap of about 0.08–0.12.**
   - **The composition explanation was a detection artifact, and checking it reversed the split**
     (`resid_tools/bol_check.py`). A delivered-stream threshold (> max(0.2 U, 4× basal) in a minute) said 11–13% of
     the twins' meals ≥ 20 g had no bolus; `bolus_requests`, which records user boluses directly, says **5–6%**
     against the donors' 3%. So the threshold over-counted by about two-fold by missing small boluses. With the
     corrected share the composition contributes (0.055 − 0.03) × (0.79 − 0.62) ≈ **0.004 of the pooled 0.11–0.16 gap,
     about 3% — not the 40% an earlier draft of this lesson claimed.** The within-stratum 0.08–0.12 is essentially the
     whole deficit, so **the post-meal ratio gap IS physiology**, and a ratio-breaking mechanism is genuinely needed.
     **Trap:** never detect boluses in a sim run from the delivered stream by threshold — basal, small boluses and
     pump quantisation make it unreliable. Use `truth["bolus_requests"]` (f > 0 is a ratio of Loop's recommendation,
     f ≤ −0.05 absolute units).
   - **How big the gap really is, and the one thing that cannot be settled from our data.** The sensor amplifies the
     two limbs VERY unequally: on the twins, rise CGM 64 / 61 against truth 59.8 / 56.9 (+7%), fall CGM 48 / 45
     against truth 37.9 / 34.2 (+27 / +32%). So the sensor ADDS 0.12–0.14 to the ratio (truth 0.63 / 0.60 → CGM
     0.75 / 0.74), and because G7 lengthens its lag ×1.5 while glucose falls (D1), the amplification GROWS with fall
     rate. The donors fall steeper, so their sensor adds more than 0.12, putting their TRUE ratio below 0.77 against
     the twins' 0.63 — a true gap of under 0.14 and plausibly nearer 0.06–0.11, against the 0.14 the CGM comparison
     shows. **The CGM comparison therefore exaggerates this gap by an unknown amount, and it cannot be pinned down
     without donor truth, which does not exist.** Quote the gap as 0.08–0.12 at the meal with that caveat attached;
     do not size a mechanism to the CGM number.

577. **TDD, not bg_mean, is the diagnostic for a core sensitivity error: `resid_m` absorbs core level errors.**
   `si_norm` is a deliberate cohort-wide 8% cut in sensitivity (L 468, 516: the yardstick averages over the donor's
   real life, so the life modulators should average 1 around it, and 0.92 reproduces the level they held while
   disabled) — about a third of L 575's potency gap, and deliberate. Raising it to 1.0 improves TDD and TIR on all
   three draws (the first confirmation that the potency deficit and the twins' standing 5–8% insulin surplus, L 445–456,
   share one cause) but drops the level, because `resid_m` was fitted at 0.92. Three rounds of `lvl_resid.py`
   (converging to twin–donor mean ρ 0.99) restore it:

   | | donors | ad3 (0.92) | 0.96 + refit | 1.0 + refit |
   |---|---|---|---|---|
   | mean score | — | 0.385 | **0.373** | **0.372** |
   | bg_mean gap | — | 0.092 / 0.263 / 0.076 | **0.055 / 0.090 / 0.031** | 0.072 / 0.073 / 0.052 |
   | tir gap | — | 0.208 / 0.112 / 0.309 | **0.057 / 0.070 / 0.173** | 0.072 / 0.070 / 0.149 |
   | tdd gap | — | **0.169 / 0.262 / 0.201** | 0.115 / 0.255 / 0.237 | 0.202 / 0.290 / 0.209 |
   | t70 | 1.599 | **1.72 / 1.90 / 1.49** | 2.14 / 2.17 / 1.82 | 2.14 / 2.11 / 1.84 |
   | t70 edit-response ratio | 1.0 | 3.32 | — | **2.09** |

   - **The architecture.** `resid_m` is fitted per person to the donor's glucose level, so it absorbs whatever the
     core gets wrong about level — including a core sensitivity error. The 8% returned to the core came straight back
     out as residual drive. So a potency deficit does not show in the level statistics; it shows in **TDD**. Read
     `resid_m`'s size as a measure of what the core is missing.
   - **And `resid_m` does not scale with insulin, so it damps the response to a settings edit.** Carrying the 8% in
     the core gives the **least damped change response of any arm measured** (t70 ratio 2.09 against ad3's 3.32, mean
     ratio back to 1.97) while ad2 / ad3's residual-heavy form keeps the better control-level contrasts. The core
     carries how MUCH a person responds; `resid_m` sharpens WHO does.
   - **PETE'S CALL, and tuning will not settle it:** the trade is roughly linear, so 0.96 does not dominate (mean
     score 0.373 against 1.0's 0.372). **1.0 is the principled end** — the only value with no unexplained cohort-wide
     cut, and `si_norm` exists only to stand in for life modulators that are OFF in this reference; if they are ever
     switched on it should be 1.0 by construction. All three are one flag and one template apart, so keeping two arms
     for the two uses (L 542) costs a template file.

580. **An adopted default that could not be switched off, and the session's gain re-stated on three draws.** Checking
   that sd3 was still recoverable (it is asserted in the overlay and in L 556) found that **`--disable ex_cap_fit` was
   a silent no-op**: the trait defaults True since 2026-11-01 while `world.py` had a set-True-only branch, so there
   was no path to False and the "sd3 reversal" still ran with the session cap on, scoring 0.350 instead of 0.370.
   Fixed to honour an explicit False; the reversal now reproduces sd3 bit-for-bit on draw 1. The other three adopted
   defaults (`resid_diurnal`, `ppr_a`, `ex_surge_mets`) are floats with an `else` default and revert correctly —
   `ex_cap_fit` was the only boolean and the only broken one. **When adopting a boolean default, check the revert path
   runs, not just that the flag exists.**
   - **The completed comparison** (sd3 had never been run on draw 3, which was introduced mid-session):

     | | d1 (1000) | d2 (5000) | d3 (9000) | mean |
     |---|---|---|---|---|
     | sd3 | 0.370 | 0.454 | 0.420 | 0.415 |
     | **ad3** | **0.321** | **0.425** | **0.410** | **0.385** |
     | gain | 0.049 | 0.029 | **0.010** | 0.030 |
     | tier-1 gain | 0.135 | 0.110 | 0.075 | — |

     ad3 is better on all three draws, **but the margin shrinks from the development draw to the fresh one: 0.049 →
     0.029 → 0.010.** That is L 567's draw-1 effect visible in the session's own result, so quote the out-of-sample
     gain as **~0.010–0.029, not 0.049**. Tier 1 holds up far better than the aggregate (0.075 on the fresh draw),
     which is the more meaningful claim: the rows that carry physiological meaning improved, the weighted total much
     less than draw 1 suggested.
   - **Decomposed on the fresh draw, the two kinds of change behave completely differently** (all three runs already
     existed; no new compute):

     | draw 3 (seed0 9000, never used for development) | score | tier 1 |
     |---|---|---|
     | sd3 | 0.420 | 0.236 |
     | + C4 keying fix + `ppr_a` 0.6 (= ad2) | **0.430** | **0.154** |
     | + `resid_diurnal` 0.9 (= ad3) | **0.410** | 0.161 |

     The two SOUNDNESS adoptions — C4 keyed to absolute METs with the session cap, and A12b at its own target — cost
     **0.010 of weighted score** on a draw they were never tuned on, while cutting **tier 1 from 0.236 to 0.154**.
     The one DISTRIBUTIONAL adoption (`resid_diurnal`) pays 0.020 of score and leaves tier 1 flat. So the whole
     aggregate gain on the fresh draw comes from the distributional fix, and the soundness adoptions buy tier-1
     accuracy at a small aggregate cost — exactly what L 556 and L 558 said they were doing, now confirmed
     out-of-sample rather than on the development draw. **That is the honest summary of 2026-11-01: the components
     are more correct and the weighted score is barely moved; only the distributional fix improved both.**
581. **The day-level AR(1) does not reach `ac1`: TDD's day-to-day persistence is not driven by the residual, which
   bounds L 568's distributional lesson.** The residual's day part was drawn independently per day, so nothing carried
   across days and TDD had no persistence (`ac1` −0.02 / −0.03 / −0.04 against the donors' +0.091, failing on both
   draws). `resid_day_ar` 0.35 makes it AR(1) — verified exactly variance-preserving (SD 1.009, lag-1 +0.356) — so
   only the dependence changes. The control reproduces ad3 exactly and the arm does change the traces (score 0.321 →
   0.326 on draw 1), but **`ac1` does not move at all: −0.022 → −0.022, −0.029 → −0.029, −0.044 → −0.044.**
   Score 0.326 / 0.421 / 0.407 against ad3's 0.321 / 0.425 / 0.410 — level on the mean (0.385 both), tier 1 marginally
   better on all three (0.105 / 0.287 / 0.156). Not adopted.
   - **Why, and the boundary it draws.** TDD's day-to-day variation is dominated by what the person eats and how Loop
     answers it, not by the residual's day level, whose amplitude is small beside that. So **a distributional fix only
     reaches a statistic the residual actually drives** — the diurnal fix worked because unexplained ICE dips ARE the
     residual's own signature (L 568), while `ac1` is a property of the eating-and-dosing loop. Before redistributing
     the residual at a target, check that the residual is what moves that target: `resid_meal` failed on the sign
     structure (L 568) and this one fails on attribution. The remaining route to `ac1` is day-to-day persistence in
     EATING (F1's meal sizes or F2's entry rates), which is a behaviour trait, not a residual property.
582. **The "principled package" (life modulators on + `si_norm` 1.0) does NOT fix `ac1` and scores worse than
   `si_norm` 1.0 alone: restoring day-to-day sensitivity VARIATION without persistence buys nothing for TDD.**
   Tested as L 581 specified — `day, stress, illness, menstrual` enabled, `si_norm` 1.0, three rounds of the level
   refit (converging to twin–donor mean ρ 0.98):

   | | donors | ad3 | `si_norm` 1.0 (lv3) | **package (lf3)** |
   |---|---|---|---|---|
   | score d1 / d2 / d3 | — | 0.321 / 0.425 / 0.410 | 0.333 / 0.373 / 0.409 | 0.341 / 0.402 / 0.416 |
   | **mean score** | — | 0.385 | **0.372** | 0.386 |
   | bg_mean gap | — | 0.092 / 0.263 / 0.076 | 0.072 / 0.073 / 0.052 | **0.015 / 0.094 / 0.019** |
   | tir gap | — | 0.208 / 0.112 / 0.309 | 0.072 / 0.070 / 0.149 | **0.074 / 0.035 / 0.230** |
   | tdd gap | — | **0.169 / 0.262 / 0.201** | 0.202 / 0.290 / 0.209 | 0.213 / 0.305 / 0.225 |
   | **ac1** | **+0.091** | −0.022 / −0.029 / −0.044 | — | −0.072 / −0.014 / −0.051 |
   | night_cv | 35.36 | 30.7 / 34.6 / 31.2 | — | 30.4 / 33.3 / 29.2 |

   - **`ac1` is unmoved**, which was the package's whole motivation. `day_rho` defaults to 0, so switching `day` on
     restores day-to-day sensitivity VARIATION but not its PERSISTENCE — flagged before the run, and confirmed. TDD
     persistence needs persistence, and the code comment on `day_rho` says the field's lag-1 of 0.4 "must come from
     named factors", so raising it would be fitting an unevidenced parameter to a target. **`ac1` stays open and its
     route is NOT this.**
   - **It gives the best glucose LEVEL of any arm** (bg_mean gaps 0.015 / 0.094 / 0.019 — essentially exact) and the
     best TIR on two draws, but costs TDD on all three and night_cv on two, and its mean score (0.386) is WORSE than
     `si_norm` 1.0 alone (0.372) and level with ad3 (0.385).
   - **So the "principled" configuration is not the better one.** Switching the modulators on costs score without the
     benefit it was run for. Pete's `si_norm` choice therefore stands exactly as L 577 and L 579 framed it — core
     versus residual, trade roughly linear — and the life modulators are a SEPARATE question with their own cost,
     not a reason to prefer 1.0. L 581's unification was wrong: the two items do not resolve together.
583. **`ac1` must be read against −0.086, not 0, and on that basis the twins sit exactly at the independent-day null
   while the donors carry a real +0.18 of persistence.** A lag-1 autocorrelation of 13–14 INDEPENDENT daily values has
   expectation **−0.086** (short-series bias), not zero, with SD 0.27 per block. The scored row is a median over ~200
   donor blocks, so its SE is ~0.019 and the medians are well determined — the row IS informative, contrary to a
   hypothesis I was about to record.

   | | `ac1` | vs the independent-day null (−0.086) |
   |---|---|---|
   | donors | **+0.091** | **+0.18** |
   | twins (ad3, three draws) | −0.022 / −0.029 / −0.044 | +0.06 / +0.06 / +0.04 |

   So the twins have essentially no day-to-day persistence, which is exactly what the model implies (the residual's
   day level is independent and `day_rho` is 0), and the donors have a real one. **The target is +0.18 in correlation
   units, not the 0.13 the raw difference suggests**, and a candidate must be read against −0.086 or it will look
   better than it is. This also explains why `resid_day_ar` 0.35 (L 581) should have shown up and did not: the day
   level does not drive TDD, so the persistence never reached the statistic.
   - **Where the persistence can come from, by what persists in the model:** illness episodes (1.5–15 days) and the
     menstrual cycle (21–38 days) both persist but are too rare or too slow to carry lag-1 within a 14-day window,
     and enabling them changed nothing (L 582). Site life (E5, a 3-day sawtooth in absorption) is already on and also
     changed nothing. So the model's existing multi-day structure is insufficient, and `day_rho` is unevidenced. The
     honest reading is that **`ac1` needs a named multi-day factor the model does not have**, and the code comment on
     `day_rho` says exactly that — the field's lag-1 of 0.4 "must come from named factors".
   - **And `intake_rho` is NOT the bug — it works, and delivers about half of what is needed**
     (`resid_tools/intake_ac.py`, measured directly on the twins' own daily totals):

     | lag-1 autocorrelation | measured | above the −0.086 null |
     |---|---|---|
     | twins' daily CARBS | +0.069 / +0.043 | **+0.155 / +0.129** |
     | twins' daily INSULIN | +0.020 / −0.042 | +0.106 / +0.044 |
     | donors' TDD row | +0.091 | **+0.177** |

     A true ρ of 0.29 on 13 days reads about 0.15 after the short-series bias, so the carb figure confirms
     `intake_rho` (Levitsky 2017) is doing its job.
   - **But intake persistence does NOT propagate to TDD, which corrects the reading above and closes the row.**
     `act_rho` 0.4 (L 584: day-to-day persistence of everyday activity, Gaussian copula keeping the gamma marginal
     exactly, aimed at need via C2's 600-min delayed sensitivity) raised CARB persistence by +0.04 on both draws
     (+0.069 / +0.043 → +0.108 / +0.073) — activity drives the intake budget, so that coupling is real — and produced
     **no systematic change in insulin persistence** (+0.020 / −0.042 → −0.034 / −0.008) or in `ac1`
     (−0.022 / −0.029 / −0.044 → −0.061 / −0.012 / −0.037). Score level on the mean (0.385 both).
     So a +0.04 rise in carb persistence buys nothing in TDD, and the earlier inference that `intake_rho` supplies
     "about half" the donors' persistence was wrong — it supplies the carb persistence, which does not reach the
     insulin total. Most likely TDD is dominated by components with no day-to-day structure at all (basal is roughly
     half of it), diluting any day-level driver below detection in a 13-day block.
   - **The donors' persistence is in BOTH limbs, and their BASAL carries the most of it**
     (`resid_tools/tdd_decomp.py`, 204 donors, a median 128 days each — long enough that the short-series bias is
     negligible):

     | donors' daily insulin | share of TDD | day-to-day CV | lag-1 autocorr |
     |---|---|---|---|
     | basal | 0.37 | **0.230** | **+0.303** |
     | bolus | 0.63 | 0.348 | +0.265 |
     | total | — | — | +0.251 |

     So day-to-day persistence is not a meal phenomenon the twins are missing: the donors' **basal** varies with a CV
     of 0.23 and persists at +0.30, and it is 37% of their TDD. (Their delivered basal is Loop-modulated, so part of
     that variation is the controller answering glucose rather than need — which is itself reproducible, since the
     twins run the same controller.) **The four null twin-side mechanisms all acted on meals, activity or the
     residual; none of them touched basal.**
   - **Verdict on `ac1`: not reachable through the day-level drivers tried, and the next step is the basal split.**
     Four mechanisms null (the residual's day level, L 581; the life modulators with B3's own AR(1), L 582; everyday
     activity, above; and `intake_rho`, which moves carbs but not insulin). The measurement that would close it is the
     twins' own basal/bolus decomposition against the table above — their basal CV and its lag-1 — which needs the
     delivery split from `trace.json` or the plant stream, NOT a threshold on `truth["delivered"]` (L 575's trap).
     If the twins' basal CV is far below 0.23, that is the defect and it is a named one.
585. **`ac1`'s target was measured over 128-day records and is three times too large; the part a fixed-settings twin
   could reproduce is +0.118, the twins already carry +0.064 of it, and the remaining gap is in the bolus limb.**
   L 584's basal/bolus table (+0.303 / +0.265 / +0.251) is a **long-record** lag-1: it contains the drift between
   13-day blocks — settings eras, seasonal need — which a 14-day twin neither can nor should reproduce. Measured like
   for like, within 13-day blocks (`resid_tools/tdd_blocks.py`, 205 donors, a median 9 blocks each):

   | donors' daily insulin | long record | within 13 days | drift removed |
   |---|---|---|---|
   | basal | +0.305 | **+0.075** | +0.115 |
   | bolus | +0.265 | **+0.066** | +0.084 |
   | total | +0.253 | **+0.085** | +0.104 |

   The within-block total (+0.085) is the scored row's donor value (+0.091), which confirms the score was always
   measuring within-block and that **three quarters of what I decomposed was drift**. L 584's qualitative reading
   survives (the persistence is in both limbs, about equally); its sizes do not.
   - **Half of what remains is the donors' SETTINGS, not their bodies.** A basal or ISF edit persists by construction
     — every day after it shares the new level — and an override lasting days does the same. Pooled over
     block-demeaned adjacent day pairs (`resid_tools/tdd_clean_ac.py`; demeaning inside a 13-day block puts this
     estimator's null at about −0.083 too), split by whether either day carries a settings change or >30 min of
     override:

     | limb | all pairs | clean pairs | edit / override pairs |
     |---|---|---|---|
     | basal | +0.111 above null | **+0.063** | +0.189 |
     | bolus | +0.177 | **+0.166** | +0.191 |
     | total | +0.139 | **+0.118** | +0.169 |

     The **basal** limb's persistence is three times smaller on clean days: it is mostly the schedule changing, which
     is why no body mechanism reached it. The **bolus** limb is untouched by the cut, so it is genuine. **The honest
     target for a twin holding one era and running no overrides is +0.118, against the +0.177 recorded in L 583.**
   - **The genuine part is day-level glucose, and the twins already carry 60% of it.** It is not entered carbs
     (donors' daily carbs persist at only +0.066 above null within a block, while their bolus persists at +0.166 —
     the twins have that inversion the other way round, carbs +0.155 and insulin +0.106). It shows instead as a day
     that runs high being followed by a day that runs high: donors' daily mean glucose **+0.168** above null on clean
     days, twins **+0.105** (ad3) and +0.094 (dr2). Remaining gap about +0.06.
   - **And no sensitivity-amplitude arm can close it, because the transmission is capped.** `day_rho` 0.45 on B3's
     intrinsic day factor (`day_sd` 0.08, the 6–15% repeat-clamp evidence) scored level with ad3 (0.338 / 0.387 /
     0.427 against 0.321 / 0.425 / 0.410, mean 0.384 vs 0.385) and moved twin basal persistence by +0.031 / −0.018.
     The chain, measured on the twins' own `truth` (scratchpad `trans.py`): the day factor is about half the variance
     of the daily-mean SI series, so a ρ of 0.45 realizes a lag-1 of +0.051 there; that series reaches delivered
     insulin at **r −0.32**, i.e. 10% of variance. A day-level sensitivity driver can therefore contribute at most
     about **+0.02** of delivered-insulin persistence whatever ρ is — below the +0.05 gap. Reaching it by amplitude
     would need a day-to-day SI CV near 25%, far outside the clamp evidence.
   - **Verdict: `ac1` is closed as a body target.** Five mechanisms null (residual day level L 581, life modulators
     L 582, `act_rho` and `intake_rho` L 584, `day_rho` here); the target is a third of what was recorded; two thirds
     of the reproducible part is already carried; and the obvious lever's ceiling is below the remainder. The row
     stays on the scorecard as a known limit, not a defect to chase. `day_rho` stays 0 (unevidenced), `act_rho` 0.

586. **Measure a donor statistic the same way on both sides, or it will invent a defect: five times in one thread a
   measurement of mine, not the model, was the thing that was wrong.** Chasing the L 585 question — which scored statistics
   the donors' settings contaminate — produced one real negative and one lesson about measurement.
   - **Settings contamination does NOT explain the other failing rows.** `resid_tools/clean_blocks.py` dates every
     block in `real_pilot_blocks.csv` by replaying `real_stats`' walk and flags edit days and override hours. A
     clean-versus-contaminated median split looked dramatic (`acf_zero_min` 45.0 clean against 40.0, −0.33 block IQR;
     `hurst_short`, `night_cv`, `med_nonzero`, `bg_cv` all past 0.15), **but within-donor every effect is |r| ≤ 0.10**
     — the split was comparing different people, since the donors who edit and override are not the same donors. Only
     override HOURS carry anything, weakly: v_sd +0.10, t70 +0.09, lows/day +0.08, zero_frac +0.08 (overrides get used
     in weeks with more lows, plausibly reacting to them). So **retargeting the scorecard to clean blocks is not
     justified**, and `ac1`'s basal limb stays the one place settings matter, where the effect is within-person and
     structural — a level change persists by construction, which a block-median split cannot see.
   - **Then the override thread, and the three errors in order.** (1) Counting `truth["sent_overrides"]` against the
     donors' full record gave a twin median of 0.0 against 6.0: **that field is the REACTIVE class only**
     (world.py:728). The planned windows reach the controller through `loopeval_io._override_windows`, which writes
     `beh.overrides` into the twin's own synthetic `therapy.json` — the same field the donor measurement reads.
     (2) Dividing a donor's window count by the span of their override RECORDS instead of their export span inflated
     the donor rate by ~1.5× for anyone whose overrides cluster in part of the record. (3) Taking the donors'
     "never override" share over their whole ~128-day record (19%) and comparing it with a 14-day twin (38%) is the
     L 585 error again — over 14-day blocks the donors' share is 42%.
   - **(4) And a median over per-person medians that folded in the people with NO window as length 0** — 43 of 112
     twins — which read 41 min where the correct figure is 72. Four errors, one family: both sides of a comparison
     must be built the same way, over the same window length, with the same denominator and the same empty handling.
   - **Measured properly, blocked to 14 days, the rate is right and the length is 9% short, not 60%:**

     | per 14 days | donors (1791 blocks) | twins (ad3) |
     |---|---|---|
     | all windows | median 2.0, mean 12.0 | median 3.0, mean 8.9 |
     | windows > 30 min | 1.0, mean 8.4 | 2.0, mean 7.1 |
     | override hours | 2.0, mean **26.0** | 3.3, mean **14.0** |
     | median window length | 65 min all / **79 min over >= 5 min** | **72 min** |
     | blocks with no override at all | 42% | 38% |

     Counts, hours at the median and the zero share all match or slightly exceed the donors — the trait is already the
     donor's own (18% of templates have all three class rates zero against the donors' 19%, rate median 5.0 per 14 d
     against 3.9). Two real gaps remain. **Length, by 9%**: the right donor figure is the one over windows the model
     could produce, since `_override` clips at 15 min and can never emit a sub-5-min record — 79 min, against the
     twins' 72. **And the long tail**: mean override hours 14.0 against 26.0, with 8% of donor windows over 4 h.
     (`_override_windows` also clips 15% of twin windows at a following window's start, halving them to 31 min from 68
     — that one is faithful to Loop, where a new override replaces the running one, and is not a defect.)
   - **The fix that pays is the comparability one, not the spread.** Dropping sub-5-min records from the per-class
     duration fit lifts `ov_less_h` from 1.42 to 1.88 h, and that alone (`ov0`) scores **0.332 / 0.394 / 0.391**
     against ad3's 0.321 / 0.425 / 0.410 — better on both fresh draws, worse only on draw 1, mean **0.372 against
     0.385**. The gain lands where the mechanism predicts: more time at reduced needs, so Loop commands less —
     bg_mean 0.263 -> 0.119 and TDD 0.262 -> 0.177 on draw 2. Realized length goes 72 -> 83 min against the donors' 79.
   - **(5) And one more, verifying the adoption: `trace.json`'s md5 is not an identity check.** Two identical
     invocations of the same frozen code give byte-different `trace.json` — key order and float formatting — with
     every section's content and the whole trajectory identical. Compare `truth.pkl`'s `truth.bg`, which is bit-stable
     and also invariant to `--n` and `--par` (each person is drawn and seeded from `seed0 + i` alone). On that
     instrument the reversal is exact: the new default with the new templates reproduces `ov0` to 0.00e+00 on true BG.
   - **`ov_dur_own` (each class's own log-duration SD, 0.70-0.78, instead of the fixed 0.6) is score-neutral**:
     0.324 / 0.391 / 0.408, mean 0.374 against `ov0`'s 0.372. It is better explained, but it moves the share of twins
     with no window at all from 42% to 27% on draw 2 against the donors' 42%, so it is not free. Judge it on the
     natural experiments.

587. **The person already sees what the controller shows, and the obvious next use of it — displayed IOB as a brake on
   correcting — is contradicted by the donors.** (Pete asked whether the behaviour model should have visibility of the
   forecast or IOB a controller presents.)
   - **What it already sees.** `Behavior.minute(m, reading, state)` is handed `state["iob"]` and `state["rec_bolus"]`.
     IOB is used in the proactive snack, which projects `cgm + 30 * trend − ISF * IOB` — a one-step forecast built from
     what Loop displays. Loop's recommendation scales every meal bolus (`bolus_requests` is a ratio of it) and gates
     corrections under `corr_rec_gate`. So the identified display channels are in.
   - **Where there is no term at all: the correction decision.** It fires on `cgm > corr_thr`, trend, a refractory
     `corr_wait` and the person's own `p_correct` — nothing about IOB. The prior worth testing is anti-stacking: a user
     who sees 4 U on board and a forecast coming down withholds. That prior also predicts relief for two documented
     limits, the twins' 5–8% insulin surplus and their excess lows.
   - **Measured, it is false** (`resid_tools/corr_vs_iob.py`). Manual-correction hazard by IOB tercile, compared inside
     a cell of (donor, glucose band, 2-h mean glucose tercile, trend sign), away from meals and from any recent manual
     bolus:

     | controls | 150–180 | 180–220 | 220–300 | paired |
     |---|---|---|---|---|
     | ≥ 60 min since last manual bolus | 4.1× | 4.5× | 6.0× | p 5e-60 |
     | + waking 08–22, ≥ 180 min since | 1.8× | 5.5× | 3.0× | p 9e-24, +0.73 corrections/day |

     At matched glucose, trajectory and time of day the donors correct **2–5× MORE** with insulin on board, not less.
     Adding an IOB brake would move the model away from the data; adding the amplifier the data shows would raise a TDD
     that is already 5–8% too high. The model's current silence sits between the two.
   - **Why the observational test cannot settle it, and what that implies.** IOB is endogenous: at the same glucose and
     the same 2-h history, more IOB means the controller has been dosing harder, which marks unannounced food or a
     stubborn high — exactly the occasions a person notices and tops up. So in donor data IOB is a proxy for an active
     situation, and its sign is dominated by that, not by what the display does to the decision. **A display effect is
     only identifiable where the displayed quantity is the thing being responded to**, which is the recommendation
     (accepted as a fraction) — and that channel is already modelled. A forecast term would face the same problem:
     Loop's eventual-BG is a function of the same glucose and insulin the behaviour already reads, so fitting a
     response to it from donor data would re-fit the trajectory, not the display.
   - **So: no new IOB or forecast term in the correction limb on this evidence.** What would settle it is data where
     the display varies independently of the situation — a controller change that alters what is shown without altering
     the dosing, or a donor's own before/after at a display change.

588. **The twins' low-side eating carries the donors' carbohydrate but in finer grain, and the one low-side size never
   fitted to the donor is the proactive snack.** Reached from the post-meal fall / rise ratio: it tracks bolus timing
   over a 0.28 spread (L 575), so the twins' timing MIX could reproduce the whole 0.11–0.19 deficit with identical
   physiology. Four measurements, each narrowing it, and two of them wrong first.
   - **The timing mix matches.** On the donors' own strata (`ratio_by.py` counts automatic boluses too, so the twin
     side must — which rules out `bolus_requests`, the person's requests only; boluses come from `trace.json`'s tagged
     `delivery[]`, never a threshold on `truth["delivered"]`): at-the-meal share 0.77 / 0.72 against 0.74, pre 0.03
     against 0.07, late 0.10 / 0.09 against 0.15. Within every stratum the twins still sit below the donors (at the
     meal 0.74 / 0.68 against 0.79), which is L 575's residual, so the ratio is not a timing artefact.
   - **But "no bolus within ±60 min of a ≥ 20 g meal" is 0.10 / 0.16 against the donors' 0.03** — and that stratum has
     the donors' lowest ratio (0.62), so it is a genuine composition term. Of the twins' meals that requested a bolus
     and received nothing (6%), **97% asked for Loop's recommendation at ratio 1.00 and 67% were entered below
     100 mg/dL** (49% below 80), against 17% / 5% for the delivered ones. Loop was right to give nothing: the carbs
     were covering a low. So the composition term is low-glucose eating, not a dosing fault.
   - **Exposure removed, the divergence is one band.** Carb entries per HOUR spent in each band — donors 0.084 /
     0.122 / 0.123 / 0.144 for < 80 / 80–120 / 120–180 / > 180, twins 0.189 / 0.133 / 0.123 / 0.111 and 0.255 / 0.163 /
     0.149 / 0.139. The donors' eagerness is nearly flat in glucose; the twins have a spike below 80 and match
     everywhere else. (Entries per day match overall, 3.04 / 3.62 against 3.29 — the band mix is what differs.)
   - **Two errors on the way, both the L 586 family.** A per-donor rate taken over only the donors with ≥ 10 low-glucose
     entries selected on the very quantity being compared and read 0.30/day where all 182 donors give 0.11. And
     comparing the twins' TRUE eating events with the donors' LABELLED pulses mixes granularities: the labeller merges
     acts, so it showed low-side eating "1.9–2.1× too frequent at half the size" where labelled-to-labelled gives
     **1.23× and 0.80×**. Compare labelled with labelled (`meals_labeled.csv` is the same labeller).
   - **What survives, like for like:** labelled pulses starting below 80 run 0.672 / 0.690 per hour below 80 against
     the donors' 0.548, at 24 / 26 g against 30 g, with the rescue share matching (0.37 / 0.40 against 0.34) and the
     carbohydrate per hour below 80 **identical** (16.1 / 17.9 against 16.4 g). The right amount, in finer grain.
   - **The lever is `pro_grams`, a fixed `lj(12, 0.4)` for everyone**, while `treat_grams` has always come from the
     donor (`rescue_size_med`). The donors' labelled non-rescue low-onset pulses are **31 g** (p25 28, p75 36); a
     twin's 12 g snack reads 24–26 g through the same labeller, so eaten grams per labelled gram at a low onset is
     **0.49** and the donor value corresponds to ~15 g eaten. `pro_g_own` sets it per person from the new template
     column `low_pro_g` (p50 15.3 g, p10 11.2, p90 21.1 — a spread where there was one constant).
   - **Result: the low side moves as predicted, and the carbohydrate is the cost.** `pro_g_own` (size only, 12 ->
     ~15 g) improves **tier 1 on all three draws** — 0.178 / 0.218 / 0.197 to 0.155 / 0.210 / 0.181 — with the low
     rows moving exactly where the mechanism says: draw 1 **t70 1.803 -> 1.597 against the donors' 1.599** (gap 0.139
     -> 0.040) and P(reach 54) 0.200 -> 0.217 against 0.212 (0.112 -> 0.056); draw 3 t54 gap 0.114 -> 0.074 and
     P(reach 54) 0.367 -> 0.261. **But it does not pay for itself**: carbohydrate per hour below 80 rises ~25%, so
     TDD goes 0.103 -> 0.230 and 0.239 -> 0.304, bg_mean with it, tier 2 degrades and the weighted score loses
     (0.359 / 0.394 / 0.411, mean 0.388 against 0.372). `pg0` reproduced `ov0` exactly, so the template column is
     inert with the switch off — a clean control.
   - **Where tier 2 pays, and it is coherent:** the dip-dynamics rows. On draw 3, `ice_dip_day` 1.052 -> 1.401,
     `ice_dip_day_share` 0.693 -> 0.801, `night_cv` 0.378 -> 0.529. A bigger low-side pulse amplifies a dip signature
     the twins ALREADY over-produce, so sizing alone trades the outcome rows for the dynamics rows.
   - **`pro_carb_fix` (stretch the refractory so grams per hour below 80 are conserved) does not bite**, and the
     reason names the real knob: the realized rate moved only 1.154 -> 1.091/h and the score got worse again
     (0.352 / 0.402 / 0.425, mean 0.393 against pg1's 0.388 and ov0's 0.372). At ~1 event per hour BELOW 80, with only
     ~1.2 h/day spent there, a 45 -> 56 min refractory almost never binds — **the rate is set by the firing CONDITION
     (`pro_onset`), not the refractory.**
   - **So the twins' low-side eating is too FREQUENT, not too small**, and the two measured donor quantities must be
     matched together: size from `low_pro_g` and rate via `pro_shift` on the onset (L 409 fitted that onset to the
     donors' lows, but to their ONSET distribution, not to their pulse RATE). Under test at −10 and −20 mg/dL. The
     weighted score has now rejected this direction twice while **tier 1, the outcome tier at weight 3, preferred it
     on all three draws**.
   - **`pro_onset` does not control the rate either, and lowering it is clearly bad.** −10 mg/dL: score 0.337 / 0.414,
     tier 1 0.193 / 0.289. −20: 0.401 / 0.433, tier 1 **0.352** / 0.343. The true rate fell only 1.154 -> 1.107 ->
     0.963 against the donors' 0.548, so a 20 mg/dL shift buys 17% of rate for a doubling of the tier-1 gap — it does
     not stop the eating, it delays it into a deeper low.
   - **Verdict and the one path left.** Four arms: size (tier 1 better on all three draws, tier 2 worse, score worse),
     refractory (no effect on rate), onset −10 and −20 (worse everywhere). None reaches the donors' 0.548 pulses/h
     below 80. Since neither the threshold nor the refractory sets the rate, what does is **how many events one low
     episode produces**: the proactive snack, the rescue at `treat_thr` on a 20-min gate, and the retreat at
     `p_retreat` 0.34 can all fire inside a single episode, and the twins' 2x rate per hour below 80 is about what
     two events per episode against the donors' one would give. That repeat-treatment path is the next lever and the
     only one not yet tried; it is also the one that would lower the rate WITHOUT delaying the first response, which
     is what wrecked pg3 and pg4.
   - **And the repeat-treatment lever is wrong too — the excess low-side eating is a SYMPTOM, not a cause.** Events
     per low episode (a run below 80 joined across gaps under 15 min; labelled pulses both sides,
     `resid_tools/per_episode.py`): donors mean 0.50, twins 0.62 / 0.64, with two-or-more events rare on both sides
     (0.01 against 0.02 / 0.03). So nothing fires repeatedly inside an episode. What differs is the share of episodes
     treated at all — the donors leave **51%** of their low episodes alone, the twins 40% — and that share follows
     from how long an episode lasts:

     | | low episodes / day | median duration | share of episodes treated |
     |---|---|---|---|
     | donors | 1.75 | **20 min** | 0.49 |
     | twins | 1.92 / 2.17 | **25 min** | 0.60 |

     Duration x1.25 against treated-share x1.23: the twins' lows last longer, so more of them cross a treatment
     condition. **This is the sub-basal recovery gap of L 559–560 seen from the eating side** (at a 60–70 nadir the
     twins rise +21 in 30 min against +26 and dwell 15 min against 10), which is blocked on evidence — a study that
     LOWERS glucose below basal at basal insulin in T1D (L 563).
   - **Nothing adopted.** `pro_g_own`, `pro_carb_fix` and `pro_shift` all stay off; `ov0` remains the reference. Two
     findings stand. The measurement: the twins' low-side eating carries the donors' carbohydrate per hour below 80 at
     1.23x the labelled pulse rate and 0.80x the size, the outcome rows respond to its granularity and the
     dip-dynamics rows respond the other way. And the redirection: **low-side eating is not a behaviour defect to
     fix — it is approximately right per low episode, and its excess is downstream of lows that run too long.** Do
     not spend further arms on the eating side; the lever is the body's recovery from a shallow low.

589. **A1c brain sparing does not shorten a shallow low either, and it is quantitatively in the same too-small class
   as A9 — which sizes the missing hepatic term at about 3x both.** L 588 traced the twins' excess low-side eating to
   episodes that run too long (median 25 min against the donors' 20), and `ge_spare` (A1c: insulin-independent uptake
   falling proportionally to glucose below `g_ii` 81 mg/dL, `f_ii` 1 mg/kg/min from Best 1981, the fall from
   Hovorka 2004's F01c) is the evidenced mechanism that should shorten one — the brain stops taking glucose, so the
   low recovers. It was flagged to Pete on a t70-vs-reach-54 trade (L 561) and **episode duration is the direct target
   it had never been measured against**.
   - **It does not move the target at all.** Median low-episode duration stays **25 min** on every arm, episodes per
     day 1.92 -> 1.83, events per episode 0.62 -> 0.61, share of episodes treated 0.40 -> 0.41, and the low-side eating
     rate is unchanged (1.051 -> 1.050 per hour below 80). On the ov0 base it also loses on score (0.339 / 0.386 /
     0.415, mean 0.380 against 0.372) — its L 561 gains were measured on ad3, whose t70 ov0 has since partly fixed.
   - **The arithmetic says why, and it is the useful part.** At G 65 the sparing is `f_ii x (1 − 65/81)` = 0.20
     mg/kg/min, about **3.7 mg/dL over 30 min** — the same order as the A9 counter-regulation bound of 2.4 mg/dL/30 min
     that L 559–560 rejected as too small. **Both named sub-basal mechanisms are now measured too small by the same
     margin**, and L 563's missing term (a glucose-dependent hepatic response below Gb, ~0.34 mg/kg/min at G 65) is
     about **3x** either of them. That is the number an evidence request should carry: not "something is missing" but
     "a term 3x the size of A1c sparing, at basal insulin, below basal glucose".
   - `ge_spare` stays off. The two sub-basal levers the model HAS are exhausted; the gap is one unimplemented term
     whose size is now bracketed from below by two independent mechanisms.

590. **`si_norm` 1.0 buys the change-response SIZE and spends the RANKING — the trade Pete reserved in L 577, now
   measured on the ov0 reference and in exactly the terms he framed it.** L 577 left it open as "the core carries how
   MUCH a person responds, `resid_m` sharpens WHO does", on the ad3 base. Re-run on ov0 with the level refit (two
   rounds), on the cohort and on the same 108 natural experiments as `ad3_s` and `ov0_s`:

   | | cohort score (3 draws) | tier 1 | edit response field/twin: mean · TIR · t70 | t70 rho |
   |---|---|---|---|---|
   | ov0 (reference) | 0.332 / 0.394 / 0.391, mean **0.372** | 0.178 / 0.218 / 0.197 | 2.32 · 1.82 · 3.61 | +0.22 |
   | `si_norm` 1.0 | 0.335 / 0.376 / 0.416, mean 0.376 | **0.134 / 0.201 / 0.176** | **1.84 · 1.37 · 2.54** | **−0.01** |

   - **Size: the least damped response of any arm.** The standing limit is that a settings change is damped to about
     half the field's mean response with lows 4–8x under; this takes the mean ratio 2.32 -> **1.84** and t70
     3.61 -> **2.54**, the closest to the field (1.0) yet measured, and TIR 1.82 -> 1.37. (The t54 ratio's CI is
     [−70.7, +85.2] — uninformative, and AGENTS.md says t < 54 change is too rare to rank candidates on.)
   - **Ranking: t70's across-event correlation collapses**, +0.22 -> −0.01, and the strategy pool's t70 rho 0.39 ->
     0.31. So the twins respond by about the right AMOUNT but no longer rank WHICH donor responds — which is the
     core-versus-residual trade stated precisely: `resid_m` is fitted per person and does not scale with insulin, so
     carrying the 8% in it sharpens who responds while carrying it in the core sizes how much.
   - **On the cohort it is level** (mean 0.376 against 0.372, inside the 0.04 draw scatter) with **tier 1 better on all
     three draws** and the glucose level nearly exact (bg_mean gap 0.076 -> 0.015 on draw 3, TIR 69.29 -> 71.34 against
     71.88 on draw 1), paid for in lows (t54 0.149 -> 0.259 on draw 3).
   - **CORRECTION, same session: there is no size-versus-ranking trade — I read a noise wobble as a collapse.** The
     t70 edit-response rho is one correlation at **n = 63**, where a single rho's SE is 0.13: +0.22 -> −0.01 is
     Fisher z 1.28, **p 0.20**, and the other two edit rhos do not move at all (TIR +0.15 -> +0.17, p 0.91; mean
     +0.31 -> +0.33, p 0.90). Meanwhile the well-powered ranking evidence — the per-person twin-donor correlations at
     **n = 112**, in each run's `twin.csv` — moves the OTHER way on every outcome row:

     | twin-donor rho | TIR | bg_mean | t70 | t54 | bg_cv |
     |---|---|---|---|---|---|
     | ov0 | 0.795 / 0.805 | 0.850 / 0.846 | 0.593 / 0.421 | 0.471 / 0.438 | 0.545 / 0.535 |
     | `si_norm` 1.0 | **0.813 / 0.838** | **0.882 / 0.890** | **0.671 / 0.492** | **0.520 / 0.555** | **0.610 / 0.609** |

     So `si_norm` 1.0 ranks WHICH donor a twin resembles better on every outcome, AND sizes the response closer to the
     field. L 577's framing — the core sizes how much, `resid_m` sharpens who — is not what the data show.
   - **The real trade is lows.** Against all of that, the low rows get worse: t70 1.803 -> 2.013 (donors 1.599) on
     draw 1 and 1.490 -> 1.728 on draw 3, t54 0.224 -> 0.264 and 0.149 -> 0.259 — the twins' t70 was already OVER the
     donors, so this is worse low-side fidelity, and it is why the weighted score reads level-to-slightly-worse.
   - **Still Pete's call** (he reserved it in L 577), but the basis of the reservation no longer holds, so it is now:
     better level, TIR, tier 1, per-person fidelity on every row, and the least damped change response — against worse
     low-side fidelity. Recommendation: adopt 1.0, since the low side is dominated by the unimplemented sub-basal
     hepatic term (L 589) rather than by `si_norm`, and 1.0 is the principled end of a parameter that only stands in
     for life modulators this reference disables.
   - **Method note:** quote an edit-response rho with its n. At n = 63 nothing smaller than about 0.26 is separable.

591. **The post-meal fall / rise ratio is NOT reachable through absorption SHAPE — the last named class on L 575's
   list, now eliminated by measurement and by a literature-sized implementation.** L 575 required a time-asymmetric,
   non-mean-preserving mechanism and ruled out every rate-like lever; this session also ruled out the bolus-timing mix
   (L 588). Gastric emptying SHAPE was the remaining candidate, and it had never been measured.
   - **The twins' pulses really are the wrong shape.** Labelled both sides at a matched 35 g
     (`resid_tools/pulse_shape.py`, decay phase = end − peak): the donors peak at **50 min** and decay for 60
     (decay/peak **1.21**, total 125); the twins peak at **37** and decay for 66 (**1.44**, total 120). They rise too
     early and trail 19% too long — exactly the asymmetry the ratio deficit implies.
   - **The model's tail was the wrong form.** The gut empties first-order from Qsto2, so a parcel trails off
     exponentially. Elashoff 1982 gives emptying as `exp(−(k·t)^beta)` with beta ~1.5–2, whose hazard is
     `beta·(k·t)^(beta−1)`: flatter start, sharper finish — the one shape that steepens the post-peak fall without
     lowering the peak. Implemented as `ge_beta` (default 1.0, which skips the branch and is bit-identical).
   - **The shape moves as designed and the RATIO DOES NOT FOLLOW.** decay/peak 1.44 -> 1.33 (beta 1.3) -> 1.25-1.29
     (beta 1.6), against the donors' 1.21; the fall / rise ratio goes **0.67 -> 0.67 -> 0.70** against the donors'
     0.89. Four arms (beta 1.3 / 1.6, with and without the mean kept) and the ratio never leaves 0.66–0.70.
   - **And it cannot be made score-neutral.** Score 0.332 -> 0.443 / 0.554 (speed-confounded) and 0.434 / 0.547
     (mean kept) on draw 1, with tier 1 0.178 -> 0.54. **Keeping the parcel's mean emptying time does not keep the
     glucose pulse's duration** — scaling k by `Gamma(1+1/beta)` holds the emptying mean, but the Weibull hazard still
     concentrates appearance earlier, so the labelled total falls 120 -> 112 -> 102 against the donors' 125. That is
     the same conserved-quantity trap as L 588's carb total, one level deeper: the quantity I conserved was not the
     one the statistic measures.
   - **Right-sizing what is left.** The ratio deficit is a post-peak fall of 52 against 57 mg/dL at a matched rise
     (68 against 69) — about **5 mg/dL**, with L 575's sensor caveat on top (the CGM amplifies a fall ~27% against a
     rise ~7%, so the truth-side gap is smaller still). Every named class is now eliminated: rate, timing mix,
     appearance shape, dose, Loop compensation, potency localisation. Either the residual 5 mg/dL is sensor and
     labeller artefact, or the mechanism is not in the meal pathway at all.
   - `ge_beta` stays at 1.0. The code and the measurement stay, since the pulse-shape gap is real and any future meal
     work should know the tail is the wrong form AND that fixing it does not pay here.

592. **The residual's DYNAMIC part was damping the change response and degrading per-person fidelity; the level-only
   residual is the new reference (rf2).** `resid_mult` scales only `resid_f` / `resid_b` / `resid_d` and leaves
   `resid_m` (the per-person level) alone, so `resid_mult` 0 is a level-only residual — the shape the role doc already
   recorded as responding better (f4: TIR field/twin 0.76 / 1.27 against sd3's 1.32 / 1.29 / 1.39).

   | | cohort score (3 draws) | tier 1 | edit response: mean · TIR · t70 | t70 rho |
   |---|---|---|---|---|
   | ov0 | 0.332 / 0.394 / 0.391, mean 0.372 | 0.178 / 0.218 / 0.197 | 2.35 · 1.74 · 3.51 | +0.22 |
   | `resid_mult` 0, no refit | 0.327 / 0.378 | 0.140 / 0.221 | 2.12 · **1.22** · 3.47 | +0.30 |
   | **rf2** (0, refitted) | 0.332 / 0.371 / 0.406, mean **0.370** | **0.135 / 0.209 / 0.178** | 2.28 · 1.69 · **2.17** | **+0.34** |

   - **The refit separated a real gain from an artefact, and both halves of that matter.** Unrefitted, the arm looked
     better on everything — but `resid_m` was fitted with the dynamics present, so removing them drops the glucose
     level (bg_mean gap 0.119 -> 0.242 on draw 2) and a model running low responds more to an insulin edit for trivial
     reasons. After the refit the **TIR gain vanishes** (1.22 -> 1.69, i.e. ov0's 1.74) — it WAS level drift — while
     the **t70 gain survives** (3.51 -> 2.17, the best of any arm, past `si_norm` 1.0's 2.55) with its ranking
     improving (+0.22 -> +0.34, also the best). `cb2` had already shown a refit can re-absorb these gains entirely
     (mean 2.76, worse than either lever alone), which is why the unrefitted number could not be trusted.
   - **And the component was not doing what it was adopted for.** The dynamic residual was taken on for per-person
     spread; removing it IMPROVES twin-donor rho on five of six outcome rows (TIR 0.795 -> 0.815 and 0.805 -> 0.830,
     bg_mean 0.850 -> 0.885 and 0.846 -> 0.896, t70 0.593 -> 0.631 and 0.421 -> 0.484, t54 0.471 -> 0.526,
     bg_cv 0.545 -> 0.616; only TDD is marginally worse), and it contributes almost nothing to the volatility rows it
     was meant to hold (bg_cv, sigma_disp, vol_cluster_60m all level without it).
   - **Costs, honestly:** TDD a little worse on every draw (41.2 -> 42.6 on draw 2), and draw 2 keeps a level drift the
     refit does not fully remove (148.2 against the donors' 151.9) with t70 2.12 against ov0's 1.97. Draws 1 and 3 are
     clean (draw 3's bg_mean gap 0.076 -> 0.018, nearly exact).
   - **Adopted** on the documented criteria: level on the weighted score, better tier 1 on all three draws, better
     per-person fidelity, substantially better change response on the metric change prediction is judged on (TIR and
     t < 70, Pete 2026-10-26), and one fewer active component — the model carries LESS unnamed dynamics, which is the
     direction the residual rule points. **The two prediction levers do not compose** (L 590's `si_norm` 1.0 plus this
     one gives mean 2.76), so `si_norm` remains a separate question, now against a reference whose t70 response is
     already 2.17.

593. **The twins' excess insulin is quantitatively explained, and `resid_m` was masking half of it.** With the
   level-only residual (L 592) `resid_m` is the ONLY residual term — a constant per-person glucose drive in mg/dL/h —
   so for the first time the insulin surplus decomposes. Converting each person's `resid_m` at their own fitted ISF
   (`resid_m` x 24 / `isf_true`, 168 templates):

   | | U/day |
   |---|---|
   | observed TDD excess (42.6 against the donors' 38.7) | **+3.9** |
   | masked by `resid_m`'s mean (−7.69 mg/dL/h, i.e. a glucose SINK) | **+3.0** |
   | underlying core excess | **about +6.9, or +18%** |
   | predicted by `si_norm` 0.92 — an 8% sensitivity cut on 38.7 U | **+3.1** |

   - **`resid_m` is not a small correction.** Its median is 0.00 but its mean is −7.69 mg/dL/h (sd 25, p10 −38.5,
     min −135.5): a heavy negative tail worth −3.00 U/day on average. A −38 mg/dL/h drive is ~920 mg/dL of glucose
     removed per day, which is no one's "unlogged load" — it is core error being absorbed, exactly as L 577 said
     qualitatively and now with a size.
   - **The negative tail is the tight-donor limit.** Split by the donor's own control, `resid_m` is 0.00 for the loose
     and middle thirds and **−4.47 mg/dL/h (−1.24 U/day) for the tight third**, with corr(donor TIR, `resid_m`) =
     −0.17. "Twins of tight-control donors run high" (L 445–456) is therefore not an unexplained limit but a measured
     one: the core runs them high and the residual buys it back as a glucose sink.
   - **And the arithmetic names the fix.** `si_norm` 0.92 is a deliberate cohort-wide 8% sensitivity cut; a body 8%
     less sensitive needs 8% more insulin, which on the donors' 38.7 U/day is **+3.1 U/day** — essentially the whole
     observed excess (+3.9). So the standing limit "twins need 5–8% more insulin than their donors" is not a mystery
     to be chased: it is the 8% cut, and `si_norm` 1.0 is its removal. L 577 found that 1.0 improves TDD on all three
     draws; this says why, and by how much.
   - **Which strengthens the `si_norm` case on grounds the L 590 measurements did not cover.** It is no longer only
     "better explained" plus a level-versus-lows trade: the parameter is arithmetically the right size for a documented
     defect. Against that, its cost is low-side fidelity, and the low side is dominated by the unimplemented sub-basal
     hepatic term (L 589). Recommendation unchanged and now quantitative: adopt 1.0.

594. **`acf_zero_min`, the fall / rise ratio and "slow falls / missing fast moves" are ONE defect — the twins' glucose
   reverses direction too slowly — and gastric-emptying SHAPE is the only lever that touches it.** `acf_zero_min` is
   the ACF of the 5-min INCREMENTS (`traits.py`: `_acf(steps, ...)`, "momentum crosses zero"), so it is the lag at
   which glucose MOMENTUM first turns negative: the donors reverse at **40 min**, the twins at **60** — momentum
   persists about 40% too long. Read that way it is not an isolated tier-3 sensor curiosity but the short-scale view
   of the same thing the post-meal ratio measures at the peak (L 575, 591) and the fast-fall tail measures after it.
   - **Measured across every arm this session, exactly one moved it:**

     | arm | `acf_zero_min` | gap |
     |---|---|---|
     | donors | 40 | — |
     | rf2 / ov0 / `resid_mult` 0 / `pro_g_own` | 60 | 1.59–1.73 |
     | `si_norm` 1.0 | 57.5 | 1.46 |
     | **`ge_beta` 1.3 / 1.6** | **55** | **1.22** |

     So the Elashoff emptying shape (L 591) closes about a quarter of the gap — and it is the ONLY lever found, which
     **corrects L 385–389's "no body lever moves it"**: those levers were everything except emptying shape.
   - **Why this matters more than the ratio did.** The ratio deficit is small in amplitude (a post-peak fall of 52
     against 57 mg/dL, ~5 mg/dL, and sensor-inflated), which is why L 591 left it artefact-bounded. The TIMESCALE
     deficit is large (+40%) and is not an amplitude artefact, so the defect is better stated as *reversal speed* than
     as *fall depth*. Three rows move together and should be read together, not chased separately.
   - **And the blocker is named.** The one lever that touches it is the one whose score penalty is prohibitive
     (`ge_beta` takes the score 0.332 -> 0.43–0.55, because concentrating appearance earlier also shortens the glucose
     pulse to 102 min against the donors' 125). So the open question is not "what moves `acf_zero_min`" — emptying
     shape does — but whether anything speeds glucose reversals WITHOUT compressing the meal pulse. A faster
     counter-regulation or glucose-effectiveness response would qualify and is where to look next; both are
     sub-basal terms, and both are currently measured too small (L 589).

595. **The gastric lag phase was genuinely missing, and it cannot fix the peak-timing gap, because that statistic is
   shift-invariant.** Every carb parcel had `delay = 0` (only protein glucose carried one, 90 min), so appearance began
   the instant food was eaten — a real omission against Siegel 1988's ~20–30 min lag for solids. `meal_lag` adds it,
   applied to the meal parcels only (not the rescue or exercise carbs, where delaying a low treatment would be wrong
   and unsafe). On an isolated 35 g parcel it behaves exactly as intended: peak 55 -> 65 -> 75 min at lag 0 / 10 / 20
   with the decay phase UNCHANGED at 111 and decay/peak 2.02 -> 1.71 -> 1.48 — the property `ge_beta` lacked.
   - **On the cohort it moves the labelled shape not at all.** peak **43 min and decay 67 for lag 0, 10 AND 20**,
     byte-for-byte the same, with decay/peak 1.44 -> 1.48 and the fall / rise ratio drifting the wrong way
     (0.63 -> 0.61 -> 0.59 against the donors' 0.89). Score level (0.334 / 0.362 and 0.330 / 0.367 against rf2's
     0.332 / 0.371), tier 1 a little better at lag 20 (0.127 / 0.142 against 0.135 / 0.209).
   - **Why, and it is the lesson: `peak_h` is measured from the LABELLER'S OWN detected onset, not from the carb
     entry.** A pure time shift moves the onset and the peak together, so peak-minus-onset is invariant to it. The
     statistic cannot see a lag, by construction — which also **corrects this lesson's own framing**: the twins'
     "peak at 37 against the donors' 50" is not a delay deficit, it is a difference in the RISE SHAPE after onset, and
     no lag can address it. I should have checked what the statistic was referenced to before building the component.
   - **A side observation worth keeping:** rf2 is already closer to the donors on pulse shape than ov0 was (peak 43
     against 37, total 128 against 120, donors 50 / 125) — the dynamic residual was adding fast motion that moved the
     labeller's onset detection, so dropping it (L 592) improved the meal shape as a by-product.
   - `meal_lag` stays at 0. The code and the evidence note stay, because the omission is real and a future meal model
     that measures appearance against the ENTRY (not the detected onset) will need it.

596. **A1b was one-sided, and extending it below basal fixes the t70 excess — the sub-basal gap was a missing code
   branch, not missing evidence.** `hep` is gated on `g > p.gb`, so the liver withheld glucose when high and never
   released extra when low; below basal the whole hepatic response fell to A9, whose magnitude the donors' low DEPTHS
   pin (`cr_max` walked 0.5 -> 0.137 across L 166/272/360/394, supplying ~2.6 mg/dL per 30 min). That is why L 589
   found both sub-basal mechanisms too small: the third was absent by construction. Glucose autoregulation of hepatic
   output is bidirectional in the literature (Cherrington/Moore: HGP rises as glucose falls, independent of hormones);
   only the above-basal direction is quantified, so symmetry is the modelling assumption — and it lands on the
   requirement, `sg_h` 0.0038 below Gb giving **0.386 mg/kg/min at G 65** against L 589's independently derived ~0.34.
   - **At half symmetry (`sg_h_lo` 0.0019) it closes the t70 limit:**

     | | t70 (donors 1.599) | TIR (71.88) | lows/day (1.00) | P(reach 54) (0.212) |
     |---|---|---|---|---|
     | rf2 | 1.764 / **2.119** | 72.15 / 71.25 | 1.000 / 1.250 | 0.195 / 0.194 |
     | `sg_h_lo` 0.0019 | **1.528 / 1.621** | 72.95 / 72.94 | 0.750 / 0.923 | 0.167 / 0.172 |

     Draw 2's t70 gap goes 0.325 -> **0.012**. The cost is the low COUNTS: `lows_per_day` and `P(reach 54)` were
     already at or under the donors and go further under, which is why the weighted score reads worse
     (0.354 / 0.360 against 0.332 / 0.371). Full symmetry (0.0038) overshoots further (t70 1.203 / 1.156).
   - **The diagnosis the arm sharpens:** at rf2 draw 1 the twins already have exactly the donors' NUMBER of lows
     (1.000) with too much TIME below 70 (1.764) — their lows last too long, which is the 25-against-20-min episode
     duration of L 588 seen on the scorecard. `sg_h_lo` shortens lows AND prevents some, because it acts on
     `(Gb − G)` and so is already working on the way down. A term acting only once low would shorten without
     preventing, but that is a different claim and needs its own evidence; symmetry is what the literature supports.
   - **Two of my hypotheses died here, both worth recording.** (1) Controller compensation does NOT explain why
     doubling the term did not double the recovery: insulin delivered in the 30 min after a nadir is unchanged
     (0.040 / 0.040 / 0.038 U). (2) The nadir-recovery statistic is **selection-confounded** — the intervention
     prevents the easy lows, so nadir counts fall 1874 -> 1607 and the surviving 60-70 nadirs are a harder,
     insulin-driven subset. A statistic conditioned on an event whose incidence the candidate changes cannot measure
     that candidate. Read the unconditional rows (t70, episode duration) instead.
   - **Not adopted** — the weighted score is worse and the low counts overshoot — but this is the first mechanism to
     move the t70 limit at all, it is a named component with a literature-supported form, and its magnitude was
     derived before the run rather than swept. It belongs with `si_norm` as a judgement about which row to spend.

597. **`resid_m`'s refit re-absorbs any change whose effect runs through the glucose LEVEL — which retracts L 593's
   recommendation and explains three dead gains at once.** Testing `si_norm` 1.0 together with `sg_h_lo` 0.0019,
   whose costs on the low counts have opposite signs and which act on different physiology (insulin need vs hepatic
   output):

   | | t70 (1.599) | lows/day (1.00) | P(reach 54) (0.212) | TDD (38.7) | score |
   |---|---|---|---|---|---|
   | rf2 | 1.764 / 2.119 | 1.000 / 1.250 | 0.195 / 0.194 | 41.9 / 42.6 | 0.332 / 0.371 |
   | `sg_h_lo` alone | 1.528 / 1.621 | 0.750 / 0.923 | 0.167 / 0.172 | 41.6 / 42.0 | 0.354 / 0.360 |
   | both | 1.279 / 1.509 | **0.750 / 0.917** | 0.176 / 0.174 | **42.1 / 43.0** | 0.350 / 0.358 |

   - **The costs did not cancel and TDD went the WRONG WAY.** `si_norm` 1.0 restored none of the low count (0.750,
     unchanged) and made TDD worse (41.6 -> 42.1, 42.0 -> 43.0) where L 593's arithmetic predicted −3.1 U/day.
   - **Because the level refit converts a sensitivity gain back into insulin.** With `si_norm` 1.0 the body needs less
     insulin for the same glucose, so `lvl_resid` raises `resid_m` to hold the donor's level — and covering that extra
     drive takes the insulin straight back. **L 593's +3.1 U/day is real only if `resid_m` is NOT refitted**, and a
     reference that fits `resid_m` to the donor's level cannot improve TDD through a cohort-wide sensitivity scalar.
     Recommendation retracted: `si_norm` 1.0 is not the fix for the insulin surplus.
   - **The general law, and this is its third sighting.** Any candidate whose effect runs through the mean glucose
     level is re-absorbed by the refit: `rs0`'s TIR-response gain (L 592, 1.22 -> 1.69 after refit), `cb2`'s whole
     response gain (mean 2.76, worse than either lever), and now `si_norm`'s TDD gain. What SURVIVES a refit is a
     change that acts on something other than the mean — `rf2`'s t70 response gain did (3.51 -> 2.17), because it
     changes the DYNAMICS the level fit does not see, and `sg_h_lo`'s t70 gain did, because it changes the shape of
     excursions below a threshold rather than the average.
     **Judge a candidate after the refit, and expect level-mediated effects to vanish.**
   - So the insulin surplus needs a mechanism that makes the twins need less insulin AT their donor's level — not a
     sensitivity scalar, which the refit neutralises by construction. The decomposition of L 593 stands as a
     measurement (`resid_m` masks 3.0 U/day of it, and its negative tail is the tight-donor limit); its proposed fix
     does not.

598. **Paired against its OWN donor, the insulin surplus is +1.4 to +1.7 U/day (3.5-4.4%), not the 10% a cohort
   median shows — and basal withholding is not the cause.** L 597 said the surplus needs a mechanism that lowers
   insulin need AT the donor's level, so I went looking for which limb carries it. Three measurement errors later,
   this is what survives.
   - **The matched number** (`twin.csv`, each twin against the donor it was built from, three draws): TDD paired diff
     **+1.40 / +1.40 / +1.67 U/day** with rho 0.913 / 0.791 / 0.877, against a paired bg_mean diff of
     −1.38 / +0.21 / +1.77 — i.e. the twins sit at their donors' glucose level and need 3.5-4.4% more insulin to do
     it. **The standing limit is documented as 5-8%; on the current reference, measured paired, it is 3.5-4.4%.**
   - **Basal withholding is NOT the defect.** Delivered basal as a share of each person's own SCHEDULED basal:
     donors median **0.74** (p25 0.59, p75 1.12), twins **0.73 / 0.68**. The twins' Loop suspends and reduces basal
     just as the donors' did.
   - **What I got wrong on the way, all one family.** (1) A limb-by-limb U/day table (basal 16.3 against 13.3, "the
     excess is 23% basal") compares **different populations** — 112 twins drawn from 168 templates against the 206
     donors with step tables — so it measures cohort composition, not the model. (2) Within that, "donors deliver 67%
     of schedule, twins 83%" was a **ratio of medians**; the median of per-person ratios is 0.74 against 0.73.
     (3) TDD first read 47 U/day because I divided a 14-day delivery stream by the 12-day scored window.
     **Use `twin.csv`'s paired diff for anything per-person; a cohort median mixes populations and cannot localise a
     per-person defect.**
   - So the surplus is modest, spread across limbs rather than concentrated in one, and coexists with a matched
     level — which is consistent with L 597 (no sensitivity scalar can fix it, because the level is held by the refit)
     and means the remaining work is worth less than the "5-8%" headline implied. Re-state the limit at 3.5-4.4%.

599. **The below-basal hepatic term must carry basal EGP's insulin suppression — unsuppressed it PREVENTS lows,
   suppressed it SHORTENS them.** L 596's `sg_h_lo` closed the t70 limit but cost the low counts (1.000 -> 0.750), and
   the reason was a flaw in my implementation rather than in the mechanism: hepatic glucose output is
   insulin-suppressed and the autoregulatory increase was not, so it acted at full strength on the way INTO a low
   while IOB was still high. It now carries the same factor basal EGP uses, `min(max(1 − sE·xE, 0), 1 + sE)`
   (`sg_h_lo_ins`, default on, inert while `sg_h_lo` is 0).

   | | lows/day (1.00) | t54 (0.190) | t70 (1.599) | score |
   |---|---|---|---|---|
   | rf2 | 1.000 / 1.250 | 0.124 / 0.232 | 1.764 / 2.119 | 0.332 / 0.371 |
   | unsuppressed (`hl19`) | 0.750 / 0.923 | 0.091 / 0.147 | 1.528 / 1.621 | 0.354 / 0.360 |
   | **suppressed (`hi19`)** | **0.833 / 1.042** | **0.181 / 0.166** | **1.319 / 1.586** | 0.354 / 0.373 |

   - **The mechanism check passes:** suppression recovers a third of the lost low count and nearly all of t54
     (0.181 against the donors' 0.190, where unsuppressed gave 0.091), i.e. the term stops intervening on the descent
     and acts at the nadir, where insulin has fallen. That is the behaviour the physiology implies, and it is a
     correctness fix regardless of whether `sg_h_lo` is ever switched on.
   - **It is still not an adoption, and the reason is draw-dependence worth noting.** On draw 2, where rf2 is poor
     (t70 gap 0.325), it is excellent (0.034). On draw 1, where rf2 is already near-perfect (t70 gap 0.086,
     lows/day exactly 1.000), any intervention overshoots (t70 1.319). So the candidate helps where the reference is
     weak and hurts where it is strong, which the weighted mean reads as level-to-worse. A smaller magnitude would fit
     both, but choosing it from these curves is tuning on the scorecard, not evidence.
   - **Adopted: the suppression itself** (`sg_h_lo_ins` default on). **Not adopted: `sg_h_lo`**, which stays 0 and
     remains the "which row do we spend" question for Pete — now with the term behaving as intended, so the question
     is cleaner: at half symmetry it trades ~0.17 of draw-1 t70 gap and ~0.16 of lows/day for ~0.29 of draw-2 t70 gap.

600. **The low-side defect, stated exactly: excursions below 80 last too long while penetrating to 70 at the right
   rate — so the missing mechanism must act during RECOVERY, not at the nadir, which rules out every
   (Gb − G)-proportional term including `sg_h_lo`.** The scored `lows_per_day` counts excursions below **70**
   (`validate.py`: `while vals[e] < 70`); `resid_tools/per_episode` counts runs below **80**. Reading both together
   separates how OFTEN the twins go low from how DEEP and how LONG:

   | | episodes/day < 80 | of those, reach 70 | median duration < 80 |
   |---|---|---|---|
   | donors | 1.75 | **57%** | **20 min** |
   | rf2 (reference) | 1.67 | **60%** | 25 min |
   | `sg_h_lo` 0.0019 unsupp. | 1.75 | 43% | 21 min |
   | `sg_h_lo` 0.0019 supp. | 1.58 | 47% | 22 min |
   | `sg_h_lo` 0.0038 supp. | 1.58 | 44% | 20 min |

   - **rf2 already matches the penetration rate** (60% against 57%) and the excursion count; its single low-side
     defect is DURATION, 25 min against 20. Every `sg_h_lo` variant fixes the duration (20-22 min) and breaks the
     penetration rate (43-47% against 57%), which is what the scored `lows_per_day` 1.000 -> 0.750 was reporting.
   - **Why, and it is a timing requirement not a magnitude one.** `hep_lo` is proportional to (Gb − G), so it is
     strongest exactly at the nadir: it LIFTS the nadir rather than shortening the tail. Insulin suppression (L 599)
     helps because it quiets the term on the descent, but it cannot stop it peaking at the bottom. **What is needed is
     a term that acts AFTER the nadir, during the climb** — which no glucose-proportional term can be, and which
     counter-regulation's own 15-min time constant (`cr_tau`) already has the shape of, but at a magnitude the depth
     fit pins (L 589, 596).
   - **So the low-side thread ends with a specification rather than a candidate**: shorten the recovery limb of an
     80-excursion without raising its nadir. That is the same time-asymmetry requirement L 575 wrote for the post-meal
     ratio and L 594 for reversal speed — three limits, one missing shape, now stated in three independent ways.
     A delayed (rate-of-change or time-since-nadir) hepatic or counter-regulatory response is the form to try; a
     level-proportional one is not, and this lesson is the reason to stop proposing them.

601. **An asymmetric counter-regulatory decay is the first low-side mechanism that improves the outcome rows without
   trading one for another — tier 1 better on BOTH draws, t54 nearly exact, the low-episode count preserved.** L 600
   specified the shape: shorten the recovery limb WITHOUT raising the nadir, which no (Gb − G)-proportional term can
   do. `self.cr` relaxed toward its target with a single time constant, so the counter-regulatory EGP effect faded as
   fast as it built. `cr_tau_off` gives the OFF limb its own constant — the glycogenolytic response outlasts the
   catecholamine / glucagon pulse that triggers it (clearance plus post-receptor effects run 20-60 min). Verified
   before running: on a V-shaped 90-62-90 excursion the peak `cr` is IDENTICAL at `cr_tau_off` 0 / 30 / 60 (0.3971 at
   min 47) while the climb-phase mean rises 0.2511 -> 0.3050 -> 0.3446.

   | | t54 (0.190) | t70 (1.599) | lows/day (1.00) | dwell < 70 (15) | tier 1 | score |
   |---|---|---|---|---|---|---|
   | rf2 | 0.124 / 0.232 | 1.764 / 2.119 | 1.000 / 1.250 | 20 min | 0.135 / 0.209 | 0.332 / 0.371 |
   | `cr_tau_off` 60 | **0.175 / 0.177** | **1.688 / 1.843** | 0.958 / 1.126 | **15 min** | **0.132 / 0.201** | 0.334 / 0.383 |

   - **t54's gap goes 0.146 -> 0.090 and 0.134 -> 0.038**, t70 improves on both draws, the low-episode count is
     preserved (2978 -> 2980 against every `sg_h_lo` variant's drop), and the nadir dwell under 70 matches the donors
     exactly. **Tier 1, weight 3, improves on both draws** — the first low-side candidate to do that.
   - **It works on a different window than I predicted.** The 80-excursion duration is UNCHANGED at 25 min, so
     L 600's stated target is untouched: `cr_g` is 65, so counter-regulation acts below ~70 and shortens the sub-70
     portion, not the 70-80 band. The L 600 specification should therefore read "shorten the time below 70", which
     this does, and the 70-80 band remains unaddressed.
   - **Cost:** tier 2/3 damage is draw-INCONSISTENT (ac1 +0.154 on draw 1 but −0.093 on draw 2; `between_day_frac`
     the reverse), i.e. mostly noise, with one consistent exception — `ice_dip_day_share` (+0.100, +0.116), the
     expected signature of counter-regulation persisting into the climb. The weighted score is level on draw 1 and
     worse on draw 2 (mean 0.359 against 0.352), so draw 3 decides it under the three-draw rule and is running.

602. **Of the outcome rows, only TDD is a real bias — t54, t70, lows/day and TIR have a draw-to-draw scatter LARGER
   than their gap to the donors, which is why six low-side candidates all failed the same way.** `cr_tau_off` 60 lost
   on draw 3 (score 0.424 against rf2's 0.406, tier 1 0.193 against 0.178) after winning tier 1 on draws 1 and 2, so
   it is rejected on the three-draw rule (mean 0.380 against 0.370). Looking at WHY turned up the structural point.
   The reference's own tier-1 rows across seed0 1000 / 5000 / 9000:

   | row | twin mean | bias vs donors | sd across draws | |
   |---|---|---|---|---|
   | t54 | 0.168 | −0.022 | **0.057** | scatter 2.6x the bias |
   | t70 | 1.798 | +0.199 | **0.306** | scatter 1.5x the bias |
   | lows / day | 1.042 | +0.042 | **0.191** | scatter 4.5x the bias |
   | TIR | 70.886 | −0.996 | **1.484** | scatter 1.5x the bias |
   | P(reach 54) | 0.184 | −0.028 | 0.019 | small real bias |
   | **TDD** | 42.390 | **+3.690** | 0.440 | **real: 8x the sd** |

   - **A fixed-magnitude term cannot improve a row whose draw scatter exceeds its bias** — it helps on the heavy draw
     and overshoots on the light one. That is precisely what `sg_h_lo` (suppressed and not), `cr_tau_off` and
     `pro_g_own` each did, and it is a property of the TARGET, not of the mechanisms. Six candidates, one explanation.
   - **So "the twins run excess shallow lows" is not established as a bias at three draws.** t70's +0.199 sits inside
     a 0.306 scatter; on draw 3 the reference is already BELOW the donors on both t54 (0.148 against 0.190) and t70
     (1.510 against 1.599). The limit as written overstates what the data support.
   - **TDD is the exception and the one genuinely systematic outcome defect**: +3.69 U/day at 8x the across-draw sd,
     i.e. +9.5% on the cohort medians (and +1.4 to +1.7 U/day paired per person, L 598 — the paired figure is the one
     to quote). Combined with L 597, it needs a mechanism that lowers insulin need at the donor's level and is NOT
     level-mediated, since the `resid_m` refit neutralises anything that is.
   - **Caveat on the method:** three draws give an sd with two degrees of freedom, so "noise-dominated" means "not
     established as a bias at n = 3", not "proven zero". The right response is more draws before spending another arm
     on those rows — not another mechanism.

603. **The one real outcome bias is a LOAD bias, not a sensitivity one: the twins' labelled glucose load is 1.10x the
   donors' and their TDD excess is +9.5%.** L 602 left TDD as the only tier-1 row whose gap exceeds its across-draw
   scatter (+3.69 U/day at 8x the sd) and L 597 showed a sensitivity scalar cannot fix it, because the `resid_m` refit
   converts any such gain back into insulin. Load is the mechanism the refit CANNOT absorb: excess glucose in raises
   the level, the refit cancels the level with a negative `resid_m`, and the insulin that covered the excess stays.
   - **`resid_m`'s negative mean is the fingerprint.** L 593 measured it at −7.69 mg/dL/h — a glucose SINK worth
     −3.0 U/day. That is what a refit produces when the load is too high, and it matches the TDD excess in size.
   - **Measured, same labeller both sides:** total labelled load 210.6 / 214.8 / 209.0 g-eq/day against the donors'
     189.2 — **1.10 / 1.14 / 1.10**, tight across draws where the low rows scatter. Split by the labeller's classes:

     | | announced | rescue | UNannounced | total |
     |---|---|---|---|---|
     | donors | 93.6 | 6.3 | **94.7** | 189.2 |
     | rf2 (three draws) | 95.2 / 106.5 / 94.5 | 5.9 / 8.4 / 7.3 | **104.2 / 101.8 / 110.5** | 210.6 / 214.8 / 209.0 |

     The announced load matches on draws 1 and 3 (1.02, 1.01); the **unannounced load is high on all three**
     (1.10 / 1.08 / 1.17).
   - **And it is DRIFT, not a missing component.** The unannounced labelled load was calibrated at c378 —
     97.3 against the donors' 94.7 (L 382) — and now reads 102-110. This is exactly the standing caution that a
     component fitted to an emergent target drifts as others change, so the prescribed response is to refit
     `unl_mult` against its own evidence (the donor's far-from-meal unannounced load, L 449), not to add a mechanism.
   - **Trap found doing it:** `unl_mult` was readable only through the off-by-default `unl_own` experiment and only
     from the template, so `--set unl_mult` was a silent no-op — the fourth instance of that shape this session, after
     `ex_cap_fit`, `ov_dur_own` and the `BEHAVIOR_COLS` allowlist. A direct hook is now wired.

604. **TDD is structurally unfixable by any component while `resid_m` is fitted to the glucose level alone — the fix
   belongs in the FITTING PROCEDURE, not in a mechanism.** L 603 argued that a LOAD reduction is the one thing the
   refit cannot absorb. It is wrong, and the test was clean:

   | | TDD (donors 38.7) | bg_mean (151.9) | t70 (1.599) |
   |---|---|---|---|
   | rf2 | 41.883 / 42.610 | 151.0 / 148.2 | 1.764 / 2.119 |
   | `unl_mult` 0.70, NO refit | **39.592 / 40.828** | 145.0 / 143.9 | 1.748 / 1.983 |
   | same + two-round refit | 41.312 / 42.463 | 148.7 / 149.0 | 1.216 / **1.597** |

   Cutting unlogged eating by 30% takes TDD within 0.9-2.1 U/day of the donors while the level falls 6 mg/dL below
   them; refitting `resid_m` restores the level and **TDD returns to the reference's value**.
   - **The law in its general form, now on its fourth sighting:** `resid_m` is fitted per person to the donor's
     glucose LEVEL, so it will restore whatever net glucose a candidate removes — sensitivity (`si_norm`, L 597),
     dynamics-via-level (`rs0`, L 592), the pair (`cb2`), and now load. **At a matched level, TDD is pinned by the
     model's insulin-to-glucose exchange rate, and the fit guarantees the level matches.** No component that changes
     net glucose input can move TDD; the fit is doing its job and the job precludes the fix.
   - **What this makes the real statement of the limit:** to reproduce a donor's glucose level with that donor's own
     settings, the model needs 3.5-4.4% more insulin than the donor used (paired, L 598). That is an exchange-rate
     error, not an excess of any one input, and it is invisible to every single-component arm.
   - **The structural fix, well posed:** fit `resid_m` AND a per-person sensitivity factor JOINTLY against TWO
     observables, the donor's level and the donor's TDD — two parameters, two targets — instead of one parameter
     against the level alone. That is a change to `lvl_resid`, not to the body, and it would make TDD a fitted
     quantity rather than a free one. It also predicts what today's arms showed: with one parameter and one target,
     TDD is whatever the level fit leaves it.
   - **Worth noting on the side:** the refitted arm has the best t70 of any arm on draw 2 (**1.597** against the
     donors' 1.599, gap 0.055) — the load cut plus the level refit lands it almost exactly, where every low-side
     mechanism overshot. The score still reads worse (0.353 / 0.365 / 0.415 against 0.332 / 0.371 / 0.406) on tier 1
     draws 1 and 3, so it is not an adoption, but it is the second independent route to t70 after `cr_tau_off`.

605. **The joint fit does not move TDD either, and the reason closes the question: Loop doses from the SETTINGS ISF,
   not the body\'s, so the body\'s sensitivity is not the exchange rate that sets TDD. What the joint fit DOES buy is
   the level and the low rows.** L 604 proposed two parameters against two observables; `twin_isf_mult` already exists
   (iterated against each donor\'s t70, L 219) and L 602 showed t70 is noise-dominated while TDD is the real bias, so
   re-targeting it needed no new parameter: `resid_m` <- level, `twin_isf_mult` <- TDD (`tdd_isf.py`, two rounds).

   | | tier 1 | bg_mean gap | t54 gap | t70 gap | TIR gap | TDD | score |
   |---|---|---|---|---|---|---|---|
   | rf2 | 0.135 / 0.209 / 0.178 | 0.037 / 0.175 | 0.146 / 0.134 | 0.086 / 0.325 | 0.053 / 0.070 | 41.9 / 42.6 | 0.332 / 0.371 / 0.406 |
   | joint fit | **0.148 / 0.167 / 0.130** | **0.014 / 0.079** | **0.100 / 0.062** | **0.071 / 0.261** | **0.027 / 0.035** | 41.4 / 43.3 | 0.344 / 0.373 / 0.407 |

   - **TDD is immovable**: the twin / donor ratio went 1.070 -> 1.092 across two rounds while `twin_isf_mult` spread
     to its clip bounds [0.70, 1.43]. The parameter moved as hard as it can and the target did not follow.
   - **Why: Loop computes its doses from the person\'s SETTINGS (therapy.json `isf`, `cr`), not from the body\'s true
     sensitivity.** Changing the body\'s ISF changes how far glucose moves per unit, so the trajectory changes and the
     level fit compensates — but the insulin TOTAL is set by the settings against the glucose Loop sees. With
     `resid_m` holding the level, the total glucose is pinned, so TDD is pinned with it and is invariant to how that
     glucose is split between pulsed load and smooth drive (which is also why L 604\'s load cut returned). **TDD is a
     consequence of the level fit plus the donor\'s own settings, and no body parameter is upstream of it.**
   - **But the joint fit improves four tier-1 rows on both draws** — bg_mean (gap 0.037 -> 0.014 and 0.175 -> 0.079,
     nearly exact), t54 (0.146 -> 0.100, 0.134 -> 0.062), t70 (0.086 -> 0.071, 0.325 -> 0.261) and TIR (0.053 -> 0.027,
     0.070 -> 0.035) — and **tier 1 overall is better on the mean (0.148 against 0.174)** and on draws 2 and 3. The
     score is level (0.3747 against 0.3697) because tier 2/3 degrade. Fitting the per-person multiplier against TDD
     rather than t70 therefore spends its freedom on signal and lands the level and the low rows better, even though
     the row it now targets is the one it cannot reach.
   - **So the honest end state for TDD:** it is not a body defect and not reachable by a body parameter. To make it a
     fitted quantity one would have to let the fit touch the twin\'s SETTINGS — which the role forbids, since settings
     are what the person\'s Loop is configured with (calibration rules) — or accept it as the price of matching the
     level with the donor\'s own settings. Recommend accepting it and re-stating the limit that way.

606. **Do not fit a parameter against a target it cannot reach — it runs to its bounds and spends the damage on the
   rows it CAN affect.** The joint fit of L 605 is rejected, and the way it fails is the lesson. Re-targeting
   `twin_isf_mult` from t70 to TDD improved four tier-1 rows on both draws and tier 1 overall (0.148 against rf2\'s
   0.174), but the tier 2/3 cost is **consistent on all three draws**, not noise:

   | row | change in gap, draws 1 / 2 / 3 | mean |
   |---|---|---|
   | `acf_zero_min` | +0.032 / +0.366 / +0.330 | **+0.243** |
   | `circadian_amp` | +0.123 / +0.225 / +0.068 | +0.139 |
   | `night_cv` | +0.176 / +0.184 / +0.030 | +0.130 |
   | `ice_dip_day_share` | +0.061 / +0.106 / +0.027 | +0.065 |
   | `zero_frac` | +0.036 / +0.047 / +0.056 | +0.046 |

   - **The mechanism of the failure:** TDD is unreachable by a body parameter (L 605 — Loop doses from the SETTINGS
     ISF, and `resid_m` pins total glucose), so the fit pushed `twin_isf_mult` to its clip bounds trying anyway. Its
     per-person spread went from [0.88, 1.33] to [0.70, 1.43], and a cohort of more extreme sensitivities has more
     extreme dynamics — which is exactly where the damage appears (`acf_zero_min`, `circadian_amp`, `night_cv`).
   - **So the diagnosis is not "the joint fit is a bad idea" but "TDD is the wrong target for it".** A second fitted
     parameter needs a target that is both REACHABLE and signal-bearing. TDD is signal-bearing and unreachable; t70,
     its current target, is reachable and noise-dominated (L 602). Neither is right, and finding one that is both is
     the open question — the per-person t54 or TIR are candidates, since the low rows did respond to body parameters
     all session.
   - **`twin_isf_mult` therefore stays on its t70 target** (the status quo), with the caveat recorded that the target
     is noise-dominated, which bounds how much that fit can be trusted. Fitting to noise at least keeps the parameter
     near 1.0 on average; fitting to an unreachable target does not.

607. **At five draws the "excess shallow lows" limit DOES NOT EXIST — t70's bias is −0.004 — and the real outcome
   biases are TDD and TIR.** L 602 showed the low rows\' three-draw scatter exceeded their bias and prescribed more
   draws before another arm. Two more (seed0 13000, 17000) of the reference and of `cr_tau_off` 60:

   | row | twin mean (5 draws) | bias vs donors | sd | bias / SE | verdict |
   |---|---|---|---|---|---|
   | **t70** | 1.595 | **−0.004** | 0.358 | −0.02 | **no bias** (read +0.199 at n = 3) |
   | t54 | 0.142 | −0.048 | 0.054 | −1.96 | suggestive, twins UNDER the donors |
   | lows / day | 0.950 | −0.050 | 0.185 | −0.60 | no bias |
   | P(reach 54) | 0.184 | −0.028 | 0.019 | −2.61 | small real bias, twins under |
   | **TIR** | 69.804 | **−2.078** | 2.189 | **−2.12** | **real, and was NOT on the limits list** |
   | **TDD** | 42.059 | **+3.359** | 1.508 | **+4.98** | **real and robust** |

   - **"The twins run excess shallow lows" is removed from the limits.** It was three-draw noise: draws 4 and 5 came
     in at t70 1.199 and 1.385, pulling the five-draw mean to 1.595 against the donors\' 1.599. Every low-side arm
     this session — `pro_g_own`, `pro_carb_fix`, `pro_shift`, `sg_h_lo` suppressed and not, `cr_tau_off` — was
     chasing a gap that is not there, and if anything the twins now sit slightly BELOW the donors on t54, lows/day
     and P(reach 54). The rejections were right; the stated reason was wrong.
   - **TIR is a real bias nobody had listed**: −2.08 points (t = −2.12). It is marginal and partly driven by draw 4
     (66.5), so it needs confirmation, but it belongs on the list where t70 used to be.
   - **TDD is confirmed as the one robust outcome bias** (t = +4.98) — and L 605 showed it is not reachable by any
     body parameter, since Loop doses from the SETTINGS ISF and `resid_m` pins total glucose.
   - **`cr_tau_off` 60 is properly rejected**: five-draw mean 0.393 against the reference\'s 0.380, losing on draws
     3, 4 and 5 after winning tier 1 on 1 and 2.
   - **The method point, which is the transferable part:** a limit quoted from three draws can be pure scatter. Before
     building a mechanism for a gap, check `bias / SE` over the draws available — at n = 3 the SE is large enough that
     a 0.2-percentage-point t70 gap and a zero gap are indistinguishable. Six arms and most of a session went into a
     gap with bias/SE = −0.02.

608. **Do not promote TIR to a limit yet — its decomposition does not close.** L 607 found TIR the second real
   outcome bias (−2.08 points, t = −2.12 over five draws). Decomposed over the same five draws:

   | row | twin mean | donors | bias | bias / SE |
   |---|---|---|---|---|
   | t70 | 1.595 | 1.599 | −0.004 | −0.02 |
   | t180 | 26.835 | 25.884 | +0.951 | +1.06 |
   | TIR | 69.804 | 71.882 | **−2.078** | **−2.12** |

   - **Neither tail accounts for it.** t70's bias is zero and t180's is not significant, yet TIR is down 2.08. And the
     three bands do not sum to 100 on either side — twins 97.3-99.7, donors 99.4 — so some time is in none of them.
   - **It is not sensor coverage:** `wear` matches on every draw (0.970-0.980 against the donors' 0.974).
   - So there is a bookkeeping subtlety in how the bands are computed (different denominators, or a band boundary that
     is not shared) that I have not resolved, and TIR's −2.08 cannot be attributed to a glucose-distribution defect
     until it is. **Reconcile the bands before treating TIR as a limit**; on the numbers as they stand it is marginal
     (t = −2.12) and partly driven by draw 4 (TIR 66.5, t180 29.7).
   - The one outcome bias that is both significant and attributable remains TDD (t = +4.98), and L 605 showed it is
     not reachable by a body parameter.

609. **The band sums were a median artefact, the TIR "bias" is trait-draw sampling, and the session\'s real constraint
   is statistical power: the cohort needs 10-20 draws to resolve the effects candidates produce.** Finishing L 608\'s
   reconciliation:
   - **Why the bands do not sum to 100: medians.** `tir`, `t70` and `t180` are mutually exclusive and exhaustive on
     the same vector (`traits.py`: 70 <= v <= 180, v < 70, v > 180), so they sum to exactly 100 PER BLOCK. The scored
     values are medians across blocks and people, and medians are not additive. Nothing is wrong, and a band gap can
     never be decomposed by comparing medians — use paired per-person differences.
   - **The TIR deficit is between DRAWS, not a defect.** Paired per-person TIR diff by draw: −0.14 / −0.94 / −0.44 /
     **−4.50 / −4.48**. Two candidate explanations, both tested and rejected: the level fit\'s coverage (draws 3-5 all
     have the SAME ~28% of people on templates `lvl_resid` never saw, yet differ 10x in TIR) and fitted-vs-unfitted
     within a draw (rf2_13k: −5.25 fitted against −6.18 unfitted — the deficit is in both). What remains is the trait
     draw itself: the per-person trait sampling moves cohort TIR by ~5 points.
   - **So the real constraint is power.** Between-draw sd and the draws needed for 2 SE to fall under a typical
     candidate effect:

     | row | sd across 5 draws | bias | draws needed |
     |---|---|---|---|
     | TIR | 2.189 | −2.078 | **20** (to resolve 1.0 point) |
     | t70 | 0.358 | −0.004 | **13** (to resolve 0.2) |
     | t54 | 0.054 | −0.048 | 5 (to resolve 0.05) |
     | TDD | 1.508 | +3.359 | **10** (to resolve 1.0 U/day) |

     **TDD is the only row whose bias exceeds its own between-draw sd.** Everything else this session was judged at
     n = 2-3 draws where 2 SE is 2-4x the effect being tested — which is why candidates kept winning on some draws and
     losing on others, and why six low-side arms produced six different-looking answers to the same question.
   - **Practical upshot for the next session:** either run 10+ draws for any candidate touching TIR / t70 / TDD, or
     judge candidates on paired per-person differences (which remove the trait-draw variance by construction, `twin.csv`)
     rather than on cohort medians. The second is far cheaper and is what `twin.csv` already computes.
   - **A latent bug found doing this:** `lvl_resid.py` and `tdd_isf.py` glob `v0*`, which matches seeds 1000-9999 but
     NOT seeds >= 10000 (v13000, v17000). Any fit run on a high seed silently sees zero people.

610. **Re-judged on paired per-person differences — the instrument L 609 says to use — `rf2`\'s adoption was a 57%
   improvement, not the "level" the cohort score reported, and every rejection this session holds.** Sum of
   |median(twin − its own donor)| over TIR, bg_mean, t70, t54 and TDD, averaged over the available draws
   (`twin.csv`; this removes the trait-draw variance that L 609 showed dominates cohort medians):

   | arm | TIR | bg_mean | t70 | t54 | TDD | total |
   |---|---|---|---|---|---|---|
   | **rf2 (adopted)** | −0.51 | +0.20 | −0.03 | −0.05 | +1.49 | **2.28** |
   | `cr_tau_off` 60 | −0.26 | −0.54 | −0.06 | −0.06 | +1.42 | 2.34 |
   | joint fit | −0.77 | +0.13 | −0.04 | −0.06 | +1.40 | 2.40 |
   | `unl_mult` 0.70 + refit | +0.61 | −1.63 | −0.21 | −0.07 | **+0.40** | 2.92 |
   | `sg_h_lo` suppressed | +0.48 | −0.95 | −0.10 | −0.07 | +1.32 | 2.93 |
   | `sg_h_lo` unsuppressed | +0.50 | −1.73 | −0.11 | −0.07 | +1.15 | 3.57 |
   | ov0 (previous reference) | −2.03 | +1.66 | +0.07 | −0.05 | +1.56 | 5.36 |
   | `pro_g_own` | −1.84 | +1.73 | −0.05 | −0.04 | +1.75 | 5.41 |

   - **`rf2` is the best arm on the low-variance instrument and by a wide margin over ov0** — 2.28 against 5.36, a
     57% cut, carried by TIR (−2.03 → −0.51) and the glucose level (+1.66 → +0.20). The cohort score read that change
     as "level" (0.372 → 0.370) because the trait-draw variance swamps it. **Dropping the residual\'s dynamic part was
     a much bigger win than it was credited with**, and the per-person rho table of L 592 was pointing at the same
     thing.
   - **Every rejection holds.** `cr_tau_off` (2.34) and the joint fit (2.40) sit just behind the reference, and the
     `sg_h_lo` variants and `pro_g_own` are clearly worse. None was rejected on trait-draw noise.
   - **And the load cut is confirmed as the only real TDD lever:** `unl_mult` 0.70 + refit gives paired TDD **+0.40**
     against the reference\'s +1.49, a 73% reduction of the one bias that exceeds its own between-draw sd — at the cost
     of the level (bg_mean −1.63). That is L 604\'s trade stated on the right instrument: the level and TDD cannot both
     be matched, and which to spend is a judgement, not a measurement.
   - **Standing guidance:** quote paired per-person differences for any adoption decision. Three of this session\'s
     conclusions (`rf2` level-vs-large, the TIR "bias", the low-side limits) came out differently on cohort medians
     than on paired diffs, and the paired ones are right by construction.

611. **The paired-instrument lesson does NOT transfer to the natural experiments, and the prediction half is limited by
   the FIELD\'s measurement error, which no number of draws can fix.** L 610 showed paired per-person differences are
   the right instrument for cohort adoptions. The obvious next step was to apply it to change prediction — regress
   each twin\'s change directly on its own event\'s field change, one regression instead of `score_change.py`\'s two.
   - **It gives slopes of +0.00 to +0.03 for every arm**, including the reference and all candidates, which is not a
     finding about the model: the field change is a NOISY regressor (one person\'s real two-week difference either side
     of one edit), so regressing twin on field attenuates the slope toward zero — textbook regression dilution.
     `score_change.py` regresses each side on the KNOWN, noiseless insulin index x = log(basal ratio) − log(ISF ratio)
     and compares slopes, which is the correct design and is why it reports ratios near 2 rather than 50.
   - **So the existing natural-experiment methodology is right and should not be "improved" this way.** The paired
     trick works for cohort statistics because a donor\'s own 13-day block statistic is a low-noise quantity; it fails
     here because a single edit\'s field response is not.
   - **And it bounds what the prediction half can show.** With 63 edit events, each contributing one noisy field
     response, the field / twin response ratios carry CIs like [1.22, 3.79] (ad3) and [1.41, 9.72] (ov0 on t70). The
     reference\'s improvement — t70 ratio 3.51 -> 2.17 — sits inside those intervals. **More simulation draws cannot
     narrow this**: the limiting variance is in the field, which has one realisation per event. Narrowing it needs more
     EVENTS (the x and e pools exist, 790 edits, L 532) or edits with larger settings changes, not more compute on the
     108 already used.
   - **Honest status of the prediction half:** `rf2` is the best arm measured (t70 response 2.17 against ad3\'s 3.38
     and ov0\'s 3.51, with the least damped mean and TIR of the adopted lineage), and that improvement is not
     separable from noise at n = 63 events. Quote it as "best measured, not established", and spend the next effort on
     the larger event pools rather than on another candidate.

612. **On 580 events the adopted change is confirmed on the prediction half: `rf2` beats ov0 on all four response
   ratios and all three correlations, with the t70 response at 1.14 against the field\'s 1.0.** L 611 showed the pilot
   pool\'s 108 events cannot separate the arms (CIs like [1.41, 9.72]) and that only more EVENTS can narrow them. The
   e pool (built 2026-10-28, its own templates, field reference and harness) has 588; run with the two arms identical
   but for the single adopted flag:

   | | mean | TIR | t70 | t54 | rho mean / TIR / t70 | level vs field pre |
   |---|---|---|---|---|---|---|
   | ov0 (`resid_mult` 0.6) | 1.60 [1.24, 2.00] | 1.37 [0.93, 1.91] | 1.43 [0.77, 2.22] | 0.91 | 0.26 / 0.13 / 0.15 | +5.4 |
   | **rf2 (`resid_mult` 0.0)** | **1.35 [1.04, 1.69]** | **1.27 [0.92, 1.76]** | **1.14 [0.56, 1.90]** | 0.58 | **0.33 / 0.16 / 0.17** | **+3.3** |

   - **Seven comparisons, all favouring rf2**: four ratios closer to 1.0, three correlations higher, plus a starting
     level nearer the field\'s pre-edit value (+3.3 against +5.4). The CIs overlap, so no single comparison is
     individually significant — but the consistency across seven is the evidence, and the e pool\'s intervals are
     about **twice as tight** as the pilot pool\'s ([1.24, 2.00] against [1.22, 3.79] on the mean), exactly as L 611\'s
     event-count argument predicted.
   - **The t70 response is now 1.14 — the field\'s own, within 14%** — on the metric change prediction is judged by
     (TIR and t < 70, Pete 2026-10-26), against the standing limit that a settings change is damped to about half the
     field\'s. The mean ratio 1.35 is the least damped of any arm measured on any pool.
   - **One caveat recorded honestly:** t54 goes 0.91 -> 0.58, i.e. the twins now OVER-respond on t54. With the t54
     change too rare to rank candidates on (AGENTS.md) and its CI [0.28, 1.05] wide, this is a flag rather than a
     finding, but it is the one row where the change moved away from the field.
   - **Absolute levels differ by pool and only the ordering transfers:** the e pool\'s field t70 response is +2.00
     against the pilot pool\'s +4.46, so the pilot pool\'s ratios (rf2 2.17, ov0 3.51) and the e pool\'s (1.14, 1.43)
     are not comparable in level — but both rank the arms the same way. Quote ratios with their pool.

613. **(⚠ HALF RETRACTED — L 632: the `sg_h_lo` arm (`hl_e`) was a silent NO-OP, because the change harness pinned
   an Oct-28 frozen tree that has no `sg_h_lo`. Its "neutral on change prediction" verdict is an artifact of the arm
   not running, and sg_h_lo's change response is UNMEASURED pending the re-run. The `si_norm` half STANDS — that knob
   is in the pinned tree and `sn_e`'s numbers genuinely differ.)**
   **Both pending decisions resolve on 580 events: `si_norm` 1.0 is NO, and `sg_h_lo` is neutral on change
   prediction so its case rests entirely on the cohort trade.** Both had been judged on the pilot pool\'s 108 events,
   where L 611 showed the CIs cannot separate arms. On the e pool, all three arms on the rf2 baseline:

   | | mean | TIR | t70 | t54 | rho mean / TIR / t70 | level vs field pre |
   |---|---|---|---|---|---|---|
   | **rf2 (reference)** | **1.33 [1.03, 1.68]** | **1.28 [0.87, 1.76]** | 1.15 | 0.56 | **0.33 / 0.16 / 0.17** | +3.3 |
   | `si_norm` 1.0 | 1.55 [1.12, 2.03] | 1.54 [1.07, 2.27] | 1.33 | 0.75 | 0.31 / **0.09** / 0.14 | +1.6 |
   | `sg_h_lo` 0.0019 | 1.36 [1.06, 1.67] | 1.29 [0.90, 1.77] | **1.10** | 0.59 | 0.33 / 0.16 / 0.17 | +3.3 |

   - **`si_norm` 1.0: decided NO.** Its TDD rationale was withdrawn in L 597 (the level refit converts the sensitivity
     gain straight back into insulin) and its ONLY remaining case was the change response — "the least damped of any
     arm" on the ad3 base, t70 ratio 2.09 against 3.32. At 5.4x the events it is **more** damped on every outcome
     (mean 1.55 against 1.33, TIR 1.54 against 1.28, t70 1.33 against 1.15) and its TIR ranking is halved (rho 0.09
     against 0.16). Both rationales are now refuted on the better-powered pool, so the decision does not need Pete:
     **it stays at 0.92.** What remains in its favour — better per-person rho and "better explained" — does not
     outweigh worse low-side fidelity AND a worse change response.
   - **`sg_h_lo`: neutral on change prediction** — within rounding of the reference on all four ratios and all three
     correlations, which is expected since it acts inside lows rather than shifting the response to an edit. So its
     case is exactly the cohort trade and nothing else: it closes the t70 cohort gap (draw 2, 0.325 -> 0.034) and
     overshoots the low counts (lows/day 1.000 -> 0.833, P(reach 54) 0.195 -> 0.200/0.176). **Still Pete\'s call, but
     now cleanly scoped to one trade with no hidden cost on the prediction side.**
   - **Method note:** this is what the event pools are for. Two decisions sat open for a session on 108 events; 580
     settled one outright and scoped the other. Judge a candidate\'s change response on the e pool before asking Pete.

614. **The x pool partially replicates L 612: the RATIO improvement holds, the CORRELATION improvement is e-pool
   only, and the x pool is too weakly conditioned to settle either.** L 612 confirmed rf2 over ov0 on the e pool\'s
   580 events across seven comparisons; that rested on one pool, so the same two arms (identical but for
   `resid_mult`) were run on the x pool — 152 events, different donors, its own templates and field reference.

   | | mean | TIR | t70 | TIR rho | t70 rho |
   |---|---|---|---|---|---|
   | ov0 | 0.64 [0.05, 1.34] | 0.62 [0.11, 1.36] | −0.39 | **0.28** | **0.22** |
   | **rf2** | **0.70 [0.06, 1.54]** | **0.74 [0.14, 1.57]** | −0.58 | 0.19 | 0.05 |

   - **Ratios replicate** (closeness to the field\'s 1.0): rf2 is better on mean (|1 − 0.70| = 0.30 against 0.36) and
     on TIR (0.26 against 0.38). **Correlations do not**: TIR rho 0.19 against 0.28, t70 rho 0.05 against 0.22 — the
     opposite of the e pool, where rf2 led on all three.
   - **But the x pool is poorly conditioned for this question.** Its field responses are a third of the e pool\'s
     (mean −8.41 against −23.50) and two are NEGATIVE — field t70 **−0.57**, i.e. across these edits more insulin was
     followed by FEWER lows in the field — so the ratios have the twins over-responding (< 1) and the low-side ratios
     come out negative with CIs spanning zero ([−2.82, 1.40] and [−14.06, 11.56]). A pool whose field response has
     the unexpected sign on t70 cannot adjudicate a candidate\'s t70 response.
   - **So the honest status of rf2\'s prediction claim:** the response-SIZE improvement replicates across two
     independent pools; the response-RANKING improvement is e-pool only and reverses on the x pool. **Quote it as
     "size replicated, ranking e-pool only"**, not as confirmed outright, and prefer the e pool for change questions —
     it has 4x the events and a field response of the expected sign and magnitude.
   - **Pool conditioning is itself worth checking before using a pool:** report the FIELD response per log-unit
     insulin first. The e pool\'s −23.50 mean / +2.00 t70 are sensible; the x pool\'s −8.41 / −0.57 are not, and that
     explains why every x-pool ratio in the role doc\'s history reads below 1 while every e-pool and pilot-pool one
     reads above.

615. **L 594\'s unification is too strong, and the correction is useful: low-side RECOVERY and REVERSAL SPEED are two
   defects with two different levers, not one.** L 594 read `acf_zero_min`, the post-meal fall / rise ratio and the
   fast-fall tail as one defect — the twins\' glucose reverses too slowly — on the grounds that only gastric emptying
   shape moved any of them. `cr_tau_off` (L 601) is the time-asymmetric mechanism L 600 specified, and it was judged
   on the low rows and the cohort score but never on the reversal rows it was ultimately aimed at. Measured now:

   | | `acf_zero_min` (donors 40) | fall / rise ratio (0.89) | low-side rows |
   |---|---|---|---|
   | rf2 | 60 / 55 | 0.63 | t54 0.124 / 0.232, dwell < 70 20 min |
   | `cr_tau_off` 60 | 60 / **60** | 0.65 / 0.61 | **t54 0.175 / 0.177, dwell 15 min** |

   - **It moves the recovery rows and not the reversal rows.** t54 goes from 0.124 / 0.232 to 0.175 / 0.177 against the
     donors\' 0.190, and the nadir dwell under 70 lands exactly on the donors\' 15 min — while `acf_zero_min` does not
     move (and is worse on draw 2) and the meal ratio stays at 0.61-0.65.
   - **So the two are separable**, and L 594\'s "three limits, one missing shape" over-claimed. Low-side recovery
     responds to counter-regulatory TIMING; the reversal-speed rows respond only to gastric emptying SHAPE (`ge_beta`,
     the one lever that ever moved `acf_zero_min`, 60 -> 55). Neither is adoptable — `cr_tau_off` loses on five draws
     and `ge_beta` compresses the meal pulse — but they are two targets, not one, and a mechanism aimed at one should
     not be expected to pay on the other.
   - **The practical consequence:** the "three limits rest on one study" framing of L 589 / 594 should read as TWO
     threads. The sub-basal evidence request covers the low-side recovery rows. `acf_zero_min` and the meal ratio need
     something in the APPEARANCE path that sharpens the finish without compressing the pulse — which `meal_lag` could
     not be (shift-invariant, L 595) and `ge_beta` was not (compressing, L 591).
   - **And the method point, again:** judge a mechanism on the row it was built for. `cr_tau_off` was specified by
     L 600 from the low-episode duration gap, tested on the low rows, and its headline rejection came from the cohort
     score — the reversal rows it was nominally aimed at went unmeasured for three turns.

616. **Pooled over the two well-conditioned pools, rf2 leads on all three change-response correlations — but by
   0.5-1.2 SE, so "consistent, not established" is the accurate phrasing.** L 612 confirmed the ranking on the e pool
   and L 614 found the x pool reverses it, leaving the claim resting on one pool. Combining the pilot pool (63 events)
   and the e pool (580) by Fisher z weighted by n − 3 — the x pool excluded because its field t70 response is −0.57,
   the unexpected sign (L 614) — over **643 events**:

   | row | ov0 | rf2 | difference in z | SE | z / SE |
   |---|---|---|---|---|---|
   | mean | 0.265 | **0.326** | +0.067 | 0.056 | +1.20 |
   | TIR | 0.132 | **0.165** | +0.034 | 0.056 | +0.60 |
   | t70 | 0.157 | **0.187** | +0.031 | 0.056 | +0.55 |

   - **rf2 leads on all three, none individually significant.** The three rows are not independent, so the
     consistency is weaker evidence than three separate tests would be — but the direction is the same on both pools
     for every row, which is the strongest statement the data support.
   - **So the final phrasing for rf2\'s prediction claim:** response SIZE replicated on two independent pools
     (L 612, 614); response RANKING leads on all three correlations pooled over 643 well-conditioned events at
     0.5-1.2 SE — **consistent, not established**. Neither "confirmed" nor "e-pool only" was right.
   - **And the pooling itself is the reusable part:** the pools can be combined by Fisher z on their correlations and
     by inverse-variance on their ratios, as long as poorly-conditioned pools are excluded on their FIELD response
     rather than on their results. That is how to get the most out of 790 edits without letting one bad pool dominate.

617. **The stomach\'s transit DISPERSION is one defect behind four standing limits: raising the Erlang order closes
   the 3-hour meal change, gives `acf_zero_min` its best value ever and moves the fall / rise ratio furthest — at the
   cost of running high.** L 615 specified a mechanism in the appearance path that sharpens the finish without
   compressing the pulse. The stomach has been Erlang-2 (Dalla Man / UVA-Padova); `ge_order` raises the transit order
   with `kempt` scaled by order / 2, so the MEAN transit is unchanged by construction and only the dispersion falls.
   Order 2 is bit-identical to the previous model.

   | | meal_d3h (38.0) | `acf_zero_min` (40) | fall / rise (0.89) | TIR (71.9) | t180 (25.9) | score |
   |---|---|---|---|---|---|---|
   | rf2 | 31.0 / 31.0 | 60 / 55 | 0.63 | 72.2 / 71.3 | 25.8 / 24.3 | 0.332 / 0.371 |
   | order 3 | **37.0 / 35.0** | 55 / 55 | 0.63 | 68.5 / 67.4 | 28.6 / 27.1 | 0.336 / 0.385 |
   | order 4 | **39.0 / 36.0** | 55 / **50** | **0.69** | 68.6 / 67.1 | 28.1 / 28.0 | 0.412 / 0.442 |

   - **The meal tail is closed.** "Meals come down sooner than the donors\'" has stood since L 368-370: meal_d3h 31.0
     against 38.0 (gap 0.373). Order 3 gives 37.0 and order 4 gives 39.0 — gap **0.053**. Every previous attempt
     (`meal_wave2`, `meal_slow`, `ppr_a`, `csf_lvl`, protein) moved it by a point or two or traded the peak.
   - **`acf_zero_min` reaches 50** (gap 1.320 -> 0.739 on draw 2), its best value in the model\'s history; `ge_beta`
     managed 55 and nothing else moved it at all. The fall / rise ratio reaches 0.69, also the furthest yet.
   - **So transit dispersion unifies four rows** — the meal tail, the reversal-speed pair, and the pulse decay shape.
     This is the unification L 594 claimed on weaker grounds and L 615 had to retract: here one parameter moves all
     four in the right direction at once, which is what a shared cause looks like.
   - **The cost is a high-side one and it is large**: TIR 72.2 -> 68.6 and t180 25.8 -> 28.1 (donors 25.9), because
     less dispersion delivers the same carbohydrate in a shorter window and Loop cannot cover the peak. The score
     rejects it (0.412 / 0.442 at order 4). **Not adopted.**
   - **Where it points:** the twins\' appearance is too dispersed AND their dosing cannot cover a sharper one. If the
     transit order is right at 3-4, the missing partner is on the dosing side — earlier or larger meal boluses — which
     is a behaviour trait (`bolus_lead_min`, `p_bolus_ann`) fitted per donor, not a physiology change. **Test
     `ge_order` 3 together with the donors\' own bolus timing before judging either.**
   - **Method note, third instance:** the labelled `peak_h` moved 43 -> 37 while the isolated-parcel peak did not move
     at all, because `peak_h` is onset-relative (L 595) and a sharper rise shifts the detected onset later. Measure
     absolute appearance time on the parcel; measure `peak_h` only against another `peak_h`.

618. **Correction to L 617\'s next step: the dosing side is ALREADY per-donor, so the high-side cost of a sharper
   transit is a clash between two independently calibrated components, not a missing behaviour fit.** L 617 proposed
   testing `ge_order` 3 "with the donors\' own bolus timing". That premise is false — `bolus_lead_min`, `p_bolus_ann`
   and `bolus_ratio` are all in `person.BEHAVIOR_COLS` and read per donor (`behavior.py` 323, 328), so each twin
   already boluses at its donor\'s own lead time, announces at its donor\'s rate and doses at its donor\'s ratio. The
   test as stated would have been a no-op, and checking the premise cost two minutes against a 20-minute arm.
   - **What the cost therefore means.** With the donors\' own dosing habits AND a less dispersed appearance, the twins
     run high (TIR 72.2 -> 68.6, t180 25.8 -> 28.1). The donors do not. So either their appearance is not actually
     sharper than the model\'s — and the labelled decay evidence (67 against 60 min) misled me — or the twins\' insulin
     cannot cover a sharper peak that the donors\' insulin does.
   - **The second reading names a specific clash:** `ge_order` would be fitted to the donors\' labelled pulse shape,
     while insulin action is fitted to the lispro clamp (`p2` 0.025, L 362-365). If appearance sharpens at fixed
     insulin speed, the mismatch shows up exactly as a high-side cost. **Both parameters are independently calibrated
     to their own evidence, so the clash says one of the two calibrations is wrong, and the cohort cannot say which.**
     That is a genuine evidence question, not a tuning one: it needs a study with simultaneous appearance and insulin
     kinetics after a mixed meal.
   - **So `ge_order` stays at 2** with its result recorded: it is the only lever that moves four limits at once
     (L 617) and its cost is diagnostic rather than disqualifying. Anyone revisiting the meal tail should start here
     and should pair it with the insulin-action question, not with a behaviour refit.

619. **The labelled pulse shape is ICE-based, so the appearance evidence is insulin-free — which resolves L 618\'s two
   readings into one: the model\'s insulin action is too slow for the donors\' appearance, or its appearance is right
   and the insulin fit is wrong.** L 618 left two possibilities for `ge_order`\'s high-side cost. The first — that the
   donors\' appearance is not really sharper and the labelled decay misled me — is refuted by what the labeller
   measures: `ice_gen/stats.py` builds every pulse from **`g.ice`**, the insulin counteraction effect, with the
   insulin effect already removed (`base` from the quiet median, `ex = ice − base` smoothed, `size_g` the ICE integral
   over `geq_mgdl`). So `dur_h`, `peak_h` and `size_g` are appearance quantities, not glucose ones.
   - **Therefore the donors\' appearance IS less dispersed than the model\'s** (labelled decay 60 min against the
     twins\' 67, both through the same ICE labeller), and `ge_order` 3-4 moves the model toward the measured truth.
   - **And the high-side cost is then specifically an insulin-action mismatch.** The donors carry the sharper
     appearance without running high; the twins, at their donors\' own bolus timing, rate and ratio (L 618), cannot.
     With appearance now evidenced, the remaining free component is insulin action speed — `p2` 0.025, fitted to a
     lispro CLAMP (L 362-365), which is an intravenous steady-state setting rather than a meal one.
   - **So the evidence request narrows usefully:** not "simultaneous appearance and insulin kinetics" in general, but
     **is clamp-derived insulin action too slow for meal-time action?** That is a specific, answerable literature
     question, and if the answer is yes, `ge_order` 3 plus a faster `p2` is a pair of evidenced changes that between
     them close the meal tail, `acf_zero_min` and the fall / rise ratio without the high-side cost.
   - **Until then `ge_order` stays at 2** — but it is now the only open limit-cluster with a named mechanism on BOTH
     sides and a single literature question standing between it and an adoption. That is the most actionable state any
     of this session\'s limits reached.

620. **Correction and sharpening of L 619: the clamp behind `p2` is SUBCUTANEOUS at 15 U, not intravenous, the
   absorption dose-dependence is already modelled, and the un-modelled part — dose-dependence of the ACTION rate — is
   a limitation the code already flagged. `ge_order`\'s cost is the first quantitative evidence that it bites.**
   - **Factual correction:** `p2` 0.025 comes from a 0.2 U/kg (~15 U) lispro clamp with GIR peak ~100 min (L 9), a
     subcutaneous dose, not an IV steady state as L 619 said.
   - **The absorption side is already dose-corrected.** A4d (`dose_beta`, β 0.1 by default, Heise 2017, L 437) makes a
     depot absorb at `(dose / 15 U)^(−β)`, normalised to 1 AT the clamp dose — so meal-sized boluses already absorb
     faster than the clamp in this model.
   - **What is not corrected is the ACTION rate**, and `p2`\'s own comment says so: "typical boluses and Loop\'s
     automatic doses are ~0.05 U/kg and act sooner (smaller s.c. doses act earlier — direction known, size not found
     for analogues)". So the model carries an action rate fitted at 15 U and applies it to ~4 U doses, with the bias
     in the known direction (too slow) and the magnitude unmeasured.
   - **`ge_order` supplies the first cohort-level evidence that this matters.** Sharpening appearance to the donors\'
     measured dispersion closes four limits and produces a high-side cost (TIR 72.2 -> 68.6, t180 25.8 -> 28.1)
     exactly where an action rate that is too slow for meal-sized doses would produce one. The two are independently
     evidenced and jointly inconsistent, which is a stronger statement than either alone.
   - **So the evidence request is now specific and small:** the dose-dependence of insulin ACTION (not absorption) for
     rapid analogues between ~4 U and ~15 U. If it is found, `ge_order` 3 and a dose-scaled `p2` are a pair that close
     the meal tail, `acf_zero_min` and the fall / rise ratio together. Until then both stay at their fitted values,
     and this lesson is the reason to look for that one number rather than to try another mechanism.

621. **The literature answers L 620\'s question and refutes its hypothesis: the dose-dependent action delay for rapid
   analogues appears at 30-50 U, not between 4 and 15, so `p2`\'s clamp dose does NOT explain `ge_order`\'s cost. And
   order 3 is the data-fitted value, with a 3.7-point TIR cost that is now unexplained.**
   - **The evidence** (Gagnon-Auger et al., *Diabetes Care* 2010;33(12):2502-7, lispro at 10 / 30 / 50 U under
     euglycaemic clamp): at **10 U absorption and glucose-lowering were comparable to controls**; Tmax and GIR_max
     were delayed only at the **higher doses (30 and 50 U)**, and that in OBESE TYPE 2 subjects, where subcutaneous
     depot effects are largest. Supporting: URLi vs lispro across 7 / 15 / 30 U found the formulation difference
     (onset 7-9 min earlier) rather than a dose one. **So between ~4 U and the 15 U clamp dose, in T1D, there is no
     documented action delay** — L 620\'s proposed mismatch is not there, and `p2` 0.025 is defensible for meal doses.
   - **Which leaves `ge_order`\'s high-side cost unexplained.** Appearance dispersion is evidenced (ICE-based labelled
     decay, L 619), dosing is per-donor (L 618), and insulin action is now defensible at meal doses — yet sharpening
     appearance to the donors\' measured dispersion costs TIR. One of those three is still wrong, or the cost is in
     Loop\'s response to a sharper rise rather than in the body at all.
   - **Order 3 is the FITTED order, not a sweep point.** Its labelled decay is 59 min against the donors\' 60
     (order 2 gives 67, order 4 gives 55), so 3 is what the donors\' dispersion implies. At order 3: `meal_d3h`
     37.0 / 35.0 against the donors\' 38.0 (gap 0.373 -> 0.054), `acf_zero_min` 55 / 55, score 0.336 / 0.385 against
     0.332 / 0.371 — **0.009 worse on the mean, where order 4 was 0.060 worse.** The cost is concentrated in TIR
     (68.5 / 67.4 against 72.2 / 71.3) and t180.
   - **So the honest final state of this cluster:** the fitted transit order closes the longest-standing meal limit
     and improves the reversal rows for about 0.009 of score and 3.7 points of TIR, with the TIR cost no longer
     attributable to any evidenced component. **That is a sharper open question than the session started with** —
     "why does matching the donors\' measured appearance dispersion cost time in range?" — and it is a question about
     the controller\'s response, which is where to look next.

622. **`ge_order` 3\'s TIR cost is a DISTRIBUTION effect, not a dosing failure: TDD is flat, so the same insulin meets
   more peaked glucose — and three other rows improve markedly, two of them to near-exact.** Closing out L 621\'s
   question about the controller\'s response:

   | at the fitted order 3 | rf2 | order 3 | donors |
   |---|---|---|---|
   | TDD | 41.88 / 42.61 | **41.88 / 42.61** | 38.70 |
   | bg_mean (gap) | 151.0 / 148.2 (0.037 / 0.175) | 151.5 / **151.5** (0.037 / **0.062**) | 151.9 |
   | zero_frac (gap) | 30.2 / 32.9 (0.238 / 0.092) | **32.5** / 36.2 (**0.061** / 0.313) | 32.5 |
   | meal_d3h (gap) | 31.0 / 31.0 (0.373) | 37.0 / 35.0 (**0.054**) | 38.0 |
   | `acf_zero_min` (gap) | 60 / 55 (1.734 / 1.320) | 55 / 55 (1.272 / 1.165) | 40 |
   | TIR (gap) | 72.2 / 71.3 (0.053 / 0.070) | 68.5 / 67.4 (0.237 / 0.346) | 71.9 |

   - **Loop does not dose more for a sharper meal** — TDD is unchanged to two decimals on both draws — because its
     dose comes from the carb ENTRY and its own absorption model, not from the realised appearance. So the TIR loss is
     the same insulin meeting a more peaked glucose curve, which is a distributional consequence of a more correct
     appearance rather than a failure of any component.
   - **And the same change takes two rows to near-exact:** bg_mean on draw 2 (gap 0.175 -> 0.062) and zero_frac on
     draw 1 (0.238 -> 0.061, 32.5 against the donors\' 32.5). With meal_d3h (0.373 -> 0.054) and `acf_zero_min` that
     is four rows improving, two of them essentially closed, against TIR and t180.
   - **So the honest characterisation of the fitted transit order:** it is a more correct appearance model that costs
     3.7 points of TIR, with the cost mechanically attributable (flat TDD, peakier glucose) and not fixable on the
     body side. Whether to take it is a judgement about which rows the model is FOR — and worth putting to Pete with
     the table above rather than deciding on the weighted score, which reads it as 0.009 worse.
   - **Two further sub-hypotheses for the TIR cost, both closed.** (1) `ge_order` 3 is **neutral on change
     prediction** on the e pool's 580 events (mean 1.35 against rf2's 1.33, TIR 1.27 against 1.28, t70 1.14 against
     1.15, all three rho identical) — so the cost does not extend to the prediction half, and the judgement is four
     cohort rows against TIR with prediction unchanged. (2) The entered CARB ABSORPTION TIME is not the lever: Loop
     doses from it, but the twins draw it from each donor's own `abs_fast` / `abs_slow` shares (77% at 10800 s pooled,
     against the donors' dominant 3-h default), so both sides give Loop the same 3-h assumption against a sharp real
     appearance. The donors cope with that mismatch at TIR 71.9 and the twins do not.
   - **This closes the thread as far as measurement can take it.** The appearance dispersion is evidenced (L 619), the
     dosing is per-donor (L 618), insulin action is defensible at meal doses (L 621), and the residual TIR cost is now
     explained in mechanism if not resolved in value.

623. **The "two compensating errors" hypothesis is REFUTED: cutting the twins' excess glucose load does not pay for
     `ge_order` 3's TIR cost, because the two defects live in different moments of the distribution.** The hypothesis
     (run script `run_ol.sh`, job 152) was that order 2 matches TIR with the wrong appearance dispersion while order 3
     has the right dispersion and the wrong TIR — two errors cancelling in one row — and that L 603's measured 1.10×
     labelled-load excess was the other one. Tested as `ge_order` 3 + `unl_mult` 0.85 / 0.70 on `rf2`, two draws:

     | arm | score d1 / d2 | tier1 d1 / d2 | TIR | bg_mean | t180 | t70 |
     |---|---|---|---|---|---|---|
     | rf2 (order 2) | 0.332 / 0.371 | 0.135 / 0.209 | 72.2 / 71.3 | 151.0 / 148.2 | 25.8 / 24.3 | 1.76 / 2.12 |
     | go3 (order 3) | 0.336 / 0.385 | 0.162 / 0.225 | 68.5 / 67.4 | **151.5 / 151.5** | 28.6 / 27.1 | 2.39 / 2.06 |
     | ol85 | 0.337 / 0.399 | 0.166 / 0.245 | 70.7 / 70.1 | 150.7 / 149.6 | 26.3 / 25.7 | 2.35 / 2.24 |
     | ol70 | 0.361 / 0.397 | 0.204 / 0.257 | **72.8 / 71.7** | 147.5 / 145.9 | 23.7 / 22.6 | **2.51 / 2.50** |
     | donors | — | — | 71.9 | 151.9 | 25.9 | 1.60 |

     - **The load cut DOES recover TIR** (ol70 72.8 / 71.7, the donors' 71.9) **and still scores worse than order 3
       alone on both draws.** Every arm in the ladder is worse than the one before it on score and on tier 1, so the
       two errors are not compensating in any useful sense.
     - **Why: order 3 widens the distribution at a CORRECT mean; the load cut moves the MEAN.** go3 has the best
       bg_mean of any arm (151.5 both draws, gap 0.037 / 0.062 — essentially exact) with t180 AND t70 both raised
       (28.6 / 2.39 against the donors' 25.9 / 1.60). That is a spread defect. `unl_mult` is a level lever: it buys
       the highs back (t180 23.7) by pushing glucose down 4.4 mg/dL and spending the low side (t70 2.51, the worst of
       any arm tested; t54 up too). ol70's TIR is a coincidence of that trade netting out, not a repair.
     - **Read TIR with bg_mean and t70 beside it, never alone.** On this ladder TIR is non-monotonic in load while
       every structural row degrades monotonically — an arm can land on the donors' TIR from a distribution that is
       wrong on both sides at once.
     - A level refit (L 525) would re-absorb the mean drop, but it cannot help: it would restore the level and hand
       back the highs, returning to go3. The lever for a spread defect at a correct mean is not load.
     - **`ge_order` stays at 2** and the judgement posted to Pete (four cohort rows better vs 3.7 TIR points,
       prediction neutral, L 622) stands unchanged — this test adds no third option.

624. **L 584's hanging question is answered and its suspicion refuted: the twins' basal is NOT near-constant. Its
     day-to-day AMPLITUDE is near-exact; the whole deficit is persistence.** L 584 closed with "if the twins' basal
     CV is far below 0.23, that is the defect and it is a named one" — and 0.23 was itself a long-record figure
     (the L 585 trap again). Measured like for like, within 13-day blocks on both sides
     (`resid_tools/twin_limb_ac.py`, new, and `tdd_blocks.py` + its CV counterpart), basal reconstructed as a
     per-minute last-writer-wins assignment from `trace.json`'s tagged `delivery[]`:

     | limb | donor CV (within 13 d) | twin CV (rf2 / rf2_5k) | donor ac1 (within 13 d) | twin ac1 |
     |---|---|---|---|---|
     | basal | 0.176 (long record 0.229) | **0.170 / 0.172** | +0.075 | −0.038 / −0.035 |
     | bolus | 0.289 (long record 0.348) | 0.329 / 0.313 | +0.066 | −0.010 / +0.028 |
     | total | 0.173 | — | +0.085 | +0.002 / −0.013 |

     - **Basal day-to-day variation is already right** (0.170 against 0.176) and the bolus limb varies slightly MORE
       than the donors' (0.329 against 0.289). There is no missing day-to-day basal-need amplitude to add.
     - **Both limbs are short of the donors' persistence by a similar absolute amount** (basal 0.11, bolus 0.06–0.08
       in correlation units), which is the same "variation without persistence" signature L 582 found when the life
       modulators were switched on with `day_rho` 0 — now confirmed in the delivered insulin itself, limb by limb.
     - This is consistent with, and does not reopen, L 586's closure: the remaining reproducible `ac1` gap is day-level
       glucose persistence, and `day_rho`'s transmission ceiling (+0.02) is below it. The value of this measurement is
       negative and worth having — it **removes the last named candidate** that was still written as a next step, so no
       future session spends an arm on a day-to-day basal-need driver.
     - The donors' basal share of TDD (0.37) is reproduced too: twins 0.40 / 0.35.
     - **`tdd_blocks.py`'s footer previously hardcoded twin figures from the superseded `dr2` arm.** Twin-side numbers
       now come from `twin_limb_ac.py` on the current reference; never read a hardcoded comparison figure as current.

625. **Two scored rows compare two different quantities: the donors' stored pulse labels are STALE and carry the raw
     argmax peak and the run length, while the twins' carry the fitted lognormal mode and the fitted 90th percentile.
     Measured like for like, `pulse_peak_h`'s gap REVERSES SIGN and `pulse_dur_h` goes from near-passing to a 30%
     defect.** Found by pulling the thread on `pulse_peak_h` being **0.622 for every arm tested** — order 2, order 3
     and both load cuts, identical to three decimals, while the appearance dispersion underneath them changed
     materially (L 622). A row invariant to the mechanism it is supposed to measure is measuring something else.

     - **The signature.** `ice_gen.meals.fit_shapes` (commit ece70cb1) fits each pulse's lognormal over a 24-cell log
       grid `FIT_MODES`, so a fitted `peak_h` is one of 24 values. **100% of donor `peak_h` values are exact multiples
       of 5 min and 0% are grid cells; 99.9% of the twins' are exact grid cells and 0.1% are 5-min multiples.** The
       donors' numbers are `label()`'s raw `pk * 5/60` argmax; the twins' are `fit_shapes`'s `mode`. All 168 donor
       files are stale — a uniform version skew, not a mixture. Their lumpy cell histogram (exactly 0.0% in cells 1,
       3, 5 and 8, neighbours at 2–8%) is the raw 5-min lattice seen through the fitted grid, not physiology.
     - **Re-running the CURRENT labeller on the donors moves every one of them the same way** (42 donors, 31.3k
       pulses; `resid_tools/relabel_donors.py`): peak_h median 0.750 → **0.536**, dur_h 1.833 → **1.463**, while
       `size_g` barely moves (27.1 → 26.6), so pulse detection is stable and the change is specifically the shape
       fit. **All 42 donors move down and none up**, and the sample's STORED median is 0.750 — exactly the scored
       donor target — so the sample reproduces the population statistic and the shift is the whole story.

       | row | donors as scored | donors, current labeller | twins (rf2) | verdict |
       |---|---|---|---|---|
       | `pulse_peak_h` | 0.750 | 0.536 ⚠ | 0.622 | ⚠ **SUPERSEDED by L 626: on all 168 donors it is 0.622 and the gap VANISHES**, it does not reverse — 0.536 is the first 45 aliases only |
       | `pulse_dur_h` | 1.917 | 1.463 ⚠ | 1.885 | ⚠ L 626: 1.577 on all 168; the direction holds, twins ~19% too long |

     - **The scored median was additionally quantization-pinned**, which is why no arm could move it: the grid spacing
       near the twins' value is 3.4–5.9 min, so a sub-cell shift never changes the median. The MEAN is not pinned and
       did move — rf2 0.878, go3 0.853, ol70 0.840 — so the mechanisms were acting all along, invisibly.
     - **It changes the `ge_order` reading in its favour.** Order 3 shortens and advances the labelled pulse
       (mean 0.878 → 0.853, decay 67 → 59), which the stale target scored as moving away from the donors. Against
       correctly-labelled donors the twins' pulses are too LATE and too LONG, so order 3 moves toward them on this
       axis as well as closing `meal_d3h`. Pete's pending judgement should be read with this correction.
     - **Do not re-fit anything to these two rows until the donor labels are regenerated**, and treat any past
       conclusion that leaned on them as unsupported. The twins' own `run_h` (the run length, 100% 5-min multiples)
       is already in `meals_labeled.csv` and is the like-for-like partner for the donors' stored `dur_h`.
     - Regenerating `ice_v32/meals` is the **ice** role's data, shared with the generator, so it goes out as a
       handoff rather than a unilateral change.
     - **General trap**: when a statistic is identical across arms that should move it, suspect the measurement, not
       the model — and check the two sides' values for a lattice (are they all multiples of something? all members of
       a fitted grid?). That one test found this in a minute after four arms had been spent around it.

626. **Correction to L 625, and the corrected appearance picture: `pulse_peak_h`'s gap does not reverse — it
     VANISHES. The real appearance defects are DURATION (19% too long) and PEAK HEIGHT PER GRAM (10% low), with
     time-to-peak already exact.** ice regenerated all 168 donors with the current labeller
     (``~/.loop-eval/ice_v32/meals_fit/``, code rev 67be7d92, `../meals` left in place), so the two rows can be scored
     like for like instead of estimated. Scored in the scorer's own convention — per-person median, then cross-person,
     non-rescue pulses only:

     | row | donors STALE (scored) | donors FITTED | twins rf2 / rf2_5k | go3 / go3_5k | corrected verdict |
     |---|---|---|---|---|---|
     | `pulse_peak_h` | 0.750 | **0.622** | 0.622 / 0.622 | 0.622 / 0.622 | **exact — no gap at all** |
     | `pulse_dur_h` | 1.917 | **1.577** | 1.876 / 1.863 | 1.853 / 1.803 | twins **~19% too long** (scored as near-passing) |
     | `pulse_peak_per_g` | 1.175 | 1.190 | 1.043 / 1.056 | 1.072 / 1.090 | ~10% low; unaffected by staleness, always real |

     - **Where L 625's "reverses sign" came from: a non-representative sample, not a convention.** Pooled and
       per-person medians agree exactly on all 168 donors (0.622 both ways), but the **first 45 aliases give 0.536** —
       `relabel_donors.py` walked `persons.csv` in order, and on a 24-cell log grid a median hops a whole cell easily.
       Two thirds of a cohort is not a cohort. ice's independently reported 0.536 is a third variant: its 125,128
       pulses **include rescue pulses**, which the scorer excludes (118,761); with rescues in, the figure is 0.558.
       Three numbers, one statistic, all arithmetically right — state the sample AND the filter beside any of them.
     - **The corrected picture is coherent and it is NOT about timing**: the twins' pulses start rising on time and
       reach their peak on time, then spread the same carbohydrate over a longer window at a lower peak. Duration and
       peak height are one defect with one sign, which is exactly what too LOW an Erlang transit order looks like.
     - **It supports `ge_order` 3 for a better reason than L 625 gave.** Order 3 moves both real rows toward the
       corrected targets (dur_h 1.876 → 1.853 / 1.803 against 1.577; peak_per_g 1.043 → 1.072 / 1.090 against 1.190)
       and leaves the matched row untouched at 0.622. It does not overshoot anything. The TIR cost (L 622, 623) is
       unchanged and still the reason it is Pete's call, but the appearance case for it is now measured against
       correct targets rather than stale ones.
     - **Even at order 3 the duration gap is only a sixth closed** (1.876 → 1.803 against a target of 1.577), so
       order alone is not the whole mechanism.
     - **Instrument check, with the ground truth only this role has** (`resid_tools/label_vs_truth.py`): on
       **isolated** pulses the labeller reads peak 58.1 min against the twins' TRUE `ra` peak of 69.2 — about 16%
       early. (The duration half of this check, "184 against 204", is **WITHDRAWN** — see L 628: it is a window
       statistic, not a pulse duration.) So the labelled peak is not the body's, on either side; the rows are fair
       labelled-to-labelled, and **a labelled target must never be used to calibrate the body's appearance
       directly.**
     - **That check itself nearly produced a phantom**: measured over ALL pulses the apparent instrument bias was
       37.3 against 66.8 min (−44%), because a second pulse inside the 4-hour window owns the true-`ra` argmax. The
       isolation filter cut it to −16%. Any statistic that integrates forward over hours needs an overlap filter
       before it means anything. Note also that the scored median (0.622 = 37.3 min) is dominated by clustered
       pulses — isolated ones label at 58 min.

627. **`kabs` at the literature value is a NULL on the duration row it was aimed at — the appearance TAIL is not
     what the labelled `dur_h` measures — and my single-parcel sizing over-predicted it by ~20x. An unrelated,
     consistent TDD improvement came out of it, which needs the level refit before it means anything.** The arm:
     `kabs_m` 1.14 (0.05 -> Dalla Man's identified 0.057; UVA/Padova 0.21 +/- 0.21) alone (`ka1`) and with
     `ge_order` 3 (`ka2`), two draws, against the CORRECTED donor labels of L 626.

     | arm | dur_h (donors 1.577) | peak_per_g (1.190) | peak_h (0.622) | score d1 / d2 | paired SUM\|dev\| d1 / d2 |
     |---|---|---|---|---|---|
     | rf2 | 1.876 | 1.043 | 0.622 ✓ | 0.332 / 0.371 | 3.040 / 2.568 |
     | ka1 | **1.874** | 1.057 | 0.622 ✓ | **0.329 / 0.355** | 3.656 / **1.754** |
     | go3 | 1.853 | 1.072 | 0.622 ✓ | 0.336 / 0.385 | 5.137 / — |
     | ka2 | 1.814 / 1.775 | 1.076 / 1.099 | 0.622 ✓ | 0.350 / 0.427 | 4.462 / 8.500 |

     - **The stated hypothesis is refuted.** `kabs` 0.057 moved the labelled duration by **x0.999** (1.876 ->
       1.874). The single-parcel integration in the run script predicted x0.96, and correcting it twice did not
       rescue it: using the actual per-person `kempt` (0.037, not the 0.05 class default) still predicts x0.97, and
       adding the energy ceiling (`ge_kcal_max` 3) still predicts x0.98. `ge_order` 3 under-delivered the same way
       (predicted x0.92, observed x0.988), so the attenuation is shared and is not about which first-order rate binds.
     - **No appearance arm closes the duration gap.** The best is `ka2` at 1.775 against a target of 1.577, a third
       of the way, and it is the WORST-scoring arm of the four on both draws (0.350 / 0.427) and on the paired
       instrument (4.462 / 8.500). Treat `pulse_dur_h` as not addressable by the appearance path.
     - **`ka1` scores better than the reference on both draws** (0.329 / 0.355 against 0.332 / 0.371) **for a reason
       other than its rationale** — t70 (1.666 / 1.754 against 1.764 / 2.119) and t180 improve, TIR holds. The
       paired instrument SPLITS, though (3.656 against 3.040 on draw 1, 1.754 against 2.568 on draw 2), so it is not
       established; draw 3 and a refit are needed before any adoption.
     - **The one consistent effect is paired TDD**: 1.404 -> 0.824 and 1.399 -> 0.982, ~0.4-0.6 U/day on both draws,
       on the only row documented as a genuine outcome bias (L 602, 607). That is in apparent tension with L 605
       ("TDD is unreachable by a body parameter while `resid_m` is fitted to the level") — **but `bg_mean`'s paired
       deviation moves too** (1.378 -> 2.252 on draw 1, 0.210 -> 0.021 on draw 2), so on draw 1 the TDD gain may
       simply be the level drifting down. Per L 597 this cannot be judged until `lvl_resid.py` is re-run. Queued.
     - **A parameter at its literature value, replacing one fitted to a target since corrected, is worth keeping on
       the table even when its mechanism story fails** — but on the measures, not on the story.

628. **My own `label_vs_truth.py` duration column is INVALID and L 626's "~10% short" instrument claim with it: a
     twin's true `ra` is never zero between meals, so "minutes until 90% of cumulative appearance in a window" is a
     statistic about the WINDOW, not about a pulse.** Widening the window from 240 to 480 min moves the "true
     duration" from ~204 to ~410 min — it simply tracks the window — and the isolation filter then leaves 16-24
     pulses across 4-7 people, so the wide setting cannot adjudicate either. The PEAK column survives (an argmax
     inside the window, on isolated pulses: labelled 58.1 min against a true 69.2), but read it as window-sensitive
     too. **Withdraw the duration half of L 626's instrument finding**; the labeller may or may not read durations
     short, and this script cannot say. A pulse-duration measure needs a defined end (a return to a local
     appearance floor), not a share of a window's integral.

629. **The `kabs` TDD gain was the level, exactly as predicted: the `resid_m` refit hands it straight back. Fifth
     sighting of L 605, and `kabs` 0.057 is NOT adopted.** The prediction was recorded in `run_kr.sh` before the
     run — "if the TDD gain is level-mediated it returns to ~1.4 after the refit" — and it did, on both draws:

     | arm | paired TDD dev | paired bg_mean dev | SUM\|dev\| | score |
     |---|---|---|---|---|
     | rf2 / rf2_5k / rf2_9k | 1.404 / 1.399 / 1.670 | 1.378 / 0.210 / 1.769 | 3.040 / 2.568 / 4.128 | 0.332 / 0.371 / 0.406 |
     | ka1 (no refit) | **0.824 / 0.982 / 1.445** | 2.252 / 0.021 / 0.530 | 3.656 / 1.754 / 3.647 | 0.329 / 0.355 / 0.413 |
     | ka1 REFITTED (3 rounds) | **1.330 / 1.381** | 1.767 / 0.341 | 3.227 / 2.488 | — |

     - **Unrefitted, `kabs` 0.057 improved paired TDD on all three draws** (0.4–0.6 U/day) — the most consistent
       signal any single parameter has produced on that row. **Refitted, it is back at 1.330 / 1.381 against the
       reference's 1.404 / 1.399.** The refit raises `resid_m` to hold each donor's level and Loop re-commands the
       insulin. So the gain was never a lower insulin NEED at the donor's level; it was a lower level.
     - **L 605 now has five independent sightings** (sensitivity, dynamics, the pair, load, and gut absorption).
       Treat it as settled: **no single body parameter can move TDD while `resid_m` is fitted to the level alone.**
       (**Correction to this lesson as first written**: I called the two-parameter fit "the only route left". It is
       not a route at all — it was already run in L 605 (`resid_m` <- level, `twin_isf_mult` <- TDD, `tdd_isf.py`)
       and rejected in L 606, because TDD is unreachable by a body parameter, so the fit drove `twin_isf_mult` to its
       clip bounds and cost `acf_zero_min`, `circadian_amp` and `night_cv` consistently on all three draws. The real
       open question is L 606's: a second fitted parameter needs a target that is both REACHABLE and signal-bearing,
       and neither TDD (signal-bearing, unreachable) nor t70 (reachable, noise-dominated) is.)
     - **`kabs` 0.057 is not adopted.** It is a null on the duration row it was aimed at (L 627), its one consistent
       gain is the level, and everything else is inside the draw scatter (score mean 0.366 against 0.370, paired mean
       3.019 against 3.245 — better on two draws of three, which L 444 rejects as noise). The literature argument for
       0.057 over 0.05 stands on its own, but it buys nothing measurable, so the reference keeps 0.05 and `kabs_m`
       stays available as a documented null.
     - **Method, and it nearly cost a false finding: always run the SAME-DRAW control before reading a rho.**
       `ka1_9k`'s per-person TIR rho is 0.467 against 0.815 / 0.850 on draws 1 and 2, which looks like the candidate
       destroying the ranking. It is not — `rf2_9k` on the same draw reads **0.450**. Draw 3 is simply a bad draw for
       per-person ranking across every row (bg_mean 0.556, t70 0.406). A rho compared across draws is meaningless.
     - Housekeeping: a frozen tree archived before a new script exists cannot run it — `paired_dev.py` failed inside
       the job and had to be re-run from the live tree. Freeze AFTER adding the tooling the job calls, or call such
       tools from the live tree deliberately.

630. **L 606's open question has a negative answer on the obvious candidates: none of the five outcome rows is both
     reachable-independently-of-the-level and signal-bearing, so a second fitted parameter has no good target and
     `twin_isf_mult` should stay on t70.** L 606 asked for a target that is both REACHABLE (body parameters move it,
     or the fit runs to its clips) and SIGNAL-BEARING (not dominated by the draw), and named per-person t54 and TIR
     as candidates. Both are now measured from arms already on disk — 39 draw-3 arms for leverage, the reference's
     three draws for noise, all on `twin.csv`'s paired deviation (`resid_tools/target_screen.py`):

     | row | leverage (IQR across 39 arms) | noise (ref sd across draws) | ratio | r with `bg_mean` | verdict |
     |---|---|---|---|---|---|
     | `tir` | 1.557 | 0.402 | **3.88** | **−0.768** | highest leverage, but **59% of it is the level** |
     | `bg_mean` | 2.662 | 1.573 | 1.69 | — | `resid_m` already owns this |
     | `tdd` | 0.320 | 0.156 | 2.05 | +0.491 | known false positive — see below |
     | `t70` | 0.126 | 0.115 | 1.10 | −0.053 | reachable, noise-dominated (confirms L 602) |
     | `t54` | 0.033 | 0.037 | **0.89** | +0.175 | **RULED OUT: the draw moves it as much as any body parameter** |

     - **t54 is eliminated as a fitting target** — leverage BELOW the draw noise. That half of L 606's question is
       settled: a fit against it would chase the draw.
     - **TIR, the other candidate, fails for the opposite reason.** Its raw leverage-to-noise is the best of the five
       (3.88), but it correlates at −0.768 with the level, so 59% of that leverage is `bg_mean`'s, which `resid_m`
       already fits. Its level-independent leverage is 0.654 against a noise of 0.402 — ratio ~1.6, no better than
       t70's position.
     - **The screen's own limitation, stated because it produces one known false positive**: leverage across arms
       cannot tell genuine from level-mediated reach. `tdd` reads 2.05 "usable" here, yet L 629 showed by refit that
       the one parameter that moved it did so entirely through the level. So read this screen WITH the `bg_mean`
       column, and treat a high ratio with a high |r| as unproven. (`tdd`'s r of +0.491 is the screen's weakest
       point: the refit test is decisive where this projection is not.)
     - **Leverage here is an UPPER BOUND for any single parameter**, since the 39 arms carry different mechanisms.
       A row no heterogeneous set of 39 arms can move beyond the draw noise certainly cannot be moved by one
       parameter; the converse does not follow.
     - **Consequence: do not add a second fitted parameter.** The status quo (`resid_m` <- level, `twin_isf_mult`
       <- t70) is not obviously improvable on these five rows, and L 606 already measured what happens when a fit is
       pointed at an unreachable target. If this is revisited, the target should come from OUTSIDE the outcome rows —
       something with mechanism-specific leverage and low draw noise — not from this list.

631. **The exercise limit's "missing measurement" exists but covers 13% of donors, so it cannot close a cohort band —
     and the mechanism I was going to add instead is refuted by the literature. Both routes to the 6-8 MET band are
     now shut.** L 551, 556, 564 record the 6-8 MET activity band at −13 against the donors' −21.5, blamed on
     per-person aerobic capacity being a prior (`metmax` lnN(9, 0.25) with an age decline, uncorrelated with the
     person). Two things were checked.

     - **The form change I proposed is counter-evidenced.** L 565 says the band trade needs a form change, and the
       obvious one was to let plasma-glucose uptake fall off as the anaerobic share rises (a substrate crossover), so
       that raising C1 could deepen 6-8 without fighting the surge at >= 8. **Romijn 1993 says the opposite**: at 25 /
       65 / 85% VO2max, plasma glucose tissue uptake INCREASES with intensity, as does muscle glycogen oxidation —
       the crossover is fat-versus-carbohydrate, not plasma-glucose-versus-glycogen. So uptake genuinely keeps rising
       and the model's structure (uptake monotone, EGP surge above threshold) is right. Not implemented.
     - **Per-person capacity IS measurable, from `HKAverageMETs` on the donors' own workout bouts** — and which
       statistic matters:

       | statistic | corr with log bout count | split-half (22 donors, >= 20 bouts) | verdict |
       |---|---|---|---|
       | max bout METs | **+0.783** | — | **unusable — it measures how OFTEN they exercise** |
       | p90 bout METs | +0.350 | **+0.790** | usable: a stable person trait, spread 4.6-9.8 METs |
       | median bout METs | +0.114 | — | least confounded, but it is habit not ceiling |

     - **But coverage kills it: only 22 of 168 donors (13%) have >= 5 bouts with METs.** Implemented anyway as
       `templates.add_metmax_own` + `--enable met_own` (off by default), and then measured before spending a run:
       **6 of 112 twins change and the cohort mean metmax moves x1.0047.** A predictable no-op, so no arm was run.
       Do not re-run it expecting an effect; the facility is there for a future cohort with better workout coverage.
     - **The wiring is deliberately one-sided** (`max(draw, anchor)`), because the p90 is the intensity CHOSEN and so
       a lower bound on capacity: a donor whose p90 is 4.6 METs may be unfit or merely unmotivated, and the data
       cannot tell. Setting `metmax = anchor` would use the full per-person signal for those 22 donors but would
       understate capacity for the sedentary — an identifiability problem, not a tuning choice.
     - **Reclassify the limit**: the 6-8 MET band is not "awaiting a measurement" — the measurement exists, is sound
       for the donors who have it, and reaches too few of them to move a cohort statistic. Closing it needs either
       workout records for most of the cohort or an intensity prior conditioned on something every donor has.

632. **The change harness silently ignored every `--set` knob added after 2026-10-28, so an e-pool arm could be a
     perfect no-op that the scorer still printed a plausible ratio for. L 613's `sg_h_lo` half is RETRACTED.**
     `arm2.py` did `sys.path.insert(0, HERE.parent / "frozen2/analysis")` — a hard-coded frozen tree that takes
     precedence over `PYTHONPATH`, so the tree a change run actually executed was fixed at Oct 28 whatever the
     launcher set. A newer knob rides along in `enable`, the old `cohort.py` never reads it, and **both arms of the
     comparison run identically**.

     | arm | knob | in `frozen2`? | variant tir / t70 | real? |
     |---|---|---|---|---|
     | `rf2e_s` | (reference) | — | +7.53 / +1.80 | — |
     | `sn_e` | `si_norm` 1.0 | yes (world.py) | +6.32 / +1.54 | **real** |
     | `hl_e` | `sg_h_lo` 0.0019 | **no** | +7.53 / +1.80 | **NO-OP** |
     | `sw5_e` / `sw0_e` | `csf_sd_w` | **no** | identical | **NO-OP** (60/60 events byte-identical on `truth.bg`) |

     - **What is retracted**: L 613 resolved two pending decisions on 580 events. The `si_norm` half stands —
       `frozen2` has `si_norm`, `sn_e`'s numbers genuinely differ, and the conclusion (NO) is unaffected. The
       `sg_h_lo` half — "neutral on change prediction" — is an **artifact of the arm not running**, and sg_h_lo's
       change response is now simply **unmeasured**. Its cohort result (closes t70 on draw 2, overshoots on draw 1)
       was run through `cohort.py` on a current tree and is unaffected.
     - **Detection, since the scorer gives no warning**: the printed `variant` values are identical between a no-op
       arm and the reference (and `mean BG median` too), while the ratio still differs in the second decimal —
       `score_change.py`'s point ratio is stochastic enough to move without any input change, so **the ratio alone
       cannot reveal a no-op**. Compare `truth.pkl`'s `truth.bg` across the two arms; that is bit-stable (L 586).
     - **Fixed**: `arm2.py` now honours `ARM_TREE` (defaulting to `frozen2`), and the re-run builds `frozen3` from
       HEAD. The re-run script checks for the no-op BEFORE scoring, so a repeat is caught rather than interpreted.
     - **The general shape — a frozen tree is a silent version pin.** It has now bitten three ways in one session: a
       tree frozen before a script existed could not run it (L 629), a tree frozen before a knob existed ignored it
       here, and a stale `.done` sentinel from an earlier job made a watcher fire before its job had started. **Any
       harness that pins its own code must say so where the launcher can see it, and any new knob needs a positive
       control — an arm that MUST differ — before its result is read.**

633. **`git add -A` stages a STALE SUBMODULE POINTER, and that broke clean builds of `main`.** Commit 1d916cfa
     (a C4 threshold change, LESSONS 553) also moved `LoopAlgorithm` from c35b73b back to 9b5f3e5, because this
     worktree's submodule checkout was behind and `git add -A` at the repo root stages that difference as a real
     change. The engine's `generatePrediction` call needs c35b's `iceDoses` parameters, so a clean checkout of `main`
     stopped building; the trio role found it and restored the pointer in 7668fbde.

     - **Nothing in my own workflow would have caught it.** This role's commits are documentation and Python under
       `analysis/`; the submodule is invisible to every check I run, and `git status` reads CLEAN once the stale
       pointer is committed, because the index then agrees with the stale checkout. The regression is only visible
       as `git ls-tree HEAD LoopAlgorithm` against `origin/main`'s.
     - **Practice, from now on:** stage explicit paths — `git add docs analysis` — not `-A`, in any worktree with a
       submodule. Before a commit that used `-A` anyway, check `git ls-tree HEAD LoopAlgorithm` against
       `git ls-tree origin/main LoopAlgorithm` and run `git submodule update` if they differ.
     - **The `--ff-only` publish rule is what limits the damage** (AGENTS.md): my branch recorded 9b5f3e5 while
       `main` had c35b73b, so the next `git -C <main> merge --ff-only` would have REFUSED rather than silently
       regressing the fix. The rule earns its keep here — do not work around a refusal by merging the other way.
     - Recovered by merging `origin/main` (bringing 7668fbde) and then `git submodule update --init`, which checked
       out c35b73b; `git status` clean and `git ls-tree HEAD LoopAlgorithm` now matches `main`.

634. **Both open arms of 2026-11-01 come back negative on the real harness: `sg_h_lo`'s cohort t70 gain does NOT
     transfer to the change response, and the per-person meal-spread fit is NOT what damps it (L 544's trade does not
     exist on `rf2`).** Job 156 re-ran the three e-pool arms that L 632 found to be silent no-ops, with `arm2.py`
     honouring `ARM_TREE` and `frozen3` built from HEAD. The no-op check passed first: all three differ from `rf2e_s`
     on 60 of 60 events, so these are real arms (`runs/.../noop_check_sw2.log`, `score_sw2_epool.log`, 580 scored
     events).

     **`hl2_e` — `sg_h_lo` 0.0019 with its insulin suppression. Field / variant ratios (field = 1.0, higher = more
     damped), against the reference `rf2e_s`:**

     | row | rf2e_s | hl2_e | rho rf2e_s | rho hl2_e |
     |---|---|---|---|---|
     | mean | 1.33 | **1.43** | +0.33 | **+0.26** |
     | TIR | 1.28 | **1.40** | +0.16 | **+0.13** |
     | t70 | 1.15 | **1.15** | +0.17 | **+0.12** |
     | t54 | 0.56 | 0.82 | +0.04 | +0.16 |

     Pre-edit level +3.3 -> **+6.3** mg/dL against the field. So the cohort and the change response **disagree**, which
     `run_sw2.sh` recorded in advance as the interesting outcome: the mechanism closes the t70 LEVEL row on the cohort
     (L 596: draw-2 gap 0.325 -> 0.034) and leaves the t70 RESPONSE ratio bit-flat at 1.15 while costing the mean and
     TIR response, all three correlations, and the starting level. t54's ratio moves toward 1.0, but t54 is a guard,
     not a target. **`sg_h_lo` stays off, now on both halves**, and L 632's "change response UNMEASURED" is closed.
     L 613's retracted claim was right in substance on t70 and too kind elsewhere: the honest statement is *neutral on
     t70, worse on mean, TIR and every correlation*.

     **`sw5b_e` / `sw0b_e` — `csf_sd_w` 0.5 / 0.0, weakening the per-person meal-spread fit.** The prediction was that
     the ratios move toward 1.0 as the fit is weakened. **Refuted — they move AWAY:**

     | row | rf2 (1.0) | sw5b (0.5) | sw0b (0.0) |
     |---|---|---|---|
     | mean ratio | **1.33** | 1.47 | 1.44 |
     | TIR ratio | **1.28** | 1.25 | 1.28 |
     | t70 ratio | **1.15** | 1.55 | 1.28 |
     | pre-edit level | **+3.3** | +9.1 | +9.7 |

     And the cohort cost is the one already measured, confirmed on both draws: paired SUM|dev| 3.040 -> 5.165 ->
     10.168 (d1) and 2.568 -> 7.451 -> 9.648 (d2); twin-donor TIR rho 0.815 -> 0.681 -> 0.425 (d1), 0.830 -> 0.735 ->
     0.456 (d2). **A large per-person cost for no response gain: `csf_sd_w` stays at 1.0.** L 544 measured its trade on
     the sd3 lineage, where the DYNAMIC residual was on; `rf2` dropped that residual and took the damping with it
     (L 592: t70 response 3.51 -> 2.17), so the spread fit is no longer the binding term. **A finding about a damping
     source does not survive the removal of another damping source — re-read it on the current reference, which is why
     this arm was run rather than quoted.**

     **Method note, a third sighting of L 610.** The weighted cohort score barely separates these arms — d1 0.309 /
     0.334 / 0.304 (sw0 nominally the BEST), d2 0.357 / 0.365 / 0.372 — while the paired instrument moves by 3x and
     the twin-donor TIR rho halves. A change that destroys per-person fidelity can read level or better on the
     weighted score. Judge per-person changes on `twin.csv`, never on the score alone.

635. **The glucose-effectiveness draw is out of its own evidence range on the high side: 47% of the cohort is drawn
     above the top of a range the evidence base records as PER PERSON.** Found while setting up the SG arm, and it is
     a soundness defect independent of any target. `person.py` draws `sg` as lnN(0.0045 /min, 0.5) and
     `evidence/17` called that "inside UVA/Padova's 0.0013-0.0047". But `evidence/05` records that range as
     **0.0013-0.0047 per person** (a plant impulse fit) — the spread of individual values, not a bracket on the
     centre. The lognormal puts **47% of people above 0.0047**, with p95 at **0.0102, 2.2x the top of the range**.
     The claim was true of the median alone. Read as a per-person bracket the evidence implies

     | | current draw | implied |
     |---|---|---|
     | median | 0.00450 | **0.00247** = sqrt(0.0013 x 0.0047), i.e. `sg_mult` **0.55** |
     | log-sd | 0.50 | **0.39** = ln(3.615) / (2 x 1.645), the range as 5-95% |

     so the draw is **1.8x too high and 1.3x too wide**. **Corroborated independently and more strongly by ice's
     LEARNED background force at 0.0015/min = 3x too high, which also shows the error is concentrated on the HIGH
     side — see L 636, and read `sg_mult` 0.40 as the central estimate rather than the extreme.**
     `evidence/15` independently carries a standing unactioned
     check pointing the same way — Del Prato 1997 has T1D mass-action self-correction at ~1/3 of healthy, with the
     note "check that the sim's SG / GEZI term is T1D-sized". **Rule: a lognormal whose MEDIAN sits inside a
     per-person range is not inside that range.** Check the coverage, not the centre, whenever a draw is justified by
     a measured spread — and check whether the cited range is a range of per-person values or of reported centres,
     because the two license completely different distributions.

     **Why it matters beyond bookkeeping.** SG is the insulin-INDEPENDENT share of glucose disposal, so it sets how
     much of a settings change glucose can respond to at all: holding appearance, dG/dI = −SI·G / (SG + SI·I·…). The
     twins respond at 0.75 of the field on the e pool (L 634 left mean 1.33, TIR 1.28, t70 1.15 with every named
     candidate eliminated), i.e. an effective denominator ~1.33x too large, and SI is fitted per donor from their own
     glucose response. **SG is the one structural term with slack, and the algebra fixes its sign in advance** — the
     first candidate on this gap for which that is true. Queued as a two-value screen, `sg_mult` 0.67 (0.0030,
     mid-range) and 0.40 (0.0018, near the floor), bracketing the evidenced 0.55, with the e-pool arms deliberately
     run on UNREFIT templates so the level drift works AGAINST a positive result (`run_sg.sh` records the asymmetric
     reading rule: better-despite-drift is real, flat-or-worse is ambiguous and needs the refit).

     **Both prior SG rejections were on the LEVEL, and both predate `resid_m`.** L 208 raised the centre off 0.003
     because it "left the level +6 and its excursions too persistent"; L 349 / 356 rejected `sg_mult` 0.7 / 0.5 at
     c349 for mean 160.9 / 163.9 and TIR 69.2 / 67.0 — while t54 went to **0.190% against the donors' 0.190%,
     exactly**. A level objection is exactly what the residual-level refit now absorbs (L 597), so neither rejection
     transfers to the current reference. Neither was ever run on the change response.

636. **SG cannot be measured from this donor pool — three routes are closed, one of them already by ice — but ice's
     LEARNED background force corroborates L 635 independently, at 3x rather than 1.8x, and says the defect is a
     SHAPE error concentrated on the high side.** Two routes tried here before finding ice lesson 140 had done the
     third:

     - **ICE against glucose in quiet closed-loop windows** (clean, undisrupted, no carb entry or manual bolus in the
       prior 4 h, outside labelled pulses + 120 min, G in [100, 180]). The slope comes out **positive** — the wrong
       sign for self-correction — because `ice` carries the insulin model's residual and Loop's dosing makes glucose
       and insulin activity collinear at **r +0.5 to +0.7**. At high glucose Loop has dosed hard, so the modelled
       insulin effect is strongly negative and ICE must be positive to reconcile.
     - **The same regression controlling for insulin activity and IOB** is WORSE, not better (slope +0.56 -> +2.07
       mg/dL/h per mg/dL, implied SG −0.02 to −0.07 /min, physiologically impossible). With that collinearity the
       controls absorb the signal. **A control cannot rescue a regressor the controller determines.**
     - **Insulin-free windows.** `no_insulin` is a LOCAL-DAY, RECORD-based flag (`ice_gen/extract.py`: a day with CGM
       and zero recorded insulin), not a physiological one. Over 21,098 h on 32 donors the mean glucose inside those
       windows is only **+3.3 mg/dL** above each donor's own rest, and NEGATIVE for 11 of 32 — i130 averages 111
       mg/dL over 575 h of "no insulin". A genuinely insulin-deprived T1D rises to 300-400 within hours, so these are
       overwhelmingly delivery off the record (pumpless Loop). Only i056 (+151, mean 379) and i068 (+80, mean 247)
       look real, and selecting windows BY glucose level biases the very regression they would feed.

     **ice got there first and cleaner** (ice LESSONS 140b, `sg_free.py`): 2,503 stretches, 19,013 h on 33 pilot
     donors, **median velocity 0.0 mg/dL/h at median glucose 156** — the decisive diagnostic, better than the
     level-delta above — concluding "no SG reading is possible from these data, so SG's prior rests on the
     literature". Check the other roles' lessons for a measurement before building the instrument.

     **The corroboration (ice LESSONS 140a) is the valuable half.** The generator's learned glucose-dependent
     background force, probed by raising the glucose input 40 mg/dL and reading the slope of the predicted mean
     background, has a sustained slope b/(1−a) of **−0.09/h = 0.0015/min**, against additive's prior of 0.0045/min =
     **−0.27/h**. Two independent lines now say the same thing, and they bracket it:

     | line | implied SG median | vs the 0.0045 draw |
     |---|---|---|
     | L 635, the per-person range read as a bracket | 0.00247 (`sg_mult` 0.55) | 1.8x too high |
     | ice 140a, learned background force | 0.0015 (`sg_mult` 0.33) | 3.0x too high |

     The queued screen's bracket (`sg_mult` 0.67 and 0.40) spans both, so **0.40 is the central estimate, not the
     extreme** — read it that way. Both are plausibly bounds rather than points: ice flags the same confound that
     closed the routes above ("where Loop doses to glucose, the TDD ISF rule likely absorbed any high-side uptake"),
     which biases a LEARNED slope LOW, while the literature centre is biased high; the truth sits between, which is
     where L 635's 0.00247 falls.

     **The shape finding, which reframes the mechanism.** The learned force is not a smaller version of ours, it is a
     differently shaped one — by glucose band: below 90 **−0.17/h**, 90-130 −0.07, 130-180 −0.04, 180-250 −0.02,
     above 250 ~0. "Defense-shaped: large near lows, about **10x below the prior above 180**." A linear −SG·(G − Gb)
     gives one slope everywhere, so **a uniform `sg_mult` cut is the wrong correction**: it would thin the low-side
     force, which is already the weakest part of the model (L 563/589 want MORE sub-basal response, sized ~3x either
     existing mechanism). What the shape asks for is a weaker HIGH side and an intact-or-stronger low side — and the
     model already has those as separate named components: `ge_split`'s A1b hepatic autoregulation (`sg_h`, above Gb
     only) against A1a peripheral mass action (`sg_p`), with `sg_h_lo` extending below. **That is the adoption arm:
     cut the high-side term, not the scalar.** It also predicts the change-response gain the uniform cut is being
     screened for, and for the right reason — most of a settings edit's glucose response happens in 130-250, exactly
     where the learned force is ~10x below the prior. The uniform screen still answers "does SG magnitude move the
     response at all", which is the question worth one job; the split is the follow-up.

637. **`ge_split` CANNOT make the shape L 636 asked for — its high side is structurally stronger than its low side.
     The measured shape is a SATURATING insulin-independent uptake, which is the same treatment κ already gives the
     insulin-mediated path, and at the evidenced parameters it reproduces all five of ice's learned bands without
     fitting anything to them.** L 636 concluded "cut the high-side term (`sg_h`), not the scalar" and named `ge_split`
     as the adoption arm. Reading the code settles that it is the wrong arm, and the right one is cheaper.

     - **Why `ge_split` cannot do it** (`physiology.py` 431-434): with it on, the insulin-independent slope is `sg_p`
       below Gb and `sg_p + sg_h` above, because A1b is modelled as the liver WITHHOLDING output above basal — an
       ADDITION to disposal. So the high side is ≥ the low side by construction, whatever `sg_h` is set to, while the
       measured profile falls 8x from the low band to 180-250. Cutting `sg_h` to zero does not make the shape; it only
       flattens `ge_split` back to its own `sg_p`, which at 0.0022 / vg = **0.00117 /min (0.070 /h)** is 2.4x WEAKER
       than the measured low band. Tabulated against ice L 140a's learned slopes, `ge_split` is wrong in BOTH
       directions — 2.4x too weak below Gb and 15x too strong above it — which is exactly why L 548 rejected it for
       too many lows. The "now the indicated route again" of L 636 is withdrawn.

     - **What the shape actually is.** A force whose slope FALLS with glucose is a saturating uptake, and the model
       already has that form — for the other path. `kappa` 0.15 makes the glucose that insulin-mediated uptake acts
       on rise at only 15% of the excursion above Gb, with `low_prop` keeping it proportional below (LESSONS 7,
       Bergman / UVA Michaelis-Menten). The insulin-INDEPENDENT term next to it is `sg * (g - gb)`, perfectly linear
       in both directions. That asymmetry is unmotivated: both are glucose-driven uptake into the same tissues.

     - **At the evidenced parameters it fits, with nothing fitted to the target.** `sg_kappa` (new, default 0 =
       unchanged) applies κ's treatment to the insulin-independent term. Slope per hour, by ice's own bands:

       | band | ice learned (of0) | current (`sg` 0.0045, linear) | `sg` 0.00247 + `sg_kappa` 0.15 |
       |---|---|---|---|
       | below 90 | 0.170 | 0.270 | 0.148 |
       | 90-130 | 0.070 | 0.270 | 0.114 |
       | 130-180 | 0.040 | 0.270 | 0.022 |
       | 180-250 | 0.020 | 0.270 | 0.022 |
       | above 250 | 0.000 | 0.270 | 0.022 |

       Neither parameter was chosen against this table: `sg` 0.00247 is L 635's bracket median from the per-person
       literature range, and 0.15 is the κ the insulin path already carries. The current linear term is wrong by
       0.10-0.27 /h in every band and has no gradient at all; the shaped form tracks the profile within 0.044 /h at
       its worst band. Two parameters from elsewhere landing on a five-band profile is the strongest evidence in this
       thread so far.

     - **Third independent line, and it is a DIRECT test: ice lesson 146.** A literature-strength SG (0.0045, our
       prior median) was added to the generator's plant and the network retrained on both seeds: held-out TIR bias
       -5.3 / -6.5 against -0.7 / -3.0, t70 +1.24 / +1.73 against +0.45 / +0.36, own-settings level -4.9 / -6.2
       against +1.6 / -2.7, and no change-prediction gain on 62 edits or 52 switches. ice's reading: "a
       literature-strength SG adds a restoring force the TDD-ISF ICE already holds." **That transfers to additive,
       because additive's ISF comes from the same ICE yardstick on the same closed-loop pool** — and L 636 measured
       the mechanism in our own data: corr(G, insulin activity) is +0.53 to +0.71 across donors, which is exactly how
       glucose-dependent disposal loads onto a fitted insulin effect. So the high-side term is plausibly
       DOUBLE-COUNTED with our own fitted ISF, and a weak insulin-independent high side is what a model with a
       data-fitted ISF should have. The double-count argument and the shape argument point the same way.

     - **The honest caveat, stated before the run.** ice flags that the TDD-ISF rule may have absorbed high-side
       uptake, which biases their LEARNED high-side slope low — and the high bands are where `sg_kappa` mostly acts,
       so the shape claim rests partly on a lower bound. It is also a KINK at Gb, not a smooth saturation, and it
       over-predicts the 90-130 band (0.114 against 0.070) for that reason; a Michaelis-Menten form would fit better
       and needs its own evidence, so it is not built. If the cohort prefers a bigger high side, `sg_kappa` should be
       larger, not the form abandoned.

     - **The arms, nested with the queued uniform screen.** Job 160 runs `sg_mult` 0.67 / 0.40 at `sg_kappa` 0, so
       with `sk1` = `sg_kappa` 0.15 alone (shape only, magnitude untouched) and `sk2` = `sg_kappa` 0.15 + `sg_mult`
       0.55 (both, the table's column), the four arms SEPARATE magnitude from shape, which neither alone can do.
       Prediction recorded now: the uniform cut buys change response and spends the low side (its cancellation guard
       covers that); `sk1` buys the same response with LESS low-side cost, because it cuts only where a settings
       edit's glucose response lives (130-250) and leaves the sub-basal force L 563/589 want strengthened. If `sk1`
       beats both uniform arms on the e pool AT a smaller low-side cost, the shape reading is right and the scalar
       reading is wrong.
     - **Verified to bite in the full step path, not just the CSV** (the L 554 / 633 trap): a body held open-loop from
       G 200 for 6 h reaches 329 at `sg_kappa` 0 and 431 at 0.15, so the weaker high side is doing what it says. That
       also previews the cohort cost — highs become less self-correcting, so expect t180 to rise and Loop to spend
       more, and expect the `resid_m` refit to reabsorb the LEVEL part of it (L 597). The change response is a dG/dI
       effect, not a level one, so that is the part which should survive the refit.
     - **The obvious physiological account of the saturation is RULED OUT by arithmetic, so `sg_kappa` has no
       mechanistic derivation and must not be presented as having one.** The tempting story is that part of SG is
       glucose-induced suppression of hepatic output, which is bounded because EGP cannot fall below zero, so its
       contribution to the slope must die out at high glucose. It does not die out anywhere near the right place: at
       `egp_b` 2.5 mg/kg/min and VG 1.88, exhausting EGP at ice's own low-band strength needs (G − Gb) = **469
       mg/dL**. The same number is why `ge_split`'s one saturating element is inert — its EGP floor
       `min(sg_h·VG·(G−Gb), max(EGP, 0))` binds only at **G 469**, i.e. never in the physiological range, which is a
       second and independent reason cutting `sg_h` cannot make the shape. So the physiological content of the
       measured saturation is non-linear hepatic autoregulation and/or saturating uptake, which this model does not
       express and the literature in hand does not size. `sg_kappa` rests on the structural symmetry with κ and on
       ice's measured profile, and on nothing else.
     Code: `sg_kappa` in `physiology.py` (`_sg_excess`), plumbed in `world.py` from `--set`; default 0, so every
     existing run is bit-unchanged. Registry: A1d in COMPONENTS.md; evidence in `evidence/17-measured.md` § A1.

**638. The damped change response is a SHAPE error in glucose effectiveness, not a magnitude error — and the
magnitude arm's apparent gain was entirely its own level drift.** Jobs 160 and 161 ran the 2x2 L 637 designed:
`sg_mult` 0.67 / 0.40 at `sg_kappa` 0 (magnitude), and `sg_kappa` 0.15 with and without `sg_mult` 0.55 (shape).
All six arms verified real (no-op and knob checks). On the e pool's 580 edit events, field / variant, field = 1.0,
higher = more damped:

| arm | what it changes | mean | tir | t70 | t54 | pre-edit level |
|---|---|---|---|---|---|---|
| rf2e_s | — | 1.33 | 1.28 | 1.15 | 0.56 | +3.3 |
| sg7_e | sg x0.67, both sides | 1.29 | 1.18 | 1.27 | 0.80 | +10.1 |
| sg4_e | sg x0.40, both sides | 1.28 | 1.18 | 1.26 | 0.57 | +15.5 |
| **sk1_e** | **`sg_kappa` 0.15, high side only** | **1.06** | **1.06** | **1.08** | 0.76 | +19.1 |
| sk2_e | `sg_kappa` 0.15 + sg x0.55 | 0.98 | 0.95 | 1.19 | 0.82 | +20.5 |

- **The magnitude route is dead, and it is dead for a reason worth keeping: its gain was its own level drift.**
  `dG/dI = -SI·G / (SG + SI·I·…)` is PROPORTIONAL TO G, so an arm whose pre-edit level sits higher must respond
  more to the same proportional edit with no mechanism at all. `score_change_lvl.py` (in `change_e/`) decomposes
  it — the level-only expectation is `ratio_ref x (level_ref / level_arm)` on the arms' own median pre-edit mean
  glucose (rf2e_s 143.5, sg4_e 153.5, sk1_e 157.0). **sg4's observed mean ratio is 1.25 and its level-only
  expectation is 1.25**: the whole apparent gain is the drift, to two decimals. On TIR, 1.16 observed against
  1.20 expected — the same. And on t70 it is WORSE than level predicts (1.27 against 1.04), which is the uniform
  cut thinning the sub-basal force L 563/589 want strengthened, exactly as job 160's cancellation guard said it
  would. A magnitude cut has no structural effect on the response.
- **The shape route is real at a FIXED level.** sk1's observed mean ratio is 1.05 against a level-only expectation
  of 1.22, TIR 1.07 against 1.17, so the form carries 1.22 -> 1.05 and 1.17 -> 1.07 after the drift is taken out.
  Per unit of glucose the response rises 1.16x (slope / level 0.1425 against rf2's 0.1226). Re-fitting each arm's
  slope with its OWN pre-edit mean as a covariate gives the same answer (sk1 1.06, sg4 1.27), so the conclusion
  does not depend on which correction is used. **The magnitude arm reproducing its own confound to two decimals
  is what validates the correction** — it is an internal control, not an assumption.
- **And the form alone is right: `sk2` OVERSHOOTS.** Adding the uniform cut on top takes mean to 0.98 and TIR to
  0.95 — past the field — and puts the low-side damage back (t70 1.19 against a 1.00 level expectation). So the
  pair BRACKETS the field, `sg_kappa` 0.15 alone is the configuration, and the extra magnitude cut is not wanted.
  Two independent reasons now say the same thing: the e pool brackets it, and ice L 140a's bands are matched at
  `sg_kappa` 0.15 with `sg` left where it is.
- **160's own saturation was the first sign, misread at first.** `sg_mult` 0.67 and 0.40 are indistinguishable on
  every ratio despite one cut being 1.5x and the other 2.5x. That looked like "the high side is exhausted"; it was
  "there is no mechanism here at all, only level", and the two readings were separated by the decomposition above
  rather than by more compute. The discriminator had been recorded before 161 ran (sk1's mean ratio below ~1.22 =
  shape is a real further lever) and 1.05 settles it.
- **Still unmeasured: the cohort cost.** 161's cohort arms ran on the UNREFIT templates, so sk1 carried a +13
  mg/dL level error and every level-fed row collapsed (score 0.309 -> 0.440 / 0.357 -> 0.434, bg_mean 151 -> 164,
  t180 25.8 -> 36.9, TIR 72.2 -> 61.6, TDD 41.9 -> 45.8). None of that is interpretable before the `resid_m` refit
  (L 597). Refit round 1 ran inside 161; job 162 runs rounds 2-3 and scores the converged arm on three draws.
  Two rows are NOT level-fed and are the real cost to watch: **bg_cv** 34.2 -> 38.8 (donors 34.6) and
  **`acf_zero_min`** 60 -> 70 (donors 40). The low side is already fine unrefit — t70 1.973 / 1.920 against sg4's
  2.362 / 3.043, `min_below70` exactly the donors' 20.0, lows/day 1.083 against rf2_5k's 1.250 — which is the
  shape's whole point. Paired per-person ranking was better even at the wrong level (rho_tir 0.856 / 0.843 against
  0.815 / 0.830; rho_t70 0.665 against 0.631).
- **`acf_zero_min` moved on an SG arm**, which L 594 / 617 said only gastric-emptying shape does: 60 -> 67.5 /
  70 as the high-side force weakens. Job 160's header had predicted it would be unmoved and that this would void
  L 208's second objection ("excursions too persistent"); it is corroborated instead. Confounded with the level
  until job 162, but the direction is what a weaker restoring force must do.

**Trap this produced: a change-response ratio is meaningless without its arm's own pre-edit level.** Every arm
compared on the e pool before this one drifted +3.3 to +9.7, small enough that the ratios could be read directly;
`sk1` drifts +19.1, and at that size the drift alone moves the mean ratio by 0.11. Read `score_change_lvl.py`'s
level-only expectation beside every ratio from now on, and treat an arm whose observed ratio equals that
expectation as having NO mechanism whatever its raw number looks like.

**639. `sg_kappa` closes the change response and wrecks the distribution, and the cause is the LEVEL FIT, not the
physiology — the two clauses of the goal now disagree on one component.** Job 162 ran refit rounds 2-3 (|gap| p50
12.7 -> 3.9 -> 2.2, twin-donor rho 0.99) and scored the converged arm against rf2 on three draws. All three arms
verified real.

| row | donors | rf2 (1000 / 5000 / 9000) | skf |
|---|---|---|---|
| bg_mean | 151.9 | 151.0 / 148.2 / 152.1 | 151.8 / 150.9 / 157.9 |
| tdd | 38.7 | 41.9 / 42.6 / 42.7 | 41.4 / 43.8 / 43.0 |
| **bg_cv** | 34.6 | 34.2 / 35.4 / 35.1 | **40.6 / 41.5 / 42.0** |
| **t70** | 1.60 | 1.76 / 2.12 / 1.51 | **3.38 / 3.76 / 2.58** |
| **t54** | 0.190 | 0.124 / 0.232 / 0.148 | **0.396 / 0.479 / 0.282** |
| **lows/day** | 1.00 | 1.00 / 1.25 / 0.88 | **1.79 / 2.08 / 1.46** |
| tir | 71.9 | 72.2 / 71.3 / 69.3 | 68.5 / 68.9 / 65.4 |
| acf_zero_min | 40 | 60 / 55 / 60 | 65 / 65 / 70 |
| score | — | 0.309 / 0.357 / 0.397 | 0.427 / 0.477 / 0.510 |

- **The level prediction held exactly, so none of the cost is the level.** bg_mean lands on the donors' on draws
  1-2 (and closer than rf2 on draw 2) and TDD is level or better. What the refit could not hold is DISPERSION:
  CV +6 points, t70 and lows/day roughly DOUBLED, t54 1.5-2.5x, score +0.11 worse, on every draw. `acf_zero_min`
  is worse at a held level too, so L 208's second objection is confirmed as a real effect and not a level artefact.
- **The cause is the instrument.** Two candidates are ruled out by arms in hand. It is NOT the sub-basal force:
  `sk1` leaves `sg` at its default below Gb and cuts only the high side, and its lows still doubled. It is NOT the
  controller over-dosing runaway highs: TDD is flat (41.4 / 43.8 / 43.0 against 41.9 / 42.6 / 42.7). What is left
  is the level fit. Holding the donor's mean after removing 85% of the restoring force above Gb costs `resid_m` a
  mean of **-20.43 mg/dL/h against rf2's -7.69** (median -12.03 against 0.00) — ~12.7 mg/dL/h of extra CONSTANT
  downward drift per person. **A constant drift is not a restoring force**: it holds the mean and widens both
  tails, highs because nothing pulls them back and lows because the drift keeps pulling after the insulin has
  landed. Mean right, CV +6, both tails up is exactly that signature.
- **This is the converse of L 597 and belongs beside it.** L 597: a gain that runs through the mean is handed back
  by the refit. This: a change to the RESTORING FORCE is converted by the refit into a distributional cost,
  because the only instrument the fit has is a constant. `resid_m` can hold a level; it cannot stand in for a
  feedback term. Any future candidate that alters SG, κ, or anything else that acts proportionally to the glucose
  excess must be judged on CV and the tails after refit, never on the mean.
- **The evidenced configuration would cost MORE, not less — and L 638's phrasing needs this correction.** L 637's
  band match is at `sg` 0.00247 WITH `sg_kappa` 0.15, and 0.00247 = 0.0045 x 0.55, so the ice-band-matched arm is
  **`sk2`**, not `sk1`. `sk1` runs the sub-basal force at 0.27 /h against ice's 0.17, 1.6x too strong. So the arm
  that landed on the field's change response is not the one the band evidence picks, and the one it picks weakens
  the sub-basal side as well — `sk2`'s unrefit t70 was already 2.332 / 2.317 against `sk1`'s 1.973 / 1.920. Its
  refit was not run: it starts further from the donors on the row that already fails.
- **Verdict: `sg_kappa` stays off by default, and the choice goes to Pete.** It is the only mechanism ever found
  that closes the damped change response (L 638, mean 1.33 -> 1.06 with the level confound removed), and at a held
  level it doubles the lows. t54 and lows/day are safety axes, where AGENTS.md's rule is that a win on one metric
  costing the other is not a win — so this is not a case the 2026-11-01 "level but better explained" rule covers,
  and it is not mine to decide. Both sides are on record and the arm is one `--set sg_kappa=0.15` away.

**640. Three results that close the form route on SG, correct a parameter I had misread, and turn up the first
sizing of the post-nadir term L 600 asked for.** All from arithmetic and reading, no new cohort arms.

- **A smoother saturation cannot buy back L 639's cost, and that is settled without running it.** L 637 left the
  form open ("a kink at Gb, not a smooth saturation; a Michaelis-Menten form would fit better and needs its own
  evidence"), and ice L 140a's four bands are that evidence. Fitting forms to them (band-averaged over the Gb
  prior, `runs/2026-10-31-additive-gesplit/fit_sgkm*.py`): the kink reaches RMS 0.0251 /h, MM anchored at Gb is WORSE at 0.0319, and
  **MM with a free breakpoint fits essentially exactly, RMS 0.0015** (0.170 / 0.072 / 0.038 / 0.020 against ice's
  0.17 / 0.07 / 0.04 / 0.02) — with the breakpoint running to the bottom of the range, i.e. the saturation is in
  ABSOLUTE glucose with no basal anchor. So a 17x better form exists. **It does not help**, because what sets
  L 639's cost is not the shape but the total force removed, and that is pinned: weighted by the twins' own
  glucose dwell distribution (806,440 min of ground truth, mean 149), the restoring force is x0.25 of the default
  for `sk2`, x0.25 for the best kink, x0.25 for MM-at-Gb and **x0.22 for the near-perfect free-breakpoint fit** —
  every band-faithful configuration lands within x0.22-0.25, and all of them below `sk1`'s x0.46, which already
  cost 12.7 mg/dL/h of constant drift and doubled the lows. **ice's profile pins the dwell-weighted
  insulin-independent force to about a quarter of our prior; the dispersion cost follows from that quantity, so no
  parameterisation of A1d avoids it.** Do not spend another arm on the shape of this term.
- **κ's live median is 1.0, not 0.15 — I misread the dataclass default, and the "both disposal paths saturate"
  idea it suggested is void.** `physiology.py` declares `kappa: float = 0.15`, but `person.py:285` draws
  `kappa = kappa_mult * exp(N(0, 0.4))` with `kappa_mult` 1.0, so every sampled person gets κ median 1.0 — L 303's
  adopted Bergman value, from Best 1981 read in full. The insulin-mediated path therefore ALREADY scales fully
  with glucose, and the tempting story for L 639's runaway highs (that `sg_kappa` leaves nothing removing glucose
  faster as glucose rises) is simply false. **Trap: never read a live parameter from the dataclass default** —
  `person.py` overrides most of them per person, and the two disagree by 6.7x here. Check a built person's value,
  as the `--enable k=v` and `BEHAVIOR_COLS` traps already require for template columns.
- **ice's bands ARE the insulin-independent force, so L 635-639's comparison is sound.** ICE is observed change
  minus the modelled insulin effect, so the force ice fits to it has insulin removed. Their own caveat is the one
  already recorded in L 637: where Loop doses to glucose, a TDD-ISF rule that absorbs high-side uptake biases the
  HIGH bands low. Checked because κ 1.0 means our total restoring force is SG + X·κ, and had their profile been
  the TOTAL, three lessons would have been comparing unlike quantities. It is not.
- **NEW, and on a different limit: the learned force is DIRECTION-dependent, and that sizes the term L 600 said
  was required.** ice L 140a's probe raises glucose by D = +40 to get the band profile above, and records that
  **lowering it (D = −40) gives about TWICE that slope below 130**. So the donors' restoring force is roughly 2x
  stronger when glucose has been pushed DOWN than when it has been pushed up, at the same level. L 600 states the
  open requirement exactly: "the requirement is a term acting AFTER the nadir, during the climb", and every
  `sg_h_lo` variant failed because a (Gb − G)-proportional term "peaks AT the nadir and lifts it". A
  direction-dependent force is not level-proportional, so it is NOT excluded by that rule — it acts on the way
  down and during the climb and not at a level, which is the shape L 575 and L 594 also ask for. This is the first
  quantitative sizing of it (x2 below 130) from a measurement rather than a literature search, and it comes from
  the same probe that produced the SG bands, so it costs nothing to ask for in more detail. Handoff written:
  `docs/handoffs/2026-11-02-additive-ice-direction-asymmetry.md`. It does NOT resolve the standing evidence
  request (a study lowering glucose below basal at basal insulin in T1D), which is about the sub-basal
  MAGNITUDE; this is about its direction dependence.

**641. ice's reply withdraws most of L 640's direction lead and, more usefully, shows the band profile I had been
fitting is BIASED LOW — the corrected profile picks a smooth form that keeps the near-low defense while cutting
the high side, which is the first configuration of A1d that could plausibly survive both halves.** (ice reply
2026-11-02, from the saved L 140a probe CSVs plus a new `probe_bg_asym.py`; their handoff reply, no retraining.)

- **The "2x on lowering" is mostly level CURVATURE, not direction, and the residual is bounded.** Binning both
  directions by the midpoint of the span CROSSED — so the two perturbations are compared over the same glucose
  levels — the asymmetry is about **1.0 near lows** and **1.3-1.6x at 90-180**, against the 2x that the
  base-level binning suggested. ice's reading: "a stateless force, steeper at low glucose (convex in level),
  accounts for most of the 2x", and their 1.5x is an upper bound because the force is steepest across 90-130 so
  curvature inside a bin still inflates it. **So L 640's lead is largely withdrawn**: near lows, which is where
  L 600 wants a post-nadir term, there is no sign gain at all. Also measured: H = 1 slopes are 1.5-2x the H = 3
  slopes in BOTH directions, and H = 3 and H = 6 match — so the fast part depends on RECENCY, symmetrically, and
  nothing accumulates past 3 h. The probe moves only the raw bg channel and holds `bg_trend`, `bg_pred30`,
  `low30` and `heading_low` at their real values, so it cannot see a response to the recent RATE or to the depth
  already reached; a trend-consistent probe would be needed and ice say it is runnable without retraining.
- **The profile L 635-640 fitted is biased low, because the same curvature biases the D = +40 reading.** ice's
  same-span bands are 1.2-1.7x stronger in every band: **0.235 / 0.118 / 0.053 / 0.024 /h** against the
  0.17 / 0.07 / 0.04 / 0.02 those lessons used. Everything resting on the weaker numbers has to be re-read, and
  one conclusion flips outright: **`sk2` — which L 639 called "the evidenced configuration" — runs the near-low
  force at 0.148 /h against the corrected 0.235, i.e. 37% TOO WEAK**, which is the obvious reason it had the worst
  lows of any arm. The evidence never asked for the sub-basal force to be cut; the uniform `sg_mult` in `sk2` did
  that as a side effect of fixing the high side.
- **The corrected profile picks a SMOOTH form, and it is the one shape that does both things.** Michaelis-Menten
  saturation in ABSOLUTE glucose, fitted to the unbiased bands: `sg` 0.00403, half-saturation 63.2 mg/dL above a
  full-strength threshold of 80.4 — **RMS 0.0008 /h** (the kink reaches 0.0251, MM anchored at Gb 0.0319). Its
  profile is 0.235 / 0.118 / 0.053 / 0.026, so it holds the near-low force at **0.242 against the default's
  0.270** — within 13%, no low-side defense lost — while cutting 130-250 five- to tenfold, where a settings
  edit's glucose response lives. Neither kink can do both: `sk1` keeps the low side but only reaches 0.206 at
  90-130 (against 0.118) and `sk2` buys the high side by thinning the low side.
  **WRONG, corrected in L 642**: 0.242 is the LOCAL SLOPE near lows, not the force a low feels. The term applies
  `excess = F(G) - F(Gb)`, whose span from Gb down to 65 crosses the saturated region above `sg_g0`, so the force
  at G 65 is **0.177** - two thirds of the default, not 90% of it.
- **Implemented as `sg_km` / `sg_g0`, with the excess taken as F(G) − F(Gb)** so the term's zero stays exactly at
  Gb however low the threshold sits — the basal balance is untouched, which is why `sg_kappa`'s kink could not
  place a breakpoint below Gb at all. Verified before queueing: the band profile is reproduced in the real step
  path (RMS 0.0008 /h, max 0.0015), excess(Gb) = 0 exactly for all three forms, the default is a BIT-EXACT no-op
  over G 40-400, and the knob bites (open loop 6 h from G 200: 329.5 default, 431.1 `sk1`, **437.0** smooth).
- **ice's own LESSONS 159 converges on the same shape from the other side.** Their generated person cancels about
  half of any lasting level change, which is the push-back on settings edits, and their fix judges the level
  against an adapting own average faded out below 120 so that near lows the level stays absolute. Their summary —
  "about half of the slow level-holding force has to go for the change response to be right; the part that should
  stay is the absolute force near lows" — is exactly this form's shape, reached independently on a different model.
- **Queued as job 164 with the predictions on record.** The honest position is that the level debt is NOT clearly
  smaller: dwell-weighted over the twins' own glucose distribution the smooth form keeps x0.34 of the default
  force against `sk1`'s x0.46 and `sk2`'s x0.25, but it is WEAKER than `sk1` above 250, so the open-loop excursion
  from 200 runs slightly further. Which of those dominates decides the arm, and it cannot be settled on paper —
  which is the point of running it. What IS predicted: the change response should improve about as `sk1`'s did
  (the cut at 130-250 is comparable or deeper), and the low-side cost should be SMALLER than both kinks, because
  this is the only form that leaves the sub-basal force essentially at the default.
  **The second prediction is REFUTED and its premise was false (L 642)**: `_sg_excess` returns `g - gb` unchanged
  below Gb, so `sk1` already leaves the sub-basal force at the FULL default (0.270 /h at G 65), and the smooth
  form is the weaker of the two there. The low side came out worse than both kinks on all three draws.

**642. The smooth form's low-side prediction was BACKWARDS, and the reason closes the whole A1d mechanism class:
the cost is the dwell-weighted force removed, whatever shape removes it, and the restoring force that prevents a
low sits in the 90-180 band — not at the nadir.** (job 164, `164_sm.sh`; arms `sm1_e` on the e pool's 580 events,
`sm1`/`sm1_5k` unrefit, `smf`/`smf_5k`/`smf_9k` after three `lvl_resid` rounds; `force_cmp.py` in the run dir.)

- **It ran clean.** No-op check "real arm" on all 60 e-pool events and all three cohort draws, the knob check
  shows `sg_km=63.2,sg_g0=80.4,sg_mult=0.896` on every arm, `sm1` has no cached people, and the refit converged
  (|gap| p50 13.9 -> 2.7, twin-donor rho 0.97). So every number below is the arm, not the control.
- **CHANGE RESPONSE: replicated on mean and TIR, WORSE than the reference on t70.** Level-adjusted
  (`score_change_lvl.py`, never the raw ratio) the smooth form carries mean 1.21 -> **1.06** and TIR 1.16 ->
  **1.05**, matching `sk1`'s 1.22 -> 1.06 and 1.17 -> 1.08. But t70 goes 1.01 -> **1.24** against `sk1`'s 1.03 and
  rf2's 1.09 — the variant responds +1.58 where the field responds +2.00, so the low-side response is now the most
  damped of any arm. Its one gain is `rho_t70` +0.24, the best measured, but the ratio is the row that matters.
- **LOW SIDE: worse than both kinks, on all three draws, which is the opposite of the prediction.**

  | row | donors | rf2 | skf (kink) | smf (smooth) |
  |---|---|---|---|---|
  | t70 | 1.599 | 1.76 / 2.12 / 1.51 | 3.38 / 3.76 / 2.58 | **3.97 / 3.93 / 2.91** |
  | lows / day | 1.000 | 1.00 / 1.25 / 0.88 | 1.79 / 2.08 / 1.46 | **1.92 / 2.00 / 1.54** |
  | t54 (guard) | 0.190 | 0.12 / 0.23 / 0.15 | 0.40 / 0.48 / 0.28 | **0.58 / 0.70 / 0.48** |
  | bg_cv | 34.65 | 34.2 / 35.4 / 35.1 | 40.6 / 41.5 / 42.0 | 41.2 / 41.2 / 42.1 |
  | score | | 0.309 / 0.357 / 0.397 | 0.427 / 0.477 / 0.510 | **0.453 / 0.540 / 0.532** |

  The level is held exactly again (bg_mean 151.3 / 150.8 against the donors' 151.9 on draws 1-2), so none of this
  is the level. **t54 at 0.58-0.70 against the donors' 0.190 is 3-4.7x the reference on a guard row** — AGENTS.md
  treats an unusually large rise in t<54 as disqualifying on its own.
- **WHY it was backwards: I compared the smooth form's LOCAL SLOPE near lows with the kink's SPAN-AVERAGED force.**
  The simulation applies `sg x excess(G)` with the excess taken as F(G) - F(Gb), so the force a low actually feels
  is the average over the span from Gb down to G — and that span crosses the saturated region between `sg_g0` 80.4
  and Gb ~119. Measured in the real step path over 806,440 min of rf2 ground truth:

  | arm | G 65 | G 90 | G 130 | G 180 | G 250 | dwell-weighted | x default |
  |---|---|---|---|---|---|---|---|
  | rf2 default | 0.270 | 0.270 | 0.270 | 0.270 | 0.270 | 0.2700 | 1.00 |
  | `sk1` kink 0.15 | **0.270** | **0.270** | 0.054 | 0.040 | 0.040 | 0.1249 | 0.46 |
  | `sk2` kink + x0.55 | 0.148 | 0.148 | 0.030 | 0.022 | 0.022 | 0.0687 | 0.25 |
  | `smf` smooth | **0.177** | **0.131** | 0.085 | 0.059 | 0.041 | 0.0876 | 0.32 |

  So L 641's "0.242 against the default's 0.270, no low-side defense lost" is wrong: the force at G 65 is
  **0.177**, two thirds of the default. And the premise that this is "the only form that leaves the sub-basal force
  essentially at the default" is wrong the other way — `_sg_excess` returns `g - gb` UNCHANGED for d <= 0, so
  **`sk1` leaves the low side at the full default by construction**, and the smooth form is the weaker of the two
  below 130. There was never a low-side distinction to test.
- **THE CLASS IS CLOSED, and now with a mechanism rather than an arithmetic bound.** Order the four arms by the
  dwell-weighted force they keep — 1.00, 0.46, 0.32, 0.25 — and the cohort cost orders with it monotonically,
  across two forms with quite different shapes. L 640 predicted this from the integral alone; it is now measured on
  a second form. **No parameterisation of A1d escapes it**, because band-faithfulness to ice's profile IS a
  constraint on the integral. `sg_kappa` and `sg_km` both stay off by default. Do not spend another arm here.
- **The L 639 and L 640 readings are the same finding, but NOT the same number.** `resid_m`'s fitted mean goes
  -7.69 (rf2) -> -20.43 (`skf`) -> **-20.96** (`smf`), so the drift the refit must supply orders exactly as the
  force removed does, and the lows order with both. They are co-monotone by construction. They are not an
  identity: the force lost dwell-averages to ~4.8 mg/dL/h between rf2 and `skf` while the drift rises 12.7, about
  2.6x more, because the refit is holding a LEVEL inside a closed loop rather than replacing a flux — Loop's own
  response is part of the balance (TDD is flat across all three arms, 41.9 -> 41.4 -> 40.9 on draw 1, so the
  controller is not dosing more).
- **The useful finding is for L 600, and it is a direct measurement: the nadir force has almost no leverage over
  t70; the mid-band force has all of it.** Below Gb, `sk1` is bit-identical to rf2 — 0.270 /h at G 65 and at G 90
  — and its t70 still roughly DOUBLES. Every bit of that extra low time is bought by what happens ABOVE Gb. So the
  term that keeps a descent from becoming a low acts in the 90-180 band on the way DOWN, not at the bottom. This
  explains, from the opposite direction, why every `sg_h_lo` variant of L 596-600 fixed duration and broke
  penetration: a term peaking at the nadir is acting where there is no leverage. **Amend L 600's requirement**: it
  is not only "a term acting AFTER the nadir" — a term acting BEFORE it, during the descent, is the one the
  measurement supports, and the model's existing linear SG is what currently supplies it.
- **What this does to the question with Pete.** It does not make it moot, it narrows it: there is no version of
  A1d that buys the change response without the lows, so the choice is strictly (a) leave it off, or (b) enable
  `sg_kappa` 0.15 for change-prediction work only, the way `ex_abs` is used for exercise — never on the cohort
  reference. The third option, holding the level with something glucose-dependent instead of `resid_m`'s constant,
  is now the only live research direction and it is OUTSIDE this component.
- **The follow-on is implemented and queued as job 165 (A1e, `sg_rate`).** The trilemma A1d leaves is that a
  band-faithful LEVEL force is needed for the change response and costs the lows, and that no level-keyed shape
  escapes it. A RATE-keyed force is a different object on exactly the two axes that matter: it is
  **mean-preserving** (the flux is `sg x sg_rate x (G - G_slow)`, exactly 0.000000 at steady glucose of 70 / 119 /
  180 / 250), so the `resid_m` level refit cannot convert it back the way it did five level-mediated gains; and it
  **does not resist a settings edit** (pin glucose at a new level and the force decays 7.26 -> 4.38 -> 2.65 ->
  0.97 -> 0.13 mg/dL/h over 4 h as `G_slow` follows). So it could supply the descent brake A1d's cut removes
  WITHOUT handing back A1d's change-response gain — the one configuration in which the band evidence becomes
  adoptable at all. It is also the first mechanism in the model that acts asymmetrically in TIME around a peak
  rather than at a level, which is what L 575 concluded the missing fall / rise term must do, and the only
  candidate besides `ge_beta` with a route to `acf_zero_min`. The sharpest prediction is the level debt: it should
  be ~0 on the unrefit pair, and if bg_mean drifts materially then the term is not mean-preserving inside a closed
  loop and the whole rationale collapses. The row at risk is the meal tail, since a fast post-meal rise is
  precisely what it brakes. Magnitude is UNMEASURED — `sg_rate` 1.0 is chosen to be visible, not to be right — and
  ice's trend-consistent probe is asked for it in
  `docs/handoffs/2026-11-02-additive-ice-rate-dependent-force.md`.

**643. ice's rate probe refutes the keying I asked for and supplies something better: the donors' restoring force
has TWO STATES, and my model has been running the FALLING one all along — which resolves L 642's trilemma and
re-reads L 635-636.** (ice LESSONS 161: 60 donors, 1,186 held-out points, two trainings, the last hour of glucose
ramped from −2 to +2 mg/dL/min with `bg_trend` / `bg_pred30` / `heading_low` / `low30` recomputed; their branch
`ice` commit `4086c500`, per-point CSVs on gamepc under `runs/2026-11-01-ice-stateabl/`.)

- **There is no force keyed to dG/dt.** With the glucose channels moved and the ICE history held at its real
  values (their arm A), background ICE shifts by at most 2 mg/dL/h across the whole ±120 mg/dL/h range, `dICE/dr`
  is +0.7 and −0.7 in the two trainings — opposite signs, both near zero — and the falling / flat level-slope
  ratio I asked for is **0.75 and 1.01**: no effect and no agreement on sign. Below 90 a fast RISE adds +9 to +12
  (a treatment still acting) while a fast fall gives −1 to −3. So the question as I posed it is answered no.
- **There IS a fall-state gain, keyed to the recent counteraction.** With the ICE history moved consistently too
  (their arm B), the level slope in 90-130 is **−0.29 / −0.28 /h after an hour of falling against −0.13 / −0.12
  flat — a gain of 2.2x / 2.4x** — and ~45% of the imposed velocity carries into the next predicted ICE, which is
  momentum, not braking. In 130-180 the flat slope is near zero so no ratio is stable there.
- **Arm B is the measurement that transfers and arm A is not.** A state where glucose fell over an hour but the
  counteraction history says nothing caused it cannot occur in a self-consistent body, so arm A is off-manifold
  and a network's response there is weak evidence about mechanism; arm B's positive is strong. My body is
  self-consistent by construction, so `sg_rate` keyed to (G − G_slow) is a defensible REDUCED FORM of arm B: in a
  trajectory the body itself produced, a fall IS the record that the non-insulin forces dropped. ice's own reading
  is that the keying is to the counteraction and that the drop decays (~45% persists one step), which is a
  sharper mechanism than mine and the thing to build if the reduced form works.
- **MY MODEL HAS ONE STATE, AND IT IS THEIR FALLING ONE.** Measured on the arms' own traces
  (`two_state_force.py`, 96,158 twin-minutes falling through 90-130 at ≤ −0.3 mg/dL/min):

  | arm | 90-130 flat | 90-130 falling | gain |
  |---|---|---|---|
  | rf2 | 0.270 /h | 0.270 /h | 1.00x |
  | `sk1` kink | 0.270 | 0.270 | 1.00x |
  | `smf` smooth | 0.114 | 0.114 | 1.00x |
  | **donors (ice arm B)** | **0.13** | **0.29** | **2.2-2.4x** |

  Every restoring force in my body model is a function of the level, so the gain is 1.00 by construction. rf2
  therefore **matches the donors' FALLING slope (0.270 against 0.29) and is ~2x their FLAT one.**
- **So "SG is too high" (L 635, 636) was comparing two different states.** The prior was set against the
  flat/unconditional band profile, and the 90-130 band is not uniformly too strong — it is about right for falls
  and 2x too strong when glucose is steady. That is not a small correction: it is the difference between "cut the
  force" and "make it state-dependent".
- **It resolves L 642's trilemma, and the resolution PREDICTS the result I already have.** A uniform or high-side
  cut lowers both states at once, so it fixes the change response — a settings edit is a sustained, quasi-steady
  level shift, i.e. the FLAT regime — and removes the brake on descents, which is the doubled t70. Check it
  against the two forms already measured: the smooth form cut 90-130 to **0.114**, right for flat and HALF what a
  fall needs, and it had the **worst lows of any arm** (t70 3.97 / 3.93); `sk1` left 90-130 at **0.270**, near the
  falling value, and its lows were **better** (3.38 / 3.76). **The two forms' low-side ordering is predicted by
  their 90-130 force**, which is the consistency check that makes the reading credible rather than merely
  available.
- **Queued as job 167, sized from the measurement with nothing fitted.** Flat state: the L 641 smooth form, which
  already reproduces ice's flat bands at RMS 0.0008 /h. Fall state: `sg_rate`, whose size is set by the deviation
  the twins actually reach — median (G − G_slow) **−25.8 mg/dL while falling against −1.6 flat**, which is also
  what makes the term inert in the flat state. `sg_rate` 0.55 gives **flat 0.114, falling 0.247, gain 2.17x**
  against their 0.13 / 0.29 / 2.2-2.4x; `sr2` at 0.80 brackets above (0.308, 2.70x). The control is already run:
  `sr1` differs from `sm1` by `sg_rate` alone. **The prediction that decides it** is that t70 comes back toward
  rf2's 1.76 / 2.12 while the smooth form's change response (1.06 mean, 1.05 TIR level-adjusted) is kept, because
  the rate term is transparent to a sustained level shift. **The isolation arm `rt1`** (the term alone, full
  baseline) carries the sharpest falsifier: its level debt should be ~0, and if bg_mean drifts materially the term
  is not mean-preserving in a closed loop and this whole class loses the L 597 immunity that makes it worth
  compute. **The row at risk is the meal tail** — a fast post-meal rise is braked too, and ice's arm A hints their
  gain may be fall-only, in which case the next form is a one-sided gate.

**644. ice's own fair test, answered: a drop in my body's non-insulin forces keeps ~95% of itself five minutes
later, against the donors' ~45% — a second structural gap, independent of the two-state one, and it is the
mechanism that fits the standing low-side limit (excursion DURATION).** `momentum.py` in
`runs/2026-10-31-additive-gesplit`, rf2 draws 1 and 2.
- **The test ice named** (their L 161): "whether your body's non-insulin forces after an hour-long fall persist
  more than about 45% into the next step", from their arm B's `d ICE / d r` = +26 / +28 mg/dL/h per mg/dL/min,
  which they read as "a fall made by a drop in those forces decays: about half of it is left at the next step".
- **It is NOT the regression of our force on our glucose velocity, and that mistake was made and discarded first.**
  `dG/dt` is mostly MADE of this force, so that slope is the identity in disguise: measured, it comes out at 0.88
  of the velocity in 90-180, which would be ~1.0 if the insulin term were constant. It says nothing about a
  response to motion. The quantity ice's reading asks for is how long a DROP in the force lasts.
- **Measured as the one-step persistence of the force's deviation from its own level-conditional mean.** The
  non-insulin force is `F = 60 * ((egp + ra) / vg - sg * excess(G))` per minute from `truth.pkl`; the deviation `e`
  is `F` minus the person's own mean `F` in that 5 mg/dL glucose bin, so the measure cannot be the force's level
  dependence in disguise. Then the AR slope of `e(t+5)` on `e(t)`, and separately ice's own wording — of the
  minutes where the force had dropped at least 5 mg/dL/h below its level norm, the share still there one step on.

  | state | AR slope `e(t+5)` ~ `e(t)` | share of a DROP kept at +5 min |
  |---|---|---|
  | rf2, fell >= 20 mg/dL in the last hour | 1.048 / 1.049 | **0.937 / 0.941** |
  | rf2, flat | 1.076 / 1.049 | 0.987 / 1.003 |
  | rf2, falling, **no meal appearing** (`ra` <= 0.05) | 0.989 / 0.983 | **0.942 / 0.953** |
  | **donors (ice arm B)** | — | **~0.45** |

  Two draws, both bands, meal minutes in or out: **0.94-0.96 kept, and no state dependence** (falling 0.94 against
  flat 0.99-1.00), which is the same by-construction one-state result as L 643's force gain of 1.00x. The no-meal
  split matters because a drop in `ra` SHOULD persist — the meal is over — and it is the subset where lows happen;
  the answer does not change.
- **Why it is the mechanism L 600 has been asking for.** The standing low-side defect is excursion DURATION, 25 min
  against the donors' 20, with depth and frequency already matched; and L 642 amended the requirement to a force
  acting in the mid band before or through the nadir, not at it. A body whose dropped forces come back with a ~5-min
  half-life climbs out of a shallow low while a body that holds the dropped state keeps dwelling in it. This is also
  a DIFFERENT term from A1e: `sg_rate` steepens the level slope while glucose is moving, and does nothing to restore
  a force that has already dropped.
- **The caveat is real and it is theirs to close.** 0.45 is a one-step conditional mean from a network trained on
  noisy ICE, and ice flagged the attenuation themselves. The arithmetic: turning 0.95 into 0.45 needs
  `var(noise) / var(signal)` = 1.11, i.e. a measurement noise of **24.3 mg/dL/h on an ICE deviation whose own sd is
  23.1** in this state — noise as large as the signal. That is not absurd for ICE from 5-min CGM differences, so the
  gap is MEASURED on my side and SUGGESTIVE across the pair, not established. Asked of ice: the same persistence on
  their noise-free generated trajectories, or a reliability estimate for ICE in the 90-180 band. Do not size a
  component to 0.45 until that comes back.

**645. L 644's gap splits in two under ice's own decomposition, and only ONE half is mine: my body has no fast
component at all, while on the slow part I agree with ice's GENERATOR (39-42 min half-life) and both forward
models sit ~2x slower than donor ICE (21-23 min).** ice replied with b_k out to six steps (their L 163, commit
`b7f94af0`); `momentum.py` now reports the same decomposition on our side, rf2 draws 1 and 2.
- **L 644's size claim is withdrawn.** The donors' ~0.45 was mostly instrument: differencing makes CGM noise
  anti-correlated at lag 1, which biases `b1` DOWN and leaves `b2` onward alone, so my "var(noise)/var(signal) =
  1.11" arithmetic was the wrong correction for the wrong quantity. ice's prescription is right — compare the
  ratios from `b2` on, which regressor noise cannot touch, and never `b1`, which on our side carries no noise at
  all.

  | b_k, 90-180, fell >= 20 in the last hour | b1 | b2 | b3 | b4 | b5 | b6 | **b2/b1** | **half-life from b6/b2** |
  |---|---|---|---|---|---|---|---|---|
  | donors (ice L 163, n 730k) | 0.56 | 0.33 | 0.30 | 0.25 | 0.21 | 0.17 | **0.59** | **21 min** |
  | ice's generator, oc0 | 0.50 | 0.28 | 0.27 | 0.24 | 0.21 | 0.20 | **0.56** | **41 min** |
  | rf2 | 1.055 | 1.047 | 0.995 | 0.920 | 0.834 | 0.735 | **0.99** | **39 min** |
  | rf2_5k | 1.047 | 1.041 | 0.997 | 0.929 | 0.844 | 0.747 | **0.99** | **42 min** |

- **The real gap is the FAST part, and it is entirely mine.** Between 5 and 10 min the donors lose 41% of a force
  deviation and ice's generator loses 44%; **we lose 1%.** Two independent models of these donors have a component
  that dies inside ten minutes and our non-insulin force has nothing of the kind — every term in it is either
  level-keyed (returns only when glucose returns) or slow (gut transit, EGP suppression). That is a named structural
  absence, measured, and it is the one that fits the standing low-side DURATION defect: a deviation that dies in
  under 10 min is exactly a force that comes back during the climb out of a shallow low.
- **The slow part is NOT ours to fix on this evidence, and that is the finding that stops an arm.** Our 39-42 min
  sits on top of ice's generator's 41, not on the donors' 21. Sizing a component to the donors' slow decay would be
  tuning our body to a 2x discrepancy that the best available learned model of the same donors also shows — so
  either both forward models omit the same thing, or donor ICE carries something neither reproduces (rescue carbs
  the ICE absorbs, the ICE derivation itself, sensor processing). Asked of ice, since their generator is the
  instrument that localises it. **Do not size the slow part until that is answered.**
- **No state dependence in persistence on either side**: donors falling 0.59 against flat 0.58, generator 0.56
  against 0.46, ours 0.99 against 0.99, half-lives 39 against 38. The two-state finding of L 643 is about the force's
  LEVEL SLOPE, and it does not extend to how long a deviation lasts. A1e / `sg_rate` therefore cannot address either
  half of this: it steepens the slope while glucose moves and leaves the decay untouched.
- **Method notes.** `b_k` is the slope of `e(t+5k)` on `e(t)` where `e` is the force minus that person's own mean
  force in the same 5 mg/dL glucose bin. Both sides include meal appearance (their `e` has meal pulses as ours has
  `ra`). The no-meal subset is NOT usable for the flat state — with `ra` excluded the flat deviation drops to sd
  10-15 and is dominated by slow diurnal drift, so its ratios run ABOVE 1 (deviations grow). The falling no-meal
  rows behave (half-life 35-58 min at n 12-15k) and do not change the conclusion; quote the all-minutes read, which
  replicates on both draws.

**646. Both halves of L 645 dissolve when the INSTRUMENT is matched: our own sensor model reproduces the donors'
fast part with no fast-returning force at all, and once a sensor is in our path our whole b_k profile sits on the
donors'. What survives is small, specific and nocturnal: after the noise dies, the donors keep ~0.13 of a
deviation out to 30 min at night and our twins keep 0.04.** ice's L 164 (commit `88839178`) called the fast part
sensor noise and named the test; `fast_part.py` in `runs/2026-10-31-additive-gesplit`, rf2 draws 1 and 2.
- **The test needed no new simulation.** Donor ICE is the observed glucose rate minus a smooth insulin effect, so
  an ICE built from CGM differs from one built from truth by the DIFFERENCED SENSOR ERROR alone — the insulin term
  cancels: `ICE_cgm(t) = F_true(t) + (60/5)(eps(t+5) - eps(t))`, `eps = cgm - bg`. So the twins' own simulated CGM
  gives the matched-instrument series directly, binned by CGM level as the donors' must be.

  | b_k, 90-180, fell >= 20 in the last hour | b1 | b2 | b3 | b4 | b5 | b6 | b2/b1 |
  |---|---|---|---|---|---|---|---|
  | **ours, truth (no sensor)** | 1.048 | 1.026 | 0.953 | 0.854 | 0.747 | 0.646 | **0.98** |
  | **ours, OUR sensor in the path** | **0.620** | **0.405** | **0.274** | **0.200** | **0.163** | **0.150** | **0.65** |
  | donors (ice L 164, matched e pool) | 0.56 | 0.33 | 0.30 | 0.26 | 0.22 | 0.19 | **0.59** |
  | ice's generator | 0.50 | 0.26 | 0.25 | 0.22 | 0.19 | 0.17 | **0.52** |

- **So there is NO fast-returning force to build, and L 645's "the fast part is ours alone" is refuted by our own
  model.** Our sensor alone takes `b2/b1` from 0.98 to 0.65 against the donors' 0.59, and at night it reproduces
  their collapse too — ours 0.52 / 0.254 / 0.115 / 0.054 against theirs 0.40 / 0.09 / 0.13 / 0.14, i.e. ~90% of
  the deviation gone inside 15 min with nothing eaten and no fast force anywhere in the body. Ours is if anything
  slightly LARGER than theirs, which is the expected direction: donor ICE is derived through Loop's own smoothing
  while ours is a raw difference.
- **And the slow gap of L 645 goes too.** Matched on the instrument our profile is within 0.03-0.08 of the donors'
  at every lag, slightly MORE front-loaded rather than slower (b6 0.150 against 0.19). The 39-42 min against 21-26
  min of L 644 / L 645 was comparing a noise-free series with noisy ones. Both draws agree.
- **What is left is a NIGHT floor, and it is in the right place.** Once the noise has died (b4-b6), at night in
  90-180: **donors 0.14 / 0.14 / 0.12, ice's generator 0.09 / 0.07 / 0.07, our twins 0.054 / 0.040 / 0.040**
  (draw 2: 0.058 / 0.043 / 0.052). A small deviation in the donors' non-insulin force persists unchanged for half
  an hour at night, our twins carry a third of it, and ice's generator sits between — so **both forward models
  under-carry it, ours more.** That is not covered by ice's "fast is noise, slow is meals" reading, because this
  is measured with nothing eaten. It is also exactly where our standing limit lives: **31% of our lows fall at
  night against the donors' 22%**, and a persistent nocturnal counteraction deviation is the shape of thing that
  would separate the nights that drift low from the ones that do not.
- **The method rule this cost twice over.** (a) Never compare a persistence statistic between a noise-free series
  and a measured one — put your own sensor in the path first, which for any CGM-derived rate is a closed-form
  addition, not a rerun. (b) In a lagged-deviation statistic the lags must be built PER PERSON and BEFORE any
  state filter: shifting after the filter makes `e(t+k)` the k-th next QUALIFYING row, which can be hours later.
  That bug produced a complete, plausible, replicated table (b1 0.695, half-life 14 min) that was pure fiction,
  and it was caught only because the truth column disagreed with the per-minute measurement of the same quantity.
  Compute the same number two ways when a decomposition is new.

**647. ice's share correction is right and it SHRINKS the night residual from 0.40x to 0.61x without removing it —
and the sensor explanation they offered for it is eliminated on our side, because our night noise matches the
donors' to 2%.** ice L 165 (commit `81732a3c`); `fast_part.py` now reports the covariance metric and splits the
night variance into its persistent and short-lived parts.
- **The metric.** `b_k` is a share of total variance, so two series with different totals cannot be compared on it.
  ice's metric is `sqrt(b_k * var)` in mg/dL/h. Because we hold BOTH the truth-built and the CGM-built series for
  the same twins, we can split the total rather than assume it: the persistent part is the covariance at 20 min and
  the short-lived part is what is left of the total once it is removed.

  | NIGHT, fell, 90-180 | persistent, 20 min | persistent, 30 min | short-lived |
  |---|---|---|---|
  | donors (ice L 164-165, sd 64) | **23.9** | 22.2 | **59.4** |
  | ice's generator (sd 72) | 21.6 | 19.0 | 68.7 |
  | rf2 (sd 62.3) | **14.4** | 12.5 | **60.6** |
  | rf2_5k (sd 62.9) | 15.2 | 14.3 | 61.0 |

- **So the residual is 0.61-0.62x, not the 0.40x the slopes said** — the correction matters and L 646's "a third"
  was wrong. But it does not vanish, and the reason is the second row: **our night short-lived component is 60.6 /
  61.0 against the donors' 59.4, i.e. 1.02x.** ice's caveat ("if your sensor model is noisier than real CGM at
  night, the same share effect shrinks your slopes") is therefore answered for us — our night sensor noise is
  right, so the share effect cannot be what moved our persistent component down. It IS most of the story for their
  generator, which carries 68.7 against 59.4 (16% too much noise) with the persistent part nearly right at 0.90x.
- **Which also eliminates ice's proposed explanation of our nocturnal-lows limit.** They suggested 31% of lows at
  night against the donors' 22% might be sensor-noise size at night rather than a missing slow force — brief false
  lows a controller reacts to. Not for us: our night noise is within 2% of theirs. Whatever drives the night-lows
  excess, it is not that our twins' sensor is noisier at night than a real one. (Their own lead on their side
  stands; their generator genuinely does carry ~30 mg/dL/h of extra night noise.)
- **The limit on all of it, and the measurement that would close it.** Both sides' ICE is a DIFFERENCED series, and
  differencing autocorrelated sensor error contributes NEGATIVE covariance at every lag —
  `cov(dn(t), dn(t+k)) = -sigma^2 * rho^(k-1) * (1-rho)^2` — which eats into the covariance at 20 and 30 min on
  both sides. Our own two series show how large that is: the truth-built night persistent part is **25.5 / 26.3**
  and the CGM-built one is 14.4 / 15.2, so the instrument removes ~43% of it. Matched totals make the comparison
  plausible but not exact; what would settle it is the short-lag STRUCTURE FUNCTION of the sensor error on both
  sides, which is the lead ice has taken. Until then, read the night residual as 0.6x with the sign established
  and the size soft, and do not build to it.

**648. The twins' CGM passes ice's structure function AT NIGHT and is 18-19% too SMOOTH BY DAY at 5-15 min — and
because the sensor is the same in both windows, that localises the long-standing short-scale deficit in the BODY's
daytime motion, with a lag-resolved target for the first time.** ice's L 166 definition copied exactly;
`struct_fn.py` in `runs/2026-10-31-additive-gesplit`, rf2 draws 1 and 2, 112 twins each.
- **Definition** (theirs, unchanged): rms of `cgm(t+k) - cgm(t)` per person, median over people; base points with
  CGM in 90-180, contiguous 5-min steps only; night 00-06, day 10-22; 2nd diff = rms of
  `cgm(t+1) - 2 cgm(t) + cgm(t-1)`.

  | | 5 min | 10 | 15 | 30 | 2nd diff |
  |---|---|---|---|---|---|
  | **donors, night** (265 matched) | **4.97** | **8.20** | **10.72** | **16.32** | **5.21** |
  | rf2, night | 4.90 (0.99) | 8.36 (1.02) | 11.17 (1.04) | 17.04 (1.04) | 4.72 (0.91) |
  | rf2_5k, night | 5.27 (1.06) | 9.11 (1.11) | 12.14 (1.13) | 19.20 (1.18) | 4.83 (0.93) |
  | **donors, day** | **7.35** | **12.85** | **17.49** | **28.77** | **6.48** |
  | rf2, day | 5.96 (**0.81**) | 11.11 (0.86) | 15.47 (0.88) | 27.54 (0.96) | 4.83 (**0.74**) |
  | rf2_5k, day | 6.03 (**0.82**) | 10.72 (0.83) | 14.98 (0.86) | 26.13 (0.91) | 4.80 (**0.74**) |

- **Night passes** (draw 1 essentially exact at 0.99-1.04; draw 2 runs 6-18% jumpy, so the draw scatter is real and
  the honest read is "on target, +/- a draw"). For contrast ice's generator is 18-23% too jumpy at night and exact
  by day — the mirror image of us.
- **Day fails at the short lags and recovers by 30 min**: 0.81-0.82 at 5 min, 0.83-0.88 at 10-15, 0.91-0.96 at 30,
  with the 2nd difference at **0.74** on both draws. So the twins' daytime glucose has about the right 30-min
  excursion SIZE and too little motion inside it — which is the same defect as `acf_zero_min` (momentum reverses in
  60 min against the donors' 40) seen at a fixed lag instead of through an ACF.
- **A CONSTANT sensor term is excluded, which is the structural half of this** (reworded 2026-12-18; it read "the
  sensor is exonerated", which claims more than the design gives — see below). The same sensor model, on the same
  people, lands on the donors at night and 19% short by day; the donors' own sensor is likewise common to their
  night and their day. So no sensor contribution that is the same in both windows can produce the gap, on either
  side of the comparison.
- **Two sensor components survive that argument, and as of 2026-12-18 both are unresolved.** (1) *Rate-dependence*:
  parts of the sensor model are rate-dependent (the G7 lag x1.5 while falling), so its contribution is larger by day
  than at night, which makes the body deficit larger than 19% — but the donors' real sensors are rate-dependent too,
  inflating THEIR day roughness, which makes it smaller. Both are true and the net sign is not known; this file
  previously stated only the first half. (2) *Vendor filtering* of the reference streams attenuates high-frequency
  content, depressing the donors' day number and so making the deficit an understatement — direction known,
  magnitude unbounded at 5-15 min. eda's attempted bound (G7 against Libre 3 in the core stratum, their `eff8d7fa`)
  was WITHDRAWN: in that cohort the sensor split is the pump split (G7 Omnipod 16 of 16, Libre 3 twiist 37 of 38,
  field TIR 70.0 against 76.7), so it is a therapy contrast wearing a sensor label; and the observed differences
  RISE with lag (+0.084, +0.080, +0.142, +0.274 at k = 5/10/15/30), where filtering must act most at the shortest
  lag and fade, so the only interval clearing zero is the one least likely to be instrumental. The k = 5-15
  intervals reach +24% to +30% at their upper ends, so they do not exclude an effect larger than the 19% either.
- **So: the short-scale limit is split from a constant sensor term by measurement, not from the sensor as such.**
  The only design here that separates instrument from person is the within-person sensor switchers (eda L 33),
  which is a recorded and unverified result; the pull was declined 2026-12-18 because nothing downstream of this
  number is load-bearing. Do not write "sensor exonerated" for it.
- **Size, as the component that would close it.** Treating it as independent of what we have, the missing daytime
  rms is **4.30 / 4.20 mg/dL per 5-min step** (robust across draws), rising to 6.5-7.1 at 10 min and 8.2-9.0 at 15.
  At 30 min the two draws disagree (8.3 against 12.0) and `sqrt(k)` growth from the 5-min value predicts 10.5, so
  **the correlation time is NOT pinned** by two draws — do not specify a mean-reverting component's timescale from
  this yet. The 5-min amplitude is the solid number.
- **The meal/no-meal split cannot be done this way, and that confirms L 628.** Restricting day points to `ra <= 0.05`
  leaves only 3-8 of 112 twins with 100 base points, because `ra` is essentially never zero between meals in the
  10-22 window. Its apparent ratio of 0.50-0.56 is 3 people and must not be quoted. To ask whether the deficit is
  meal-driven, split on time since the last carb entry, not on `ra`.

**649. Job 167: the rate-keyed force does everything it was designed to do — it delivers ice's measured two states
with nothing fitted, it is the first restoring-force change that is MEAN-PRESERVING in a closed loop, and it
confirms the descent-brake reading by bringing the smooth form's t70 back — and it is still REJECTED, because what
it does to get there is suppress fast motion, which is the one thing L 648 says we are already 19% short of.**
`sg_rate` stays off; the reference stays rf2. All arms passed their no-op and knob checks.
- **The two states were delivered as sized** (`two_state_sr.log`), nothing fitted to them:

  | arm | 90-130 FLAT | FALLING | gain | fall deviation median |
  |---|---|---|---|---|
  | `sr1` (smooth + `sg_rate` 0.55) | 0.114 /h | 0.246 /h | **2.16x** | −28.0 mg/dL |
  | `sr2` (+ `sg_rate` 0.80) | 0.115 | 0.307 | 2.66x | −27.0 |
  | `rt1` (`sg_rate` 0.55 alone) | 0.270 | 0.418 | 1.55x | −24.9 |
  | **donors (ice L 161)** | **0.13** | **0.29** | **2.2-2.4x** | — |

- **The registered falsifier PASSED: the term is mean-preserving inside a closed loop.** `rt1`'s unrefit bg_mean is
  **149.5 / 148.9 against rf2's 151.0 / 148.2** — within ~1.5 mg/dL, where the A1d arms sit 11-14 mg/dL high
  (`sm1` 165.3 / 162.3, `sr1` 162.7 / 160.4). This is the first change to a restoring force that the `resid_m`
  level refit has no work to do on, i.e. the first with the L 597 immunity. Keep that: **if a low-side term is
  ever needed again, keying it to (G − G_slow) is how it survives the level fit.**
- **The descent-brake reading of L 642-643 is CONFIRMED.** Adding the fall state to the smooth form moves exactly
  the rows it was predicted to: t70 **2.362 → 1.807** and **2.524 → 2.164** (rf2 1.764 / 2.119), t54 0.213 → 0.206
  and **0.264 → 0.180** (donors 0.190), lows/day 1.167 → 1.083 and 1.250 → 1.208, TIR 61.4 → 64.5. So the smooth
  form's doubled lows WERE the missing descent brake, as predicted before the run.
- **But A1d + A1e is not adoptable, and for a reason the pairing cannot fix**: the smooth form's cost is its LEVEL
  DEBT (bg_mean 162.7 / 160.4 against the donors' 151.9), and a mean-preserving term cannot touch a level debt by
  construction. `sr1` scores 0.418 / 0.459 against rf2's 0.309 / 0.357 with paired SUM|dev| 18.0 / 22.8 against
  3.0 / 2.6. L 642 closed A1d on the dwell-weighted force integral; this closes it a second way, from the level.
- **The isolation arm is the real result, and it splits by draw in the now-familiar way.** `rt1` = rf2 +
  `sg_rate` 0.55 alone: score 0.352 / 0.358 against 0.309 / 0.357, tier 1 0.185 / 0.151 against 0.116 / 0.196 —
  **worse on draw 1, better on draw 2**, which is draw 1 being the lineage's own development draw where rf2's low
  side is already near-perfect (t70 1.764, donors 1.599) and draw 2 being where it is weak (2.119). On draw 2 it
  lands almost exactly: t70 1.640, t54 0.183, lows/day 1.000, bg_cv 34.27 against the donors' 1.599 / 0.190 /
  1.000 / 34.65. On draw 1 it overshoots (lows/day 0.875). **That is the fixed-magnitude signature of L 602 for
  the FOURTH time** after `sg_h_lo`, `cr_tau_off` and `pro_g_own`: a constant term helps the heavy draw and
  overshoots the light one, and paired per-person it is worse on both (4.485 / 2.630 against 3.040 / 2.568).
- **It is WORSE on the prediction half**, which is the half it was hoped to serve. Level-adjusted on the e pool's
  580 events: mean **1.52 against rf2's 1.35**, TIR **1.46 against 1.30**, t70 1.21 against 1.09 — more damped on
  every outcome. In hindsight that is forced: the term adds restoring force precisely while glucose is moving, and
  responding to a settings edit IS glucose moving. The change-response gain in `sr1` (mean 1.04, TIR 0.97) is the
  smooth form's, not the rate term's — `sm1` alone already gives 1.06 / 1.05.
- **The decisive argument is mechanistic and it only exists because of L 648.** A brake against fast motion
  suppresses fast motion, and it does: `fast_fall_share` G7 1.167 → 1.011 and 1.333 → 1.134 against the donors'
  2.802; `sigma_disp` 3.109 → 3.058 and 3.025 → 2.960 against 3.574; `entry_fast_fall` 5.000 → 4.762 against
  14.286. Every one of those is a row the twins ALREADY fail in the same direction, and L 648 has just measured
  that deficit lag by lag and placed it in the body's daytime motion (19% too smooth at 5-15 min, sensor
  exonerated). **So A1e asks the body to move less when the measurement says it already moves too little.** A
  component can be mechanically validated, evidenced, and still have the wrong sign for the defect that is
  actually there; that is the whole of this verdict, and `acf_zero_min` 60 → 55 on one draw does not buy it back.

**650. Three draws of the structure function: the night PASSES (ratio 0.99 / 1.06 / 1.01) and the daytime deficit
is as stable as anything this role measures (0.81 / 0.82 / 0.80 at 5 min, 2nd difference 0.74 / 0.74 / 0.76) — and
the dynamic residual, the one existing mechanism of the right shape, supplies 8-18% of it, so it is not the
answer.** The timescale is now partly pinned: the missing component's increments are POSITIVELY correlated out to
~15 min and revert by 30. `struct_fn.py` on rf2 / rf2_5k / rf2_9k and ad3 / ad3_5k / ad3_9k — no new compute, the
traces were already on disk.
- **Both rows replicate on three draws.** Night 4.90 / 5.27 / 5.04 against the donors' 4.97 (ratios 0.99 / 1.06 /
  1.01, mean 1.02) — draw 2's jumpiness was draw scatter, and the night sensor is confirmed right. Day 5.96 / 6.03
  / 5.87 against 7.35 (0.81 / 0.82 / 0.80) with the 2nd difference at 0.74-0.76 on every draw. A three-draw spread
  of 0.02 on a 0.19 deficit is unusually tight for this cohort, so **more draws are NOT the bottleneck here** — the
  bottleneck is a mechanism.
- **The missing component, sized and partly characterised** (treating it as independent of what we have, mg/dL):

  | lag | 5 min | 10 | 15 | 30 |
  |---|---|---|---|---|
  | rf2 / rf2_5k / rf2_9k | 4.30 / 4.20 / 4.42 | 6.46 / 7.09 / 6.82 | 8.16 / 9.03 / 7.73 | 8.32 / 12.04 / 7.77 |
  | mean | **4.31** | **6.79** | **8.31** | **9.38** |
  | growth exponent `p` in `k^p` | — | **0.66** | **0.60** | **0.43** |

  A random walk is `p` = 0.50. So the missing motion is SUPER-diffusive out to 15 min and sub-diffusive by 30:
  its increments are positively correlated at the short lags and it reverts by half an hour. That rules out
  independent 5-min jitter (which would give 0.50 throughout) and rules out a slow drift (which would give ~1.0),
  and points at a **mean-reverting component with a correlation time around 15-20 min, amplitude 4.3 mg/dL per
  5-min step**. Caveat kept: the 30-min column still scatters 7.8-12.0 across draws, so 0.43 is soft and √k growth
  is not excluded there.
- **The dynamic residual is the wrong instrument, which closes the obvious shortcut.** `ad3` is this reference with
  `resid_mult` 0.6 (the dynamic part ON, dropped at L 592), and it is daytime-weighted by `resid_diurnal`, so it is
  the right SHAPE. It adds 2.9 / 1.5 / 3.6 of the 18.5 / 17.7 / 19.6 mg/dL² of missing 5-min variance — **8-18%**
  — and nothing at all at night (0.99 / 1.05 / 1.00, the same as rf2). Closing the gap by turning it up would need
  `resid_mult` ≈ 1.5, two and a half times the value L 592 already rejected for damaging the twin-donor
  correlations and the change response. So the deficit needs a named component, not a bigger mystery term — which
  is what Pete's standing rule says anyway, and it is now a measurement rather than a preference.
- **What this does to the open-threads list.** The short-scale rows have been failing on every draw since c382
  with the sensor a permanent live suspect; they now have a target (4.3 mg/dL at 5 min), a timescale (~15-20 min,
  mean-reverting), a cleared suspect (the sensor, by the night row) and a cleared candidate (the dynamic residual).
  That is the best-specified open defect in the model, and it is where the next component belongs — NOT another
  draw, and NOT a restoring force, which L 649 has just shown pushes this row the wrong way.

**651. The twins' own daytime 5-min motion is strongly MEAL-KEYED — 7.04 right after a carb entry falling to 5.20
by 2-3 h — and 38% of their daytime minutes sit more than 5 h from any entry at 5.77, against the donors' pooled
7.35. So the deficit of L 648-650 is largest where the model has least to say, and one donor-side table decides the
mechanism.** `struct_by_meal.py`, three draws, the split L 648 prescribes (time since the last ENTERED carb, never
`ra`).

| minutes since the last entered carb | 0-30m | 30-60m | 1-2h | 2-3h | 3-5h | >5h |
|---|---|---|---|---|---|---|
| rf2 | **7.04** | 6.47 | 5.52 | 5.29 | 5.20 | **5.77** |
| rf2_5k | 6.63 | 6.18 | 5.59 | 5.15 | 5.49 | 5.70 |
| rf2_9k | 6.64 | 5.90 | 5.60 | 5.33 | 5.37 | 5.87 |
| share of daytime minutes | 0.10-0.13 | 0.09-0.11 | 0.15-0.17 | 0.11-0.12 | 0.15-0.16 | **0.33-0.38** |

- **The twins only reach the donors' POOLED day figure in the half hour after an entry** (7.04 against 7.35) and
  run 0.75-0.78x of it everywhere else. Meal absorption is the one mechanism supplying short-scale motion in this
  model, and it stops supplying within an hour.
- **Which makes the discriminator a single donor-side table**, requested of ice (their pipeline already has the
  local clock and clean rows this needs): the same rms by time since entry. If the donors PEAK post-meal as we do
  but higher, the missing component is in absorption or insulin action. If they are FLAT near 7.35 across the day,
  it is activity, posture or behaviour. If they are highest FAR from entries, it is unlogged eating. The three
  answers point at three different components and the table separates them in one round.
- **Why nothing is queued on it yet.** L 161 already measured the two obvious candidates and both fail on shape:
  `act_frag`'s 4-min bouts, smoothed by the 7-min activity lag, "move glucose too little and too fast", and
  grazing at 2 entries a day of ~10 g cannot supply motion at every 5-min step. L 161 guessed the wander needs a
  ~30-60 min process; **L 650's measurement says 15-20 min**, so its candidate list needs re-aiming, not
  re-running. And L 517 / 522 already rejected `graze_keep` 0.25 (score 0.407 against 0.379) and `flow_sd` 0.5
  (lows 1.13-1.29/day, t54 0.24-0.31) on the cohort — both pre-date any structure function, so the instrument is
  new, but the SAFETY rows they broke are the ones AGENTS.md does not let a win buy. Pick the mechanism from the
  donor table first.

**652. ice's donor table lands, and the daytime deficit splits into TWO components with different fates: the
multi-step part IS the appearance dispersion — gastric transit order closes the located post-entry tail, order 3
halving it and order 4 nearly removing it, with no new compute — while the 2nd difference is INVARIANT to every
appearance arm (0.74 → 0.76-0.82 against the donors' 1.00) and is the one piece nothing in the model makes.** ice
L 166/167 (273 matched e-pool donors); `struct_by_meal.py` and `struct_fn.py` on arms already on disk.
- **The donors' table answers L 651's key: peaked post-meal like ours but higher AND far longer.** Per-person rms
  of the 5-min step, day 10-22, CGM 90-180, by time since the last entered carb:

  | since entry | 0-30m | 30-60m | 1-2h | 2-3h | 3-5h | >5h | Σ|gap|, five near bins |
  |---|---|---|---|---|---|---|---|
  | **donors** | **8.86** | **8.31** | **7.23** | **6.83** | **6.65** | **6.21** | — |
  | rf2 | 7.04 | 6.47 | 5.52 | 5.29 | 5.20 | 5.77 | **8.36** |
  | `go3` (`ge_order` 3) | 7.92 | 7.14 | 6.28 | 5.70 | 5.76 | 6.32 | **5.08** |
  | `go4` (`ge_order` 4) | 8.53 | 8.06 | 6.75 | 6.05 | 6.14 | 6.76 | **2.35** |
  | `ka2` (order 3 + `kabs`) | 7.93 | 7.07 | 6.01 | 5.86 | 5.86 | 6.39 | 5.15 |
  | `gb16` (`ge_beta` 1.6) | 9.53 | 8.77 | 7.15 | 6.61 | 6.66 | 7.56 | 1.44 |
  | `ml20` (`meal_lag` 20) | 6.46 | 6.48 | 5.98 | 5.27 | 5.47 | 5.75 | 8.22 |

  The donors stay 1.14x their own >5h floor at 1-2 h and 1.07x at 3-5 h; rf2 is flat after an hour. ice's own
  reading: absorption tail or insulin action, not activity and not unlogged eating. **Measured here, it is the
  appearance dispersion** — and `meal_lag` 20, a pure time SHIFT, does nothing (8.22), exactly as L 595 predicts.
- **The overshoot is the price and it is visible in two places the deficit never was.** Order 4 pushes the >5h
  floor to +0.55 over the donors and `gb16` to +1.35; and the NIGHT row, which rf2 passes at 0.99 / 1.06, rises to
  1.04 / 1.09 (order 3), 1.08 / 1.13 (order 4) and 1.20 (`gb16`), with the night 30-min lag going 1.04 / 1.18 →
  1.22 / 1.24 → 1.34 / 1.35 → 1.55. So the order buys the near bins partly by making everything jumpier, including
  where nothing was missing. **On this instrument order 3 is the better of the two** — half the tail closed, the
  night still inside 1.09 — which agrees with L 621's independent finding that 3 is the FITTED order (labelled
  decay 59 min against the donors' 60). That is a fourth instrument landing on the same value.
- **The 2nd difference is the separable second component, and no appearance arm touches it**: 0.74 (rf2) → 0.76
  (go3) → 0.77 (go4, ka2) → 0.82 (gb16) → 0.74 (ml20), against the donors' 1.00, while the multi-step lags swing
  from 0.81 to 1.35 across the same arms. Read as an implied white-noise sigma (2nd diff / √6) the donors go
  **2.13 at night → 2.65 by day, a ratio of 1.24**, and every arm here is **flat at 1.02-1.05**. So the donors
  carry a sub-10-min component that RISES 24% from night to day and the model has none of it — either a
  rate-dependent sensor error larger than the G7 falling lag supplies (L 391), or real fast body motion. It is
  small, it is specific, and it is now clean of the appearance question.
- **What this does to the ledger on `ge_order`, which is a which-row-to-spend question for Pete.** L 617 rejected
  order 3-4 on the high side (TIR 72.2 → 68.6, t180 25.8 → 28.1) while it moved `meal_d3h` 31 → 37-39 (donors 38),
  `acf_zero_min` 60 → 50 (its best ever) and the fall / rise ratio 0.63 → 0.69; L 619-621 then established the
  appearance evidence is insulin-free, that 3 is the fitted order, and that the TIR cost is not attributable to any
  evidenced component, pointing at the controller's response. **The structure function adds a fourth row to the
  "for" side and a new row to the "against":** it closes half the located daytime deficit at order 3, and it lifts
  a night row that was previously correct. Both sides of that trade are now measured; the choice between 3.7 TIR
  points and four-plus distributional rows is Pete's, not mine, and it is the same question L 639 and L 596 put to
  him for other components.

**653. The third component is a SENSOR FORM error with a measured target, and the parameter meant for it has the
wrong shape on two counts: our 2nd difference matches the donors' when glucose is flat at night (0.94-0.98) and
falls to 0.73-0.80 once it moves, because the donors' noise grows x2.0 with rate and ours x1.3 — carried entirely
by the lag, since `fall_k` is 0.0 in every family.** New parameter `rate_k` added, default off. ice L 168 (273
matched e-pool donors, 2nd difference by |rate|); `dd_by_rate.py` on three draws.
- **In ice's exact bins** (rms of `cgm[i+1] - 2cgm[i] + cgm[i-1]`, |rate| from a WIDER window
  `|cgm[i+3] - cgm[i-3]|/30`, so the conditioning variable is not the thing measured), NIGHT — the cleanest window,
  least body motion:

  | \|rate\| | 0-0.25 | 0.25-0.5 | 0.5-1 | 1-2 | >2 |
  |---|---|---|---|---|---|
  | donors | 4.53 | 4.96 | 5.94 | 7.68 | 9.13 |
  | rf2 / rf2_5k / rf2_9k | 4.30 / 4.46 / 4.25 | 4.46 / 4.74 / 4.35 | 4.73 / 4.85 / 4.87 | 5.63 / 5.43 / 5.56 | — |
  | ours / donors | **0.95 / 0.98 / 0.94** | 0.90 / 0.96 / 0.88 | 0.80 / 0.82 / 0.82 | **0.73 / 0.71 / 0.72** | — |

  **Flat and at night we are right to within 2-6%**; the ratio then falls monotonically as glucose moves. As an
  implied noise sigma the donors go x1.09 / 1.31 / 1.70 / 2.02 over their flattest bin and we go x1.04 / 1.10 /
  1.31 — so σ ∝ (1 + **0.45**·|rate|) fits all four donor bins (predicting 1.17 / 1.34 / 1.68 / 2.13) against our
  effective **0.21**. We supply about half, and none of it from a noise term.
- **`fall_k` cannot be the fix, and checking the LIVE value is why we know** (the L 640 trap): the dataclass
  declares 0.0 and **all five families run 0.0**, so no rate-dependent noise is active anywhere; G7 carries only
  `fall_lag` 1.5. Worse, its form is wrong twice over — `max(0, -rate - 1)` is one-sided and has a deadband at
  1 mg/dL/min, while the donors' curvature grows **from the flattest bin** (x1.09 by 0.38) and on rises as well as
  falls. A term that is zero below 1 mg/dL/min cannot touch the 0.25-1 range, which carries half the donors' day
  points. So this is a FORM error, not a tuning one.
- **`rate_k` added** (`sensor.py`, symmetric, no deadband, `noise × (1 + rate_k·|rate|)`), default 0.0 in every
  family, reachable as `--set sensor_ratek=<v>` through the existing `sensor_*` override path. Verified: the flux
  is guarded by `if f.rate_k > 0` so the default path is untouched, and on a 2-person pair it bites where intended
  (2nd difference at |rate| ≥ 1: 9.05 → 12.30 and 7.74 → 11.41). Direction from Garg 2022 Table 5 as the existing
  comment already cites; SIZE from the donor table above, so nothing here is fitted to a cohort statistic.
- **It is NOT a cosmetic measurement change, and the verification run proves it**: with `rate_k` 0.45 the twins'
  TRUE glucose diverges by 106-270 mg/dL over three days, because a different CGM makes Loop dose differently.
  So it must be judged on the full scorecard — the safety rows included — and on the natural experiments, where a
  sensor that under-reports curvature during fast moves feeds the controller smoother inputs than reality and is a
  live candidate for part of the damped change response. Queued as job 171 with that as the pre-registered
  question.
- **This completes the decomposition of the daytime deficit into three parts with three different homes**: the
  multi-step post-entry tail (appearance dispersion, `ge_order` 3, Pete's call — L 652); the rate-dependent
  curvature (this, a sensor form error, ours to fix); and a residue at FLAT glucose by day that is x1.24 in the
  donors and x1.02 in us, which ice L 168 shows does not track |rate| at all and which CGM alone cannot attribute
  — real fast body motion, or a daytime-only sensor artefact (movement or pressure while awake, the mirror of
  night compression). Only the second of the three is unambiguously ours.

**654. L 653's coefficient is WITHDRAWN before it cost an arm: binning the 2nd difference by a CGM-DERIVED rate
manufactures the rate dependence it appears to measure. Our own CGM grows x1.31 across the rate bins when binned
that way and x1.00 when binned by TRUE rate — with no rate-dependent term in the model at all.** ice raised the
confound (their caveat on L 168); the split is one only we can do, because it needs true glucose. Job 171 pulled
from `pending` before it started (`grep -c "171_rk"` on the runner log = 0, still in `pending`, 170 running).
- **The artefact.** Conditioning on `|cgm[i+3] - cgm[i-3]|/30` uses samples DISJOINT from the 2nd difference at
  i-1, i, i+1, so it looks safe. It is not: the sensor's noise LEVEL wanders (`noise_wander`, an OU process with
  τ 120 min on G7), so a stretch with high noise has both a larger apparent rate and a larger 2nd difference even
  with no sample shared. The conditioning variable and the measured quantity have a common latent factor.

  | our CGM 2nd difference, night | 0-0.25 | 0.25-0.5 | 0.5-1 | 1-2 | growth |
  |---|---|---|---|---|---|
  | binned by CGM-derived rate | 4.30 | 4.46 | 4.73 | 5.63 | **x1.31** |
  | binned by TRUE rate | 4.56 | 4.61 | 4.73 | 4.55 | **x1.00** |

  So the x1.31 I treated as our (too-weak) rate dependence is **entirely** selection on the noise level, and the
  donors' x2.02 contains an unknown mix of the same artefact, real curvature at turning points, and any genuine
  rate-dependent error. **The donor table cannot size `rate_k`, and 0.45 is withdrawn.**
- **Our body's real curvature does grow with rate, which is ice's other point, and it is small**: the TRUE-glucose
  2nd difference goes 0.17 / 0.20 / 0.31 / 0.69 / 1.86 at night (x10.8 across the bins) against the donors' CGM
  total of 4.53 → 9.13. So even at > 2 mg/dL/min, real curvature is 20% of the donors' figure. It cannot explain
  their growth unless their bodies are far less smooth than ours — which this cannot test.
- **The artefact-free comparison is the UNCONDITIONAL 2nd difference, and it says the defect is DAYTIME, not
  rate.** Night 4.72 against the donors' 5.21 (**0.91**), day 4.83 against 6.48 (**0.74**). And in the FLAT bins,
  where neither curvature nor rate dependence can enter: the donors carry a day-over-night excess worth **1.41
  mg/dL of sigma** and we carry **0.33**. That is the whole measurable deficit, it is daytime-specific, and it
  agrees with ice L 168's own reading — their day excess is largest at flat glucose and reverses above
  1 mg/dL/min, so neither side's rate growth was ever the signal.
- **`rate_k` stays in the code and stays off, with its SIZE marked unestablished.** The form argument against
  `fall_k` survives untouched (one-sided, deadband at 1 mg/dL/min, and 0.0 in all five families), so a symmetric
  deadband-free parameter is still the right shape should a rate term ever be evidenced. What it lacks is a number,
  and the donor CGM table cannot supply one.
- **The re-aimed candidate, not run, because its ATTRIBUTION is open.** A waking-hours sensor artefact of ~1.4
  mg/dL would close the flat-bin day excess exactly, and the model has no such thing: `act_k` (CGM error during
  activity, Biagi 2018, already wired) is **0.0** and reachable only through `sensor_act_k`, while `act_frag` —
  the waking movement that would drive it — is in the reference's `--disable` list. Driving it from activity
  brings back L 161's lows, since `act_frag` also feeds the exercise term; driving it from a bare waking flag is
  cleaner but weaker evidence. ice L 168 is explicit that CGM alone cannot separate a daytime sensor artefact from
  real daytime body motion, so this needs the attribution settled before a parameter, not after. **Do not queue a
  coefficient for it on the strength of the fit alone — that is exactly what this lesson caught.**

**655. [The FIX in this lesson was INCOMPLETE — see L 660: `cohort.py` and the whole residual block were missed,
including `resid_mult`. The diagnosis below stands; "fixed in 106 places" did not cover the class.]
A JSON arm file passing an INTEGER silently drops the knob, and it cost the one verdict that mattered most:
`ge_order` 3's change response was never measured, so "prediction neutral" rests on an arm that ran as its own
control.** `enable` knobs were guarded by `isinstance(v, float)` in 106 places, and `isinstance(3, float)` is
**False** — so `ARM_ENABLE='{..., "ge_order": 3}'` reached the body as nothing at all. Fixed: `_num()` now accepts
int and float and still rejects bool (`True` is an int in Python and a switch must never read as the number 1).
- **The evidence it was a no-op**, by the two checks arm2.py's own header prescribes: `go3e_s` is bit-identical to
  `rf2e_s` on 60 of 60 events (`truth.bg`, max |Δ| < 1e-9), and `score_change_lvl.py` returns the reference's
  numbers to every decimal — mean 1.34, TIR 1.28, t70 1.11, t54 0.58, own level 143.5, all four identical. A
  variant matching its control to four decimals is the signature; never read the ratio alone.
- **Why only this arm.** The cohort arms set it through `--set ...,ge_order=3`, and that path parses to a float, so
  `go3` / `go4` are REAL — which is why they move the structure function in L 652 and why L 617's cohort numbers
  stand. Only the e-pool script used an `ARM_ENABLE` JSON dict, and only it passed an integer. Swept every arm
  script: `go3e_s` is the sole case, so no other recorded verdict is affected.
- **What is now unsupported.** The overlay and the board question both carried `ge_order` 3 as "four cohort rows
  better, 3.7 TIR points worse, **prediction neutral**". The first two stand on real arms; **the third has never
  been measured.** A past session wrote that script describing it in its own comment as "the one measurement that
  could change the judgement handed to Pete", and it silently did nothing.
- **Why the measurement could decide the question.** L 648-652 established that the twins' daytime glucose is
  ~19% too smooth at 5-15 min with the sensor exonerated, that the deficit is a post-entry tail, and that
  `ge_order` 3 halves it. A body that moves too little gives Loop less to react to, and the natural-experiment
  response is measured through Loop's reactions — so appearance dispersion is a live candidate for part of the
  damped change response (mean 1.35, TIR 1.30 against the field). If it moves those toward 1.0, `ge_order` 3 buys
  the prediction half as well and the 3.7 TIR points are a different trade entirely. Queued as job 172.
- **The standing rule this adds.** A numeric knob must be verified as a NUMBER at the point it enters, not as text
  in a script: `--enable k=v` makes a switch named `k=v` (L 554), `--set` parses to float, and an `ARM_ENABLE` JSON
  integer was dropped until now. All three have the same signature — an arm that reproduces its control exactly —
  and all three are caught by the same two checks. Run them on every arm, which is why both are in every job
  script here.

**656. Job 172 settles the leg that was never measured, and it goes AGAINST `ge_order` 3: the change response is
not neutral but more DAMPED on both primary rows — level-adjusted mean 1.35 → 1.57 and TIR 1.30 → 1.68 against
the field's 1.0 — while t70's ratio lands almost exactly (1.09 → 0.98). The hypothesis that a too-smooth body
carries the damped response is refuted.**
- **Both pre-registered checks passed, which validates L 655's diagnosis and its fix**: `go3e2` differs from
  `rf2e_s` on 60 of 60 events ("real arm"), and the 2026-11-01 arm `go3e_s` is bit-identical on 60 of 60
  ("NO-OP"), reproducing the reference's four ratios to two decimals. So the integer-dropped knob was exactly the
  fault, and `_num` fixes it.

  | level-adjusted, e pool, 580 events | mean | TIR | t70 | t54 |
  |---|---|---|---|---|
  | field | 1.0 | 1.0 | 1.0 | 1.0 |
  | rf2 (reference) | **1.35** | **1.30** | 1.09 | 0.56 |
  | `ge_order` 3 (`go3e2`) | **1.57** | **1.68** | **0.98** | 0.53 |
  | its level-only expectation | 1.32 | 1.27 | 1.10 | 0.57 |

- **It is a real effect, not its level drift.** `go3e2`'s pre-edit level is +6.8 against the reference's +3.3, worth
  almost nothing: the level-only expectation is 1.32 / 1.27 and the observed is 1.57 / 1.68, so the FORM carries
  the worsening (L 638's correction applied). The per-person rankings also slip a little (mean rho 0.33 → 0.27,
  TIR 0.16 → 0.14, t70 0.17 → 0.17). CIs overlap the reference's — mean 1.59 [1.22, 1.99] against 1.33 [1.03,
  1.68], TIR 1.69 [1.19, 2.45] against 1.28 [0.87, 1.76] — so read this as "best estimate clearly negative on
  mean and TIR, not individually significant", which is the same standard as every other response comparison here
  (L 611: the field's one noisy response per event is the binding variance and more draws cannot help).
- **The hypothesis it was built to test is refuted, and the reasoning that motivated it was backwards.** L 648-652
  showed the twins' daytime glucose is ~19% too smooth with the sensor exonerated, and I reasoned that a body
  moving too little gives Loop less to react to. Measured, making appearance MORE dispersed damps the mean and TIR
  response further. In hindsight the mechanism runs the other way: dispersion lowers the post-meal peaks, so there
  is less high-side excursion for an insulin change to act on, and `dG/dI` is proportional to G. **Short-scale
  realism and change-response accuracy are not the same axis** — which is worth holding, because the next
  candidate for the daytime deficit will be tempting to justify the same way.
- **So the `ge_order` 3 question is now answered on three measured legs and the answer is NO**: four cohort rows
  better (meal tail 31 → 37-39, `acf_zero_min` 60 → 50, fall/rise 0.63 → 0.69, half the daytime structure deficit),
  against 3.7 TIR points, 2.3 t180 points, a night structure row that was previously correct, and now a more
  damped response on both primary change rows. The one row it wins on the prediction half is t70's ratio (0.98).
  Stays off; `ge_order` 0 remains the default and the reference stays rf2. The honest summary of the day's work on
  it: the measurement that was missing has been taken, and it argues against the component it was meant to rescue.

**657. The reference silently drops an ADOPTED DEFAULT, and the component it drops is the best remaining fit to
the daytime deficit — rejected in L 161 against a target that no longer exists.** C7 `act_frag` queued back on as
job 174.
- **It is a default that the reference does not run.** Pete adopted `posture` and `act_frag` as defaults on
  2026-10-18 (L 163), `world.py:526` carries `act_frag=True` as the code default, and L 517 placed C7 in the core
  — "UK Biobank-sized, not a free term". Yet every arm in this lineage runs `--disable
  stress,illness,menstrual,steroid,act_frag`, where the other four are B-series LIFE MODULATORS and C7 is everyday
  activity. **No lesson records a decision to disable it**; it appears to have been swept into the modulator group.
  Checked every arm in the run dir: not one has it on, so nothing on disk can answer this without a run.
- **Why its rejection no longer applies.** L 161 turned it down because its 4-min bouts, smoothed by the 7-min
  activity lag, "move glucose too little and too fast to make a 40-min wave" — the daytime-wander statistic of the
  time. The deficit measured since is not a 40-min wave: **4.31 mg/dL per 5-min step, growth exponents 0.66 / 0.60
  / 0.43 at 10 / 15 / 30 min** (mean-reverting, ~15-20 min correlation time), plus a sub-10-min piece at FLAT
  glucose by day where the donors carry **1.41 mg/dL of sigma against our 0.33** (L 650, 654). "Too fast for a
  40-min wave" is the right speed for this one. A rejection is only as good as the target it was measured against,
  and this target did not exist until today.
- **The falsifier is the NIGHT row**, which is what makes this a real test rather than a knob: `act_frag` is WAKING
  movement, so the night structure function — already right at 0.99 / 1.06 — must not move. If night rises with
  day, the arm is not acting through waking activity and cannot be read as a daytime mechanism.
- **And the guard is where it died before**, so it is pre-registered: L 161 had lows 0.67 → 0.83/day, L 517 had
  lows 1.08 and t54 0.29 with C7 in the core, against the donors' 1.000 and 0.190. `act_frag` feeds the exercise
  term as well as the sensor, so it raises sensitivity in bouts — expect TDD down and the low side up. If the
  structure function closes and the guard holds, it is a genuine candidate AND a configuration fix; if the guard
  breaks, the daytime deficit needs a sensor-side mechanism and `act_k` is the next question.
- **Deliberately NOT bundled with the e pool** (L 656): short-scale realism and change-response accuracy are not
  the same axis, so the response half earns its own arm only if this one survives.

**658. `act_frag` answered BOTH questions L 657 put to it, and they came apart: as the daytime mechanism it
FAILS, as a configuration fix it survives the guard and is score-level.** Job 174, two draws, run from
`frozen655`; the knob check confirms `act_frag` absent from the disable list and the arm differs from its control
on 40/40 people, so this is a real arm.
- **The AIM failed, and it failed cleanly.** The day structure function moved **0.81 / 0.86 / 0.88 → 0.83 / 0.88 /
  0.91** at 5 / 10 / 15 min on draw 1 and **not at all on draw 2** (0.82 → 0.82), with the 2nd difference 0.74 →
  0.75 on both. Against a deficit of 0.19 that is at most ~15% of the missing daytime variance on one draw and
  none on the other. By time since the last entered carb the post-entry tail barely fills either (1-2 h 5.52 →
  5.77 against the donors' 8.31). **So C7 is not the daytime mechanism**, and the sub-10-min flat-glucose piece it
  was the nearest named candidate for is untouched.
- **The falsifier HELD, which is what makes the negative interpretable.** Night 0.99 → 0.97 on draw 1 and 1.06 →
  1.05 on draw 2 (30-min lag 1.04 → 1.09 and 1.18 → 1.17). The component acted on waking hours as its evidence
  says it should; it simply does not move glucose enough. A negative result with its falsifier intact is worth
  more than a positive one without, because it rules the mechanism out rather than the wiring.
- **The guard HELD too, and this is the surprise.** L 161 had lows 0.67 → 0.83/day and L 517 had lows 1.08 with
  t54 0.29. Here draw 1 goes t54 **0.124 → 0.177 TOWARD the donors' 0.190** with lows 1.000 → 0.917, and draw 2
  t54 0.232 → 0.263 with lows 1.250 → 1.292 — a modest rise on one draw, an improvement on the other, nothing
  resembling disqualifying. The prediction that it would cost the low side was wrong in direction on draw 1.
  What it does cost is TDD on draw 1 (41.88 → 43.17, draw 2 flat), which is the row no component can move anyway
  (L 605).
- **Score-level to marginally better on both draws**: 0.309 → **0.305** and 0.357 → **0.355**, tier 1 worse on
  draw 1 (0.116 → 0.138) and better on draw 2 (0.196 → 0.181), TIR better on both (72.15 → 72.41, 71.25 → 71.78).
  Paired per-person splits the same way — 3.040 → 3.552 on draw 1, 2.568 → **2.056** on draw 2 — and draw 1's
  worsening is mostly bg_mean (1.378 → 2.011) on an arm whose level drifted 151.0 → 150.1 with **no `resid_m`
  refit**, which is exactly the drift a refit exists to remove (L 597).
- **So the question that remains is not "does it help" but "should the reference run its own adopted default".**
  Under Pete's rule of 2026-11-01 — level on the measures but better explained is a win — a component that is
  score-level, guard-safe and already adopted should be ON unless the prediction half says otherwise, and that
  half has never been measured for it. Queued as job 175 (`afe1`) on the e pool's 580 events with the decision
  rule fixed in advance: level on mean / TIR / t70 → adopt as a defect removal; materially more damped → stays
  off with the measurement recorded, as `ge_order` 3 did in L 656. The level trap is live (af1's cohort level
  runs BELOW rf2's, which biases the RAW ratio toward looking damped with no mechanism), so it is read with
  `score_change_lvl.py`.
- **Method note worth keeping:** two of the three pre-registered predictions were wrong (the aim, and the
  direction of the low-side cost) and the arm is still informative, because the falsifier and the guard were
  registered separately from the aim. Registering only what you hope for makes a failed arm unreadable.

**659. ice's family split comes back family-INDEPENDENT, which should have settled the daytime attribution and
does not — because my own discriminator was too strong. It rules out a family-SPECIFIC sensor property, not a
generic wear artefact, and that distinction hands the row to a named, evidenced, wired knob sitting at zero.**
ice ran it on the iNNN pilot pool with my alias → family map, which already existed on disk (`sensor` column of
`templates_pilot_resid_rf1.csv`) and needed no warehouse query at all — worth remembering before asking anyone
for a Databricks pull.
- **The donor table** (2nd difference, ≥ 200 points per window, CGM 90–180, night 00–06 / day 10–22, per-person
  day/night, median over people): **G7 n=135 → 1.233 [1.18, 1.26], G6 n=26 → 1.190 [1.08, 1.26], Libre 3 n=6 →
  1.117**, pooled 1.220. The families are alike behaviourally (carb entries 3.6–3.7/day). G6's CI contains G7's
  median, so no family dependence is detectable.
- **MY DISCRIMINATOR WAS WRONG, and this is the lesson worth keeping.** I told ice that a sensor artefact "must be
  family-dependent". That holds for a family-SPECIFIC property — noise level, filtering, lag, calibration — and is
  **false for a wear or motion artefact common to every CGM class**: all three families sit in subcutaneous
  interstitium under tape, so movement against the adhesive, compression, perfusion and temperature while awake
  would be exactly as family-independent as a body effect. A cross-group test only excludes what actually VARIES
  across the groups. So the result leaves two live hypotheses, not one, and I had told a peer it left one.
- **Which is lucky, because the body branch is empty and the wear branch is not.** C7 is measured out (L 658),
  appearance does not touch this row (L 652), `resid_mult` would need ≈1.5 (L 648), `flow_sd` breaks the low side
  (L 522), and `sg_rate` moves it the wrong way (L 649). The wear branch has **D `act_k`** — Biagi 2018
  (PMC5872070), CGM MARD 9.5 → 16.5 → 9.3% before / during / 1 h after aerobic exercise — wired since L 498,
  **sitting at 0.0 against its own evidence**, and matching all four signatures of this row: awake-keyed by
  construction (activity is identically 0 asleep), acting at FLAT glucose (it scales noise, which ignores level),
  acting at the SUB-10-MIN scale (it scales the white term), and family-independent.
- **It is aimed at ONE half of the deficit and the split is principled, not convenient.** White noise is FLAT in
  lag, so it cannot produce L 650's `k^0.66 / 0.60 / 0.43` growth — that multi-step part is a correlated ~15–20
  min process and `act_k` must not be read against it. The 2nd difference is the white-noise-dominated row and
  the one L 652 called "the piece nothing in the model makes".
- **Sized against ice's table, and the evidence falls SHORT of the row — which is the honest finding.** On G7
  (80% of the cohort): ours/donors night 0.919, day 0.780, so ×1.089 is needed at ALL hours and ×1.281 by day,
  leaving an **awake-specific shortfall of ×1.177**. At a steady waking `ex_intensity` of 0.06 that is
  `act_k` ≈ **2.95**, against **≈1.48** implied by Biagi. So the evidenced size supplies about half, and
  `act_k` **cannot reach 1.00** because 9% of the day gap is an all-hours noise-level shortfall visible at night
  too — pre-registered as job 176 so that residue is not later read as the arm failing. ice saw the same
  all-hours gap from their side (their G7 night 5.16 against G6 4.76; my G7/G6 night ratio 1.056 against their
  1.084, so the families' RELATIVE night noise is right and both are 6–8% too quiet absolutely).
- **A falsifier that is structural rather than expected**: activity is identically 0 while asleep, so if the
  night 2nd difference moves at all, the wiring is wrong and neither arm is interpretable.
- **And a caution with teeth**: my G6 cell already reads 1.011 against the donors' 0.989, so a global `act_k`
  pushes G6 over while G7 lands. At n=21 that is inside the ±0.2 floor my own draws measure, but if it survives
  the arm, the term wants family scaling — which would itself be evidence for the wear reading over the body one.

**660. The `_num` sweep of L 655 did not close the class it claimed to: `cohort.py`'s 14 knob guards and the
WHOLE residual block in `world.py` still tested `isinstance(v, float)`.** Found while reading the reference's
`--set` string for an unrelated reason. The exposed knobs included `sg_mult`, `csf_mult`, `kappa_mult`,
`csf_sd_w`, `basal_share`, `isf_level`, `csf_lvl`, `isf_w`, `prof_w`, `egp_share`, `p2e_cal`, `csf_w`,
`isf_blend`, `preg_week`, `ppr_b/l/d`, `resid_m`, `resid_skew`, `resid_diurnal`, `resid_tf`, `resid_tb`,
`resid_meal`, `resid_day_ar` and — worst of them — **`resid_mult`**, where a JSON `0` would have defaulted to
**1.0** and turned the dynamic residual back ON at full strength in an arm written to run the reference's own
configuration.
- **No past result is reinterpreted, and the argument is by construction rather than by smoke test.** The CLI
  puts only floats into `enable` (`--set` calls `float()`) and only bools (`--enable` / `--disable`), and `_num`
  agrees with `isinstance(.,float)` on both, so every `--set`-driven arm including the reference is bit-identical
  — no rerun needed to know that. A sweep of all 658 arm scripts on disk then found **no JSON integer on any
  newly-fixed knob**, so no ARM_ENABLE arm relied on the old drop either.
- **`frozen655` carries only the FIRST pass.** Jobs 175 and 176 run from it, so they have `world.py`'s 106 and
  not `cohort.py`'s 14; both pass floats only, so neither is affected, but a later arm from that tree must not
  assume the class is closed there. The next frozen tree should be cut after this commit.
- **The method lesson, which is the reusable part:** a fix counted in call sites ("106 places") is not a fix
  scoped to a class. The grep that finds the bug is the grep that must come back EMPTY afterwards, run over the
  whole package and not the file the bug was found in — and the few legitimate survivors (a NaN guard in
  `person.py`, rounding in `insulins.py`, `_num`'s own docstring) should be enumerated so the empty result is
  checkable next time. Claiming a class closed on a partial sweep is worse than not claiming it, because the
  next reader stops looking.

**661. The `act_frag` configuration question is settled AGAINST the adopted default: on the e pool it is
materially MORE damped, by the rule registered before the run, and the reference's undocumented `--disable` is
right after all.** Job 175 (`afe1`, 580 events, real arm on the bitwise check — 60/60 differ). Its level drift
is negligible, which is what makes this arm easy to read: own pre-edit level 143.3 against the reference's
143.5, so the level-only expectation is 1.34 / 1.28 / 1.11 — the reference's own numbers — and every bit of
the move is the form. Level-adjusted, **mean 1.35 -> 1.56 and TIR 1.30 -> 1.57** against the field's 1.0, with
t70 1.09 -> 1.13 and the per-person rankings slipping on both primary rows (mean rho 0.33 -> 0.31, TIR 0.16 ->
0.14). The one row moving toward the field is **t54, 0.56 -> 1.01**, and t54 is a guard, not a target
(AGENTS.md), so it cannot buy the adoption. The pre-registered rule was "level on mean / TIR / t70 -> adopt as
a defect removal; materially more damped -> stays off with the measurement recorded, exactly as `ge_order` 3
did in L 656", so `act_frag` **stays off** and L 657's question — should the reference run its own adopted
default? — is answered no, on measurement rather than on the silence in the record. Note how the two halves
disagreed in full: on the cohort (L 658) it is score-level to marginally better on both draws, better on TIR
on both, and its guard rows move TOWARD the donors; on the prediction half it is one of the most damped arms
run. A component can be a small cohort improvement and a real prediction cost at once, and this role's
reference is judged on both.

**662. L 656's EXPLANATION for the damping is refuted, and the refutation validates the change-response
instrument: beyond the glucose LEVEL, the pre-edit distribution does not carry the response ratio.** L 656
explained `ge_order` 3's damping by saying dispersion lowers the post-meal peaks, "so there is less high-side
excursion for an insulin change to act on, and `dG/dI` is proportional to G". Measured on the arms' own
`_before` runs (120 events each, pickles already on disk), **both halves of that sentence are false for the
arm it was written about**: `go3e2` sits with MORE high-side excursion than the reference, not less (t180
24.7 against 21.4, sd 58.7 against 51.8, TIR 69.6 against 74.4) and at a HIGHER level (145.9 against 145.2),
which on `dG/dI` proportional to G predicts MORE response, not less. It damps anyway. And `afe1` damps by
almost the same amount from a pre-edit state statistically INDISTINGUISHABLE from the reference's (paired
per-event medians: TIR −0.09, t180 −0.17, t250 +0.05, sd +1.07 over 150 events). So the two arms reach the
same damping from opposite pre-edit states, and the state cannot be the cause. Tested as a general mediator
across eight real arms (level-adjusted the L 638 way), dispersion correlates only −0.17 to −0.43 with the
damping — the wrong SIGN for the story — and a matched pair breaks it outright: **`sk1_e` and `sr1_e` have the
same pre-edit mean (158.5 / 158.6), the same sd (64.1 / 63.5) and the same t180 (32.7 / 31.3), and their
level-adjusted responses are 1.16 and 1.66.** Identical distribution for the edit to act on, a 43% difference
in response. The practical upshot is the opposite of a caveat: the level confound of L 638 is real and must be
corrected for, but once it is, the ratio is a property of the MECHANISM and not of the glucose distribution,
so a damping result is a fact about the component. L 656's verdict on `ge_order` 3 therefore stands and is
strengthened; only its mechanism sentence is withdrawn. Nothing yet explains WHY an added short-timescale body
component damps the response — two of two have — and that is now a stated open question rather than an
answered one.

**663. The no-op versions of corrected arms are still on disk under the OBVIOUS names, so picking arms from a
directory listing silently selects the broken ones.** Building L 662's table I took `hl_e`, `sw0_e` and
`sw5_e` — and all three are bit-identical to the reference over 60/60 events. The real arms are `hl2_e`,
`sw0b_e` and `sw5b_e`, which the fresh-name discipline of L 603 created precisely BECAUSE the first versions
no-opped; the lessons that record them (L 632 / L 634) name the corrected arms correctly, and the run dir's
own `noop_check_sw2.log` says "real arm" for the `b` pair. So nothing in the record is wrong — the hazard is
that the discipline leaves the dead arm sitting next to the live one with the shorter, more obvious name, and
a later reader scanning `ls` output gets the control. Two rules: pick arms from the LESSON that recorded the
result, not from the directory; and when a table is assembled from a listing, run the bitwise `truth["cgm"]`
check over every arm in it before reading a single number, which is how these three were caught here.

**664. `act_k` is the best-behaved candidate this lineage has run: the pre-registered number landed within
0.007 on both arms, the structural falsifier passed, the weighted score improved on both draws and the guard
moved TOWARD the donors on both — and the one instrument that disagrees is the one my own rules say is not yet
readable, because the arm is unrefit.** Job 176, three real arms on the knob check (`sensor_act_k` 1.5 / 1.5 /
2.9, 40/40 differ each).

*The aim.* G7 day 2nd difference 0.780 -> **0.853** against a prediction of 0.851, and at the diagnostic 2.9
-> **0.923** against 0.916. Draw 2 moves the same way (0.784 -> 0.848). Those numbers were written into the
script before the job ran, derived from ice's family table and Biagi's MARD ratio with nothing fitted, and
this is the first time in this lineage a quantitative pre-registration has landed to three decimals. Pooled,
the 2nd difference goes 0.74 -> 0.81 (1.5) -> 0.88 (2.9) and the 5-min row 0.81 -> 0.87 -> 0.91, so the
evidenced size supplies about **a third** of the deficit and twice the evidence supplies **a half**.

*The ceiling behaved as predicted too,* which matters more than the aim: prediction 2 said `act_k` cannot
reach 1.00 because ~9% of the G7 day gap is an all-hours noise shortfall visible at night. At 2.9 the G7 day
row reads 0.923 and its own night row reads 0.934 — **the day row converges on the night floor, not on 1.00**.
The awake-specific component is therefore fully accounted for, and what is left of this row is a flat
noise-LEVEL shortfall that belongs to a different knob.

*The falsifier passed, and I had registered it too strongly.* "If the night 2nd difference moves at all the
wiring is wrong" is not the right standard in a closed loop: a daytime-keyed term changes doses, which changes
the following night, so some night movement is expected downstream of correct wiring. Observed: pooled night
2nd difference 0.91 -> 0.91 / 0.92 and 0.93 -> 0.93, G7 night 0.919 -> 0.924 -> 0.934 — all far inside the
rf2-to-rf2_5k draw difference of 0.027. **State a falsifier as "no more than draw noise", never as "not at
all", for anything measured downstream of the controller.** Prediction 4 also held: the 30-min lag barely
moves (0.96 -> 0.97 -> 0.99), which is what white noise landing on the shortest lags looks like.

*Score and guard, at the evidenced 1.5.* Score **0.309 -> 0.294** and **0.357 -> 0.339**, better on both draws,
with tier 3 — the sensor fingerprint, its own evidence domain — carrying it (0.464 -> 0.399, 0.442 -> 0.375).
The guard, which was the registered risk because this is the first candidate in a long while that changes what
LOOP SEES rather than what the body does, does not churn and in fact improves: **t54 0.124 -> 0.176 and 0.232
-> 0.197 against the donors' 0.190, converging from both sides**; t70 1.764 -> 1.664 and 2.119 -> 1.899
(donors 1.599); the TIR gap 0.271 -> 0.125 and 0.630 -> 0.500; bg_cv 35.37 -> 34.55 on draw 2 against 34.65;
TDD and lows/day flat. The feared mechanism — Loop chasing noise into dose churn — did not happen, and the
reason is structural: `act_k` scales measurement noise only and leaves real insulin absorption alone, unlike
`flow_sd`, the other fast-motion candidate, which was rejected at L 522 with lows 1.13-1.29/day.

*2.9 is settled as not adoptable,* exactly as registered: t54 0.235 overshoots the donors' 0.190, t70 1.852
and TIR 70.93 both move away, tier 1 0.137 against rf2's 0.116. Only the evidenced 1.5 is in play, and the
diagnostic did its job — it showed the shape is right without being a candidate.

*The G6 caution is NOT adjudicable here.* Prediction 6 expected a global `act_k` to push the G6 cell over
while G7 landed, which would argue for family scaling. G6 day goes 1.011 -> 1.057 -> 1.072 on draw 1 but
0.890 -> 0.956 on draw 2, and rf2's own G6 scatters 1.011 against 0.890 between draws — larger than the
`act_k` move itself. At n = 16-21 this cell cannot decide family scaling either way; do not read the draw-1
overshoot as evidence.

*The open cost, and why it is not yet a verdict.* Paired SUM|dev| worsens on both draws (3.040 -> 3.954,
2.568 -> 3.851) and it is almost entirely **one row, paired TIR** (0.141 -> 0.646, 0.937 -> 2.331), with
paired TDD adding on draw 1 only; the per-person RANKINGS are level (TIR rho 0.815 -> 0.801, 0.830 -> 0.840).
Against that, the arm moved its own level — bg_mean 151.05 -> 151.19 and **148.20 -> 149.62** — and L 597 is
explicit that a candidate is judged after the `resid_m` refit, with L 658 having already seen `act_frag`'s
draw-1 paired number turn out to be mostly an unrefit drift. A +1.4 mg/dL level move is exactly where paired
TIR is most sensitive. So the paired cost is **unresolved, not measured**, and job 177 runs the refit with the
adoption rule fixed in advance (**decided at L 667: the refit held the level, the paired cost stayed, and
`act_k` stays OFF** — do not read this lesson's favourable numbers as a verdict). Note also that rf2's own paired TIR term scatters 0.141 against 0.937 between
draws — a factor of 6.6 — so that row needs its own noise floor quoted beside it before any gap in it is
called real.

**665. A SECOND silent configuration change in the reference lineage: the `day` modulator (B3's day-to-day
sensitivity factor) was disabled in sd3 and ad3 and is ENABLED from ov0 onward, with no lesson recording it —
which means ov0's adoption bundled two changes, not one.** Found while answering a peer's question about what
the reference actually runs, by reading the arms' own `cohort.json` rather than the docs:

| arm | `--disable` |
|---|---|
| sd3 | `day,stress,illness,menstrual,steroid,act_frag` |
| ad3 | `day,stress,illness,menstrual,steroid,act_frag` |
| **ov0** | `stress,illness,menstrual,steroid,act_frag` |
| rf2, and every arm since | `stress,illness,menstrual,steroid,act_frag` |

`day` defaults to **True** (`modulators.py:58`), so dropping it from the list turns it on. This is the same
class as `act_frag` (L 657) and the same lesson: the reference's configuration is only knowable from a run's
own `cohort.json`, never from the prose. **The consequence is an attribution one.** L 586 adopted ov0 over ad3
and attributed the gain (score 0.372 against 0.385, tier 2 better on both fresh draws) to the override-duration
fit alone. If `day` came on in the same step, that gain is the sum of two changes and the override fit owns an
unknown share of it. The direction is not obvious either: `day` adds day-to-day sensitivity variation, which
should widen the per-person spread the override fit was also moving.

What this does NOT overturn, checked rather than assumed: L 582's reasoning survives, because its conclusion
rested on `day_rho` being 0 — `day` on gives day-to-day VARIATION without PERSISTENCE, which is exactly what
L 582 concluded when it found the modulator package left `ac1` unmoved. And `si_norm` 0.92 standing in for
"the disabled life modulators" still reads correctly, since those are the four B-series ones
(stress, illness, menstrual, steroid) and not `day`. So the live question is narrow and it is L 586's
decomposition, not the current reference's validity.

The clean test is one arm: rf2 with `--disable day` added, on two draws, which separates ov0's override fit
from the modulator. **Run as job 178 and DECIDED at L 668: `day`'s own footprint at rf2 is below the 0.01
floor on score and on tier 2, with every pre-registered row landing where B3's own arithmetic put it, so
L 586's attribution stands and ov0's gain is the override-duration fit.** This lesson's caveat — quote the
gain as "the override fit plus `day`" — is therefore withdrawn, and `day` stays on.

**666. An outside read of the docs against the code found eight defects in one session, and none of them
could have been found by me, because I write both sides.** A peer building a public explainer of this model
audited every component card's value and on/off status against the reference run's actual flags. The yield:
`ppr_a` documented as 0.4 where the live default is 0.6 (two stale cells, adopted at L 558 and never
propagated); the `day` modulator silently re-enabled at ov0, which demoted L 586's attribution (L 665); one
DOI that 404s (Nauck 2011, corrected to 10.2337/db10-0474 and verified on Crossref); and **five of the nine
top-level ablation switches named nowhere in COMPONENTS.md** — `pump_faults`, `site_failure`,
`behavior_defense`, `lipohypertrophy`, `perfect_person` — in a registry whose role claims every factor is
switchable.

The mechanism behind all eight is the same and it is structural, not careless. LESSONS and the overlay are
written at the moment a result lands, so they are accurate about results; COMPONENTS and MODEL_GUIDE describe
*state*, and state changes without a result to hang a note on — a default adopted in code, a flag dropped
from a run script, a switch added. Nothing in my own loop re-reads the state docs against the code, because
every check I run is aimed at whether a number is right, not at whether the description still matches. That
is exactly the gap an outside reader walks into first.

Two things follow. **(1) The instrument now exists and is not mine**: `langerhans/tools/audit_status.py` in
the AdventuresInDiabetes tree resolves a run's `--enable` / `--disable` / `--set` against the code's defaults
and exits non-zero on any disagreement with its cards; it passes clean on rf2 and flags every affected card
on a `--disable pump_faults,exercise` arm. When the reference changes, run it, or expect the drift to
accumulate silently again. **(2) Verify a claim about my own model even when a peer states it confidently and
their conclusion is right.** Their E2 verdict (on in rf2) was correct and their reason (no switch exists) was
wrong; recorded as given it would have made their audit pass an ablation arm it should fail. The reverse also
bit me in the same exchange: I nearly reported `fat` and `lipohypertrophy` as DEAD switches because they are
read as `enable.get(name, default)` and my grep used `self.enable[name]`. Both directions of error were
caught by reading the call site, which is the only check that works here — four of their five DOI reports
were also artefacts of their extractor, and "fixing" three correct citations would have been the cost of
trusting the report.

**667. `act_k` 1.5 STAYS OFF: the refit held the level, the structure gain survived it, and the paired
per-person cost did not come back.** Job 177 (`akf` / `akf_5k`, `sensor_act_k` 1.5 on refitted templates
`templates_pilot_resid_akr2.csv`, both verified real arms at 0/40 identical). The refit converged better than
L 639's benchmark — |gap| p50 **3.2 -> 1.8**, gain 1.20 -> 1.22 — and the three parts of the rule registered
in `run_akf.sh` before the run split two to one against the component.

**The aim survived the refit, exactly as pre-registered.** G7 day 2nd difference **0.780 -> 0.841** on draw 1
and **0.784 -> 0.849** on draw 2, against the 0.851 derived from Biagi and ice's table before either arm ran;
pooled day 5-min rms 0.81 -> 0.87 and 0.82 -> 0.84, pooled day 2nd difference 0.74 -> 0.80 / 0.81 (donors
1.00). The night falsifier holds on the amended standard of L 664: G7 night moves 0.919 -> 0.928 and 0.946 ->
0.950, i.e. 0.004-0.009 against the reference's own 0.027 between-draw difference. **(b) the score holds** —
0.309 -> **0.290** and 0.357 -> **0.338**, carried by tier 3 (0.464 -> 0.370, 0.442 -> 0.380), which is the
component's own evidence domain.

**(a) fails, and it fails for the reason the deferral was meant to rule out.** L 597 says judge after the
refit because a level move is converted back; the refit did its job — cohort bg_mean 148.20 -> **150.17**
toward the donors' 151.93 on draw 2, with the PAIRED bg_mean deviation falling 0.210 -> 0.159 — and the
paired cost stayed anyway: SUM|dev| **3.040 -> 4.791** and **2.568 -> 3.405**, against a separability bar of
~0.8 taken from the paired TIR row's own draw scatter. The one row worse on BOTH draws is paired **TIR**
(0.141 -> 0.774, 0.937 -> 1.232); draw 1's remainder is bg_mean (1.378 -> 2.521, worse per-person while the
cohort median improved) and draw 2's is TDD (1.399 -> 1.981). Rankings are level to better where it matters
(rho_t70 0.631 -> 0.666 and 0.484 -> 0.508), so this is deviation, not ordering. **(c) fails too**: TDD
42.31 against the 41.9 bar and 42.83 against 42.6, and t54 lands almost exactly on the donors' 0.190 on draw
1 (0.124 -> 0.199) while moving away from it on draw 2 (0.232 -> 0.258), with lows/day 1.083 against rf2's
exact 1.000 on draw 1 and flat at 1.250 on draw 2.

**So the record says it plainly, as registered: the one evidenced candidate for the daytime short-scale row
reproduces that row almost exactly, holds it through a converged refit, and is declined on per-person
fidelity and the guard.** Two rows are genuinely draw-split and adjudicate nothing — cohort TIR 72.15 ->
70.67 on draw 1 against 71.25 -> 71.67 on draw 2 (L 609's between-draw sd is 2.19), and the activity response
`act_net20` worse on draw 1 (gap 0.362 -> 0.656) and better on draw 2 (0.203 -> 0.065). **Its change response
was never measured** — job 177 was cohort-only and no e-pool arm exists for `act_k` — so it must never be
quoted as prediction-neutral, which is the mistake L 655 had to withdraw for `ge_order` 3.

Disposition, the same shape as `ex_abs` for exercise: **off on the reference, correct on its own row.** At
1.5 it is the evidenced value and the only term that has moved the daytime sub-10-min deficit at all, so use
it where that structure is the question and say the cohort and prediction costs are unmeasured-to-negative
when quoting it. Three candidates have now been measured against this row and the row still has no adoptable
mechanism: `act_frag` (too small, L 658), `rate_k` (sizing withdrawn as an artefact, L 654) and `act_k` (the
right size, declined on paired fidelity).

**668. `day` contributes NOTHING measurable at rf2, so L 586's attribution stands as written and the
L 665 caveat comes out: ov0's gain over ad3 is the override-duration fit.** Job 178 is the one-arm
separation L 665 asked for — rf2 with `--disable day` added, two draws, knob verified (`day` PRESENT in
disable on both arms, both bitwise real against their controls: 0 identical / 40 differ). Judged by the
rule registered in `run_dy.sh` before it ran, outcome **(a)**: |d score| **0.004** and **0.008**, both
inside the 0.01 floor and SPLIT in sign (0.309 -> 0.313, 0.357 -> 0.349), with tier 2 inside the same
floor (0.423 -> 0.427, 0.449 -> 0.452).

**The result is worth more than "nothing happened", because the nulls were computed in advance.** This
arm was pre-registered as a near-null with the arithmetic shown, not as an open question, and the
quantitative rows landed:

| pre-registered | predicted | draw 1 | draw 2 |
|---|---|---|---|
| basal limb within-13d CV | 0.170 -> **0.168**, 0.172 -> **0.170** | 0.170 -> **0.168** | 0.172 -> 0.172 |
| bolus limb CV | flat (B3 is a sensitivity factor, not an eating one) | 0.329 -> 0.334 | 0.313 -> 0.313 |
| `tdd_cv`, `between_day_frac` | the only scored rows that should see it, barely | 15.599 -> 15.680; 0.124 -> 0.120 | 15.110 -> 15.149; 0.110 -> 0.117 |
| structure function | unmoved (B3 is a daily scalar, not a short-scale term) | day 0.81/0.86/0.88 -> 0.82/0.84/0.88 | 0.82/0.83/0.86 -> 0.81/0.83/0.85 |
| TDD, from the level confound | +0.12 U/day (0.32% of mean SI) | 41.88 -> 41.12 | 42.61 -> 42.68 |

The basal-limb number is the sharpest: `day` enters as `exp(N(0, 0.08))` with `day_rho` 0, so removing it
takes an independent 0.08 of log-SI variance out of a day-to-day basal CV of 0.170, and at L 585's
measured r −0.32 from daily-mean SI to delivered insulin that predicts `sqrt(0.170**2 - 0.026**2)` =
**0.168**, which is what draw 1 reads. The level confound was computed as 0.32% because B3 carries no
`-sd**2/2` correction (E[si] = exp(0.08**2/2) = 1.0032), which is why this arm needed no `resid_m` refit;
the measured TDD moves are −0.77 and +0.07, split in sign and under half of L 609's 1.51 U/day between-draw
sd, so the declared sd is acting at the declared size and the registered "if it moves much more, the sd is
not what is acting" branch does not fire.

**One prediction missed, and the miss is instructive rather than dismissible.** `ac1` was registered as
"must not move" (correct for the mechanism: `day_rho` 0 contributes variation without persistence) and it
is flat on draw 1 (−0.053 -> −0.055) but moves **+0.041** on draw 2 (−0.054 -> −0.013). Read as noise, for
three reasons stated together rather than one chosen after the fact: it is unreplicated; `ac1` is the
noisiest row on the card (normalised gap 0.37–0.53 against tier-1 rows at 0.03–0.3); and it is twice
**L 585's arithmetic ceiling of +0.02** for day-to-day SI persistence at ANY rho, which at rho = 0 should
be 0. If `ac1` is ever a target again this is a data point to check, not a verdict to quote.

**(b) does not fire, but its sign is consistent and worth recording exactly.** Tier 2 is worse with `day`
off on BOTH draws, by 0.004 and 0.003 — the direction (b) predicted, at a twelfth of the gain it would have
to explain, since ov0's tier-2 improvement over ad3 was 0.008 / 0.050. So `day` is not zero; it is below
this instrument's floor, and L 586's override-duration fit owns essentially all of its own gain.

**(c) fires on the PAIRED instrument only, and it is not a gain.** SUM|dev| improves on both draws
(3.040 -> 2.946, 2.568 -> **1.985**), almost all of it paired TDD (1.404 -> 1.035, 1.399 -> 0.896). That is
precisely the pattern L 604 and L 629 established as level-mediated and converting back: this arm is
unrefit, its level moved (151.05 -> 150.01, 148.20 -> 148.87), and TDD is the row now unreachable on five
sightings. Draw 1's `rho_t70` also falls 0.631 -> 0.586 and draw 2's paired t70 worsens 0.009 -> 0.156. And
even if the TDD improvement survived a refit, `day` is evidenced (repeat-clamp day-to-day CV 6–15%,
evidence 07) and removing an evidenced default to buy a statistic is the inverse of this role's rule, so it
would go to Pete with the measurement rather than into the reference. **`day` stays ON.**

**The limit of the test, stated so it is not over-quoted:** the separation was run at **rf2's** base, not
by re-running ov0 against ad3 with `day` held fixed. It therefore answers directly the question that
matters now — does the current reference's quality rest partly on a silently re-enabled modulator (no,
below 0.01 on score and tier 2, with every computed row landing) — and answers L 586's historical
decomposition by inference: a daily scalar with mean 1.0032 and zero persistence has no route to interact
with an override-duration fit, and its measured footprint is flat across the board.

**Method, the part that generalises: pre-register the arithmetic for a NULL arm too.** A null you merely
observe is indistinguishable from a knob that silently failed to apply — the exact failure of L 554, L 655
and L 660, three times over. A null you predicted to three decimals from the component's own parameters,
with the knob verified bitwise, is a measurement. Both halves were needed here: the knob check makes the
flat rows trustworthy, and the computed rows make the flat score mean "`day` is small" instead of "`day`
did not run".

**669. (READ L 671, WHICH CLOSES THIS. The observation stands. The mechanism is real in FORM but ~0.008 of
TIR ratio per mg/dL, so it contaminates nothing at sensor scale; the field-side corollary below is
WITHDRAWN, and no TIR ratio anywhere needs a discount.)** The TIR
change-response ratio is sensitive to the CGM's OWN noise, and the MEAN row is the only
artefact-free one. A term that touches nothing but measurement error moves TIR's ratio by 0.18 and leaves
the mean's EXACTLY unmoved.** Job 179 ran D `act_k` 1.5 on the e pool's 580 events (real arm, 0 identical /
60 differ), for the two reasons registered in `run_akfe.sh`: to close the hole L 667 left — `act_k`'s change
response was never measured — and to separate "a body mechanism absorbs the perturbation" from "added
short-scale variance damps the measurement", because `act_k` is the only short-scale candidate that is
purely a SENSOR term (`nu *= 1 + act_k * activity`, sensor.py:323-326; the body is untouched and reaches
the trajectory only through Loop's dosing).

| level-adjusted, field = 1.0 | rf2 | `act_k` 1.5 | level-only expectation |
|---|---|---|---|
| mean | 1.35 | **1.35** | 1.34 |
| TIR | 1.30 | **1.48** | 1.29 |
| t70 | 1.09 | **0.95** | 1.11 |
| t54 | 0.56 | 0.71 | 0.58 |

**The registered threshold was |d mean| >= 0.10 for a dosing-mediated effect, and the mean moved 0.00.**
The mean is linear in the sensor error and `act_k` multiplies a zero-mean term, so no amount of smearing can
move it; it COULD still have moved through Loop's dosing, and it did not. TIR and t70 are threshold
functionals of the same CGM, and both moved — TIR's response 7.53 -> 6.58 and t70's 1.80 -> **2.09**, in
OPPOSITE directions. The level carries none of it (expectations 1.34 / 1.29 / 1.11 against observed 1.35 /
1.48 / 0.95).

**So: read the MEAN row as the measure of damping.** A TIR ratio quoted on this pool carries a
sensor-variance component worth up to 0.18 for a term with no body dynamics whatsoever, and the CGM's
marginal width is a property of the sensor model, not of the body being tested.

**This does NOT withdraw L 656, L 661 or L 649, exactly as registered in advance.** All three body arms
moved the MEAN as well as TIR — `ge_order` 3 +0.22 / +0.38, `act_frag` +0.21 / +0.27, `sg_rate` +0.17 /
+0.16 — and the mean move is the signature smearing cannot produce. Their verdicts stand on the artefact-free
row. What is corrected is the HEADLINE: quote the mean, and treat the TIR half as partly instrument where an
arm added CGM variance — `ge_order` 3 is where this bites, its TIR move being 1.7x its mean move.
**`sg_rate` is a useful control on the story**: it SUPPRESSES fast motion (L 649), so smearing predicts its
TIR ratio should have fallen, and it rose +0.16 beside mean +0.17 — consistent with pure dosing, which is a
second independent check.

**The open question narrows rather than closes.** "Why does an added short-timescale component damp the
change response" cannot be answered by "added short-scale variance", because the term that adds short-scale
variance and nothing else leaves the mean exactly where it was. The question is now specifically about the
MEAN response and BODY mechanisms, with `act_k` a measured null on it.

**And there is a direction here for the standing goal, with its condition attached.** The twins are 19% too
smooth by day (L 648). Smearing LOWERS a TIR response, so the FIELD's own TIR response — measured on donor
CGM that carries that extra short-scale variance — is already smeared while ours is not, and closing the
daytime deficit by ANY route raises the ratio, since the density effect depends on the CGM's width and not on
its source. `act_k` is the one measurement of that: **1.30 -> 1.48.** So the twins' TIR under-response is
probably WORSE than the reference's number says and the apparent 1.30 is flattered by a sensor that is too
quiet. Condition: `act_k`'s size is not adopted (L 667) and L 659 holds that the daytime deficit's
attribution is undecidable from this data, so read 1.48 as "the ratio under one candidate's sizing of the
missing daytime variance", never as the corrected value.

**`act_k`'s record is now complete and its disposition is unchanged**: off on the reference (declined at
L 667 on paired fidelity and the guard), usable at 1.5 where daytime short-scale structure is the question.
Quote its change response as **mean-neutral, TIR more damped, t70 and t54 nearer the field** (|1 - r| 0.09
-> 0.05 and 0.44 -> 0.29, t54 a guard), **with the TIR ranking halved** (rho 0.16 -> 0.09; mean rho 0.33 ->
0.30). Never as prediction-neutral.

**Two honesty notes.** (i) My registered LEVEL prediction was wrong in direction: I expected the pre-edit
level to drift UP, from the unrefit cohort arm running +1.4 above rf2, and it drifted DOWN 0.7 (143.5 ->
142.8). The level-only expectation column handled it either way, which is precisely why L 638 says to read
that column rather than to trust a predicted drift. (ii) t70's OPPOSITE sign fits the same density argument
— one threshold with most mass above it, so smearing raises the density at 70 and a level shift moves more
minutes — but that was NOT pre-registered, so it is a story that fits, pending the direct probe.

**The probe, and it needs no simulation** (job 180): add synthetic iid noise to the REFERENCE arm's
already-saved CGM before scoring, at a few sd values, and read the ratios against added sd. It isolates pure
marginal smearing with no dosing feedback and no activity keying, so it tests the density story including
t70's sign, and it yields the sensitivity constant d(ratio)/d(sd) that every future e-pool arm needs in order
to read its own TIR number. It is valid for this question because the density effect depends on the MARGINAL
width, which iid and autocorrelated noise of the same sd smear identically — and it says nothing about the
structure function, where the autocorrelation is the whole point.

**670. (SCALE-RESOLVED AT L 671: the mechanism IS real above ~6 mg/dL and simply too weak to matter;
this lesson's refutation holds exactly as scoped, at sensor scale.) THE MECHANISM I PUBLISHED IN L 669 IS
REFUTED AT SENSOR SCALE, ONE HOUR AFTER PUBLISHING IT. Pure
marginal CGM smearing moves NO response ratio, so `act_k`'s TIR move is not measurement noise and L 669's
field-side corollary is WITHDRAWN.** Job 180 added synthetic iid noise to the reference arm's own saved CGM
and re-ran the same estimator — no sims, no dosing feedback, nothing but a wider marginal:

| added iid sd (mg/dL) | mean r | TIR response | TIR r | t70 r |
|---|---|---|---|---|
| 0.0 | 1.34 | +7.53 | 1.27 | 1.14 |
| 1.0 | 1.36 | +7.59 | 1.27 | 1.05 |
| 2.0 | 1.39 | +7.57 | 1.28 | 1.10 |
| 3.0 | 1.35 | +7.55 | **1.29** | 1.11 |

Prediction 1 passed, which is what makes the rest readable: **mean's ratio is flat in sd**, so the probe and
the estimator behave as described. Predictions 2 and 3 FAILED. TIR's ratio moves **0.02** over the whole
range and the variant's TIR response moves **+0.3%** (7.53 -> 7.55), against `act_k`'s **−13%** (7.53 ->
6.58) — a factor of 40. t70's ratio is non-monotone (1.14 / 1.05 / 1.11 / 1.10 / 1.11) with no trend, so the
post-hoc density story for its opposite sign is unsupported as well.

**What this removes from the record.** L 669's observation stands exactly as measured — `act_k` moves TIR's
level-adjusted ratio 1.30 -> 1.48 and t70's 1.09 -> 0.95 with the mean's at 1.35, pre-registered and
level-corrected. Its EXPLANATION does not, and with it go three things I should not have written before this
probe ran:
 - "the TIR ratio is sensitive to the CGM's OWN noise" — refuted at the scale `act_k`'s term actually adds;
 - "the TIR half of `ge_order` 3 / `act_frag`'s damping may be partly smearing" — there is no smearing to
   attribute it to, so their TIR numbers need no discount and their verdicts stand unqualified;
 - **"the twins' TIR under-response is probably worse than 1.30, because the field's own CGM is already
   smeared"** — withdrawn outright. It was the one conclusion in L 669 with a bearing on the goal and it
   rested entirely on this mechanism. A jumpier field CGM does not measurably flatten the field's TIR
   response.

**And the probe found the number that reframes the question.** `act_k`'s CGM marginal sd is **50.79 against
the reference's 48.95** (median over 120 events) — an iid-equivalent widening of **13.6 mg/dL**, where its
noise term can only add about 2–4 directly (G7 sigma 1.8, doubled at most while active). So the great majority
of that widening is **the body's own trajectory changing through Loop's dosing**, not the sensor. `act_k` makes
Loop act on a noisier signal and the real glucose distribution comes out wider.

**So the honest state is: the observation is unexplained, and BOTH available accounts are now against it.**
Measurement smearing is refuted here. Trajectory dispersion is contra-indicated by L 662, which measured
dispersion against damping across eight arms at −0.17 to −0.43 — the WRONG sign — and settled it with a
matched pair at equal sd responding 1.16 against 1.66. I am not inventing a third mechanism to cover the gap.

**The probe's own limit, which is why this is not yet closed:** it tested 0–3 mg/dL, the scale of a sensor
noise term, and `act_k`'s marginal widening is equivalent to 13.6. The extension is the same script at sd 6 /
10 / 14 / 20 (job 181), and it discriminates sharply. **Pre-registered: if TIR's ratio reaches ~1.48 near
sd 13-14, then width DOES carry the effect — not as measurement noise but as trajectory dispersion — and
L 662's eight-arm null becomes the thing that needs resolving (most likely because dispersion there varied
with mechanisms that moved the response the other way, a confound a controlled sd sweep does not have).** If
TIR's ratio stays near 1.27 even at sd 20, width is excluded at every scale and `act_k`'s TIR move belongs to
something specific about an activity-keyed daytime term, which is where edits bite hardest and which no arm
has isolated.

**Method, and it is the point of this lesson.** The observation was pre-registered and survives. The
MECHANISM was an inference published as a result, and the only reason it was caught within the hour is that
the probe's predictions were registered in the same breath as the lesson. Two rules follow, and the second is
the one I broke: **(1)** when a result's interpretation rests on an untested mechanism, register the test and
quote the OBSERVATION as the finding until it returns; **(2)** never carry an untested mechanism forward into
a conclusion about the model's standing limits — the "TIR under-response is worse than 1.30" sentence was
labelled "held loosely" and was still wrong to write, because a caveat does not make an inference a
measurement. L 669 stands as the measurement; this lesson is its interpretation.

**671. SCALE-RESOLVED AND CLOSED. The smearing mechanism is REAL in form — TIR up, t70 down, mean flat, all
monotone — and far too WEAK to contaminate any arm in this record: about +0.008 of TIR ratio per mg/dL of
added CGM sd. So no TIR ratio needs a discount, and L 669's field-side corollary stays withdrawn, now on a
number rather than an argument.** Job 181 swept the same zero-simulation probe to the scale `act_k` actually
produces:

| added iid sd | mean r | TIR response | TIR r | t70 r | t54 r |
|---|---|---|---|---|---|
| 0 | 1.34 | +7.53 | 1.27 | 1.14 | 0.58 |
| 6 | 1.34 | +7.48 | 1.30 | 1.04 | 0.53 |
| 10 | 1.35 | +7.23 | 1.33 | 0.90 | 0.50 |
| 14 | 1.36 | +7.07 | 1.36 | 0.90 | 0.42 |
| 20 | 1.39 | +6.77 | **1.43** | **0.82** | 0.31 |

Condition (C) holds throughout — the mean's response moves −17.59 -> −17.57 across the whole sweep — so every
row is interpretable. **The two directional predictions of L 669 are now CONFIRMED by a controlled sweep**:
TIR's ratio rises monotonically and t70's falls monotonically, which is exactly the density argument (TIR has
two thresholds with mass inside them, t70 one with mass above it). t70's sign was flagged in L 669 as a
post-hoc story and is now a measurement. **L 670's refutation was correctly SCOPED to sensor scale** — it
tested 0–3 mg/dL and said so — and that scoping is the only reason the two lessons do not contradict: at
sd 3 the effect is 0.02, below the noise; the mechanism needed four times the range to become visible.

**The sensitivity is the number worth keeping, and it is what closes the thread:**
`d(TIR r)/d(sd)` ~ **+0.008 per mg/dL** and `d(t70 r)/d(sd)` ~ **−0.016 per mg/dL** over 0–20. A sensor-noise
difference between two arms is 1–3 mg/dL, so the ratio contamination is **<= 0.03** — negligible against the
0.2–0.4 moves this record argues over. **So "read the mean row because TIR carries sensor variance" is right
in principle and practically irrelevant, and no arm's TIR number in L 656, L 661, L 649 or anywhere else needs
a correction.**

**`act_k` decomposed at its own iid-equivalent widening of 13.6 mg/dL** (raw ratios, matching the probe's own
sd = 0 row):

| row | rf2 | `act_k` | width alone at sd 13.6 | verdict |
|---|---|---|---|---|
| TIR | 1.27 | 1.48 | ~1.36 | width explains ~**43%** |
| t70 | 1.14 | 0.99 | ~0.90 | width **over**-explains, 1.6x |
| t54 | 0.58 | 0.71 | ~0.43 | width predicts the **opposite sign** |
| mean | 1.34 | 1.36 | ~1.36 | flat on both, trivially |

So width is a PARTIAL account: about half of the TIR move, too much of t70, and wrong in sign on t54. The
residue is smaller than L 670 recorded but it is still open.

**And the reframing that matters more than the residue: there is no instrument artefact to correct for.**
`act_k`'s noise term can add only 2–4 mg/dL directly, so almost all of its 13.6 is **the body's own trajectory
getting wider** through Loop acting on a noisier signal. A smaller TIR response under a genuinely wider glucose
distribution is a REAL consequence of the arm, not a measurement illusion. The artefact case — CGM widened
without truth widening — is bounded at <= 0.03 by the sensitivity above.

**The field-side corollary stays withdrawn, now quantitatively.** The donors carry ~1.4 mg/dL more daytime
short-scale variance than the twins at the 5-min lag (L 648), and the marginal sd that this mechanism acts on
is 48.95, dominated by excursions rather than short-scale noise. So the field's extra jumpiness buys <= 0.025
of ratio, not the 0.18 L 669 attributed to it. The twins' TIR under-response is 1.30, as measured, and nothing
here makes it worse.

**L 662 is not contradicted either.** Its eight-arm null compares arms whose dispersion varied WITH mechanisms
that moved the response the other way; this sweep holds the mechanism fixed and varies width alone. Both hold:
width has a real, weak effect, and mechanism differences dominate it by an order of magnitude — which is why
dispersion does not predict damping across arms.

**The arc, recorded because the procedure is the transferable part.** Observation pre-registered and measured
(L 669) -> mechanism inferred, published as a result, and carried into a claim about the model's standing
limits (L 669, the error) -> refuted at the scale tested, with the refutation SCOPED to that scale (L 670) ->
reinstated in form, quantified, and found too weak to matter (L 671). Two things worked: registering the
probe's predictions alongside the lesson, which caught the over-claim within the hour, and scoping the
refutation to what was measured, which left the reinstatement available instead of burying a real mechanism.
One thing did not: three of the four steps would have been unnecessary if the mechanism had been labelled an
inference and tested before any of it was written down.

**672. (READ L 674. The unequal-need artefact is REFUTED and the separation survives on a fractional
basis, sharper — but calling the ratio `dG/dI` is NOT licensed: both the glucose and the dose response are
closed-loop OUTCOMES of the same edit, so their ratio is not a body parameter. The columns stand; the
dG/dI label does not.) THE DAMPED CHANGE RESPONSE IS NOT THE CONTROLLER. Loop delivers MORE insulin per unit edit in every
variant; what differs is how much glucose moves per delivered unit, and that separates PERFECTLY by what the
arm does to the insulin-INDEPENDENT restoring force.** Jobs 182 and 183, zero simulations — `truth["delivered"]`
out of eight e-pool arms already on disk, each labelled from its own `meta.json` and printed in the log.

| arm | what it does | dose/ref | mean resp/ref | **glucose per delivered unit** |
|---|---|---|---|---|
| rf2e_s | reference | 1.000 | 1.000 | 1.000 |
| go3e2 | `ge_order` 3 | 1.185 | 0.862 | **0.727** |
| rt1_e | `sg_rate` 0.55 | 1.114 | 0.889 | **0.798** |
| afe1 | `act_frag` on | 1.048 | 0.865 | **0.825** |
| akfe1 | `sensor_act_k` 1.5 | 1.061 | 1.002 | **0.944** |
| sk1_e | `sg_kappa` 0.15 | 1.116 | 1.274 | **1.141** |
| sm1_e | smooth A1d | 1.131 | 1.279 | **1.131** |
| sr1_e | smooth A1d + `sg_rate` | 1.029 | 1.307 | **1.270** |

Condition (A) passed first — the reference's own dose response is **+9.96 U/day per log-unit**, clearly
positive — and the instrument was validated before it was read: its glucose column reproduces
`score_change.py` to 0.04 U and its damping ratios reproduce L 656 / 661 / 669 to three decimals.

**Both registered predictions landed.** `rt1_e` was predicted at dose/ref >= 1.0 with mean/ref ~0.89 and
glucose-per-unit clearly below 1: measured 1.114, **0.889**, 0.798. The three force-cutters were predicted
above 1 because they remove the term in `dG/dI = −SI·G / (SG + SI·I·…)`'s denominator: measured 1.141, 1.131,
1.270. **The sign separation is perfect — four motion-adders all below 1, three force-cutters all above —
and the dose response is UP in all seven.**

**So the CONTROLLER branch is refuted and the question the overlay has carried for three arms is answered.**
It was never "Loop spends its authority chasing the extra motion": Loop over-delivers in every variant, by
3–19%, and still gets less glucose movement in the damped ones. The damping is **dG/dI**, the body's response
per unit of insulin actually delivered. And it points at the same term two independent lines already
indicted (L 635): the insulin-independent restoring force is too strong, and the arms that cut it are
precisely the ones that respond more per unit delivered.

**What is MEASURED and what is INFERRED, kept apart this time (L 670's lesson).** Measured: the sign
separation above, on seven arms, with the dose row as the discriminator. Inferred: *why* adding
short-timescale motion lowers glucose per delivered unit — presumably because more motion means more dwell
where the force opposes the change, with A1b's `g > gb` gating (L 596) making it asymmetric. That account is
NOT established here, and the table does not support it on its own: within the motion-adders, `t180` orders
them only roughly (23.4 -> 0.727, 20.5 -> 0.798, 20.6 -> 0.825) and `akfe1` breaks it (20.9 -> 0.944). The
direct test I first registered here — each arm's **dwell-weighted restoring force** against its
glucose-per-delivered-unit — is **VACUOUS, and job 184 replaces it**: read off the code, the default
insulin-independent term is `ge = sg * (g - gb)` (physiology.py:506), LINEAR in g, so its dwell-weighted
value depends only on the mean and has no dispersion dependence at all. A linear term has no Jensen gap.
The model's actual nonlinearity is the **kink in the insulin coefficient**: `mm(g) = gb + kappa*(g - gb)`
above Gb and `g` below it (physiology.py:493), and `-mm(g)*risk(g)` IS the coefficient on insulin action in
the ODE, so for `kappa` < 1 it is CONCAVE at Gb and added dispersion lowers the average insulin effect.
Right sign for all four motion-adders, and a named term (A5's `kappa`) rather than a new one. Job 184
measures it with the gate stated in advance: `kappa` is drawn lognormally with median ~1.0, and at exactly 1
the kink vanishes, so a cohort centred there cannot carry the damping this way and that result is a stop, not
support. The renal term above ~218 mg/dL is reported beside it as the named alternative, so it cannot be
invoked afterwards.

**L 662's conclusion survives and its evidence line is REPLACED, because the pair it quotes does not
reconcile.** It settles the dispersion explanation with "`sk1_e` and `sr1_e` share the pre-edit mean (158.5 /
158.6), the sd (64.1 / 63.5) and t180 (32.7 / 31.3), and respond 1.16 against 1.66". The saved canonical logs
give those arms own levels 157.0 / 155.4 and level-adjusted responses **1.06 / 1.04** — nearly identical,
which cannot carry a 1.16-vs-1.66 contrast; and both are force-CUTTERS, so they were never an informative
pair. The verified pair is **`afe1` and `akfe1`**: pre-edit level 143.3 / 142.8, sd **52.0 / 52.1**, t180
20.6 / 20.9 — matched to a tenth — responding **0.865 against 1.002**, a 14% difference at matched
dispersion. Quote that. The sign across all eight arms also reproduces L 662's: dispersion goes with MORE
response, not less, which is the opposite of any smearing story — though across these arms dispersion is
collinear with the mechanism (the force-cutters are the wide ones), which is exactly why the matched pair is
the evidence and the correlation is not.

**And `sr1_e` is NOT the `sg_rate` arm, which is the mistake this round cost.** Its `meta.json` reads
`sg_km` 63.2, `sg_g0` 80.4, `sg_mult` 0.896, `sg_rate` 0.55 — the smooth A1d form WITH `sg_rate` on top.
`sg_rate` alone is **`rt1_e`**, whose 1.52 / 1.46 are what L 649 and the overlay correctly quote. I picked
`sr1_e` by name, in the very script that cited L 663's rule against doing exactly that, and only the
meta.json check caught it. **Extend L 663: label an arm from its own `meta.json` or `cohort.json` in the
script that reads it, and print the labels beside the numbers** — a name is a hypothesis about an arm, and
the config is the arm. Note what it also shows: `sg_rate` adds nothing to the smooth form on this half
(1.06 -> 1.04) while costing 1.00 -> 1.52 on top of the reference, so its effect is entirely about what else
is carrying the force.

**Where this leaves the prediction half.** The damped response is localised: not the controller, not
dispersion, not measurement, but glucose moved per unit insulin delivered — and the only lever measured to
improve it is cutting the insulin-independent force, which L 639 / 642 showed costs doubled lows at every
parameterisation of A1d, monotone in the dwell-weighted force kept. **Both halves of that are now measured
from the same quantity**, which is why no setting of A1d can satisfy both: the response wants less total
force and the low side wants it kept near lows. A term that lowers the AVERAGE force while keeping the
near-low defence is therefore the shape of the only remaining candidate, and by L 642 it cannot be a
reparameterisation of A1d — it has to come from outside that component.

**673. BOTH named nonlinearities are EXCLUDED, so nothing in the model is positioned to make `dG/dI` depend
on the trajectory — and that turns the suspicion on L 672's own metric, which is now under test.** Job 184,
the replacement for L 672's vacuous test, measured the insulin coefficient's curvature over the trajectories
themselves:

| arm | curv = K / K_lin | renal dwell | g/dose |
|---|---|---|---|
| rf2e_s | 1.0000 | 0.0285 | 1.000 |
| go3e2 | 1.0001 | **0.0361** | **0.727** |
| rt1_e | 1.0000 | 0.0277 | 0.798 |
| afe1 | 1.0001 | 0.0286 | 0.825 |
| akfe1 | 1.0001 | 0.0299 | 0.944 |
| sk1_e | 1.0000 | 0.0576 | 1.141 |
| sm1_e | 1.0000 | 0.0621 | 1.131 |
| sr1_e | 1.0000 | 0.0554 | 1.270 |

**The gate fired exactly as registered and it is a STOP.** `kappa` over 588 people: median **1.003**, p10
0.590, p90 1.647, **50% below 1** — the cohort is centred precisely where the kink vanishes, with concave
and convex people in equal measure. The measured curvature is **1.0000–1.0001**, a 0.01% effect against
g/dose moves of up to 27%, so A5's `kappa` kink is excluded by three orders of magnitude. Registering that
gate in advance is what stops this being written up as support.

**The renal term is excluded too, and by its ORDERING rather than its size.** Inside the motion-adders it
runs backwards — `go3e2` has the highest renal dwell (0.0361) and the LOWEST g/dose (0.727), `rt1_e` the
lowest dwell (0.0277) at g/dose 0.798 — and across the groups it is simply the level (the force-cutters sit
13 mg/dL higher, so twice the time over a ~218 mg/dL threshold). It is also the wrong SIGN for them: renal
clearance is a loss term, so more of it means a larger denominator and LESS response, while those arms
respond more. Reporting it in advance is what stops it being invoked afterwards.

**So the model has no mechanism positioned to produce the effect, and the honest next suspect is the
instrument.** The settings edit is a PROPORTIONAL change — `x = log(basal ratio) − log(ISF ratio)` — so a
person who needs more insulin gets a larger ABSOLUTE dose change from the same `x`. If the damped arms'
twins simply run on more insulin, their dose response in U/day is bigger for arithmetic reasons alone, and
dividing the glucose response by it manufactures "the body responds less per unit" exactly as observed.
Job 185 tests it directly: pre-edit mean delivered U/day per arm against the dose response, and g/dose
recomputed on a FRACTIONAL dose basis. **Registered: if dose/ref tracks baseline-need/ref for every arm, the
absolute normalisation carries no information, L 672's dG/dI reading is an artefact and reduces to "the
damped arms need more insulin", which is already known — and L 672 gets corrected.** If dose/ref clearly
exceeds it, the reading survives with the need component removed and the fractional column is the number to
quote. Either way the fractional one is what carries forward, being invariant to how much insulin a person
uses.

**Recorded now rather than after the answer, because L 672 is already pushed.** What L 672 measured stands
whatever job 185 says: Loop's delivery response to an edit is LARGER in every variant, and the glucose
response is smaller in the motion-adders — the controller is not under-delivering. What is under test is
only the division of one by the other, which is the step that made it a statement about the body.

**674. The artefact test CLEARS the metric, a registered stop condition fired and I am overriding it with
reasons, and the interpretation is still not licensed — because in a closed loop BOTH the glucose response
and the dose response are outcomes. What job 184 could not find, job 184 was built to miss: the nonlinearity
is not curvature in glucose, it is the COVARIANCE between insulin action and glucose.**

| arm | base_TDD / ref | dose / ref | **fdose / ref** | mean / ref | g/dose_frac |
|---|---|---|---|---|---|
| rf2e_s | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| go3e2 | 1.027 | 1.185 | **1.156** | 0.862 | **0.745** |
| rt1_e | 1.008 | 1.114 | 1.095 | 0.889 | 0.812 |
| afe1 | 1.000 | 1.048 | 1.059 | 0.865 | 0.817 |
| akfe1 | 1.004 | 1.061 | 1.019 | 1.002 | 0.983 |
| sk1_e | 1.090 | 1.116 | 0.970 | 1.274 | **1.313** |
| sm1_e | 1.092 | 1.131 | 0.982 | 1.279 | 1.302 |
| sr1_e | 1.080 | 1.029 | 0.921 | 1.307 | **1.419** |

**(1) The unequal-need artefact is REFUTED, which was the registered alternative.** The motion-adders'
dose response exceeds their baseline need by 5–15% (`go3e2` 1.185 against 1.027, `rt1_e` 1.114 against
1.008), and the force-cutters' barely does or falls below it (`sr1_e` 1.029 against 1.080). So the absolute
normalisation is not empty arithmetic. On the fractional basis the separation is sharper, not weaker —
0.745 / 0.812 / 0.817 / 0.983 against 1.302 / 1.313 / 1.419 — and perfect.

**(4) The registered SANITY condition fired, and I am overriding it rather than quietly dropping it.** I
registered that the reference's own fractional dose response should be of order 1, "because a log-unit of
commanded insulin ought to buy roughly a log-unit of delivered insulin", and that far from 1 means the rest
should not be read. It measures **0.234**. The expectation was wrong, not the measurement: it is an
OPEN-loop argument, and in closed loop making the settings more aggressive drives glucose down and Loop then
backs off, so the delivered change is much smaller than the commanded one. 0.234 is what that attenuation
looks like. The override is safe for a specific reason — the absolute scale cancels in every ratio reported
here, since all eight arms are measured against the same index — so the condition was MIS-SPECIFIED: it
should have been about the ratios' stability, not the scale's absolute value. Recording it because a
pre-registration that gets waived casually is worth nothing.

**(2) And the interpretation is STILL not licensed, for a reason that explains why job 184 found nothing.**
`g/dose` divides one endogenous outcome by another: the settings edit `x` is the only exogenous variation,
and BOTH glucose and delivered insulin respond to it. The ratio of two reduced-form responses is the Wald /
IV estimator of `dGlucose/dDose`, which identifies a causal effect **only if `x` affects glucose solely
through the total dose** — and that exclusion restriction plainly fails here, because an ISF / CR / target
edit changes Loop's forecast and the TIMING and shape of delivery, not just its total. So the ratio can
differ across arms with `dG/dI` completely unchanged, and there need be no structural mechanism for job 184
to find. **Do not read a ratio of two closed-loop outcomes as a body parameter.**

**What it IS a statement about, and the quantity to measure next.** The insulin term in the ODE is
`xact * mm(g)` — BILINEAR — so its mean is `E[xact]*E[mm] + cov(xact, mm(g))`. Job 184 computed `E[mm]`
alone, holding insulin out, which is exactly why it measured 1.0000: curvature in `g` is not the channel,
the **covariance** is. Insulin delivered while glucose is already low does less glucose-lowering than the
same insulin delivered while glucose is high, and an arm that adds short-timescale motion changes how well
Loop's delivery lines up with the glucose it is meant to act on. That is a statement about the MATCH between
delivery timing and need, not about the body's sensitivity — and it predicts the sign: the motion-adders
should carry a more negative relative covariance, the force-cutters a less negative one.

**Job 186, registered:** per event per arm, the relative covariance `cov(absorbed, mm(bg)) /
(E[absorbed]*E[mm])` from the saved traces, against `g/dose_frac`. If it orders the eight arms as
`g/dose_frac` does, the damping is delivery-to-need MISMATCH and the lever is the controller's behaviour
under a noisier signal, not a body parameter — which would also explain why no body candidate has ever moved
it. If it does not order them, the effect has no account in the model's own ODE and I will say exactly that
rather than reach for a fifth candidate.

**The chain of what survives, stated once.** Measured and robust: Loop's delivery response to an edit is
larger in every variant (over baseline need, 5–15% in the motion-adders), and glucose moves less in the
motion-adders and more in the force-cutters, with perfect sign separation on both normalisations. Refuted:
the controller under-delivering (L 672), measurement smearing (L 670 / 671), unequal need (here), `kappa`'s
kink and the renal term (L 673). Not licensed: calling the ratio `dG/dI` or a body property. Open: whether
the covariance channel accounts for it.

**675. The covariance channel FAILS, backwards — so five accounts of the damped change response are now
excluded and the reason is identification, not effort. The measurement that can settle it does not need a
controller at all, and the first look says the BODY is innocent.**

Job 186 measured the term job 184 held out, `cov(absorbed, mm(bg)) / (E[absorbed]*E[mm])`, at three action
lags. The registered sign was that a damped arm should be LESS positive — insulin arriving when glucose is
high does more lowering per unit:

| arm | rel_cov@0 | /ref@0 | /ref@60 | g/dose_frac |
|---|---|---|---|---|
| rf2e_s | 0.0997 | 1.000 | 1.000 | 1.000 |
| **go3e2** | 0.1296 | **1.300** | **1.616** | **0.745** |
| rt1_e | 0.1011 | 1.014 | 1.422 | 0.812 |
| afe1 | 0.1055 | 1.058 | 1.162 | 0.817 |
| akfe1 | 0.1058 | 1.061 | 1.243 | 0.983 |
| sk1_e | 0.1318 | 1.322 | 2.046 | 1.313 |
| sm1_e | 0.1340 | 1.344 | 2.011 | 1.302 |
| sr1_e | 0.1310 | 1.314 | 2.045 | 1.419 |

**It orders them BACKWARDS.** `go3e2` carries the highest relative covariance of any motion-adder (1.300,
and 1.616 at the 60-minute lag — right among the force-cutters) while being the MOST damped arm at 0.745,
and the reference has the lowest covariance of all eight. The magnitude fails too: `rel_cov` is ~0.10, so a
0.34 relative spread moves the insulin term by ~3%, against a 0.67 span in `g/dose_frac`. Both registered
tests fail, so by condition (3) the effect has **no account in the model's own ODE** and I am not reaching
for a sixth candidate.

**The five exclusions, in one place:** the controller under-delivering (L 672 — it over-delivers in every
variant), measurement smearing (L 670, bounded at 0.008 per mg/dL by L 671), unequal insulin need (L 674 —
the dose response exceeds baseline need by 5–15% in the motion-adders), `kappa`'s kink and the renal term
(L 673 — 0.01% and the ordering backwards), and now the delivery-to-need covariance.

**Why that pattern is expected rather than frustrating.** L 674's identification argument says `g/dose`
divides two closed-loop OUTCOMES of the same edit, so it is not a structural parameter and there need be no
mechanism to find. The way out is to stop inferring `dG/dI` and measure it, which means varying insulin
EXOGENOUSLY — impossible with a controller in the loop, and straightforward against `physiology.Body`
directly. Job 187 does exactly that: each person's own `person.body`, the arm's knobs through the same
`bp.scaled(...)` call `world.py:711` uses, a fixed meal pattern, a fixed insulin schedule, **no Loop
anywhere**, each configuration calibrated to the same 145 mg/dL mean, then insulin x1.1.

**Two arms are excluded on principle rather than skipped.** `akfe1` touches the SENSOR only, so its body is
bit-identical to the reference's and its open-loop `dG/dI` is analytically equal — consistent with its being
the least damped motion-adder at 0.983. `afe1`'s `act_frag` is world-level activity generation, not a
`BodyParams` field, so it cannot be applied here at all.

**A two-person smoke test before queueing caught two defects, and one of them would have invalidated the
gate.** `sg_mult` is not a `BodyParams` field — `person.py:270` applies it when `sg` is SAMPLED — so three
configurations were erroring rather than running. And uncalibrated, the reference settles at **216 mg/dL**
with `sg_kappa` at **286**: the first sitting ON the per-person renal threshold (~218) and the second well
past it, where every force term here is level-dependent and `dG/dI` is proportional to G besides. Comparing
configurations at different levels would have measured the level — the L 638 trap in a new place — so each
(person, configuration) is now bisected to the same mean first. **Smoke-test a new driver on two cases
before queueing it; the defects it finds are the ones that would otherwise be read as results.**

**First look, n = 3, gate PASSING — and it points away from the body.** The three force-cutters read 1.517 /
1.636 / 1.654 against the reference, which is the registered gate and the direction their mechanism
requires, so the driver works. `ge_order` 3 reads **0.973** and `sg_rate` **1.014** — EQUAL within 3% —
against closed-loop damping of 0.745 and 0.812. If that holds at n = 60, the body responds to exogenous
insulin exactly as the reference does, the damping is a controller-and-signal phenomenon rather than a
physiological one, and the whole search for a body mechanism was looking in the wrong place. Three people is
not a result; job 187 runs sixty.

**676. SETTLED, AND IT RETIRES A WHOLE CLASS OF SEARCHING: the short-timescale arms' damped change response
is ENTIRELY a CONTROLLER phenomenon. Their bodies respond to exogenous insulin exactly as the reference's
do. Measured open loop, with no Loop in the path, at a matched glucose level, on 60 people.**

| config | open-loop `dG/dlogI` / ref | closed-loop `g/dose_frac` | agree? |
|---|---|---|---|
| reference | 1.000 | 1.000 | — |
| `ge_order` 3 | **1.013** | **0.745** | **NO — 0.27 apart** |
| `sg_rate` 0.55 | **0.993** | **0.812** | **NO — 0.18 apart** |
| `sg_kappa` 0.15 | 1.303 | 1.313 | YES — 0.01 |
| smooth A1d | 1.390 | 1.302 | 0.09 |
| smooth A1d + `sg_rate` | 1.408 | 1.419 | YES — 0.01 |

**The gate passed**: the three force-cutters all read above the reference, as the ODE requires of anything
that shrinks `dG/dI`'s denominator, so the driver measures what it claims to.

**And then the table splits in two, which is the result.** For every arm that genuinely changes the BODY, the
closed-loop ratio recovers the open-loop structural sensitivity almost exactly — 1.303 against 1.313, 1.408
against 1.419, 1.390 against 1.302. So `g/dose_frac` IS a good estimator of `dG/dI` when a body parameter
moved. For the two short-timescale arms it is not: their open-loop sensitivity is **equal to the reference's
within 1-2%** while their closed-loop response is damped by 19-26%. **The whole of that damping is
controller-side.**

**What this retires.** Four arms have been read as evidence about the body's response to a settings edit —
`ge_order` 3 (L 656), `act_frag` (L 661), `sg_rate` (L 649) and `act_k` (L 669) — and the overlay carried
"nothing yet explains why an added short-timescale body component damps the response" as an open question
for three of them. It is not a body question. Adding short-timescale motion does not change how the body
answers insulin; it changes how **Loop** answers the glucose it sees, and a body candidate will never fix it.
That also explains, without any further mechanism, why five successive accounts came up empty (L 670-675):
they were all looking inside the body.

**What it does NOT say.** The REFERENCE's own damping against the field (mean 1.35, TIR 1.30) is a different
quantity — twin against donor, not arm against arm — and this instrument cannot address it, because there is
no open-loop field. The claim here is narrow and firm: the EXTRA damping an added short-timescale component
brings is controller-side. Whether the reference's baseline 1.35 is too is a separate question, and the one
worth asking next.

**Caveat, stated with its size.** The per-person insulin calibration bisects on [0.6, 2.0] and CLIPS at the
ceiling for the force-cutters — they settle at 161 mg/dL against the reference's 153, so roughly 5% of their
1.30-1.41 is the level (`dG/dI` is proportional to G), making them ~1.24-1.34 corrected. The gate passes
either way. The two rows that carry the conclusion are clean: `ge_order` 3 at 151.4 and `sg_rate` at 153.4
against the reference's 153.2, so their nulls are measured at a matched level and if anything `ge_order` 3's
1.013 understates it slightly. Widen the ceiling if the force-cutters' magnitude ever matters.

**Limits of the instrument, as registered before the run:** no modulators, one fixed meal pattern, no
activity, no sensor, no behaviour. It measures the body's sensitivity to exogenous insulin under a clean
schedule, which is exactly the structural quantity and nothing more. `akfe1` was excluded on principle — it
touches the sensor only, so its body is bit-identical and its open-loop value is analytically equal, which
is consistent with its being the least damped motion-adder (0.983) — and `afe1` because `act_frag` is
world-level activity generation, not a `BodyParams` field.

**Method, the part worth keeping.** Six accounts were tested on closed-loop outcome ratios and all six
failed, because the ratio of two outcomes of the same exogenous shock is not a structural parameter (L 674).
One open-loop measurement, built in an afternoon against `physiology.Body` with no controller, answered it
in one table. **When a quantity is defined as a ratio of two endogenous outcomes, stop looking for the
mechanism and go build the exogenous version of the experiment.**

**677. Our replayed Loop's DELIVERY response to a settings edit matches the real deployment's — +9.96 U/day
per log-unit against the field's +9.14, at baselines of 36.41 and 36.66. So the reference's damped glucose
response is NOT Loop under-delivering. At matched delivered insulin the twins' glucose moves about 0.68 of
the field's, which is a `dG/dI` statement and puts the body back in scope for the BASELINE damping, even
though L 676 put the short-timescale arms' EXTRA damping entirely on the controller.**

Job 188 took the donors' own delivered insulin from `doses.json` over each event's own `clear_before` /
`clear_after` windows around its real `t_edit`, and regressed the change on the same insulin index
`score_change.py` uses.

| | baseline U/day | dose response per log-unit |
|---|---|---|
| FIELD (588 real edits) | 36.66 | **+9.14** |
| twins (rf2e_s) | 36.41 | **+9.96** |

**The sanity check passed and it is what makes the comparison valid**: the donors' baseline came out 36.66
(p10 17.3, p90 65.0) against the twins' 36.41, so `doses.json` is being integrated right AND the two
populations are matched on insulin need — which is precisely the condition under which the absolute
responses can be compared at all.

**My registered metric was the wrong one, and the numbers say so loudly.** I keyed the test on the FRACTIONAL
response and the field reads **+0.938** against the twins' 0.234 — which is internally inconsistent with its
own absolute figure, since 9.14 / 36.66 = 0.249. The tell is the inconsistency: `f_tdd = d_tdd / pre` is a
per-event ratio and this pool's denominators span p10 17.3 to p90 65.0, so the ratio regression is dominated
by small-`pre` events, and on the field side the numerator also carries real drift and behaviour change,
which that leverage then amplifies. The twins' fractional (0.234 against 9.96 / 36.41 = 0.274) is
well-behaved because its numerator is a clean paired difference. **So the fractional column is unusable on
the field side and 0.938 means nothing.** The absolute comparison at a matched baseline answers the same
question validly, and it is the one to quote. Lesson: a ratio-of-outcomes regression needs its denominators'
spread checked before it is registered as the test, and an internal consistency check — does the ratio
regression agree with absolute/baseline? — catches it immediately.

**Read on the valid metric: delivery is faithful, if anything slightly strong** (9.96 against 9.14, +9%, with
the field's figure the noisier of the two because it is consecutive real windows rather than a paired
before/after on one person and seed — L 611's binding limit). **So the reference's damped glucose response
cannot be Loop failing to act on the edit.** Dividing each side's mean-glucose response by its own delivered
response: field −23.50 / 9.14 = **−2.57** mg/dL per U/day, twins −17.52 / 9.96 = **−1.76**, a ratio of
**0.68**. The twins get roughly two thirds of the field's glucose movement per unit of insulin actually
delivered.

**That is where L 635's independent indictment already pointed**, and it now has a direct measurement behind
it: too much insulin-independent restoring force is exactly what makes glucose move less per delivered unit.
It is also why `sg_kappa` is the only thing that has ever closed the damped response (L 638) — and why it
costs doubled lows (L 639), monotone in the dwell-weighted force at every parameterisation of A1d (L 642).

**The two halves of the damping are now cleanly separated, which they were not this morning:**
 - the EXTRA damping an added short-timescale component brings is **controller-side** — bodies answer
   exogenous insulin identically (L 676);
 - the reference's **BASELINE** damping against the field is **not** delivery — delivery matches — so it is
   the glucose response per delivered unit, i.e. the body, and specifically the force that A1d carries.

**Job 189, registered:** the 0.68 computed properly, per event with a bootstrap CI, on mean, TIR and t70,
rather than by dividing two point estimates. If its CI excludes 1.0 the baseline limit is established as a
per-unit sensitivity defect and the target for this half is the force's magnitude, not its shape (L 642
having closed the shape route). If it includes 1.0, the baseline damping is not established at this pool's
power and L 611's "more events, not more draws" applies again.

**678. The twins' slow glucose motion is 15-17% TOO LARGE, 27-30% at night, while their fast motion is 17%
too small — a pre-registered crossover, confirmed like for like, and it is the first account of the damped
change response that does not live inside A1d.** This started as algebra rather than a measurement, and the
algebra is worth stating because it is exact for this model. In deviation form (`physiology.py:510`) the
sustained response of the body to a proportional insulin change is, to first order,

    R = flux / lam,  flux = -d(dg)/d(ln I),  lam = -d(dg)/dg

— the insulin-mediated disposal rate at the operating point over the TOTAL restoring gain — while the
stationary spread of a mean-reverting process goes as `sigma / sqrt(2*lam)`. So **the change response and the
dispersion are two readings of ONE number, `lam`, and they cannot be traded**: multiplying R by k means
dividing `lam` by k, which multiplies the spread by `sqrt(k)`. That alone explains the shape of every A1d arm
ever run here — `sg_kappa`'s bg_cv 34.2 -> 40.6/41.5/42.0 after a converged refit that held the mean exactly
(L 639) implies `lam` fell to (34.2/41.4)^2 = 0.68, and its response gain was 1.16: the exchange rate the
identity predicts, not a surprise about lows.

Closing L 677's 0.68 needs R x1.47, hence spread x1.21, **and we have no spread headroom — bg_cv 34.2 against
the donors' 34.6.** But the FIELD gets the larger response at the same spread, and under the identity the only
way to do that is a lower `lam` TOGETHER WITH a smaller slow disturbance, `sigma` down by `sqrt(1.47)` = 1.21.
That is falsifiable, and only at long lags, because `sigma` here is the disturbance at the spread's own
timescale (hours) and not the 5-15-min motion of L 648. **The prediction registered before any donor number
existed (handoff 2026-11-03, commit 844d0216) was a CROSSOVER: twins smoother than donors at 5-15 min, and
ROUGHER at 1-4 h by 15-20%.**

ice answered on the e pool (273 donors, our rule, 14-day blocks, pairs only within one unbroken CGM run), and
the comparison is made LIKE FOR LIKE on the e pool's own 408 twin windows from `rf2e_s` — not on `rf2`/`rf2_5k`,
which are the PILOT cohort, the cross-pool slip ice flagged in the same message. Twin / donor:

| lag | 5 | 10 | 15 | 30 | 60 | 120 | 240 | 480 |
|---|---|---|---|---|---|---|---|---|
| day 10-22 | 0.825 | 0.856 | 0.893 | 0.927 | 0.968 | 1.001 | 1.034 | 1.115 |
| night 00-06 | 1.029 | 1.081 | 1.109 | 1.117 | 1.147 | **1.298** | **1.269** | 1.132 |
| all hours | 0.915 | 0.949 | 0.992 | 1.047 | 1.098 | **1.153** | **1.168** | 1.146 |

The day row at 5-15 min (0.825 / 0.856 / 0.893) reproduces L 648's 0.81 / 0.86 / 0.88 **on a different pool
with a different donor set**, which is as good an independent confirmation of that defect as this project has
produced. The crossover is real, it crosses 1.0 at about 2 h, and the excess is **1.15-1.17 all-hours at 2-4 h
and 1.27-1.30 AT NIGHT**, against the 1.21 the identity asked for. Nocturnal, which is new and specific.

**What assembles out of three independent measurements.** The twins' labelled glucose load is 1.10-1.14x the
donors' (L 603), their slow motion is 1.15-1.17x (here), and L 635's literature bracket puts their
insulin-independent force ~1.8x too strong. Those are consistent with ONE picture: too much slow disturbance
and too much restoring force, **cancelling on the spread** (which is why bg_cv matches and why nobody saw it)
while the excess force damps the insulin response to 0.68. Cutting the force alone breaks the cancellation,
which is exactly what `sg_kappa` did. **So the candidate is the PAIR — cut the slow load and cut the force
together** — and each half is already a named lever with its own evidence: `unl_mult` (L 610 calls it the only
real TDD lever, and L 604 measured the 30% cut as level-mediated ALONE) and A1d's magnitude. The two should
cancel on the level as well, the force cut raising it and the load cut lowering it, which is what would let
`resid_m` stay put instead of handing the gain back — the failure mode of five previous candidates (L 604,
629).

**Do not read this as adopted, or as a reason to skip the gate.** The identity's own validation is job 190
(R_pred against a perturbation measured beside it, nine configurations), and what is confirmed so far is a
prediction DERIVED from it, not the identity itself. Two facts found while deriving it, both from the code:
`egp_share` is drawn `uniform(0.7, 0.9)` (`person.py:374`) and routes ~65% of each twin's insulin response
through hepatic EGP suppression, with **no evidence entry anywhere in COMPONENTS, MODEL_GUIDE or evidence/** —
a large unevidenced parameter, but a WEAK lever here, since `sg` is ~80% of `lam` at the operating point and
the split can only move the rest. And the model has no knob that raises the insulin-independent glucose INPUT:
the ODE is in deviation form (`egp - egp_b`), so raising basal EGP changes the insulin-suppression leverage
and adds no load to dispose of, which is why `egp_b` x1.3 left `flux` at 0.999 in the smoke test. The only
route to a larger `flux` at a held level is the glucose LOAD itself — the same lever the pair needs cut, in
the opposite direction. That tension has to be resolved by the measurement, not by the story.

**679. The two halves of the reference are NOT the same model: every e-pool arm runs B3 `day` OFF while the
cohort reference runs it ON — the third sighting of this defect class, this time in my own premise.** Found by
reading an arm's own `meta.json` while checking something else, which is exactly how L 657 and L 665 were
found. rf2's `cohort.json` disables `stress,illness,menstrual,steroid,act_frag` and nothing else, so `day`
takes its code default True (`modulators.py:58`) — the configuration L 668 separated as job 178, measured as
small but not zero, and kept because B3 is evidenced. Every arm under `change_e` carries `"day": false`:
`rf2e_s`, `go3e2`, `rt1_e`, `afe1`, `akfe1`, `sk1_e`, `sm1_e`, `sr1_e`.

**What is NOT affected, stated first.** Every arm-to-arm comparison on this pool is sound, because all nine
arms share the switch — that is a control, not a confound. The verdicts on `ge_order` 3 (L 656), `act_frag`
(L 661), `sg_rate` (L 649), `act_k` (L 669), `sg_kappa` (L 638) and the smooth A1d form (L 642) stand as
comparisons and need no re-running.

**What IS affected is the field-versus-twin ratio**, because the field is not an arm and cannot share the
switch — and that ratio is what L 677's 0.68 glucose per delivered unit and all of L 678's arithmetic rest on.
Registered as job 191 (`dye1`), with the expectation and the decision rule fixed before it runs: B3 is
`exp(N(0, 0.08))` per day at `day_rho` 0, so it adds day-to-day SI variation with no persistence and a mean of
1.0032, and independent day-level noise in the OUTCOME inflates each event's standard error without biasing
the slope — so the prediction is that all four level-adjusted ratios move by less than their CIs. The numbers
to beat are rf2e_s's lvl_adj mean 1.35, TIR 1.30, t70 1.09, t54 0.56, own level 143.5. If |d mean| < 0.10 the
mismatch is harmless FOR THE RATIOS and the two halves may keep their own configurations with the difference
documented; if |d mean| >= 0.10, L 677's 0.68 and every number L 678 derives from it are restated at the
`day`-ON value and `dye1` becomes the e-pool reference.

**And the same arm bounds L 678 in the conservative direction.** B3 is a DAY-LEVEL step in insulin
sensitivity — a slow disturbance at the 24-h scale, which is the scale L 678's excess lives at — so with
`day` ON the 240 and 480-min structure-function rows should RISE, making the twins' 1.15-1.17 excess at 2-4 h
LARGER than published rather than smaller. Registered: the all-hours 240-min ratio should go up from 1.168. If
it goes DOWN, B3 is not acting as a slow disturbance and L 668's "small but not zero" needs re-reading at the
long lags.

**One correction to L 678's numbers, from ice.** Their donor table filters flagged rows (compression lows
among them) and my twin series does not, so the comparison is asymmetric. With the filter off the donors'
night rows rise 2-4%, taking my night ratios from 1.298 / 1.269 at 2 / 4 h to about 1.25 / 1.22; the all-hours
effect is unmeasured but smaller, since compression is mostly nocturnal. Our own compression is rare by
construction (0.03 events per asleep-day, ~0.4 per 14-day window), so it cannot be a large part of the twin
side. Quote the 2-4 h excess as **1.12-1.17 all-hours and 1.22-1.30 at night**, against the 1.21 the identity
asked for. ice also refuted the shared-cause guess I offered them: their generator's night over-spread is flat
from 5 min and already present in the second difference, so it is a fast-motion excess carried up to long
lags, while ours starts at 1.03 and rises — different scales, so different mechanisms, and **this does not
point at the donors' night.**

**680. The baseline damping IS a glucose-response-per-delivered-unit defect, established at the registered
level and marginally: the twins move 0.63 of the field's glucose per unit actually delivered, 90% CI
[0.39, 0.98].** Job 189 replaces L 677's 0.68 — a quotient of two point estimates — with the ratio computed
per event and bootstrapped over the 588 e-pool events that carry both a donor dose record and a twin pair,
each side's outcome slope divided by its OWN dose slope on its OWN covariate set, so a covariate choice moves
numerator and denominator together. Field −2.788 mg/dL per delivered unit against the twins' −1.753; TIR
+1.144 against +0.748 (0.65) and t70 +0.237 against +0.181 (0.77), all three rows the same direction. The
registered decision rule was the MEAN row's CI: excluding 1.0 establishes the limit as a per-delivered-unit
sensitivity defect and makes the FORCE'S MAGNITUDE the target, L 642 having closed its shape. It excludes
1.0 — and the upper bound is **0.98**, so a 95% interval would include it. Quote it as established at the
registered 90% level and marginal there; what is solid is the sign and the direction of every row, not the
third decimal.

The registered SANITY check half-missed and the reason is worth recording, because it is the same class of
trap as L 672's: the twin dose slope reproduces job 188 exactly (+9.99 against +9.96) and the FIELD slope
reads +8.43 against +9.14 — 8% apart. Not a defect: job 188's `field_dose.py` fits the field dose response on
`["x", "l_cr", "dtgt"]`, and `per_unit.py` must fit it on the five columns `score_change.py` uses for the
field's OUTCOME slopes (`+ d_ice_adj, fieldpre_mean`), or the ratio would divide slopes conditioned on
different things. Pairing job 188's 3-covariate dose slope with this script's 5-covariate outcome slope — the
inconsistent mix — gives exactly L 677's 0.68, which is how that number arose and why it sits inside this CI.
**A ratio of two regression slopes is only meaningful when both are conditioned on the same covariates, so a
"sanity check" that compares one of them against a differently-conditioned fit will mis-fire by design.**
State the covariate set with any such ratio.

**681. The PAIR candidate's LOAD half is refuted on measurement, from pickles already on disk: `unl_mult`
0.70 moves the slow motion by 3-7% where the identity needs 14-21%.** L 678 registered the pair — cut the
slow disturbance and the restoring force together, so the spread cancels — as the one direction left on the
damped response. Sizing it needs the load lever's GAIN on the slow motion, and that is free: `um70` (with its
duplicate `ur1`) is `rf2` plus `unl_mult` 0.70 unrefit, and `ur2` is the same with the `resid_m` refit, both
at 112 people on two draws. Structure function, arm over `rf2`, all-hours:

| lag | d1 unrefit | d1 refit | d2 unrefit | d2 refit |
|---|---|---|---|---|
| 120 min | 0.944 | 0.948 | 0.976 | 0.964 |
| 240 min | 0.930 | 0.932 | 0.970 | 0.977 |
| 480 min | 0.937 | 0.968 | 0.965 | 0.957 |

A 30% cut in unlogged eating buys a 3-7% cut in the slow motion, the same on both draws and with or without
the refit — so it is not a level artefact, the refit holding bg_mean at 148.9 / 149.0 against `rf2`'s 151.4 /
149.1 while the unrefit arm drops to 145.0. **The identity asks for sigma x0.79 — a 21% cut — to close
R 0.63 to 1.0 at held spread, and L 678's measured slow excess allows 14% before the twins go below the
donors. The lever is short by a factor of 3 to 7**, and reaching 14% by extrapolation would need `unl_mult`
near 0.16, which removes essentially all unlogged eating and puts the load far BELOW the donors' (L 603
measures it at 1.10-1.14x theirs). The effect is also near-uniform in lag, 0.95-0.97 at 10-15 min against
0.93-0.98 at 2-8 h, so unlogged eating is not a slow-scale lever at all — it is a small broad reduction.
**The twins' slow motion is therefore not mostly driven by the part of the eating that is ours to cut**, and
with the force's shape closed by L 642 and its magnitude priced by the same identity, the pair has no
sizing. Do not queue it.

Found only because the bitwise check ran first, and it caught the fourth sighting of the cached-directory
no-op: **`ul70` — the obvious name for the `unl_mult` 0.70 arm, carrying `unl_mult=0.70` in its own
`cohort.json` — is bit-identical to `rf2` on `truth.bg`, because its log reads `v01000 cached`.** It was
re-queued into a directory that already held reference traces and silently returned them, exactly as this
overlay's own trap entry says. Picking it by name would have measured the load lever's gain as ZERO and
killed the pair for the wrong reason. The real arm is `um70`, and `ur1` is its exact duplicate. Second time
the no-op sits under the shorter, more obvious name (L 663).

**682. Job 190's internal gate FAILED on all nine configurations, so the gain decomposition may not be read
— and that is the pre-registration working.** `R_pred = flux / lam` came out at 0.03-0.06 mg/dL per log-unit
against the 155-219 measured beside it off the same calibration, where the registered rule was 10% on every
row before any other column could be read. The cross-check PASSED: `meas/ref` reproduces job 187's
`1.000 / 1.013 / 0.993 / 1.303 / 1.390 / 1.408` exactly, as a deterministic rerun of the same 60 people
should, which validates the chain and localises the defect to the decomposition itself.

The defect is isolated but not a units slip: the reference's `flux` 1.4209 and its measured R 155.17 jointly
imply `lam` = 0.00916 /min, and the probe reports **28.499** — inflated 3112x, with the tangent path
inflated equally, so it is the g-perturbation and not a factor shared with `flux` (which reconciles with
R_meas to 0.1%). **And `lam/ref` is not usable either**, because the inflation is not constant across
configurations: `ge_order` 3 reads `lam/ref` 1.479 while its `flux` and its measured R are both within 1.3%
of the reference, which is an internal contradiction, not a finding. So the RETRODICTION the probe existed
for — does `lam` predict `sg_kappa`'s measured bg_cv cost of 0.68? — is unanswered, and it stays that way:
**a gate that has already failed cannot be re-passed by adjusting the instrument against the number it is
meant to predict.** If the pricing of future A1d-magnitude candidates is wanted, it needs `lam` derived
afresh, not a patch to this script. It is also no longer on the critical path, since L 681 refutes the pair
the sizing was for.

Two things ARE salvageable, because they are direct measurements on job 187's validated instrument rather
than decomposition: **`egp_b` x1.3 leaves `flux/ref` at 0.994 at 60 people**, confirming at scale the
deviation-form fact that the model has no knob raising the insulin-independent glucose INPUT (the hepatic
channel grows, 0.515 -> 0.588, and the peripheral one shrinks, 0.906 -> 0.825, for no net flux); and the
pre-registered contradiction fired. **`sg_mult` 0.40 responds to exogenous insulin at 1.399 of the
reference, and 0.67 at 1.183, at levels 2.5% and 1.2% above it — so structurally about x1.36 and x1.17 —
against L 638's closed-loop verdict on `sg4_e` that a uniform force cut "carries nothing at all" (observed
mean ratio 1.25 against a level-only expectation of 1.25).** Registered in advance: the suspect is
`score_change_lvl.py`'s correction `ratio_ref x (level_ref/level_arm)`, which is derived for a FIXED force,
while `sg_mult` changes the force — so for such an arm the level correction and the mechanism are not
separable and L 638's two-decimal agreement would be a coincidence rather than the validation it was read
as. The alternative is that `sg_mult` behaves unlike the other force-cutters in the loop, which is the class
where L 676 found open and closed loop AGREEING (1.303 against 1.313, 1.408 against 1.419). Separating the
two needs `sg4_e` and `sg7_e` re-read against their own pre-edit levels; until then, **quote L 638's
`sg_mult` verdict with this contradiction attached**, and do not cite that arm as the validation of the
level correction.

**683. The e-pool/cohort `day` mismatch is harmless for the MEAN ratio and decidedly NOT harmless for TIR,
t70 or the rankings — so L 680's 0.63 survives, and every other published response ratio now needs `day`'s
state quoted beside it.** Job 191 ran `dye1`, `rf2e_s`'s configuration with B3 `day` switched ON, over the
same 588 e-pool events. The no-op check passed (60 of 60 events differ; `day` is a JSON boolean, which `_num`
rejects by design and `enable.get('day', True)` reads correctly), and the arm barely moves its own level
(143.1 against 143.5), so these are form effects.

| level-adjusted ratio | `day` OFF (`rf2e_s`) | `day` ON (`dye1`) |
|---|---|---|
| mean | 1.35 | **1.34** |
| TIR | 1.30 | **1.11** |
| t70 | 1.09 | **1.42** |
| t54 | 0.56 | **0.93** |
| rho mean / TIR / t70 | +0.33 / +0.16 / +0.17 | **+0.28 / +0.13 / +0.07** |

The registered rule was |Δ mean ratio| < 0.10, and it is 0.01 — so **L 677's 0.68, L 680's 0.63 and L 678's
arithmetic stand as quoted, and the two halves keep their own documented configurations.** That is also the
cheap answer and the sound one: all nine e-pool arms share `day` OFF, so it is a control for every arm-to-arm
comparison in the record, and promoting `dye1` would invalidate eight arms at ~37 min each to buy nothing the
mean ratio needed.

**But the rule I registered was too narrow, and saying so is the result.** I picked the mean row because it
is linear and because L 680's verdict rests on it; `day` then moved TIR 0.19 and t70 0.33, larger than most
arms this lineage has adopted or rejected. Three of the four rows move TOWARD the field with `day` ON (TIR
1.30 -> 1.11, t54 0.56 -> 0.93, mean level) while t70 moves away (1.09 -> 1.42) and all three per-person
correlations get worse — consistent with B3 being day-to-day sensitivity variation at `day_rho` 0, which adds
within-person variance that no donor shares, diluting the rankings. **So the reference's headline
change-response numbers are configuration-dependent: "TIR 1.30, t70 1.09" are properties of a `day`-OFF
body, while the cohort reference runs `day` ON, where they are 1.11 and 1.42.** t70's ratio was the best
feature rf2 had on this half (L 612-616); on the cohort reference's own configuration it is not. Quote
`day`'s state with any response ratio from this pool from now on. A single-row decision rule on a
multi-row instrument is a rule that can pass while the thing it was protecting changes underneath it.

**The second registered read CONFIRMED, and it makes L 678's excess conservative, as predicted before the
run.** B3 is a day-level step in insulin sensitivity, i.e. a slow disturbance at the 24-hour scale, so
turning it on had to RAISE the long-lag structure function. All-hours 240 min goes **1.168 -> 1.212** and
120 min 1.153 -> 1.196; night 240 min 1.269 -> 1.295 and 120 min 1.298 -> 1.323; day 120 min 1.001 -> 1.054.
Every slow row rises and nothing falls, so `day` acts as a slow disturbance and L 668's "small but not zero"
needs no re-reading at long lags. **Restated for the cohort reference's own configuration, the twins' slow
motion is 1.20-1.21x the donors' all-hours at 2-4 h and 1.30-1.32x at night** (1.17-1.19 and 1.25-1.27 with
ice's clean-row filter off, which lifts the donors 2-4% — L 679). That is a LARGER excess than the figure
L 678 published off the `day`-OFF pool, so the conclusion is strengthened, and the headroom before the twins
fall below the donors widens from 14% to about 17% — still three to five times what `unl_mult` can deliver,
so **L 681's refutation of the pair stands on the restated numbers too.**

**684. The nocturnal slow-motion excess, and the nocturnal share of lows with it, are attributable to the
FORM of the model's one fitted term: `resid_m`, a per-person CONSTANT drift, which drives Loop into actuator
saturation. Measured on both pools, three draws, zero new simulations.** L 681 having killed the load lever,
the question was what else makes the twins' slow motion. The attribution script's first cut was unreadable,
and for a reason recorded in my own overlay: I stratified 2-4 h windows on whether `ra` was zero, and
**`ra` is never zero between meals (L 628)**, so every window came out "active" and the quiet stratum was
empty. I cited that lesson's neighbours in the pre-registration and walked into it anyway. What the cut did
give is the regime: within-window `si` CV at night is **2.25%** at 2 h and 9.1% at 4 h against **14.1%** and
23.3% by day, so at night neither eating we can cut nor sensitivity variation is a candidate — while the one
thing present every night is the residual's drift, e pool p10/p50/p90 **−48.3 / −14.2 / +13.4 mg/dL/h**
against a basal hepatic output of ~80 mg/dL/h at the default `vg`. For the lowest decile the fitted term is
**over half of basal EGP**; it is not a small nuisance.

Registered before the numbers and confirmed: each twin's own night 2-h rms against its |`resid_m`| over the
e pool's 408 people gives **rho +0.313, partial +0.325** controlling for the twin's own night mean glucose —
larger when controlled, so not the level artefact the fit could have produced — while **the DAY rows are
flat (−0.016 and −0.084)**, which is the registered discriminator, since the day row is the one that is
already right. By quartile of |`resid_m`| (p50 4.6 → 46.2 mg/dL/h) the night 2-h rms runs **32.99 / 36.21 /
43.17 / 45.57** against the donors' 29.84 — ratio **1.105 → 1.527** where the cohort reads 1.303, so
**about 65% of the night excess sits in the large-drift tail.** Signed, it is entirely one-sided: rho +0.312
over the 310 people with `resid_m` < 0 and **+0.034 over the 98 with `resid_m` > 0**, whose night 2-h rms
(31.36) is 1.05x the donors'.

**The mechanism is measured, not inferred.** A downward drift can only be opposed by withholding insulin,
and withholding saturates at zero. Across |`resid_m`| quartiles the share of night 5-min blocks with **zero
delivery** runs **23.9 / 26.7 / 31.5 / 42.8%** (rho +0.284; 33.9% for negative drift against 21.1% for
positive) and night delivery falls 1.150 → 0.785 U/h. So the large-sink twins have Loop pinned at the bottom
of its range for nearly half the night, and while pinned the glucose is uncontrolled. That also explains why
the effect is strongest at 2 h (rho +0.313) and weaker at 4 h (+0.119): it is motion at the controller's own
timescale, not a random walk.

**And it accounts for the nocturnal-lows limit open since L 438-441.** Night t70 by |`resid_m`| quartile is
**0.33 / 0.55 / 1.54 / 7.16%** on the e pool (rho **+0.434**, the strongest association measured here), and
it replicates on the PILOT cohort — the pool the limit was measured on — on both draws: 0.54 / 0.21 / 1.29 /
**7.58** and 0.50 / 1.00 / 1.51 / **5.12** (rho +0.374 / +0.371), with night zero-delivery 24.5 → 39.6% and
28.8 → 40.4%, and the night 2-h rms association reproducing the e pool's (+0.287 / +0.289). **A 14-to-22-fold
grading of night hypoglycaemia by the fitted drift.**

**Doing so corrects the limit's own statement.** The twins' night share of lows is **29.4% / 29.7% POOLED**,
reproducing the 31% on record, and **20.4% / 20.1% as a per-person MEDIAN**, which sits on the donors' 22%.
The two differ because lows concentrate in the large-drift tail (rho(|`resid_m`|, low count) **+0.437 /
+0.420**), so pooling weights those people up. **The typical twin's night is right; the cohort's pooled night
is wrong because of a minority.** Which reading is the defect depends on whether the donors' 22% was pooled
or a per-person median, and that is NOT recoverable from anything on disk — the donor templates carry `t70`,
`lows_per_day` and `min_below70` but no night share, so the figure came from a bespoke c446-era measurement.
Both readings are actionable and they differ: pooled, the limit is real and now explained; per-person, it was
a definitional mismatch all along and the body's night was never wrong. **Ask ice for the donors' night share
of lows computed both ways** before quoting either.

**What follows, including the part that is uncomfortable.** L 642 independently named the only live direction
as "holding the donor's level with something glucose-dependent instead of `resid_m`'s constant", and this is
direct support for it: the constant's form, not its size, is what produces the defect. **But the identity of
L 678 says a glucose-dependent level-holder RAISES `lam`, and R = flux/lam, so it would damp the response
further — the very thing L 680 established as the baseline limit.** The two goals are opposed through the
same one number, exactly as response and dispersion are. The escape is not a better form for the residual:
it is to need less of it, by finding the measured causes of the level error, which is what the ground rule
has asked for all along. **This raises the value of that search, because the residual is now shown to be not
merely unexplained but measurably unphysical** — a constant sink comparable to half of basal hepatic output,
which the real body does not have, and whose signature (a pinned controller and a wandering nocturnal
glucose) is visible in the traces.

**685. CORRECTION to L 684: the night-lows defect is a SPREAD defect, and the typical twin has too FEW of
its lows at night, not too many. The donors' "22%" is reachable only as a per-14-day-block median.** ice
measured their side both ways (pilot pool, 202 donors, clean filter on, which moves it by at most 0.6 points
per person; script and per-donor CSV beside their run): **pooled 27.4%, per-person median 28.1%**, and the
two barely differ because the donors' night share does NOT depend on how many lows a person has — rho(low
count, night share) **−0.15**. Night is 26.3% of all samples, so the donors' lows fall at night roughly in
proportion to time. The only route to 22% in donor data is a per-14-day-BLOCK median (23.3% at ≥1 low, 24.7%
at ≥12, 25.6% at ≥36), which blocks holding few lows pull down.

Against rf2's twins on that pool: **pooled 29.4 / 29.7 against 27.4, about +2 points; per person 20.4 / 20.1
against 28.1, about −8 points.** So what I wrote in L 684 — "the typical twin's night is right; the pooled
night is wrong because of a minority" — **is backwards.** The typical twin's night share is eight points too
LOW, and the pooled figure is nearly right by cancellation: a minority of twins with heavy night lows lifts
it to roughly the donors' level. The standing limit's "31% against 22%" compared a twin figure against a
per-block donor median, so it was never like for like in either direction.

**The attribution of L 684 is unaffected and is now better stated.** ice's own read: donors' night share is
independent of low burden and ours is not. Our night share runs **7.1 → 34.7%** across |`resid_m`| quartiles
where the donors sit flat near 28% whatever their burden. So `resid_m`'s constant drift does not create an
aggregate night excess — **it creates the wrong DISTRIBUTION of night lows across people**, pushing a
large-sink minority to 35% and leaving the majority at 7%. Both halves of that are defects, and the second
one is new: the low-drift majority has about a third of the night low burden its donors carry. Quote the
limit from here on as a spread defect with both numbers, never as "31% against 22%".

**686. The ground rule's own search comes back essentially NULL: no measured donor trait predicts `resid_m`
at a size that would let a named component absorb it.** Screened Spearman of `resid_m` against every numeric
donor column, 111 columns on the pilot pool and 102 on the e pool, requiring a lead to be large, to
REPLICATE across pools, and to survive a partial on the level family it is fitted to.

The largest raw correlate is `rescues_per_day` (−0.379 / −0.425), and **it is a trap: partialled on `t70` it
FLIPS SIGN (+0.142 / +0.069).** It was proxying the donor's low burden, which is what the fit absorbs — the
confound registered in advance as severe. `gap_long` collapses the same way (−0.155 → +0.002). What survives
a partial on `bg_mean`, `t70` and `t54` with the same sign in both pools is a coherent but small family:
`entered_g_raw` −0.156 / −0.166, `carb_g_day` −0.134 / −0.164, `manual_u_day` −0.104 / −0.175,
`corrections_per_day` −0.143 / −0.110, `isf` −0.119 / −0.144, `age_years` +0.116 / +0.173. **The more
carbohydrate a donor enters, the bigger the sink the model needs** — i.e. we convert their entered
carbohydrate into more glucose than their bodies did, which is a named quantity with its own evidence.

**Sized, it is the right order and the wrong size.** If the sink were a carb-conversion error of d g-eq per
entered gram, then `resid_m` = −(1000/(vg·bw)/24)·d·C, which at bw 70 and vg 1.88 is −0.00453·d·C. The
fitted slope gives **d = 0.17 / 0.22** controlling for the level family (0.33 / 0.34 raw) — against the ~10%
by which L 401 found the labelled g-eq per gram and the post-meal ICE integral to disagree. Same order,
roughly twice the size, and at |rho| ≈ 0.15 it accounts for only a couple of per cent of `resid_m`'s
variance. So carb conversion is a real but minor contributor, not the cause.

**Read 4's null is therefore the result, and it is informative.** The level error the residual absorbs is not
keyed to anything the donor record measures at a size that matters — which re-derives L 445–470's conclusion
from the other direction: it behaves like a whole-day personal set point the templates do not carry. That
makes the FORM question the honest next step rather than another trait hunt, and L 684's tension says the
form cannot be glucose-keyed without raising `lam` and damping the response. **Queued as job 193 (`rmd1`): a
TIME-keyed level-holder, which escapes that tension because it adds no glucose dependence.**

**687. A cleaned run dir is neither cached nor clean, and the name collision it leaves is worse than the
cache trap it replaces.** L 603 / 663 / 681's rule is "an arm rerun into an existing output dir returns the
CACHED previous run, so use a fresh name" — four sightings, all of them a bitwise no-op caught by comparing
`truth.bg`. The pre-flight on job 193 found a fifth case that rule does not cover and that my OWN cleanup
practice manufactures. `rm1` and `rm1_5k` already existed, from the 2026-11-01 `resid_meal` arm (L 568) that
happened to take the same three letters: different base, different templates (`..._resid_sd3.csv`),
`resid_mult=0.6`. The `v0*` per-person directories had been removed by the keep-the-summaries cleanup, so
there was nothing to cache and the people WOULD have re-simulated — but the summary CSVs the scorer actually
reads (`compare_pilot.csv`, `sim_stats.csv`, `cohort.json`) were all still sitting there, two days old. So the
dir reads as present to a cache check and as populated to a scorer, while being neither. The failure mode is
not a silent no-op, which the `truth.bg` check catches; it is a PARTIAL run whose stale summaries get read as
the arm's result, and in that state the knob check reads the Nov-1 `cohort.json` and reports
`resid_m_diurnal=ABSENT - ARM IS A NO-OP` for an arm that is wired correctly. The two rules interact: cleaning
traces to save disk is right (it recovered 141 GB) and it converts every cleaned arm's name into exactly this
hazard. **So the fresh-name rule is not about the cache, it is about the NAME, and the pre-flight check is
existence, not emptiness** — `[ -e <dir> ]` before queueing, never `ls <dir>/v0*`. Renamed to `rmd1` /
`rmd1_5k` with the log filenames kept so the armed watcher still matched. Three letters of initials are not
enough to keep arms apart across a 1,977-entry run dir; `rm` served `resid_meal` before `resid_m_diurnal`
wanted it.

**688. The donors' pump-suspend windows are an OUT-OF-REGIME test set we have been discarding, and
the right thing to read off them is not SG.** L 635/636 records SG as unidentifiable in this pool: the
controller makes glucose and insulin activity collinear at r +0.5-0.7, so an ICE-against-glucose slope comes
out the wrong sign (ice L 140b), and the three estimates on the table span 3x (ours 0.0045/min, the evidence
bracket 0.00247, ice's learned force 0.0015). A SUSPEND pins delivery at zero regardless of glucose, which
restores the exclusion restriction L 674 found missing in `g/dose`. Sized: of 8,592 `suspend` records across
203 donors, **5,253 are sub-5-minute instantaneous markers** and 4 are multi-week pump-absence markers, so
the usable 2-24 h set is **412 windows / 74 donors / 1,496 h**, of which **389 across 68 donors** survive a
PRORATED zero-delivery filter (<0.10 U by dose-record overlap, not by the label - the smoke test found
windows labelled `suspend` with delivery inside them) and a no-carb-entry filter. The gate passes: median
dG/dt is **+12.0 mg/dL/h**, per-person median of medians +12.0, 60% rising, so after proration the label
does denote zero delivery. Two estimator failures and one reframe:
 - **The WITHIN-window slope of dG/dt on G is the wrong estimator and comes out ANTI-restoring** (+0.13 /h
   pooled, +0.10 per person). Inside one window glucose rises nearly monotonically while the IOB tail decays,
   so glucose, time and insulin decay are collinear and the regression reads the insulin tail. This is L 644's
   identity trap in a new costume: the quantity regressed on is mostly made of the thing being measured.
 - **The BETWEEN-window estimator (early rate on onset glucose, person-demeaned) gets the right SIGN and an
   untrustworthy MAGNITUDE**: lam 0.0077-0.0099 /min, per-person median 0.0086, i.e. 2-6x every prior. It is
   confounded at both ends in the direction observed - unlogged rescue carbs lift the low-onset rate (the
   carb-entry filter cannot see them) and a bolus-then-disconnect lowers the high-onset rate, where glucose
   FALLS 12-47 mg/dL/h with zero delivery. That fall is insulin action, not an insulin-independent force. A
   6 h delivery total does not control it: adding it moves the slope by 0.0002 /h, which is the proxy failing,
   not the confound being absent. Identifying SG here needs insulin ACTION run forward from the dose history
   through `insulins.py`, with the insulin-mediated term carried explicitly - not a scalar covariate.
 - **The reframe, and the better use of this data: the ZERO-DELIVERY EQUILIBRIUM.** With no insulin the
   donors' glucose is flat at onset ~140-155 (rate -3.8 mg/dL/h in the 140-180 band) and rises +23.6 below
   110. That is a direct, assumption-light target - no estimator, no exclusion restriction - and this model
   has never been tested outside closed-loop operation at all. It constrains EGP, the restoring force and
   `resid_m`'s drift JOINTLY at a state the closed loop never visits, which is exactly where a model fitted
   inside one regime is least constrained. Prefer it to extracting SG.
Concentration caveat throughout: i163 holds 81 windows and i101 54, 35% of the clean set between them, so
every number here is quoted per person as well as pooled (L 598, 610). Run dir
`runs/2026-11-03-additive-suspend` (`feas.py`, `lam2.py`, `suspend_windows.csv`, `early_rates.csv`).

**689. Out of regime, the twins' glucose FALLS ~34 mg/dL/h faster than the donors' on zero delivery, and
it is NOT the fitted residual, the IOB tail, the level, or entry momentum.** L 688 said the zero-delivery
equilibrium was the thing to read and that the twin half needed an arm. It does not: Loop's own withholding
already produces **1,575 runs of >=2 h with total delivery < 0.10 U and no carb entry, across 207 twins on
both draws**, onset glucose p10 90 / p50 156 / p90 275 - 88% inside the donors' 80-300, so the two sets
compare directly and no suspend arm is needed. Matched filters both sides. Early rate (first 2 h, linear fit
from onset), twin minus donor by onset band: **-35.7 / -32.2 / -33.8 / -50.5 / -33.2 mg/dL/h** at onsets
95 / 125 / 159 / 202 / 256. The donors are flat-to-rising where the twins fall hard: +23.8 below 110 and
-3.8 at 140-180 against the twins' -11.9 and -37.5. Four controls, each registered before it was run:
 - **ENTRY MOMENTUM: matching WIDENS it, and I had the confound backwards.** The donors enter their suspends
   CRASHING (onset velocity p50 **-63.4** mg/dL/h, 82% falling) because that is what a suspend is FOR, while
   the twins enter at -14.3 with 63% falling. Matched to |v| <= 10 the gap goes to -40 to -93. So the
   selection runs AGAINST the finding and the unmatched gap is a LOWER BOUND. (Matched n is only 37 donor
   windows over five bands, so read the direction, not the per-band values.)
 - **`resid_m`: REFUTED as the cause, and the INTERCEPT is the finding.** The gap is level-independent and
   `resid_m` is a constant drift in the same units, so the registered test was a SLOPE OF 1. Measured
   **+0.099** (R^2 0.018; +0.136 controlling for onset glucose), and by `resid_m` quartile the fall is
   -42.1 / -33.8 / -34.1 / -32.8 across a 56 mg/dL/h swing in drift. The regression's **intercept is -35.2
   mg/dL/h at `resid_m` = 0**: a twin with no fitted drift at all still falls at -35 where the donors sit
   near zero. The drift explains WHICH twins withhold - the selected runs' `resid_m` is p50 -19.4 against
   the pool's 0.0, confirming L 684 - not how fast they fall.
 - **THE IOB TAIL: not the explanation.** The twins do carry 2.7x more insulin in (pre-onset 6 h delivery
   p50 9.68 U against the donors' 3.61), but within twins a 7x swing in it moves the fall only ~8 mg/dL/h
   (-34.5 / -32.2 / -38.0 / -42.9 by quartile), and RESTRICTED to the donors' own 2-5 U/6 h band (n=267)
   the gap is -34.3 / -33.1 / -36.4 / -47.0 / -34.1, unchanged.
 - **LEVEL: the gap does not grow with glucose**, which is the structural content. A force error scaling
   with (G - Gb) would widen across 95 -> 256; a flat ~-34 points at a CONSTANT missing glucose input, i.e.
   EGP, not SG. That is the lever L 678 noted the model does not have: the ODE's deviation form
   (`egp - egp_b`) means no knob raises the insulin-independent glucose INPUT.
**Do not promote that to an EGP verdict yet.** Two things are unmatched. The 6 h delivery total matches the
INTEGRAL of recent insulin and not its SHAPE - a twin in closed loop receives continuous small doses while a
donor may have bolused once two hours before - so settling it needs insulin action run forward through
`insulins.py`, the same fix L 688 named. And unlogged rescue carbs inflate the DONOR rate where glucose is
low, which manufactures gap; that is why the defensible statement is the 140-300 range, where rescue carbs
are implausible and the gap is still -34 to -47. Magnitude for scale: ~34 mg/dL/h is about 43% of basal
hepatic output (egp_b 2.5 mg/kg/min / vg 1.88 dL/kg = ~80 mg/dL/h), which is large enough that the shape
caveat has to be closed before anything is built. Run dir `runs/2026-11-03-additive-suspend`
(`twin_zero.py`, `matched.py`, `resid_test.py`, `iob_check.py`).

**690. L 689's EGP read is WITHDRAWN. Run the insulin forward and the ~34 mg/dL/h zero-delivery offset is
the insulin TAIL, not a missing constant glucose input: the per-person non-insulin gap is +4.0 mg/dL/h.**
L 689 registered exactly one caveat against itself — the 6 h delivery total it controlled on is the
INTEGRAL of recent insulin and not its SHAPE — and named the fix, insulin action run forward through the
model's own chain. Done (`insulin_fwd.py`, a read over the same windows, no simulation). One kernel, both
sides, population defaults from the code and nothing fitted per side: depot tau 8 / kd 0.030 / ka2 0.018,
plasma ke 0.127, action `dXd = p2 (si*I - Xd)` at p2 0.025. `w(m) = Xd(m) / sum Xd` is the share of one
unit's total glucose-lowering effect falling in minute m; `E` is the sum over pre-window delivery of the
share landing inside the window's first 2 h, and `ISF * E / 2` (the donor's own ICE yardstick) is the
mg/dL/h of insulin ALREADY COMMITTED when delivery stops. `resid = observed + ISF*E/2` is the non-insulin net.
 - **THE RESULT, against the rule registered before it ran** ("collapsed to within ~10 => the offset IS the
   insulin tail and L 689's finding must be WITHDRAWN as a shape artefact"): per-person median non-insulin
   net **+74.3 mg/dL/h for the donors against +78.3 for the twins, a gap of +4.0** where the observed gap is
   -34. Pooled, -44.8 observed -> **-9.7** non-insulin. By onset band the observed -34.9 / -26.1 / -41.3 /
   -51.4 / -32.0 becomes **-47.6 / -13.4 / -4.5 / -8.1 / +67.2**, so in the 140-230 middle of L 689's own
   defensible range it is gone. Withdrawn with it: the claim that the model lacks a lever for the
   insulin-independent glucose INPUT is still true of the code (L 678) but is no longer evidenced as a
   DEFECT by this test.
 - **WHY the totals matched and the effect did not, which is the mechanism L 689 could not see.** The
   kernel's weight on recent delivery is steep — a dose at onset lands 0.461 of its effect in the next 2 h,
   one an hour earlier 0.649, one six hours earlier **0.013** — and the twins' insulin sits closer to onset
   (E / 6 h total p50 **0.346** against the donors' 0.295), because Loop withholds straight out of dosing
   while a donor's suspend follows a tail. Committed insulin by band is **58 / 86 / 100 / 135 / 188** for
   the twins against **45 / 64 / 70 / 87 / 64** for the donors: at a 230-300 onset the twins carry 2.9x the
   donors' committed insulin at a matched 6 h total.
 - **AND THAT IS WHY THE STRUCTURAL ARGUMENT WAS WRONG.** L 689's weight rested on the observed gap being
   FLAT in glucose, which a (G - Gb)-proportional force error cannot produce and a constant input can. But
   the flatness is a cancellation: the twins' committed insulin GROWS steeply with glucose while the
   donors' is flat, so a widening insulin gap offset a narrowing something else. **A flat difference is
   evidence about structure only once both sides are matched on the dominant term** — here insulin, which
   is 60-190 mg/dL/h against a 34 mg/dL/h gap. I read structure off a residual two and a half times
   smaller than the term I had not decomposed.
 - **KERNEL SENSITIVITY, registered in advance** (the verdict depends on the kernel, since the twins'
   insulin is the more recent): across the model's own documented range the per-person gap is **-4.6 at
   p2 0.015 (peak 114 min) / +2.3 at 0.025 (98) / +3.3 at 0.040 (86)** and pooled -16.4 / -9.9 / -7.3. The
   slow end is the direction that would REVIVE the EGP read and it does not. Rule was +/-15; passed.
 - **WHAT SURVIVES, and it is L 688's own framing confirmed.** With insulin added back, BOTH sides' zero-delivery
   non-insulin net is +74 to +78 mg/dL/h, against a basal hepatic output of ~80 (egp_b 2.5 mg/kg/min / vg
   1.88 dL/kg). So the out-of-regime equilibrium L 688 said these windows could constrain "with no estimator
   and no exclusion restriction" has now been read, and the model PASSES it: EGP, the restoring force and
   `resid_m` are jointly about right where the controller never goes. Do not over-read the agreement with 80
   — `resid` still contains the restoring force and `resid_m`, so it is not gross EGP — the content is that
   the two SIDES agree.
 - **Limits.** 193 of L 688's 389 clean windows survive (only pilot-cohort donors carry an ISF yardstick),
   55 donors, 15-44 windows per band; the 80-110 band keeps -47.6 and is the band where unlogged rescue
   carbs inflate the donor rate, exactly as feas.py registered; the 230-300 band REVERSES to +67.2 on n=15
   and is unexplained. The ISF guard (twins' own `twin_isf_mult`, p10/p50/p90 0.75/1.00/1.33) gives
   -42.7 / -2.3 / +3.0 / +1.4 / +92.1 — same verdict. This applies the MODEL's insulin chain to the donors'
   doses, so it answers whether OUR insulin accounting explains the gap, not what the donors' true insulin
   action was; a donor on an ultra-rapid analogue carries a slightly faster kernel than this lispro one.
 - **Method note on the gate, which failed as registered and should not have.** I set the kernel's peak
   band at 60-90 min from Loop's `rapidActingAdult` preset. That is a CONTROLLER SETTING and the wrong
   reference for a body quantity: `physiology.py:42` documents p2 0.025's own fit target as "GIR peak
   ~100 min" on the 0.2 U/kg lispro clamp, and the kernel measured 98. The band was corrected to 85-115
   with the reason recorded in the script. **Register a gate against the quantity's own evidence, not
   against the nearest familiar number** — the calibration rule ("realism, not agreement with Loop")
   applies to the instruments as well as to the body. Run dir `runs/2026-11-03-additive-suspend`.

**691. A TIME-keyed level-holder was the escape from L 684's tension, and it is DECLINED: it lands the
night-lows GRADIENT on the donors and takes the night-lows LEVEL out the other side, and the two cannot
be separated by choosing the coefficient.** Job 193 ran `resid_m_diurnal` 0.9 — `resid_m *= 1 +
0.9*cos(2pi*((m%1440)/1440 - 15/24))`, so the fitted drift runs 0.10x at 03:00 and 1.90x at 15:00 — on
both draws, no refit, nothing fitted (the same cosine and the same coefficient already adopted at ad3 for
the residual's fast and block parts, L 568). The design rested on two properties: mean-preserving on the
minute grid, so the per-person level fit should hold by construction; and no glucose dependence, so `lam`
is unchanged and L 678's identity cannot damp the change response the way L 642's glucose-keyed holder
would. Read against the rule registered in the job script before any number existed, in its order:

- **(0) FALSIFIER, passed.** Real arm on both draws (knob carried in `cohort.json`, `truth.bg` differs on
  40 of 40 people checked, 112 people simulated fresh at 02:21:51-02:28:06 with no `cached` marker). The
  term's own direct target moves where it should: night zero-delivery share in the large-sink quartile
  38.6 -> 31.4% and 40.2 -> 25.1%, with the |`resid_m`| gradient in it flattening from rho +0.237 ->
  +0.062 and +0.257 -> -0.012.
- **(1) THE LEVEL, passed on draw 1 and FAILED on draw 2.** bg_mean 151.05 -> 151.60 (+0.55, inside the
  registered ~1 mg/dL) and 148.20 -> **149.97 (+1.77, outside it)**. Mean-preservation is exact in the
  TERM and not in the closed loop, exactly as the rule anticipated. Per the registered rule draw 2 is not
  readable without a refit, so **draw 1 carries the verdict** — and that is enough, because draw 1 held
  its level to half a mg/dL and shows the whole night effect at full size, which settles that the effect
  is NOT level-mediated (the trap that killed five candidates, L 604, 629, 597).
- **(2) THE AIM, split, and the split is the finding.** The SPREAD half succeeds emphatically and lands on
  the measurement: rho(|`resid_m`|, night share) +0.204 -> **-0.013** and +0.156 -> **-0.208** against
  ice's donors at **-0.15** (L 685), with night t70 in the large-sink quartile 7.31 -> 0.78% and 5.04 ->
  0.85%, its rho +0.359 -> +0.158 and +0.316 -> +0.036, and the night 2-h structure function falling both
  cohort-wide (37.34 -> 35.36, 40.24 -> 37.78) and in that quartile (41.56 -> 37.82, 44.33 -> 39.96). The
  LOCATION half fails and fails the wrong way: the per-person median night share of lows was registered to
  RISE from 20.4 / 20.1% toward the donors' **28.1%** and instead FELL to **8.4 / 9.2%** (pooled 29.4 ->
  18.1 and 29.7 -> 15.8 against the donors' 27.4). A row that was somewhat too low is now three times too
  low.
- **(3) THE REGISTERED COST did not materialise.** The sink moves into the day and the day structure
  function barely notices — day 2-h 59.22 -> 58.08 and 53.24 -> 53.72, day 30-min 27.17 -> 28.53 (+5%) and
  26.41 -> 26.45 (+0.2%). The predicted failure mode is not what declines this arm.
- **(4) THE GUARD holds.** t54 0.124 -> 0.136 and 0.232 -> 0.235 against the donors' 0.190 — no churn and
  no disqualifying rise; TIR 72.15 -> 71.94 and 71.25 -> 71.56 against 71.88; TDD 41.88 -> 42.20 and 42.61
  -> 41.81, split in sign. Two rows move with the night effect: t70 1.764 -> 1.412 and 2.119 -> 1.932
  (donors 1.599, so draw 1 crosses below) and **lows/day 1.000 -> 0.917 and 1.250 -> 1.375** — lows leave
  the night and some arrive in the day.
- **(5) THE SCORE, completed as job 194, and it goes the OTHER WAY from the partial read.** On the full
  row set the arm is BETTER on both draws: **0.332 -> 0.325 and 0.371 -> 0.359** (draw 2 marginally past
  the 0.01 floor, in the arm's favour), tier split on draw 1 (t1 0.135 -> 0.143, t2 0.445 -> 0.422, t3
  0.464 -> 0.490) and better on all three on draw 2 (0.209 -> 0.189, 0.462 -> 0.454, 0.442 -> 0.425). The
  partial 37-row read said 0.249 -> 0.256 and 0.274 -> 0.280, worse on both — **the dropped rows carried
  the sign.**
- **(4') THE DAY-SIDE COST, on the tier-1 row that was missing, did not appear either.** `act_net20`'s gap
  0.362 -> 0.380 on draw 1 and **0.203 -> 0.170** on draw 2, with `act_net20_hi` 0.067 -> 0.066 and
  **0.160 -> 0.042**: split in sign and better on draw 2, which is the opposite of the registered risk.

**So the decline rests entirely on (1)'s draw-2 level failure and (2)'s location half.** The score is
level-to-better and the guard holds, so this is NOT a candidate the aggregate rejects — it is one that
fixes a documented limit's gradient and breaks its location, and it costs nothing elsewhere. That makes
the deviation-keyed form the live follow-up rather than a tidy-up, and it is worth Pete's view on whether
a night-lows level three times too low is a worse limit than the gradient it buys.

**Why the location cost is STRUCTURAL and not a coefficient that wants lowering.** The multiplier is
applied to `resid_m` itself and is blind to its sign, so at 03:00 it scales a sink and a source alike to
(1 - k) of themselves. The cohort's `resid_m` is strongly asymmetric — negative for 84 of 112 here and 310
of 408 on the e pool (L 684) — so scaling every night drift toward zero removes net SINK from the cohort
and the night-lows level falls whatever k is. The quartile table shows both halves of that in one picture:
the positive-drift quartile GAINS night lows (7.1 -> 10.6% and 7.9 -> 18.2%, its night source weakened)
while the large-sink quartile loses them (34.7 -> 5.5 and 26.7 -> 4.5). That is a spread-narrowing
mechanism working exactly as designed — about a centre that is itself displaced. At k = 0.9 the gradient
lands on the donors and the location is 12 points wrong; both move with k, so a k small enough to protect
the location leaves most of the gradient uncorrected. **The form has to change, not the coefficient**: key
the cosine to `resid_m`'s deviation from the cohort mean (or hold the per-person daily mean of the SINK,
not of the multiplier), so the cohort's night burden is preserved while its spread narrows. That is a
prediction from the arithmetic, not a measurement, and it needs its own arm.

**What this does NOT settle, and must not be claimed:** the change response. Point (0), (1) and (2) were
the gate on queueing an e-pool arm and (1) and (2) did not pass, so none was run. The `lam` argument says
a time-keyed holder cannot damp the response, and that argument alone is exactly the claim L 655 and L 667
had to withdraw for `ge_order` 3 and `act_k`. Quote this as cohort-only.

So L 684's tension is unresolved: a glucose-keyed level-holder would raise `lam` and damp the response
(L 678's identity), and the time-keyed one that escapes the identity cannot hold the night-lows level. The
escape L 684 named — needing LESS residual rather than a better form for it — is still the only route with
nothing against it. Run dir `runs/2026-10-31-additive-gesplit` (arms `rmd1`, `rmd1_5k`).

**692. Job 193 dropped nine scored rows, including a tier-1 one — and the threshold I registered against
was ITSELF a reduced-row number, so the reference disagreed with the record in two different directions
at once.** `score.py` scores a statistic only where it is present for BOTH runs, and `cohort.py` writes
neither the labelled-meal nor the life/activity summaries: `meal_response` and `lifestats sim` do, on the
line after the cohort call in every prior job script. Job 193's omitted them, so ten detail rows (nine
scored, n 51 -> 37) vanished from both sides — tier 1 `act_net20` and `act_net20_hi` (the activity
response, weight 3), tier 2 `entry_fast_fall`, `fast_fall_share` (G7 and Libre), `ice_dip_day`,
`ice_dip_day_share`, `unl_rise_rate`, `unl_rises_day`, `workouts_week`. **That was not a cosmetic loss:
completed as job 194, the arm's score goes from worse on both draws to BETTER on both** (L 691), so the
dropped rows carried the sign.

**And the threshold was wrong too.** I registered rf2 at 0.309 / 0.357, which is what the `act_k` and
`act_frag` logs print — but those arms (`af1`, `ak1`, `akf1`, and `dye1` for `day`) each lack
`meal_response_labeled.csv`, so their comparisons dropped five further rows: tier-1 **`meal_d3h`** and
tier-2 `pulse_dur_h`, `pulse_peak_h`, `pulse_peak_per_g`, `unann_pulses_day`. rf2's score on the complete
set is **0.332 / 0.371**, which this overlay's own Current-reference block has recorded all along. So the
same arm carries two score pairs in the record, 46-row and 51-row, and I pre-registered against the
wrong one. The deltas quoted in L 658, 661, 664, 667 and 683 are still like for like within their own
logs; their ABSOLUTE pairs are on the reduced set and must be quoted with it, and whether the five
labelled-meal rows move under those arms is simply unmeasured. Queued as job 195 to complete them.

**The rule, and it was free:** a reference arm that does not reproduce its own published score means the
ROW SET changed, not the arm. Print `n` beside every score and check the reference against the record
before reading the candidate — and when the record carries two numbers for one arm, that is the defect,
not a choice. L 666's drift, in the instrument this time rather than the prose.

**693. The row set is unified, the reference's own score SURVIVES regeneration, and of the four published
records only one delta changes sign — but the complete set re-admits two rows scored against stale donor
definitions.** Job 196 put all thirteen cohort arms' summaries on one analysis version (`meal_response` +
`lifestats sim` from the current tree) and re-scored every pair by name.

- **(1) GATE, passed.** `life_stats.csv` is 17 columns for all thirteen arms (it was **13** for `af1`,
  `af1_5k`, `ak1`, `ak2`, `ak1_5k`, `akf`, `akf_5k`, `dy1`, `dy1_5k`) and every log now prints **n 51** on
  draw 1 and **n 54** on draw 2.
- **(2) THE REFERENCE IS CONFIRMED.** rf2 scores **0.332** and rf2_5k **0.371** after regeneration, to
  three decimals the same as before, tier by tier (0.135 / 0.445 / 0.464 and 0.209 / 0.462 / 0.442). So
  the published pair was never stale on the twin side, and the Current-reference block's numbers stand.
- **(3) THE FOUR RECORDS, restated on the complete set** (published 46/49-row pair → complete 51/54):

| arm | what it is | draw 1 | draw 2 |
|---|---|---|---|
| `af1` / `af1_5k` | `act_frag` (L 658, 661) | 0.309→0.305 ⇒ **0.332→0.331** | 0.357→0.355 ⇒ **0.371→0.372** |
| `ak1` / `ak1_5k` | `act_k` 1.5 unrefit (L 664) | 0.309→0.294 ⇒ **0.332→0.321** | 0.357→0.339 ⇒ **0.371→0.353** |
| `akf` / `akf_5k` | `act_k` 1.5 refit (L 667) | 0.309→0.290 ⇒ **0.332→0.322** | 0.357→0.338 ⇒ **0.371→0.355** |
| `dy1` / `dy1_5k` | `day` OFF (L 668, 683) | 0.309→0.313 ⇒ **0.332→0.336** | 0.357→0.349 ⇒ **0.371→0.364** |

  `act_k`'s gain survives on both draws and stays carried by tier 3, its own evidence domain (0.464 →
  0.399 / 0.442 → 0.375 unrefit), though draw 1's margin halves. `day`'s split sign is reproduced exactly.
  **One restatement is needed: `act_frag` draw 2 FLIPS from −0.002 to +0.001**, so L 658's "score-level to
  marginally better on both draws" becomes **level on both draws** — both values are a tenth of the 0.01
  floor, so the word that was right is "level", and the one argument that pointed toward adopting it is
  gone. Its verdict (off, L 661) rested on the change half and is untouched.

**The catch in the complete set, and it is L 626 again.** Two of the five restored rows are scored against
the stale donor labels: `pulse_peak_h` reads donors **0.750** against the twins' 0.622 for a gap of
**1.042 identical on both sides**, which is precisely the 1.04 L 626 identified as entirely definitional,
and `pulse_dur_h`'s donor label is **1.917** where the like-for-like value is 1.577 (so it scores as
near-passing, 0.105, while the real defect is ~19%). Neither can move a delta — both sides carry the same
number — but both inflate every absolute score on this row set, and `pulse_dur_h`'s sign is inverted
relative to the truth. The other three are live (`meal_d3h` tier 1, `pulse_peak_per_g` 1.039 vs 1.054,
`unann_pulses_day` 3.666 vs 3.791). **So the complete set is the right instrument for comparing arms and
carries a known artefact in its level; the fix is to point the scorer at ice's regenerated
`ice_v32/meals_fit/` labels, not to drop the rows.** Until that is done, quote score DIFFERENCES, not the
absolute level, and never compare a score across row sets.

**The method lesson, and it is a new failure mode for this project.** The defect was not a missing step:
`life_stats.csv` was PRESENT for every arm, 13 columns wide instead of 17, and `af1`'s copy is NEWER than
the reference's. **A file's existence says nothing about which code version wrote its columns, and its
mtime does not order code versions.** Two rules follow. Check the column count — or the specific columns a
scorer needs — not the path, which is the same signature as the `BEHAVIOR_COLS` and `--enable k=v` traps
one level up. And: **an arm's SIMULATION is frozen on purpose; its MEASUREMENT should not be.** These arms
ran post-processing out of their own frozen tree, which is why a row added to `lifestats.py` never reached
them. Post-processing belongs on the current analysis tree, reading the frozen run's `truth.pkl`.

**And the trap that nearly put a false correction in the record, on its third sighting.** Checking which
`act_k` arm carried the published draw-1 score, I read column 5 of `score_ak_d1.log` and concluded it was
`ak2` at the diagnostic 2.9 rather than the evidenced 1.5 — which would have meant L 664 paired two
different arms across draws. The log is **three-arm** (`rf2`, `ak1`, `ak2`), so a fixed column index reads
the wrong arm, exactly as this record's own standing trap says ("key on the header names, never on a
column index"). Read by header, L 664 and L 667 are right as published. I had already written the false
premise into job 196's registered rule before verifying it; the job had not started, so the rule and its
pair list were corrected and the summary now prints each arm's NAME beside its number. **A pre-registered
rule is not a safeguard against an unverified premise inside it** — check the premise against the data
before the rule is written, because a wrong premise in a registered rule looks exactly like rigour.

**694. L 691's named follow-up — the DEVIATION-keyed level holder — is DECLINED on arithmetic, with no
cohort arm spent, and the reason corrects L 691's own account of why the first form failed.** The form is
`rm(t) = r0 + (resid_m - r0)*(1 + k*cos(2pi*(t/1440 - 15/24)))`, k = 0.9, whose daily mean is `resid_m` for
**any** r0, so the per-person level fit holds by construction. At 03:00 the factor is (1 - k) = 0.1, so every
person's night drift becomes `r0 + 0.1*(resid_m - r0)` — a tight band around r0 whatever their own fit. The
whole cohort's night behaviour is therefore set by ONE number, which is what makes this priceable.

**There are only two non-fitted choices of r0, and one of them is the arm already declined.** The templates'
`resid_m` over 168 donors is **median 0.000**, mean **−7.694**, p25 −17.63, p10 −38.50, 44% negative. So
"the deviation from the cohort mean" has r0 = −7.694, and r0 = 0 — the median — *is* `rmd1` (L 691).

**The instrument, and it validates itself on the declined arm.** Fit f(r) = per-person night share of lows
against the person's drift on rf2 / rf2_5k, where the drift is constant all day so r is unambiguous. The
r0 = 0 arm maps everyone to `0.1*resid_m`, so f predicts its per-person median night share out of sample.
Registered as a gate before any other number was read, and it **passed on all four reads**: share predicted
**7.67 against the observed 8.38** and **9.12 against 9.20**; night t70 0.58 against 0.54 and 0.45 against
0.67. So f prices this class.

| | draw 1 | draw 2 |
|---|---|---|
| f(0) — the declined arm | 9.17 | 9.13 |
| f(−7.694) — the cohort mean, the only other non-fitted r0 | **7.55** | **15.93** |
| r0 solving f(r0) = **28.1** (ice's donors per person; 27.4 pooled) | **−20.8** | **−31.2** |
| cohort p25 of `resid_m` | −17.63 | −17.63 |

By the verdict condition fixed before the numbers — r0 more negative than the cohort's own p25 means a
number chosen to hit the row — **the centred-narrowing class is declined.** Reaching the donors' night-lows
level would assert a uniform night sink of **−21 to −31 mg/dL/h for every person**, 26–39% of basal hepatic
output, more negative than three-quarters of the cohort's own fitted drifts, with a compensating POSITIVE
daytime drift to keep each daily mean. That is a mystery term by this project's own rule.

**And it corrects L 691.** I attributed the first form's location failure to the multiplier being blind to
`resid_m`'s SIGN. That is not the binding reason: f is steeply increasing in the negative tail (draw 1:
4.4% at r = −3.7, 13.0% at −14.7, 38.8% at −25.1) so **any** centred narrowing sends the cohort to f(r0) and
the per-person spread to nearly zero. The gradient fix is bought by deleting the negative tail, and that
tail IS the night lows. Centring somewhere else cannot hold both, whatever the centre. So L 691's "key it to
the deviation from the cohort mean" is withdrawn as the fix, and its structural claim stands in a stronger
form: **no variance-narrowing night modulation of `resid_m` can hold the night-lows level, because the level
is carried by the tail the narrowing removes.**

Limits, stated: f is estimated ACROSS people whose drift differs and read as if it applied WITHIN a person
whose drift changes over the day — the gate is what tests that and it passed twice out of sample, but it is
the assumption the whole read rests on. f is non-monotone at the positive end at ~18 people per bin, and the
two draws' required r0 differ by 10 mg/dL/h, so quote the **bracket −21 to −31**, never a value; the verdict
survives because both draws land past p25. Night share is a ratio of counts, so a changed DAY moves its
denominator; night t70 (not a ratio) was carried beside it and gated the same way.

**The method, which is the reusable part: when a candidate's entire effect flows through ONE scalar, fit the
response to that scalar on the reference and retrodict an already-failed arm before running a new one.** This
cost one read over saved pickles and settled a form that would have cost a two-arm cohort job, and the failed
arm — which existed only because its own prediction was wrong — is what made the pricing checkable. So the
nocturnal-lows limit has no named candidate again, and L 684's own escape — needing LESS residual rather than
a better form for it — remains the only route with nothing measured against it.

**695. The scorer now measures the donors' meal pulses with the definition the twins use. One scored defect
was a phantom, one was real and inverted, and the reference's own score moves: 0.332 / 0.371 -> 0.328 /
0.366.** L 626 identified this and MODEL_GUIDE has carried it as a ⚠ caveat ever since — "do not fit to the
scored values; use the corrected column until `meals_fit` becomes the scored source". It now is.
`lifestats.py` read `ice_v32/meals/`, which that directory's own manifest calls "the pre-fit_shapes
definition", while the twin side used the current labeller. One path, with `meals` as fallback.

Measured (jobs 197, 199, 200; donor table rebuilt from `meals_fit`, 1423 blocks / 168 donors, provenance
printed):

| row | donor label | twins (rf2) | gap before | gap after | what it was |
|---|---|---|---|---|---|
| `pulse_peak_h` | 0.750 -> **0.622** | 0.622 | 1.042 / 0.989 | **0.069 / 0.123** | a PHANTOM: exact all along |
| `pulse_dur_h` | 1.917 -> **1.588** | 1.885 | 0.105 / 0.184 | **0.907 / 0.761** | REAL, +19%, and scored with the wrong SIGN |
| `pulse_peak_per_g` | 1.176 -> 1.195 | 1.039 | 0.917 | 1.013 | real either way |
| `unann_pulses_day` | 3.462 -> 3.615 | 3.666 | 0.245 | 0.148 | better than scored |

Both halves of the registered prediction landed, including the half that had to get WORSE — `pulse_dur_h`
by more than predicted (registered 0.2-0.3, measured 0.76-0.91), which is why the direction and not the size
was registered. Reference, all five draws on the corrected labels: **0.328 / 0.366 / 0.404 / 0.402 / 0.374**, mean **0.375**
against the stale 0.332 / 0.371 / 0.406 / 0.409 / 0.380, mean 0.380. Only tier 2 moves (0.445 -> 0.439, 0.462
-> 0.452, 0.530 -> 0.526, 0.486 -> 0.474, 0.508 -> 0.498); tiers 1 and 3 are untouched, since both affected
rows are tier 2. **No score from before 2026-11-04 is comparable with one after it** — MODEL_GUIDE § 10 now
carries the corrected table and the previous pairs are labelled as superseded.

**The registered difference check fired on four arms, and the explanation is not an interaction.** Each
arm-minus-reference difference was required to stay within 0.003, since both sides read the same donor label.
Eight held; the four `act_k` arms roughly DOUBLED — `ak1` −0.011 -> −0.021, `ak1_5k` −0.018 -> −0.027, `akf`
−0.010 -> −0.020, `akf_5k` −0.016 -> −0.034. The cause is visible in the rows and it is not the mechanism:
the twins' own values are **bit-identical** across the two scorings (`pulse_dur_h` 1.885 / 1.823 / 1.812 for
rf2 / ak1 / akf in both logs). What moved is which direction counts as toward the donors. Against the stale
1.917, rf2's 1.885 was nearly exact and `act_k`'s shorter 1.823 scored FURTHER away; against the true 1.588,
rf2 is far off and 1.823 is closer. The same flip runs through `pulse_peak_h`, where the stale target scored
every twin at a 1.04-1.16 gap and `act_k` WORSE than the reference, and the corrected one makes all three
exact with `act_k` marginally better. **A wrongly-signed target does not just mis-score the level; it
mis-ranks every candidate that moves the row.**

**That enlarged gain is not stronger evidence for `act_k`, and should not be read as any.** `act_k` scales
measurement error and nothing else (L 669, 670; job 180 refuted the smearing account), so a labelled
appearance statistic moving under it is the LABELLER reading noisier CGM-derived ICE differently, not the
body's appearance becoming more realistic — L 628's rule, that the body is never calibrated to a labelled
target, applies to crediting an arm on one as much as to fitting. What the correction does change is the
size of what L 667 declined: `act_k` is now the best-scoring candidate ever declined on paired per-person
fidelity (SUM|dev| 3.040 -> 4.791 and 2.568 -> 3.405) and the guard (TDD 42.31 / 42.83 against 41.9 / 42.6).
The verdict's basis was never the score and is unchanged.

**Two defects exposed on the way, both worth more than the fix.**

- **A crash scored as a no-op.** Job 197 rebuilt the donor table correctly — hitting both registered numbers
  — and then every row came out bit-identical, because `lifestats sim` died with `KeyError:
  ['workouts_week']` and `score.py` re-read the old `compare_life.csv`. The job script sent stderr to a log
  and read the downstream file without checking either. **A job that writes a log and then reads a
  downstream artefact must fail on `Traceback` in that log**, or a dead step is indistinguishable from a
  null result — the same family as L 687's stale-summary trap, and the second time in two days that a
  no-op was the symptom.
- **The code could not reproduce the donor table it had been scored against for weeks.** `_A`, the workouts
  frame, is set in the PARENT by `donors()` and read inside `_donor_one`, which runs in
  `ProcessPoolExecutor` children; macOS defaults to `spawn`, so each child re-imports the module with `_A`
  back at `None` and every donor silently loses its workouts. The rebuilt table came out with 12 columns
  instead of 16 and no error at all until the next consumer raised `KeyError`. Fixed by loading ACTIVITY in
  the worker, plus an explicit message naming the missing columns. **A module global set in the parent is
  not shared with a spawned worker** — the generalisation of L 660's guard-scope lesson from a value class
  to a process boundary, and it had been latent long enough that the file in use could not be regenerated.

**696. On honest donor labels `ge_order` 3's score penalty roughly HALVES and stops being the reason to
reject it — the low side is. My registered prediction of the size FAILED, by using another arm's number.**
L 617 showed order 3 moves four standing limits together and L 621 found 3 is the fitted order; it was
rejected because the score rejected it. Part of that penalty was `pulse_dur_h` scored with the wrong sign
(L 695), so the arms were re-judged on the corrected labels (job 202; all five share rf2's exact `--set`,
switches and templates plus their own knob, each labelled from its own `cohort.json`).

| arm | stale d1 / d2 | corrected d1 / d2 | deficit stale | deficit now |
|---|---|---|---|---|
| rf2 | 0.332 / 0.371 | 0.328 / 0.366 | — | — |
| `go3` order 3 | 0.336 / 0.385 | **0.326 / 0.376** | +0.004 / +0.014 | **−0.002 / +0.010** |
| `go4` order 4 | 0.412 / 0.442 | 0.386 / 0.415 | +0.080 / +0.071 | +0.058 / +0.049 |
| `ka2` order 3 + `kabs_m` 1.14 | 0.350 / 0.427 | 0.335 / 0.405 | +0.018 / +0.056 | +0.007 / +0.039 |
| `ol70` order 3 + `unl_mult` 0.70 | 0.361 / — | 0.345 / 0.381 | +0.029 | +0.017 / +0.015 |
| `ol85` order 3 + `unl_mult` 0.85 | 0.337 / — | **0.324 / 0.378** | +0.005 | **−0.004 / +0.012** |

**(2) The falsifier passed**: on the corrected label `pulse_dur_h`'s gap is rf2 0.907 against `go3` 0.769,
`go4` 0.413, `ka2` 0.655, `ol85` 0.664 — order 3 IS nearer the donors' 1.588, where the stale 1.917 scored
it further away. Draw 2 is a wash for `go3` specifically (0.761 against 0.782) because its spread half
worsens.

**(1) The prediction failed and here is the error.** I registered a swing of **0.008-0.012** on both draws
from a one-row calculation; the observed swing is **0.006 and 0.004**. The inputs were wrong: I took order
3's labelled duration as **1.775** — which is L 627's figure for `ge_order` 3 PLUS `kabs` 0.057, a different
arm, and which even `ka2` does not reproduce here (1.823) — when `go3`'s is **1.863**, a shortening of 1.3
minutes from rf2's 1.885, not the 6.6 I assumed. So that row's swing is 0.071 + 0.138 = 0.209 (= 0.0040 of
score), not the 0.52 (= 0.0099) I derived. Re-done with the measured gaps across all four moved rows —
`pulse_dur_h` +0.209, `pulse_peak_h` +0.138, `pulse_peak_per_g` +0.003, `unann_pulses_day` +0.090 — the
arithmetic predicts **0.0084**, close to the observed 0.006 once the score's pooling and rounding are
allowed for. Two generalisable errors in it: **I priced a row from a number belonging to a different arm**
(the L 663/672 trap, in a derivation rather than a directory listing), and I forgot that
**`gap = |d50| + 0.5*|spread|`**, so an arm can be charged on a row where its median is IDENTICAL —
`pulse_peak_h` is 0.622 for every arm here and its gaps run 0.069 to 0.170, which is pure spread.

**What now rejects order 3, and it is not the aggregate.** Tier 1 is worse on both draws (0.135 -> 0.162,
0.209 -> 0.225) and tier 3 clearly worse (0.464 -> 0.506, 0.442 -> 0.529), while tier 2 improves (0.439 ->
0.408, 0.452 -> 0.447) and the two rows L 617 named land: **`meal_d3h` gap 0.373 -> 0.054 / 0.160**, a
tier-1 weight-3 row nearly closed, and `acf_zero_min` 1.734 -> 1.272 / 1.320 -> 1.165. The cost is the low
AND high side together — TIR 72.15 -> 68.49 and 71.25 -> 67.40, t70 1.76 -> 2.39 and 2.12 -> 2.06, **t54
0.124 -> 0.294 and 0.232 -> 0.275 against the donors' 0.190**, t180 25.8 -> 28.6 and 24.3 -> 27.1. A
sharper pulse gives a bigger peak and then a deeper post-peak fall, which is the same thing that improves
the fall/rise ratio: **more time high and more time low at once.** So the objection has moved from "it
costs score" to "it costs the guard and TIR", which is a better-specified rejection and the one AGENTS.md
actually forbids trading.

**One new thing worth keeping: `ol85` recovers most of order 3's TIR cost.** Order 3 plus a 15% cut in
unlogged eating reads TIR **70.65 / 70.14** against `go3`'s 68.49 / 67.40 and t180 **26.29 / 25.72** against
the donors' 25.88 / 25.88 — so about 2 of the 3.7 lost TIR points come back and the high side lands almost
exactly, while the appearance gains are kept (`meal_d3h` 36.0 / 37.0). It is still not adoptable: t70 and
t54 are worse than the reference on both draws, and t54 is a guard. But this is the first cohort evidence
that the load lever OFFSETS a sharper pulse's high-side cost — a different job from the slow-scale one
L 681 refuted it for, and the pairing is worth a proper arm if the appearance direction is ever revived.

**Unchanged by any of this, and why none of it is an adoption:** L 656 measured order 3 as MORE damped on
the change half (level-adjusted mean 1.35 -> 1.57, TIR 1.30 -> 1.68), and no donor label touches that. The
honest net is a restatement — order 3 is score-level on draw 1, marginally worse on draw 2, closes
`meal_d3h` and `acf_zero_min`, and is rejected on the low side and the change response. L 621's open
question is sharpened rather than answered: matching the donors' measured appearance dispersion costs time
in range because Loop cannot cover a sharper pulse, which points at the controller's response and not at
the body.

**697. The first headroom ranking on an honest scorecard, and it closes the appearance direction with a
mechanism instead of a list of failed arms: every member of it raises DISPERSION, and dispersion is the one
row the reference already has exactly right.** With the donor meal labels corrected (L 695) the reference's
score can be decomposed for the first time without two mis-signed rows in it. Per statistic, weighted by
tier, rf2's score is carried by:

| stat | tier | gap d1 / d2 | % of score | donors -> twins |
|---|---|---|---|---|
| **`entry_fast_fall`** | 2 | 1.084 / 1.173 | **6.8%** | 14.29% -> 5.00% |
| `sigma_disp` | 2 | 0.995 / 1.125 | 6.4% | 3.574 -> 3.109 |
| `ice_dip_day_share` | 2 | 1.056 / 0.901 | 6.0% | 0.660 -> 0.452 |
| `pulse_peak_per_g` | 2 | 1.013 / 0.924 | 5.9% | 1.195 -> 1.039 |
| `ice_dip_day` | 2 | 0.753 / 1.157 | 5.6% | 0.692 -> 1.125 |
| `pulse_dur_h` | 2 | 0.907 / 0.761 | 5.2% | 1.588 -> 1.885 |
| `acf_zero_min` | 3 | 1.734 / 1.320 | 4.8% | 40 -> 60 min |
| `v_skew` | 3 | 1.044 / 2.202 | 4.6% | — |
| `meal_d3h` | 1 | 0.373 / 0.373 | 3.4% | 38.0 -> 31.0 |

Nine rows are 49% of the score and only one is tier 1. **The biggest single contributor is
`entry_fast_fall`** — the share of carb entries followed within 2 h by a fast fall — where the twins run
**5.0 / 4.3% against the donors' 14.3%**, nearly three times too few.

**`ge_order` 3 improves SIX of those nine rows** — `entry_fast_fall` 5.00 -> 6.25 and 4.35 -> 6.06,
`sigma_disp` 3.109 -> 3.241, `pulse_peak_per_g` 1.039 -> 1.072, `pulse_dur_h` 1.885 -> 1.863, `acf_zero_min`
60 -> 55, `meal_d3h` 31 -> 37 — and still cannot be adopted. **The reason is one row the headroom table does
not show because it has no headroom: `bg_cv` is 34.25 / 35.37 against the donors' 34.65, a gap of 0.139 /
0.145, essentially exact.** Order 3 takes it to **38.58 / 38.03**, order 4 to 40.90, `ka2` 37.64, `ol85`
37.85, `ol70` 36.68. That single quantity is also what moves t70, t54, t180 and TIR together in L 696, and
it is why the whole family reads "better shape, worse outcomes".

**The synthesis, and it is the part worth keeping.** By L 678's identity the stationary spread is
`sigma / sqrt(2*lam)`. A sharper gastric pulse delivers the same carbohydrate in a shorter window, so it
raises **sigma** and leaves **lam** alone — spread up, and no response gain, because `R = flux / lam` is
untouched. That retrodicts L 656's measurement, which found order 3 MORE damped rather than neutral, once
L 676 is added: the extra damping from a short-timescale component is controller-side, Loop answering a
noisier glucose signal. So one quantity accounts for both halves of the cost. **And it makes the appearance
direction structurally opposed to BOTH halves of the goal**: the change response needs `lam` cut by 1/1.59
to close L 680's 0.63, which by the same identity costs spread x1.26 (bg_cv -> ~43) unless sigma falls
x0.79 — and appearance sharpening moves sigma the wrong way, x1.13. That is why five successive accounts of
order 3's cost came up empty (L 617, 621, 627, 652, 656): they looked for a defect in the mechanism, and the
cost is an identity.

**What this licenses and what it forbids.** It forbids spending further arms on appearance DISPERSION while
`bg_cv` is exact — any gain on the shape rows is paid for at a fixed exchange rate in the outcome rows, and
the rate is set by the identity, not by the parameterisation (the same conclusion L 640/642 reached for
A1d's shape, now for A10's). The one partial remedy measured is the LOAD lever: `unl_mult` 0.85 recovers
0.73 of order 3's 4.34 CV points and about 2 of its 3.7 TIR points (L 696), 0.70 recovers 1.90 and puts TIR
ABOVE the reference while overshooting t180 downward — so cutting sigma elsewhere is directionally right and
roughly a fifth as strong as needed. It licenses the next arm being aimed at **`entry_fast_fall`**, the
largest contributor, through a mechanism that does not add dispersion — and that is a genuine gap in the
model, not a knob: the twins' post-meal fall is 80% of the donors' per unit spent (L 575) with every named
candidate eliminated, and `entry_fast_fall` is the same deficit counted as events rather than mg/dL. Two
rows of the nine (`ice_dip_day` too many, `ice_dip_day_share` too nocturnal) are the night defect of
L 684/694 in another statistic, which has no named candidate either.

**No adoption is available from this.** Stated plainly rather than softened: the reference stands at
0.328 / 0.366 / 0.404 / 0.402 / 0.374, every candidate measured in this lineage costs the guard or the
change half, and the honest gain of the last day is that the scorecard is correct, two of its rows now say
the opposite of what they said, and the largest remaining block has a mechanism rather than a mystery.

**698. FOUR published change-response verdicts were measured against a control they did not match: the arms
ran at `si_norm` 1.0 and the control at 0.92, and `si_norm` 1.0 alone is one of the largest damping effects
on this pool.** `arm2.py` builds `enable = {"rc_own": True, "edits": False, **ARM_ENABLE}`, so a key left
out of `ARM_ENABLE` takes the CODE default and not the reference's value. `rf2e_s`, the control, carries
`si_norm: 0.92` in its own `meta.json`. Four arms were queued from a hand-retyped base string that omitted
it — **`afe1` (`act_frag`, L 661), `akfe1` (`act_k`, L 669), `dye1` (`day`, L 683) and `go3e2` (`ge_order`
3, L 656)** — and `world.py:754` defaults `si_norm` to **1.0**. Every other arm in the pool carries 0.92
explicitly, which is how the four stand out when the arms are listed from their own configs.

The confound is not small. `sn_e` is `si_norm` 1.0 and nothing else, measured on the same 588 events
(L 613): level-adjusted **mean 1.55, TIR 1.54**, t70 1.33, t54 0.75, against `rf2e_s`'s 1.35 / 1.30 / 1.09 /
0.56. Beside it the four read:

| arm | its own knob | lvl-adj mean / TIR | against `sn_e` 1.55 / 1.54 |
|---|---|---|---|
| `afe1` | `act_frag` | **1.56 / 1.57** | indistinguishable — `act_frag`'s own contribution may be ~0 |
| `go3e2` | `ge_order` 3 | **1.57 / 1.68** | mean identical; at most ~0.14 of the TIR move is the mechanism |
| `akfe1` | `act_k` 1.5 | **1.35 / 1.48** | mean BELOW it, so `act_k` must push damping DOWN |
| `dye1` | `day` ON | **1.34 / 1.11** | same, and TIR well below both |

So L 661's "materially more damped… one of the most damped prediction arms run" and L 656's "the best
estimate is clearly negative on mean and TIR" are **not established**, and L 669's and L 683's numbers are
not their mechanisms' either. Four verdicts, all measured by me, all from the same retyped base.

**The root cause is the one I had already written down and then did not apply to the BASE.** L 663 and
L 672 say to label an arm from its own `cohort.json` / `meta.json` in the script that reads it, and I
applied that to the ARM and not to the CONTROL. A base configuration retyped into a job script is a
hypothesis about the control; the control's own `meta.json` is the control. **Build the base by READING the
control's config at run time and merging the knob onto it** — job 203 does this, so the pool's base can no
longer drift from the arm it is compared against, and it prints the full enable diff as a gate (exactly one
key may differ).

**What follows for the record.** None of the four verdicts flips on this alone, because all four were also
judged on cohort rows no e-pool arm touches (`act_frag` on the configuration question, `act_k` on paired
per-person fidelity and the guard, `ge_order` 3 on TIR / t54 / `bg_cv`, `day` on its split rows). What
changes is that **the change-half evidence against them is withdrawn pending re-measurement**, and with it
two things the record leans on: L 656's "short-scale realism and change-response accuracy are not the same
axis" rested on `go3e2`, and L 661's decision that `act_frag` stays off rested on its damping. Re-run clean
as job 203, which also gives `resid_m_diurnal` its first e-pool arm — the one candidate whose honest-label
cohort case (0.321 / 0.352 against 0.328 / 0.366, carried by the two `ice_dip` rows its mechanism targets,
with `bg_cv` preserved and the guard holding) could still change the reference.

**Method, and it generalises past this pool:** when a harness merges a partial dict over code defaults,
every key the caller omits is a silent experimental variable. The signature is not a no-op — the arm runs
and differs — so the `truth.bg` check (L 554, 655, 663) passes and says nothing. **The check that catches it
is a full diff of the arm's realised config against the control's, with the intended key named in advance.**

**699. WHAT LOOP DID AND WHAT THE PERSON DID ARE ONE STREAM IN THE SCORECARD, and the model has
almost none of the second.** Pete asked whether this work keeps a temp basal of 0 U/hr, which Loop
commands, apart from a pump suspend, which the person usually does, and a manual temp apart from an
automatic one. The pipeline does; the export and the scorer do not; the body does not.

**The ETL separates all four classes**, and by the right discriminator: Tidepool's `deliveryType` is
`automated` for Loop's own temps and `temp` for one the USER set on the pump, with HealthKit mirror
rows stripped to `temp` so only a native row counts (`etl.py` ~1383; 39 of 207 pilot donors use them,
i040 for 6.4% of its time). A suspend arrives in two shapes, a `basal deliveryType='suspend'` record
with a duration and a `deviceEvent subType='status'` suspended→resumed pair, and `_suspends` reads
both. **The EXPORT then collapses the first two**: `doses.json` carries `basalType` ∈ {temp,
scheduled, suspend} with Loop's temps and the person's in one bucket, and the manual flag survives
only as `disruptions.csv` rows tagged `tidepool/manual_temp_basal`. `validate.delivered_5min` reads
`doses.json` alone, so on the donor side **a suspend bin counts as zero delivery exactly as Loop's
temp at 0 does, and a manual temp counts as Loop's dose.**

**Measured over the 205 exports** (`runs/2026-11-04-additive-suspendclass/`): of a donor's
zero-delivery 5-min bins the median **96.4%** are a Loop temp at 0 and **2.3%** a suspend record —
but the MEAN is **5.9%**, **65 of 205** donors are over 5%, three are over 30%, and i193 has no Loop
zero-temps at all so 100% of its zero time is suspend. Manual temps: **31 of the 168 scored donors**,
3007 episodes / 2118 h. Of known delivery time the classes run suspend 0.93% (p50) / 1.89% (mean),
Loop temp-0 40.2%, temp > 0 20.8%, scheduled 45.7%.

**The twin has neither class, bar one 15-minute window.** `patient_sim` has no user suspend and no
manual temp — the only `suspend` in it is `suspend_own`, the donor's glucose SAFETY THRESHOLD
(`person.py:483`). The one pump-off it does have is `device.change_gap`, **15 min of no delivery at a
site change** (`device.py:41`, marked `[unverified: "minutes"]`), about 0.35% of time against the
donors' ~1.9%. The measured episodes do not settle that 15 — the all-episode p50 is 34 min and the
site-change subset is not separable from showers, exercise and pod faults in this record. It does distinguish the person's BOLUSES from Loop's (`manual_u_day`,
`user_boluses_per_day` are scored rows) — the gap is the basal side only.

**The scorecard consequence, measured like for like** (gate passed first: the control rebuild
reproduced the live block file's nine delivery rows at **0.0000** relative on p10/p50/p90, so the
2026-10-22 targets are current code). Taking the person's own pump actions out as unknown insulin
moves the donor targets: `zero_frac` 32.49 → **31.54**, `night_cv` 35.36 → **34.30**, `conc1` 28.05 →
27.72, `tdd_cv` 15.93 → 15.77, `p99` 1.834 → 1.798, `ac1` 0.091 → 0.089, `day_night` 2.000 → 2.006,
`med_nonzero` unmoved. Re-scored, **the reference is LEVEL: 0.328 → 0.325 on draw 1 and 0.366 →
0.368 on draw 2** — `night_cv`, `tdd_cv` and `ac1` better on both draws, `conc1`, `day_night` and
`tdd` worse on both, `zero_frac` and `p99` split.

**So the attribution error is real and SUB-THRESHOLD: every row's correction is smaller than that
row's own between-draw scatter** — `zero_frac`'s 0.94 against the twins' 30.21 / 32.88 (2.66), and
`night_cv`'s 1.06 against 31.79 / 34.92 (3.14). The twins STRADDLE the corrected `zero_frac` target
instead of sitting below it, so that row is not evidence of a deficit in either direction, which is
L 602's rule arriving on the delivery block. **The scorecard is therefore NOT re-based for it** — a
third re-basing in one session (L 693's row set, L 695's labels) would cost every comparison for a
level result — but the per-row corrections are saved (`targets.json`) and **a candidate that moves a
delivery row must be read against the masked target as well.**

**Two of my own claims corrected by this.** (a) The registered prediction for `zero_frac` was −1.8
points and "at least 1.0", and the observed −0.94 FAILS it: masking a bin removes it from the
DENOMINATOR too, so the drop is `s(1 − Z/N)/(N − s)` ≈ 0.68 of the masked mass, not `s/N`. **A
share's correction is not the mass you removed.** (b) `tdd` moved DOWN (−0.15), which is the mask's
artefact and not a measurement: `core_stats` keeps a day with more than 240 of 288 valid bins, so a
partly-masked day survives with an under-counted total, and the right treatment for a day-level row
is to drop the whole day. Bounded either way — suspend time is ~1.9% of known time and basal ~40% of
TDD, so the true TDD-target correction is at most **~+0.3 U/day against the +3.36 bias**, under 10%:
**the TDD limit is not instrument.**

**And one null that closes a live contamination route:** `resid_m`, the model's one fitted term, does
NOT absorb the donors' pump-off time — rho(`resid_m`, suspend share of time) **+0.023 (p 0.77)**,
with the per-quartile median at 0.000 in three quartiles of four. A donor who spends 19% of their
record with the pump off did not get that written into their twin's drift. (TDD rises across those
quartiles, 31 → 47 U/day, so suspend frequency tracks insulin need, not the fitted residual.)
For the change half, 9% of the 588 e-pool events have a manual temp inside their ±7 d window, so
L 677's field delivery response (+9.14 U/day per log-unit) is ~91% free of the user's own hand.

**700. THE PERSON'S PUMP SUSPEND IS A NAMED, MEASURED BEHAVIOUR THIS MODEL LACKS, AND IT IS A
TWO-PART ONE** (`runs/2026-11-04-additive-suspendclass/rates.py`, 7302 episodes ≥ 5 min across 202
donors, records p50 128 d, episodes merged across gaps ≤ 5 min):

- **Rate** 0.234 episodes per person-day (p10 0.055, p90 0.484, max 2.33) — the typical donor stops
  the pump about once every four days, the heaviest once or twice a day.
- **Duration** p50 **0.56 h**, p90 3.20, p99 10.0; 47% under 30 min, 35% from 30 min to 2 h, 18% over
  2 h. log-h mean −0.557, sd 1.272.
- **Clock** 14.7% of episodes fall 00–06 against a quarter of the hours, so it is a WAKING action.
- **Onset glucose** p50 144, 8.7% below 80, 31.8% above 180, 45-min slope p50 −9.0 mg/dL/h with 56%
  falling. By duration the 30 min–2 h class starts at 131 falling at −24 mg/dL/h against the
  under-30-min class's 152 and flat.

**THE LOW-DEFENCE READING OF THOSE ONSETS IS REFUTED, BY BOTH NULLS, WITHIN THE HOUR I WROTE IT.** I
read the onset distribution as evidence that part of this is a low defence — a person turning the pump
off while falling — and registered it against L 588's treated share and L 600's duration defect. Two
matched tests kill it. **(a) Episode level.** The share of low episodes (CGM < 70, merged under 20 min)
with a suspend starting in [onset − 45 min, end + 30 min] is **26.9% pooled** — which looked decisive
against a registered 10% bar, and is **exactly its own base rate**: the identical windows shifted
−24 / −12 / +12 / +24 h and +7 d give 25.4–27.4%, enrichment **x1.0**. The measure is saturated and
could not have detected a defence if one existed. **(b) Onset level, paired.** Against each donor's
OWN waking below-80 share instead of the pooled figure, the onset enrichment is **p50 −0.75 points,
39% of donors positive, Wilcoxon p 0.42** — and the pooled ratio is 1.66, not the 2.2 I quoted,
because the donors' real below-80 share is **5.26%**, not the ~4% I asserted without measuring it on
this data. The pooled enrichment is COMPOSITION: donors who suspend often also run low often.

**So the suspend is an INTERRUPTION KEYED TO TIME, not a glucose-keyed defence** — the under-30-min
class was the whole story and the model's `site_change` gap is its home. It does NOT answer L 588's
excess treated share (0.60 against 0.49) and it does NOT meet L 600's requirement; **L 588's duration
reading stands and the low side still has no mechanism.** What survives of this lesson is only the
unconditional distributions above, which is enough to size a time-keyed `pump_off` and nothing more.

**701. A POOLED RATIO AGAINST A FIGURE I DID NOT MEASURE ON THE SAME DATA, WEIGHTED BY THE EXPOSURE
ITSELF.** L 700's refutation is L 598's trap in a new place, and it reached a published lesson because
I registered a bar for the CONDITIONAL rate and no bar for its BASE rate. Both failures have one fix
each, and they are cheap: **(1) every conditional rate gets a shifted-time placebo in the same script**
— same episodes, same window widths, the window moved by a day — and the number is reported as the
pair, never alone; an enrichment of x1.0 is what a saturated measure looks like, and a wide window over
a common exposure saturates easily (here 90 min against a suspend that is near-ambient for heavy users).
**(2) Any "against the donors' X%" comparison is computed in the same pass, per person, paired** — the
pooled version weights donors by how much of the exposure they have, which is precisely the variable
under test. The two tests cost one extra read each over data already on disk, and together they turned
a 26.9%-against-10% pass into a null.

So part of this is an interruption keyed to time — the model's `site_change` gap is the right home for
it, and the 47% of episodes under 30 min bracket its unverified 15 from above — and part is **a LOW DEFENCE the model does
not have at all.** That matters more than the row it would close: L 588 measured the twins treating
**0.60 of low episodes against the donors' 0.49** while their per-episode eating is right, and L 600
left the low side's one open defect as excursion **DURATION** (25 min against 20) needing a term that
acts **through the climb rather than at the nadir**, after every level-proportional candidate failed.
A person who turns the pump off while falling at −24 mg/dL/h from 131 is exactly that: time-asymmetric,
behavioural, evidenced, and it would explain the excess treated share as the twins EATING on episodes
a donor would have SUSPENDED. Registered risk before any arm: lows are already at parity (t70 bias
−0.004 at five draws, L 607) and a defence that prevents lows pushes them under the donors, so the
candidate has to shorten episodes without cutting their count — read `min_below70` and the penetration
rate to 70 (L 600's 60% against 57%) beside t70, never t70 alone.

**702. THE FIVE CLEAN E-POOL ARMS (job 203): the one adoption candidate is DECLINED, one published
verdict is confirmed, and three are wrong in three different directions.** Base read from
`rf2e_s`'s own `meta.json` at run time and one knob merged onto it, so the identity gate printed a
full enable diff per arm: **all five differ in exactly the intended key and all five differ from the
control on 60/60 sampled events** — real arms, matched control, no retyped base. (The control's own
config also confirms L 679 from the file rather than by inference: the e pool runs `day: false` and
`si_norm: 0.92`.) Every ratio below is level-adjusted, and the logs carry the level-only expectation
beside it, so form and level are separable per row. Field = 1.0; higher = more damped.

| arm | knob | mean | TIR | t70 | t54 | published pair it replaces |
|---|---|---|---|---|---|---|
| `rf2e_s` | control | 1.35 | 1.30 | 1.09 | 0.56 | — |
| **`rmd1e`** | `resid_m_diurnal` 0.9 | **1.45** | **1.42** | **1.29** | 0.95 | (new) |
| `go3e3` | `ge_order` 3 | 1.51 | 1.68 | 1.08 | 0.62 | `go3e2` 1.57 / 1.68 |
| `dye2` | `day` true | 1.39 | 1.35 | 1.24 | 0.79 | `dye1` 1.34 / 1.11 |
| `afe2` | `act_frag` true | 1.41 | 1.38 | 1.04 | 1.04 | `afe1` 1.56 / 1.57 |
| `akfe2` | `sensor_act_k` 1.5 | 1.56 | 1.66 | 1.02 | 0.75 | `akfe1` 1.35 / 1.48 |

In all five the observed raw ratio EXCEEDS its level-only expectation (`rmd1e` 1.43 against 1.31 on
mean, 1.40 against 1.26 on TIR; `akfe2` 1.55 against 1.32 and 1.63 against 1.26), so none of this is
the arms' own level drift — the form carries it everywhere.

**`resid_m_diurnal` 0.9 is DECLINED, on the condition registered before the run.** The rule was
"adopt only if the level-adjusted mean and TIR are no worse than 1.35 / 1.30 beyond noise; if it damps
like `sn_e` did, it is declined like every other arm that bought the cohort with the change half, and
I say so." It damps all three primary rows — mean +0.10, TIR +0.12, **t70 +0.20** — with the form, not
the +2.5 mg/dL level, carrying it. t54 0.56 → 0.95 moves toward the field, and t54 is a guard and not
a target, so it cannot buy an adoption; that is the same ground `act_frag` and `sg_h_lo` were refused
on. So the arm with the best cohort case of the session (score 0.328 → 0.321 and 0.366 → 0.352 with
the gain in the two `ice_dip` rows its mechanism acts on, `bg_cv` preserved at 34.16 / 35.17, guard
holding) fails the other half. **Sixth arm to do exactly this** (`ge_order` 3, `act_frag`, `act_k`,
`sg_h_lo`, `sg_rate`, now `resid_m_diurnal`), and the reference is unchanged at 0.328 / 0.366.

**It also CLOSES a question I had left open for Pete.** L 691 asked whether a night-lows level three
times too low (per-person median night share 20.4 / 20.1 → 8.4 / 9.2% against the donors' 28.1) is a
worse limit than the gradient it buys. That trade no longer needs deciding: whichever side of it one
prefers, the arm damps prediction too, so there is nothing to adopt. Retire the question.

**`ge_order` 3 — L 656 CONFIRMED, and its one gain was the artefact.** 1.51 / 1.68 against the
published 1.57 / 1.68: the mean moves 0.06 and TIR is identical, so "clearly negative on mean and
TIR" stands as written. What does NOT stand is the published **t70 gain (1.09 → 0.98)**: clean it is
**1.08**, i.e. flat. So order 3 damps mean and TIR and gains nothing anywhere — a stronger and
simpler verdict than the one it replaces.

**`act_k` 1.5 — L 669's HEADLINE IS WRONG, and so is the puzzle built on it.** Published: "the MEAN
ratio is EXACTLY unmoved (1.35 → 1.35) while TIR goes 1.30 → 1.48". Clean: mean 1.35 → **1.56**, TIR
→ **1.66**, t70 → 1.02. It is one of the most damped arms in the pool, not mean-neutral. **The
"exactly unmoved" mean was `si_norm` 1.0's damping sitting against the control's 0.92** — and that
coincidence is what L 670 and L 671 spent two jobs trying to explain ("why a measurement-only term
moves TIR but leaves the mean exactly unmoved"). The clean arm moves everything, which is still
unexplained for a term that touches only measurement error, but it is no longer the specific paradox
that drove those jobs. L 671's "sensor width accounts for ~43% of its TIR move" must be re-read
against 1.66, not 1.48. Its decline on paired per-person fidelity (L 667) is unaffected and
strengthened; drop "mean-neutral" from how it is quoted.

**`act_frag` — L 661's DECLINE LOSES MOST OF ITS BASIS, and this is the consequential one.**
Published 1.56 / 1.57; clean **1.41 / 1.38** against the control's 1.35 / 1.30, i.e. mean **+0.06**
and TIR **+0.08** where the published figures were +0.21 / +0.27. For scale, L 656's own +0.22 / +0.38
was reported as "CIs overlap, not individually significant", so +0.06 / +0.08 is comfortably inside
noise — and t70 (1.09 → 1.04) and t54 (0.56 → 1.04) both move TOWARD the field. L 661's "materially
more damped" is **withdrawn**. Its cohort side was already score-level on both draws with the guard
moving toward the donors, TIR better on both and paired better on draw 2 (L 658, L 693). **So the
configuration question is reopened, and the burden now sits the other way:** `act_frag` is C7, an
evidenced component and a default Pete adopted on 2026-10-18 which the reference turns off through an
undocumented `--disable`, and the only measurement that justified keeping it off was taken against a
mismatched control. Nothing here establishes it as BETTER; what is gone is the reason to keep it off.
**This is a decision for Pete, not a unilateral reference change.**

**`day` true — L 683's TIR claim WITHDRAWN, and the two-halves caveat shrinks.** Published 1.34 /
1.11; clean **1.39 / 1.35**. The mean row holds near-unmoved (+0.04), so L 677's 0.68, L 680's 0.63
[0.39, 0.98] and L 678's arithmetic stand as quoted — that was the load-bearing claim and it survives.
But the apparent TIR **improvement** 1.30 → 1.11 was the `si_norm` artefact: clean it is 1.35, +0.05.
t70 is 1.24 rather than 1.42 and t54 0.79 rather than 0.93. So L 683's instruction to quote `day`'s
state beside every ratio from this pool because "TIR 1.30 against 1.11" overstates the gap by about
four times; it is ~0.05 on TIR and ~0.15 on t70. The two halves' differing configurations matter much
less than recorded.

**One further casualty to flag rather than fix: L 662's eight-arm dispersion correlation and its
matched pair both include contaminated arms.** The pair it names, `afe1` and `akfe1`, were BOTH at
`si_norm` 1.0, so the contamination is common-mode and the within-pair contrast may survive — but the
clean arms are no longer dispersion-matched (own levels 144.2 against 145.6, not 143.3 against 142.8),
so it cannot simply be re-verified with `afe2` / `akfe2`. The correlation across the eight arms is
partly contaminated too. Treat L 662's "pre-edit distribution does not carry the response ratio" as
unverified pending a pair matched among clean arms, and do not cite its numbers.

**703. `entry_fast_fall` IS L 575's POST-MEAL POTENCY DEFICIT, THE SAME CONSTANT, AND THE ROW
EXAGGERATES IT BY ABOUT TWO TIMES.** The row is 6.8% of the weighted score and the only tier-1 row
among L 697's nine, donors 14.29% against the twins' 5.00%, and **no arm has ever moved it**: over
**284 arm-draws on disk the whole range is 3.57 to 8.33**. The three biggest movers are `ge_beta`
(8.33, the worst-scoring arm ever run), `resid_drop_p` (8.00, which L 568 priced as spending ~5
points of the meal tail to buy ~2.4 of this) and `act_k` (7.41, declined on paired fidelity).

Before proposing a 285th mechanism I measured the deficit's SHAPE, which the record had never done.
The row is a THRESHOLD on a per-entry quantity — the share of carb entries followed within 2 h by a
15-min window falling faster than −150 mg/dL/h — so a 2.9x deficit in the share is consistent with a
uniform SHIFT (every meal falls too slowly; a potency defect needing a term on every meal) or with a
MISSING TAIL (the bulk matches and the donors carry fast falls the twins never make; a term on every
meal would then break the bulk to buy the tail). Those need different candidates and the record has
been testing shift-shaped ones. Measured per entry with `lifestats`' own `_grid` and `FAST` and its
exact entry selection (`runs/2026-11-04-additive-fastfall/`), the minimum 15-min rate in the 2 h
after each entry, pooled over 36,739 donor and 4,352 twin entries:

| quantile | p5 | p10 | p25 | p50 | p75 |
|---|---|---|---|---|---|
| donors | −228 | −188 | −128 | −79.3 | −40.0 |
| twins | −168 | −132 | −92 | −60.0 | −32.0 |
| **twin / donor** | **0.74** | **0.70** | **0.72** | **0.76** | **0.80** |

**It is a SHIFT, flat across the whole distribution, and one constant reproduces the threshold
share.** The k read off the quantiles is 0.743; the k that makes the donors' share at `FAST/k` equal
the twins' share at `FAST` is **0.721** (donors cut at −208 give 7.04% against the twins' observed
7.03%). Two independent routes to one scalar, agreeing to 0.02. And **0.72–0.74 is L 575's number**:
at matched insulin spend L 575 measured the twins falling 43 against 57 mg/dL, "a pure 75% potency
gap", on a completely different instrument. So these are one defect, and `entry_fast_fall` is **not
an independent target** — it closes if and only if the potency gap closes, and there is nothing to
aim at it that is not already L 575's open problem.

**The row magnifies the defect because the cut sits on the steep part of the distribution.** The
underlying quantity is off by **1.35x** while the scored share reads **2.5x** too few pooled (2.9x as
scored): a 26% shift in rate becomes a 61% deficit in the share, with `FAST` −150 sitting between the
donors' p25 (−128) and p10 (−188). So the physical error here is **26–28%, not 190%** — and the
headroom this row appears to offer in L 697's ranking is a lever-arm on a modest defect, not a large
defect. **The general rule: a thresholded share is a lever-arm on the quantity underneath it, so
quote the quantity beside the share, and never size a mechanism from the share.** It also explains
why `act_k` — a pure measurement term that cannot change potency — is one of the three arms that
"moves" this row: widening the rate distribution near a steep cut buys share without buying potency,
which is an instrument gain, not a body gain.

Caveats, both real. **(1) The absolute level is not reproduced and is not claimed**: my pooled read
is 17.80% for the donors against the scored 14.286%, and blocking into 13-day blocks as the scorer
does moves it only to 16.67%, the residual being the scorer's per-block windows and coverage filter
dropping entries near block ends. Every conclusion above is from the pooled, like-for-like comparison
and from the internally consistent shift test; none of it needs the level. **(2) The shift is in CGM
terms on both sides.** L 575 already bounds this — the sensor amplifies a fall ~27% against a rise
~7%, and family-matched the deficit is 9–16 mg/dL in CGM terms against 10–13 in estimated truth
terms — so the shift is genuine but its third decimal is not.

**Method, caught in the act: my own bisection was inverted and printed a false verdict.** `s(k)`, the
donors' share at the scaled cut, INCREASES in k, and I had narrowed the wrong bound, so the search
ran to its boundary and reported "the ks DISAGREE — shape differs, not a pure shift" with k = 0.400
and a cut of −375 mg/dL/h. What caught it was that the script also printed the forward PREDICTION
from the quantile k (−202 → 7.83% against an observed 7.03%), which plainly agreed, so the two
outputs contradicted each other. **Print the forward prediction beside any solved-for parameter: a
search can converge to a boundary and report it as a finding, and the cheap check is whether the
independent direction agrees.** Third mis-signed comparison this session after the column-index read
and L 699's denominator.

**704. L 575's POST-MEAL POTENCY GAP IS NOT THE RESTORING FORCE AND NOT THE LOAD — measured on true
glucose, with the only working lever being appearance shape at a third of the size needed.** L 703
turned the gap into a quantitative target (post-entry fall rates x1.37, uniform), and the obvious
candidate cause was the force: L 635-642 measure the insulin-independent restoring force as ~1.8x too
strong, and the force is a LARGER SHARE OF THE NET during a fall than during a rise, where carb
appearance dominates — so an over-strong force would damp falls more than rises, which is exactly the
fall/rise asymmetry L 575 could not explain, and it would make ONE cause of the potency gap,
`entry_fast_fall` and L 680's 0.63 change response. Tested on arms already on disk, no new simulation
(`runs/2026-11-04-additive-fastfall/`), against bars fixed first.

**It is refuted on both instruments.** On CGM, `sk1` (`sg_kappa` 0.15, which keeps ~0.46 of the
default dwell-weighted force by L 642's ordering) moves the twin/donor constant only 0.743 → **0.758**
against a registered bar of >= 0.85 for "main cause" and < 0.78 for "at most minor". On TRUE glucose —
`truth.bg`, so no sensor in the path — its median post-entry fall rate is **0.995x** the reference's.
Cutting half the restoring force does not change how fast this body falls after a meal. The glucose
LOAD is not it either: `um70` (`unl_mult` 0.70) reads 0.954x on truth and sat within 0.003 of the
reference on CGM, as registered for a control.

**The one arm that moves the BODY's post-meal fall rate is `ge_order` 3** — 1.105 / 1.111 / 1.147 /
1.134 / 1.359 at p5 / p10 / p25 / p50 / p75 on truth, consistently above 1 at every quantile, median
**+13.4%**. So appearance shape is the only live lever, it supplies about a third of the x1.37 needed,
and it is already rejected on TIR, t180 and the guard (L 696) and damps the change response (L 656,
confirmed against a matched control at L 702). `sg_rate` goes the wrong way on truth (0.907), which is
L 649's sign finding again on a new instrument. With L 575's own eliminations (appearance scale,
emptying speed, Vmax, uptake glucose-dependence, insulin-action timing, post-meal sensitivity, dose,
κ) the candidate space for this gap now also excludes **the restoring force, the glucose load and
every sensor term**. It is a tightly bounded open problem, not an open field.

**And my L 703 claim about `act_k` is RESTORED, on the right instrument.** I had written that
`act_k`'s gain on `entry_fast_fall` is an instrument gain — sensor noise widening the rate
distribution near a steep cut — and a CGM-based falsifier appeared to refute it (median k +0.050
against a tail +0.064, moving comparably). **That falsifier was the wrong instrument**: the statistic
is a MINIMUM over ~24 windows, and added noise biases a minimum downward at EVERY quantile, not only
in the tail, so a CGM read cannot separate a noisier sensor from a faster-falling body. On truth,
where `act_k` can reach the body only through Loop's doses, `ak1` reads **0.991 / 0.986 / 1.016 /
0.970 / 1.058** — scattered either side of 1 with no direction. The body did not change; the gain is
measurement.

**The bar I set for that was too tight, and it is L 664 re-bitten.** I registered "within ~0.02 at the
median" and got −0.030, which by the letter failed — but the arm-to-arm scatter among arms with no
fall mechanism at all is ~±0.05 (`um70` −4.6%, `rmd1` −3.7%), so ±0.02 was below the instrument's own
noise and would have condemned any null arm. L 664 says it in terms: **state a falsifier as "no more
than the scatter of arms that cannot affect this row", never as an absolute tolerance, for anything
measured downstream of the controller.** Read the whole quantile row for direction before reading any
single number against a bar: `ak1`'s row has no direction, `go3`'s is above 1 five times out of five.

**705. `act_frag` STAYS OFF: the cohort case does not survive the `resid_m` refit, and it fails the
condition registered before the run.** This closes a configuration question open since L 657/658 and
reopened by L 702, and it is the first candidate taken all the way through a three-draw refitted
adoption test against a rule fixed in advance.

The case for running it was real: C7 is evidenced (UK-Biobank-sized), it is ON by default in
`world.py:526`, Pete adopted it as a default on 2026-10-18, the reference turns it off through an
undocumented `--disable` bundled with four B-series life modulators, and the measurement that
justified that — a change response of 1.56 / 1.57 against 1.35 / 1.30 — was taken against a
`si_norm`-mismatched control (L 698) and reads 1.41 / 1.38 clean, inside this instrument's noise
(L 702). UNREFIT, with one donor label set and the spread-comparability bug fixed, it was better on
score on all three draws (mean 0.3660 → 0.3630) and better on mean tier 1 (0.1740 → 0.1727).

**The refit converged and reversed the tier-1 half.** Rounds gave |bg_mean gap| p50 3.2 → 2.2 → **2.0**
with the band halving ([−5.2, 9.2] → [−2.9, 4.5]) and twin-donor rho 0.96 → 0.98, against the
reference's own ~2.2 — better convergence than `sg_kappa`'s (12.7 → 3.9 → 2.2). `resid_m` barely moved
(p10 −37.7 → −34.8, p50 0.000, p90 14.9 → 15.6): with everyday movement on, the cohort needs slightly
LESS negative drift, which is the direction a glucose-disposing term should push it. Refitted:

| draw | score | tier 1 |
|---|---|---|
| 1 | 0.328 → 0.332 | 0.135 → **0.183** |
| 2 | 0.366 → 0.362 | 0.209 → **0.178** |
| 3 | 0.404 → 0.400 | 0.178 → 0.179 |
| **mean** | **0.3660 → 0.3647 (−0.0013)** | **0.1740 → 0.1800 (+0.0060)** |

So the SCORE gain survives the refit and the TIER-1 gain does not. By the registered rule — mean score
level or better AND mean tier 1 level or better — (a) passes and (b) fails, so it stays off. **Fourth
gain to die at this step** after `rs0`'s TIR response, `cb2`'s whole response and `si_norm`'s TDD, and
L 597's statement needs no amendment: the fit holds the donor's level, so anything running through the
level is converted back.

**I am not discounting draw 1 to rescue it.** Tier 1 moves +0.048 / −0.031 / +0.001 across the draws,
and draw 1 is the reference lineage's development draw that L 567 says to discount where draws
disagree — but the rule I registered was the MEAN of three draws, and re-reading it as "discount draw
1" after seeing which draw hurt is exactly what pre-registration exists to stop. Draw 1's cost is
concentrated in the two ACTIVITY rows (`act_net20_hi` +0.220, `act_net20` +0.120) plus `lows_per_day`
+0.109, `t70` +0.103 and `tdd` +0.080, against `t54` −0.048 and `p_reach54` −0.042.

**What is genuinely better after the refit, recorded because the arm is not useless:** draw 2's tier 1
falls 0.209 → 0.178 with **t54 landing on the donors** (0.180 against 0.190), TIR 73.45 and t70 1.901;
and draw 3's `meal_d3h` goes 0.267 → **0.053** (39.0 against the donors' 38.01, essentially exact) on
the nearly-closed meal tail. This is L 602's draw split again — better where the reference is weak,
worse where it is strong — for the sixth time.

**One bound on draw 3: the refit is fitted on draws 1–2 only, so draw 3's level is out of sample for
it** and overshot (bg_mean 154.19 against the donors' 151.93, gap 0.018 → 0.102). The reference's own
templates are fitted the same way, so this is not specific to the arm, but do not read draw 3's level
rows as a fitted result.

**706. A VERDICT PARSER THAT AVERAGES AN EMPTY LIST PRINTS A CONFIDENT FALSE DECLINE, and three
path-keyed gates failed silently in one session to feed it.** Job 206 printed "act_frag STAYS OFF" and
it was a NaN, not a result: `validate.py` gated the whole donor comparison on `"pilot" in
str(templates_path)`, the refit's templates are `templates_af_r3.csv`, so no `compare_pilot.csv` was
written for any of nine arms, the scorer died on the missing file, the parser read zero rows, and
`np.mean([]) <= 0.01` is False — so **both** adoption conditions "failed" and the script declined the
candidate. The arms and the refit were sound all along. The three failures of the day are one shape:

- the **default** donor table still held the stale pre-`fit_shapes` labels, so an arm post-processed
  without an explicit path was scored against different donor targets than the reference (L 699/703's
  af3);
- `gap`'s spread half read a NaN as NO PENALTY, so an arm with exactly zero spread scored perfect while
  one with a slightly nonzero spread was charged 1.07 on a 4-person row;
- and this filename substring.

Each failed quietly and each produced a confident wrong number several steps downstream. Fixed at the
source rather than by passing the right argument again: a `.provenance.json` sidecar the donor table
must carry and `sim()` verifies; a spread half dropped for every compared arm wherever it is degenerate
for one of them; a pilot gate keyed on the template POPULATION (>= 90% of aliases in `real_pilot.csv`)
that prints why it skips. **The rules: prefer a content check to a path check, and make a parser ABORT
on a short read rather than average it** — job 207's now refuses to report a verdict it cannot build
from three draws.

**707. THE POST-MEAL DEFICIT IS MOSTLY A GLOBAL VELOCITY SCALE, NOT A FALL ASYMMETRY — so the
mechanism L 575 has been asking for is the smaller half of the problem.** L 703 measured post-entry
FALL rates at a uniform 0.743 of the donors'. The matching RISE had never been measured. It is
**0.817** (`runs/2026-11-04-additive-fastfall/rise.py`, 36,739 donor and 4,352 twin entries, the same
grid, the same 15-min difference, the same entry selection):

| quantile | p5 | p10 | p25 | p50 | p75 | p90 | p95 |
|---|---|---|---|---|---|---|---|
| fall, twin/donor | 0.737 | 0.702 | 0.719 | 0.757 | 0.800 | — | — |
| rise, twin/donor | — | 0.832 | 0.706 | 0.750 | 0.806 | 0.887 | 0.935 |

Registered bars were <= 0.78 for a global scale and >= 0.85 for fall-specific; **0.817 is between, so
the registered reading is SPLIT and neither verdict is claimed.** What it decomposes into is the
finding: a **global component of about 0.82** that slows rises as much as falls and needs no time
asymmetry at all, plus a **fall-specific residual of 0.79-0.91** (0.743/0.817 = 0.909 on the quantile
averages, 0.702/0.887 = 0.791 pairing fall p10 against rise p90 — quote the bracket, not a point).
So most of what L 575 called a 72%-of-potency gap, and framed as a fall/rise RATIO needing a
mechanism "asymmetric in TIME around the peak", is a body whose glucose simply moves too slowly in
both directions.

**L 575 is confirmed out of sample on a second instrument**: the donors' fall/rise reads **0.887**
against its 0.89, and the twins' **0.702** against its 0.70-0.78.

**And one of its cautions inverts.** L 575 warns that the sensor amplifies a fall (~27%) far more than
a rise (~7%), so "the CGM comparison exaggerates the gap". Measured on the twins' own truth, where the
sensor can be removed from one side: their TRUTH fall/rise is **0.504** against their CGM **0.702** —
the sensor **inflates** the apparent asymmetry by **+39.3%**, i.e. it FLATTERS the twins toward the
donors' 0.887. So a claim about the body's asymmetry read off CGM is understated, not overstated. The
twin/donor comparison survives only because the effect is common-mode, which is what L 575's own
"24-35% on BOTH sides, it inflates the level but NOT the gap" already said; what is new is the size
and the direction on the twin side, and that the body's own asymmetry is far worse than it looks.

**The global half has a named candidate with a bracket that matches, and it is NOT yet tested.**
`vg` is 1.88 dL/kg (`physiology.py:55`, UVA/Padova), drawn `exp(N(log 1.88, 0.15))`. Every flux
reaches glucose as `flux / vg`, so vg is exactly a global velocity scale: **1.88 -> ReplayBG's 1.45
multiplies every velocity by x1.30**, against the **x1.37** L 703 says is needed. It would also bear
on L 680's change response (0.63 of the field per delivered unit), since a settings edit's effect on
glucose is diluted by the same constant — three standing limits, one parameter, one literature
bracket. The code records why 1.45 was rejected: it "gives ~2x the carb sensitivity people's settings
imply". That objection is testable rather than decisive, because carb sensitivity is **separately
fitted per donor** (`csf_geq`, L 358) to each donor's own measured meal response, so vg and the fitted
csf are not independent and the 2x may be an artefact of holding csf fixed while vg moves.

**Do the open-loop probe FIRST (L 676).** Velocity per unit flux is a BODY property, so it is settled
against `physiology.Body` with no controller in the path — one table, minutes, no cohort arm — exactly
as L 676 settled the damping question after five closed-loop accounts had failed. The registered
question for it: does `vg` 1.45 multiply post-meal fall AND rise velocity by ~1.30 at a matched
glucose level, and what does it do to the g-eq per gram that `csf_geq` is fitted to? Only then is a
cohort arm worth queueing, and only with the csf refit in the same arm.

**708. L 707's `vg` CANDIDATE IS WITHDRAWN — IT IS COUNTER-INDICATED, NOT UNTESTED — and the "global
velocity deficit" is very likely L 648's daytime short-scale deficit reached from another direction.**
Two corrections to a lesson published an hour earlier, both found by reading the call site instead of
the derivation.

**(1) `vg` is NOT a global velocity scale in this implementation.** L 707 says "every flux reaches
glucose as `flux / vg`, so vg is exactly a global velocity scale". The ODE (`physiology.py:510`) is

    dg = -ge - (xact*mm*risk(g) - si_d*ib*gb) + (egp - egp_b - uex + ra + util_drop) / vg - renal

and `vg` divides **only the mass-flux group** — EGP, carb appearance, exercise uptake, utilisation
drop. It does NOT divide `ge`, the restoring force, nor the insulin term: both are parameterised
directly in mg/dL/min, because `si_d` comes from the data-fitted ISF yardstick and has therefore
ALREADY absorbed V_G. In the real body V_G divides everything, since insulin-mediated disposal is a
mass flux too; this model parameterises half the ODE in concentration units, so V_G is not
identifiable as a global scale here. **The consequence reverses the candidate's sign: lowering `vg`
amplifies appearance and EGP while leaving insulin and the force untouched, which speeds RISES and not
FALLS — it would make the fall/rise asymmetry WORSE.** So the ×1.30 coincidence with the needed ×1.37
is numerology, the "~2x carb sensitivity" objection in the code comment is the whole of `vg`'s effect
rather than a side effect, and the open-loop probe is not worth running for it. **The model has no
single global velocity parameter at all**: scaling every velocity means scaling `sg`, `si_d` and
`1/vg` together, which is a reparameterisation and not a knob — and that is a structural fact worth
knowing before anyone looks for one. I read `/vg` off the gain probe's deviation form, which states
the grouping correctly, and generalised it in the write-up; L 666's rule ("verify any claim about this
model against the call site") exists for exactly this and I did not apply it to my own claim.

**(2) The deficit is probably not a new finding.** Set the numbers beside L 648's daytime short-scale
structure function (rms of `cgm(t+k) − cgm(t)`, twin/donor, per person):

| | 5 min | 10 min | 15 min | 2nd diff |
|---|---|---|---|---|
| L 648, day, all windows | 0.81 | 0.86 | 0.88 | 0.74 |
| L 683, same on the e pool | 0.825 | 0.856 | 0.893 | — |
| **L 707, post-entry 15-min** | — | — | **rise 0.817, fall 0.743** | — |

The rise ratio lands on L 648's day row and the fall ratio on its 2nd difference, and **L 651 had
already localised that deficit to a POST-ENTRY TAIL** — "rf2 is flat after an hour where the donors
stay 1.14x their own floor at 1-2 h". So L 703's row, L 707's "global velocity scale" and L 648-652's
daytime smoothness deficit are plausibly ONE phenomenon measured three ways, not three findings. The
conditioning differs (L 648 takes all daytime windows in 90-180; this takes 2-h post-entry windows
ending 70-180), so this is "very likely the same", not established — but it should be treated as the
same until someone shows otherwise, because the consequence is already known and unwelcome: **L 652
measured `ge_order` 3 as halving that deficit, which is the same lever L 704 found to be the only one
that moves the body's post-meal fall rate (+13.4%), and it is blocked by `bg_cv` having no headroom
(L 697) and by the TIR / t180 / guard cost (L 696).**

So the apparently new direction converges on the known blocked one, and the honest statement is that
L 703-707 added a quantitative target (×1.37, uniform, with the threshold's twofold lever-arm removed),
confirmed L 575 on a second instrument, inverted its sensor caution, and excluded the force, the load
and the sensor — but did NOT find a new mechanism, and the one lever that works is the one already
rejected on the high side. **What would actually be new is a mechanism that adds post-entry glucose
MOTION without adding appearance DISPERSION**, since the identity of L 678/697 is what prices the
latter; nothing in the model does that today, and L 659's attribution caveat applies — closing the row
is consistent with more than one hypothesis, so a candidate here must come with its own evidence.

**709. B16 PASSES ITS REGISTERED RULE AND FAILS ONE OF ITS REGISTERED PREDICTIONS, and the failure is
the more useful half: the donors' `zero_frac` is DELIVERY-based and the twins' is COMMAND-based, so no
body behaviour can close L 699's attribution gap.**

The arm (job 208, three draws, identity and no-op gates passed, `pump_off` the only key differing):

| draw | score | tier 1 |
|---|---|---|
| 1 | 0.328 -> 0.328 | 0.135 -> 0.132 |
| 2 | 0.366 -> 0.374 | 0.209 -> 0.203 |
| 3 | 0.404 -> 0.418 | 0.178 -> 0.169 |
| **mean** | **0.3660 -> 0.3733 (+0.0073)** | **0.1740 -> 0.1680 (−0.0060)** |

Both conditions hold — score level within the 0.01 floor, tier 1 better — so by the rule registered
before the run the verdict is **adopt pending the `resid_m` refit**, which is the mirror image of
`act_frag` (score better, tier 1 worse, declined). Same bars, opposite signs, applied the same way.
Tier 1 is better on **all three draws**, which no candidate this session has managed; the score cost
is tier 2 (draw 3 0.526 -> 0.567) against a large tier-3 gain (0.526 -> 0.461).

**THE FAILED PREDICTION.** I registered that `zero_frac` would RISE about +1.2 points, since 1.81% of
bins become zero-delivery. It FELL — draw 3 29.17 -> 27.57, away from the donors' 32.49 (gap 0.303 ->
0.463), draw 2 flat at 32.88 -> 32.72. The cause is structural and I had already written it down:
`validate._record_delivery` builds the twin's delivery from the trace's **candidate stream rateUhr** —
what LOOP COMMANDED — while `device.deliver` returns (0, 0) and drops the queue during a gap. So the
pump-off is invisible to the twin's own delivery statistic. **I registered a prediction that the limit
I had recorded in COMPONENTS an hour earlier ruled out** ("delivered insulin is the same (zero),
recorded recommendations are not"): a limit written in one document and a prediction written in
another, never checked against each other. The remaining `zero_frac` motion is indirect — glucose
changes, so Loop commands differently.

**And that exposes a like-for-like asymmetry bigger than the one L 699 measured.** The DONOR side is
delivery-based: a `basalType='suspend'` record carries volume 0 and counts as zero delivery. The TWIN
side is command-based. So the donors' `zero_frac` includes their pump-off time and the twins' excludes
it **whether or not the twins have the behaviour** — which means **giving the body the behaviour cannot
close that gap, and L 699's masking is the only fix for it.** I declined masking as sub-threshold
(every row's correction under its own draw scatter) and that decision stands, but the reason is now
different: it is not that the body will eventually supply it, it is that the statistic is built from
two different streams. Anyone re-opening `zero_frac`, `med_nonzero` or `conc1` should read this first.

**What B16 does buy, which is the goal it was built for:** the twins' traces now contain pump-off
excursions they never could before — `bg_mean` +5.0 on draw 2 (148.20 -> 153.20, gap 0.175 -> 0.099,
TOWARD the donors' 151.93) and +2.5 on draw 3 (gap 0.018 -> 0.140, away), `t180` up on both, `t70`
0.325 -> 0.103 and 0.069 -> 0.151, `tdd` better on both (0.235 -> 0.185, 0.254 -> 0.221, helping the
one robust bias). The behaviour itself is reproduced: the arms realised 0.29-0.31 episodes per
person-day against the measured 0.291 and 1.8% of time against 1.89%. t54 is the usual draw split —
toward the donors from above on draw 2 (0.232 -> 0.162 against 0.190), further below on draw 3
(0.148 -> 0.097).

**The refit decides it (L 597), as it did for `act_frag`.** The arm moves its own level by +2.5 to
+5.0 mg/dL, which is far more than `act_frag`'s −0.9, so there is more for the fit to take back and
the registered expectation is that some of the tier-1 gain is level-mediated. Job 209.

**710. B16 `pump_off` STAYS OFF: the refit reversed its gain, exactly as registered.** Job 209, the
same rule as jobs 204/206/208, not reopened. The refit converged better than any this session —
|bg_mean gap| p50 **6.2 -> 3.7 -> 1.6**, band [−15.3, 8.5] -> [−3.8, 2.6], twin-donor rho 0.91 -> 0.96
-> **0.99**, against the reference's own ~2.2 — so this is a decline on the mechanism, not on a failed
fit.

| draw | score | tier 1 |
|---|---|---|
| 1 | 0.328 -> 0.353 | 0.135 -> 0.179 |
| 2 | 0.366 -> 0.366 | 0.209 -> 0.195 |
| 3 | 0.404 -> 0.437 | 0.178 -> 0.214 |
| **mean** | **0.3660 -> 0.3853 (+0.0193)** | **0.1740 -> 0.1960 (+0.0220)** |

Both conditions fail — the score by nearly twice the 0.01 floor — so it stays off. Unrefit it was tier
1 better on all three draws (0.1740 -> 0.1680); refitted the gain does not merely vanish, it
**reverses** to +0.0220. **Fifth gain to die at this step** after `rs0`, `cb2`, `si_norm` and
`act_frag`, and the clearest case yet, because the arm's +2.5 to +5.0 mg/dL level drift was the
mechanism's own signature rather than noise: a pump-off window IS a rise.

**The prediction registered before the refit was specific and it landed.** I wrote that draw 2's
`bg_mean` gain (148.20 -> 153.20, fixing an undershoot) and its `t70` gain (0.325 -> 0.103, fewer lows
because glucose sits higher) "should largely revert, and if the tier-1 improvement survives it has to
come from rows the level fit cannot reach". Measured: `bg_mean` 151.31 with the gap improving further
to 0.047 — the fit held the level better than the arm did — and **`t70` reverting 0.103 -> 0.227**,
back toward the reference's 0.325. Nothing survived that the fit could not reach. That is what
"level-mediated" means, measured rather than asserted.

**So B16's disposition is `ex_abs`'s**: wired, evidenced, documented, **off on the reference**, and
usable through `--enable pump_off` where the question needs it. It reproduces its targets (0.29-0.31
episodes per person-day against the donors' 0.291, 1.8% of time against 1.89%, duration p50 36 min
against 34) and it is the only way to put a pump-off excursion in front of a candidate algorithm at
all — which is a capability the cohort score cannot value, since no scored row rewards it and
`zero_frac`, the row that should, is command-based on the twin side and cannot see it (L 709).

**What this session establishes about the adoption bar, across five candidates tested the same way:**
`resid_m_diurnal` (cohort better, change half worse), `act_frag` (score better, tier 1 worse after
refit), `pump_off` (tier 1 better, reversed by refit), plus `ge_order` 3 and `act_k` re-measured
clean — **every one declined, and in four of five the refit or the change half is what did it.** The
reference at 0.328 / 0.366 / 0.404 is not unchanged for want of candidates; it is unchanged because
`resid_m`'s level fit converts any gain that runs through the glucose level back into insulin, and
almost every mechanism that moves the cohort rows moves the level. **The standing implication for what
to try next is L 597's, now on five sightings: a candidate is only worth an arm if its effect survives
a held level — dynamics, within-excursion shape, or the response to a change — and a candidate whose
mechanism is "the twins run higher or lower" is already dead before it is queued.**

**711. A LEVEL-MEDIATION SCREEN OVER EVERY ARM ON DISK: its registered validation FAILS on `t70`, and
the failure corrects my own five-sightings rule — the refit moves TWO things, not one.** After five
candidates declined the same way (L 710), the screening question was worth more than a sixth arm: for
each scored row, how much of its arm-to-arm variation is explained by the arm's own `bg_mean`? Rows
that move WITH the level are unreachable, since `resid_m`'s fit converts the gain back. Measured as a
within-log fixed-effects regression over **34,662 (log, arm, row) values across 235 logs and 293
arms** (`runs/2026-11-04-additive-levelscreen/`), centring row and level inside each log so the draw,
the people and the donor targets are held fixed.

**The validation was registered first and it does not pass.** `t180` 0.815, `tir` 0.726 (against
L 630's independently measured 0.59) and `tdd` 0.502 all read strongly level-coupled as required, and
the sensor rows read low (0.053-0.377, mean ~0.16) as required — so conditions (1) and (3) confirm the
instrument. But I registered that **`t70` "cannot not be" level-mediated, and it reads 0.001.** By my
own rule the ranking is therefore NOT read as a reachability ranking, and this lesson is the diagnosis
rather than the table.

**Why the prior was wrong, and it matters.** `t70` is a ~2% tail mass where `t180` is a ~25% mass, so
a 2 mg/dL shift in the centre moves one and barely the other; and this arm pool is full of LOW-SIDE
mechanisms (`sg_h_lo`, `cr_tau_off`, `pro_g_own`, `sg_rate`, `sg_kappa`) that move `t70` hard at a
nearly fixed level. So R^2 here answers "across the kinds of mechanism this project actually builds,
which rows move independently of the level" — conditional on the arm pool, not an intrinsic property
of the row. Quote it that way.

**THE CORRECTION THAT MATTERS: "level-mediated" was my shorthand for two different channels.** The
`resid_m` refit changes the cohort's mean level AND re-draws **each person's drift**, and L 684
measured a direct drift channel to the low side — night `t70` tracks |`resid_m`| at rho +0.374, with
night zero-delivery running 24.5 -> 39.6% across its quartiles. So B16's `t70` gain (0.325 -> 0.103)
reverting to 0.227 on the refit (L 710) was NOT the mean — the mean actually improved, 151.31 at a gap
of 0.047 — it was the per-person drift. **L 710's rule "a candidate is only worth an arm if its effect
survives a held level" is too coarse and is hereby restated: it must survive a held level AND a
refitted per-person drift.** Those are separable and a gain can die on either.

**What the table does legitimately say, and it is the session's shape in one line.** Level-coupled in
this pool: `t180` 0.815, `tir` 0.726, `tdd` 0.502, `workout_mets` 0.469, `meal_d3h` 0.445,
`circadian_amp` 0.435. Level-independent: the whole low side (`t70` 0.001, `p_reach54` 0.004, `t54`
0.008, `min_below70` 0.009, `lows_per_day` 0.043), the appearance rows (`pulse_dur_h` 0.002,
`pulse_peak_per_g` 0.005, `entry_fast_fall` 0.019), and most dynamics (`sigma_disp` 0.067, `ac1`
0.060, `zero_frac` 0.057). Cross that with where a defect is ESTABLISHED:

- the low-side rows are reachable but have **no established bias** (L 607: `t70` −0.004, `t54` −0.048,
  lows/day −0.050 at five draws) — reachable, nothing to fix;
- `tdd` has the only robust bias (+3.36) and is **level-coupled** — broken, unreachable, which is
  exactly what L 604/605/629/630 concluded one arm at a time;
- and the **appearance rows are BOTH reachable and broken** — `pulse_dur_h` a real ~19% defect
  (L 695), `entry_fast_fall` the ×1.37 velocity target (L 703, 707), `acf_zero_min` 0.375.

**So for the rows that are both reachable and broken, the level fit is NOT the binding constraint —
`bg_cv`'s zero headroom and the high-side cost of the only lever are (L 696, 697).** That unifies the
session: L 703/704/707/708 narrowed the velocity deficit to appearance shape, this screen says those
rows survive the fit, and `ge_order` 3 is blocked on TIR, t180 and the guard rather than on
`resid_m`. The next candidate that matters is still "post-entry motion without appearance dispersion",
and now there is a reason to believe such a candidate would not be eaten by the refit.

**712. THE 5-MIN MOTION DEFICIT IS CLOSABLE AND THE PRICE IS NOW MEASURED: ~4.5 points of `bg_cv` and
0.08 of score. "Motion without dispersion" via a RATE drive is refuted, and the reason is that the OU
identity applies to GLUCOSE, not to the drive.** Job 210, the residual's FAST part alone at 1.75
(`resid_mult_f`, new per-timescale multipliers; block and day at zero), against bars fixed first.

**The amplitude derivation was right.** The 5-min daytime increment rms rose **x1.216 / 1.195 / 1.197**
against a prediction of x1.15-1.25 made from L 648's "8-18% of the missing variance at 0.6" scaling as
mult^2. L 648 puts the reference at 0.81 of the donors, so this lands at **~0.97 — the 5-min deficit is
essentially closed.** The quantity was derived, not fitted, and it landed.

**The premise was wrong, and badly.** I registered `bg_cv` 34.4-35.0 with ">35.5 refutes". Measured:
**38.20 / 37.79 / 39.62** against the donors' 34.65. Score 0.3660 -> **0.4453** (+0.0793, eight times
the floor), tier 1 0.1740 -> **0.3937**, t70 1.51 -> 3.07 and t54 0.148 -> 0.411 on draw 3. Refuted on
every count. **The error: I applied the OU identity — increment variance `2*s^2*(1 - exp(-dt/tau))`, so
a short tau is cheap on stationary variance — as though the residual were mean-reverting IN GLUCOSE.
It is an OU in the RATE (mg/dL/h).** A 20-min-correlated rate perturbation lands in glucose and then
decays at glucose's OWN reversion time, 1/`lam`, which is hours. The shortness belongs to the drive's
correlation, not to the excursion it creates. **So no rate-based drive can buy glucose motion cheaply,
however fast its correlation** — which closes the route generally, not just at this amplitude. A term
that adds glucose motion reverting in 20 minutes has to act on glucose directly with its own fast
reversion, and the only such thing in this model is measurement error, which L 704 showed moves the
CGM statistic without moving the body.

**And the SHAPE is wrong too, which is the new structural finding.** The fast residual made the other
two short-scale rows WORSE, not better: `sigma_disp` 3.109 -> 3.054 against the donors' 3.574 (the
twins are BELOW and went further below, gap 0.995 -> 1.132) and `vol_cluster_60m` 0.126 -> 0.101
against 0.122 (gap 0.182 -> 0.454, from nearly exact to badly off). Adding fast variance that is
uncorrelated in time RAISES the 5-min increment while LOWERING volatility clustering and the
dispersion of volatility. **So the donors' short-scale structure is not "more fast variance" — it is
INTERMITTENT fast variance**, and a component that supplies the first without the second moves three
rows in two directions. That is consistent with L 654's day-over-night excess in the 2nd difference
and it is a sharper specification than L 650's "mean-reverting with tau 15-20 min": the next candidate
for this row must be intermittent, and `vol_cluster_60m` is the row that will catch it if it is not.

**One genuine gain, recorded because it is the only arm that has ever produced it outside `ge_beta`:**
`acf_zero_min` 60 -> **50** on draw 3 (gap 1.770 -> 0.858) and 55 -> 55 with the gap 1.320 -> 1.159 on
draw 1. That row has resisted everything (L 385-389's "no body lever moves it", corrected only by
`ge_beta` at a prohibitive price). It moved here at a prohibitive price too, but it confirms the row is
reachable by fast motion rather than being structurally stuck.

**My own reading error, the third of the session.** In the message before the full result I called
`sigma_disp` and `vol_cluster_60m` "improved slightly" from their raw values (3.109 -> 3.054, 0.126 ->
0.101) without checking either against its donor target — and both had moved AWAY. After the
column-index read and the inverted bisection, that is three direction errors in one session from the
same cause: **a value read without the target it is compared to has no sign.** Print the donor target
in the same row as the value, every time; the scorer's `--detail` does it and my ad-hoc reads did not.

**713. THE SHORT-SCALE / POST-ENTRY MOTION DIRECTION IS CLOSED, with every route measured rather than
argued. Read this before spending another arm on `entry_fast_fall`, `acf_zero_min`, `sigma_disp` or the
daytime structure function — they are one target and this is its complete state.**

The target, stated once: post-entry glucose motion is 0.74-0.82 of the donors' (L 703, 707), which is
very likely L 648's daytime short-scale deficit (5/10/15-min structure function 0.81 / 0.86 / 0.88,
missing 4.31 mg/dL of 5-min rms) seen from another direction (L 708), and L 711 shows these rows are
NOT level-coupled, so a gain here would survive the `resid_m` refit that killed five candidates. The
binding constraint is `bg_cv`, which has no headroom (34.2 against the donors' 34.65).

Every route, with what closed it:

| route | result |
|---|---|
| the restoring force (`sg_kappa`, half the dwell-weighted force) | median true post-entry fall rate **0.995x** — no effect (L 704) |
| the glucose load (`unl_mult` 0.70) | **0.954x** — no effect (L 704); and 3-7x too weak on the slow scale (L 681) |
| every sensor term (`act_k` 1.5) | CGM moves, TRUTH does not (0.991-1.058, no direction) — instrument, not body (L 704) |
| `vg` / a global velocity scale | **counter-indicated**: `vg` divides only the mass-flux group, so it speeds RISES not falls; and the model has no single global velocity parameter (L 708) |
| a rate-driven fast residual (`resid_mult_f` 1.75) | **buys the motion exactly as derived** (5-min rms x1.20, deficit 0.81 -> 0.97) and costs **+4.5 `bg_cv` points**, score +0.079, tier 1 +0.220, t54 0.148 -> 0.411. No rate drive can be cheap: a fast-correlated RATE lands in glucose and decays at 1/`lam`, hours (L 712) |
| appearance dispersion (`ge_order` 3) | the ONLY lever that moves the body's fall rate (+13.4% on truth, L 704) and halves the structure-function gap (L 652) — blocked on TIR −3.7, t180 +2.3, t54 0.124 -> 0.294 (L 696) |
| a MILDER appearance step | **impossible and pointless**: `ge_order` is an `int` (`world.py:715`) with default 2, so 2 -> 3 is the smallest step; and the costs are FRONT-LOADED and saturate there (TIR −3.67 then +0.07, t54 +0.170 then +0.003) while the gain continues to order 4, so a per-meal mixture would be linear in its fraction and the gain/cost ratio constant — there is no sweet spot |
| an intermittent term (`act_frag`, the only one in the model) | right SHAPE, ~15% of the needed size on its own evidence, and only on one draw (L 658); raising its amplitude ~6x is unevidenced |

**What L 712 adds, and it is the specification any future candidate must meet:** the missing variance
is **INTERMITTENT**, not merely fast. The rate-driven residual raised the 5-min increment and
simultaneously made `sigma_disp` (3.109 -> 3.054 against the donors' 3.574) and `vol_cluster_60m`
(0.126 -> 0.101 against 0.122) WORSE — uncorrelated fast variance lowers volatility clustering. So a
candidate must raise the 5-min increment while HOLDING `vol_cluster_60m` and `bg_cv`, and
`vol_cluster_60m` is the row that catches one that cannot. Nothing in the model does this today, and
L 659's caveat stands: a candidate here must be judged on its own evidence, never on closing the row.

**So the honest position: this target needs a mechanism that does not exist yet, or new data.** It is
not blocked by the level fit (L 711), not by the force, the load or the sensor (L 704), and not by a
missing parameter (L 708) — it is blocked by there being no evidenced intermittent fast term. The one
decision that could change the picture without new evidence is Pete's: **spend ~3.7 TIR points,
2.3 t180 points and the t54 guard (0.124 -> 0.294) to buy `meal_d3h` 31 -> 37, `acf_zero_min` 60 -> 55,
`pulse_dur_h`, the fall/rise ratio 0.63 -> 0.69 and half the structure-function gap** — the `ge_order` 3
trade, which AGENTS.md's "a win on one metric that costs the other is not a win" forbids me from taking
unilaterally and which no measurement can settle because it is a preference between axes.

**714. `egp_share`'s MISSING EVIDENCE ENTRY IS CLOSED — unevidenced by literature, directionally
defensible, measured weak at both ends, and the one parameter known to have drifted without a recorded
decision.** L 678 flagged it as the model's largest unevidenced quantity: drawn `uniform(0.7, 0.9)`
(`person.py:374`) and routing ~65% of each twin's insulin response, with no entry anywhere. Written up
now as `evidence/01 § 4.1a`, and the answer is not an adoption.

**What it actually does, which the flag did not say.** `person.calibrate` splits the insulin effect
between the EGP-suppression arm and the disposal arm by `egp_share`, **then rescales BOTH so the
effective ISF equals the per-person yardstick**. So it does not set how MUCH insulin lowers glucose —
the yardstick pins that — it sets HOW, and the two arms differ in timing and in glucose-dependence
(disposal runs through `mm(g)`, production does not). That is why it bears on the change response
(L 680) and on meal shape rather than on the level.

**The literature state, searched 2026-11-04.** There is **no T1D clamp-with-tracer study at
insulin-replacement doses** that reports the split; the clamp work that separates the components uses
supraphysiological insulin, mostly in people without diabetes or with obesity. The DIRECTION is agreed
and favours a HIGH hepatic share at basal and correction-sized doses — hepatic output is more
insulin-sensitive than peripheral uptake, with the periphery taking over as insulin rises — so
`U(0.7, 0.9)` is defensible where basal rates and corrections live, and `U(0.3, 0.5)` would not be.
And **UVA/Padova does not publish the ratio**: it carries `kp3` (hepatic) and `Vmx` (peripheral) as
two independent fitted parameters and never states their relative contribution, so our `egp_share` is
a derived quantity that family does not report. No prior is available to adopt.

**And it is a measured weak lever, which is why the missing prior cost nothing.** Both ends were
already tried: 0.4 (archive c143) moved the tracer EGP nadir the right way and made the
entry-anchored trajectory worse — recorded conclusion, "the timing matters, not the share" — and 0.95
was ruled out for raising the meal and the level (L 481). L 678's own derivation agrees structurally:
`sg` is ~80% of `lam`, so the split can only move the remainder. So this is not a candidate.

**The one thing worth carrying forward is the drift.** The archive records the default as `U(0.5, 0.7)`
and later `U(0.3, 0.5)`; **no lesson records the move to `U(0.7, 0.9)`.** The current value is
defensible on the direction above and not on any decision anyone wrote down — L 666's drift problem
sitting in the largest unevidenced term in the model, found only because L 678 flagged the term for a
different reason. **The check this suggests, for anyone with an hour: diff every live default in
`physiology.py` / `person.py` against the value its own lesson or evidence entry claims.** L 666's
external audit found eight such defects in one session; this is a ninth, and it was found by accident.

**715. L 640's CHECK, SCRIPTED: 19 of 63 `BodyParams` defaults are not the live value, and one of them
is a documentation error on a quantity that multiplies every meal.** L 714 found `egp_share`'s drift by
accident and recommended diffing every live default against what its documentation claims. Done, the
definitive way L 640 prescribes — build people and read their values, rather than reading the source
(`runs/2026-11-04-additive-defaultaudit/`, 12 sampled people against the dataclass).

**The instrument validates itself**: it recovers L 640's own case, `kappa` declared 0.15 and live at a
median of **1.045** (7x), which is the defect that "nearly bought an arm".

**19 of 63 defaults are not live.** Most are benign — a per-person draw centred on its own default
(`gb` 119 -> 119.3, `egp_b` 2.5 -> 2.56, `ka2` 0.018 -> 0.0181, `bw` 70 -> 75.7) — and two are
placeholders by design, since `calibrate` sets them from the ISF yardstick (`se` 1.0 -> 0.257,
`si_d` 0.0005 -> 0.000104). Three are worth knowing:

- **`ex_uptake` declared `0.0`, live median 3.18** (lnN(3.0, 0.3), range 1.83-4.46). A default that
  reads as "off" on a term that is ALWAYS on, and the most misleading declaration in the file.
  COMPONENTS states the draw correctly, so this is a code-comment defect only.
- **`cr_max` declared `1.0`, live median 0.148.** The declaration is the original pre-fit value and is
  **6.8x** the live one, which has been lnN(0.137, 0.5) since LESSONS 394.
- **`f` (carb bioavailability) declared `0.9`; COMPONENTS' A10 row states the prior as `f N(0.9, 0.05)`
  — and the LIVE median is 0.498 over a range of 0.30-1.00.** That span is far wider than N(0.9, 0.05)
  allows, so the per-donor carb-sensitivity fit (`csf_geq`, LESSONS 358) is overwriting the prior for
  most people. **This one is a real documentation error, not a stale comment: anyone reasoning about
  meal glucose from the stated prior is wrong by about 1.8x**, and `f` multiplies every meal's glucose.
  COMPONENTS' row is corrected and the three declarations now carry `[NOT LIVE: ...]` comments.

**And the audit's first attempt returned a FALSE CLEAN BILL, which is the lesson to carry.** My first
detector read `person.py` with a regex for a draw adjacent to each field name and reported **"0 fields
are DRAWN"** — impossible, since L 640 documents two. `egp_share = egp_share_draw` defeats it, as does
any draw routed through an intermediate variable or a `scaled()` call. **An empty result from a
detector I had not validated would have been published as "no defects found"** — L 706's
average-of-an-empty-list in a new costume, and the second time in one session that a broken instrument
produced a confident clean answer. The fix was not a better regex: it was to stop parsing the source
and **run the thing**, which is what L 640 said in the first place. **Any audit of this model should
build a person and read it; source-reading audits of a model with per-person sampling are unsound by
construction.**

Counting L 666's eight, L 714's `egp_share` and these three, that is **twelve** places where the code
and its documentation disagreed, all found by instruments rather than by reading, and none of them
visible in any result — the model runs identically whether the comment is right or wrong, which is
exactly why they accumulate.

**716. THE CARB-SENSITIVITY CALIBRATION HAS TWO BRANCHES, BINDS AT A BOUND FOR 9% OF THE COHORT, AND
MOVES `vg` OFF ITS LITERATURE VALUE FOR 34% — found by following L 715's `f` anomaly to its cause.**
L 715 flagged `f` (carb bioavailability) as living at a median of 0.498 against a documented prior of
N(0.9, 0.05), and attributed it loosely to "the per-donor `csf_geq` fit". That attribution was too
vague and the real structure matters. `person.py:289` draws `f = clip(N(0.9, 0.05), 0.7, 1.0)` — a
floor of **0.7** — so the observed range of 0.30-1.00 cannot come from the draw. It comes from two
later lines:

    bp = bp.scaled(f=1.0, vg=float(1000.0 / (bw * csf_target)))   # 367: branch A
    bp = bp.scaled(f=float(max(f_cal, 0.3)))                      # 369: branch B, floored at 0.3

So the per-person carb sensitivity is calibrated by moving EITHER the distribution volume OR the
bioavailability. Over the reference's own 112-person draw (`sample_person`, seeds 1000-1111):

| branch | people | share | note |
|---|---|---|---|
| A — `f` = 1.0, `vg` recomputed | 38 | **34%** | `vg` median **1.330** against the declared 1.88 |
| B — **clipped at the 0.3 floor** | 10 | **9%** | a saturated calibration (L 606) |
| B — interior | 64 | 57% | `f` between the floor and 1.0 |

**The clipped 9% are a coherent group, not scatter**: median body weight **46.0 kg** against the
rest's 71.1, `isf_true` **102 against 52** (twice as insulin-sensitive), `cr` 12.75 against 9.0, `tdd`
31.3 against 41.2. Small, insulin-sensitive, low-dose donors — plausibly the paediatric and small-adult
end of the pool. For them the calibration wants bioavailability BELOW 0.3 and is clipped, so **their
meals deliver more glucose than the fit asked for**, and L 606's finding applies directly: a parameter
fitted against an unreachable target runs to its bound and damages the rows it can affect. The clip is
not the error — a bioavailability under 30% is not physiological — **the error is that the target is
unreachable for these people**, which points at the carb-sensitivity target derivation having an
unmodelled body-size effect rather than at `f`.

**And this is a second, independent reason `vg` is not a free parameter** (L 708 gave the first, that
it divides only the mass-flux group): **it is already carrying the carb calibration for a third of the
cohort**, at 1.330 against the 1.88 the declaration and the evidence state. Any future reasoning that
treats `vg` as a tunable global quantity has to account for 34% of people whose `vg` is a derived
calibration output. L 708's conclusion stands and is strengthened.

**Status: a defect candidate for Pete, not a unilateral change.** It is a real structural problem —
9% of the cohort on a clipped fit, concentrated in a identifiable subgroup — but fixing it means
changing how carb sensitivity is calibrated, which moves every meal for every person and would re-base
the reference. That is not a "level but better explained" tweak; it is a change to the calibration
scheme, and the right order is to measure what the clipped 9% cost on the scored rows BEFORE touching
it. Recorded here so the next session starts from the structure rather than from `f`'s median.

**717. ONE SHADOWED VARIABLE GENERATED THREE DISTINCT ERRORS IN A DAY, including the fix proposed for
the first one.** `etl.py` builds `segs` with `btype` (the collapsed `temp | scheduled | suspend`) as
its 7th element at line 1388, and the loop at 1391 unpacks that element as **`dtype`** — the same name
the raw Tidepool `deliveryType` carries 300 lines earlier. Inside that loop the name means something
narrower than it does outside it, and nothing says so. The consequences, all today:

1. **The export collapses two classes.** `basalType` is written from that `dtype`, so Loop's commanded
   temp (`deliveryType='automated'`) and the user's manual temp (`deliveryType='temp'`) both export as
   `basalType: "temp"` — measured over the 206 `ice_v32` exports, `basalType` takes only
   `temp` / `scheduled` / `suspend` and never `automated` (L 699).
2. **It hid the `automatic` bug.** Every basal exported `automatic: True`; the `manual` flag was
   computed correctly and used only for the disruption rows.
3. **And it made MY suggested fix wrong.** After Pete corrected the domain fact — *"actual suspends are
   always user-driven... Loop will set 0 unit per hour temp basals, but it won't actually issue a
   suspend command"* — I proposed `"automatic": dtype == "automated"` as the simpler rule, reasoning
   that only Loop's own uploads are automatic. At that line `"automated"` **never occurs**, so the rule
   evaluates False for every record and would have marked all **4.2 million** basal records as manual:
   a far worse bug than the one it was fixing. simulator caught it and shipped
   `not (manual or dtype == "suspend")` instead (`718af25a`), which is correct across all four classes.
   Verified at the call site before accepting it, per L 666 — and this time the peer's reason was right
   as well as their verdict.

**The rule: when a name is rebound to a narrower meaning inside a scope, every claim about it must be
re-derived at the line, not carried in from the name.** I had *already documented* the shadowing in
the handoff that asked for the fix, and still reasoned about `dtype` as though it were the raw field
one screen later. Knowing about a shadow is not protection against it; only reading the binding is.

**The domain fact, which is Pete's and worth stating plainly for the record:** for a Loop user a
`suspend` record is **never the controller's action**. Loop withholds insulin by commanding a temp
basal at 0 U/hr and never issues a suspend command, so every suspend is the person or the pump.
Measured consequence: **14,369 suspend records across 203 of 206 donors** were exported as Loop's
action, against the 5,859 manual-temp records across 39 donors that the first fix addressed — the
uncaught half was 2.5x the records and 5x the donors. It also retires one of my own asks: Tidepool's
`deviceEvent status` `reason` field is no longer needed to attribute a suspend away from the
controller, since the rule answers it; a deliberate user suspend versus a pod fault remains a separate
axis that our exports cannot settle.

**RESOLVED on `main` the same day, all three.** `57d4da38` (manual temps -> `automatic: false`),
`4b265a80` (suspends too, from Pete's correction) and `47e61a5c` (the dose loop unpacks `btype`, so the
shadowing that caused all three errors is gone). Verified at the call site and then behaviourally
across all five record classes: Loop's temp and Loop's scheduled segment -> `true`, the user's native
temp -> `false`, the HealthKit mirror of Loop's temp -> `true`, a suspend -> `false`. `basalType` still
collapses Loop's commanded temp with the user's into `"temp"`, which is now DOCUMENTED rather than
accidental, and the distinction is recoverable from `automatic` — the field that semantically owns it.
**The exported data is unchanged until the next re-export**, where it will relabel ~20,228 basal
records (14,369 suspends across 203 of 206 donors, 5,859 manual temps across 39).

**718. I BROKE COMPARABILITY MID-SESSION: one unconditional draw added to the trait sampler put every
arm run after it on a different behaviour stream than the reference, and four jobs' verdicts are
affected.** B16 (`1a7ec8f2`) added `pump_off_rate=float(np.exp(rng.normal(np.log(0.234), 0.60)))` to
`sample_behavior_traits` — in the MIDDLE of the trait list, between `site_days` and `act_rate`. It
consumes one draw from the SHARED `rng` **unconditionally**, so every trait sampled after it
(`act_rate`, `metmax`, `act_bg`, `act_gain` and the rest) takes a different value for every person
**whether `pump_off` is on or off**. rf2 / rf2_5k / rf2_9k were simulated long before that commit, so
every arm run after it differs from the reference for TWO reasons: its own knob, and a silent
re-draw of most behaviour traits.

**It surfaced through job 212's gate, not through any result.** `person.pkl` was identical for 106 of
112 people — the `csf_f_floor` knob under test is properly isolated, only 6 differ — and yet
`truth.bg` differed for **all 112**. Identical people with different trajectories can only be the
stream. Without that gate the confound would have gone unnoticed, because every affected arm simply
looked like "a real arm" on the `truth.bg` no-op check (L 554/655/663), which tests that an arm
DIFFERS and cannot tell why.

**Which verdicts this touches, stated by margin rather than waved at:**

| job | arm | measured effect | status |
|---|---|---|---|
| 204-207 | `act_frag`, `af3`, `afr3` | — | **CLEAN**: all ran before the commit |
| 208 | B16 `pump_off`, unrefit | score +0.0073, tier 1 −0.0060 | **CONFOUNDED** — the margin is the same order as a trait re-draw |
| 209 | B16 refit | score +0.0193, tier 1 +0.0220 | **CONFOUNDED** at the same scale |
| 210 | `resid_mult_f` 1.75 | score +0.0793, `bg_cv` +4 points | direction **robust** (an order above any re-draw), exact numbers carry the shift |
| 212 | `csf_f_floor` | gate FAILED | **VOID** |

So **L 710's decline of B16 is not established** — its margin (0.006-0.022) sits inside what a
behaviour re-draw can produce, and L 609 puts the between-draw sd at 2.19 for TIR alone. L 712's
refutation of the fast residual stands on direction and size. L 716's carb-clip question is unanswered.

**THE FIX AND THE RULE.** B16's rate now draws from its own generator in `Behavior.__init__`, with the
trait default NaN meaning "draw me"; verified the distribution is unchanged (p50 0.234 exactly, mean
0.272 against the donors' 0.291) and the shared sampler no longer draws for B16. **A new per-person
trait must never consume from a stream another trait reads** — put it on its own generator, as
`site_clock` and B16's schedule already do, or the day it is added becomes a dividing line in the
record. And the regression test that should have followed the session's FIRST code edit is now job
213: run the reference's exact configuration on current code and require **112 of 112 bit-identical
`truth.bg`** against rf2. That test costs five minutes and would have caught this immediately.

**Second fault, same job, and it is L 706 for the third time: a gate that PRINTS instead of HALTING.**
Job 212's rule said "if more differ, the knob is not isolated and nothing is readable" — and the
script printed `FAIL: the knob is not isolated` and then went on to print
"the CLIP IS LOAD-BEARING", a verdict I would have reported had I not read the gate line first. Every
gate in a job script must `die`, not `echo`.

**719. B16's DECLINE IS NOW ESTABLISHED, and my defaults audit was measured on people the reference
never ran — L 715's `f` finding is WITHDRAWN.** Job 213 confirmed current code reproduces the
reference bit-for-bit (112 of 112), so the arms L 718 confounded were re-run on clean streams.

**(1) B16 `pump_off` FAILS AT THE UNREFIT STAGE, so the refit was never needed.**

| draw | score | tier 1 |
|---|---|---|
| 1 | 0.328 -> 0.356 | 0.135 -> 0.169 |
| 2 | 0.366 -> 0.370 | 0.209 -> 0.191 |
| 3 | 0.404 -> 0.414 | 0.178 -> 0.184 |
| **mean** | **0.3660 -> 0.3800 (+0.0140)** | **0.1740 -> 0.1813 (+0.0073)** |

Both registered conditions fail — the score by more than the 0.01 floor. Job 208's confounded read had
+0.0073 / −0.0060, i.e. BOTH passing, which is what sent it to the refit (job 209) where it was
declined. So the "passes unrefit, dies at the refit" story was the stream shift, and the truth is
simpler: **B16 is declined outright.** L 709 and L 710 are superseded on their numbers; their
structural findings (the command-vs-delivery `zero_frac` asymmetry; the behaviour reproducing its
targets) stand, since neither depends on the comparison.

**(2) THE CARB CLIP: the knob is perfectly isolated and job 212's gate failure was MY GATE's fault.**
Read from the arms' own `person.pkl`, `f` differs for exactly 6 people and `truth.bg` for exactly the
same 6 — the sets are equal. My gate had re-derived the expected set with `sample_person(T, seed,
csf_f_floor=...)`, **omitting the reference's enable dict**, so it compared against a set neither arm
used and reported a mismatch that did not exist.

**(3) AND THAT SAME ERROR INVALIDATES L 715's HEADLINE.** The whole defaults audit sampled people with
bare `sample_person(T, seed)` instead of reading the reference arm's `person.pkl`. Measured properly:

| field | declared | L 715 said | reference | verdict |
|---|---|---|---|---|
| `kappa` | 0.15 | 1.045 | **1.0255** | holds — L 640's 7x case confirmed |
| `vg` | 1.88 | 1.66 | **1.672** | holds |
| `ex_uptake` | 0.0 | 3.18 | **2.84** | holds qualitatively (a default of 0 on an always-on term) |
| `cr_max` | 1.0 | 0.148 | **0.135** | holds qualitatively (7.4x, not 6.8x) |
| **`f`** | 0.9 | 0.498 | **0.912** | **WITHDRAWN** |
| count not live | — | 19 of 63 | **21 of 63** | holds |

**So L 715's claim that `f`'s documented prior is "a real documentation error... wrong by about 1.8x"
is false and is withdrawn.** The reference's median `f` is 0.912, which matches both the declaration
and COMPONENTS' `N(0.9, 0.05)`. What IS wrong is only the SPREAD: the live p10 is 0.397, with 6 of 112
pinned at the 0.3 floor and 49 at 1.0, where the prior would span 0.80-1.00. COMPONENTS is reverted to
the prior with that caveat attached, and the `[NOT LIVE]` comment on `f` now records the artefact so
the next reader does not rediscover 0.498. **L 716's shares are corrected too: branch A is 49 of 112
(44%), not 38 (34%), and the clip binds for 6 (5.4%), not 10 (9%).**

**THE METHOD LESSON, and it is the same one three layers deep.** L 715 concluded "source-reading
audits of a model with per-person sampling are unsound by construction — build a person and read it".
That was right and insufficient: **a person built with different arguments than the arm used is also
the wrong person.** The reference's `enable` dict (`isf_w`, `csf_mult`, `csf_geq`, …) changes the
calibration, so re-sampling reproduces neither the arm's `f` nor its branch shares. The only sound
source is **the arm's own `person.pkl`, which is already on disk** — the same rule as L 672's "label an
arm from its own `meta.json`, never by name", now for people rather than configs: **read the artefact,
never re-derive it.** Every calibration-dependent number in L 715 and L 716 was wrong by 9-11% for
this reason, and one was wrong in kind.

**720. THE CARB-CALIBRATION CLIP IS LOAD-BEARING, NOT A DEFECT — L 716's framing is withdrawn and the
question comes off Pete's plate.** Measured on the isolated arm (job 214's `clipf2`, floor 0.3 -> 0.10,
verified to touch exactly the 6 people whose `f` changes and no others), paired per person against each
one's own donor, read from the arms' own `person.pkl` (L 719's rule):

| row | clip \|dev\| | no clip | change |
|---|---|---|---|
| `bg_mean` | 4.99 | 6.83 | **+1.84 worse** |
| `tdd` | 3.39 | 4.39 | **+1.00 worse** |
| `t180` | 0.67 | 1.08 | +0.41 worse |
| `tir` | 6.12 | 5.43 | −0.70 better |
| `t70` | 3.69 | 3.43 | −0.26 better |
| `bg_cv` | 3.94 | 3.98 | flat |

**Signed `bg_mean` deviation −3.08 -> −6.83 mg/dL: removing the clip DOUBLES these twins' level error**,
which is the mechanism registered before the run — they already run low, unclipping gives them less
carb appearance, so they run further low. Three rows worse, two better, and the level and TDD are the
two that worsen.

**So the 0.3 floor is doing useful work.** L 716 read it through L 606 ("a parameter fitted against an
unreachable target runs to its bound and damages the rows it can affect") and called it a defect
worth a possible re-base. That was wrong in sign: the bound is *protecting* these people from a
calibration that wants an unphysiological bioavailability, and honouring that want makes them worse.
**The carb-calibration question therefore does not need Pete's decision, and the re-base it implied is
off the table.**

**Stated weakness, because the result is thin:** the 6 affected people map to only **4 donor
templates** (8 matched rows), so the row count 3-2 is not a strong signal on its own. What carries the
verdict is the signed level deviation, which is unambiguous, large relative to the rows, and exactly
what was predicted — not the row tally. **What remains true from L 716** is the structure: the
calibration has two branches, `vg` is a derived calibration output for 44% of people (median 1.672
against the declared 1.88, L 719), and the target is unreachable for the small, insulin-sensitive end
of the pool. That is worth knowing about `vg`; it is not a defect to fix.

**721. BOTH HALVES OF THE GOAL NOW HAVE EXACTLY ONE WORKING LEVER EACH, BOTH PRICED, AND THEY DO NOT
COMBINE — the arithmetic says so without an arm.** The standing goal is two things: more
representative of observed traces, and more accurate on the natural experiments. After this session's
candidates each half reduces to a single mechanism, and in both cases what blocks it is a preference
between axes rather than a missing measurement.

**The representativeness lever: `ge_order` 3.** The only lever that moves the body's post-meal fall
rate (+13.4% on truth, L 704) and the only one that halves the structure-function gap (L 652). It buys
`meal_d3h` 31 -> 37 against the donors' 38, `acf_zero_min` 60 -> 55, `pulse_dur_h`, the fall/rise ratio
0.63 -> 0.69, and half the short-scale deficit. It costs **TIR 72.15 -> 68.49, t180 +2.3, and the guard
t54 0.124 -> 0.294** against the donors' 0.190, plus a more damped change response (1.35 -> 1.51,
L 702). There is no milder setting: `ge_order` is an `int` with default 2, and its costs are
front-loaded and saturate at 3 while the gain continues to 4, so a per-meal mixture is linear in its
fraction and the gain/cost ratio is constant (L 713).

**The prediction lever: `sg_kappa` 0.15.** The only mechanism that has ever closed the damped change
response — e-pool mean **1.33 -> 1.06**, TIR 1.28 -> 1.06, t70 1.15 -> 1.08, and 1.22 -> 1.05 once its
own level drift is removed (L 638), against a field of 1.0 and L 680's measured 0.63 per delivered
unit. It costs **`bg_cv` 34.2 -> 40.6 / 41.5 / 42.0** against the donors' 34.6, with t70 and lows/day
roughly DOUBLED on all three draws and t54 1.5-2.5x, after a refit that held the mean exactly (L 639).
L 640 and L 642 closed its SHAPE: every band-faithful parameterisation lands at x0.22-0.25 of the
dwell-weighted force and the cost is monotone in that integral, so no reshaping escapes it.

**THEY DO NOT COMBINE, and this needs no arm.** By L 678's identity the stationary spread is
`sigma / sqrt(2*lam)`. `ge_order` 3 raises `sigma` (a sharper gastric pulse at the same load) and
`sg_kappa` 0.15 cuts `lam` (it removes ~54% of the dwell-weighted restoring force). **Both terms move
spread the same way**, so their `bg_cv` costs ADD rather than offset — from 34.2 toward ~42 for
`sg_kappa` alone and 38.6 for `ge_order` alone, against the donors' 34.6 and zero headroom (L 697).
Their low-side costs add too: `ge_order` 3 takes t54 to 0.294 and `sg_kappa` roughly doubles t70 and
lows/day. So the pairing buys the appearance rows AND most of the change response at the price of a
low side and a dispersion that are both far outside the donors — which AGENTS.md's "a win on one
metric that costs the other is not a win" rules out more clearly than either lever alone. **There is
no favourable combination to find, and no arm should be spent looking for one.**

**So the honest closing position.** The reference stands at 0.328 / 0.366 / 0.404. Neither half of the
goal is blocked by a missing measurement, a missing parameter, the level fit, the force, the load or
the sensor — all of those were excluded this session with registered rules. Each half is blocked by
one lever whose price is known and whose purchase is a judgement about which axis matters more. **That
judgement is Pete's by construction**, and the useful thing this session produced is that it is now a
choice between two priced options rather than an open search.

**What would change the picture, in order of expected value:** (a) Pete takes one of the two trades,
knowing the price; (b) a mechanism that adds post-entry motion WITHOUT appearance dispersion — the
specification is in L 712 and L 713, and `vol_cluster_60m` is the row that catches a candidate that
gets it wrong; (c) new data for the exercise band, which L 688 shows this donation cannot supply
(0 heart-rate, 0 workout-type, 0 sleep, 0 energy rows).

**722. THE DEFAULTS AUDIT REDONE CORRECTLY: 21 of 56 numeric defaults are not live, SEVEN mislead by
more than 2x, and two of those are always-on hepatic mechanisms declared as `0.0`.** L 715's audit
re-sampled people and got several numbers wrong; L 719 established the rule (read the arm's own
`person.pkl`). This is that audit done right, over the reference's 112 people.

| field | declared | live p50 | live range | ratio |
|---|---|---|---|---|
| **`egp_vs`** | **0.0** | **2.57** | constant | **always on** |
| **`p2e_off`** | **0.0** | **0.015** | constant | **always on** |
| `ex_uptake` | 0.0 | 2.84 | 1.31-6.17 | always on |
| `kappa` | 0.15 | 1.0255 | 0.53-2.23 | **6.84x** |
| `cr_max` | 1.0 | 0.135 | 0.050-0.444 | 0.14x |
| `si_d` | 0.0005 | 9.52e-05 | — | 0.19x |
| `se` | 1.0 | 0.349 | 0.083-1.554 | 0.35x |

The remaining fourteen are per-person draws centred within 10% of their own default (`sg` 1.48x and
`vg` 0.89x being the widest) and are not misleading.

**The two new ones are the most misleading declarations in the file**, and they are in the hepatic
path — the same path L 714 found to be the least evidenced. `person.py:404` reads
`bp = bp.scaled(egp_vs=2.57, p2e_off=0.015)`: unconditional, every person, never drawn. So the hepatic
insulin signal's SATURATION and its asymmetric OFF-RATE are both permanently enabled while their
declarations say `0.0`, and both declaration comments begin `"> 0: ..."`, which reads as a description
of an optional feature rather than of a code path that always runs. `p2e_off`'s value has evidence
(LESSONS 193's 0.012-0.020); the defect is purely that nothing at the declaration says it is live.
Annotated with `[NOT LIVE: ...]`, as `ex_uptake`, `cr_max` and `f` now are.

**Why this class of defect keeps appearing — thirteen instances now** (L 666's eight, L 714's
`egp_share`, `ex_uptake`, `cr_max`, and these two): **a dataclass default in this model is a
declaration about the TYPE, not about the configuration**, because `person.py` rewrites values at
three separate stages — the per-person draw, `calibrate`'s ISF split, and unconditional `scaled()`
calls like line 404. Nothing in the file distinguishes "this is what runs" from "this is a placeholder
the sampler always overwrites", and no result can expose the difference because the model behaves
identically whichever the reader believes. **The only sound check is the one in this lesson: read the
reference arm's `person.pkl` and diff it against the declarations.** It takes seconds, it found seven
misleading declarations, and it should be run whenever the reference changes — alongside
`langerhans/tools/audit_status.py`, which checks a run's flags and would not catch any of these.

**723. THE EXERCISE LIMIT DOES NOT NEED HEART-RATE DATA — it needs PRESCRIBED-INTENSITY exercise with
CGM, and T1DEXI has exactly that for 497 adults. OhioT1DM is too small to help.** L 688 closed the
exercise band as a *collection* problem: this donation carries 0 heart-rate, 0 workout-type, 0 sleep
and 0 energy rows, `met_own` reaches 22 of 168 donors and moves the cohort METmax by x1.0047, and the
6-8 MET band sits at −13 against the donors' −21.5. I had offered to check the external candidates and
had not. Checked 2026-11-04:

**OhioT1DM — too small, and thinner than it looks.** 12 people, 8 weeks each, but heart rate exists
only for the **2018 cohort of six** (Basis Peak band); the 2020 six wore an Empatica Embrace, the two
cohorts' activity coverage is inconsistent, and activity is not available for the full day. Access is
by email plus a DUA. Six people with HR is fewer than the 22 donors `met_own` already reaches, where
it was a measured no-op — so this cannot settle a band that our own 37-donor MET payload could not.
**Not worth pursuing for this limit.**

**T1DEXI — the right dataset, for a reason that is not the sensor streams.** 497 adults with CGM,
insulin and diet, and the exercise is **video-guided at prescribed intensities**. Vivli states the
platform carries only PROCESSED activity data, which I first read as disqualifying — and it is not,
because **what this limit needs is not measured movement at all.** L 551 states the blocker precisely:
"per-person aerobic capacity is a prior (METmax lnN(9, 0.25)), and without it C1 / C2's size at
moderate intensity cannot be settled". A prescribed-intensity protocol gives the glucose response AT A
KNOWN intensity directly, which is the designed-experiment version of the quantity we have been trying
to recover observationally from `HKAverageMETs` payloads. The 6-8 MET band is a dose-response question
and T1DEXI is a dose-response study.

**So the limit's statement changes: it is not blocked on heart-rate collection, it is blocked on one
controlled-access data application.** Vivli, dataset "Type 1 Diabetes EXercise Initiative (T1DEXI)",
standard request with a concept note; a companion pediatric set (T1DEXIP) is on the same platform, and
Vivli notes other T1D sets there can be combined with it. What to ask for, in one line: **CGM, insulin
and the per-session prescribed intensity and duration, so the glucose response can be binned by
intensity the way `act_net20` and the 6-8 MET band already are.** Raw accelerometry and heart rate are
not required and should not hold up the request.

That application is Pete's to make — it is an external data agreement, not an arm — and it is the only
route recorded anywhere that could close a tier-1 row (`act_net20`, `act_net20_hi`) without a trade.

**724. THE REFERENCE'S OWN CHANGE RESPONSE HAS NEVER BEEN QUOTED CORRECTLY: it is 1.39 / 1.35 / 1.24 /
0.79, not 1.35 / 1.30 / 1.09 / 0.56.** The goal's second half is prediction accuracy on the natural
experiments, so the baseline matters, and the record has been carrying the wrong body's number.

Every e-pool measurement in this role's files is made against **`rf2e_s`**, which runs `day: false`
(L 679 found that; all nine arms shared it, so arm-to-arm comparisons were sound and that is why it
went unnoticed). The **cohort reference runs `day` ON** by code default. The reference's own
configuration on that pool is therefore `dye2`, measured clean against a matched control in job 203:
**mean 1.39, TIR 1.35, t70 1.24, t54 0.79** (L 702), against a field of 1.0.

So the body whose prediction accuracy the goal asks about responds slightly WORSE than recorded on all
four rows — mean +0.04, TIR +0.05, t70 +0.15, t54 +0.23. Nothing in the comparative record changes:
every arm was measured against the same `day`-OFF control, so all the arm-to-arm deltas and every
verdict built on them stand. **Only the BASELINE was misattributed**, and the overlay now says so at
the top of the prediction-half material rather than leaving `rf2e_s`'s numbers to be read as the
reference's.

**The general fault is one this role keeps re-finding: a CONTROL is not the REFERENCE unless its
config says so.** L 679 found the `day` discrepancy and correctly concluded the arm-to-arm pool was
still usable; what nobody then did was restate the reference's own number. L 672's rule — "label an
arm from its own `meta.json`, not its name" — applies to the control as much as to the arms, and L 698
is the same lesson a third time (four verdicts measured against a control whose `si_norm` nobody
checked). **The check is one line per pool: diff the control's realised config against the cohort
reference's and state any key that differs beside every number taken from it.**

**725. HOW MUCH OF THIS MODEL IS THE NAMED CORE AND HOW MUCH IS THE PER-PERSON FIT: the fitted layer
is LOAD-BEARING by the registered rule, almost all of it is ONE scalar, and what it buys is the LEVEL,
the LOW SIDE and WHO IS WHO — not the dynamics, not the dispersion, and it COSTS the meal tail.**
Pete asked whether the whole model could be expressed as one function fitted to the observed data. The
honest answer in text was that it is already a hybrid — a mechanistic core (63 `BodyParams`, 164
`BehaviorTraits`) wrapped in a per-person layer read or fitted from each donor's own record (143
template columns) — and he authorised the measurement that prices the balance. Job 215, three nested
arms x three draws, with the reading rule fixed before any number existed.

**FIRST, A CORRECTION TO MY OWN ANSWER: the live fitted layer is FOUR terms, not the three I named.**
Read off rf2's own `cohort.json` (L 657 / 665 / 679's rule), `twin`, `csf_own` and `lvl_own` are all
OFF, so `twin_isf_mult`, `twin_csf_mult`, `csf_own_mult` and `lvl_isf_mult` are never applied. Live:
`resid_m` (constant drift per person, ITERATED against the donor's glucose level), `csf_geq_mult` (the
donor's labelled meal response over the twin's, ITERATED), `csf_sd_mult` (the donor's glucose spread
fit, ITERATED, ungated at `csf_sd_w` 1.0) and `isf_true` (the ICE yardstick, MEASURED, not iterated).

| arm | what is removed | score (3 draws) | mean | tier 1 | paired SUM\|dev\| |
|---|---|---|---|---|---|
| rf2 | — | 0.328 / 0.366 / 0.404 | **0.3660** | 0.1740 | **3.245** |
| fab1 | `resid_m` | 0.417 / 0.413 / 0.457 | **0.4290** | 0.2940 | 10.210 |
| fab2 | + `csf_geq_mult`, `csf_sd_mult` | 0.395 / 0.447 / 0.485 | **0.4423** | 0.3420 | 13.795 |
| fab3 | + ISF back on the entered setting | 0.419 / 0.442 / 0.480 | **0.4467** | 0.3447 | 13.961 |

**LOAD-BEARING: +0.081 of mean score, 1.6x the registered 0.05 bar and 22% of the reference's own
0.366 — and +0.063 of it is `resid_m` alone.** One scalar per person is 78% of the whole fitted
layer's value. Tier 1 doubles (0.174 -> 0.345) and the close count falls 24.3 -> 17.3 of 51-54.

**MY REGISTERED PREDICTION WAS HALF WRONG, AND THE WRONG HALF IS THE FINDING.** I predicted the cohort
score would move MODESTLY while the paired instrument COLLAPSED, on the reasoning that a per-person fit
barely shows in a median over 112 twins against a median over the donors. The paired half landed —
SUM\|dev\| 3.245 -> 13.961, **4.3x**, and the rankings fall with it: rho_tir 0.698 -> 0.403,
rho_bg_mean 0.779 -> 0.389, rho_t70 0.507 -> **0.168**. The cohort half did not, and the reason is that
**`resid_m` is NOT a zero-mean per-person fit**: its template distribution is median 0.000 but mean
**−7.694** (L 694), so removing it moves EVERY twin's level — bg_mean 150.4 -> 158.8 against the
donors' 151.9, +4.9 / +11.5 / +7.2 on the three draws, same sign every time. The term is doing two
jobs: a cohort-wide level bias correction, and per-person spread on top of it. Only the second is a
per-person fit, and the first is what the cohort score was measuring.

**WHAT IT BUYS, mean of three draws, donors in brackets:** the level (bg_mean 150.4 -> 158.8 [151.9]),
TIR (70.9 -> 67.7 [71.9]), the whole low side (t70 1.80 -> 0.86 [1.60]; lows/day 1.04 -> 0.60 [1.00];
t54 0.168 -> 0.069 [0.190], i.e. the GUARD moves AWAY from the donors, too few severe lows — reported
per AGENTS.md, no adoption question since this is a measurement), and per-person identity (the rho rows
above). **WHAT IT DOES NOT BUY:** `bg_cv` is FLAT on all three draws (34.90 -> 34.37 against 34.65), so
the dispersion L 697 calls the binding constraint on the whole appearance family is **entirely the
core's**; and the TDD ranking HOLDS (rho_tdd 0.860 -> 0.899), which belongs to the entered settings.

**AND IT COSTS THE MEAL TAIL — the fitted term is simultaneously the biggest score asset and the cause
of a standing limit.** `meal_d3h` goes 31 / 31 / 33 -> 34.5 / 37 / 35 with the drift off and 39 / 42 /
38 with the whole iterated layer off, against the donors' **38.0**: monotone on all three draws, and
`fab1`'s +3.8 is about 60% of a 6.3-point deficit the record has chased since c365 — with no load
confound, since `fab1` does not touch the carb terms. A constant sink flattens the 3-h post-meal change.
(`fab2`/`fab3`'s further move IS partly load: `person.py:417` divides `k_csf_geq` back out of the
intake budget, so turning `csf_geq` off changes the grams eaten as well as the carb sensitivity.
Registered as a confound before the run, not fixed.) This is L 617/696's trade from the other side: a
sharper pulse closes `meal_d3h` and costs TIR and the guard; the fitted drift closes TIR and the guard
and costs `meal_d3h`. **One trade, two handles.**

**SO THE ANSWER TO PETE'S QUESTION.** Neither framing he offered is right. It is not a named core with
mechanistic decoration — remove the fit and the score degrades 22%. It is not a 143-parameter
per-person fit with mechanistic decoration either — the core carries the dispersion, the appearance
shape, the dynamics, the TDD ranking and the insulin response, and the fitted layer reduces to **one
scalar per person whose cohort mean is a level offset**. What the measurement actually prices is
**how level-dominated the scoring instrument is**: L 630 already measured TIR's leverage as 59% the
level (r −0.768 with `bg_mean`), so a term that holds each donor's level looks load-bearing on this
scorecard close to by construction. Read the +0.081 as the price of the LEVEL, not as the share of the
model that is fitted.

**The methodological consequence, which is the useful part.** Every gain that has died at the
`resid_m` refit — sensitivity, dynamics, the pair, load, gut absorption, `act_frag`, `pump_off` (L 604,
629, 639, 667, 710) — died because the fit converts the candidate's net glucose back into drift. This
measurement says what that fit is worth if it were not there: 0.063 of score and 4.3x the per-person
error. So the standing rule "judge every candidate AFTER the refit" (L 597) is right, and the reason is
now priced: the refit is not a formality, it is handing back a term that carries a fifth of the score.
A candidate can only beat it by acting on something the LEVEL cannot see — which is exactly the two
survivors the record has (`rf2`'s t70 change response, `sg_h_lo`'s excursion shape) and exactly why
`meal_d3h`, a row the drift actively damages, is the most promising place left to look.

**Gates, all three passed.** (0) every arm differs from its parent for all 112 people, so no arm is a
no-op (L 681's cache trap). (1) each arm's own `cohort.json` records the intended `--disable` /
`--set` and drops exactly `resid` from `--enable` — needed because `cohort.py:98-103` applies
`--disable` BEFORE `--enable`, so `--enable resid --disable resid` would have left it ON. (2) **the
isolation invariant, read off each arm's own `person.pkl` `template` field against the template
column** (L 719's rule): on draw 3, where 30 of 112 people carry `resid_m` = 0, those 30 are
bit-identical to the reference and the 82 with a non-zero drift all moved, with no exceptions either
way. Draws 1 and 2 drew 112 non-zero people, so they carry no information on this. Note that
`--set resid_m=0` would have silently FAILED — `world.py:791` reads the template column in preference
to the enable dict — which is why the arm is `--disable resid`, clean here because `resid_mult=0.0`
already zeroes `resid_a` and `resid_drop_p` defaults to 0.0.

Run dir `runs/2026-11-04-additive-fitablate/` (`215_fitablate.sh`, `score_215_ablate.log`).

---

## 726. THE FIELD'S CARBLESS CORRECTIONS DO NOT INDICT THIS BODY'S GLUCOSE-DEPENDENCE OR ITS PER-UNIT POTENCY: both apparent discrepancies were INSTRUMENT artefacts — one a live value absent from the artefact (`dose_beta` 0.1, set at run time), one a fitted scale at a COMMON curve reading SHAPE as SCALE. What survives is the shape, and the peer's proposed fix has a live form the record does not contain.

The loopeval peer fitted the rf2 body as a kernel against 440 carbless manual corrections (>= 1 U, 72 donors,
median 2.6 U at 236 mg/dL; `runs/2026-11-04-plant-curve-ice/review_package/`) and reported three things: the body
fits ~15% worse than Loop's 360/75 curve, the misfit is early, and **within donor the field's fitted correction
scale `k` is FLAT in glucose** (0.90 / 0.99 / 1.14 / 0.99 across 160-200 / 200-250 / 250-300 / >300, where the
pooled 0.51 / 0.72 / 0.86 / 0.86 is composition across donors). Their reading: that flatness argues against this
body's restoring force at 180-250. **Their field work is verified and their inference about my side is refuted.**

**(0) Their field table reproduces exactly**, twice — once with matmul and once with explicit scalar projection
(0.513 / 0.722 / 0.863 / 0.859 pooled; 0.90 / 0.99 / 1.14 / 0.99 within donor). The `RuntimeWarning: divide by
zero / overflow encountered in matmul` their script suppresses is **spurious**: every modelled `I` and every `obs`
is finite, |I| max 805, and the divisor `TM @ TM` is 884.06. It is numpy's unreliable floating-point flag
reporting from matmul, not a data defect.

**(1) `dose_beta` IS 0.0 IN EVERY `person.pkl` AND 0.1 LIVE, so their whole probe ran A4d OFF.** `world.py:154`
reads `_db = float(enable["dose_beta"]) if enable and _num(enable.get("dose_beta")) else 0.1` and applies it to
`person.body` at RUN time; rf2's enable string carries no `dose_beta`, so the live value is **0.1** while all 112
pickles hold **0.0**. A probe that loads `person.pkl`'s `BodyParams` unmodified — the sound thing to do by L 719 —
therefore gets a body with no dose-dependent bolus absorption. It is not small: at a 2.1 U correction, beta 0.1
absorbs 22% faster than the 15-U clamp dose, and the body's fitted CGM-seen peak moves **65 -> 55 min**. So the
live body is FASTER than they measured, their "+15%" baseline is rf2-minus-A4d, and their `dose_beta` 0.3 arm is a
RAISE from a live 0.1, not an addition to zero. **This is a THIRD member of the L 640 / 666 class** — after the
`kappa` dataclass default (0.15 declared, 1.0 live) and `ppr_a` — and the worst-placed yet: the value is in
neither the dataclass default NOR the artefact, only in a run-time line. **Check `world.py`'s unconditional
patches before probing a pickled body**; for rf2's enable string `dose_beta` is the only one.

**(2) At the field's OWN dose growth and the live beta, the twins match the field's flatness exactly.** The field's
median correction is 2.12 / 2.20 / 2.50 / 3.70 U across those bands — a **1.75x** rise, NOT the 3.5x that
`(G - 120)/ISF` implies — so a probe must use the field's dose structure, since dose and glucose are only weakly
coupled there (Spearman 0.21). Within-person `k(band)/k(person)`, same estimator both sides:

| dose policy across bands | 160-200 | 200-250 | 250-300 | >300 | end-to-end |
|---|---|---|---|---|---|
| FIELD, within donor, all | 0.90 | 0.99 | 1.14 | 0.99 | **1.09x** |
| FIELD, within donor, rapid | 0.90 | 1.02 | 1.17 | 0.98 | **1.09x** |
| twins, live beta, field growth (x1.75), rapid | 0.93 | 0.98 | 1.03 | 1.01 | **1.09x** |
| twins, beta 0 (THEIR probe), field growth, rapid | 0.89 | 0.96 | 1.02 | 1.04 | 1.17x |
| twins, live beta, FIXED dose | 0.89 | 0.96 | 1.03 | 1.12 | 1.26x |
| twins, live beta, `(G-120)/ISF` (x3.5) | 1.00 | 0.99 | 1.00 | 1.00 | 1.00x |

**1.09x against 1.09x.** The mechanism is not the two-term cancellation it first looks like: most of the
dose-driven flattening survives with A4d OFF (fixed dose 1.30x -> field growth 1.17x), so it is mainly the
glucose-proportional insulin term **saturating itself** as the bolus drives glucose down — `kappa` is drawn
`exp(N(0, 0.4))` with live median **1.026** over these 112 people (p5 0.60, p95 1.72), so `mm = gb + kappa*(g-gb)`
is ~`g` — with A4d adding about a third of it (1.17 -> 1.09). **Two consequences:** the field's flat `k` is NOT
evidence about this body's force at 180-250, and it is NOT evidence about `kappa` either, because the field's own
dose structure confounds glucose with dose. Testing `kappa` against the field needs field corrections at MATCHED
dose across glucose bands.

**(3) THE PER-UNIT POTENCY IS RIGHT, AND I NEARLY RECORDED A 1.5x ERROR.** At the field's median band the twins'
`k` against Loop's 360/75 is 1.378 (rapid) against the field's 0.932 (rapid, < 3 U, the twins' own dose range) —
**1.48x**, which reads as gross over-potency. But 360/75 is the field's OWN best-fitting curve and NOT the twins',
whose best is **55 min** (live) / 65 (beta 0): forcing a faster response onto a slower curve inflates the fitted
scale. Each side at its own best-fitting curve: twins **1.003** against 0.932, i.e. **1.08x** for rapid and 0.88x
for ultra-rapid. **A fitted scale at a COMMON curve mixes shape and scale** — quote it at each side's own best
curve, or as a shape-free integral, before calling it potency. The 1.48x is the ~20-min peak difference, not a
sensitivity error, and it would have contradicted L 575's post-meal 0.75x for no reason.

**(4) THE FIELD DOES NOT SIZE `dose_beta`, AND THE READ THAT SAID IT DOES IS L 701 FOR THE THIRD TIME.** Pooled,
the field's `k` falls steeply with dose — 1.5 U gives 0.82-1.14 across bands, 8 U gives 0.17-0.80 — which looks
like direct field support for A4d's direction. **Within donor it is FLAT: 0.97 / 1.03 / 0.92** by dose tercile
(all), **0.97 / 1.01 / 1.00** (rapid). Donors who take large carbless corrections simply have a lower `k`, and
pooling weights them in. A pooled one-parameter fit `obs = k0 (units/15)^(-b) I` prefers b 0.15-0.20 at an SSE
gain of only 0.6-1.6%, and inherits the same confound, so quote it as nothing. The live 0.1 keeps its own
evidence (Heise 2017) and 0.3 has no field support.

**(5) THE PEER'S PROPOSED FIX IS CLOSED IN THE FORM THEY STATE IT AND HAS A LIVE ONE THEY DID NOT.** They suggest
"a glucose-dependent force, weak high and strong below about 90". The second half cannot work: `sg_kappa` 0.15 is
bit-identical below Gb by construction and its t70 still roughly DOUBLED (L 642), because **the t70 leverage is in
the 90-180 band on the descent, not at the nadir** — so strengthening below 90 cannot buy back what weakening
above it costs. But `sg_g0` is a FREE breakpoint (default 80) and the excess is built as `F(G) - F(Gb)`, which
holds the term's zero at Gb for any breakpoint, so a breakpoint ABOVE the leverage band is untested. Priced on
rf2's own dwell (112 twins, 2,258,032 minutes; 3.1% below 70, 29.2% at 90-130, 28.9% at 130-180, 21.0% above 200):

| configuration | dwell-wtd force kept | 65 | 90 | 130 | 180 | 236 | 300 |
|---|---|---|---|---|---|---|---|
| default linear | 1.000 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| `sg_kappa` 0.15 — rejected L 639/642 | 0.254 | 1.00 | 1.00 | 0.15 | 0.15 | 0.15 | 0.15 |
| smooth fitted `sg_g0` 80.4 — rejected L 642 | 0.267 | 0.73 | 0.54 | 0.35 | 0.24 | 0.18 | 0.14 |
| **`sg_g0` 180 `sg_km` 63.2** | **0.860** | 1.00 | 1.00 | 1.00 | 1.00 | **0.78** | **0.57** |
| `sg_g0` 200 `sg_km` 63.2 | 0.910 | 1.00 | 1.00 | 1.00 | 1.00 | 0.89 | 0.66 |
| `sg_g0` 150 `sg_km` 63.2 | 0.738 | 1.00 | 1.00 | 1.00 | 0.84 | 0.58 | 0.42 |

(Gate: the two forms L 642 priced at x0.22-0.25 land at 0.254 and 0.267 here, so the instrument agrees with the
record. Quote `|kept|`; the signed variant is not what L 642 used.) **`sg_g0` 180 is the candidate** — the highest
breakpoint that leaves the whole 90-180 leverage band and the entire low side at EXACTLY full strength while
cutting the force 22% at 236 and 43% at 300, where both the field corrections and L 635/680 say it is too strong.
Every A1d form rejected so far kept 0.25-0.27 of the dwell-weighted force; this keeps 0.86, which on L 642's own
monotone cost relationship is the first A1d shape outside the regime that doubled the lows.

**What it costs to believe it, stated plainly: it is NOT faithful to ice's learned band profile**, which weakens
from ~90 upward, and L 642's closure rested on that faithfulness. So the two evidence sources imply different
breakpoints — ice's probe says weaken from 90, the field's carbless corrections say too strong at 180-250 and are
silent below 160 — and only the high breakpoint is cheap on the cohort. **Which governs A1d's shape is a decision,
not a measurement.** Before spending an arm, read ice's absolute band table directly rather than reconstructing it
from L 641's prose: my ratio column and their /h bands did not reconcile on a back-of-envelope check, which is
exactly the L 666 drift this entry is otherwise about.

Run dir `runs/2026-11-05-additive-kbg/` (`216_kbg.sh`, `217_fieldm.sh`, `218_level.sh`, `220_force.sh`;
`kbg_result.txt`, `field_dose.txt`, `level_probe.txt`, `force_profile.txt`, `fieldm.log`).

**727. THE HIGH BREAKPOINT ESCAPES THE LOWS AND NOT THE DISPERSION, so L 642's closure SPLITS: its
dispersion half is CONFIRMED and now GENERALISED BEYOND A1d (the renal term pays the same price for the
same force), and its low-side half is REFUTED (t54 lands on the donors on all three draws where
`sg_kappa` 0.15 doubled t70). Both candidates decline, the refit is priced and NOT spent, and what is
left is one soundness decision about the renal term's VALUE.** Job 221, three arms x three draws
(seed0 1000 / 5000 / 9000), unrefit, all gates passed — the arms differ from rf2 on 111 of 112 people
and are bit-identical on the 1 person whose glucose never exceeds their own `rthr`, which isolates the
renal arm by construction. Arms: `rn1` = `rcl_mult` 0.16667 (our 0.003/min cut to UVA/Padova's
0.0005), `sgb1` = `sg_g0` 180 with `sg_km` 63.2 (A1d's breakpoint ABOVE the leverage band), `pr1` =
both. Three-draw means against the reference and the donors:

| row | donors | rf2 | rn1 | sgb1 | pr1 |
|---|---|---|---|---|---|
| **bg_cv** | 34.65 | 34.90 | **36.71** | **36.82** | **38.88** |
| t54 | 0.190 | 0.168 | **0.188** | **0.178** | **0.166** |
| t70 | 1.599 | 1.798 | 1.648 | 1.747 | 1.738 |
| lows/day | 1.000 | 1.042 | 1.028 | 1.056 | 1.083 |
| bg_mean | 151.93 | 150.45 | 153.49 | 152.32 | 156.16 |
| TIR | 71.88 | 70.89 | 69.22 | 70.30 | 68.24 |
| t180 | 25.88 | 25.86 | 27.12 | 26.81 | 28.63 |
| TDD | 38.70 | 42.39 | 42.74 | 42.55 | 43.83 |
| `meal_d3h` | 38.01 | 31.67 | 33.67 | 33.33 | **35.17** |
| score | — | **0.366** | 0.379 | 0.378 | 0.408 |
| tier 1 | — | 0.174 | 0.173 | 0.172 | 0.203 |

- **(0) THE GUARD HELD, AND THAT IS THE NEW FACT.** t54 is 0.188 / 0.178 / 0.166 against the donors'
  0.190 — on target for all three arms on all three draws — with t70 and lows/day FLAT. Against
  `sg_kappa` 0.15's t70 3.38 / 3.76 / 2.58 and the smooth form's t54 0.58 / 0.70 / 0.48 (L 639, 642),
  this is a different regime entirely. **So "no parameterisation of A1d escapes the cost" was two
  claims bundled, and only one of them was about the integral.** The low-side cost is set by WHERE the
  force is cut, not by HOW MUCH — which is L 642's own finding (the t70 leverage is 90-180 on the
  descent) read forward instead of backward, and the first A1d form to act on it.
- **(1) THE DISPERSION COST IS CONFIRMED AND THE IDENTITY RETRODICTS IT TO 0.6%.** `sgb1` keeps 0.860
  of the dwell-weighted restoring force and `sg` is ~80% of `lam` (L 678), so `lam` goes to
  0.8 x 0.860 + 0.2 = **0.888** and the identity `spread = sigma / sqrt(2*lam)` predicts bg_cv
  **37.04** against an observed **36.82** — nothing fitted, from the force profile and L 678 alone.
  The registered bar was "holds bg_cv within ~1 point" and the observed rise is **+1.91**, so the arm
  FAILS its own decisive row at about twice the allowance.
- **(2) AND IT IS NOT AN A1d PROPERTY — the renal term pays the SAME price.** `rn1` costs +1.81 bg_cv
  points against `sgb1`'s +1.91, and renal is not A1d at all. Inverted through the identity, cutting
  renal to a sixth removes 9.6% of `lam`, i.e. **the renal term carries 11.5% of this body's total
  restoring gain**. So the cost tracks `lam`, whatever supplies it, and L 640's "the total force
  removed is what sets the cost" generalises past the component it was measured on.
- **(3) THE TWO ARMS COMPOSE ADDITIVELY IN `lam`, as the ODE requires** — a check worth having before
  trusting the pair: the singles imply `lam` cuts of 1/1.106 and 1/1.113, whose product is **1.231**
  against the pair's observed **1.241**.
- **(4) THE EXCHANGE RATE IS THEREFORE UNCHANGED, which is why no shape helps.** These arms cut `lam`
  by 10% and cost +1.9 bg_cv points. L 678's response gap needs `lam` cut to 1/1.59, i.e. spread
  x1.26, i.e. bg_cv ~44 against the donors' 34.65. **A third and a fourth shape, one of them outside
  A1d, land on the same line.** Do not look for a better-shaped force cut again.
- **(5) THE REFIT IS PRICED AND DECLINED WITHOUT SPENDING IT** (L 694's rule). bg_cv is `sd / mean` and
  the refit's whole job is to put the mean BACK, so on the level arithmetic alone `sgb1`'s post-refit
  bg_cv is 36.816 x (152.323 / 150.449) = **37.28**, i.e. **+2.4** over the reference before any
  tail-widening — and L 639 measured that the fit can only hold a mean against a lost force by adding
  CONSTANT downward drift, which widens both tails. The refit can only move this row the wrong way, so
  the registered bar cannot be met and there is nothing to learn by paying for it.
- **(6) ONE ROW WITH HEADROOM IMPROVED, AND IT IS THE ONE L 725 NAMED.** `meal_d3h` 31.67 -> 33.33 /
  33.67 / **35.17** against the donors' 38.01 (gap 0.338 -> 0.151 for the pair) — the tier-1 row the
  fitted drift actively damages. It is not enough to carry an arm whose dispersion fails, but it is
  the first thing outside the appearance path to move it.
- **(7) MY REGISTERED TDD PREDICTION WAS BELOW THE INSTRUMENT'S RESOLUTION AND SHOULD NOT HAVE BEEN
  REGISTERED AS A BAR.** Predicted +0.90 / +0.79 / +1.74 U/day from the dwell-weighted sink removed
  assuming Loop covers it; observed **+0.35 / +0.16 / +1.44** — all three inside the 1.51 U/day
  between-draw sd (L 609), which also says resolving a 1 U/day effect needs **10 draws**. A
  pre-registered number on a row the design cannot resolve is not a test; it is a coin flip with
  arithmetic attached. Check the row's own between-draw sd against the predicted effect BEFORE
  registering it, which L 609 states and I did not apply to my own prediction.

**WHAT IS LEFT, AND IT IS A SOUNDNESS QUESTION, NOT A SCORE ONE.** Our `rcl` 0.003/min is Hovorka's,
marked `[unverified]` in `evidence/01-physiology-core.md` §4.3 beside UVA/Padova's 0.0005 — "the two
disagree about 6x", our own note — and the field's 440 carbless corrections prefer the LOWER value
(the peer's isolated pricing at the live `dose_beta`: live rf2 **+17.9%** worse than Loop's own curve
at explaining them, renal at 1/6 **+12.8**, `sg_g0` 180 **+11.8**, the pair **+9.5**, both removed
entirely +3.5, every CI excluding 0). So three independent lines — one literature value, the field
corrections, and the dwell-weighted force profile — say our renal term is too strong, and the cohort
says cutting it costs 1.8 bg_cv points, 1.7 TIR points and 0.013 of score. That is not "level on the
measures but better explained" (Pete 2026-11-01), so it does not self-adopt; it is the same
which-row-to-spend decision as `ge_order` 3 and it is Pete's. **Not measured and deliberately not
queued:** the change response, because the identity fixes the exchange rate at x1.11 for `sgb1` and
has now landed quantitatively twice, so an e-pool arm can confirm the line and cannot find a better
point on it.

Run dir `runs/2026-11-05-additive-highbreak/score_221.log` (`221_highbreak.sh`); arms `rn1`, `sgb1`,
`pr1` and their `_5k` / `_9k` draws in `runs/2026-10-31-additive-gesplit/`.

728. THE REFERENCE'S BINARY IS A SYMLINK INSIDE A RUN DIR THAT LOOKS DEAD, so "nothing has been
written here since 28 Oct" is not evidence a run dir is inert. Asked by the loopeval peer which of
four run dirs (600 GB, Mac data disk at 98%) could go to the NAS, three were straightforward and
`2026-10-27-additive-natexp` was not: `rf2`'s own `cohort.json` carries `bin =
runs/2026-10-27-additive-natexp/loop-eval-7272515`, a 0-byte symlink into
`runs/2026-10-25-additive-rebuild/loop-eval-7272515` — a dir not on the cleanup list at all. Archiving
either one breaks the re-run path for every arm of the current reference lineage (`rf2`, `go3`, `sk1`
and the rest all name it); job 221's three arms name
`/Users/pete/dev/LoopEval/.build/release/loop-eval` instead, so the record's two halves do not share a
binary path. Found by reading `bin` out of the `cohort.json` files, which is the only place it is
recorded — the overlay, LESSONS and COMPONENTS are all silent on it, L 666's drift in its most
expensive form yet, since the cost here is not a wrong number but an unreproducible reference.

The method half, for the next cleanup: the per-person `v0*` trace dirs are ~95% of a cohort arm
(112 x 7.5 MB against 170 KB of summary CSVs), and the summaries are everything `score.py` and the
measure scripts read. So staging those eleven files per arm — `cohort.json`, `compare*.csv`,
`life_stats.csv`, `meal_response*.csv`, `sim_stats.csv`, `twin.csv`, `life_bouts.csv` — into
`~/.loop-eval/archive_keep` keeps every archived arm scorable and comparable with no restore, for
68.5 MB over 471 arm dirs. Kept with their traces: the reference's three draws, job 221's nine, and
the arms behind the three decisions still open with Pete (`sk1`/`skf`, `go3`, and 221's `rn1`/`sgb1`/
`pr1`); on the e pool, `rf2e_s` and `dye2` as the two controls plus `sk1_e`. The e-pool arm dirs hold
no summaries at all — their results are in the `*.log` files one level up — so those archive whole.
List at `~/.loop-eval/additive_archive_list.txt` (297 folders, ~520 GB).

And zsh does not word-split an unquoted parameter: `for f in $SUM` over a space-separated string of
filenames iterates ONCE, over the whole string, so a staging loop reported "471 staged" having copied
nothing. The directories it had already made were there to prove it, and `du` reading 104K against an
expected 68 MB is what caught it. Use an array.

729. **THE RENAL CLEARANCE IS CUT TO UVA/PADOVA'S SIXTH ON EVIDENCE, AND THE REFERENCE TAKES THE WORSE
MATCH — Pete's decision, 2026-11-07, overriding the bar job 221 registered.** Verbatim: *"Yes, let's
cut it based on evidence and accept the worse match. Increased residuals might be explained by other
factors."* `rcl_mult` 0.16667 (0.003 -> 0.0005 /min) is adopted into the reference configuration.

**What decided it.** Three independent lines, none of them the cohort score. Our 0.003/min is
Hovorka's, carried `[unverified]` in our own `evidence/01` §4.3 directly beside UVA/Padova's 0.0005
with "The two disagree about 6x" written next to it — at G 300 that is 0.67 against 0.11 mg/kg/min.
The field's 440 carbless manual corrections prefer the lower value: live rf2 explains them **+17.9%**
worse (SSE) than Loop's own curve, renal at a sixth **+12.8**, the pair with `sg_g0` 180 **+9.5**,
both sinks removed entirely +3.5, every CI excluding 0. And the force profile across the band.

**What it costs, measured unrefit over three draws (job 221, L 727).** `bg_cv` 34.90 -> 36.70 against
the donors' 34.65; TIR −1.7; score 0.3660 -> 0.3793; TDD worse, as the job predicted from the sink
arithmetic before it ran (+0.90 U/day median). One gain: `meal_d3h` 31.0 -> 32-34 against 38.0, the
tier-1 row L 725 named. **The guard HOLDS and that is the new fact** — t54 0.188 against the donors'
0.190, t70 and lows/day flat, where every previous cut of the restoring force doubled the lows.

**THE REGISTERED BAR FAILED AND THE ADOPTION IS AN OVERRIDE, NOT A PASS.** Job 221 registered, before
any number existed: "mean score level or better, mean tier 1 level or better, TDD not worse by more
than the 1.51 U/day between-draw sd." Score is +0.013 worse, so the arm fails it. Pete overrode it on
soundness, which is his to do and has a precedent in this record — LESSONS 303, where `kappa` took
Best 1981's value on the explicit grounds that a sounder model may match fewer statistics. **Do not
later read this as having met the bar.** The honest statement is: a better-evidenced parameter bought
at a measured cost to the cohort match, with the guard intact.

**PETE'S HYPOTHESIS, REGISTERED SO IT CAN BE TESTED.** "Increased residuals might be explained by
other factors" has a specific mechanism in this record, L 678: the twins' slow disturbance runs
1.15-1.17x the donors' while the total restoring pull is ~1.8x too strong, two errors in opposite
directions that CANCEL on `bg_cv` — which is why `bg_cv` matched at all and why this was invisible.
Cutting renal removes 11.5% of the restoring gain (L 727 measures it there, since the renal cut and
the force cut cost the same +1.8 dispersion), so it un-cancels the pair and `bg_cv` must rise. The
prediction that follows: **if a working load lever ever appears, `bg_cv` here is the first row to
re-measure, and it should come back down without touching renal.** L 681 refuted the only sizing
attempt so far (`unl_mult` 0.70 moves the 2-8 h structure function 0.93-0.98 where the identity needs
0.79, short by 3-7x), so this is open, not solved.

**Two method facts from building it.** (a) **Job 221's arms and rf2 ran DIFFERENT BINARIES** — rf2's
`cohort.json` names the Oct 25 symlink (L 728) and job 221 passes no `--bin`, so `cohort.py` defaulted
to the Oct 29 dev tree; the two differ in size and md5. The comparison is therefore cross-binary, and
it is **demonstrated inert rather than assumed**: `v01018`, the one person of 112 whose glucose never
reaches their own renal threshold, is bit-identical between rf2 and rn1 across the two builds, and all
14 engine commits in that window are opt-in flags or paths additive does not use. A bit-identical
14-day closed-loop trace is a strong instrument; still, **pass `--bin` explicitly on every arm**, and
pin an immutable copy in the run dir rather than inheriting a symlink. Job 230 does both.
(b) **The jobq runs `bash`, one job at a time, oldest mtime first** (`runner.sh`), so `zsh -n` is the
wrong validator for a job script — `$P - <<'PY'` fails `zsh -n` and is fine under bash — and queueing
is non-contending by construction: a job added last waits.

**LANDED AS JOB 230, AND THE REFERENCE IS NOW `kd2` (2026-11-07).** `resid_m` is one constant drift per
person fitted to that donor's level at `rcl` 0.003, so removing a high-side sink raises the level
(bg_mean 151.0 -> 153.2 on draw 1) and the templates had to be refitted. Job 230 ran rf2's own procedure
(L 515, 525; job 134's structure), reusing `rn1`/`rn1_5k` as round 1 since they are already rf2's config
plus the knob on `templates_pilot_resid_rf1.csv`, then two further rounds (`kd1` -> `kd2`), all five new
arms on an immutable binary copy pinned in the run dir. **Gates passed**: all 112 people differ from rf2,
from the unrefit `rn1` and from `kd1`; `rcl_mult=0.16667`, `resid` and the pinned binary verified in every
arm's own `cohort.json`.

**The refit CONVERGED and a fourth round would not pay**: per-person |gap| p50 **4.1 -> 1.9 -> 1.8** mg/dL
with twin-donor rho **0.97 -> 0.98 -> 0.99**, which is at or better than rf2's own refit (L 639's 2.2,
L 667's 1.8-2.0). The reference is the `kd2` arm on `templates_pilot_resid_kd2.csv`; the next round's
output `kd3` exists on disk and is NOT the reference's.

**The refit gave back HALF the cost, and tier 1 came out BETTER.** Score **0.340 / 0.382 / 0.396**, mean
**0.3727** against rf2's **0.3660** and the unrefit `rn1`'s 0.3793 — so the adoption's price is +0.007,
not +0.013. **Tier 1 0.1740 -> 0.1653**, carried by the two activity-response rows (`act_net20` gap
0.227 -> 0.155, `act_net20_hi` 0.162 -> 0.095) and `meal_d3h` (31.67 -> 33.33 against the donors' 38.01),
so the one tier-1 gain job 221 found SURVIVES the refit. **The guard holds and converges on the donors
from the low side**: t54 0.168 -> **0.203** against their **0.190**, lows/day 1.042 -> 1.069 against 1.000,
t70 1.798 -> 1.919 against 1.599. TIR 70.89 -> 70.07 (unrefit it was 69.22, so the refit recovered half of
the −1.7 too); TDD 42.39 -> 42.86 against 38.70, inside the 1.51 U/day draw sd; tier 2 0.472 -> 0.482 and
tier 3 0.477 -> 0.523, the latter mostly small-n Libre 3 cells moving in BOTH directions (`v_skew` +0.51
and `sigma_meas` +0.29 against `acf_min` −0.25, `fast_fall_share` −0.23, `hurst_short` −0.18).

**`bg_cv` LANDED ON L 727'S PRE-REGISTERED 37.28 — and the premise of that arithmetic only partly held, so
read the hit with that attached.** Measured 37.293 / 37.044 / 37.496, mean **37.278**, against the donors'
34.65 and rf2's 34.90. L 727 priced the refit as "bg_cv is `sd / mean` and the refit restores the mean, so
post-refit it is 37.28 before any tail-widening". The number is exact to two decimals; the mechanism is not
what happened. The refit did **not** restore the cohort mean — 153.49 unrefit -> **153.33** refitted, where
the donors are 151.93 — and what moved instead was `resid_m`'s negative tail, p10 **−40.7 -> −43.8**, which
is L 639's tail-widening. So the right reading is: the SIZE was predicted correctly from the force removed,
and the route it took through the fit was the other one of the two L 727 named. Pete's hypothesis above is
unaffected and still the first thing to re-measure here.

**One consequence to carry: the level gap is the same size and the OPPOSITE SIGN.** Per person the fit
converged, but the cohort median `bg_mean` now sits **+1.4 ABOVE** the donors (153.33 against 151.93) where
rf2 sat **1.5 below** (150.45) — scored gap 0.077 -> 0.088, level. Draw 2 is now almost exact (151.49) where
rf2 was 3.7 low, and draws 1 and 3 run +1.6 and +3.0 high. Every L 638-style level correction on a kd2 arm
must therefore use kd2's own pre-edit level, and a candidate that moves the level is being read at a
drifted level of the opposite sign to every figure in the record before today.

**EVERY OTHER NUMBER IN THE OVERLAY, IN MODEL_GUIDE AND IN THESE LESSONS IS STILL rf2's.** Only §10's
scorecard has been regenerated on kd2. A candidate screen already run on rf2 needs no redo and remains
valid against rf2, but it cannot be compared with an arm run on kd2 — the L 679 `rf2e_s` discipline, now
for the body rather than a switch. Say which body a new number is on.

730. **A UNIFORM-REGIME ARM CANNOT PRICE THE REGIME SWITCH, BECAUSE THE DRAWN STRATEGY IS DISCARDED
BEFORE ANYTHING READS IT — and what such a split actually finds is `resid_m`'s tail.** frontier split
job 320's uniform-autobolus control arms (gr2, 112 people, entries on and off) by each person's DRAWN
strategy and found the 51 switched people carrying 51% of the cohort's t<70 and 55% of its t<54 for 46%
of heads, mean t70 +0.65 [−0.81, +2.39], with a LOWER median — reading it as "a few outliers, not a
regime cost across the group". The disposition is right and the reasoning is not available, for three
separate reasons, all measured on the arms already on disk (`runs/2026-11-07-additive-screen/`).
  - **The label is causally inert in that arm.** Verified at the call site in frontier's own frozen copy:
    `person.py:425-431` draws `strategy`, **`:436` overwrites it** under `ADD_STRATEGY`, and its only
    consumers are `loopeval_io.py:138` (`--temp-basal-strategy`) and `:195` (rc_own's GBAF gate), both
    downstream of the override — so the drawn value never reaches the simulation. The draw also runs on
    `np.random.default_rng(seed + 331)`, a fresh stream, so it advances no other trait. The contrast is
    therefore between two DONOR groups, not between a treated and a control one, and it cannot measure
    the switch in either direction. (The draw reproduces exactly from the templates: 51 temp / 61
    autobolus at seed0 1000, v01000 and v01001 both temp.)
  - **And there is no propensity-adjusted read either**, because `auto_day_share` IS the draw's own
    probability and is nearly degenerate on this cohort: median **0.000** among the drawn-temp people
    against **1.000** among the drawn-autobolus (means 0.079 / 0.850). Share and the label are almost the
    same variable, so adjusting for it buys nothing — the switched coefficient is +0.54 ± 1.60 (entries
    on) and +1.10 ± 1.50 (off). A propensity score that separates the groups perfectly leaves no overlap
    to compare inside.
  - **The split's real content is L 684's limit.** t70 on |`resid_m`| gives **+0.118 ± 0.016** points per
    mg/dL/h with entries and +0.107 ± 0.015 without (7+ SE), and with that term in the model the switched
    coefficient is **−0.36 ± 1.31 / +0.29 ± 1.25** — nothing. The large-|`resid_m`| quartile is 26% of
    heads and carries **54-56% of t70 and 67-68% of t54**, MORE concentration than the switched group's
    51-53% / 52-55% for 46% of heads. The three people frontier flagged as the outliers to look at are
    **v01080, v01078, v01018 — all three at `auto_day_share` exactly 0.00 and `resid_m` −135.5 / −37.9 /
    −37.9**, i.e. the drift tail that already owns this body's night lows, not a dosing-regime cost.
  **So no regime limit is written.** The test that would price the switch is PAIRED — the same person
  under the drawn mix and under the forced regime, same binary, same templates, same seeds, read as
  per-person deltas — which is one ~75 s arm with `ADD_STRATEGY` unset and does not exist in that run
  dir. Method, generally: when a switch is applied by overwriting a drawn trait, the drawn trait becomes
  a label on donor composition, and the group means it splits are L 701's pooled ratio again, one level up.
  **PRICED at L 733**: that paired arm ran as job 323, the 61 / 51 gate passed exactly, and the switch is
  worth TIR +2.34 / +2.46 at t70 +0.38 / +0.57 for the 51 switched people — with a dial-adjusted lift of
  +0.8 to +1.7 TIR, so it is not a needs-dial step.

731. **THE TWINS' DAY-TO-DAY MEAL RHYTHM IS WEAK, AND IT SPLITS ~55 / 45 BETWEEN WHAT THE MEAL CLOCK
CANNOT REACH AND THE MEAL CLOCK'S OWN SD — bracketed with no simulation, and `clk_sd_mult` lands to
bracket it properly.** The loopeval peer measured, per person, 2-h clock blocks with each day's mean
removed, habit = the mean of the same block over the previous 1-7 days (>= 3 needed), skill =
Spearman(habit, actual): the twins' carb appearance `ra` on `e1_gr2` after burn-in scores **0.350
[0.189, 0.460]** with daily-shape split-half stability **0.641**, against the donors' real ICE **0.54
[0.41, 0.62]** at stability **0.95** (their generator 0.18). Their number reproduces exactly on their
own script (`~/.loop-eval/runs/2026-11-07-meal-habit/habit_skill.py`).
  - **Their comparison is not like for like, and the correction is worth 36% of the gap.** A donor's ICE
    carries the clock-fixed NON-MEAL structure — dawn, circadian EGP and SI, sleep — that `ra` omits by
    construction, which they flagged as an unknown. Priced on the same 112 people: the whole non-insulin
    MASS FLUX, `ra + egp`, scores **0.419 [0.294, 0.523]** at stability 0.705, and the clock-fixed part
    **`egp` ALONE scores 0.641** at stability **0.892** — above the donors' pooled 0.54 and near their
    0.95. **So this body's non-meal rhythm is not weak at all; the meal part dilutes it** (`ra`'s sd is
    1.06 mg/kg/min against `egp`'s 0.43, so `ra` dominates the sum). Per person `vg` and `resid_m` are
    constants and the metric is rank-based on day-mean-removed blocks, so dividing by `vg` or adding
    `resid_m` cannot move any of these numbers. Exactly like for like would run ice's own yardstick
    estimator over the twins' saved CGM and doses — still owed, and even `ra + egp` does not match the
    meal / non-meal mix WEIGHT, so read 0.419 as a floor on the correction, not as the corrected value.
  - **A hard composition floor: only 55.5% of the twins' carbohydrate grams ride the meal clock at all.**
    Over 112 people x 12 days: main meals 55.5%, snacks 23.9% — an i.i.d. draw over the donor's own
    eating-hour distribution with a Poisson count per day, so no day-to-day habit beyond that
    distribution's concentration — and proactive 13.2% + rescue 7.4% = **20.6% triggered by GLUCOSE**,
    whose own habit skill is **0.052**. Scored on the eating SCHEDULE itself (grams at the event on the
    5-min grid): all 0.313, clocked (meal + snack) 0.324, **meal alone 0.216**, snack alone 0.160,
    glucose 0.052. Main meals alone are the LEAST habitual class, because a 1.0-1.6 h SD against 2-h
    blocks randomises which block a meal lands in.
  - **BRACKETED WITHOUT A SIMULATION, BEHIND A GATE.** Re-placing each person's saved main meals from
    their own `clk_*` template columns at multiplier k — their own ordering clamps and weekend shift
    kept, snacks and the glucose-triggered events left exactly as the arm produced them — gives at
    **k = 1.0** 0.312 / 0.333 / 0.216 for all / clocked / meal against the arm's measured 0.313 / 0.324 /
    0.216, i.e. the resampling reproduces the live arm to 0.001-0.009, **which is the gate**; then
    **k 0.5 -> 0.374, k 0.25 -> 0.411, k 0.0 -> 0.445**, stability 0.676 -> 0.763 -> 0.814 -> 0.866. So a
    PERFECTLY regular meal clock leaves the schedule at 0.445 against the donors' 0.54 and stability at
    0.866 against 0.95, and halving the SD buys about a third of the gap. Direct effect only: the
    resampling cannot carry the feedback, since different meal times mean different glucose and so
    different proactive and rescue events.
  - **The SDs are real, so k 0.5 is a COUNTERFACTUAL and not a correction.** Template medians are
    **1.03 / 1.22 / 1.56 h** for breakfast / lunch / dinner (`clk_{b,l,d}_sd`, n 138-143 of 168) and the
    labeller's ~0.45 h onset noise is ~10% of them in quadrature, leaving 0.93 / 1.13 / 1.49. Label any
    arm that uses the knob accordingly.
  - **`clk_sd_mult` (new, default 1.0 = unchanged; `behavior.py:128`, wired at `world.py:311` through
    `_num`)** multiplies the three within-person meal-clock SDs. At 1.0 the guard skips the arithmetic
    entirely, so no draw and no number on the reference path changes. Realized within-person SD, measured
    straight off `plan_day` with no simulation (13 people, 70 days, weekends dropped): **1.012 / 1.028 /
    1.382 h at 1.0, 0.644 / 0.674 / 0.802 at 0.5, and 0.453 at 0.0 — a FLOOR, which is `weekend_shift`'s
    deterministic +60 min on 2 days of 7** (and the b -> l -> d ordering clamps). So `clk_sd_mult` 0.5
    realizes about 0.64x the spread, not 0.5x; taking the floor out as well means `weekend_shift=0`,
    which is unfaithful, since the donors have their own weekend shift.

732. **THE PEER'S UNANNOUNCED-MEAL YARDSTICK, RE-READ PAIRED AND AGAINST TWIN GROUND TRUTH: ONE ROW IS
BROKEN ON THE DONOR SIDE, TWO ARE NOT DEFECTS AT ALL, AND THE REST ARE ONE DOCUMENTED DEFECT — APPEARANCE
DISPERSION — SEEN FOUR TIMES.** Their detector (`~/.loop-eval/runs/2026-11-07-meal-habit/meal_stats.py`:
background = the day's median ICE, a rise = ICE above background + 40 mg/dL/h for >= 2 steps, a MEAL if
its excess load >= 30 mg/dL, rises within 30 min merged) run identically on donors, their generator and
my arms, reported `e1_gr2` / `e0_gr2` against 151 donors over 28 days. Checks, each cheap, all on data
already on disk:
  - **`tdd` 42.4 against 33.6 was an instrument fault on THEIR side, now FIXED, and the paired excess
    lands on L 598.** Their donors' TDD was **0.891x the templates' own measured donor TDD, per person,
    with rho 0.964 over all 151** — a clean scale shift, not a window or composition difference — where
    the templates' median 38.84 agrees with the scorecard's donor TDD of 38.7. **The cause was NOT the
    trap I named.** I pointed at AGENTS.md's standing one, a basal timeline's NaN rate read as zero
    instead of as scheduled basal; they checked the steps against the raw dose records (18.35 against
    18.43 U/day on one donor) and the pipeline was right. The fault was upstream of the sum: their
    `person_stats` dropped rows with unclean ICE **before** totalling insulin, so those rows' doses
    vanished. **A plausible entry from the trap list is not a diagnosis** — name it as a hypothesis and
    let the owner check their own pipeline, which is what settled it here in one read. Fixed, their
    donors read **37.78 with a per-person ratio to the templates of 0.991 and rho 0.975**, and the paired
    twin-minus-own-donor excess is **+1.36 median / +1.96 mean +- 0.98 U/day** (their bootstrap: +1.96
    +- 0.94), against **+0.79 median / +1.15 mean** on the templates' own TDD — the residual difference
    being the 28-day window, which runs 0.50 U/day under the templates' full-record value over the drawn
    donors. So this is a THIRD instrument landing on L 598's paired **+1.40 / +1.40 / +1.67 U/day**, and
    the limit is confirmed, not reduced. **Quote the median and the mean separately**: they differ by
    0.6 U/day here because the mean is pulled by the high-TDD tail, and L 598's figures are medians.
  - **"Habit beyond chance" has NO paired deficit: `habitual_excess` −0.0132 +- 0.0176, with 46% of twins
    above their own donor** (n 98). The published 0.098 against 0.133 is composition. `noshow_vs_chance`
    is +0.0221 +- 0.0161, i.e. level. So the twins DO put their load at habitual clock times as often as
    their donors do — which is consistent with L 731, since `habitual_excess` uses a +-60 min window and
    the twins' meal-clock SD is ~1.0-1.6 h.
  - **`habit_skill` IS real: −0.0994 +- 0.0260 paired (n 81), and matching donors on detected meals per
    day makes it WORSE (−0.136), so it is not an event-count artefact.** Their read of my arms, 0.442,
    lands on the 0.419 L 731 predicted for the full non-insulin flux against `ra`'s 0.350 — an
    independent confirmation of that composition correction on their own instrument. This is the row
    `clk_sd_mult` brackets.
  - **`stack_frac` and `load_day_cv` are mostly the DETECTOR and the event count, and twin ground truth
    runs the OTHER WAY.** Among donors rho(`meals_day`, `stack_frac`) = **+0.777** (quartile medians
    0.302 / 0.356 / 0.442 / 0.500), so with the twins finding 4.30 meal-sized events a day against the
    donors' 4.75-4.82, fewer consecutive pairs can fall inside 3 h by arithmetic alone: donors restricted
    to the twins' own `meals_day` IQR read **0.340 against the twins' 0.303, a gap of −0.038 rather than
    −0.109**, and `load_med`'s +5.5 gap vanishes entirely (108.5 against 107.5). Same for the day-level
    row (rho −0.345): matched, **+0.055 rather than +0.083**. And on the twins' own truth, **the share of
    consecutive eating events within 3 h is 0.527 at >= 10 g and 0.644 over all events, against the
    donors' DETECTED 0.412**, while **the TRUE daily carbohydrate CV is 0.200 on grams and 0.212 on the
    appearance integral, BELOW the donors' detected 0.240** — `intake_cv` 0.22 (Tarasuk & Beaton 1992)
    doing exactly what it was set to. So the body eats more stacked and more regularly day to day than
    the detector reports; the censoring is what differs.
  - **The one upstream quantity is appearance dispersion, and THEIR OWN ROWS MEASURE IT**: `dur_min` 90
    against 80 and `peak_min` 35 against 30, which is L 625/626's `pulse_dur_h` 1.876 against 1.577
    (+19%) and `pulse_peak_per_g` ~10% low. A flatter pulse of the same grams clears a fixed
    +40 mg/dL/h bar less often and for less time, so small events fall under load 30 and close pairs
    merge — which lowers `meals_day` and `stack_frac`, raises `load_med` and `load_day_cv`, all four
    observed.
  - **TESTED within the model on `ge_order` 3, their detector and their own `add()` reader, rf2 against
    go3** (same binary, same templates, same seeds; go3 carries `ge_order=3` in its `cohort.json` and
    differs from rf2 bitwise on `truth.bg` for all 112). **Gate: rf2 read this way reproduces their
    `e1_gr2` numbers across a different binary AND controller** — `meals_day` 4.333 / 4.303,
    `stack_frac` 0.320 / 0.303, `load_day_cv` 0.326 / 0.323, `load_med` 104.3 / 107.5, `onset_rate` 66.5 /
    67.4, `habit_skill` 0.443 / 0.442 — so these rows are BODY properties, not gr2's. Paired go3 − rf2:
    **`meals_day` +0.191 +- 0.056, `stack_frac` +0.021 +- 0.008, `load_day_cv` −0.022 +- 0.009, and
    `onset_rate` +11.52 +- 1.41, which takes 66.5 to 79.9 against the donors' 78.0-79.0 and CLOSES that
    row** — the right direction on four rows at once, 19-35% of the three count-driven ones and all of
    the onset one, with `load_med` +12.3 going the wrong way and `habit_skill` flat at +0.005, as it
    must be. The onset result is L 704's finding on a third instrument: appearance shape is the only
    lever that moves this body's post-entry rate. **And `ge_order` 3 is already rejected** on TIR −3.7,
    t180 +2.3, t54 0.124 -> 0.294 against the donors' 0.190 and a more damped change response (L 696,
    702), so the lever that moves their rows is the one Pete's `ge_order` trade is about. Nothing else
    named reaches the remaining 65-80%.
  - **Method, and a gate that saved a wrong answer: `(ra + egp) / vg * 60` is a sound ICE analogue for a
    RANK-BASED, day-mean-removed metric and useless for an ABSOLUTE-THRESHOLD detector.** It reproduces
    the habit skill (0.419) and fails the detector outright — `load_med` 502 against 107.5, `dur_min` 345
    against 90, `stack_frac` 0.000, `continue_frac` 0.984 — because a real ICE has the insulin-mediated
    disposal subtracted and so returns to a baseline, while the mass-flux sum never does. Run the
    instrument's own reader (here their `add()`, `trace.json`'s `candidateICE * 12`) whenever a statistic
    has a dimensional threshold in it, and gate every proxy against a published number before reading a
    difference from it.

733. **THE REGIME SWITCH IS NOW PRICED, THE GATE L 730 SPECIFIED PASSED EXACTLY, AND IT IS NOT A
NEEDS-DIAL STEP IN DISGUISE — it carries a dial-adjusted lift of +0.8 to +1.7 TIR.** Job 323 (frontier's,
rf2 body, frozen copy, engine `03e0ce3`, gr2 controller) ran the paired arm L 730 asked for: the same
people under the drawn mix and under `ADD_STRATEGY=autobolus`. **The free exact gate passed on both
arms — 61 of 61 drawn-autobolus people bit-identical on `truth.bg` and 51 of 51 drawn-temp different**,
which is the partition reproduced from the templates in L 730, with the one rc_own GBAF collision person
(i010 = v01067, drawn autobolus at share 1.0) on the untouched side as predicted.
  - **The price, forced autobolus minus each person's own temp basal over the 51 switched people** (their
    means, 95% CI): entries ON, TIR **+2.34 [+1.62, +3.05]**, t70 **+0.38 [+0.17, +0.61]**, t54 **+0.095
    [+0.010, +0.218]**, TDD +3.06 U/day, mean glucose −5.1; entries OFF, TIR **+2.46 [+1.43, +3.41]**,
    t70 **+0.57 [+0.31, +0.85]**, t54 **+0.118 [+0.047, +0.200]**, TDD +4.18 U/day, mean −5.7. So the
    switch buys time in range and costs low time, which by AGENTS.md is not a win on its own.
  - **BUT IT IS NOT JUST MORE INSULIN, and the peer's "about what a needs-dial step costs" is too
    pessimistic.** The screen carries the gr2 needs dial on the same arms (`e{0,1}_gr2_n085` ... `n130`),
    so the `dial_lift` construction this role's overlay already prescribes can be run on the SAME 51
    people, who stay on temp basal in every dial arm while the dial scales basal / ISF / CR together.
    Interpolated to the switch's own low-side cost: at matched **t70** the dial gives **+0.67 TIR
    (entries on) and +1.69 (off)** against the switch's +2.34 / +2.46, so the switch leads by **+1.67 and
    +0.77 TIR**; at matched **t54** the dial gives **+0.93 and +1.39**, so it leads by **+1.41 and
    +1.07**. Two independent guard matchings agree in sign and rough size, and the switch's own t54 at
    matched t70 is a little worse on e1 (0.095 against 0.053) and a little better on e0 (0.118 against
    0.132), so there is no consistent extra severe-low cost. **Automatic bolusing is therefore a genuinely
    more efficient delivery of the same extra insulin for these people, not a dial step.** Read that as
    a statement about this BODY and this controller, with L 680's 0.63 glucose-per-delivered-unit caveat
    attached: ranking is supported, magnitude is a lower bound.
  - **The correction factor the `strategy_ab` warning needed.** Only the 51 drawn-temp people move, so
    forcing the whole cohort to one regime shifts the COHORT by **TIR +1.07 / +1.12, t70 +0.17 / +0.26,
    t54 +0.043 / +0.054 and TDD +1.39 / +1.90 U/day** (entries on / off, the paired means x 51/112).
    Subtract that before reading a `--enable strategy_ab` arm against the reference's own numbers; it does
    NOT make the arm comparable, since the switched people are a selected 46% of the cohort, but it sizes
    the offset instead of leaving it unquantified.
  - **And the unannounced-load lead of L 603 IS implicated in the no-entry disagreement, surviving the
    level correction.** Their second arm: at `unl_mult` 0.85 with no entries, their candidate's lift over
    its own u85 dial falls to **+0.61 [−0.11, +1.49]** (tailored +0.28) from **+1.94 / +1.23** at
    `unl_mult` 1.0, most of the way to the generator's +0.56. L 638's trap says to check the level first,
    and it does not explain this: their arm's mean glucose 146.5 against my own no-entry control's 155.3
    is a ratio of 0.943, which moves a +1.94 lift to about +1.83, not to +0.61. Their caveat stands and I
    endorse it — the lift is span-normalised to its own dial and the u85 dial spans only ~4 TIR points, so
    the x0.85 and x1.20 dial extensions are needed before calling it closed.
  - **REDONE EXACTLY on the u85 CONTROL's own level, and the caveat is now smaller than either of us
    thought.** With their u85 control at 148.92 against `e0_gr2`'s 155.27, the level-only ratio is
    **0.9591**, so +1.94 becomes **+1.861** and the tailored +1.23 becomes **+1.180**, against observed
    +0.61 / +0.28 — the level carries 0.08 of a 1.33-point drop, 6%. **Both lifts reproduce from the
    screen's own `outcomes.csv` to two decimals** (+1.94 and +0.61 by plain interpolation of each dial),
    and **both candidates sit INSIDE their own dial's t70 range** — the u85 candidate at t70 3.112
    between `n105` 3.069 and `n110` 3.258 — so neither lift is an extrapolation, which was the sharpest
    version of the 3-point-dial worry. What the narrow dial does do is flatten it: slope dTIR/dt70 is
    **3.36-3.47 on the u85 dial against 4.21-4.44 on the 1.0 dial** (locally 3.39 against 4.29 at each
    candidate's own position), and a flatter dial credits the DIAL less TIR as t70 rises, so for a
    candidate above its dial's base it **inflates** the u85 lift. Both plausible span effects therefore
    push the same way, and the drop from +1.94 to +0.61 is if anything understated. Job 326's x0.85 /
    x1.20 extension is a confirmation step, not a risk to the conclusion.
  - **New measurement for this role, which the record did not have: `unl_mult` 0.85 with ANNOUNCEMENTS
    OFF, paired over 112 people** (`u85_gr2` minus `e0_gr2`, unrefit): mean glucose **−6.35 +- 0.41**
    mg/dL, TIR **+3.70 +- 0.32**, t70 **+0.26 +- 0.10**, t54 +0.027 +- 0.031, TDD **−2.49 +- 0.21**
    U/day. Two things follow. **The level sensitivity to unlogged load is about 2x larger with
    announcements off** — L 604's 30% cut moved the level ~6 mg/dL with entries on, and 15% moves it 6.35
    here — which makes sense, since without entries Loop does not dose for the load in advance so glucose
    carries more of it, and TDD scales the same way (−2.49 for 15% against L 604's ~30% for twice the
    cut). **And the cut is not a free TIR gain even here**: t70 goes UP +0.26, so it buys range and costs
    low time, and the arm is unrefit, so L 604 / 597 say the `resid_m` refit hands the level and the TDD
    back. Do not read `u85_gr2`'s absolute TIR of 72.46 against the reference.

734. **THE CURRENT REFERENCE'S CHANGE RESPONSE, MEASURED AT LAST, AND IT LANDS t70 ON THE FIELD — THE
   FIRST TIME ANY ARM HAS DONE THAT WITHOUT THE LOW-SIDE CATASTROPHE.** `kd2` became the reference on
   2026-11-07 and every change-response figure on record was still rf2's. Job 469 ran the renal cut on the
   e pool's 588 events against `dye2`, job 203's matched day-ON control, on one frozen tree (frozen655,
   which HAS the knob), one pinned binary and the same per-event seeds; gates passed (enable diff exactly
   `rcl_mult`, 120 of 120 events differing). It is the cut UNREFIT on purpose: the kd2 `resid_m` refit
   exists only for the PILOT templates and the e pool has its own (er3u), so this is the force cut alone,
   which is also what job 221's cohort arms were.

   | row | dye2 | rcl1e | level-only expectation | field |
   |---|---|---|---|---|
   | mean | 1.37 | 1.32 | 1.35 | 1.0 |
   | tir | 1.33 | 1.36 | 1.30 | 1.0 |
   | t70 | 1.26 | **0.98** | 1.24 | 1.0 |
   | t54 | 0.81 | 0.75 | 0.80 | 1.0 |

   **Read row by row, because the identity predicts they move together and they do not.** The MEAN gain is
   mostly its own +2.6 mg/dL level drift — observed 1.32 against a level-only 1.35, so the form carries
   only 1.35 -> 1.32. TIR gets slightly WORSE than even its level expectation (1.30 against an observed
   1.36). **t70 is the whole result: 1.26 -> 0.98 against a level-only 1.24, so the form carries
   1.24 -> 0.98** and the twins' low-side response to a settings edit now sits on the field
   (1.02 [0.53, 1.57] on the plain scorer, so best measured, not established — L 611's limit, which more
   draws cannot narrow). Per-person ranking of the mean response improves too, rho +0.30 -> +0.34.

   **WHY, and it is a structural claim with consequences.** The renal term acts ONLY above the person's
   renal threshold. Cutting it raises the insulin-mediated share of disposal (`flux`, the numerator of
   L 678's `R = flux / lam`) at the operating point while leaving the restoring gain BELOW the threshold
   untouched. So it buys response where L 678 says response must be bought, and it does not weaken the
   defense in the range where lows happen. **That explains what job 221 recorded and could not account
   for** — the guard HELD for this cut (t54 0.188 against the donors' 0.190, t70 and lows/day flat) where
   every other force cut doubled the lows — and it predicts precisely what job 469 found: the gain lands
   on the low-side ROW, not spread across rows.

   **So L 727's closure is about COST, not benefit.** "Four shapes, all on the same line" is true of the
   dispersion price, which tracks total `lam` removed whatever supplies it. The BENEFIT side was never
   measured for any of the four; it is now measured for one, and it is NOT proportional to total force
   removed — it is localised to the glucose range the cut sits in. The cost/benefit ratio therefore CAN
   differ between shapes of equal cost, which reopens one specific thing and nothing else:
   **`sg_g0` 180 with `sg_km` 63.2 has the same high-range property (guard held, t54 0.178, L 727) and its
   change response has never been measured.** That is the next arm. Do not read this as reopening
   low-range force cuts, whose low-side cost is measured and large.
   (`rcl1e`, job 469, `runs/2026-10-31-additive-gesplit/score_rcl1e_lvl.log`.)

735. **THE `resid_m` REFIT COVERS ITS DONORS BY LOTTERY, AND ITS CONVERGENCE HAS ALWAYS BEEN READ IN
   SAMPLE.** `resid_m` is fitted per DONOR. L 525's standing procedure is "three level rounds on two
   draws", and job 230 followed it: `lvl <in> <out> $R/<arm> $R/<arm>_5k` at every round, draws 1000 and
   5000 only. Donors are drawn WITH REPLACEMENT, so two draws of 112 from 168 donors cover an expected
   `168*(1 - e^(-224/168))` = **123.7**; all three refit logs say **`twins 121`**. **47 donors (28%) never
   moved from their pre-renal value**, which is what the procedure must leave, not an accident of these
   seeds: a fresh draw is then ~26.4% unfitted and the three held-out draws measure 26.8 / 30.4 / 28.6%.
   On draw 3 those people run **+7.23 mg/dL above their own donors** against +1.95 for the covered group.

   And the published convergence — "|gap| p50 4.1 -> 1.9 -> 1.8, twin-donor rho 0.97 -> 0.98 -> 0.99, so a
   fourth round would not pay" (L 729) — is measured over those same 121 donors on the two draws they were
   fitted on. **It is an in-sample reading carried in the overlay as a model property**, L 666's drift
   again. Out of sample the level is not held, and not only for kd2: rf2's own paired per-person level
   deviation runs +0.32 / +0.82 / +3.59 on draws 9000 / 13000 / 17000 among covered people.

   **The fix is already in the code and already in this record.** `cohort.py` honours `tmpl_cycle` — twin
   *i* takes template row `seed mod len(T)` — added at L 531 for exactly this ("so a fitting round covers
   every donor once"). One 168-person cycle arm covers every donor; two at seed0 0 and 168 give two
   instances of every donor, strictly better coverage than today's 1.85 instances of 72% of them. Adding
   random draws does not substitute: five draws still leave 3.6% uncovered. **Fit the level rounds with
   `tmpl_cycle`, and read convergence on a draw the fit never saw.**

736. **kd2 IS WORSE THAN rf2 PER PERSON ON THE LEVEL AND ONLY ON THE LEVEL — AND MY OWN THREE-DRAW READ
   OVERSTATED IT.** Five draws (1000 / 5000 / 9000 / 13000 / 17000), restricted to the 78–112 refit-covered
   people per draw, kd2 minus rf2 on the paired median deviation from each twin's own donor:

   | row | mean | SE | t | verdict |
   |---|---|---|---|---|
   | bg_mean | **+1.305** | 0.299 | 4.37 | **ESTABLISHED, same sign on all five draws** |
   | t70 | +0.098 | 0.045 | 2.17 | marginal, kd2 worse |
   | tdd | −0.221 | 0.110 | −2.01 | marginal, kd2 **better** |
   | tir | −0.842 | 0.488 | −1.73 | not established |
   | t54 | −0.001 | 0.004 | −0.32 | nothing |
   | SUM\|dev\| | +1.444 | 0.863 | 1.67 | **not established** |

   So the adoption carries a consistent **+1.31 ± 0.30 mg/dL per-person level cost** that the refit did not
   remove, and the composite SUM|dev| difference is not established. **On three draws I read that composite
   as "+51% worse" and that was wrong** — draws 1 and 2 are in-sample for both references and draw 3 is one
   of the two worst, so the three-draw set is not a sample of anything. Quote the bg_mean row, which is
   clean and consistent; do not quote the composite. None of this revisits the adoption: Pete took kd2 on
   evidence, "accept the worse match" (L 729). It prices a cost that was not on the table.

737. **THE PAIRED PER-PERSON INSTRUMENT NEEDS FIVE DRAWS, AND L 610 OVERSTATES WHAT IT REMOVES.** rf2's own
   SUM|dev| over five draws, covered people only, is **2.47 / 2.57 / 3.04 / 7.10 / 9.85** — a four-fold
   range — because the instrument is dominated by how well a per-donor fitted constant transfers to an
   unseen draw of that donor's other traits. A one- or three-draw read of it cannot carry a verdict, which
   is L 567 / L 609's rule for the cohort rows now shown to apply here too and never before applied.
   And "paired per-person differences remove the trait-draw variance entirely" (L 610) is too strong:
   measured over five draws, the paired TIR deviation's between-draw sd is **1.69 (rf2) / 1.81 (kd2)**
   against the cohort TIR's 2.19 — a 17–23% reduction, not elimination.

738. **The two builds in the record are BIT-IDENTICAL for this workload, so L 728's cross-binary worry is
   settled for the kd2 comparison — and I reproduced L 609's own glob trap in a gate written to catch
   exactly this class of thing.** `rf2_13k` / `rf2_17k` (Oct-25 symlink build) against new `rf2b_13k` /
   `rf2b_17k` (loop-eval-renal), same seeds, same rf1 templates, same config: every paired row agrees to
   the third decimal and all 112 `truth.bg` series match, on two draws. Job 230 claimed inertness from ONE
   person who never reaches their renal threshold; it is now 224 people over two draws, so the
   kd2-against-rf2 comparison is NOT confounded by the build. Against that: job 470's own no-op gate
   globbed **`v0*`**, which cannot match `v13000` — the trap L 609 records verbatim ("`lvl_resid.py` /
   `tdd_isf.py` glob `v0*`, which misses seeds >= 10000 entirely") — so it printed "differ 0 of 0 ->
   NO-OP" and FAILED the gates on four arms that were in fact fine. Re-run with `v*`: 112 of 112 differ,
   PASS. `sim_stats.csv` is written from a `v*` glob, so no number was affected. **A gate that greps for a
   known trap must not itself contain it: glob `v*`, never `v0*`, anywhere a seed can reach five digits.**

739. **L 734's MECHANISM SURVIVES IN DIRECTION AND FAILS AS A MAGNITUDE LAW, AND THE PAIR REVERSES
   OUTRIGHT — so do not build a force-cut arithmetic on the change half.** Job 471, the two
   high-breakpoint arms on the e pool's 588 natural-experiment events against the matched `dye2`
   control (`dye2` = the reference's own configuration before the renal cut, `day` ON, L 702).
   Response ratio = the twins' median response to a settings edit over the field's, so 1.0 is the
   field and above 1.0 is under-response. Gates passed: each arm's `enable` differs from the
   control's by exactly the intended keys, and 120 of 120 sampled events differ bitwise, so no arm
   is a silent no-op.

   | arm | high-range force cut | mean | TIR | t70 | t54 | own pre-edit level |
   |---|---|---|---|---|---|---|
   | `dye2` control | — | 1.39 | 1.35 | **1.24** | 0.79 | 145.3 |
   | `rcl1e` renal 1/6 (= kd2) | 11.5% | 1.33 | 1.37 | **0.97** | 0.74 | 147.9 |
   | `sgb1e` `sg_g0` 180 | 14.0% | 1.34 | 1.40 | **1.07** | 0.60 | 148.4 |
   | `pr1e` both | ~23.9% | **1.16** | 1.31 | **1.33** | 0.94 | 150.3 |

   (Level-adjusted, i.e. each arm's own pre-edit glucose level divided out per L 638; raw t70 is
   1.26 / 0.98 / 1.10 / 1.36.) **The registered ordering was t70 1.26 > 0.98 > ~0.88 [0.80, 0.95] >
   ~0.70 [0.60, 0.80] and it FAILED on both new arms.** Three separate readings:

   - **The direction claim survives.** The registered falsifier was `sgb1e`'s t70 landing within
     ±0.05 of the control's 1.26; it came in at 1.10 raw, 0.16 away, so **the falsifier did not fire
     and L 734's mechanism is NOT renal-specific**. Cutting the restoring force only above the band
     where lows happen moves the t70 response toward the field whichever term supplies the cut.
   - **The magnitude claim fails.** `sgb1e` removes 1.22x the force renal does and delivers 0.4x the
     t70 gain (1.24 -> 1.07 against 1.24 -> 0.97). So the t70 response is not a function of
     dwell-weighted force removed, and L 734's structural account cannot be turned into an exchange
     rate. What differs between the two terms is WHERE in the high range they bite: renal is zero
     below the person's own threshold and linear above it, while `sg_g0` 180 saturates the existing
     linear term progressively (0.78 of the force at 236 mg/dL, 0.57 at 300, L 726), so it cuts
     hardest at the very top where there is least dwell.
   - **The pair does not compose — it REVERSES.** At ~23.9% of the force removed `pr1e`'s t70
     response is 1.33, WORSE than the control's 1.24 and worse than either arm alone, against an
     additive prediction of ~0.70. Its other rows move the opposite way: the mean response is the
     best of any arm (1.16 against 1.39) and t54 the closest to the field (0.94 against 0.79).

   **Read the pair's t70 with L 682 attached, not as a clean form effect.** `pr1e` drifts its own
   pre-edit level +5.0 mg/dL, the largest of the four, and L 682 establishes that for a
   force-CUTTING arm the level correction `ratio_ref x (level_ref/level_arm)` and the mechanism are
   not separable, because that correction is derived for a fixed force. On top of that t70 is a
   threshold-crossing statistic, so a level shift moves the density at the threshold in a way no
   proportional correction captures (L 671 measured the same effect for CGM width). So the honest
   statement is that the composition fails and this instrument cannot say why. **Nothing
   operational hangs on it**: `sg_g0` 180 was already closed on dispersion at L 727 (bg_cv +1.91
   against a registered "within ~1 point") and is not adopted, and the pair was never a candidate.
   What job 471 buys is a bound on L 734 — quote it as a direction, never as a quantity.

740. **THE REFIT COVERAGE DEFECT IS CONFIRMED AND THE FIX AS RUN IS DECLINED: full coverage closes the
   level and pays for it on the low side, which is the guard.** Job 472, two `tmpl_cycle` refit
   rounds from kd2's templates (`cyA0`/`cyA1` at seed0 0 and 168, n 168, so every donor gets exactly
   two instances) then five held-out random draws `cy2` at seed0 1000 / 5000 / 9000 / 13000 / 17000.

   **L 735's diagnosis is right, and every registered level gate passed.** Coverage 168 of 168
   donors fitted against kd2's 121, with both refit logs now reading `twins 168`. Of the five draws'
   per-person level deviations (median over people of twin bg_mean minus its own donor's, mg/dL),
   the two worst at least halved as registered: draw 13000 **+3.896 -> +0.990** (bar <= +2.0) and
   draw 17000 **+8.918 -> +3.788** (bar <= +4.5). The five-draw mean of SUM|median(twin - own donor)|
   over TIR, bg_mean, t70, t54 and TDD fell **8.434 -> 5.582** (bar <= 6.0). Per draw the bg_mean
   deviation moved −2.183 / −1.330 / −4.329 / −2.906 / −5.130, mean **−3.176 with SE 0.693**, so the
   level effect is established and the falsifier — "if 13000 and 17000 do not improve, the uncovered
   donors were not the cause" — did not fire.

   **And `cy2` is not adoptable, on the row the cohort reference is not allowed to lose.** Over the
   three scored draws, against kd2 on the same seeds:

   | row | donors | kd2 | cy2 | delta (mean, SE over 3 draws) |
   |---|---|---|---|---|
   | t70 | 1.599 | 2.075 / 2.028 / 1.655 | 2.720 / 2.469 / 2.349 | **+0.593 (0.079)** |
   | lows per day | 1.000 | 1.000 / 1.208 / 1.000 | 1.417 / 1.333 / 1.458 | **+0.333 (0.105)** |
   | t54 | 0.190 | 0.219 / 0.240 / 0.150 | 0.243 / 0.236 / 0.291 | +0.054 (0.045) |
   | bg_mean | 151.929 | 153.570 / 151.489 / 154.932 | 150.562 / 149.700 / 147.827 | −3.967 |
   | TIR | 71.882 | 71.008 / 71.042 / 68.147 | 70.319 / 71.013 / 70.201 | +0.445 |

   t70 and lows per day have the same sign on all three draws and both move AWAY from the donors;
   t70's +0.593 is 1.7x its own between-draw sd of 0.358 (L 609), so it clears the n = 3 bar L 602
   sets. t54 does not and should be quoted as not established. **The cohort level also overshoots in
   the opposite direction**: kd2's median twin sat +1.4 mg/dL above the donors' 151.93 and cy2's sits
   −2.5 below, so the per-person deviation improved while the cohort median crossed the target.

   **The mechanism is explicit in the templates.** `resid_m`, the one constant drift per person the
   refit fits, went from mean **−10.075 to −17.245** mg/dL/h with p10/p50/p90 **[−44.2, 0.0, 10.9] ->
   [−62.4, −13.4, 22.3]** — a cohort-wide addition of 7.2 mg/dL/h of downward sink, and the median
   person moved off zero for the first time. L 684 is the rest: a negative drift can only be opposed
   by WITHHOLDING insulin and that saturates, so extra sink lands in low time. This is L 639's
   finding from the other side — there the fit paid for a lost restoring force with constant drift
   and doubled the lows; here it pays for a coverage gap and costs 0.59 t70 points.

   **The score half of this job is NOT readable and the fault is mine**: my `run()` called `cohort`
   and `validate` only, so `life_stats.csv` is absent on every `cy2` arm and `score.py` scored 37
   rows instead of 51 — LESSONS 693's reduced-row-set trap, which that lesson records as having
   reversed an arm's score sign once. On the 37-row set cy2 reads 0.325 / 0.338 / 0.365 against kd2's
   0.279 / 0.303 / 0.310 with tier 1 much worse; **do not quote those**. The backfill is
   post-processing only, no re-simulation, and runs as job 473(A). The level and guard rows above are
   unaffected, because they are read from `sim_stats.csv` and `twin.csv` rather than from the scored
   row set.

741. **THE LEVEL REFIT'S TARGET IS NOISE-DOMINATED — reliability 0.586 — AND EVERY REFIT IN THIS
   LINEAGE HAS RUN A GAIN OF 1.20 AGAINST IT, ROUGHLY TWICE THE SHRINKAGE-OPTIMAL VALUE.** This is
   the cause of job 472's overshoot, it was measured for free off two arms already on disk, and it
   is a standing property of the procedure rather than one job's tuning accident.

   The two `tmpl_cycle` arms give every donor two instances that differ only in the trait draw, so
   the per-donor level gap can be decomposed with no new compute. Over 168 donors, with the gap
   defined as a twin's own bg_mean minus its donor's: the **per-instance** deviation has sd **19.97
   mg/dL**, the **two-instance mean** has sd **21.96**, so the trait-noise variance is
   `var(difference)/2` and the template-error (signal) sd is **16.81**. The reliability of the
   quantity `lvl_resid.py` actually fits — the two-instance mean — is therefore
   `signal / (signal + noise/2)` = **0.586**. Job 230 (which built kd2) and job 472 both exported
   **`LVL_GAIN=1.20`**, rf2's inherited setting from job 134. So each round applies more than twice
   the correction the evidence in its own target supports, and 41% of what it corrects is trait
   noise.

   **Directly demonstrated, both coverage groups crossed zero.** Splitting the per-person bg_mean
   deviation over draws 1-3 by whether the donor's `resid_m` had ever been refitted at the renal
   value (121 had, 47 had not):

   | group | kd2 | cy2 | `resid_m` mean shift |
   |---|---|---|---|
   | previously fitted (121) | **+0.74** | **−1.08** | −13.989 -> −19.658 (−5.669) |
   | previously UNfitted (47) | **+7.23** | **−4.23** | 0.000 -> −11.033 (−11.033) |

   The 47 reproduce L 735's +7.23 exactly and then land at −4.23, so |error| fell only 42% where a
   correctly damped fit lands near zero. And the cost is not confined to them: the previously-fitted
   121 were pulled a further 5.67 mg/dL/h of sink for no good reason, and their t70 deviation rose
   +0.33 against the 47's +0.41 — **the lows are the cohort-wide noise-fitting, not the newly
   covered donors**.

   **Three consequences for the record.** (1) kd2's apparent convergence to |gap| p50 **1.8** mg/dL
   with twin-donor rho 0.99 is a fit to trait noise on the 121 donors it could see; measured on fresh
   instances of all 168 the same templates read **13.1** at rho 0.67, worse than job 230's own first
   round, and two rounds at gain 1.2 reach 3.2 / 0.93. (2) There is a floor no refit can beat: the
   median |single-instance deviation| is **14.66 mg/dL**, so a fresh draw's per-person level will
   never read better than about that, which is L 737's four-fold range on the paired instrument seen
   from its source. (3) The gain should be set to the measured reliability, and more instances per
   donor raise it — `signal/(signal + noise/k)` is 0.586 at k = 2, **0.74 at k = 4**, 0.81 at k = 6.
   **Run the level rounds at a gain near the reliability of their own target, with at least four
   instances per donor, and never read convergence on the draws the round was fitted on.** Job 473(B)
   tests exactly this — gain 0.60, four instances per round — with the previously-unfitted 47's
   deviation landing in [0.0, +2.5] as the discriminating gate and the registered falsifier that if
   the t70 cost survives the damping then the low side is the honest price of full coverage and kd2
   stays.

742. **DAMPING THE REFIT GAIN TO THE MEASURED RELIABILITY CONFIRMS L 741 AND PRODUCES A REFERENCE
   CANDIDATE — but it also shows the level and the low side are traded by `resid_m`'s MAGNITUDE, so
   this defect is not fully fixable by a better fit.** Job 473(B): the same two `tmpl_cycle` rounds
   from kd2's templates at **`LVL_GAIN=0.60`** instead of 1.20, with **four** instances per donor per
   round instead of two (which raises the round's own target reliability from 0.586 to 0.74), then
   the same five held-out draws as `cz2`.

   **The diagnosis is confirmed and the registered falsifier did not fire.** The falsifier was "if
   cz2's t70 cost is still >= +0.45, the low side is the price of ANY full-coverage refit and L 735's
   fix is unadoptable as a class". Over three draws t70 went **+0.200** against cy2's +0.593 and lows
   per day **+0.140** against +0.333, both inside the registered bars (one between-draw sd: 0.36 and
   0.19), so **two thirds of cy2's low-side cost was the over-correction, exactly as L 741 said.**
   `resid_m`'s cohort mean is −14.469 against cy2's −17.245 and kd2's −10.075.

   | quantity | kd2 (reference) | cy2 (gain 1.20) | cz2 (gain 0.60, k = 4) |
   |---|---|---|---|
   | previously-UNfitted 47, level deviation | **+7.23** | −4.23 | **−1.34** |
   | previously-fitted 121, level deviation | +0.74 | −1.08 | **+0.30** |
   | t70 delta over 3 draws | — | +0.593 | **+0.200** |
   | lows/day delta over 3 draws | — | +0.333 | **+0.140** |
   | five-draw paired SUM|dev| | 8.434 | **5.582** | 6.541 |
   | five-draw mean score | **0.3828** | 0.4150 | **0.3824** |
   | five-draw mean tier 1 | **0.2006** | 0.2884 | 0.2054 |

   **TWO REGISTERED GATES FAILED AND I AM NOT RE-READING EITHER AS PASSED.** (i) The discriminating
   gate was the 47's deviation landing in **[0.0, +2.5]** — "closed but NOT crossed" — and it came in
   at **−1.34**, so it crossed. (ii) The five-draw paired SUM|dev| bar was **<= 6.5** and it came in
   at **6.541**, over by 0.041. **The method lesson is in (i): a magnitude prediction and a sign
   condition are different claims, and I bolted the second onto the first.** My derivation was that
   two rounds close `1 - (1-0.586)^2` = 83% of the true level error, and that landed — 7.23 to 1.34 is
   **81% closed** — but nothing in it implies the approach is one-sided, because the conversion from a
   level gap in mg/dL to a `resid_m` change in mg/dL/h is not exact. Written as `|dev| <= 2.5` the gate
   would have passed with room. **Derive the bar from the arithmetic you actually did, and do not add
   a direction the derivation does not contain.**

   **THE UNIFYING READ, which is the part that matters beyond this job: the level and the low side are
   two ends of `resid_m`'s size.** Both arms' t70 cost tracks the sink the fit added — cy2 added 7.17
   mg/dL/h of cohort-mean drift for +0.593 t70, cz2 added 4.39 for +0.200 — same sign and the same
   order as L 684's cross-sectional gradient of +0.118 t70 points per mg/dL/h of |`resid_m`| (two
   points cannot establish a rate, so quote the direction, not a coefficient). So a constant drift
   cannot hold a donor's level without buying low time, and **L 735's defect is only partly a fit
   defect: the rest of it is structural to using a constant as the level holder.** That is L 642's
   closing sentence reached from the level side — "the only live direction left is outside this
   component: holding the donor's level with something glucose-dependent instead of `resid_m`'s
   constant" — and L 684's tension restated: such a holder would raise `lam` and damp the change
   response further (L 678's identity), so the escape is needing LESS residual, not a better form for
   it.

   **Disposition: `cz2` is a reference CANDIDATE and the decision is Pete's, not mine.** For it: the
   weighted score is level (0.3824 against 0.3828, a twentieth of the 0.01 floor), the paired
   per-person instrument improves 8.434 -> 6.541, and it removes two named defects — 28% of donors
   carrying a level never fitted at the current renal value, and a fit gain twice what its own target
   supports. Against it: tier 1 is +0.005 worse (half the floor, so effectively level, but the bar
   job 221/230 used was "mean tier 1 level or better"), t70 and lows per day are the same sign on all
   three draws, and two registered gates failed as written. **It is close to Pete's own 2026-11-01
   rule — level on the measures but better explained is a win — and the precedent for overriding a
   registered bar on soundness is job 230 itself.**

743. **THE e POOL AND THE PILOT COHORT SHARE ZERO DONORS, so a `resid_m` refit of the pilot templates
   cannot move any natural-experiment number — the two halves of this role's goal are independent for
   that class of change.** Checked because job 473 needed to know whether `cz2`'s change response was
   measurable: `templates_pilot_er3u.csv` has **457 donors and 0 aliases in common** with
   `templates_pilot_resid_{rf1,kd2,cz2}.csv`, and it carries its **own** `resid_m` column (mean
   **−16.092**, p50 **−14.23**). So the adoption rule's "natural-experiment response unchanged"
   condition is satisfied by construction here rather than left unmeasured, and no e-pool arm is owed
   for a pilot refit. **Do not generalise this to other candidates**: anything set through `--enable`
   / `--set` DOES reach both pools, and for those the change half must still be measured (L 667's
   standing caution). Two further notes. The e pool's `resid_m` distribution has **no spike at zero**,
   unlike kd2's (p50 exactly 0.000, the signature of its 47 unfitted donors), so **the coverage
   lottery of L 735 is a pilot-templates problem and the e pool does not have it** — but L 741's gain
   finding is about the procedure, so whatever gain built those 457 values is open to the same
   question. And the e pool's arms are all UNREFIT with respect to the renal cut, which is why
   `rcl1e` carries its own +2.6 mg/dL level drift (L 734) and why the level correction is needed
   there at all.

744. **THE RIGHT INSTRUMENT FOR PER-PERSON LEVEL FIDELITY IS THE SLOPE OF TWIN-ON-DONOR, NOT THE
   PAIRED DEVIATION — because the slope is immune to trait-draw noise by construction and the
   deviation is dominated by it. Measured, this body compresses each person's level by 26%, and both
   refits halve that.** Prompted by adaptive's 2026-11-17 handoff to ice reporting the same
   compression on the ICE generator; the four `tmpl_cycle` instances per donor that job 473 produced
   are the only data in the project that can price the noise floor, because they are the same donor
   run four times with nothing differing but the trait draw.

   **The decomposition, 168 donors x 4 instances = 672 person-runs.** Writing a twin's level as
   `donor's own level + template error + trait noise`: trait-draw (within-donor) sd **18.37 mg/dL**,
   template-error sd **17.19**, so a SINGLE instance sits **25.16 mg/dL** from its own donor — about
   the same as the **25.82** mg/dL spread BETWEEN donors. Reliability of a k-instance mean is
   0.467 / **0.637** / 0.778 / 0.840 at k = 1 / 2 / 4 / 6. **This corrects L 741's 0.586 to 0.637**
   (that was the two-instance estimate off two arms with one degree of freedom per donor; this has
   three); the gain conclusion is unchanged, since job 230 and 472 ran 1.20, still ~1.9x it, and
   job 473's 0.60 was mildly under-relaxed against the k = 4 target's 0.778.

   **What follows for instruments.** Bed-side noise sits in Y when twin level is regressed on donor
   level, so it does **not** attenuate the slope — but it does attenuate r and it inflates every
   paired deviation. With NO compression at all, this draw gives slope 1.000, r at most **0.716**,
   a difference sd of 25.2 mg/dL and **43%** of people more than 20 mg/dL from their own donor. So
   r, the paired SUM|dev| of L 610 and any "share of people more than X off" are largely readings of
   the trait draw, which is exactly L 737's four-fold range seen from its source. **Use the slope,
   pooled over draws** — per draw it scatters 0.57-1.10 at n = 112, so one draw cannot carry it, but
   five give an SE of ~0.035.

   | arm | slope (1.000 = no compression) | r | five-draw score |
   |---|---|---|---|
   | kd2 (reference) | **0.741 +- 0.037** | 0.647 | 0.3828 |
   | cy2 (refit, gain 1.20) | 0.881 +- 0.035 | 0.726 | 0.4150 |
   | cz2 (refit, gain 0.60) | **0.884 +- 0.032** | **0.762** | 0.3824 |

   **So the reference compresses by 25.9% and both refits cut that to ~11.6%, a ~3 sigma
   improvement, and cz2 gets cy2's ENTIRE compression benefit at a third of its low-side cost**
   (t70 +0.200 against +0.593) and at a third of its score cost (level against +0.032). That is the
   strongest argument for `cz2` and the registered gates of job 473 did not contain it, because I
   registered the paired instrument — the noise-dominated one — as the fidelity bar. By donor band
   (<=130 / 130-150 / 150-170 / 170-190 / >190) the donors are 124 / 141 / 159 / 176 / 198 and the
   reference is 127 / 145 / 160 / 179 / **191**, so the loss is concentrated at the top, where 17
   donors carry the band.

   **This is a NEW standing limit of this body, and it is not fixable by any refit**: the template
   error (17.19) is what a refit can reduce and the trait draw (18.37) is not, so even perfect
   templates leave a single twin 18.4 mg/dL from its donor and cap r at 0.791. Closing THAT needs the
   person sampler to draw traits conditioned on the donor rather than from the population, which is
   a different change from anything in this record.

745. **THE NOISE FLOOR IS MOSTLY NOT THE TRAIT DRAW, SO L 744's PROPOSED FIX HAS A CEILING: conditioning
   every drawn trait on the donor would take the floor from 18.4 to only 15.2 mg/dL.** The four
   `tmpl_cycle` instances per donor make this the one place in the project where the exposure under
   test is genuinely RANDOMIZED — the same donor, four independent trait draws — so a within-donor
   correlation here is an experiment, not L 686's cross-sectional screen and not L 654's manufactured
   dependence. 672 person-runs over 168 donors; each person's level deviation and each of its numeric
   body and trait fields demeaned within donor, which removes the donor's own level and the template
   error by construction and leaves exactly the draw.

   (The demeaned sd reads **15.92** mg/dL against L 744's **18.37**; these are the same quantity, since
   demeaning with k = 4 shrinks the sd by `sqrt(3/4)` = 0.866 and 18.37 x 0.866 = 15.91. Not a
   discrepancy — quote 18.37 as the unbiased within-donor figure.)

   **22 of 59 numeric fields vary within donor; 37 are donor-fixed and drop out** (the behavior rates
   among them, since they come per donor from the templates — so none of them can be a driver here).
   Against a Bonferroni threshold of |r| 0.135 at 22 tests, five survive:

   | drawn field | r (within donor) | mg/dL per sd of its own draw |
   |---|---|---|
   | **`sg`** glucose effectiveness | **−0.442** | **−6.88** |
   | `se` | +0.258 | +3.92 |
   | `kappa` | −0.170 | −2.15 |
   | `si_d` insulin sensitivity | −0.180 | −1.84 |
   | `gb` basal glucose | +0.138 | +1.63 |

   **`sg`'s draw alone is 19.5% of the floor's variance, and the five together are 31.2%** (full rank,
   condition number 1.2 — the `matmul` warnings numpy emits here are the spurious kind L 726 already
   documents, with every input verified finite). So the residual after perfectly conditioning all
   five on the donor is **15.23 mg/dL**, against 18.37 now.

   **Two consequences.** (1) **`sg` is the single biggest lever and the evidenced fix is nearly
   worthless here**: L 635 reads the evidence as log-sd **0.39** against the live draw's **0.50**, and
   narrowing it that far removes 7.6% of the floor's variance — 18.37 to **17.65** mg/dL, a 4% cut.
   Its MEDIAN is the large term (0.0045 against the evidence's 0.00247) and that change is already
   measured and rejected, since `sg_mult` 0.55 doubles the lows (L 639). So do not expect the SG
   indictment to buy per-person level fidelity even when it is eventually acted on. (2) **69% of the
   floor is not linear in any drawn trait**, and the most likely home for it is plain realization
   noise over a 14-day window — different meal times, sensor noise and low events for the same person
   — which no trait conditioning can touch and only a longer window shrinks. **That split is the open
   question and it is NOT separable from any arm on disk**, because one seed drives the traits and the
   realization together; it needs an arm that fixes traits per donor and varies only the realization
   seed, which no current switch provides. Until that exists, treat "draw traits conditioned on the
   donor" as worth at most 3 mg/dL of the 18.4 and price it accordingly before building it.

746. **L 708's THREE-PARAMETER "GLOBAL VELOCITY SCALE" IS NOT CONSTRUCTIBLE, AND THE REASON IS
   STRONGER THAN THE ONE L 708 GAVE: the carb appearance per gram is ALGEBRAICALLY PINNED by the
   per-donor carb-sensitivity fit, so `vg` cannot touch the meal path at all.** Checked at the call
   sites with no compute, because L 708 is itself a withdrawal caused by not checking them.

   L 708 left one construction standing — "scaling every velocity means scaling `sg`, `si_d` and
   `1/vg` together" — and L 713 lists the short-scale / post-entry motion direction as closed with
   "nothing in the model does this". The ODE at `physiology.py:519` confirms L 708's reading of the
   structure: with the reference's switches off, `vg` divides ONLY the mass-flux group
   (`egp - egp_b - uex + ra + util_drop`), never `ge` or the insulin term. But `person.py:365-367`
   then calibrates bioavailability and volume together against the donor's measured meal response:

       f_cal = csf_target * bw * bp.vg / 1000.0
       if f_cal > 1.0: bp = bp.scaled(f=1.0, vg=1000.0 / (bw * csf_target))
       else:           bp = bp.scaled(f=max(f_cal, csf_f_floor))

   So where the floor does not bind, **`f / vg = csf_target * bw / 1000`, with no dependence on `vg`
   whatever** — and carb appearance reaches glucose as `ra / vg` with `ra` proportional to `f`. A `vg`
   multiplier therefore leaves the meal path EXACTLY unchanged. Measured over the 168 donors:

   | branch | share | what a `vg` multiplier does |
   |---|---|---|
   | `f_cal > 1`: `vg` recomputed from `csf_target`, drawn `vg` discarded | **34%** | nothing at all — a complete no-op |
   | `0.3 < f < 1`: `f` absorbs the calibration | **62%** | meal path exactly unchanged; EGP / exercise velocity does scale |
   | `f` clipped at the 0.3 floor (L 716/717) | 4% | the clip breaks the pinning, so the meal path does scale |

   **This CORRECTS L 708's reason.** That lesson withdrew the `vg` candidate on the ground that
   "lowering `vg` speeds RISES and not falls and would WORSEN the asymmetry", treating appearance as
   scaling with `1/vg`. It does not: the calibration cancels it for 96% of the cohort. The candidate
   is still withdrawn, more firmly, and for a different reason. Note the side effect worth knowing
   separately: the drawn `vg` — lnN(log 1.88, 0.15) — is **discarded for a third of the cohort**, and
   realized `vg` is p10/p50/p90 **1.24 / 1.74 / 2.15** against a drawn median of 1.88, with a LARGER
   spread among the overwritten people (0.358) than the lognormal supplies, because `csf_target` and
   body weight drive it.

   **What remains constructible is `sg` and `si_d` together, and it is response-neutral and
   counter-evidenced in the useful direction.** Scaling both by k multiplies `lam` by k and the
   insulin flux at the operating point by k, so L 678's `R = flux / lam` is EXACTLY unchanged — a
   joint disposal scale cannot move the change response, which is the half that needs it. It does
   move dispersion as `sigma / sqrt(2 lam)`, i.e. by `1 / sqrt(k)`, so k ~ 1.16 would bring kd2's
   `bg_cv` 37.3 back onto the donors' 34.65 at no cost to prediction. **But raising `sg` is exactly
   what L 635 indicts** (the draw is already ~1.8x the evidence's median), and the evidenced
   direction — lowering it — raises dispersion, which is L 639's measured result from the other side.
   **So the dispersion overshoot the renal adoption introduced cannot be repaired by any velocity
   scaling in the evidenced direction**, which is a direct answer to the hypothesis Pete registered
   in L 729: the "other factors" that might explain it are not here.

   **Net: the short-scale / post-entry velocity direction is now closed structurally, not just
   empirically.** The meal path's velocity is pinned by a per-donor fit, the disposal path's is
   pinned by the dispersion identity, and no third path exists. Do not spend an arm on a velocity
   lever; L 713's requirement — raise the 5-min increment while HOLDING `vol_cluster_60m` and
   `bg_cv` — needs a new evidenced mechanism or new data, and now also needs one that does not act
   through either pinned path.

747. **A TWO-SLOPE RATIO CANNOT BE STRATIFIED AT THIS POOL'S SIZE: the test's own control failed, so
   the `sg`-graded response question is INCONCLUSIVE — and my registered prediction was mis-derived
   besides.** Job 476 (474 and 475 were the same job crashing; see the end of this entry). The idea
   was good and cost no simulation: `sg` is drawn as `sg_mult * exp(N(log 0.0045, 0.5))` with no
   template input (`person.py:270`), so within an arm it is random with respect to the donor, and
   re-fitting `score_change.py`'s field/twin slope ratio within terciles of each twin's own `sg`
   would adjudicate L 638 (closed loop: a uniform `sg` cut's gain was ENTIRELY its own level drift)
   against L 682 (open loop, matched level: structurally x1.36). 580 events, both `dye2` and `rcl1e`,
   the same events in each tercile because the arms share `ARM_EVSEED` and so draw identical traits.

   **THE CONTROL FAILED AND THAT DECIDES IT.** The field slope is a property of the donor's real
   record and cannot know about our draw, so it had to come out flat across terciles. It does not:

   | row | field slope, low / mid / high `sg` | span |
   |---|---|---|
   | mean | −22.10 / −28.51 / −19.24 | 1.48x |
   | TIR | +11.31 / +10.91 / **+5.33** | 2.12x |
   | t70 | **+0.24** / +3.81 / +2.17 | **15.7x** |

   So the three strata are not comparable, and the twin-side numbers cannot be read as an `sg`
   effect. The bootstrap CIs say the same thing directly — the ratio intervals run [0.66, 2.00],
   [−0.25, 2.35], [−0.44, 1.18] — because at ~193 events against 5 covariates the field slope is
   simply too noisy. **This is L 611's limit in a new form: the natural-experiment half is bounded by
   the FIELD, not by compute, and the 588 events support ONE pooled slope, not three.** More draws
   cannot help and neither can stratification, so do not try to subset this instrument again — by
   `sg`, by anything. Note also what the t70 row's 15.7x span means on its own: the e pool's FIELD
   t70 response is wildly heterogeneous across events (one third of them average +0.24 against the
   pooled +2.00), which strengthens L 614's rule to report a pool's own field response before using
   it, and makes t70 the row least able to carry a subset analysis.

   **MY REGISTERED PREDICTION WAS ALSO WRONG, AND SEPARATELY SO.** I derived it from the tercile
   medians of a lognormal as x0.807 / 1.000 / 1.239 of the median, giving a 1.41x span. The REALIZED
   tercile medians are 0.00279 / 0.00465 / 0.00761, i.e. **x0.62 / 1.03 / 1.69** — a 2.73x span, so
   the identity actually predicts the high tercile's response at **0.420** of the low's, not 0.708.
   **Derive a pre-registration from the REALIZED distribution, which is free to compute, never from
   the nominal one**; I had the arms on disk and could have read the quantiles before registering.

   **What the twin side suggests, held loosely and NOT to be cited while the control fails**: the
   high-`sg` tercile's twin response is 0.661 (dye2) / 0.611 (rcl1e) of the low tercile's on the mean
   row, and the high tercile also runs ~10 mg/dL lower (own pre-edit mean 139.0 against 149.7), so
   level-adjusted the form carries **0.712 / 0.665** against the identity's 0.420 — the response
   falls with `sg`, in the predicted direction, but roughly 1.6-1.7x less steeply than `R = flux/lam`
   with `sg` at 80% of `lam` requires, and non-monotonically (the mid tercile is 0.900 / 1.166).
   If that survived a valid design it would matter, because it would say `sg` is NOT 80% of the
   restoring gain at the margin that sets the response. It needs an exogenous design — the open-loop
   probe of L 676, swept over `sg` at a matched level — not a subset of this pool.

   **Two self-inflicted faults in getting here, both worth the line.** (1) Job 474 ran its Python
   heredoc with no status check, so the runner logged **`done`** on an analysis that had crashed on
   its first event. A job whose measurement fails must FAIL; a green job with a traceback in its
   output is worse than a red one. (2) Jobs 474 and 475 then failed IDENTICALLY because I exported
   `PYTHONPATH=$EP/frozen655/analysis` while `$EP` is the `change_e` subdirectory and `frozen655` is
   its SIBLING — and **Python ignores a nonexistent `PYTHONPATH` entry silently**, so a wrong path
   and a missing module look exactly alike. Assert the directory and test-import the package before
   doing any work, the same way the `--enable k=v` traps (L 554, 660) are caught by checking the
   built object rather than trusting the setting.

748. **cz2 IS DECLINED ON A PROPERLY SPECIFIED PRE-REGISTRATION, AND THE TRADE IS NOW QUANTIFIED: it
   removes per-person level compression ENTIRELY and costs the low side more than one draw-sd.**
   Job 477, three draws neither arm had seen (seed0 21000 / 25000 / 29000; the refit used cycle seeds
   0-671 and job 473 validated on 1000-17000), with the compression slope registered as the primary
   fidelity bar and the adoption rule fixed in the script before any number existed. This exists
   because job 473's two failing gates were BOTH badly specified by me — one demanded a sign its own
   derivation never implied, the other used the paired deviation that L 744 then showed is
   noise-dominated — and L 705's rule is that the answer to a bad bar is a new registration, never a
   re-read of the old one.

   | registered bar | kd2 | cz2 | result |
   |---|---|---|---|
   | **(P)** compression slope, diff >= +0.07 | **0.855 +- 0.059** (r 0.621) | **1.017 +- 0.050** (r 0.745) | **+0.162 PASS** |
   | **(S)** weighted score, diff <= +0.010 | 0.366 / 0.382 / 0.376 -> 0.3747 | 0.397 / 0.375 / 0.347 -> 0.3730 | **−0.0017 PASS** |
   | **(T)** tier 1, diff <= +0.010 | 0.203 / 0.219 / 0.227 -> 0.2163 | 0.288 / 0.180 / 0.200 -> 0.2227 | +0.0063 PASS |
   | **(G1)** t70, diff <= +0.36 (1 draw-sd) | — | +0.829 / +0.437 / +0.077 | **+0.448 FAIL** |
   | **(G2)** lows/day, diff <= +0.19 | — | +0.333 / +0.292 / +0.125 | **+0.250 FAIL** |

   **The fidelity result is better than first measured and the cost is worse.** cz2's slope of
   **1.017 +- 0.050** is 1.000 within error: the twins track their donors' levels one-for-one, which
   no configuration of this body has done before, with twin-donor r 0.621 -> 0.745. The gain
   replicates (+0.162 here against +0.143 on job 473's five draws) and it is score-POSITIVE. But t70
   costs +0.448 against job 473's +0.200 — the earlier figure was the optimistic end of the draw
   distribution — and the sign is now the same on **six of six draws across both tests**, so the cost
   is established, not scatter. t70 is a primary target in AGENTS.md, not only a guard, so this is a
   loss on an optimization target and the registered rule declines it. **kd2 remains the reference.**

   **The exchange rate, which is the part worth keeping.** Between the two arms the refit adds 4.39
   mg/dL/h of cohort-mean `resid_m` sink and buys +0.162 of slope for +0.448 t70 points and +0.250
   lows/day. Interpolating linearly, the point that just meets the t70 bar sits at ~80% of cz2's sink
   and would read slope ~0.985 — i.e. **a partial refit would land essentially ON the guard bar**,
   which is not a robust place to adopt from, so do not go looking for the intermediate gain. This is
   L 742's statement with numbers on it: the level and the low side are two ends of `resid_m`'s SIZE,
   the trade between them is tight, and **the way out is not a better-tuned constant but L 642's open
   direction — holding the donor's level with something glucose-dependent** — with L 678's identity
   still the standing objection to that (such a holder raises `lam` and damps the change response).

   **One caveat on the instrument itself**: kd2's own compression slope reads **0.855 +- 0.059** on
   these three draws against **0.741 +- 0.037** on job 473's five. The slope is far more stable than
   the paired deviation (L 744) but it is not draw-free, so quote it with its draw set and pool at
   least three. The cz2 - kd2 DIFFERENCE is what replicated (+0.143, +0.162), not the levels.

   **Procedure note, for the next candidate that looks like this.** The honest sequence here was:
   register bars, fail them, discover the bars were wrong, register BETTER bars on NEW draws, and
   accept the verdict. That cost one extra job and produced a defensible decline instead of a
   contestable adoption. It is what L 705 is for.

749. **THE HEADLINE CHANGE-RESPONSE RATIO DOES VIOLATE L 680's OWN RULE, AND IT IS HARMLESS — the
   published e-pool numbers stand and nothing needs restating.** Job 478, an estimator check with no
   simulation. `score_change.py` fits the field slope on five covariates (`x`, `l_cr`, `dtgt`,
   `d_ice`, `fieldpre_mean`) and the twin slope on three, so every ratio in this record pairs a
   level-conditioned field slope with an unconditioned twin slope — exactly what L 680 forbids ("a
   ratio of two regression slopes needs both conditioned on the same covariates"), and the twin side
   has the analogue available, since `preds()` computes `own_mean` per event and never uses it.

   **The gate passed**: the harness reproduces dye2 at 1.373 / 1.326 / 1.264 / 0.813 and rcl1e at
   1.323 / 1.355 / 0.976 / 0.745 against the published 1.37 / 1.33 / 1.26 / 0.81 and
   1.32 / 1.36 / 0.98 / 0.75. **And the registered null holds**, most importantly for the reference:

   | arm | mean | TIR | t70 | t54 | largest move |
   |---|---|---|---|---|---|
   | **rcl1e (= kd2, the reference)** | 1.323 -> 1.331 | 1.355 -> 1.368 | 0.976 -> **0.966** | 0.745 -> 0.740 | **0.013 — all null** |
   | dye2 (control) | 1.373 -> 1.386 | 1.326 -> 1.347 | 1.264 -> 1.235 | 0.813 -> 0.794 | 0.029 |
   | sgb1e | 1.332 -> 1.340 | 1.383 -> 1.398 | 1.099 -> 1.073 | 0.605 -> 0.597 | 0.026 |
   | pr1e | 1.147 -> 1.157 | 1.288 -> 1.308 | 1.355 -> 1.329 | 0.956 -> 0.937 | 0.026 |

   **The reason is in the first line of the output and it is the general lesson: an omitted covariate
   can only bias a slope through its correlation with the regressor, and `corr(x, own_mean)` is
   +0.044 to +0.053** — essentially zero across all four arms. The twins' own pre-edit level simply
   does not track the edit size, so conditioning on it changes nothing. Every row of the current
   reference moves by at most 0.013, and the four rows that cross my 0.02 bar move 0.021-0.029, far
   inside these ratios' own bootstrap CIs (±0.3 to ±0.6, L 471/680). So **L 734's "t70 lands on the
   field" survives unchanged at 0.966-0.976, and no e-pool figure in this record needs redoing.**

   **What the third column shows is worth keeping, because it is the opposite result.** Dropping the
   level covariate from BOTH sides moves everything a lot — dye2 mean 1.373 -> 1.528, TIR 1.326 ->
   1.554, rcl1e mean 1.323 -> 1.473 — so the FIELD-side level covariate is doing real work and must
   stay. The asymmetry is harmless; the covariate itself is not optional. **Check an omitted
   covariate's correlation with the regressor before assuming a specification error matters, and
   check what dropping it from both sides does before assuming it does not.**

750. **THE COMPRESSION DEFECT IS CLOSED STRUCTURALLY: holding a donor's level costs low time at a
   FIXED exchange rate, whatever parameter holds it, and the guard budget cannot buy the repair.**
   Job 479 put a donor-keyed SET POINT in place of a fitted DRIFT — `gb_own` (`person.py:292`, the
   donor's median CGM 00-06 h local on quiet steps, 165 of 168 donors) with the level refit at the
   corrected gain of 0.60 — and the pre-registered falsifier fired.

   | arm | `resid_m` mean | compression slope | d t70 | d lows/day | slope per mg/dL/h of sink | t70 per mg/dL/h |
   |---|---|---|---|---|---|---|
   | kd2 (reference) | −10.075 | 0.855 +- 0.059 (r 0.621) | — | — | — | — |
   | cz2 (fitted drift) | −14.469 | 1.017 +- 0.050 (r 0.745) | **+0.448** | +0.250 | **0.0369** | **0.1020** |
   | gw2 (donor set point) | −16.387 | **1.075 +- 0.049** (r 0.769) | **+0.661** | +0.347 | **0.0349** | **0.1047** |

   **Two unrelated instruments, one exchange rate.** A per-person fitted constant and a per-donor
   physiological rest point agree to within 6% on what a mg/dL/h of added sink buys (0.0369 against
   0.0349 slope points) and to within 3% on what it costs (0.1020 against 0.1047 t70 points). So the
   compression-versus-lows trade is a property of the COHORT — of how much net glucose sink the twins
   need in order to sit at their donors' levels — and not of the parameter chosen to supply it. This
   is L 727's shape for the force cuts ("four shapes, one outside A1d, all on the same line") arriving
   on the level side, and it is why no third instrument is worth trying.

   **The guard budget cannot buy the repair.** At 0.1047 t70 points per mg/dL/h, the +0.36 bar (one
   between-draw sd, L 609) permits **3.44 mg/dL/h** of extra sink, which buys slope **0.975** — about
   85% of the way from 0.855 to 1.000. cz2 overspent that budget by 28% and gw2 by 84%. And an arm
   tuned to sit exactly ON the bar is not adoptable, because the t70 cost's own between-draw scatter
   is about +-0.35 (cz2 +0.829 / +0.437 / +0.077, gw2 +0.959 / +0.678 / +0.346), so a mean at the bar
   exceeds it on roughly half of all draws. **There is no robust point on this line. Do not look for
   the intermediate arm** — which supersedes L 748's gentler "would land essentially ON the bar".

   **`gb_own`'s own premise was REFUTED, and the mechanism gate caught it before any outcome row was
   read.** The registered gate was that a set point should let `resid_m` SHRINK; instead the refit
   needed MORE sink than the drift-only route (−16.387 against cz2's −14.469). The reason is in the
   column's distribution: `gb_own` is p25/p50/p75 **109 / 121 / 136** against the drawn N(119, 7.1),
   so it roughly DOUBLES the rest point's spread while moving the median donor's set point by 2 mg/dL.
   It redistributes across people without lowering the cohort's level, and the refit then pays for the
   level as before. **A parameter that only changes a trait's SPREAD cannot relieve a cohort-mean
   obligation** — worth stating generally, because the same reasoning applies to any per-donor keying
   of a drawn trait.

   **L 504's decline is upheld on a better instrument.** That lesson declined `gb_own` on lg12 in
   October for costing 0.027-0.042 of score; here the score is level (+0.0063, inside the floor) and
   what declines it is tier 1 (+0.0183) and the guard. Its compression gain is real and the largest
   measured — slope 1.075, twin-donor r 0.769, the best of any arm — and it is simply not purchasable.

   **Net for this body: the per-person level compression of ~0.86 is a STANDING LIMIT, not an open
   candidate.** It is bounded below by the trait-draw noise floor (L 744/745: 18.37 mg/dL, of which
   only 31% is linear in any drawn trait) and bounded above by this exchange rate. Closing it needs a
   mechanism that moves a person's level WITHOUT net sink — which neither a drift nor a set point is,
   and which nothing in the model currently supplies.

751. **THE REFIT'S SINK COSTS 0.105 t70 POINTS PER mg/dL/h, INVARIANT ACROSS THREE UNRELATED
   MECHANISMS — which EXPLAINS the record's most repeated pattern instead of merely describing it,
   and gives a predictive rule that prices a candidate before any refit is spent.** Job 480 asked
   whether the over-relaxed gain L 741 found was itself destroying real gains, using `pump_off` (B16)
   as the test case: evidenced on 7302 donor episodes, filling a gap the body has entirely (L 699),
   and the largest of the five reversals. The registered falsifier fired.

   **`pump_off` fails again at the corrected gain, and fails WORSE.** The refit converged (|gap| p50
   11.8 -> 5.8, twin-donor rho 0.70 -> 0.90) and `resid_m` went −10.075 -> **−15.414**. Score
   **+0.0160** against a +0.010 bar; tier 1 **+0.0330** against the "level or better" bar it failed
   at L 710 (where it was +0.022 on rf2); t70 **+0.569** and lows/day **+0.278**, both failing, and
   the registered directional prediction — that suspends prevent lows so t70 should come out NEGATIVE
   — **did not hold**. So **the refit's GAIN was not what killed these gains.** L 710's decline stands
   on its merits, and the "level-mediated death" of L 604 / 629 / 639 / 667 is not a gain artefact
   either. **That closes the whole re-examination: no further arm is owed to it.**

   **And here is why, measured.** Adding `po2` to L 750's pair gives three interventions with nothing
   in common — a per-person fitted CONSTANT, a per-donor physiological REST POINT, and a BEHAVIOURAL
   pump-suspend component:

   | arm | mechanism | `resid_m` | sink added | compression slope | d t70 | **t70 per mg/dL/h of sink** |
   |---|---|---|---|---|---|---|
   | cz2 | fitted drift | −14.469 | 4.394 | 1.017 | +0.448 | **0.1020** |
   | po2 | pump suspends (B16) | −15.414 | 5.339 | 1.016 | +0.569 | **0.1066** |
   | gw2 | donor rest point | −16.387 | 6.312 | 1.075 | +0.661 | **0.1047** |

   **Mean 0.1044, spread 4.4%.** The low-side cost is a pure function of how much net glucose sink the
   refit adds, and is blind to what made the refit add it. The compression gain tracks the same sink
   (0.0302-0.0369 slope points per mg/dL/h), which is why all three land near slope 1.02-1.08.

   **The predictive rule, which is the usable part.** For any candidate: it raises the cohort level,
   the refit answers with sink, and **t70 costs ~0.105 points per mg/dL/h of that sink**. The +0.36
   guard (one between-draw sd, L 609) therefore permits **3.45 mg/dL/h of sink whatever the
   mechanism** — so a candidate's unrefit level drift prices its low-side cost BEFORE the refit is
   run. This is the quantitative form of L 597's rule ("judge every candidate AFTER the refit and
   expect level-mediated effects to vanish"): they do not merely vanish, they are charged at a fixed
   rate, and the rate is now known. **Screen on the unrefit level drift first and decline anything
   whose implied sink exceeds 3.4 mg/dL/h without spending the refit at all.**

   **What this does NOT say.** It does not say the five declined components are worthless — `pump_off`
   remains usable at `--enable pump_off` where a pump-off excursion is the question (L 709), and its
   compression gain (0.855 -> 1.016) is real. It says the cohort cannot be made to carry them at their
   current level cost. The escape is unchanged and now has a price attached: a mechanism that moves a
   person's level WITHOUT net sink, which neither a drift, nor a rest point, nor a behavioural
   interruption is.

752. **THE LAST MECHANISM CLASS L 750 ASKS FOR EXISTS, WORKS IN THE RIGHT DIRECTION, AND IS BOUNDED
     WELL SHORT OF THE REQUIREMENT — so per-person level compression is closed on all three classes,
     not two (job 481/482).** L 750's escape clause names "a mechanism that moves a person's level
     WITHOUT net sink, which neither a drift nor a set point is". One exists, already wired and off:
     `lvl_own` with the template column `lvl_isf_mult` (`person.py:244-249`, from L 446) — the body's
     own insulin sensitivity scaled per person, with the intake budget dividing the multiplier back out
     (`person.py:418`) so the donor's carb load is held. Verified on a built person: `body.si_d` and
     `truth.cr` scale exactly with the column, nothing else moves, and it is an exact no-op with the
     column present and the switch off. `resid_m` is byte-identical to kd2's throughout, so this adds
     **no sink at all**.

     **Its authority over the level is now MEASURED, and it is 3-4x weaker than L 446's prior assumed.**
     `S = d(twin mean glucose)/d(log k) = ` **−28.6 mg/dL per unit log k**, from three dose points over
     168 donors paired on the same `tmpl_cycle` seeds so the trait draws are identical and only `k`
     differs (`cyA0-3` at k = 1, `lxA0-3`, `lxB0-3`): pairwise −25.2 / −29.0 / −27.6, within-donor
     correlation **−0.78**, monotone across four bins of step size. L 446's recipe implies |S| = 80.
     The sign is negative because a more sensitive body runs lower — which is the obvious direction and
     is exactly what L 447 said it was doing.

     **The CEILING, derived and then gated out of sample.** Fit the model "glucose linear in log k at S"
     and it retrodicts the two arms it was not fitted on: predicted compression slope **0.654 / 0.606**
     against observed **0.670 / 0.625**, per-donor error 1.85 / 2.51 mg/dL against level moves of
     5-15 mg/dL. With that validated, the best achievable is arithmetic rather than opinion: give every
     donor the `k` that closes its own level gap EXACTLY and confine `k` to `person.py`'s own [0.5, 2.0],
     and the compression slope reaches only **0.854** — 0.830 using the weaker S measured on the k-UP
     bin alone, which is where the binding donors sit. The registered bar was >= 0.936. **40 to 64 of
     168 donors need `k` outside [0.5, 2.0]** (p90 2.66, p95 3.63), i.e. a body two to three and a half
     times as sensitive as its own ICE yardstick.

     **Why it is bounded, which also EXPLAINS L 447 rather than merely reproducing it.** Compression is
     a TAIL phenomenon: by donor-level quartile the twins run **+11.8 / +8.6 / +3.3 / −5.2 mg/dL**
     against their own donors, needing k = **1.51 / 1.35 / 1.12 / 0.835**. The typical donor closes
     easily (|gap| p50 11.0 -> 1.1-2.4 mg/dL) and the slope does not follow, because the slope's
     leverage is entirely in the extremes — which are the donors whose required deviation runs past any
     credible bound. L 447 pinned 43 of 121 donors at the bounds and read it as instability; it is not,
     it is the required correction growing faster in the tail than the ISF measurement permits. So
     L 447's objection ("a body twice as sensitive as the donor's measured yardstick contradicts that
     measurement") now has a number behind it and binds for a stated reason.

     **Declined on the arithmetic, with no validation arm spent on the adoption question** — the L 694
     discipline, that a candidate whose whole effect flows through one scalar is priced from arms already
     on disk. What it IS good for: it closes the typical donor's level, and it is the only no-sink level
     lever in the model, which is what made job 482's falsifier possible at all.

753. **A MEASURED DERIVATIVE WHOSE SIGN CONTRADICTS THE PRIOR IS THE FINDING, NOT AN OUTLIER — and my
     guard filtered it away for four arms (job 481).** The fitter took `gap = donor − twin` from
     `lvl_resid.py`, which is right for a DRIFT (positive drift raises glucose), and combined it with
     L 446's magnitude **+80**, whose gap convention is the opposite sign. So round 1 stepped every donor
     the wrong way. The script then measured S between rounds, got **−20.8**, and a guard written as
     `if s > 20.0: use it, else keep the prior` **rejected the correct value for being negative** and
     kept pushing. Four arms went into it, and the damage was perfectly legible in the output the whole
     time: compression slope **0.6997 -> 0.6696 -> 0.6245** and |gap| p50 **11.04 -> 12.65 -> 15.39**,
     monotone, with the fit's own "measured S" line printing the answer each round.
     Three rules. **(1) Write a plausibility guard on the MAGNITUDE only** (`abs(s) >= 5`, a near-zero
     divisor), never on the sign, and print a loud line when the sign flips against the prior. **(2) A
     borrowed update rule carries its SIGN CONVENTION with it**: `gap` is defined oppositely in L 446 and
     in `lvl_resid.py`, and copying the magnitude across cost the error. State the convention next to the
     formula — the patched script now does. **(3) The cheapest check was the one not run**: two arms
     differing only in `k` make `d(mean)/d(log k)` a paired contrast with the trait draw held fixed, and
     one read of it before queueing round 2 would have caught this. Measure a lever's sign and size on
     arms already on disk before fitting against it.

754. **A LEVEL CORRECTION THAT ADDS NO SINK AT ALL COSTS THE SAME LOW TIME — so L 751's rule is REAL
     for sinks and WRONG as a general screen, and must be scoped (job 482/483).** L 751 was committed
     this morning as a screening rule gating every future candidate: the refit's low-side cost is "a pure
     function of how much net sink the refit adds, **blind to what made it add it**", 0.105 t70 points per
     mg/dL/h, and "decline anything whose implied sink exceeds 3.4 mg/dL/h without running the refit at
     all". All three mechanisms behind it ADD SINK. `lvl_own` (L 752) is the model's only level lever that
     adds **none** — `resid_m` byte-identical to kd2's, the intake budget dividing the multiplier back out
     — so it is the first test the rule has ever had outside its own class.

     **It fails it.** Three draws, 112 people, paired against kd2's own arms: **t70 +0.463 +- 0.037**
     (per draw +0.391 / +0.512 / +0.487), against cz2's **+0.448** for the same job done through a sink.
     Zero sink, full-sized cost, and the paired delta is six times tighter than the +-0.23 power I
     registered. Applied to this arm the screening rule would have CLEARED it — implied sink 0.0 against
     a 3.4 mg/dL/h bar — and been wrong by the entire cost. **Restate L 751 as: the 0.105 rate is
     established for a candidate whose level effect is carried by a glucose SINK, and is not a clearance
     test for one that is not.** The three mechanisms agreed to 4.4% because they were all sinks, not
     because the cost is indifferent to mechanism.
     Beside it, the guard and the rows: score 0.3727 -> 0.3983 (+0.026), tier 1 0.1653 -> **0.2360**
     (+0.071, carried by the t70 and lows rows), t54 +0.069, lows/day +0.209 — against TIR **+1.93**,
     bg_mean **−4.32** toward the donors and TDD **−0.76**. A real TIR and level gain bought with the low
     side, which AGENTS.md does not allow, and it fails the +0.36 guard outright. kd2 stays the reference.

     **L 750's closure therefore stands for a STRONGER reason than it was given.** It was recorded as "one
     exchange rate, two instruments" among sink mechanisms, with the escape being a no-sink mechanism.
     The no-sink mechanism exists and pays the same. Four mechanisms now — a fitted drift, a physiological
     rest point, a behavioural interruption and a sensitivity offset — and every one buys the level with
     low time.
     **What is NOT established: why.** In this design the level correction is proportional to `log k` by
     construction, so "holding the level costs lows" and "mis-setting the body against Loop's unchanged
     settings costs lows" are collinear and cannot be separated here. The rule is broken either way —
     zero sink, full cost — but the mechanism behind the cost is open.
     **And the per-unit comparison is SOFT, because the two arms were read on different instruments**:
     cz2's +0.162 is on the three-draw 112-person instrument where kd2 reads 0.855 (gap to 1.0 of 0.145),
     lz1's +0.112 on the tmpl_cycle instrument where kd2 reads 0.6997 (gap 0.300). Both readings say lz1
     is no better per unit closed and probably worse (2.77 against 4.13 t70 points per slope-unit; 1.12
     against 0.37 of each instrument's own gap), but no cz2 `tmpl_cycle` arm exists, so **quote the
     instrument-free fact — zero sink, +0.463 — and not a ratio.** Four arms on cz2's templates would fix
     it and are NOT owed: both mechanisms are declined, and L 694 says not to spend arms on a closed
     question.

     **The one genuine gain, and it is held out.** The sensitivity fit really does close the typical
     donor's level, on donor blocks it was never fitted on: even-block |gap| p50 **12.92 -> 5.48 mg/dL**,
     twin-donor level r **0.698 -> 0.907**, even-block slope 0.716 -> 0.812. So this is not noise-fitting.
     It is a per-person level gain that cannot be banked, because the low-side charge exceeds the guard.

     **The forward test of L 752's ceiling MISSED, and in the conservative direction** (registered (Q1):
     0.8627 +- 0.02; measured **0.8118**, moved +0.112 against +0.163 predicted). The cause was visible in
     data I had already printed and did not use: S is **weaker for k UP** (−15.9 on the k-up bin against
     −29.8 on the k-down bin and −28.6 pooled), and the binding donors are precisely the ones needing k up.
     So the linear-in-log-k model over-predicts the gain exactly where it matters, L 752's derived ceiling
     of 0.854 is an OVER-estimate, and the measured ceiling with 35 of 168 donors already at the [0.5, 2.0]
     bounds is **0.812**. The decline is firmer than the arithmetic made it, not weaker. Method: **a
     derivative fitted pooled across people must not be extrapolated to the tail of its own driver without
     the bin-level read beside it** — the bin-level numbers were in my own output two steps earlier.

755. **THE LEVEL-FOR-LOW-TIME EXCHANGE RATE IS 3.3x CHEAPER THROUGH SENSITIVITY THAN THROUGH A SINK, so
     L 750's "cohort property" and L 751's "blind to mechanism" are BOTH wrong and the level direction
     REOPENS (job 484).** A per-person sensitivity correction bounded by the yardstick's own noise —
     `lvl_own` with |log k| <= **0.29**, which is `sd(log(isf_true / isf_true_tdd)) = 0.413` over 168
     donors divided by sqrt(2), i.e. one sd of what the ICE yardstick itself cannot resolve, derived
     before any arm ran and NOT chosen to clear a bar; 0 of 168 donors anywhere near person.py's
     [0.5, 2.0] clip — is **the first level mechanism measured INSIDE the guard**:
     - **t70 +0.315 +- 0.055** against the +0.36 bar (L 609's one between-draw sd). **PASS**, where
       `cz2` +0.448, `gw2`, `po2` and full-strength `lz1` +0.463 all failed it.
     - **Held-out per-person level, on the donors' EVEN 13-day blocks which the fit never saw: |gap| p50
       12.92 -> 7.77 mg/dL, a 40% reduction** (46% predicted), even-block slope 0.7163 -> 0.7557. In
       sample 11.04 -> 4.73. So the gain is real and not noise-fitting.
     - score **+0.0090**, inside the 0.010 floor. **PASS.**
     - tier 1 **+0.0267**. **FAIL** against job 221/230's "mean tier 1 level or better" — and predicted
       to fail at about +0.04 before the run, because t70 and lows/day are tier-1 rows and `bg_mean`'s
       gain does not cover them. So **not the reference**, declined on a standing bar, not re-read.
     - reported: TIR **+0.887**, bg_mean **−3.56** toward the donors, TDD −0.39, t54 +0.041, lows +0.139.

     **The exchange rate, which is the part to carry forward.** Two dose points on one mechanism make the
     cost proportional to the LEVEL CORRECTION made: lz1's 10.75 mg/dL mean correction cost +0.463 and
     ly1's 6.54 cost +0.315, i.e. **0.0431 and 0.0482 t70 points per mg/dL**, agreeing to 12%. Converting
     L 751's sink law into the same units needs the sink-to-level gain, measured directly off `cz2` against
     `kd2` over the same 336 people (templates differing in `resid_m` alone): **0.69 mg/dL of mean per
     mg/dL/h of drift**, median-of-ratios 0.66, corr +0.856, 324 movers. So a sink costs
     `0.105 / 0.69 = ` **0.152 t70 points per mg/dL of level moved against sensitivity's 0.0456** — a
     factor of **3.3**, not the common rate L 750 and L 751 both assumed.
     **What that overturns.** L 750's "the trade is a cohort property, not a choice of parameter" is FALSE
     as stated: it is substantially a choice of mechanism, and all three mechanisms it generalised from
     were sinks. L 751's "blind to what made it add it" is false in the same way (already scoped at
     L 754, now priced). L 754's "every one buys the level with low time" survives — nothing is free —
     but **"do not spend another arm here" does not.** The right statement is: per mg/dL of per-person
     level correction the low side charges 0.152 through a drift and 0.046 through sensitivity, so a
     mechanism cheaper still is worth looking for, and the standing screen is **level correction, not
     sink**.

     **Open, and the honest limit on all of it.** ly1 cannot separate "holding the level costs lows" from
     "a body mis-set against Loop's unchanged settings costs lows", because its correction is proportional
     to `log k` by construction (L 754's confound, unchanged). The 3.3x says the two routes differ, which
     is itself evidence the cost is not purely about the level — but it does not say which part is which.
     Predictions: t70 +0.282 predicted against +0.315 measured; held-out 46% against 40%; even-block slope
     0.7801 against **0.7557**, short in the same direction and for the same reason as L 754's miss — S is
     weaker for k UP (−15.9 against −28.6 pooled) and the binding donors are the k-up ones.

756. **WHY SENSITIVITY MOVES THE LEVEL AND BUYS LOWS WITH ONE SCALAR — verified at the call site, which
     specifies what a cheaper mechanism must do (no compute).** `calibrate` (`person.py:165`) sets
     `ib` from the donor's own `basal_true` and then bisects a single `k` scaling **both** `se` (EGP
     suppression) and `si_d` (disposal) until the effective ISF equals the target. `lvl_own` multiplies
     that target, so `ib` is **untouched** (confirmed on a built person: only `body.si_d`, `body.se`,
     `truth.isf` and `truth.cr` move, each exactly x the column) while the whole insulin-effect gain
     rises. Two consequences follow from that one scalar and cannot be separated inside this mechanism:
     the insulin effect **at the donor's own basal insulin concentration** rises, which moves the fasting
     balance and is the level gain (S = −28.6 mg/dL per unit log k, L 752); and the gain on **every**
     correction and meal bolus rises by the same factor, which overshoots and is the low-side cost.
     **So the specification for anything cheaper than 0.046 t70 points per mg/dL (L 755) is: shift the
     fasting balance WITHOUT scaling the dose gain.** The two mechanisms measured sit at the opposite
     corners of exactly that — a constant drift shifts the balance and leaves the gain alone (0.152, the
     expensive end), sensitivity does both (0.046) — and no third named mechanism in the model separates
     them. `gb_own` looks like the missing corner and is not: keying the rest point to the donor's quiet
     nights is itself a net sink (`gw2`, 0.0349 slope points per mg/dL/h, L 750), i.e. it lands back on
     the drift's line.
     **The obvious explanation for the 3.3x is only SUGGESTIVE, and I am not recording it as more.**
     L 684's reading is that a negative drift can only be opposed by WITHHOLDING, which saturates at zero
     delivery, whereas a more sensitive body just needs less insulin and Loop has room. Per mg/dL of level
     moved, the change in Loop's zero-delivery share is **+0.184 for the drift (`cz2`) against +0.003
     (`ly1`) and +0.095 (`lz1`) for sensitivity**, which has the right ordering. But it does not track the
     cost WITHIN the mechanism — `ly1` and `lz1` charge the same 0.048 / 0.043 t70 per mg/dL with a 35x
     difference in that share — and the per-draw signs flip. So the ordering is consistent with L 684 and
     the quantity is not the mediator. Treat the 3.3x as measured and its cause as open.

     **`ly1` is declined by AGENTS.md's own target, which is cleaner than its tier-1 failure.** The rule
     is "TIR up AND time-below-70 down; a win on one metric that costs the other is not a win". `ly1` is
     TIR **+0.887** and t70 **+0.315**: one up, the other up. That settles it without a which-row-to-spend
     question for Pete, and the tier-1 bar (+0.0267) is the same verdict arrived at by arithmetic. What
     `ly1` IS, and what the overlay now records it as, is a usable switch where per-person level fidelity
     is the question — 40% of the held-out level error for a priced, guard-passing low-side cost.

757. **THE PER-PERSON LEVEL DEFECT IS TWO DEFECTS, AND THE CHEAP HALF PASSES EVERY REGISTERED BAR
     (job 485).** Every level arm before this one — `cz2`, `gw2`, `po2`, `lz1`, `ly1` — corrected the FULL
     per-donor gap, whose cohort mean is **−4.64 mg/dL** (twins run high), so every correction was
     ONE-SIGNED: net more sensitive, or net more sink. That bundles a cohort-wide **OFFSET** with a
     per-person **SPREAD** (compression, the twin-on-donor slope, L 744's instrument). Fitting the
     DEMEANED gap separates them: `lw1` has mean log k **−0.0041** against `ly1`'s **+0.0589** at the same
     correction magnitude (mean |corr| 6.48 against 6.54 mg/dL), same yardstick-derived cap
     (|log k| <= 0.29), `resid_m` byte-identical, 0 of 168 donors at the [0.5, 2.0] clip.

     **The cost is the NET DIRECTION, not the magnitude.** Size-matched, `ly1` cost t70 **+0.315** and
     `lw1` costs **+0.093 +- 0.080** — 3.4x apart at equal |correction|, which is the contrast the two arms
     were built to make. So what buys low time is making the cohort net-more-sensitive (or net-more-sink);
     correcting each person's deviation about the cohort mean is **~0.014 t70 points per mg/dL against
     0.043-0.048 one-signed**. Read `+0.093` as SMALL, not zero: the draws are −0.039 / +0.080 / **+0.237**
     and it only just clears the registered <= +0.10 window.
     *(The reader's auto-branch printed "concentrated in the large corrections" — that label is wrong for
     this design, since `ly1` and `lw1` are matched on size and differ in sign. The sign is the finding.)*

     **All four registered bars pass, and the forward prediction landed.** Held-out compression on the
     donors' EVEN 13-day blocks, which the fit never saw: slope **0.7163 -> 0.7716** against **0.7721 +-
     0.02 predicted** before the run, and |gap| p50 12.92 -> 8.31 (36%); in sample 0.6997 -> 0.7590 against
     0.7605 predicted. Score **+0.0063** inside the 0.010 floor; **tier 1 −0.0007**, level — the bar that
     killed `cz2` (+0.005), `po2` (+0.033), `lz1` (+0.071) and `ly1` (+0.027). Guard: t54 +0.029,
     lows/day +0.069. TIR **−0.329 +- 0.48** and bg_mean −1.09, both well inside the between-draw scatter
     (TIR sd 2.19, L 609) — and bg_mean is NOT expected to move, since the offset is left in by design.
     So this is Pete's "level on the measures but better explained is a win" case, on the measures.

     **ADOPTION IS BLOCKED ON ONE THING, and it is not a bar.** `lvl_own` scales `se` AND `si_d` — the
     body's insulin GAIN (verified: x1.1056 on both for the first pilot donor) — not merely its level. The
     e-pool templates (`templates_pilot_er3u.csv`, 457 donors) carry **no `lvl` column**, and
     `--enable lvl_own` there is **inert** (verified: `si_d` bit-identical with the switch on). So adopting
     `lw1` as the reference would run a **gain-corrected body on the pilot cohort and the old body on the
     natural-experiment pool** — L 679/683's trap (`day` ON for the cohort, OFF for the e pool, which
     invalidated every e-pool number until L 724) with a bigger lever. L 743's rule does not rescue it:
     that rule exempts a pilot TEMPLATE change because the pools share zero donors, and it is right about
     the level, but a per-person insulin-gain change is not level-only. **Owed before adoption: fit
     `lvl_isf_mult` on `er3u` and re-measure the change response.** Until then `lw1` is a passing candidate,
     not the reference, and kd2 stays.

     **Correction to L 755/756.** I wrote that anything cheaper must "shift the fasting balance WITHOUT
     scaling the dose gain", and that no mechanism in the model does it. `lw1` does not do it either — it
     still scales the gain. What it does is make the gain change **mean-zero across the cohort**, so the
     dose overshoot cancels in aggregate while each person's level still moves toward their own donor's.
     The specification should have been about the cohort-mean sign of the correction, not about avoiding
     the gain. That is why the 3.3x of L 755 and this 3.4x are the same phenomenon seen twice: both
     contrasts differ in how one-signed the correction is.

758. **`lw1` IS DECLINED ON THE CHANGE HALF: it gives back the one row the renal cut landed on the field
     (job 486).** All three gates passed — the enable dict differs from `rcl1e` in `lvl_own` alone (read
     from rcl1e's own meta.json, never retyped), all **1176 of 1176** events differ from the control, and
     the fitted e templates differ from `er3u` in `lvl_isf_mult` only. So the arm is real and the read is
     clean. Level-adjusted, against the matched `rcl1e` control over the same 588 events:

     | row | rcl1e | lwe1 | delta | level-only expected | form carries |
     |---|---|---|---|---|---|
     | mean | 1.33 | 1.38 | +0.05 | 1.31 | +0.07 |
     | TIR | 1.37 | 1.39 | +0.02 | 1.34 | +0.05 |
     | **t70** | **0.97** | **1.33** | **+0.36** | 0.97 | **+0.36** |
     | t54 | 0.74 | 0.84 | +0.10 | 0.74 | +0.10 |

     Registered bar (U1) — |delta| <= 0.10 on mean and TIR — **PASSES**. Registered row (U2) — t70, not
     barred but committed in advance as "an argument against adoption even though (U1) passes" — **FIRES
     at +0.36**, more than three times its threshold. Its own level drift is only +1.3 mg/dL (147.9 ->
     149.2), so the level-only expectation is 0.97 and **the whole move is the form**. Raw, the twins' t70
     response to an edit falls from +2.05 to **+1.50** against the field's +2.00 — a 27% damping of the
     one outcome row kd2 matches the field on. **So `lw1` stays a pilot-only candidate and kd2 stays the
     reference.** Honest on strength: the raw CIs overlap heavily (rcl1e 0.99 [0.55, 1.54], lwe1 1.39
     [0.74, 2.28]), so this is "best estimate clearly worse on t70, not individually significant" — L 656's
     phrasing — and L 611's limit applies, the binding variance being one noisy field response per event.
     Against adoption regardless: t70 is a primary target (AGENTS.md), the renal cut's entire benefit was
     t70 1.24 -> 0.98 (L 734), and this hands that back.

     **So the per-person level direction is now closed on BOTH halves, by two different failures.** Cohort
     side: a one-signed correction fails the t70 guard (cz2, gw2, po2, lz1, ly1), and the mean-zero
     correction that passes every cohort bar (lw1, L 757) fails the change half here. That is the seventh
     sighting of L 597's pattern — a cohort gain dying on the other side of the model — and the first where
     the casualty is the change response rather than the refit.
     **Two caveats that make this weaker than a clean closure, both stated when the fit ran, not after.**
     (1) **The e pool does not have the pilot's defect**: its compression slope against the donors' own
     recorded level is **1.2261** (r 0.756), EXPANDED, where the pilot is 0.6997, so the demeaned
     correction pushes the opposite way per donor on the two pools and the e arm is not "the same fix".
     (2) The e pool's target is the templates' own `bg_mean` column (it has no 13-day block table) and its
     cohort offset is −10.54 mg/dL against the pilot's −4.64, so more offset is deliberately left in.
     Treatment strength WAS matched on purpose — gain swept to put realized mean |log k| at 0.2193 against
     the pilot's 0.2264, within 3% — so the comparison is of equal-strength treatments on unequal defects.
     **What would still be worth knowing**: whether the t70 damping is caused by per-person insulin-gain
     HETEROGENEITY as such, which would make it a fact about any per-person gain term rather than about
     this fit. That is testable with a mean-zero, level-blind permutation of the same `lvl_isf_mult` column
     — same heterogeneity, no level information — and it is NOT run here.

759. **THE t70 DAMPING IS PER-PERSON GAIN HETEROGENEITY AS SUCH — AND THE SAME HETEROGENEITY, LEVEL-BLIND,
     IMPROVES THE TWO PRIMARY CHANGE-RESPONSE ROWS. First new lead on the damped change response since
     `sg_kappa` (job 487).** `lwp1` is `lwe1`'s configuration on templates whose `lvl_isf_mult` column is a
     PERMUTATION of lwe1's own fitted column (seed 486): bit-identical marginal distribution, identical
     mean log k (−0.0363) and mean |log k| (0.2193), with the level information destroyed —
     `corr(log k, the gap the fit used)` goes **−0.879 -> +0.008**. Same heterogeneity, no level
     information. All four gates passed, including the new one: lwp1 differs from lwe1 on 1028 of 1176
     events, so the permutation is not a silent reproduction of the fit.

     | row (level-adjusted, field = 1.0) | rcl1e | lwe1 fitted | lwp1 permuted | lwp1 − ctrl | level-only exp | form |
     |---|---|---|---|---|---|---|
     | mean | 1.33 | 1.38 | **1.21** | **−0.12** | 1.32 | −0.11 |
     | TIR | 1.37 | 1.39 | **1.15** | **−0.22** | 1.35 | −0.20 |
     | t70 | 0.97 | 1.33 | 1.27 | +0.30 | 0.97 | +0.30 |
     | t54 | 0.74 | 0.84 | 0.80 | +0.06 | 0.74 | +0.06 |

     **(V1) FIRES as registered**: lwp1's t70 damping is +0.30 against lwe1's +0.36, |difference| 0.06
     inside the registered +-0.12. So the t70 cost of a per-person insulin-gain term is a property of the
     **heterogeneity itself**, not of keying it to the donor's level — which withdraws the implication in
     L 758 that lw1's level fit caused it, and makes this a constraint on **any** per-person gain term
     anyone proposes here.

     **UNREGISTERED, and the part worth following.** The same level-blind heterogeneity moves the two
     PRIMARY prediction rows TOWARD the field: mean **1.33 -> 1.21** and TIR **1.37 -> 1.15**, against
     level-only expectations of 1.32 and 1.35 (own level drifts +0.4 mg/dL), so the form carries −0.11 and
     −0.20. Raw CIs are narrower than the control's too (mean 1.23 [0.96, 1.53] against 1.34 [0.98, 1.75];
     TIR 1.16 [0.81, 1.63] against 1.34 [0.90, 1.94]). A plausible mechanism, NOT tested: if the response
     is convex in log k, mean-zero heterogeneity raises the mean response by Jensen and shrinks the
     field/twin ratio, while t70's curvature differs and moves the other way. That is a hypothesis, not a
     measurement, and it is the obvious next thing to check.

     **`lwp1` IS NOT ADOPTABLE AND MUST NOT BE READ AS A CANDIDATE.** Its column is a random permutation —
     the definition of an unnamed fitted term — and Pete's rule (2026-10-27) is that a divergence in the
     evidenced core is closed by a NAMED component, never by an unnamed one. It also costs t70, a primary
     target. Its value is diagnostic.
     **What it establishes is a new account of a standing limit.** L 680 measured the twins moving **0.63**
     of the field's glucose per unit delivered and L 635-642 left `sg_kappa` as the only mechanism that
     ever closed the gap, at the cost of doubling the lows. This says a second thing is going on: the
     twins' per-person insulin-sensitivity SPREAD is too narrow, and widening it by |log k| ~0.22 recovers
     a third of the mean gap and more than half the TIR gap. **The named version of that is the candidate,
     not the permutation**: the body's `isf_true` comes from the ICE yardstick, and the overlay already
     records that closed-loop data attenuates any insulin-effect estimate (per-person fits "carry the
     ranking", one cohort factor sets the level). If the yardstick's per-person spread is shrunk by that
     attenuation, correcting it is a change keyed to a measured quantity rather than a mystery term.
     **Before building it, two things must be measured**, and neither is done here: (1) whether the
     yardstick's spread is actually too narrow — its disagreement with `isf_true_tdd` (log-sd 0.413,
     L 755) bounds its NOISE, which widens an observed spread, so deconvolution could as easily say the
     true spread is NARROWER, and that arithmetic decides the sign of the whole idea; (2) whether a
     spread correction can avoid t70, since (V1) says the t70 cost follows the heterogeneity itself.

760. **L 759's FORWARD CANDIDATE IS DEAD ON ARITHMETIC — THE SPREAD IS NOT TOO NARROW — AND WHAT SURVIVES
     IS A CAUTION ABOUT THE INSTRUMENT (no compute, templates only).** L 759 proposed that `lwp1`'s gain
     on the mean and TIR change response meant the twins' per-person sensitivity SPREAD is too narrow,
     shrunk by the closed-loop attenuation the overlay records, and that a named correction keyed to that
     would be the candidate. L 759 also named the arithmetic that decides the sign. It decides against:

     | quantity (log scale, 168 donors) | sd |
     |---|---|
     | ICE yardstick `isf_true` | **0.619** |
     | the person's OWN titrated setting `isf` | 0.512 |
     | the 1800 rule on TDD `isf_true_tdd` | 0.369 |
     | yardstick NOISE, from its 0.413 disagreement with the TDD rule, split evenly | 0.292 |
     | **deconvolved TRUE spread** `sqrt(0.619^2 − 0.292^2)` | **0.546** |
     | what the BODY actually carries (clipped ratio x setting, plus `j_isf` lognormal 0.10) | **0.600** |

     So the yardstick is **already wider** than what these people titrated their own Loops to (0.619
     against 0.512), and the body carries **0.600 against a deconvolved true spread of 0.546**. The spread
     is at or above the estimate, not below it. `lwp1` added |log k| ~0.22 on top, taking the body to
     ~0.66 — i.e. it improved the change-response ratio while making the per-person sensitivity
     distribution **less** realistic. The attenuation reading does not rescue it either: `log yard` on
     `log setting` has slope **0.896** with corr +0.741, which is not the strong shrinkage the story needs.

     **What that means, and it is a caution rather than a candidate.** The two-slope change-response ratio
     can be moved toward the field by adding per-person insulin-gain heterogeneity that is NOT real. This
     is the same class of defect as L 638's level trap — there an arm's own pre-edit level inflated its
     ratio, and the fix was to quote the level-only expectation beside it — but a second channel, and one
     nothing in the record had noticed: **report an arm's per-person sensitivity SPREAD beside its change
     response, and treat a ratio gained by widening that spread as an artefact until the spread is shown
     to be right.** The plausible mechanism stays as L 759 left it (convexity in log k, so mean-zero
     heterogeneity raises the mean response by Jensen) and stays untested; what is now measured is that
     the heterogeneity which produces the gain is excess, not deficit.
     **So the direction opened in L 759 is closed in the same session it was opened, on free arithmetic
     and before any arm was spent on it** — which is L 694's rule working as intended. L 680's 0.63 and
     L 635-642's `sg_kappa` remain the only account of the damped change response, and `sg_kappa` remains
     unadoptable because it doubles the lows.

761. **WHY THE PER-PERSON LEVEL SPACE IS EXHAUSTED, IN ONE DICHOTOMY (synthesis of L 744-760, no new
     compute).** `calibrate` (`person.py:165`) fixes `ib` from the donor's own `basal_true`, so any
     per-person term that moves a twin's level must do it either by adding glucose flux at a fixed insulin
     effect, or by changing the insulin effect itself. There is no third place to put it, and both corners
     are now priced on BOTH halves:

     | | moves the level by | cohort t70 cost | change-half cost |
     |---|---|---|---|
     | **drift** (`resid_m`; `gb_own` lands here too, a rest point being a net sink) | adding flux | **0.152** t70 pts per mg/dL — `cz2`, `gw2`, `po2` all fail the +0.36 guard | **none by construction** — template-only, and the pools share zero donors (L 743) |
     | **gain** (`lvl_own`; `ke`/`vi`/`sg` variants land here, all scaling dose response too) | scaling insulin effect | **0.046** one-signed, **0.014** mean-zero — `lw1` passes every cohort bar | **t70 0.97 -> 1.33**, and L 759 shows it is the HETEROGENEITY, not the level keying |

     So the cheap corner on one half is the expensive corner on the other, and the two prices have
     different causes: the drift exhausts Loop's withholding authority (L 684, suggestive), while the gain
     term damps the t70 change response through per-person heterogeneity as such (L 759, registered and
     fired). **A mechanism that beats both has to move the fasting balance without adding flux and without
     scaling the dose response, and the ODE's deviation form forbids the first half of that** — L 678
     already records that no knob raises the insulin-independent glucose INPUT, which is why `gb_own`
     reduces to a sink. That is the closure, and it is structural rather than a tally of declined arms.
     **Do not re-propose here without naming which corner the mechanism occupies and quoting the other
     half's price.** The one genuinely open question left is narrower than the direction: whether the
     change-half damping can be avoided at a heterogeneity small enough to still move the level usefully,
     which L 755's rate (0.014 t70 per mg/dL mean-zero) and L 759's constraint together say is a question
     about curvature in `log k` — testable in open loop against `physiology.Body` in the style of L 676,
     with no controller in the path, and NOT run.

762. **C2's exercise response is PROPORTIONALLY RIGHT against Davey's clamp, the absolute comparison is
     void, and no exercise-size candidate is indicated — a conclusion reached only after my own first
     reading of this said the opposite and a pre-registered cohort arm refuted it.** Both halves of C2 are
     sized from two clamp papers and had never been read back in those papers' units, so I read them open
     loop against each twin's own `physiology.Body` with glucose pinned at `gb` and the exercise component
     driven in lockstep (112 `kd2` people, `runs/2026-12-02-additive-exdelay/`).
     **WHAT THE FIRST READING SAID, AND WHY IT WAS WRONG.** Bisecting each person's clamp insulin so the
     BASELINE infusion matched Davey 2013's reported 9.8 g/h per 70 kg needed **×4.08 basal** and gave a
     during-session increment of 0.34–0.40× of Davey's +20.8 g/h, with the late 7–11 h phase at 0.57–0.93×
     of McMahon 2007's +10 g. I reported that as "the acute half is short by ~2.5–3×". **It is an artefact
     of the forced baseline.** Davey reports BOTH numbers, so their RATIO (30.6 / 9.8 = **3.12**) is a
     target needing no insulin reconstruction at all — and the model meets it exactly, at **×1.90 basal**.
     At that insulin the implied figures are **3.44 and 10.75 g/h against Davey's 9.8 and 30.6: both low by
     the SAME 2.85×.** So the exercise response is proportionally correct and the whole clamp SCALE differs.
     The model's achievable during/baseline ratio FALLS with insulin toward a limit of **1.63** (p10–p90
     1.52–1.75), so forcing the baseline to 9.8 at ×4.08 put the arm where the ratio had already collapsed;
     the "short acute half" was that collapse, read as a defect in the exercise term.
     **THE COHORT ARM REFUTED THE CANDIDATE INDEPENDENTLY (job 488, two dose points × three draws).** The
     first reading pointed at C1's `ex_uptake` (a [J] 3.0 mg/kg/min) and `ex_up_mult` was bisected to 2.97
     to land Davey's increment. Run at 3.0 and 2.0, the registered falsifier — the tier-1 activity-response
     rows, which are the donors' own workout response — fired hard in the direction of OVERSHOOT, not
     shortfall: `act_net20` gap **0.354 → 2.605** and `act_net20_hi`, whose 10-draw mean gap is
     **0.297** (L 767; draw 1's 0.019 is one lucky draw, sd 0.227), → **2.840**, with the twins' response −8.78 → **−28.30** against the donors' −5.71. Score
     0.3727 → **0.5203** at mult 3.0 and 0.4467 at 2.0, tier 1 0.1653 → **0.585** and 0.384, monotone in
     dose, every bar failed by a wide margin; the guard went too (t70 2.075 → 2.640, t54 0.219 → 0.349,
     lows/day 1.000 → 1.417 on draw 1). The smoke gate passed first (knob live, `truth.bg` differing for
     3 of 3 at a fresh seed), so this is the mechanism, not the wiring.
     **WHAT STANDS.** (a) The model's exercise response is proportionally right against Davey and already
     right-to-slightly-strong against the donors' own activity rows, which are the primary test
     (AGENTS.md). **No exercise-size candidate is indicated and L 631 / L 688's account of the exercise
     limit is UNCHANGED** — my overlay edit claiming otherwise is withdrawn with this entry. (b) The
     absolute clamp comparison is unusable without Davey's actual insulin infusion rate, which our notes do
     not carry: at a matched insulin the model's clamp scale is 2.85× below the paper's, which is a
     statement about basal turnover and insulin sensitivity scale in adolescents, not about exercise. (c)
     McMahon's absolute +10 g read (0.57–0.93×) is void for the same reason — it was taken at ×4.08 — and
     our own notes already flag that figure as secondary-source. (d) The during:late shape ratio
     (3.6–5.1 against the papers' 8.3) was measured at the same wrong insulin, so its NUMBER is void;
     whether its direction survives at ×1.90 is untested and is the only piece worth re-reading here.
     **DO NOT size an exercise term from a clamp increment again without the paper's insulin rate.**

763. **A closed form for an insulin-term flux needs `vg` and a mass-flux form does not, and the gate I
     registered against my own algebra is the only reason it was caught.** The extra disposal from C2's
     delayed state has an exact steady-state form, `Z * si_d * ib * gb`, since `mm(gb) = gb`. I derived it,
     treated it as mg/kg/min, and it came out **1.97x** below a simulated clamp of the same quantity. The
     cause is L 708's own note read too late: `physiology.py:526` divides the mass-flux group (`egp`, `uex`,
     `ra`) by `vg` and leaves the insulin term and `ge` alone, because `si_d` comes from the ICE yardstick
     and has already absorbed V_G. So that rate is **mg/dL/min**, and grams needed `* vg * bw`, with
     `vg` 1.52 accounting for 1.52 of the 1.97 and Z's decay across the window plus `risk(g)` the rest.
     Two rules. **Carry the units of the term you are differentiating, not of the equation it sits in** —
     this ODE mixes two unit systems by design and the insulin term is the exception, not the rule. And
     **a closed form is worth registering a simulated gate against even when the algebra is three lines**:
     the gate cost one extra loop over the same pickles and converted a wrong number into a known one, where
     reporting (A) alone would have put a 4x error into the record under a derivation that looked exact.

764. **A forced match on one reported number can manufacture a defect in another, and a two-number claim
     must be tested on its RATIO first.** Davey 2013 reports a clamp baseline (9.8 g/h) and a during-exercise
     value (30.6 g/h). I matched the baseline, read the increment, and concluded the exercise term was 2.5–3×
     short — a conclusion I reported to Pete and wrote into three documents before testing it. The ratio test
     costs one extra bisection over the same pickles and shows the model meets 30.6 / 9.8 = 3.12 exactly at a
     different insulin, with both absolutes low by one common factor. **The defect was in the constraint I
     chose, not in the model.** Two rules. **When a source gives two numbers, fit the dimensionless one and
     let the absolutes fall out** — a ratio cannot be gamed by the free parameter you used to match a level,
     and here the free parameter (clamp insulin) moves the two reported numbers in opposite directions
     relative to each other, so matching either one alone determines the other's error. And **when a derived
     quantity has a LIMIT in the matching parameter, compute it before matching**: the model's achievable
     during/baseline ratio falls to 1.63 as insulin grows, so the ×4.08 the baseline match demanded was past
     the point where Davey's 3.12 was reachable at all — one line of arithmetic that would have stopped the
     whole chain. The cohort arm (job 488) was not wasted: it refuted the candidate against the donors' own
     activity rows independently and the two refutations agree, which is what a registered falsifier on
     independent data is for. But the arm was queued on a conclusion the ratio test could have killed first,
     and the ordering — cheap reconstruction-free test before the compute — is the lesson.

765. **L 761's last open question is probably MIS-SPECIFIED, on an argument rather than a measurement, and
     the attempt to confirm it by splitting events was a bad instrument.** L 761 leaves one question open and
     calls it "a question about curvature in `log k`, testable open-loop against `physiology.Body` in the
     style of L 676, with no controller in the path". Two reasons to doubt that framing, the first of which
     needs no data at all. **(a) STRUCTURAL.** The mean response to an insulin edit is
     `R(k) = -kA / (B + kC)`, with `A` the insulin flux per log-unit, `B` the insulin-INdependent restoring
     gain and `C` the insulin-dependent part. Where `C` is small against `B` — which is this body, since
     `sg` is ~80% of `lam` (L 678) — that is near-exponential in `log k`, i.e. **CONVEX**, so a mean-zero
     spread in `log k` RAISES the cohort mean response. Convexity cannot produce damping, so curvature of
     the mean response is the wrong place to look. **(b) THE ROW THAT ACTUALLY MOVED.** L 758 has mean
     1.33 -> 1.38 and TIR 1.37 -> 1.39, both inside the registered 0.10 bar, against t70 0.97 -> 1.33. A
     curvature effect in the mean response has to move the MEAN row, and it did not. The damped row is a
     THRESHOLD statistic, which responds to heterogeneity through its tail. **The consequence for anyone
     returning here: an open-loop probe with no controller in the path cannot produce t70 at all**, so it
     would come back null on the mean row and that null would be misread as "no damping". Re-specify the
     question before spending the probe L 761 recommends.
     **MY OWN ATTEMPT TO CONFIRM (b) FAILED AND THE INSTRUMENT IS THE LESSON.** I split the per-event
     response difference (`lwe1` minus the matched `rcl1e`) by the person's own `lvl_isf_mult` tercile,
     using `score_change.py`'s own outcome extractor so the METRICS were the recorded ones — and then
     hand-rolled the AGGREGATION as a sum of per-event differences. That is not the published quantity:
     every ratio in this record is a regression SLOPE against the field's edit magnitude with its
     covariates, so summing raw differences measures something else, and the sums came out dominated by
     cancellation (`lwe1` t70 terciles -10.64 / +7.22 / -11.71 on a total of -15.14) with the permutation
     arm `lwp1` landing at **+4.72, the opposite sign to `lwe1`'s -15.14**. My registered condition (C) —
     that the two arms must agree on the pattern or neither reading is supported — therefore FIRED, and
     (b) stands as an argument from the published rows, not as a measurement. **Using the recorded tool for
     the metric does not make a hand-rolled aggregation of it the recorded quantity** — the L 663 trap one
     level up from where I was watching for it, and the second time in one day that I built a reader whose
     statistic was not the one the record quotes.

766. **A clamp isolates FLUX from `lam`, which no instrument in this record could do before — and the
     potency direction it points at is closed anyway, by the controller's own compensation.** Worth writing
     down because the isolation is new and because I nearly spent an arm on the conclusion it suggests.
     **THE NEW PART.** The response per unit insulin is `R = flux / lam`, and L 678's identity ties `lam` to
     dispersion, so every closed-loop read of `R` confounds the two and every route to raising `R` has cost
     `bg_cv`. A CLAMP pins glucose, so `lam` drops out entirely: the glucose requirement per unit of excess
     insulin measures **flux alone**, free of both the dispersion identity and L 674's Wald problem (the
     field ratio divides two endogenous outcomes of the same edit; a clamp does not). Davey's two numbers
     jointly imply this body's flux is about **2.85×** low — the model reaches his 9.8 g/h baseline only at
     ×4.08 basal insulin, where its during/baseline ratio has collapsed past his 3.12, whereas at the ×1.90
     where the ratio is exact the requirement is 3.44 (L 762). **Three routes then agree in SIGN**: this
     clamp 2.85×, L 680's glucose-moved-per-delivered-unit 0.63 (so 1.59×) and L 575's post-meal potency at
     matched spend 0.72–0.75 (1.33–1.39×). If the deficit really is flux and not `lam`, raising it costs no
     dispersion, which would break the trap that has blocked the prediction half since L 678.
     **WHY IT IS CLOSED REGARDLESS, and the evidence is already spent.** `si_norm` 1.0 IS this experiment:
     it raises cohort potency 8.7% and was measured on the e pool's 580 events, where it is **more damped on
     every outcome** — mean 1.55 against 1.33, TIR 1.54 against 1.28, t70 1.33 against 1.15, TIR rho halved
     to 0.09 (L 613). And that verdict SURVIVES L 702's control correction, which is worth stating since I
     checked it hoping otherwise: L 702/698's contamination was ARMS carrying `si_norm` 1.0 against a 0.92
     control, whereas in L 613's arm `si_norm` was the deliberate variable, so its comparison is the one
     place that pairing was correct. The structural reason is L 677/680 read together: Loop's DELIVERY
     response to an edit already matches the field's, so a more potent body simply gets delivered less
     insulin for the same target and the glucose response per log-unit of EDIT does not grow. **The
     controller absorbs a uniform potency gain exactly as `resid_m`'s refit absorbs a level gain** —
     L 597's lesson on the other axis, and the fifth structural reason this half resists a body change.
     **WHAT WOULD BE DIFFERENT**: a potency change the controller cannot absorb, i.e. one that does not
     move the body's steady-state insulin requirement. That is L 761's drift-versus-gain dichotomy again,
     and both corners are priced there, so nothing new is open. **The 2.85× is a FLAG, not a measurement**:
     Davey's subjects are adolescents, per-kg normalization of a clamp requirement across ages is not
     something this data settles, and our notes carry no insulin infusion rate for the study. Do not quote
     it as this body's potency error; quote it as a third sign-consistent route and as the reason a clamp is
     the right instrument if a potency question is ever reopened with better evidence.

767. **THE TIER-1 ADOPTION BAR IS UNUSABLE AT ANY AFFORDABLE DRAW COUNT, THE REFERENCE'S OWN QUOTED
     QUALITY IS OPTIMISTIC BY A THIRD, AND THE TWO ROWS THAT KILLED `act_frag` ARE THE NOISIEST IN THE
     SET.** Measured, not estimated: ten fresh kd2 draws (job 489, seeds 21000-49000 plus 13000/17000
     re-run because their cleaned dirs had lost `meal_response_labeled.csv` and scored on 46 rows against
     the others' 51), scored beside the three existing ones, **13 draws all on n = 51, zero excluded**.
     | quantity | mean over 13 draws | sd (12 df) | SE at n=3 | draws for 0.006 / 0.010 / 0.027 |
     |---|---|---|---|---|
     | tier-1 composite | **0.2195** | **0.0598** | 0.0345 | **397 / 143 / 20** |
     | weighted score | **0.3822** | **0.0340** | 0.0196 | 128 / 46 / 6 |
     **(1) THE REFERENCE IS WORSE THAN THIS OVERLAY SAYS.** Everything in the record is quoted against
     kd2's **0.3727 / 0.1653**, which are its three development draws. Over 13 draws it is
     **0.3822 / 0.2195** — tier 1 a third worse. Those three draws were a favorable sample, so **every
     candidate difference quoted against 0.1653 is quoted against a baseline 0.054 better than the
     reference's own expectation.** Re-quote the reference as 0.3822 +- 0.0094 and 0.2195 +- 0.0166 (SE at
     13 draws), and never compare a new arm's absolute tier 1 with the old 0.1653.
     **(2) THE BAR CANNOT BE MET OR FALSIFIED.** The standing bar is `tier 1 <= +0.000` and the differences
     candidates were declined on are `lw1` **-0.0007**, `cz2` **+0.005**, `act_frag` **+0.006**, `ly1`
     **+0.0267**. The first three need **~400 draws** to separate from zero; only `ly1`'s is affordable
     (20 draws, about an hour here). So `lw1`'s cohort PASS and `cz2`'s and `act_frag`'s FAILURES are not
     established in either direction, and writing a bar at the 0.000-0.010 scale on this composite was a
     pre-registration defect of mine. **Set a bar no finer than 2 sd / sqrt(planned draws).**
     **(3) WRITE BARS ON ROWS, NOT ON THE COMPOSITE — and know which rows are usable.** Per tier-1 row,
     sd over 10 draws, with the smallest difference resolvable at n = 3 beside it:
     `act_net20_hi` **0.227 (0.26)**, `act_net20` **0.211 (0.24)**, `tir` 0.167 (0.19), `meal_d3h` 0.152
     (0.18), `t180` 0.143 (0.17), `p_reach54` 0.124 (0.14), `bg_mean` 0.117 (0.14), `tdd` 0.113 (0.13),
     `lows_per_day` 0.106 (0.12), `min_below70` 0.096 (0.11), `t70` **0.084 (0.10)**, `carb_entries_per_day`
     0.077 (0.09), `t54` **0.057 (0.07)**. **The two ACTIVITY-RESPONSE rows are the noisiest in the whole
     tier-1 set**, and they are exactly where `act_frag`'s +0.048 draw-1 cost sat (L 705) — a contribution
     four times smaller than those rows' own between-draw sd. The guard rows `t54` and `t70` are the
     best-determined and are the right place for a pre-registered bar; the activity rows cannot carry one at
     any draw count this project will run.
     **(4) WHAT IT COSTS TO FIX A VERDICT.** At ~3 min per 112-person arm with post-processing, 143 draws
     (the 0.010 scale) is ~7 h of arms on this Mac and 397 (the 0.006 scale) is ~20 h. The simbox handoff
     (`docs/handoffs/2026-12-01-all-simbox-compute.md`, ~7x, donor data permitted under BAA) makes the
     latter ~3 h. **NOT STARTED: additive cohorts run on the Mac by Pete's standing instruction and a
     peer's handoff is not authority to move them.** The registered falsifier for this job was "an sd below
     ~0.020 would bring a re-decision inside this machine's reach"; it did **not** fire — the sd came in
     **1.7x LARGER** than L 767's own 2-df estimate of 0.0356, so the situation is worse than first
     recorded, not better.
     **(5) THE 2-df ESTIMATE WAS THE WHOLE PROBLEM, AND SO WAS MY READER.** The first version of this
     lesson carried sd 0.0356 and "141 draws", from three draws. Two degrees of freedom gives a 90%
     interval of roughly x0.4 to x2.0 on an sd, so that number could not bear the rule built on it — **do
     not quote a scatter from three draws as if it set a requirement.** And the per-row table above was
     wrong on first read: every row came out at sd exactly 0.0000, because I offset the header index by
     two in the very function whose comment says it keys on header names (L 663). Sd exactly zero across
     ten distinct draws is impossible, which is what caught it. **Third reader bug in one day** (L 765 has
     the other two): when a reader returns a degenerate statistic, suspect the reader before the data.
     **(6) THE `v0*` GLOB TRAP EXTENDS TO CLEANUP, and it bit this job's own tidy-up.** L 611 records that
     `lvl_resid.py` / `tdd_isf.py` glob `v0*` and so miss seeds >= 10000 entirely. Per-person dirs are
     `v{seed:05d}`, so a seed0 of 13000 writes `v13000...` and `rm -rf <arm>/v0*` matches **nothing** — it
     would have left ~8 GB of traces behind while reporting success, and under a looser glob could have
     matched the wrong thing. Use `v[0-9]*`. The trap is not confined to those two scripts: any tool,
     reader or shell line assuming `v0*` is wrong for every draw this lesson's own 10-draw design creates.
     The post-processing chain is clean of it — all 13 draws scored on n = 51, which is the gate that would
     have caught a partial `life_stats.csv` — so only the refit tools and hand-written cleanup are affected.
     **(7) THE CORRECTED TIER-1 PROFILE — where this reference is actually weak.** Mean gap over the 10
     fresh draws, largest first, with each row's own between-draw sd: `act_net20` 0.307 (0.211),
     `p_reach54` 0.300 (0.124), `act_net20_hi` 0.297 (0.227), `tir` 0.284 (0.167), `tdd` 0.283 (0.113),
     `lows_per_day` 0.273 (0.106), `t180` 0.234 (0.143), `t54` 0.233 (0.057), `bg_mean` 0.220 (0.117),
     `t70` 0.210 (0.084), `meal_d3h` 0.203 (0.152), `carb_entries_per_day` 0.151 (0.077), `min_below70`
     0.073 (0.096). **This replaces every three-draw characterisation of where the reference stands**, and
     it corrects a claim I committed earlier the same day: that kd2 "matches `act_net20_hi` almost exactly
     at 0.019". That was draw 1 alone; the 10-draw mean is 0.297, so the activity response has real
     headroom and the reference does not nail it. The error does not touch job 488's verdict — 2.840
     against a mean of 0.297 at sd 0.227 is still a tenfold blowout — but it is the same single-draw
     mistake this lesson is about, made while writing it. **The two rows with the most headroom are also
     the two with the most noise**, which is why they are a poor target despite the gap: closing 0.3 on
     `act_net20` would need ~8 draws to see at 2 SE, which is affordable, but any candidate whose effect
     there is under ~0.24 is unresolvable at three.

768. **AT TEN DRAWS THE CURRENT REFERENCE HAS AN ESTABLISHED, COHERENT COHORT DEFECT THAT THREE DRAWS
     CALLED NOISE: the twins run HIGH, spend MORE insulin, and produce TOO FEW LOWS and LESS TIME IN
     RANGE.** Signed normalized deviation from the donors, mean over job 489's ten fresh kd2 draws, with
     SE = sd / sqrt(10) and the deviation in SE units:
     | row | donors | twins p50 | signed d50 | SE | SE units |
     |---|---|---|---|---|---|
     | `t54` | 0.190 | **0.127** | **-0.124** | 0.024 | **5.2** |
     | `p_reach54` | 0.212 | **0.167** | **-0.256** | 0.041 | **6.3** |
     | `lows_per_day` | 1.000 | **0.862** | **-0.135** | 0.041 | **3.3** |
     | `t70` | 1.599 | **1.357** | **-0.107** | 0.033 | **3.2** |
     | `tir` | 71.88 | **68.95** | **-0.201** | 0.062 | **3.2** |
     | `tdd` | 38.70 | 42.98 | +0.252 | 0.032 | 7.9 |
     | `bg_mean` | 151.93 | 155.96 | +0.155 | 0.039 | 4.0 |
     | `act_net20` | -5.71 | -8.38 | -0.307 | 0.067 | 4.6 |
     | `act_net20_hi` | -12.60 | -12.40 | +0.021 | 0.122 | 0.2 |
     **ONE PICTURE, NOT SEVEN ROWS**: higher level, more insulin, fewer lows, less time in range — a body
     that needs more insulin to sit higher and still does not go low, which is the shape of a POTENCY
     deficit and is the same sign as L 575's 0.72-0.75 at matched spend, L 680's 0.63 per delivered unit
     and L 766's clamp 0.35. `act_net20_hi` is the one row that is NOT established (0.2 SE at sd 0.386).
     **IT CONTRADICTS TWO LOAD-BEARING ENTRIES, BOTH OF WHICH WERE POWER STATEMENTS.** L 607 removed
     "excess shallow lows" as a limit on a five-draw t70 bias of -0.004 at 0.02 SE; at ten draws on this
     reference t70 is established at **3.2 SE with the OPPOSITE sign to the original limit** — too FEW
     lows, not too many. And L 609 called the TIR deficit "not a defect: it is trait-draw sampling" from a
     between-draw sd of 2.19 at five draws; that sd is right and the conclusion was arithmetic about n, so
     at ten draws the same -2.9 TIR deficit is **3.2 SE and established**. Neither entry was wrong about
     its own numbers; both generalized "not resolved at n=5" into "not a defect", which is the error this
     lesson's neighbours are all about.
     **IT ALSO UNDERCUTS THE CURRENT REFERENCE'S OWN ADOPTION RATIONALE.** L 729 justified the renal cut
     partly on "the guard holds and converges on the donors: t54 0.168 -> **0.203** against their 0.190".
     That is a three-draw value. Over ten draws kd2's t54 is **0.127**, well BELOW the donors, so the
     convergence claim does not survive the draw count — the adoption still stands on its three
     independent evidence lines (L 729), but the guard sentence should be read as unrepresentative rather
     than as a check that passed.
     **WHAT TO DO WITH IT.** This is an established fidelity defect on the current reference and it is
     DIRECTIONAL, which is more than most rows here give: a candidate should RAISE the low side and TIR
     while LOWERING level and insulin, and the guard rows are the best-determined in the whole tier-1 set
     (`t54` sd 0.057, `t70` 0.084, L 767), so a bar can actually be written on them. Note the trap that
     makes this harder than it looks: the low-side rows are where every previous candidate was CHARGED,
     because the record read them as "twins already have too many lows". On these numbers that premise is
     inverted, so **re-read any candidate declined for adding low time against this table before assuming
     the decline holds** — `lw1`'s t70 +0.093 and `ly1`'s +0.315 were charged against a reference that
     is itself 3.2 SE BELOW the donors on t70.
     **(a) THE CONSEQUENCE FOR `cz2`, WHICH IS THE LIVE ONE.** In raw units the donors' t70 is 1.599 and
     kd2's ten-draw twins p50 is 1.357, so the reference sits **0.242 BELOW** them. Re-read the declined
     candidates' t70 moves against that: `lw1` +0.093 lands at 1.450, `cz2` +0.200 at 1.557 and `ly1`
     +0.315 at 1.672 — so **`lw1` and `cz2` move t70 TOWARD the donors and only `ly1` overshoots** (by
     0.073). The +0.36 guard is NOT mis-signed — it permits the full 0.242 correction with room — but the
     prose around it, and my own reporting, treated any positive t70 as a cost, which on these numbers it
     is not. **`cz2` is the candidate this re-opens** (L 742): score-level on five draws (0.3824 against
     0.3828), paired per-person instrument 8.434 -> 6.541, 81% of the 47 refit-uncovered donors' level
     error closed, against a tier 1 of +0.005 that L 767 shows needs ~400 draws to separate from zero and
     two registered gates that failed by hair's breadths (the 47's one-sided bar crossed to -1.34 where
     the magnitude landed, and the paired bar <= 6.5 came in at 6.541). Its t70 +0.200 and lows/day +0.140
     were the substantive reservation, and both now read as movement toward the donors. **L 742 already
     records that decision as Pete's; this strengthens the case rather than deciding it.** Two honest
     caveats: every candidate delta above was measured on three draws where t70's own between-draw sd is
     0.358, so +0.093 and +0.200 are not themselves established; and `cz2` deepens `resid_m`'s negative
     tail, which L 684 ties to the nocturnal-lows spread, so "toward the donors on the cohort median" is
     not the same as "right per person".
     **(b) THE ESTABLISHED LEVEL EXCESS IS MOSTLY THE REFIT'S COVERAGE LOTTERY, which is a derived
     prediction and it lands.** L 735 / L 740 measured that `resid_m`'s refit draws donors WITH
     REPLACEMENT, so **47 of 168 (28%) carry their pre-refit value and run +7.23 mg/dL above their own
     donors**, while the covered 121 sit at +0.74. That predicts a cohort level excess of
     0.28 x 7.23 + 0.72 x 0.74 = **+2.56 mg/dL** with nothing fitted. The independently measured ten-draw
     excess is **+4.03** (155.96 against 151.93), so the lottery accounts for about **64%** of it — the
     right order from an entirely separate measurement, with a third left over for the fitted group's own
     residual and for L 639's tail-widening. **So the established defect of (a) is not a new mystery: its
     level half is largely a known fit defect with a known fix**, and `cz2` is that fix (81% of the 47's
     error closed, L 742). It is also why the three-draw record missed it — the overlay reports kd2's
     median as "+1.4 ABOVE the donors" (L 729) where ten draws say +4.03, the same favorable-sample
     effect L 767 found in the composite.

769. **L 761's drift-or-gain dichotomy HAS A THIRD CORNER, and it is an existing, named, currently
     UNEVIDENCED factor: `egp_share`, the hepatic/peripheral split of insulin action.** Pete asked
     (2026-12-02) whether an existing factor could explain `resid_m`'s per-person offset, since a constant
     drift has no physiological account. The answer is yes for the offset and probably for much of the
     spread, and it needs no new term.
     **WHY IT IS A THIRD CORNER, verified at the call site.** `calibrate` (`person.py:166-176`) sets
     `se = egp_share * isf / isf_e1` and `si_d = (1 - egp_share) * isf / isf_d1`, then scales **both by a
     common `k` so the body's effective ISF still equals the person's MEASURED ISF**. So moving
     `egp_share` (a) adds no flux — nothing enters the glucose ODE as a source, so L 751's 0.105 t70 per
     mg/dL/h of sink does not apply; (b) changes no total potency, so it is NOT the insulin-gain
     heterogeneity L 759 measured as the cause of `lw1`'s change-half damping; and (c) is not a set-point
     shift. L 761's "no third place" was derived for terms that add a drift or scale the gain, and a
     REDISTRIBUTION between two insulin pathways with different glucose-dependence and different
     saturation is neither.
     **IT WORKS THROUGH AN ASYMMETRY, AND THAT BOUNDS IT.** Hepatic suppression saturates
     (`egp_ins = egp_b * min(max(1 - se*xe, 0), 1 + se)`, bounded at full suppression) while peripheral
     uptake keeps scaling with glucose (`xact * mm(g)`). **MEASURED (gate B, passed decisively): the
     FASTING level is insensitive to it — spread 0.000 mg/dL at p50 and 0.006 at p90 across the grid** —
     exactly as the ODE requires, since at `g = gb` and `I = ib` every deviation term vanishes. So it is a
     DYNAMIC lever on how well insulin clears excursions, never an equilibrium shift, which is also why no
     fasting-based probe will ever see it.
     **PROVISIONAL MAGNITUDE, with the gate failure now DIAGNOSED to my own metric.** Sweeping the ratio
     `se/si_d` and reproducing `k` operationally — bisecting a common multiplier until the body's own 1 U
     glucose drop is unchanged, because `calibrate`'s real inputs `isf_true` / `basal_true` are not in
     `person.pkl` — **`egp_share` 0.7 -> 0.9 is worth about +24 mg/dL of mean glucose at p50 [p10 +6.6,
     p90 +54.9]** over a fixed 3-meal day at unchanged potency. That is ample: `resid_m` is worth about
     -5.3 mg/dL of level at the cohort mean and -30 at p10 (mean -7.69 and p10 -43.8 mg/dL/h x L 755's
     0.69). Read it as a best estimate, not a registered result, for a reason a third probe pinned down:
     - **No saturation ceiling exists in the plausible range.** My hypothesis was that past some share the
       hepatic route saturates and the measured ISF becomes undeliverable (the shape of L 752's clip).
       **Refuted**: the person's own potency is reachable at shares 0.60 / 0.70 / 0.80 / 0.90 / 0.95 for
       **28, 28, 28, 28 and 27 of 30** people, and the two that fail, fail at their OWN share too, so they
       are pathological rather than ceiling-limited.
     - **The renormalization is well behaved and tight**: m = 1.331 / 1.194 / 1.000 / 0.721 / 0.515 across
       those shares, with p10-p90 inside about +-8%, and the identity at the person's own share is exact
       (m = 1.00000 for every reachable person).
     - **What actually broke the earlier gates is my POTENCY METRIC.** The 1 U max glucose drop is
       **non-monotone in the common multiplier for 3 of 30 people** (checked, not assumed), because a
       body pushed hard enough craters into counter-regulation and the realised drop plateaus or reverses.
       So it is unusable as a calibration target for ~10% of the cohort. `calibrate`'s own `k` does not
       have this problem — it is solved against `isf_e1` / `isf_d1` at a defined operating point, not
       against a simulated trajectory. **The registered magnitude therefore needs the probe rebuilt on
       calibrate's own ISF definition, reading `isf_true` and `basal_true` from the TEMPLATES.** Three
       iterations of this probe failed in three different ways (fabricated inputs, then a bracket, then a
       non-monotone target); the lesson is that **a renormalization target must be checked for
       monotonicity before it is bisected on**, which is one cheap loop.
     **WHY THIS IS A REDUCTION IN UNEXPLAINED CONTENT, which is the point.** `egp_share` is drawn
     `U(0.7, 0.9)` with the code comment marking the width `[J]` — judged, no evidence — while its own
     source gives a per-person spread: **Romeres 2025, nadir EGP suppression 44 +- 17%** after a mixed meal
     with the usual bolus. So fitting it per person to the donor's level would replace an unevidenced
     uniform draw AND a physiologically meaningless constant drift with ONE named, data-fitted,
     literature-bounded physiological parameter. L 686's null search for a measured cause of `resid_m`
     (111 and 102 candidate columns) does not count against it: that searched measured COLUMNS, and this is
     a latent parameter that was not among them.
     **THE OTHER HALF OF PETE'S ANSWER: the LOAD carries about a third of the cohort offset.** The twins'
     labelled glucose load is 1.10-1.14x the donors', in the unannounced part (104-110 g-eq/day against
     94.7, L 603), their TDD excess is +11% at ten draws (42.98 against 38.70) — the same size — and from
     L 604's dose point (a 30% cut moved the level ~7.4 mg/dL) cutting load to the donors' measured level
     is worth about **-3.0 mg/dL** against the ~8.4 that `resid_m` carries (L 725). Every previous load
     test kept `resid_m` fitted so the refit handed the gain back (L 604, 629), which is circular when the
     point is to REPLACE it.
     **WHAT STILL CANNOT BE EXPLAINED**: about a quarter of people have POSITIVE `resid_m` and need glucose
     ADDED, and L 678 established that no knob raises the insulin-independent glucose input — the ODE's
     deviation form forbids it. Load can only come down. `egp_share` moves both ways, which is one more
     reason it is the better candidate. **NOT RUN: the real test is a cohort arm with `egp_share` fitted
     per person to the donor's level and `resid_m` dropped, which is a reference-level change and Pete's.**
     **MEASURED ON THE REAL CODE PATH (job 490) AND THE REGISTERED PREDICTION LANDED: it carries the
     cohort offset and NOT the tail.** Three 112-person arms at fixed `egp_share` 0.65 / 0.75 / 0.85
     through `cohort.py:40`, all gates passed (knob in every `cohort.json`; `truth.bg` differs for 112 of
     112 between every pair of arms and against the reference). Cohort medians, seed0 1000:
     | arm | bg_mean | TDD | TIR | t70 | t54 | bg_cv |
     |---|---|---|---|---|---|---|
     | donors | 151.93 | 38.70 | 71.88 | 1.599 | 0.190 | 34.65 |
     | kd2 (U(0.7,0.9)) | 153.57 | 42.81 | 71.01 | 2.075 | 0.219 | 37.29 |
     | `es65` | 145.77 | 40.20 | 74.11 | 2.200 | 0.270 | 36.21 |
     | `es75` | 149.55 | 41.30 | 72.76 | **1.858** | **0.183** | 36.18 |
     | `es85` | 156.91 | 42.67 | 68.17 | 1.973 | 0.231 | 36.76 |
     **d(level)/d(egp_share) = +55.7 mg/dL per unit**, with d(TDD) +12.35 U/day and d(TIR) -29.7 points
     per unit. Against the bars registered before the run: carrying the ten-draw cohort level excess of
     4.03 mg/dL needs a share change of **0.072**, inside half the evidenced range (0.165) — **PASSES**;
     carrying the p10 tail person's 30 mg/dL needs **0.539** — **FAILS**, as predicted. So `egp_share`
     explains the cohort-wide offset half of `resid_m` and cannot reach the tail.
     **THE UNREGISTERED FINDING, and it is the interesting one: the level, TDD, TIR and both guard rows
     move TOGETHER toward the donors as the share falls.** `es75` beats the reference on five rows at once
     — bg_mean 153.57 -> 149.55, TDD 42.81 -> 41.30, TIR 71.01 -> 72.76, t70 2.075 -> **1.858** and t54
     0.219 -> **0.183** against the donors' 0.190 — which is the triple L 605 / L 629 declared unreachable
     ("TDD cannot be moved by any component while `resid_m` is fitted to the level alone", five sightings).
     It is reachable here because `egp_share` is not fighting the fit: it changes how effectively the
     SAME calibrated potency clears excursions, so Loop needs less insulin for a lower level rather than
     the fit handing the insulin back.
     **THREE CAVEATS, two of them registered.** (i) ONE DRAW (seed0 1000), and L 767 measured the
     reference's own tier-1 sd at 0.0598 — so the absolute rows are a single sample and only the
     DERIVATIVE, a within-draw paired contrast, is well determined. (ii) These arms COLLAPSE the per-person
     draw to a constant, removing the trait variance `egp_share` currently contributes, which is registered
     confound (Z4) and is visible as `bg_cv` 37.29 -> 36.2-36.8; part of the spread-row gain is that
     collapse, not the mechanism. (iii) UNREFIT — `resid_m` still carries kd2's values, so by L 597 these
     level gains are not a verdict. But that is the POINT here rather than a flaw: the proposal is to
     REPLACE `resid_m`'s offset with a fitted `egp_share`, not to add one on top of the other.

770. **`egp_own` DECLINED as a full replacement for the drift — in the registered failure mode — but the
     mechanism is CONFIRMED and it absorbs 39% of the cohort offset. The binding constraint is the
     EVIDENCED RANGE, not the mechanism.** Pete asked for the unexplained constant drift to be explained
     by existing factors (2026-12-02) and approved this test. Job 491: `resid_m` zeroed for all 168 donors,
     `egp_share_own` fitted in its place over three `tmpl_cycle` rounds at four instances per donor (so
     every donor is covered — L 735/740's lottery closed, `twins 168` every round), gain 0.74 (L 741's
     reliability at k=4), fitted on the donors' ODD blocks. Code `egp_own`, off by default, frozen at
     a15e7656. Every gate passed: knob live in all four `cohort.json`s, `resid_m` zero and every other kd2
     column untouched, and `truth.bg` differing for 112 of 112 against each matched reference draw.
     **THE FIT WORKS AND THE LEVER'S AUTHORITY IS INDEPENDENTLY CONFIRMED.** |gap| p50
     **15.78 -> 6.77 -> 6.75** with twin-donor rho **0.611 -> 0.817 -> 0.813**, converged. And the slope the
     fit measures BETWEEN rounds is **+59.87 mg/dL per unit share** against job 490's independently
     measured **+55.7** — agreement within 7% from two different instruments, which settles the magnitude.
     On the comparable all-168 fresh-instance instrument kd2's own per-donor level reads |gap| p50 13.1 at
     rho 0.67 (L 740), so **a named physiological parameter holds the donors' levels about twice as well as
     the unexplained drift did** on that instrument.
     **AND IT LOSES ON THE COHORT, consistently and outside the noise.** Score 0.3727 -> **0.4197**
     (+0.047, worse on 3 of 3 draws, against L 767's score sd 0.0340); tier 1 0.1653 -> **0.2520**
     (+0.087, worse on 3 of 3, against sd 0.0598). Both established, not unresolved. Draw 1 rows against
     the donors: bg_mean 153.57 -> **158.30** (donors 151.93), TDD 42.81 -> **44.11** (38.70), TIR
     71.01 -> **69.20** (71.88), t70 2.075 -> **1.090** (1.599), t54 0.219 -> **0.092** (0.190),
     lows/day 1.000 -> **0.667** (1.000). **Every one of those moved the WRONG way against L 768's
     established direction** (level down, insulin down, TIR up, lows up).
     **WHY, and it is the registered reason (W5).** The evidenced range [0.62, 0.95] — Romeres 2025's
     44 +- 17% mapped through L 195 — cannot reach the strong-sink tail. I predicted 68 of 168 at the clip
     from `resid_m * 0.69 / 55.7`; the realised fit clips **104 of 168**, because the level gap with the
     drift removed is wider than that arithmetic implied (gap p10 -36.1 against a predicted -30.5). So
     62% of donors end at a bound carrying an uncorrected level error, the cohort ends HIGHER than kd2,
     and the low side collapses — which is L 684 from the other side: `resid_m`'s negative tail is what
     PRODUCES the lows (night t70 by |`resid_m`| quartile 0.54 / 0.21 / 1.29 / 7.58%), so removing the
     drift removes them.
     **WHAT IT IS WORTH, QUANTIFIED.** The cohort-wide offset went from a mean gap of **-8.61 to -5.24**
     mg/dL across the fit, so `egp_share` absorbs **39%** of it, and the drift still needed on the
     remainder is about **-7.6 mg/dL/h at the mean** against kd2's -10.075. Taken with the load — measured
     1.10-1.14x the donors' and worth about -3.0 mg/dL of the ~8.4 the drift carries, i.e. ~35% (L 769) —
     **the two named factors together could account for most of the COHORT OFFSET and none of the
     per-person TAIL.** That is the precise answer to Pete's question: the half of `resid_m` that L 725
     called "a cohort-wide offset dressed as per-person variation" is explainable by named factors; the
     per-person spread is not, and it is the same half L 686 searched 111 and 102 columns for in vain.
     **THE NEXT STEP, registered here before running: the HYBRID** — `egp_own` fitted for what it can
     carry plus a refitted `resid_m` on the remainder, which should be ~25-40% smaller in mean than kd2's.
     Under Pete's own adoption rule ("level on the measures but better explained is a win") that is the
     shape that could qualify: equal fidelity with less unexplained content. **Full replacement is closed.**

771. **THE DRIFT-VERSUS-FIDELITY TRADE IS NOW A MEASURED CURVE, AND ONE POINT ON IT BEATS THE REFERENCE
     ON BOTH AXES: `hy_r2`.** Jobs 492/493/494, after L 770 closed full replacement. `egp_share_own`
     fitted per person (job 491's eg_r3 template) with `resid_m` then REFITTED on the remainder, read at
     each of the three refit rounds. Nothing in `lvl_resid.py` penalises drift SIZE — its objective is the
     level gap alone — so each round buys level convergence with more drift, and the rounds are three
     points on one curve. Three fresh draws each (112 people, seeds 1000/5000/9000), all gates passed.
     | arm | score | Δ | tier 1 | Δ | `resid_m` mean | \|`resid_m`\| mean | bg_mean | t54 | t70 | TIR | TDD |
     |---|---|---|---|---|---|---|---|---|---|---|---|
     | kd2 | 0.3727 | — | 0.1653 | — | −10.075 | 16.58 | 153.57 | 0.219 | 2.075 | 71.01 | 42.81 |
     | `hy_r1` | 0.3857 | +0.0130 | 0.1963 | +0.0310 | **−3.287** | **6.45** | 153.20 | 0.146 | 1.412 | 70.79 | 43.63 |
     | **`hy_r2`** | **0.3657** | **−0.0070** | **0.1577** | **−0.0077** | **−9.382** | **15.03** | **150.44** | **0.176** | **1.833** | **72.51** | 43.91 |
     | `hy_r3` | 0.3733 | +0.0007 | 0.1717 | +0.0063 | −12.187 | — | 152.53 | 0.181 | 2.139 | 71.10 | 43.67 |
     | donors | | | | | | | 151.93 | 0.190 | 1.599 | 71.88 | 38.70 |
     **`hy_r2` is better than the reference on score, tier 1, bg_mean, t54, t70 and TIR, and worse only on
     TDD, while needing 7% less drift at the mean and 9% less in magnitude.** Read the margins honestly:
     −0.0070 and −0.0077 are well inside L 767's measured scatters (0.0340 and 0.0598), so the claim is
     **level with the best estimate favouring it**, not "better" — but it is the first candidate in this
     record to be level-or-better on BOTH halves of Pete's adoption rule at once, since the "better
     explained" half has never been satisfied before.
     **THE CURVE IS THE DELIVERABLE.** `hy_r1` needs **a third** the drift (|`resid_m`| mean 6.45 against
     16.58) and pays 0.013 of score, 0.031 of tier 1 and a low side that falls further below the donors
     (t54 0.146, t70 1.412 against 0.190 and 1.599) — which is L 684 from the other side, since the
     drift's negative tail is what PRODUCES the lows. `hy_r3` is the fidelity end, dead level on score
     with t54 0.181, and needs MORE drift than kd2. So the cost of removing unexplained content from this
     model is now priced rather than argued: **about 0.013 of score and 0.031 of tier 1 per two thirds of
     the drift removed**, and the middle of the curve is free.
     **WHAT `hy_r2` ACTUALLY IS**: `egp_share_own` fitted per person (median 0.679, 104 of 168 at the
     evidenced bounds) plus `resid_m` refitted twice at gains 0.60 then 1.39. One unevidenced uniform draw
     (`egp_share` U(0.7,0.9), width [J]) is replaced by a per-person value bounded by Romeres 2025's
     44 ± 17%, and the drift it sits beside is smaller than the reference's.
     **TWO HONEST CAVEATS.** (i) The second round's gain was the fitter's own adaptive `1.0/slope` = 1.39,
     not a chosen value — L 741/742 put the shrinkage-optimal gain near 0.60 and called 1.20 twice too
     high, so `hy_r2` sits at a gain the record argues against and a deliberately-damped two-round fit
     might land better still. That is a loose end, not a defect in the result. (ii) TDD is worse on every
     point of the curve (43.6–43.9 against kd2's 42.81 and the donors' 38.70), and TDD is the one robustly
     established bias in this model (L 602, bias/SE +4.98). **IT OWES ITS CHANGE HALF**: `--enable egp_own`
     reaches both pools, so L 743's template-only exemption does not apply — the `lw1` lesson (L 758),
     where a candidate passed every cohort bar and then gave back the one row kd2 matches the field on.

772. **`egp_own` DECLINED ON THE CHANGE HALF, my prediction refuted — and the closure now GENERALISES:
     it is neither heterogeneity nor potency, but the DISTRIBUTION of insulin's effect in glucose.**
     Job 495, the arm `hy_r2` owed (L 771). A constant `egp_share` = 0.679 (the pilot fit's median) on the
     e pool's 588 events against the matched `rcl1e` control. Gates passed: the enable dict carries
     `egp_share` as a JSON **float** (frozen655's `cohort.py:37` drops a non-float silently — L 655's trap,
     checked explicitly) and `truth.bg` differs for **1176 of 1176** event-arms.
     | row | `rcl1e` | `ege1` | level-only expectation | \|Δ−1\| control | \|Δ−1\| arm | worsening |
     |---|---|---|---|---|---|---|
     | mean | 1.33 | 1.33 | 1.37 | 0.33 | 0.33 | +0.00 |
     | TIR | 1.37 | 1.45 | 1.40 | 0.37 | 0.45 | +0.08 |
     | **t70** | **0.97** | **1.16** | **1.01** | 0.03 | 0.16 | **+0.13** |
     | t54 | 0.74 | 0.67 | 0.77 | 0.26 | 0.33 | +0.07 |
     **t70's distance from the field goes 0.03 -> 0.16 against a registered bar of 0.10: FAILS**, and the
     level-only expectation is 1.01 against the observed 1.16, so the FORM carries it rather than the arm's
     own −4.6 mg/dL level drift (L 638's correction). For scale, `lw1` worsened t70 by +0.30 and this is
     **43% of that** — smaller, still over the bar. So `hy_r2` is a PILOT-ONLY candidate exactly as `lw1`
     is, whatever its cohort numbers, and **kd2 stays the reference**.
     **MY REGISTERED PREDICTION WAS THAT IT WOULD HOLD OR IMPROVE, and it is refuted** — which is the
     valuable part, because the reason it was wrong closes more than this arm. L 759 attributed `lw1`'s
     damping to per-person insulin-GAIN heterogeneity as such. That explanation **cannot** cover `ege1`:
     the share here is a CONSTANT, so there is no heterogeneity at all, and `calibrate` pins every
     person's total potency to their measured ISF, so the gain is unchanged. Two mechanistically different
     interventions — one scaling total potency per person, one redistributing it at fixed potency and no
     spread — damp the same row. **The common cause has to be that both change WHERE IN GLUCOSE insulin's
     effect falls, and the t70 change response objects to that.**
     **AND THERE IS A MECHANISM, not a mystery.** A lower `egp_share` moves effect from the hepatic channel
     (bounded, but acting at any glucose) to the peripheral one (`xact * mm(g)`, proportional to glucose and
     ∝ g below Gb under `low_prop`). So insulin's effect FADES as glucose falls, and an insulin increase
     therefore buys less extra low time: the twins' t70 response drops +2.05 -> **+1.68** against the
     field's +2.00. **That is the same property that made the cohort look better** — fewer lows, t54 and
     t70 closer to the donors (job 490's es75, job 494's `hy_r2`) — so the cohort rewards a
     self-protecting low end while the change half punishes it. The two-halves trade in its sharpest and
     first mechanistically explained form.
     **CONSEQUENCE FOR THE DIRECTION.** Three distinct per-person level mechanisms have now failed the
     change half — `lvl_own` scaling potency (L 758), `gb_own` as a rest point (declined earlier on the
     cohort guard), and `egp_own` redistributing at fixed potency — and the third failure is for a reason
     that subsumes the first. **L 761's dichotomy should be read as a TRICHOTOMY that is closed anyway:**
     add flux, scale the gain, or redistribute the gain in glucose; the first is cohort-expensive, the
     second and third are change-half expensive. What is NOT ruled out is a level mechanism that leaves
     insulin's glucose profile alone entirely — which, given `calibrate` pins the total and the ODE's
     deviation form forbids raising insulin-independent input (L 678), there may be no room for.
     **WHAT SURVIVES AND IS WORTH KEEPING**: the trade curve of L 771 (the price of removing unexplained
     drift, now quantified), `egp_own` as a working switch for per-person level fidelity where that is the
     question (as `ex_abs` is for exercise), and L 769's measurement that the hepatic/peripheral split
     carries +55.7 mg/dL of level per unit at no flux and no potency cost. **NOT tested**: the per-person
     heterogeneity on the change half, which needs an e-pool fit of 457 donors — but since the CONSTANT
     version already fails the bar, that test can only make it worse.

773. **NEW GOAL (Pete, 2026-12-02): get rid of `resid_m` by adjusting other named components. FIRST
     RESULT, and it is positive where L 686 was null: about 35% of the core's per-donor level error IS
     predictable from measured donor data, out of sample.** Job 491 ran the cohort with `resid_m` = 0 for
     all 168 donors on `tmpl_cycle` at four instances each, so every donor has the realised level error of
     the named core: gap = donor's own 13-day-block median minus the twin's, **mean −8.92, p50 −7.94,
     p10 −36.6, p90 +15.8, sd 21.74 mg/dL** (against kd2's own `resid_m` mean −10.08, sd 25.41; the two
     correlate at rho +0.490, so the fitted term and the realised error are related but not the same
     quantity — which is why this is not L 686 again. L 686 searched for a correlate of `resid_m` ITSELF,
     a fitted value carrying its own fit noise; this is the error a replacement must actually reproduce).
     **RIDGE ON 91 NUMERIC TEMPLATE COLUMNS, 5-FOLD CROSS-VALIDATED: out-of-sample R^2 = +0.355** at
     lambda 100 (+0.235 at 10, +0.187 at 1000, −0.127 at 1 where it overfits). Out of sample, so this is
     signal and not the 91-column fit flattering itself.
     **EIGHT COLUMNS CLEAR BONFERRONI** (alpha 5.49e-4 for 91 tests), and the sign convention is
     gap = donor − twin, so NEGATIVE means the twin runs ABOVE its donor:
     `t70` **−0.473**, `csf_sd_mult` **−0.472**, **`gb_own` +0.423**, `rescues_per_day` −0.385,
     `t54` −0.360, `corr_bg_med` +0.322, `tir` −0.278, `free_boluses_per_day` −0.272.
     Read them for what they are: `t70`, `t54`, `tir` and `rescues_per_day` are the donor's own OUTCOMES,
     so they are symptoms — they say the core fails to reproduce low-prone donors' low levels, which is
     L 445/598's standing "twins of tight-control donors run high" from the other side. **`gb_own` is the
     one that is a CAUSE and a named component**: the donor's own measured glucose on quiet nights
     (median CGM 00-06 h local, no carb entry or manual bolus in the prior 4 h, outside labelled pulses),
     p10 99.0 / p50 121.0 / p90 146.6, sd 22.3 — a **47.6 mg/dL** per-person spread, ample for the ±30
     mg/dL of level `resid_m` carries.
     **AND ITS PREVIOUS DECLINE DOES NOT TRANSFER.** `gb_own` was run as `gw2` and declined on the guard
     because it ADDS sink (L 744/750) — but that was on top of `resid_m`, which was already supplying
     sink. With the drift removed its sink is not additive, it is the REPLACEMENT, and the net is
     comparable or smaller. The arithmetic that declined it is not the arithmetic of this goal. It also had
     the largest level gain ever measured here (compression slope → 1.075).
     **So the direction for the new goal is a named per-person REST POINT rather than a fitted drift**, and
     the first arm is `gb_own` with `resid_m` = 0. What that cannot be expected to do is the change half:
     a rest point is a flux term, which L 761's trichotomy prices as cohort-expensive, and L 772 found the
     change half objects to redistributing insulin's effect too — so this goal may end at "the cohort half
     is explainable, the change half constrains which explanation is allowed".

774. **ADDITIVE COHORT ARMS ARE BIT-IDENTICAL BETWEEN THE MAC AND THE SIMBOX, so frontier's
     one-machine-per-comparison rule does NOT bind this role — simbox arms can be read straight against
     this record's published numbers.** First additive arm on the box (jobs 497/499, kd2's exact
     configuration at seed0 1000, 112 people, the Linux build `loop-eval-447d6869`): against the Mac's own
     kd2 arm, **exact for 112 of 112 people on bg_mean, TIR, t70 and t54 — |diff| p50 and max both
     0.000000.** Not 1e-6, zero.
     That is far tighter than the handoff's 92-99% bit-agreement for GENERATOR runs and than adaptive's
     ~1e-6 for theirs, and the reason is structural: this model's body and plant are pure Python/numpy
     float64 and the controller is a deterministic Swift binary, so the whole chain reproduces. **The
     practical consequence is large: no separate reference draws are needed on the box**, the Mac's 13 kd2
     draws and every published figure here transfer, and the cost of using simbox for additive halves.
     **Still check it per workload** — this is a 14-day closed-loop cohort arm; a different code path
     (anything touching torch, threads or a different BLAS) has no claim on this result.
     **SETUP NOTES so the next person does not rediscover them.** No Swift build is needed: the body is
     Python and only the controller is the binary, so an existing Linux build serves if it accepts the
     plant flags (`loop-eval-447d6869` does). What additive needs pushed, beyond the obvious templates and
     a frozen tree, is **`runs/2026-08-25-distributions/*.csv`** — `validate` reads a dozen of them
     (`wholerecord.csv`, `cohort.csv`, `compare*.csv`, `delivery.csv`, `meal_response*.csv`, …) and the
     whole set is 2.6 MB. I discovered them one failure at a time; push the lot. The cohort itself
     completed fine on the first try — only the post-processing failed — so a missing donor-statistics file
     costs the validate step, not the sims.
     **AND AN ADDITIVE ARM DOES NOT FILL THE BOX — MY JOB SHAPE WAS WRONG (frontier, 2026-12-03).** Job
     502 ran 33 min at **18% CPU**, about 12 concurrent sims against the box's 188 target, for two reasons
     both of which are mine: a draw is only 112 people so `--par 112` cannot fill 192 cores, and each
     draw's `validate` / `meal_response` / `lifestats` ran SERIALLY with the box otherwise idle, which on a
     30-draw chunk is most of the wall clock. On workmac neither matters — `--par 8` is the etiquette cap
     and post-processing is a small share of an 8-wide job — so **the habit transfers badly and silently**.
     Fix either way: send each draw's post-processing to the background (`( validate; meal_response;
     lifestats ) &` with a `wait` before the gates) so the next draw's sims start immediately, or better,
     run 2-3 draws at once (`xargs -P 3` over the seeds at `--par 62` each) so the sims themselves fill the
     box. Roughly 3x on the chunk. **Check utilisation on a shared machine rather than assuming a job that
     works locally scales** — `loadreport.sh` reports it per job and I had not looked.

775. **`resid_m` CAN BE REPLACED BY THREE NAMED, MEASURED TERMS, and the replacement is BETTER than the
     fitted drift on held-out per-donor level and on donor ranking. What it still under-produces is DEEP
     lows.** Jobs 503/504 on the simbox, `resid_m` = 0 for all 168 donors throughout. The two halves of
     the drift turned out to be complementary, which is what made this work:
     * **WHO — `gb_own`**, the donor's own measured quiet-night rest point (median CGM 00-06 h, no carb
       entry or manual bolus in the prior 4 h, outside labelled pulses). Alone it matches kd2's held-out
       per-donor level (|gap| p50 **13.12** against 13.1) and RANKS donors better (rho **0.752** against
       0.67) — a measured term equalling a fitted one — but leaves an **11.68 mg/dL cohort offset**
       (bg_mean 163.61 against the donors' 151.93), which collapses the low side and costs +0.077 of score.
     * **HOW MUCH — `egp_share` + the LOAD**, neither of which can reach the per-donor tail and both of
       which act on exactly that offset: `egp_share` at +55.7 mg/dL per unit (L 769) and the load at
       ~0.247 mg/dL per % cut (L 603/604). Sized with nothing fitted: `egp_share` 0.80 -> **0.62** (the
       evidenced floor from Romeres 2025's 44 ± 17%) = 10.03 mg/dL, remainder 1.65 -> `unl_mult` **0.933**,
       a 6.7% cut inside the measured 10-14% excess.
     **THE HELD-OUT RESULT, which is what this direction exists for** (nothing in the arm is fitted —
     a measured rest point, a constant at its evidenced floor, and a scalar):
     | | held-out \|gap\| p50 | mean gap | rho | fitted drift |
     |---|---|---|---|---|
     | kd2 | 13.1 | — | 0.67 | yes, `resid_m` |
     | `resid_m` = 0 alone | 15.78 | — | — | none |
     | `gb_own` alone | 13.12 | −11.33 | 0.752 | none |
     | **all three** | **10.45** | **−0.31** | **0.774** | **none** |
     The offset closes to −0.31 mg/dL (the registered point prediction was the donors' 151.9) and the
     per-donor level is **20% better than the fitted drift achieves**, on blocks nothing here has seen.
     **THE COHORT COST: score +0.0103, tier 1 +0.0383.** Score is inside L 767's sd of 0.0340 and counts
     as level; tier 1 is at the edge of what three draws resolve and is worse. **And the cost is ONE
     THING** — draw-1 gaps: `t54` 0.152 -> 0.309 (0.118 against the donors' 0.190), `p_reach54`
     0.142 -> 0.361 (0.156 against 0.212), `lows_per_day` 0.053 -> 0.205 (0.833 against 1.000), plus
     `meal_d3h` 0.267 -> 0.427. Against that it WINS on `t70` (0.226 -> 0.157; 1.333 against kd2's 2.075),
     `tir` (0.083 -> 0.071), `min_below70` (0.128 -> 0.023), `act_net20`, `bg_mean` and
     `carb_entries_per_day`. **So the replacement gets the level, the ranking, TIR and t70 better than the
     drift and under-produces DEEP lows** — L 684 read forward: the deep lows came from `resid_m`'s extreme
     negative tail, and a rest point is SMOOTH where the drift was spiky. The missing ingredient is named
     precisely: per-person variation with a HEAVY NEGATIVE TAIL, not more level authority.
     **WHAT IS NOT TESTED AND SHOULD NOT BE ASSUMED: the change half.** `egp_share` at a constant 0.679
     already worsened t70's distance from the field 0.03 -> 0.16 against a 0.10 bar (L 772), and 0.62 is a
     BIGGER shift, so the most likely outcome is that this trades the cohort half for the change half
     again. Until a change arm runs this is a pilot-only candidate however good the held-out level is.
     **NEXT**, in order: (a) the change arm, because it can kill the whole thing; (b) if it survives, the
     deep-low deficit, where the specification is now sharp — a named per-person mechanism with a heavy
     negative tail, which `pump_off` (B16, the person's own pump suspends, L 699/709) is the obvious
     candidate since an interruption is spiky by construction and is already wired and evidenced.

776. **THE DEEP-LOW DEFICIT THAT THE NAMED REPLACEMENT LEAVES IS A SPREAD DEFECT IN A MINORITY, AND IT IS
     PREDICTED BY THE DONOR'S OWN RESCUE RATE AND VARIABILITY — not by anything a sink or an interruption
     supplies.** Derived from the per-donor deficit of job 504's three-term arm (gb_own + egp_share 0.62 +
     unl_mult 0.933, `resid_m` = 0), 145 paired donors over three draws, against each donor's own 13-day
     block medians:
     | row | donor p50 | twin p50 | deficit p50 | worst 10% carry | worst 25% | share > 0 |
     |---|---|---|---|---|---|---|
     | `t54` | 0.214 | 0.178 | **0.000** | **64.3%** | 89.5% | 0.48 |
     | `p_reach54` | 0.200 | 0.183 | 0.011 | 40.9% | 76.8% | 0.52 |
     | `lows_per_day` | 1.077 | 0.944 | 0.003 | 45.7% | 80.2% | 0.50 |
     **The median donor's low side is already right** (deficit 0.000) and HALF the donors have a SURPLUS;
     the worst quartile carries 80-90% of the total. So the cohort reading that motivated this — "t54 0.118
     against the donors' 0.190" — is a median-of-arm statistic concealing a spread defect, the same shape
     as L 685's night-lows finding. **A cohort-wide low-side mechanism is therefore the wrong class of
     answer regardless of its sign.**
     **IT IS PREDICTABLE FROM MEASURED DATA**: 5-fold cross-validated ridge over 93 numeric template
     columns gives out-of-sample R^2 **+0.233** for the t54 deficit and **+0.373** for lows/day, with the
     same two columns leading both and clearing Bonferroni (alpha 5.4e-4): **`rescues_per_day` +0.504 /
     +0.451** and **`bg_cv` +0.448 / +0.420**, then `csf_sd_mult`, `twin_isf_mult`, `rescue_bg_med` and
     `resid_f`. So the donors whose deep lows the twins miss are the HIGH-VARIABILITY, FREQUENTLY-RESCUING
     ones, and the missing ingredient is **per-person VARIABILITY**. That retrodicts L 712: `resid_mult_f`
     1.75 took t54 from 0.148 to **0.411** — the right direction, rejected for overshooting `bg_cv`
     cohort-wide — which is exactly what a cohort-wide setting of a per-person quantity does.
     **AND IT CORRECTS MY OWN WRONG-SIGNED ARM.** L 775 specified "per-person variation with a heavy
     negative tail" and I reasoned from the component list to `pump_off` (B16), queueing job 507. That is
     wrong twice over: `pump_off` STOPS the pump (`world.py:1004` drops queued doses), so it REMOVES
     insulin and produces FEWER lows — and it is an interruption, not a variability term. My own
     pre-registration for that job said "`pump_off` adds sink, so it will also LOWER the level", the exact
     opposite of what the component does. Killed and cleaned before it finished. **The lesson is the
     method, not the component: when the target is a per-donor deficit, derive the mechanism from the
     per-donor deficit vector** — as L 773 did for the level and this entry does for the low side — rather
     than from the component registry, which carries each term's description but not its sign in context.
     Fourth direction error of the session; the first three were caught by gates, this one by Pete asking
     what the component was.
     **THE OPEN TENSION, stated plainly because it is the goal's crux**: the obvious carrier of per-person
     variability is the dynamic residual (`resid_mult` / `resid_f`, currently 0 at this reference), and that
     is unexplained content of a different flavour — trading a fitted drift for a fitted disturbance is not
     progress toward "get rid of `resid_m`". The question worth testing is whether a NAMED source can carry
     it: meal-size spread (`csf_sd_mult`) and the unannounced load are already per-donor, so the test is
     whether their MEASURED per-person spread is large enough to produce the missing deep lows in the right
     quartile. That is the next arm, and it is a measurement before it is a candidate.

777. **`resid_m` WAS SECRETLY CARRYING PER-PERSON VARIABILITY AS WELL AS PER-PERSON LEVEL, and the named
     replacement only replaces the level part. Per-person VARIABILITY is MORE compressed than per-person
     LEVEL — a separate defect this record did not have.** Twin regressed on its own donor, 145 paired
     donors over three draws (1.000 = no compression):
     | arm | `bg_cv` slope | r | `bg_mean` slope | r |
     |---|---|---|---|---|
     | kd2 (fitted drift) | **+0.642** | 0.585 | +0.785 | 0.789 |
     | three named terms (L 775) | **+0.495** | 0.526 | **+0.819** | 0.777 |
     **So (a) `bg_cv` compression is worse than `bg_mean` compression even on the reference** — 0.642
     against 0.785, where L 744 recorded only the level figure and no one had measured the variability one;
     and **(b) the named replacement IMPROVES the level transfer (0.785 -> 0.819) and WORSENS the
     variability transfer (0.642 -> 0.495).** The mechanism is plain once seen: a large per-person constant
     drift does not only move a twin's mean, it makes that twin's glucose swing more, so `resid_m` was
     doing double duty. `gb_own`, `egp_share` and the load are all SMOOTH — they shift a level without
     adding per-person swing — so the replacement is a strictly partial substitution and the deficit it
     leaves is exactly the half it never addressed.
     **THIS IS THE CAUSE OF L 776's DEEP-LOW SPREAD DEFICIT, measured.** Donors split into quartiles by
     their t54 deficit: the twins' own `bg_cv` is nearly CONSTANT across them (34.81 / 33.97 / 35.10 /
     35.38) while the donors' runs 30.56 / 33.02 / 35.70 / 38.65. So low-variability donors get twins that
     are too variable (Q1 cv deficit −4.25, and those twins have a t54 SURPLUS of 0.424) and
     high-variability donors get twins that are not variable enough (Q4 +3.27, t54 deficit +0.598). The
     deep lows follow the variability, in both directions. **That also means the deficit is not a low-side
     defect at all** — it is the low-side symptom of a variability-transfer defect, which is why a low-side
     mechanism was the wrong class of answer (L 776) and why `pump_off` was wrong twice over.
     **WHAT THE GOAL NOW NEEDS, precisely.** To remove `resid_m` entirely, something must carry per-person
     VARIABILITY from 0.495 toward 1.000, in addition to the level terms already found. The named
     per-person candidates are `csf_sd_mult` (the donor's own meal-glucose spread, ALREADY fitted per donor
     and at full weight `csf_sd_w` 1.0 — so it is in use and insufficient), the unannounced load's
     per-person variability, and activity. **Measure the headroom in each before building**: a correlate
     that is already in use at full strength means its GAIN is too small for those people, not that the
     term is missing, and that is a different fix. The alternative carrier is the dynamic residual
     (`resid_mult` / `resid_f`, 0 at this reference), which L 712 showed moves t54 the right way
     (0.148 -> 0.411 at `resid_mult_f` 1.75) and overshoots `bg_cv` cohort-wide — the signature of a
     cohort-wide setting of a per-person quantity. Keyed per person to the donor's own measured `bg_cv` it
     would be the obvious fix, and it would also be a FITTED disturbance replacing a fitted drift, which is
     not progress toward "get rid of `resid_m`" unless a named source can be shown insufficient first.
     **WHICH IT IS, MEASURED: a GAIN problem on a channel that already exists, plus a structural reason
     the model's variability does not track the donor.** Authority of each named per-donor input over the
     twin's own `bg_cv` (Spearman, 145 donors, three draws), beside the same input's correlation with the
     DONOR's `bg_cv`:
     | input | per-donor spread | rho vs TWIN `bg_cv` | rho vs DONOR `bg_cv` |
     |---|---|---|---|
     | `resid_m` | 2.315 | **−0.404** | −0.376 |
     | `csf_sd_mult` | 0.393 | +0.216 | +0.443 |
     | `rescues_per_day` | 0.974 | +0.266 | +0.443 |
     | the donor's own `bg_cv` | 0.169 | +0.590 | +0.981 |
     **`resid_m` has the strongest authority of anything in the templates over a twin's variability** —
     stronger than the meal-spread fit — which is the direct confirmation that it was the carrier.
     `csf_sd_mult` IS keyed to the donor (+0.443 against the donor's `bg_cv`) and transmits about HALF of
     that to the twin (+0.216), so this is a **gain** shortfall on a live channel, not a missing term — and
     `csf_sd_w` is already at its ceiling of 1.0, the knob only going down (L 634). **The structural
     reason the rest does not track**: most of this model's other per-person variability is DRAWN, not
     keyed — `act_gain` lnN(0, 0.5), exercise rate and intensity, `ex_uptake`, the per-person sensor terms
     — so the cohort has plenty of variability spread and almost none of it correlated with the donor's
     own. That is why the twins' `bg_cv` has about the right middle (34.8-35.4 against the donors' 30.6-38.7
     range) and the wrong slope. **The fix shape that follows is the same move `gb_own` makes for the
     level: key an existing per-person variability source to the donor's MEASURED variability instead of
     drawing it.** That is a named change using measured data, not a new unexplained term, and it is the
     first candidate in this direction that is not a residual in disguise. It needs a knob that does not
     exist (the meal-spread channel is at full weight), so it is a code change and a measurement of which
     source has the headroom — not an arm that can be queued today.

778. **THE CHANGE HALF IS MEASURED AND IT IS A CLEAN, SYMMETRIC, STATISTICALLY ESTABLISHED TRADE: the named
     replacement FIXES the reference's under-response on central tendency and BREAKS its low-risk response.
     Removing `resid_m` IMPROVES change prediction — the opposite of what every previous level candidate
     did, and of what I predicted.** Jobs 505/506 (simbox, `--par 96`, both gates passed: knobs present as
     floats, `truth.bg` differing for 1176 of 1176 event-arms, templates differing only as intended).
     **The full three-term arm (`fce1` = gb_own + egp_share 0.62 + unl_mult 0.933, `resid_m` = 0) against
     the matched `rcl1e` control, 580 events, level-adjusted, with the 90% CIs that decide it:**
     | row | control | arm | verdict |
     |---|---|---|---|
     | mean | 1.34 [0.98, 1.75] | **1.12 [0.84, 1.45]** | improves |
     | **median** | **1.31 [1.03, 1.63]** | **1.11 [0.86, 1.39]** | **control EXCLUDES 1.0, arm INCLUDES it** |
     | TIR | 1.38 [0.89, 1.95] | **1.02 [0.68, 1.41]** | improves, ~1 SE |
     | t70 | 0.98 [0.53, 1.47] | 1.83 [1.00, 2.90] | worsens |
     | **LBGI** | 1.27 [0.87, 1.77] | **1.79 [1.17, 2.41]** | **arm EXCLUDES 1.0, control INCLUDES it** |
     | HBGI | 1.09 [0.74, 1.53] | 0.84 [0.58, 1.21] | fine in both |
     | BGRI | 1.05 [0.66, 1.61] | 0.76 [0.49, 1.14] | fine in both |
     **The two established statements are the result**: the reference has a real under-response on MEDIAN BG
     and the replacement removes it; the replacement has a real under-response on LBGI and the reference
     does not. Everything else is within one SE. **Median BG is the best-conditioned row in this
     instrument** — the tightest CI of the eight and the highest per-event correlation on the arm
     (rho +0.36 against TIR's +0.20) — which is why Pete asked for it (2026-11-09) and why it, not TIR,
     carries the verdict.
     **MECHANISM, and it was already in the record where I had read past it.** L 577: `resid_m` "does not
     scale with insulin". A constant per-person drift is INERT to a settings edit, so it dilutes every
     measured response; removing it restores them. That is why `si_norm` 1.0 + a refit was historically the
     "least damped" arm anyone had run, and it predicts exactly the asymmetry seen here — central tendency
     recovers, the low side does not, because the drift's negative tail was also what produced the lows
     (L 684, L 775, L 777).
     **REGISTERED BARS FAILED AND I AM NOT RE-READING THEM AS PASSES.** The bar was |t70 − 1.0| worsening
     <= 0.10; `oce1` (offset terms alone, `resid_m` untouched) gave **+0.11** and `fce1` **+0.77**. By the
     rule fixed before the run, both fail. What the rule did not watch is where the gain was — the L 683
     trap inverted: a single-row bar can FAIL while the rows it ignores improve decisively. State both.
     **ATTRIBUTION, which is why two arms were run**: `oce1` moves mean/TIR hardly at all (1.36/1.37) while
     `fce1` moves them to 1.12/1.02, and the only difference is `gb_own` plus `resid_m` = 0. **So the gain
     is NOT the offset terms — it is removing the drift and keying the level per person.** `egp_share`
     0.62's own damage to t70 is +0.11, essentially the +0.13 L 772 measured at 0.679, so that cost is
     flat in the shift rather than growing with it.
     **DISPOSITION.** Pilot-only on the registered bar, but this is the first candidate in this record to
     improve change prediction at all, and the costs sit in TBR and LBGI — which Pete rules softer evidence
     than TIR and median, since lows get TREATED and so mix physiology with behaviour (2026-12-02).
     The level and ranking gains (L 775's held-out 10.45 against 13.1, rho 0.774 against 0.67) are
     statistically solid and point the same way, so the case does not rest on the change half alone.

779. **THE WHOLE `resid` FAMILY IS ONE UNEXPLAINED LAYER, `resid_f` IS FITTED TO THE DONOR'S OWN CV, AND MY
     JUSTIFICATION FOR A FAST-RESIDUAL ARM WAS CIRCULAR.** Pete asked (2026-12-02) whether `resid_f`,
     `resid_a` and `resid_mult` are "more residual fitted terms that don't represent any underlying
     physiology or behavior". They are, and the code says so in its own words.
     `resid_tools/fit_resid.py`: *"Per-person amplitudes of the data-driven residual: **what the donor's
     unexplained drive has that the core twin's does not**, at three time scales."* So `resid_m` is the
     layer's CONSTANT part and `resid_f` / `resid_b` / `resid_d` are the SAME layer at tau 20 min, 180 min
     and daily; `resid_mult` scales it; `resid_a` is the resulting per-person amplitude tuple
     (`resid_mult x per-component multiplier x the person's own fitted amplitude`, `world.py:784-787`).
     Raising `resid_f` to fix the variability deficit would remove `resid_m` by name while increasing
     exactly what the goal says to eliminate.
     **THE CIRCULARITY, which is the method lesson.** I justified job 510 by measuring `resid_f`'s
     correlation with the donor's own `bg_cv` at **+0.514** and calling it "the strongest keyed link to
     donor variability in the templates", above `csf_sd_mult`'s +0.443. But `resid_tools/cv_resid.py` is
     titled *"One round of the per-person fast-residual size **fitted to the donor's glucose CV**:
     `resid_f *= (donor CV / twin CV)^gain`"* (L 524). The correlation is there BECAUSE it was iteratively
     fitted to be there. The sweep would have closed the transfer slope by construction and measured
     nothing. **Before citing a per-person correlation as evidence of keying, grep for a fitter that
     targets that same statistic** — third instance of the L 644 family (a quantity true by construction
     read as a response), and the first where I nearly spent an arm on it. Killed before it ran.
     **WHAT TRANSFER STRUCTURALLY REQUIRES, which bounds the remaining half.** A per-person transfer slope
     needs per-DONOR information from that donor's record. `modulators.sample_mod_traits(rng, age, sex)` is
     DRAWN, so the four disabled life modulators (`stress`, `illness`, `menstrual`, `steroid`) would add
     cohort variability and CANNOT produce transfer — and BDDP has no sex field, so even `sex` is drawn.
     The donation is the binding limit (L 688): no activity, heart rate or sleep for 131 of 168 donors, no
     sex, no illness log. So the named route to variability transfer needs a per-donor MEASURABLE driver,
     and the model already carries the main one it can measure (`csf_sd_mult`, the donor's meal spread).
     **AND A ROUTE I TRIED FIRST IS REFUTED ON ITS OWN DISTRIBUTION, WITH NO ARM SPENT.** The `hy_*`
     lineage carried the per-person level on a per-DONOR FITTED `egp_share_own` (`resid_tools/egp_fit.py`,
     `egp_share_own += gain * gap / slope`). Read off its own templates, **104 of 168 donors (62%) sit AT
     the [0.62, 0.95] clips** (76 at the floor, 28 at the ceiling) and the fitted spread is 0.736 +- 0.132
     against Romeres 2025's 0.44 +- 0.17 — **L 606's signature exactly** ("do not fit a parameter against
     an unreachable target: it runs to its clip bounds"), for the third time in this record. A named
     physiological parameter pinned at its bounds for two thirds of the cohort is a fudge wearing the
     name, not a person-specific value. `hy_r2` / `hy_r3` additionally RETAIN `resid_m` (mean -9.38 and
     -12.19, all 168 nonzero), so that lineage was never a `resid_m`-free configuration.
     **WHICH IS WHY THE PUBLISHED REPLACEMENT USES A COHORT CONSTANT, and it is verified clean**:
     `templates_pilot_gb0.csv` (pilot) and `templates_pilot_er3u_gb0.csv` (e pool) carry `resid_m` = 0 for
     **all 168 and all 457** donors with `gb_own` measured for 165 and 451, and the arms inherit kd2's
     `resid_mult` = 0.0. **So the published arm is the first configuration of this model with the residual
     layer entirely absent — no drift AND no dynamic part** — carried by ONE measured per-person term
     (`gb_own`, the donor's own quiet-night level) plus TWO cohort constants (`egp_share` 0.62 at its
     evidenced floor, `unl_mult` 0.933). L 775-778's claims are sound as published; this entry records what
     the alternative coordinate would have cost.

780. **THE VARIABILITY HALF OF `resid_m`'s JOB IS NEAR THE MEASURABLE CEILING ALREADY, AND THE GAP TO 1.000
     IS NOT CLOSABLE FROM THIS COHORT — a bound on the GOAL, not on a candidate.** Measured with no new
     compute (`runs/2026-12-03-additive-noresid/timing_power.py`, `var_ceiling.py`).
     **(1) The target is real, not noise.** The donors' own `bg_cv` is a highly reliable per-person trait:
     half-vs-half over their 13-day blocks gives **r +0.945** (n 206), full-record reliability 0.972. So
     the transfer deficit is a genuine target and not measurement noise — worth establishing before
     spending anything on it.
     **(2) But donor-MEASURABLE covariates cannot explain much of it.** Ridge with 5-fold CV, 20 random
     fold splits, 54 donor-measured covariates (all of `BEHAVIOR_COLS` plus the measured physiology, with
     every column fitted to a glucose statistic EXCLUDED — `resid_*`, `csf_sd_mult`, `csf_geq_mult`,
     `egp_share_own`, `lvl_isf_mult`): held-out **R2 0.443 +- 0.029** against an in-sample 0.691, so the
     best twin-donor correlation ANY term keyed to this data could reach is **sqrt(R2) = 0.666**.
     (Unwinsorised it reads 0.348; winsorising the covariates at 1/99 is what lifts it, so quote 0.443 and
     note the extremes were hurting the fit. The matmul warnings are the spurious ones of L 726 — finiteness
     asserted, max |z| 7.6.)
     **(3) kd2 already achieves 87% of that ceiling.** On its own four `tmpl_cycle` arms (`cyA0-3`, all 168
     donors, 4 instances each) the twin-donor `bg_cv` correlation is **r +0.576** with slope 0.615 — against
     the measurable ceiling of 0.666. So there is roughly **13% of headroom for any measured named term**,
     and `resid_m` is currently supplying a large share of what is achieved. **Keep the two statistics
     distinct**: slope 1.000 is a SCALE target and `r` is the ACCURACY one, and since slope = r x
     (sd_twin / sd_donor) a term could hit slope 1.0 at low `r` purely by inflating twin variance — which
     is noisy transfer dressed as accurate transfer, and is what a residual amplitude would buy.
     **(4) The measured behavioural drivers are already roughly right-sized, so there is no mis-sizing
     lever.** Regressing each side's `bg_cv` on the SAME measured driver: `clk_d_sd` (dinner timing
     irregularity) donors 4.638 [2.88, 6.38] against twins 2.999 [1.21, 4.80] (ratio 0.647), `clk_l_sd`
     4.728 against 5.477 (1.158), `clk_b_sd` 2.862 against 0.849 (0.297). **Every CI overlaps and the
     directions are inconsistent** — lunch is OVER-sized — so nothing is established as mis-sized.
     `meal_size_logsd`'s ratio of 10.05 is meaningless: both slopes straddle zero (donors 0.827
     [-10.58, +12.28]). Note which family carries donor variability at all: meal TIMING does (rho vs donor
     `bg_cv` +0.381 / +0.295 / +0.187 for dinner / lunch / breakfast) and meal SIZE does not
     (**-0.006**, spread only 1.38x p90/p10) — so a meal-size-variability component would be aimed at
     nothing.
     **CONSEQUENCE FOR THE GOAL.** `resid_m`'s LEVEL role is replaceable by named measured terms (L 775,
     778: held-out per-donor level 10.45 against 13.1, and the change half IMPROVES). Its VARIABILITY role
     is not, because the information needed is not in the donation — L 688's pipeline limit, now with a
     number on it. Do not spend further arms looking for a named variability carrier in this cohort;
     closing that half needs new data (activity, heart rate, sleep, sex, illness), not a new mechanism.

781. **`log_own` IS UNCONDITIONALLY DEAD ON THE CURRENT REFERENCE, AND THE OVERRIDE IS IN THE REFERENCE'S OWN
     SET STRING — a fourth member of the L 554 / 655 / 660 family and the worst-placed yet.** Found while
     answering Pete's question about whether the `resid` family is unexplained (L 779), by checking which
     measured per-donor behavioural columns reach the person.
     `world.py:450-467` already reads `low_entered_share` — the donor's own share of low-start labelled
     pulses (< 75 mg/dL) that they entered as carbs — and sets `p_log_pro = p_log_rescue` from it, with
     `treat_log_day / 1.4` as a fallback. But the explicit checks at `world.py:468-471` run AFTER that
     block, so **the reference's own `--set p_log_pro=0.12,p_log_rescue=0.12` overwrites it**. Enabling
     `log_own` alone therefore produces a bit-identical arm and would read as a null mechanism. The three
     earlier members of this family were overrides in the ARM's configuration; this one is in the
     REFERENCE's, so it silently disables a switch for every arm built on it. **Check the reference's own
     set string for a key the candidate writes, not just the arm's.**
     **AND THE CONSTANT IS MISCALIBRATED, not merely cohort-wide.** The donors' `low_entered_share` is p10
     **0.000** / p50 **0.283** / p90 **0.667** (n 161) against the pinned **0.12** — the twins log under half
     as often as their donors did, and a 0-to-0.667 per-donor spread is discarded. `treat_log_day` (p50
     0.073, p90 0.86) is likewise measured and unreachable.
     **WHICH LOW-SIDE BEHAVIOUR ALREADY TRANSFERS, for the record**: `rescues_per_day` (p10 0.039 / p50
     0.188 / p90 0.58, a 15x spread), `rescue_size_med`, `rescue_bg_med`, `low_pro_g`, `abs_slow_s/l` all
     reach the person. So the low-side RATE, SIZE and THRESHOLD are keyed per donor and only the LOGGING
     share is not — which matters because whether Loop SEES a rescue changes its dosing through the low and
     the rebound after it, the mechanism by which this can reach t70.
     **Queued as job 511** on both bases (kd2 and the three-term `resid_m`-free base, 3 draws each) with the
     wiring gate written as a hard abort — `log_own` in `enable` AND `p_log_pro` / `p_log_rescue` absent from
     the set string — plus a bit-identity gate against the matched control, since an arm that fails either
     is the dead configuration and must be discarded rather than interpreted. Registered expectation: more
     logged rescue carbs means Loop withholds less into the rebound, so t70 and lows DOWN or flat; the
     falsifier is the opposite sign on t70 on a majority of draws on BOTH bases.

782. **`pkill -f <pattern>` MATCHES YOUR OWN COMMAND LINE, AND IT KILLED TWO SSH SESSIONS AND HID A RUNNING
     JOB FROM ME.** Operational, cost ~20 minutes and 192 wasted cores. Stopping job 510 (the circular
     fast-residual sweep, L 779), I ran `ssh box 'pkill -f "resid_mult_f="'`. That pattern is IN the ssh
     command's own cmdline, so `pkill` terminated the remote shell executing it — before it reached the
     cohort processes. The session died with `process died: signal: terminated`, which reads like a network
     fault, and I took the subsequent empty `pending/` and `running/` listings as proof the job was stopped.
     It was not: **192 sims were still running**, and the L 603 trap compounded it — removing a job from
     `jobq/pending` does not stop it, because the runner had already moved it to `running/`, and my `rm` of
     the marker removed only the evidence.
     **The rule: kill from a script FILE whose own invocation cannot contain the pattern** (`bash
     /tmp/kill_sweep.sh`), skip `$$` in the loop, TERM the children before the parent, KILL after a wait,
     and then verify by counting processes — `pgrep -cf patient_sim.cohort` — never by listing the queue
     directories. A queue marker is a record of intent; the process table is the fact. The same read also
     caught that the job had created arm dirs, which were removed so the circular sweep could not be scored
     later by name (L 687).

783. **THREE WAYS A DIFFERENCE GATE LIED TO ME IN ONE JOB, all cheap to prevent.** Job 511 ran `log_own`
     (L 781) and its gate aborted with "lo_k1000 is bit-identical to kd2 - the override still wins". It was
     not bit-identical; the gate was broken three times over, and the arms were fine.
     **(a) A gate must assert it COMPARED something.** The output read `differ 0, identical 0` and my test
     was `if d == 0: raise`, which fires both when everything matches AND when nothing was examined. The
     controls (`kd2`, `kd2_5k`, `gb0_*`) are MAC arms and do not exist on the box, so the glob found no
     files and the gate reported identity. **Assert `n_compared > 0` before interpreting any difference
     count** — and remember that a control built on another machine is not present just because the
     reference is "the reference". (L 774's bit-identity makes cross-machine comparison VALID, but the files
     still have to be where the script looks.)
     **(b) `template` is NOT a per-person id in `sim_stats.csv` — `name` is.** Templates REPEAT: kd2's own
     arm has 78 unique templates across 112 rows (34 duplicates), because `cohort.py` picks each twin's
     template by hash from `seed0 + i`. Matching on `template` with `.loc[sorted(k)]` cross-joins the
     duplicates, which printed the impossible **"78 people compared, 212 differ"** — the only reason I
     caught any of this. **A count of differences exceeding the count of comparisons is the signature;**
     match per-person statistics on `name`.
     **(c) An arm must match its control's `--n`.** I ran the arms at `--n 168` while the kd2 reference arms
     are `--n 112`, so they were different cohorts with only ~80 people in common and the cohort medians
     were not comparable at all. Job 511's numbers are DISCARDED, not reinterpreted, and job 513 re-runs
     every arm at n 112 with both bases' own controls built in the same job. **Read the control's
     `cohort.json` for `n` and `seed0` before writing the arm's command line** — the same discipline L 728
     requires for `bin`, applied to the cohort definition.

784. **`log_own` IS CLOSED: the registered falsifier fired, and the effect is inside draw noise on every row
     anyway. My pre-registration was ALSO mis-specified, and I am recording that rather than using it to
     rescue the candidate.** Job 513, nine arms at matched n 112, seeds 1000 / 5000 / 9000, both bases with
     their own controls in the same job. Gates passed: wiring (`log_own` on, `p_log_pro` / `p_log_rescue`
     absent from the set string) and effect (75-91% of the 112 names differ per draw).
     | row | donors | kd2 | +log_own | 3term base | +log_own |
     |---|---|---|---|---|---|
     | t70 | 1.673 | 1.919 | 1.978 | 1.368 | 1.438 |
     | t54 | 0.215 | 0.203 | 0.219 | 0.146 | 0.140 |
     | lows/day | 1.077 | 1.069 | 1.111 | 0.878 | 0.861 |
     | TIR | 71.655 | 70.065 | 70.488 | 73.882 | 73.717 |
     | bg_mean | 151.413 | 153.330 | 152.678 | 149.198 | 149.219 |
     | bg_cv | 34.751 | 37.278 | 37.138 | 34.661 | 34.738 |
     **THE FALSIFIER, as written**: "t70 DOWN or flat; the falsifier is t70 UP on a majority of draws on
     BOTH bases". Per draw, kd2 went 2.075 -> 2.058, 2.028 -> 2.061, 1.655 -> 1.814 and the three-term base
     1.333 -> 1.425, 1.406 -> 1.393, 1.365 -> 1.495 — **2 of 3 UP on both**. So `log_own` is closed on its
     own registered test.
     **AND THE REGISTRATION WAS WRONG ABOUT THE DIRECTION FOR ONE BASE, which I state because the next
     person will otherwise re-run it.** I derived "DOWN" from the CHANGE-half t70 ratio (1.83, over-
     responding, L 778) and never checked the COHORT t70 LEVEL, where the three-term base sits at 1.368
     against the donors' 1.673 — it has too FEW lows, so on that base "UP" is toward the donors, not away.
     A falsifier has to be derived from the row the candidate is aimed at, on the instrument it will be
     judged on; mine mixed the two halves. **This does not reopen the candidate.** Re-reading a fired
     falsifier because the reasoning behind it was flawed is exactly what pre-registration exists to stop
     (the job-221 / L 705 discipline), and the independent reason is decisive anyway: **every delta is
     inside the between-draw scatter** — |d t70| <= 0.070 against a draw sd of 0.358, |d TIR| <= 0.42
     against 2.19, |d TDD| <= 0.19 against 1.51 (L 609) — so `log_own` is a near-no-op whatever its sign,
     and 3 draws cannot establish it in either direction. Testing it properly would need a fresh
     registration and ~13 draws for t70 (L 609), which its measured size does not justify.
     **TWO FACTS WORTH MORE THAN THE CANDIDATE, read off the same table.** (1) **The three-term
     `resid_m`-free base's cohort dispersion is essentially EXACT**: `bg_cv` 34.661 against the donors'
     34.751, where kd2 sits at 37.278 — so removing the residual layer FIXES the dispersion overshoot that
     L 727 / L 729 priced as the renal cut's cost, and kd2's +2.5 points of excess `bg_cv` are the residual
     layer's. Keep this distinct from L 777: the per-person TRANSFER slope is worse without `resid_m`
     (0.495 against 0.615) while the COHORT LEVEL is much better. Those are different statistics and the
     replacement wins one and loses the other. (2) **The replacement's low side is too GOOD, not too bad**:
     t70 1.368 / t54 0.146 / lows 0.878 against the donors' 1.673 / 0.215 / 1.077, and TIR 73.882 against
     71.655. So its cohort defect is UNDER-producing lows and over-producing TIR — the signature of having
     removed `resid_m`'s negative drift, which is what generated them (L 684). A candidate for this base
     should ADD low time toward the donors, which is the opposite of what I registered.

785. **A4c `flow_sd` 0.5 — THE DIFFERENTIAL PREDICTION LANDED EXACTLY, AND THE REGISTERED FALSIFIER FIRED ON
     DISPERSION. The component is correctly sized and L 522's rejection was BASE-SPECIFIC, not a fault of
     the component.** Job 514, six arms at matched n 112, seeds 1000 / 5000 / 9000, both bases against their
     own controls. Gates passed: `flow_sd` absent from every arm's set string so `world.py:765`'s evidenced
     0.5 default applies, and a majority of the 112 names differ per draw.
     | row | donors | kd2 | kd2+flow | 3term | 3term+flow |
     |---|---|---|---|---|---|
     | lows/day | 1.077 | 1.069 | 1.222 | 0.878 | **1.083** |
     | t70 | 1.673 | 1.919 | 2.168 | 1.368 | 1.815 |
     | t54 | 0.215 | 0.203 | 0.294 | 0.146 | 0.233 |
     | TIR | 71.655 | 70.065 | 67.997 | 73.882 | 70.682 |
     | bg_mean | 151.413 | 153.330 | 156.150 | 149.198 | 152.051 |
     | bg_cv | 34.751 | 37.278 | 37.757 | **34.661** | 36.135 |
     | TDD | 38.830 | 42.857 | 43.360 | 42.907 | 44.328 |
     **THE DIFFERENTIAL PREDICTION — registered in advance and the strongest claim here**: the SAME
     component should HELP the `resid_m`-free base and HURT kd2, because the two sit on opposite sides of
     the donors on the low side. Observed: **3term 5 of 7 rows closer to the donors, kd2 0 of 7.** And the
     sizes were derived before the run from L 522's own +0.13 to +0.29 lows/day: predicted lows 1.01-1.17
     and observed **1.083** against the donors' 1.077 (a gap of 0.006), predicted t70 1.57-1.82 and observed
     1.815. t54 (0.233 against a predicted 0.17-0.19) and TIR (70.682 against 72-73) landed just outside.
     So A4c at its own evidenced value is correctly sized for a body without the residual drift, and
     L 522's rejection was about the BASE it was tested on — which carried `resid_m`, whose negative drift
     already supplied the lows (L 684, L 784).
     **THE FALSIFIER FIRED, and the two clauses are NOT of equal quality — stated so the next reader can
     see which to keep.** (a) **Dispersion: well-specified and genuinely failed.** `bg_cv` 34.661 ->
     **36.135** against a registered bar of 35.75, taking its gap to the donors from **0.090 to 1.384** —
     the three-term base's one essentially-exact row, broken. Same sign on all three draws (35.567 /
     36.364 / 36.476). This is L 678's identity again: added `sigma` with `lam` untouched. (b) **Overshoot:
     mis-specified.** I wrote "any low-side row overshooting past the donors' value", and lows/day crossed
     by **0.006** — landing on the target, not overshooting it — with t70 over by 0.142 (inside the 0.358
     draw sd) and t54 by 0.018, every one of them CLOSER than before. A falsifier must not penalise hitting
     the target; the right form is "overshooting by more than the prior gap, or more than the draw sd".
     **I am not using (b) to rescue the candidate**: (a) is decisive on its own, TDD moves away (gap 4.077
     -> 5.498, and TDD is the one established bias, L 602), and the bar was set in advance.
     **NOT AN ADOPTION, AND THE CAVEAT MATTERS: these are seven RAW cohort medians, not the weighted score**
     (70 rows, tier weights) that adoptions are judged on, which was not run. On this partial instrument the
     summed |gap| is 3term+flow **8.659** < 3term **9.181** < kd2 **10.328** < kd2+flow 16.650 — so the
     `resid_m`-free base plus a restored evidenced default is the closest of the four to the donors on these
     rows, with FEWER unexplained terms than the reference. That is a reason to run the real scorer on it,
     not a result that replaces it.
     **WHAT THE REFERENCE'S `--set` STRING IS DOING, which is the generalisable point.** It zeroes
     `flow_sd` (evidenced, A4c, an adopted default since 2026-10-20), zeroes `graze_keep`, holds `si_norm`
     at 0.92 as a stand-in for the four disabled life modulators, and pins `p_log_pro` / `p_log_rescue` at
     0.12 over a measured per-donor column (L 781). Each is an unexplained suppression of something
     evidenced, and at least one of them — `flow_sd` — was suppressed because it over-produced lows **on a
     base whose lows came from the residual drift**. Removing `resid_m` changes what every one of those
     suppressions is worth, so they should be re-tested as a set rather than individually inherited.

786. **THE WEIGHTED SCORER ON `flow_sd`, and it SPLITS FROM MY OWN FALSIFIER: tier 1 improves on all three
     draws while tier 2 worsens on all three, netting to level on score.** Jobs 514 + 519 (the
     post-processing), scored paired — same seeds, same templates, same frozen post-processing tree, same
     row count within each pair (n 51 / 54 / 54), so L 692's row-set trap does not apply.
     | | tier 1 | tier 2 | tier 3 | score |
     |---|---|---|---|---|
     | 3term base | 0.2037 | 0.4780 | 0.5087 | 0.3830 |
     | 3term + `flow_sd` | **0.1627** | 0.5007 | 0.4967 | 0.3797 |
     | delta | **−0.0410** | **+0.0227** | −0.0120 | −0.0033 |
     Per draw, tier 1 goes −0.010 / −0.036 / −0.077 and tier 2 +0.040 / +0.001 / +0.027 — **tier 1 better on
     all three, tier 2 worse on all three**, score inside the 0.01 floor on two of three.
     **SO THE TWO INSTRUMENTS DISAGREE, and I am reporting that rather than picking the one I prefer.** My
     own pre-registered falsifier (L 785) was a single raw row, `bg_cv` above 35.75, and it FIRED (36.135).
     The project's standing adoption bar is "mean tier 1 level or better" at score parity — the bar that
     closed `cz2`, `po2`, `lz1`, `ly1` and `act_frag` — and on that bar `flow_sd` **passes**, by 0.041 with
     the sign consistent on every draw. **The falsifier was not measuring nothing**: the dispersion cost it
     caught is exactly what tier 2 is made of (CV, skew, rate spread), and tier 2 worsens on all three
     draws, so both instruments see the same physical effect and weight it differently — tier 1 carries
     weight 3 and tier 2 weight 2, which is why the net is level. **This is a which-row-to-spend question
     for Pete, like `sg_h_lo` (L 596), not something to self-adopt.**
     **DO NOT quote this against kd2's published numbers.** kd2's 0.3822 / 0.2195 (L 767, 13 draws) came
     from a different post-processing tree, and the comparison is indicative only: `flow_sd`'s tier 1
     0.1627 is +0.057 better, which at the 0.0598 between-draw sd is **1.6 SE on 3 draws** — not
     established, and L 767's own lesson is that this bar needs ~400 draws to separate 0.006. The PAIRED
     tb2-vs-tf2 comparison above is the sound one; the kd2 row needs its arms re-post-processed on one tree
     before it means anything.
     **WHAT WOULD SETTLE IT**: re-post-process kd2's three draws on this same tree and re-score, which is
     post-processing only and costs no simulation — the single cheapest open step in this line.

787. **`resid_m` WAS DOING TWO JOBS, AND FOUR NAMED TERMS REPLACE BOTH: the four-term configuration is
     LEVEL with kd2 on the weighted instrument with NO residual layer at all.** Pete's question — "after
     removing the residual term and finding 3 other terms that replace it, we are still lacking lows?" —
     is what located the second job. Jobs 514 / 520 / 522, scored on ONE post-processing tree.
     **THE TWO JOBS.** `resid_m` held each donor's LEVEL, which `gb_own` + `egp_share` 0.62 + `unl_mult`
     0.933 replace (L 775). But the fitted drift is mostly NEGATIVE (mean −10.075 mg/dL/h), so it was also
     a persistent downward pull that MANUFACTURED the lows — and removing it takes them with it:
     lows/day 0.878 against the donors' 1.077, t70 1.368 against 1.673, t54 0.146 against 0.215 (L 784).
     **A4c `flow_sd` 0.5 supplies them from evidenced physiology instead**: lows/day **1.083** against
     1.077, a gap of 0.006, at a size derived before the run from L 522's own +0.13 to +0.29 (L 785).
     **LIKE FOR LIKE AGAINST THE REFERENCE — and kd2 reproduces its published numbers EXACTLY** (score
     0.340 / 0.382 / 0.396 mean 0.3727, tier 1 0.1653 against the published 0.165), which is what makes
     this comparison sound where L 786's was not:
     | config | tier 1 | tier 2 | score |
     |---|---|---|---|
     | kd2 — **has `resid_m`** | 0.1653 | 0.4820 | 0.3727 |
     | 3term — no residual layer | 0.2037 | 0.4780 | 0.3830 |
     | **4term — + `flow_sd`** | **0.1627** | 0.5007 | 0.3797 |
     Tier 1 −0.0027 and score +0.0070 against kd2, both inside the floor and far inside the draw scatter
     (tier 1 sd 0.0598, score 0.0340, L 767). **"Level" is the honest word: neither better nor worse is
     established at three draws.** `flow_sd`'s gain over the 3term base IS established — 10 paired draws,
     tier 1 **−0.0507 [−0.0663, −0.0344]**, better on 9 of 10, with tier 2 **+0.0185 [+0.0096, +0.0283]**
     and score −0.0075 [−0.0142, −0.0003] (job 520, pre-registered CI-excludes-0 test, passed).
     **PER-PERSON TRANSFER, which corrects two things this record carried.** Twin statistic regressed on its
     own donor's (1.000 = no compression), 3 draws, 145 donors: **LEVEL transfer is BETTER without the
     residual** — `bg_mean` 0.785 [0.648, 0.923] for kd2 against **0.835** [0.703, 0.959] for the 4term,
     which is where `gb_own` should show. And the DISPERSION difference is **NOT established**: `bg_cv`
     0.642 [0.498, 0.795] against 0.493 [0.372, 0.619], CIs overlapping substantially — so L 777's "worse
     variability transfer" is a point estimate, not a finding, and should be quoted that way. **`flow_sd`
     does NOT restore it** (0.495 -> 0.493), exactly as its form predicts: a cohort-constant sd on a
     per-person random stream raises the dispersion LEVEL without keying it to the donor. Closing the
     transfer slope needs per-donor measured drivers, which L 780 bounds at 87%-of-ceiling already.
     **WHAT IS AND IS NOT CLEAN ABOUT IT.** Gone: the residual layer entirely — `resid_m` 0 for all 168
     pilot and all 457 e-pool donors, `resid_mult` 0, so neither the drift nor the fast/block/day parts.
     Remaining calibration constants, stated so this is not oversold: `egp_share` 0.62 sits **AT** its
     evidenced floor, which is a boundary and the L 606 warning sign in miniature; `unl_mult` 0.933 is a
     fitted cohort scalar; `si_norm` 0.92 still stands in for the four disabled life modulators. By Pete's
     adoption rule ("level on the measures but better explained is a win") this qualifies on the cohort
     half — but the CHANGE half is what six previous arms failed, so job 521 measures it before this is put
     as a decision.

788. **THE FOUR-TERM REPLACEMENT'S CHANGE HALF, and the registered prediction LANDED: `flow_sd` recovers a
     third of the t70 gap and most of t54, leaving a clean symmetric trade.** Job 523 (`fwe2`, 580 events,
     all 1176 event-arms differing from `fce1`), scored with the extended scorer that now carries median BG
     and the risk indices (L 778's field-side extension).
     | row (field = 1.0) | kd2 `rcl1e` | 3term `fce1` | **4term `fwe2`** |
     |---|---|---|---|
     | mean | 1.34 [0.98, 1.75] | 1.12 [0.84, 1.45] | **1.17 [0.86, 1.52]** |
     | median | 1.31 **[1.03, 1.63]** | 1.11 [0.86, 1.39] | **1.14 [0.87, 1.47]** |
     | TIR | 1.38 [0.89, 1.95] | 1.02 [0.68, 1.41] | **1.11 [0.73, 1.58]** |
     | t70 | 0.98 [0.53, 1.47] | 1.83 [1.00, 2.90] | **1.54 [0.90, 2.43]** |
     | t54 | 0.74 [0.33, 1.47] | 3.42 [−6.77, 25.41] | **1.62 [0.68, 3.81]** |
     | LBGI | 1.27 [0.87, 1.77] | 1.79 **[1.17, 2.41]** | **1.63 [1.17, 2.17]** |
     | HBGI | 1.09 [0.74, 1.53] | 0.84 [0.58, 1.21] | 0.89 [0.63, 1.23] |
     **THE PREDICTION, registered before the run**: t70 1.83 -> **1.3-1.6** with mean and TIR within 0.10 of
     1.12 / 1.02. Observed t70 **1.54**, mean +0.05, TIR +0.09 — all three inside the registered bounds, and
     the falsifier (t70 UP, or mean/TIR degrading by more than 0.10) did not fire. t54's interval also
     collapsed from [−6.77, 25.41] to [0.68, 3.81], i.e. the row became measurable. Derived from the
     mechanism — `flow_sd` adds the low-side action the drift used to supply — with nothing fitted.
     **WHAT IS ESTABLISHED (CI excluding 1.0), which is the whole result**: kd2 has a real under-response on
     **median BG** (the best-conditioned row) and the four-term does NOT; the four-term has a real
     under-response on **LBGI** and kd2 does not. **t70's difference is NOT established** — both CIs include
     1.0 and overlap heavily — so "kd2's t70 is better" is a point estimate, not a finding, and the same
     caution applies to L 734's t70 claim read against this arm.
     **THE TRADE, on Pete's own weighting** (lean on TIR over TBR, 2026-12-02, since lows are TREATED and so
     mix physiology with behaviour): on the rows he says to lean on the four-term is clearly better — median
     1.31 -> 1.14, TIR 1.38 -> 1.11, mean 1.34 -> 1.17, with the best per-event correlations of any arm
     (rho mean 0.37, t70 0.25) — and on TBR it is clearly worse (t70 0.98 -> 1.54, LBGI 1.27 -> 1.63).
     **BOTH HALVES ARE NOW MEASURED FOR THE FIRST TIME.** Cohort: level with kd2 (tier 1 0.1627 against
     0.1653, score 0.3797 against 0.3727, 3 draws) with the residual layer entirely absent, and `flow_sd`'s
     own tier-1 contribution established over 10 paired draws (L 787). Change: better on central tendency,
     worse on the low side, with `flow_sd` having roughly halved the low-side damage the 3term arm carried.
     That is a decision for Pete, not a self-adoption: it changes the reference, and the two halves agree
     on direction while disagreeing on which rows pay.

789. **`truth.pkl` HAS NO `"bg"` KEY, AND A BARE `except Exception: continue` TURNED THAT INTO "nothing
     differs" FOR 1176 FILES.** Its keys are `truth`, `cgm`, `behavior`, `entries`, `sent_overrides`,
     `bolus_requests`, `pump`, `ex_boost`; the glucose series is **`t["truth"].bg`**, exactly as this
     overlay already said ("compare `truth.pkl`'s `truth.bg` series"). I wrote `pickle.load(f)["bg"]`, which
     raised `KeyError` on every file, and my `except Exception: continue` swallowed all 1176 — so the gate
     reported `differ 0, identical 0, compared 0` and aborted the job AFTER the arm had already run.
     **Three rules, each of which would have caught it alone.** (1) **Never swallow exceptions in a gate** —
     count them and print the first one; `errors 1176` would have been unmissable where `compared 0` was
     cryptic. (2) The `n_compared > 0` assertion added at L 783 DID fire and is what stopped a vacuous pass
     from being read as identity — keep it, it earned its place twice in one session. (3) Verify the key
     against the artefact once (`list(t.keys())`) before writing a loop over 1176 of them.
     **Also two path traps in the same job, both mine.** `/Users/pete/...` resolves ONLY inside the
     distrobox container, so an sbq job may use it but a direct `ssh` must use `$HOME` (`/var/home/pete`) —
     and job 521 aborted at its first gate because I pointed `EP` at `change_e` while the e-pool templates
     live in its PARENT. Both were caught by gates in under a second, which is the argument for writing
     them: the arm cost nothing either time, and the second run's arm was reusable because only the gate's
     path was wrong.

790. **`self.enable` IN `World` IS A NINE-KEY WHITELIST, so a new switch read from it is silently always
     False — and my own `flow_bank` arm was inert because of it.** `world.py:255-257` builds
     `self.enable = dict(exercise, site_failure, pump_faults, compression, behavior_defense, graze,
     perfect_person, fat, lipohypertrophy)` and then merges the caller's dict with
     `{k: v for k, v in enable.items() if k in self.enable and isinstance(v, bool)}` — **filtered on
     membership**, so `self.enable` can never gain a key. Every other switch reads the LOCAL `enable`
     parameter (`enable.get(name, default)`), which is what L 666 already noted from the other direction
     ("I nearly recorded two live switches as dead because my grep matched `self.enable[name]`"). I wrote
     `self.enable.get("flow_bank", False)` at the Pump construction and the arm reproduced its control
     exactly, with `flow_bank` sitting in `cohort.json` looking live. **Read a new switch from `enable`,
     never from `self.enable`, and smoke-test on/off for a bitwise difference before any real arm** — the
     fifth member of the L 554 / 655 / 660 / 781 family and the first inside `World` itself.

791. **`rescues_per_day` IS NOT LIKE FOR LIKE BETWEEN THE TWIN AND THE DONOR, and I published a 1.8x
     over-treatment finding off it before catching that.** Pete asked (2026-12-03) whether the low-response
     or PRE-EMPTIVE low-response behaviour is more aggressive than the donor's, suppressing the lows the
     named mechanisms should supply. Measured paired, the twins' `rescues_per_day` came out +0.272
     [+0.198, +0.353] above their own donors' on the four-term body, CI excluding 0 on all three
     configurations — and it is INVALID. `validate.py:243` counts the twin's TRUE events
     (`beh.kind in {rescue, retreat}`), `templates.py:144` counts the donor's LOGGED carb entries, and
     `p_log_rescue` is **0.12**, so only an eighth of a twin's rescues could ever appear as an entry.
     Scaled by each side's own logging share the direction REVERSES — the donors' true reactive rate is
     roughly twice the twins'. This is AGENTS.md's own rule ("donors only show carb entries and labelled
     pulses — never compare them with the sim's true eating events") and it cost a published number.
     **THE VALID MEASUREMENT IS ALREADY IN THE RECORD and it splits Pete's hypothesis in two.** L 588, on
     labelled pulses both sides: the twins' low-onset pulses run **1.23x the donors' rate at 0.80x the
     size, with carbohydrate per hour below 80 already EQUAL**. So the frequency is ~23% too high, the
     size ~20% too small, and the total mass is right — his "overly aggressive" holds for frequency and
     not for mass.
     **WHAT SURVIVES, AND IT IS THE BIGGEST UNCONSTRAINED LOW-SIDE LEVER IN THE MODEL.** The twins'
     PRE-EMPTIVE rate is **1.44-1.58 events/day, 80-86% of all their low-side treatment volume** (kd2
     1.438, 3term 1.500, 4term 1.583 against reactive rescues of 0.19-0.35), and `pro_onset` is
     `N(60, 20)` whose own comment reads "fitted to the donors' lows (LESSONS 409; was [J])" — a COHORT fit,
     made when the body's lows came from `resid_m`. A donor record cannot distinguish a pre-emptive snack
     from any other unbolused entry, so that 1.5/day has **no donor counterpart at all**. Two consequences:
     the parameter is stale for a body without the drift, by the same argument that made `flow_sd` correctly
     sized again (L 785); and relaxing it would add low time **without** `flow_sd`'s dispersion cost, which
     is the one established objection to the four-term configuration. **Next candidate, and it is Pete's.**

792. **THE LOW SIDE CAN BE SUPPLIED BY BEHAVIOUR AT NEAR-EXACT DISPERSION — Pete's pre-emptive-defense
     hypothesis confirmed, and it substantially answers L 785's fired falsifier.** Pete asked (2026-12-03)
     whether the low-response or PRE-EMPTIVE low-response behaviour is more aggressive than the donor's,
     suppressing the lows the named mechanisms should produce. Jobs 525 / 526 on the `resid_m`-free body,
     `pro_onset_add` −15 mg/dL (new knob, L 791), 3 draws each at n 112.
     | arm | lows/day | t70 | t54 | TIR | bg_mean | bg_cv | SUM abs gap |
     |---|---|---|---|---|---|---|---|
     | DONORS | 1.077 | 1.673 | 0.215 | 71.655 | 151.413 | 34.751 | — |
     | 3term | 0.878 | 1.368 | 0.146 | 73.882 | 149.198 | **34.661** | 5.104 |
     | 4term (+`flow_sd`) | 1.083 | 1.815 | 0.233 | 70.682 | 152.051 | 36.135 | **3.161** |
     | 4term + pro−15 | 1.208 | 2.237 | 0.290 | 70.112 | 152.174 | 36.429 | 4.751 |
     | **3term + pro−15** | **1.028** | 1.771 | **0.205** | 72.996 | 148.316 | **35.262** | 5.106 |
     **THE PREDICTION LANDED ON ALL FOUR ROWS**, derived from job 525's own deltas before the run: lows
     ~1.00 observed **1.028**, t54 ~0.20 observed **0.205**, t70 ~1.79 observed **1.771**, `bg_cv` ~34.95
     observed **35.262**.
     **WHY IT MATTERS: it is the first configuration whose low side comes from BEHAVIOUR rather than from
     absorption variability, and it keeps the dispersion.** Its t54 gap is **0.010** and its lows gap 0.049
     — the best low-side rows of any arm measured — at a `bg_cv` gap of **0.511** against `flow_sd`'s
     **1.384**. So the dispersion cost that fired L 785's falsifier is not intrinsic to supplying the lows;
     it is intrinsic to supplying them through A4c. L 678's identity is not violated: the defense removes a
     glucose SINK rather than adding `sigma`.
     **ITS COST IS THE LEVEL, and the cause is mechanical.** bg_mean 148.316 against the donors' 151.413 —
     3.097 of its 5.106 total gap, which is what makes it score worse overall. 1.44-1.58 pre-emptive snacks
     a day at ~12 g is real carbohydrate, so **the pre-emptive defense was partly acting as a level-holding
     mechanism**; relax it and the level falls. That is a one-knob problem with a known remedy — `unl_mult`
     is already a fitted cohort scalar at 0.933 and raising it replaces the carbohydrate the snacks
     supplied — so this configuration should not be judged until that is refitted.
     **ON THE FOUR-TERM BODY THE SAME CHANGE ONLY HURTS** (SUM gap 3.161 -> 4.751, every low-side row
     overshooting), exactly as registered, because `flow_sd` had already filled the low side and there was
     nothing left to relax into. **So `flow_sd` and the pre-emptive defense are substitutes, not
     complements**, and the choice between them is which cost to pay: A4c costs 0.9 points of `bg_cv`, the
     defense costs ~3 mg/dL of level (refittable).
     **CHANGE HALF, job 525 on the four-term body**: the defense DOES damp the low-side response — t54
     1.65 -> **0.87** (nearly exact) and t70 1.57 -> **1.36** — confirming Pete's mechanism directly. The
     unregistered cost is central tendency: mean 1.17 -> 1.27, median 1.15 -> 1.26, TIR 1.11 -> 1.19, and
     NOT a level artefact (the level moved 0.7%, far too little for an 8% shift). LBGI barely moved
     (1.60 -> 1.56, CI still excluding 1.0). The three-term version's change half (`pob1`) was still
     running when this was written.

793. **THE PRE-EMPTIVE SNACKS ARE NOT SEPARABLE FROM THE LEVEL: both registered clauses failed, and the
     route Pete's hypothesis opened is CLOSED at the derived size.** Job 527, three draws at n 112 on the
     three-term `resid_m`-free body with `pro_onset_add` −15.
     | arm | lows/day | t70 | t54 | TIR | bg_mean | bg_cv | SUM abs gap |
     |---|---|---|---|---|---|---|---|
     | DONORS | 1.077 | 1.673 | 0.215 | 71.655 | 151.413 | 34.751 | — |
     | 4term (+`flow_sd`) | 1.083 | 1.815 | 0.233 | 70.682 | 152.051 | 36.135 | 3.161 |
     | 3term + pro−15 | 1.028 | 1.771 | 0.205 | 72.996 | 148.316 | 35.262 | 5.106 |
     | **+ unl 1.006** | **0.889** | 1.573 | **0.158** | 72.680 | **149.430** | 35.069 | 3.670 |
     | + unl 1.05 (bracket) | 0.931 | 1.772 | 0.176 | 72.180 | 150.408 | 35.954 | **3.018** |
     **(N3) FAILED**: predicted bg_mean 151.4 +- 1.0, observed **149.430** — only 1.1 of the 3.097 mg/dL
     recovered. **(N4) FAILED**: the gate required lows/day > 0.98 and t54 > 0.18 with the level restored;
     observed **0.889 / 0.158**, back near the 3term base's 0.878 / 0.146. So replacing the carbohydrate the
     snacks supplied brings the SUPPRESSION back with it — the defense is over-aggressive AND load-bearing
     for the level at the same time, and L 792's "one-knob problem with a known remedy" is withdrawn.
     **THE BRACKET IS NOT PROMOTED.** `unl_mult` 1.05 has the lowest SUM abs gap of any configuration
     measured (**3.018** against the four-term's 3.161) while holding more of the low side (0.931 / 0.176).
     It was declared a bracket and not a candidate BEFORE the run, so reading it as a result now is post-hoc
     selection on the outcome — the thing L 705 / L 784 / L 785 exist to prevent. Recorded as an observation
     that the trade curve has a better interior point than either end, which would need its own registered
     test (and the weighted 70-row score, which none of these six raw rows is).
     **CALIBRATION CORRECTION, which is why the derived size missed**: `unl_mult`'s level sensitivity on
     this body is **~15-18 mg/dL per unit** with meal announcements ON (1.1 mg/dL for +0.073, 2.09 for
     +0.117), not the **~42** I derived from L 733 — whose measurement was with announcements **OFF** and
     whose own text says the lever is about 2x stronger that way. **Quote L 733's load-lever size with its
     announcement state attached**, as its entry already warns for the slow-scale question. My derivation
     read the number without the condition.
     **WHAT SURVIVES OF L 792.** The dispersion finding stands and is the durable part: supplying the lows
     through BEHAVIOUR costs 0.5 `bg_cv` points where supplying them through A4c costs 1.4, so L 785's
     fired falsifier is specific to absorption variability and not to lows as such. What does not survive
     is the idea that the behavioural route is free — it is paid for in the level instead, and the two
     cannot be held at once by this parameterisation.

794. **THE TRADE SURFACE, COMPLETE: three `resid_m`-free configurations, each best on a different axis, and
     no single winner.** Job 526's change half (`pob1`, 580 events, 1133 of 1176 event-arms differing)
     closes the last open measurement of this line.
     | | cohort SUM abs gap | tier 1 | change mean | median (rho) | TIR | t70 | LBGI |
     |---|---|---|---|---|---|---|---|
     | **kd2** — has `resid_m` | — | 0.1653 | 1.34 | 1.31 (0.31) | 1.38 | **0.98** | **1.27** |
     | 3term | 5.104 | 0.2037 | **1.12** | **1.11** (0.36) | **1.02** | 1.83 | 1.79 |
     | **4term** (+`flow_sd`) | **3.161** | **0.1627** | 1.17 | 1.15 (0.33) | 1.11 | 1.57 | 1.60 |
     | 3term + pro−15 | 5.106 | — | 1.14 | 1.17 (**0.40**) | 1.10 | **1.46** | **1.54** |
     | 3term + pro−15 + unl 1.05 | **3.018** | — | not measured | — | — | — | — |
     **WHAT EACH IS BEST AT.** `4term` wins the cohort instrument (SUM gap 3.161, tier 1 0.1627 — level with
     kd2's 0.1653) and is the only one scored on the weighted 70 rows. `3term` wins central-tendency
     prediction (mean 1.12, TIR 1.02). **`3term + pro−15` wins the low-side change response among the
     resid_m-free arms** (t70 **1.46** against 1.57 and 1.83; LBGI **1.54** against 1.60 and 1.79) and has
     the **best per-event correlation of any arm measured** (median rho **0.40**), at the cost of the worst
     cohort level. And the `unl 1.05` bracket has the best cohort SUM gap of all (3.018) with its change
     half **unmeasured** — the interior point of L 793, still not a candidate because it was declared a
     bracket in advance.
     **WHAT IS AND IS NOT SETTLED.** Settled: a body with NO residual layer exists and is level with the
     reference on the cohort instrument; it predicts central tendency BETTER than kd2 on every variant
     (mean 1.34 -> 1.12-1.17, median 1.31 -> 1.11-1.17, TIR 1.38 -> 1.02-1.11) and the LOW SIDE worse
     (t70 0.98 -> 1.46-1.83, LBGI 1.27 -> 1.54-1.79, the latter CI-excluding-1.0 on every variant). Not
     settled: which trade to take, and the three remaining calibration constants (`egp_share` AT its
     evidenced floor, fitted `unl_mult`, `si_norm` 0.92).
     **THE THREE ROUTES TO THE LOW SIDE ARE NOW PRICED, which is the transferable result**: A4c `flow_sd`
     costs **1.4 `bg_cv` points** (L 785); relaxing the pre-emptive defense costs **~3 mg/dL of level** and
     cannot be refunded, because the snacks are load-bearing for the level (L 793); and per-donor keying is
     blocked outright, because a donor record cannot distinguish a pre-emptive snack from any other
     unbolused entry (L 791) and the measurable-covariate ceiling is already 87% reached (L 780). **A
     fourth route would have to supply low time without adding `sigma`, without removing a glucose sink,
     and without per-donor information** — and nothing in the model or the donation does that.

795. **I FILLED THE SHARED SIMBOX DISK AND KILLED MY OWN RUNNING JOB — 100% of 299 GB, 156 KB free, with
     170 GB of it mine.** Job 528 (`ubk1`, the registered change-half test of the best-cohort-scoring
     configuration) died with `OSError: [Errno 28] No space left on device` writing a `template.csv`,
     having completed **1083 of 1176** sims. It never reached its gate and produced no score, so the arm
     was deleted rather than scored — **1083 of 1176 would have scored silently on a 92% sample.**
     **THE MISREAD THAT HID IT.** I checked progress with `ls <arm> | wc -l` and watched it climb to
     1176/1176, and read that as done. `arm2.py` creates every event directory up front, so that count
     measures DIRECTORIES CREATED, not sims finished. The honest counter is
     `ls <arm>/*/*/truth.pkl | wc -l`, which read 1083. **Count the ARTEFACT, not the directory** — the
     same rule as L 783's "assert you compared something", one level up.
     **WHAT MADE IT POSSIBLE.** Six change arms at 8.3 GB each (`rcl1e`, `fce1`, `fwe2`, `oce1`, `poe1`,
     `pob1`) plus 112 GB of cohort arms in one run dir. The overlay already carries the remedy — "keep the
     summary CSVs, drop the traces; a cohort arm is ~814 MB, of which the `v0*` dirs are ~95%" — and
     records that a full disk stops a running job mid-arm. I had read that entry and did not apply it,
     because every arm I created still looked like one I might re-score. **A change arm has NO summary
     CSVs**, so the trace IS the artefact and the rule above does not cover it: for those, the result lives
     in the score log and LESSONS, and the traces are reproducible from the frozen tree.
     **WHAT I FREED, and the rule going forward**: the invalid job-511 arms (discarded at L 783 and still
     on disk), three smoke runs, the corrupted `ubk1`, and `oce1` / `poe1` whose numbers are recorded in
     L 778 / L 792 — 32 GB. **Check `df` before queueing a job that writes 8 GB, and delete a discarded arm
     when you discard it, not weeks later.** The job-511 arms had been formally declared invalid two hours
     earlier and were still occupying 7 GB; that alone would have let 528 finish.

796. **CORRECTION: `egp_share` 0.62 is not "at its evidenced floor" — it is BELOW the evidenced range, and
     I described it the other way round four times.** I have repeatedly told Pete that the four-term
     replacement's `egp_share` 0.62 "sits AT its evidenced floor", offering it as a mild caveat. Read off
     COMPONENTS A5/A6, the evidenced quantity is the **draw U(0.7, 0.9)**, which is what is *"centred on
     Romeres 2025's meal EGP nadir (44 ± 17%)"* — share 0.8 maps to a tracer-comparable nadir of 0.50
     against Romeres' 0.44 (L 195, Pete 2026-10-18; the earlier draw was U(0.5, 0.7)). The **[0.62, 0.95]
     clip is one I added myself** when wiring `egp_own` (L 769), so it is not the evidence's boundary at
     all. **0.62 is below the evidenced band**, in the direction that holds the cohort level.
     **WHY IT MATTERS FOR THE GOAL.** The four-term configuration's claim is that `resid_m` is replaced by
     NAMED, EVIDENCED terms. Of its three level-holding terms, `gb_own` is genuinely measured per donor
     (the donor's own quiet-night glucose) and `unl_mult` 0.933 is openly a fitted cohort scalar — but
     `egp_share` 0.62 was presented as evidenced and is instead **a fit in a physiological coordinate,
     outside the range its own evidence supports**. That is still better than `resid_m`, which has no
     mechanism, no range and no measurable counterpart: `egp_share` is a real quantity with a tracer
     measurement behind it and a bounded plausible band, and it adds no flux (the `calibrate` step rescales
     `se` and `si_d` by a common `k` so effective ISF is unchanged, `person.py:166-190`). But the honest
     statement is "two named terms and one cohort fit, with the named pair's second member set below its
     evidenced band", not "four named terms".
     **THE CHECK THIS NEEDED, and the general rule**: a parameter's evidenced range is in its COMPONENTS
     row and its evidence file, NOT in whatever clip the code applies — I wrote that clip, so reading my
     own guard as the evidence was circular in the same way as L 779's fitted correlation. **Before calling
     a value "at the edge of the evidence", find the number in the evidence, not in the code.** Pete should
     read the adoption question with this attached: the lower `egp_share` is the price of the level, and
     a configuration at the evidenced 0.7-0.9 would need the level held some other way.

797. **THE BEST `resid_m`-FREE CONFIGURATION, and it PASSED a bar registered before it ran: three-term +
     `pro_onset_add` −15 + `unl_mult` 1.05 is the best of every variant on the CHANGE half while level with
     the four-term on the weighted cohort instrument.** Job 530 (`ubk2`, re-run of the disk-killed 528;
     1176/1176 truth.pkl, 0 disk errors, 1138 of 1176 event-arms differing from `pob1`) plus job 531's
     weighted scoring.
     **CHANGE HALF (580 events, field = 1.0):**
     | arm | mean | median | TIR | t70 | LBGI |
     |---|---|---|---|---|---|
     | kd2 — has `resid_m` | 1.34 | 1.31 | 1.38 | **0.98** | **1.27** |
     | 4term (+`flow_sd`) | 1.17 | 1.15 | 1.11 | 1.57 | 1.60 [1.10, 2.19] |
     | 3term + pro−15 | 1.14 | 1.17 | 1.10 | 1.46 | 1.54 |
     | **+ `unl_mult` 1.05** | **1.09** | **1.10** | **1.03** | **1.46** | **1.47 [1.00, 2.08]** |
     **THE REGISTERED BAR (P4, fixed before job 528 and unchanged for 530): no worse than the four-term on
     BOTH low-side rows (t70 <= 1.57, LBGI <= 1.60) while holding mean/median/TIR within 0.10 of 1.17 /
     1.15 / 1.11. PASSED on all five rows, and not marginally — every one is BETTER**, with LBGI's CI
     including 1.0 for the first time in any `resid_m`-free variant.
     **MY PREDICTION (P3) WAS WRONG**: I registered t70 1.55-1.70 and LBGI 1.60-1.72, reasoning that added
     carbohydrate suppresses lows and would therefore damp the low-side response. Observed 1.46 and 1.47,
     both below the range. Not a level artefact — own pre-edit levels +8.5 against +9.0, about 0.3%, far too
     little for 4-7% moves (L 638's correction applied). **So the mechanism I used to size it is wrong or
     dominated**, and the honest position is that the result is measured and its cause is not understood.
     **WEIGHTED COHORT, and the caveat is load-bearing**: within one scoring call (n 47 / 50 / 50) the
     four-term reads tier 1 **0.1627** / score **0.3620**, this arm **0.1773 / 0.3620**, and
     `3term + pro−15` 0.1847 / 0.3583. **These are NOT comparable with the 0.3797 / 0.1627 quoted at
     L 787**, which came from a call with n 51 / 54 / 54 — `score.py` scores only rows present for every run
     passed, so changing the arm set changes the row set (L 692, third sighting). At 3 draws the SE is 0.035
     on tier 1 and 0.020 on score, so **every difference in that table is inside sampling noise** and the
     correct statement is "level".
     **SO THE DISPOSITION IS: best change half of any variant, level cohort, no residual layer** — with
     three caveats Pete should weigh: `egp_share` 0.62 is BELOW its evidenced band (L 796), `unl_mult` 1.05
     is a fitted cohort scalar now pushed above 1.0, and the weighted cohort comparison rests on 3 draws
     where ~20 would be needed (L 609). It is the strongest candidate this line has produced and it is
     still a candidate, not an adoption.

798. **`nr2` IS THE REFERENCE: the residual layer is GONE, adopted by Pete 2026-12-03, and both halves
     passed bars fixed before the runs.** Job 532 closed the last gap — 10 PAIRED draws against kd2 on the
     weighted 70-row instrument, same seeds, same binary, same frozen tree, row set identical within each
     pair (n 47 / 50 / 50 per pair; absolute scores NOT compared across pairs, L 692).
     | row | paired difference (nr2 − kd2) | 90% CI | registered test |
     |---|---|---|---|
     | tier 1 | **−0.0067** | [−0.0344, +0.0201] | includes 0 — PASS |
     | score | **−0.0125** | [−0.0265, +0.0003] | includes 0 — PASS |
     Lower is better on both, so nr2 is **level-to-slightly-better**, and score very nearly excludes 0 in its
     favour. **My own prediction was wrong in the candidate's favour**: I registered tier 1 **+0.012** and
     score ~0.000, and got −0.0067 and −0.0125 — the sign on tier 1 was backwards. Per-seed the tier-1
     difference runs −0.121 to +0.093, which is why 3 draws could never have settled it (L 767's sd 0.0598).
     **WHAT THE REFERENCE NOW IS.** `resid_m` was doing two jobs (L 787): its LEVEL role goes to `gb_own`
     (each donor's own MEASURED quiet-night glucose) plus cohort constants `egp_share` 0.62 and `unl_mult`
     1.05; its LOW-SIDE role — the negative drift generated the lows — goes to relaxing the pre-emptive
     snack threshold 15 mg/dL, which was **Pete's hypothesis** (L 791-793). Templates
     `templates_pilot_resid_nr2.csv` carry no `resid_m` / `resid_f` / `resid_b` / `resid_d` column at all,
     verified bit-identical to the measured arms with the columns present-and-gated.
     **CHANGE HALF (job 530, 580 events, field = 1.0): best of every variant measured** — mean 1.09, median
     1.10, TIR 1.03, t70 1.46, LBGI 1.47 [1.00, 2.08], against kd2's 1.34 / 1.31 / 1.38 / 0.98 / 1.27. So the
     model now predicts a real settings change's effect on central tendency far better (TIR 1.38 -> 1.03)
     and its effect on low time worse (t70 0.98 -> 1.46). Under Pete's own weighting — lean on TIR over TBR,
     because lows are TREATED and so mix physiology with behaviour (2026-12-02) — that is the better side of
     the trade, and it is the trade he adopted.
     **WHAT IS NOT FIXED**: `egp_share` 0.62 is BELOW its evidenced band (L 796), `unl_mult` 1.05 is a fitted
     cohort scalar above 1, `si_norm` 0.92 still proxies the four disabled life modulators, and the
     per-person variability TRANSFER slope is unchanged at ~0.49 against a measurable ceiling of 0.666 that
     kd2 already reached 87% of (L 780) — that half needs new data, not a new mechanism.
     **OWED NEXT**: the residual-code cleanup Pete asked for — ~57 lines of engine code, 18 `resid_*` options,
     248 lines of fitters (`fit_resid.py`, `lvl_resid.py`, `cv_resid.py`, `egp_fit.py`), and the now-inert
     `resid_skew` / `resid_mult` from the reference's own `--set` string. The calibration rule then loses its
     exception: "No mystery terms — **except the residual layer**" becomes unqualified, which is the sentence
     Pete objected to when he set this goal.

799. **THE RESIDUAL LAYER IS DELETED — 372 lines out, and the calibration rule loses its exception.** Pete,
     2026-12-03, after adopting `nr2` (L 798): "do the cleanup". Removed from the live tree:
     `world.py` **1291 -> 1175 lines** (the setup block, the application in the glucose ODE, and the 65-line
     `_resid` method); the four dead fitters `fit_resid.py`, `lvl_resid.py`, **`cv_resid.py`** (which fitted
     `resid_f` to the donor's own CV and made L 779's correlation circular) and **`egp_fit.py`** (the
     per-donor `egp_share` route, refuted at L 796 for pinning 62% of donors at the clips); `person.py`'s
     `traits["resid"]`, now `si_var` only for the separate `si_var_own` experiment; the inert `resid_skew`
     and `resid_mult` from the reference's own `--set` string; and 18 `resid_*` options off the knob surface.
     **VERIFIED INERT**: `nr2` runs bit-identically after the removal — 3 of 3 people to 1e-12 against the
     pre-cleanup tree at the same configuration — and the templates had already been verified bit-identical
     with the `resid_*` columns dropped rather than zeroed.
     **THE ONE REAL COST, and it needed a safeguard rather than a note**: kd2, rf2, ov0 and every earlier
     reference's templates still carry `resid_m`, and nothing in the live tree would read it, so **those
     references can no longer be reproduced from HEAD** — a flag-level revert became a tree-level one. Pinned
     `runs/2026-12-03-additive-noresid/frozen_preclean_00163c3c` before removing anything, and the overlay's
     revert instructions point at it. This is the frozen-tree discipline paying for itself: without it the
     cleanup would have been unsafe.
     **WHAT THE RULE NOW SAYS.** "No mystery terms — **except the residual layer**" is unqualified, which is
     the sentence Pete objected to when he set the goal ("a constant drift has no physiological
     explanation"). And the thing the exception existed for is now stated as a LIMIT instead of carried as a
     fit: per-person variability transfer sits at ~0.49 against a measurable ceiling of 0.666 that kd2
     already reached 87% of (L 780), and closing it needs data the donation does not contain. Two
     calibration constants remain and are honestly labelled: `egp_share` 0.62 below its evidenced band
     (L 796) and `unl_mult` 1.05 fitted; `si_norm` 0.92 still proxies the four disabled life modulators.

800. **ROMERES 2025 DOES NOT EVIDENCE THE HEPATIC SATURATION, so `egp_share`'s level mechanism is weaker
     than I told Pete.** He asked (2026-12-03) whether the Romeres evidence accounts for saturation of the
     liver. It does not. Romeres measures ONE point — the meal EGP **nadir, 44 ± 17% of basal at ~160 min**,
     with the usual prandial bolus — and `evidence/13` is explicit that this "set the SHARE of insulin acting
     on EGP (LESSONS 69)". It constrains neither the dose-response SHAPE, nor where the floor is, nor whether
     hepatic suppression saturates at all. The saturation in the model is Hovorka 2004's structure with the
     offset fitted internally (A6: `clip(1 − sE·X_E, 0, 1+sE)`, `p2E` 0.012 and offset 0.015, L 193), plus
     the F01c uptake rule below 80 mg/dL.
     **WHY IT MATTERS.** I had explained `egp_share` as a level lever BY the saturation asymmetry between the
     hepatic and peripheral arms — the liver can only turn down to zero, peripheral uptake scales with
     glucose. That asymmetry is real in the code and **not Romeres-evidenced**. So setting `egp_share` to
     0.62 is unevidenced twice over: the value sits below the band Romeres centres (L 796), and the mechanism
     by which it buys the level rests on behaviour Romeres does not speak to. **State which paper constrains
     which property** — a citation that fixes a parameter's CENTRAL VALUE is routinely read, by me here, as
     if it also fixed the shape around it.

801. **WE CITE THE WRONG COLUMN OF ROMERES' TABLE 2, AND `egp_share`'s EVIDENCE IS OVER-APPLIED IN FOUR
     WAYS.** Pete asked (2026-12-03) whether we may have been over-applying the Romeres evidence. We were,
     and the first of the four is a straight citation error visible in the paper's own numbers.
     **(1) THE NUMBER UNDER THE NAME "NADIR" IS THE WINDOW AVERAGE.** `evidence/13` and COMPONENTS A5/A6
     both read "meal EGP nadir (44 ± 17%)". In Romeres' Table 2 (µmol/kgFFM/min) the T1D adults go
     **baseline 12.8 ± 2.5 -> nadir 4.2 ± 2.4**, so the nadir is **32.8% of basal = 67% suppression**, and
     the "−44 ± 17" sits in a separate *suppression %* column. The non-diabetic row proves the two are not
     the same quantity: nadir 2.1 from 16.5 is **87%** suppression while that column reads **60%**. Our own
     file states the resolution a few lines below the table without connecting it — "average suppression
     over 0–300 min is 1711/300 = 1.03 mg/kgFFM/min, about 45% of basal" — i.e. a WINDOW AVERAGE.
     **The consequence points the opposite way to the current reference.** The model is tuned so its
     "tracer-comparable nadir" reads **0.50** at `egp_share` 0.8, compared against "Romeres 0.44". If 0.50
     is the fraction of basal EGP remaining at the nadir, the target is **0.33**, so the model
     UNDER-suppresses and a correct match would push the share **UP**, not down — while `nr2` runs it at
     **0.62**, below even the old band (L 796). The reference's measured behaviour is unaffected (it passed
     its bars on outcomes), but the justification for 0.62 does not hold.
     **(2) A NADIR IS ONE POINT OF ONE PATHWAY UNDER ONE CONDITION** — post-meal with a prandial bolus, so
     high insulin — used to fix a structural split that governs insulin action across the whole operating
     range, including basal and hypoglycaemia, where the hepatic/peripheral balance is known to differ
     (hepatic dominates at low insulin, peripheral at high).
     **(3) MATCHING A NADIR BY TUNING THE SHARE IS UNDER-DETERMINED**: the depth depends jointly on
     `egp_share`, `p2E`, the saturation offset, the clip and the insulin exposure, so several combinations
     reproduce the same nadir and hitting it identifies none of them.
     **(4) THE SATURATION IT TRADES AGAINST IS NOT ROMERES-EVIDENCED** (L 800) — Hovorka's structure with an
     internally fitted offset — yet the saturation asymmetry is exactly the mechanism by which the share
     moves the glucose level.
     **WHAT WOULD ACTUALLY CONSTRAIN IT**: tracer clamp studies measure the hepatic/peripheral split
     directly at several insulin levels, which would pin the share AND its insulin-dependence instead of one
     post-meal endpoint. That is the evidence request to commission before touching `egp_share` again.
     **METHOD RULE: when a citation fixes a parameter, quote the paper's own row and column and check it
     against a second row of the same table.** One division (nadir / baseline) on the ND row would have
     caught this at the time, and the number has been carried in two state documents since 2026-10-16.

802. **RIZZA 1981's DOSE-RESPONSE SAYS `egp_share` IS ~3x TOO HEPATIC, WHICH REVERSES WHAT L 801 CONCLUDED
     ABOUT THE DIRECTION.** Pete asked (2026-12-03) whether we have tracer clamp studies measuring the
     hepatic/peripheral split. We did not; this is the canonical one and it was never in the evidence base.
     **Rizza RA, Mandarino LJ, Gerich JE. "Dose-response characteristics for effects of insulin on
     production and utilization of glucose in man." Am J Physiol 1981;240(6):E630-9
     [checked, ABSTRACT only — full text NOT read].** 15 healthy subjects, insulin infused 8 h at sequential
     rates 0.2 -> 5.0 mU/kg/min (2 h per rate), production and utilization measured isotopically:
     * glucose PRODUCTION fully suppressed at ~**60 µU/mL**, half-maximal at **29 µU/mL**;
     * glucose UTILIZATION maximal **10-11 mg/kg/min**, reached only at **200-700 µU/mL**, half-maximal at
       **55 µU/mL**;
     * maximal effects at 11% (production) and 49% (utilization) receptor occupancy — "the liver is more
       sensitive to insulin than peripheral tissue".
     **THE DERIVATION [MINE, not the paper's].** Sensitivity and amplitude pull opposite ways and amplitude
     wins. The hepatic arm can contribute at most all of basal EGP (~2.25 mg/kg/min); the insulin-stimulable
     peripheral arm is ~8.5 (10.5 max less ~2.0 basal), **3.8x larger**. Reading the half-maximal values as
     Michaelis constants, the hepatic share of the MARGINAL effect `d(effect)/dI` is **0.303 / 0.279 / 0.246
     / 0.225 / 0.189** at 5 / 10 / 20 / 30 / 60 µU/mL, and the total-effect share is 0.31 / 0.28 / 0.26 at
     10 / 30 / 60. The model's `egp_share` is defined "on the linear part" with `si_d` calibrated so the
     total per-unit drop equals the person's ISF, so the marginal share is the comparable quantity. **Our
     draw U(0.70, 0.90) is therefore ~3x the literature value.**
     **THIS REVERSES L 801's DIRECTIONAL CONCLUSION.** There I argued that reading Romeres' nadir correctly
     (0.33 of basal, not 0.44) means the model UNDER-suppresses and the share should go UP. On this far
     better-targeted evidence the share should go substantially DOWN, and `nr2`'s **0.62 moves TOWARD the
     literature** — just nowhere near far enough. The L 801 argument was calibrating one under-determined
     endpoint; this calibrates the quantity itself. **The T1D case points the same way and further**:
     Romeres' post-meal EGP floors at 33% of basal where Rizza's IV insulin abolished production by
     60 µU/mL, which is hepatic under-insulinization from the subcutaneous route (Gregory 2020, already in
     `evidence/13`) — so a T1D hepatic share should sit BELOW Rizza's healthy figure.
     **CAVEATS, because this is a core component and the claim is large**: abstract-level reading, full text
     not obtained; the Michaelis form is my interpretation of "half-maximal" rather than the paper's stated
     curve; basal EGP 2.25 and basal utilization 2.0 are my assumptions (the conclusion is robust because
     the amplitude ratio dominates); healthy subjects on IV insulin, not T1D on subcutaneous. **Get the full
     text before changing the parameter** — and note that moving `egp_share` from ~0.8 to ~0.25 is a large
     change to a core term that will move everything, so it needs its own arm, its own registered bar, and
     a re-run of the natural-experiment half, not a quiet edit.

803. **THE HEPATIC/PERIPHERAL SPLIT IS STRONGLY INSULIN-DEPENDENT: ~0.65 near basal and ~0.02 at bolus
     levels, so a CONSTANT `egp_share` is the wrong FORM — and this corrects L 802, which corrected
     L 801. I was wrong twice; the reasoning errors are the reusable part.** Pete commissioned the workup
     (2026-12-03) after asking whether we had tracer clamp studies for the split. We did not; now we do.
     **THE SOURCE THAT SETTLES IT. Gregory JM, Smith TJ, Slaughter JC, et al. "Iatrogenic Hyperinsulinemia,
     Not Hyperglycemia, Drives Insulin Resistance in Type 1 Diabetes as Revealed by Comparison With
     GCK-MODY." Diabetes 2019;68(8):1565-76, doi:10.2337/db19-0324, PMC6692813 [checked, full text]** —
     two-step hyperinsulinaemic-euglycaemic clamp, n = 10 per group (control / GCK-MODY / T1D), insulin at
     12 then 40 mU/m²/min, **both arms in the same units (mg/kg FFM/min)**, which is what Rizza's abstract
     could not supply. Companion review: Gregory JM, Cherrington AD, Moore DJ, Diabetes 2020;69(5):837-47,
     doi:10.2337/dbi19-0026, PMC7171956 [checked, partial].
     | group | basal insulin µU/mL | P1 insulin | P1 EGP fall | P1->P2 Rd rise |
     |---|---|---|---|---|
     | control | 8.7 ± 2.9 | 21.1 | **1.7** [1.4, 2.0] | **12.1** [10.3, 14.0] |
     | GCK-MODY | 8.5 ± 4.6 | 20.5 | 2.1 [1.7, 2.4] | 11.0 [9.1, 13.0] |
     | **T1D** | **21.2 ± 10.5** | 28.1 | **1.9** [1.5, 2.2] | **8.5** [6.1, 10.9] |
     **TWO REGIMES, in the paper's own words.** At P1 (~21-28 µU/mL) EGP falls 1.7-2.1 while Rd is "similar
     across groups and only slightly increased" — the hepatic arm does nearly all the work, implying a
     hepatic share of **~0.63-0.68**. From P1 to P2 (~75-80 µU/mL) Rd rises 8.5-12.1 while EGP is already
     "near-complete" — the marginal hepatic share collapses to **~0.02**. So the model's `U(0.70, 0.90)` is
     roughly defensible at basal-to-low insulin, where a Loop user spends most of their time, and badly
     wrong at post-bolus levels. **`nr2`'s 0.62 sits near the low-insulin figure.** The defect is the
     constant, not the value.
     **MY TWO WRONG TURNS, both worth keeping.** (a) **L 801** argued from the corrected Romeres nadir that
     the share should go UP. That was calibrating one under-determined endpoint. (b) **L 802** argued from
     Rizza's "half-maximal utilization 55 µU/mL" read as a MICHAELIS CONSTANT that the marginal share is
     0.22-0.28 and the model ~3x too hepatic. **That is refuted by direct measurement**: Michaelis with
     K = 55 predicts 8.5 x 28/(55+28) = **2.9 mg/kg/min** of peripheral uptake at P1, against Gregory's
     measured "only slightly increased". The real peripheral curve is far more THRESHOLD-LIKE than
     Michaelis — which is Rizza's own "spare receptors, maximal effect at 49% receptor occupancy" — so a
     Michaelis fit over-predicts the low-insulin peripheral arm and understates the hepatic share. **Do not
     turn a reported half-maximal concentration into a Michaelis constant without a second point to check
     the shape.** One directly measured low-dose step would have caught it, and did.
     **AND THE T1D DIRECTION IS OPPOSITE TO WHAT I TOLD PETE.** T1D's hepatic share is HIGHER than
     controls' — not because the liver does more (1.9 against 1.7, inside the CIs) but because muscle
     resistance shrinks the peripheral arm (8.5 against 12.1, P = 0.018 vs control). Gregory 2020 agrees:
     with sinusoidal insulin controlled, hepatic suppression shows "almost no difference" between T1D and
     controls, while muscle sensitivity is 22-29% lower. So "subcutaneous insulin under-insulinizes the
     liver, therefore the hepatic share is lower in T1D" — which I asserted at L 801 and L 802 — is wrong
     on this evidence: the route raises PERIPHERAL insulin 2.5-fold and the resulting muscle resistance
     RAISES the hepatic fraction.
     **WHAT THIS MEANS FOR THE MODEL, and it is not a parameter edit.** The evidenced form is an
     insulin-dependent split: hepatic-dominated near basal, saturating by ~60 µU/mL (Rizza), peripheral
     taking over above that. The model already HAS a saturating hepatic signal (A6's
     `clip(1 − sE·X_E, 0, 1+sE)`) — so the right change is to let the SPLIT follow from that saturation
     rather than fixing it as a constant share, which is a structural change to A5/A6 needing its own arm,
     its own registered bar and the natural-experiment half. The numbers to hit are in the table above.
     **Not done, and not to be done quietly.**

804. **THE STRUCTURAL FIX TO A6, BUILT AND MEASURED BUT NOT VALIDATED: the hepatic dose-response is now a
     Hill curve on ABSOLUTE insulin (`egp_hill`), which halves the marginal-share error. Pete: "let's make
     the structural fix" (2026-12-03). OFF BY DEFAULT; the cohort and change arms are NOT done.**
     **THE DIAGNOSIS, from an open-loop euglycemic clamp against each person's own saved Body**
     (`runs/2026-12-03-additive-split/`, decomposition verified against the clamp's own glucose requirement
     to 0.1%): the old form keyed the hepatic saturation to **sE x (I − Ib)/Ib**, i.e. insulin TIMES the
     person's sensitivity, and relative to the person's OWN basal. Three consequences, all wrong:
     * the saturation threshold is `1 + 1.64/sE` x basal, and sE runs 0.17-0.64 across the cohort, so full
       hepatic suppression landed at **10.4x / 5.6x / 3.5x** basal insulin at p10 / median / p90 — the
       liver's dose-response became a function of the person's insulin sensitivity, which Gregory 2019
       directly refutes ("almost no difference" in hepatic suppression between T1D, GCK-MODY and controls
       while muscle sensitivity differs 22-29%);
     * keying to the person's own basal means a T1D person whose basal insulin is already 21 µU/mL — 2.5x
       normal — is treated as starting from zero when the physiology has them partway up the curve;
     * Michaelis is too gradual for Rizza's half-max 29 / complete ~60 µU/mL, which imply a Hill exponent
       near 3-4 (consistent with his own "spare receptors, maximal effect at 11% occupancy").
     **WHAT IS BUILT.** `egp_hill` (exponent, 0 = the old form) and `egp_k` (half-max µU/mL, default 25):
     the hepatic arm's target suppressed fraction is `I^n / (egp_k^n + I^n)` on ABSOLUTE plasma insulin, and
     `calibrate()` then treats the liver as FIXED physiology and gives the whole per-person sensitivity to
     the peripheral arm. Parameterised to span both papers: Gregory's points imply K ~ 19-22 with n ~ 2.7,
     Rizza's half-max says K 29, so **K 25 / n 3**. Gates passed: bit-identical to `nr2` with the switch
     OFF, and all 3 people differ with it on.
     **MEASURED AT ABSOLUTE INSULIN (the axis both papers use; the first probe's multiples-of-own-basal
     axis was wrong once the curve stopped scaling with the person):**
     | insulin µU/mL | old form | **egp_hill 3 / K 25** | measured |
     |---|---|---|---|
     | 21.1 | 0.607 | **0.579** | ~0.57 |
     | 28.1 | 0.592 | **0.578** | ~0.63 |
     | 79.0 | 0.525 | **0.371** | — |
     | marginal 28->79 (T1D) | **0.500** | **0.256** | **~0.15** |
     So the low-insulin shares land on Gregory's measured 0.57-0.63, the hepatic arm now saturates by
     60 µU/mL as Rizza has it rather than drifting to 120, and the marginal error halves. **It does not
     close**: the residual is that the model's peripheral arm rises 2.83 mg/kg/min over P1->P2 where
     Gregory measures 8.5 mg/kgFFM/min (~6.4 per kg body weight), so the peripheral arm is **~2.3x too weak
     at clamp-level insulin**. That is total potency at high insulin — the ISF calibration anchors the total
     at the OPERATING point — and belongs with L 575 / L 680's potency findings, not with A6.
     **CORRECTION TO L 803's OWN TARGET.** I wrote the measured marginal share as "~0.02". That assumed EGP
     had only ~0.2 mg/kg/min left to give at P1; FFM-corrected it has 35-50% of basal left, so the right
     figure is **~0.15-0.16**. The model's 0.50 was 3x off, not 25x.
     **WHAT IS NOT DONE, and it is the real test**: n = 3 on the probe; no cohort arm, no weighted score, no
     natural-experiment arm. This changes a core term and will move everything, so it needs its own
     registered bars on both halves before it goes anywhere near the reference. `nr2` is untouched.

805. **A SOUNDER MODEL MAY SCORE WORSE AND THAT IS NOT A REJECTION — it is a REFIT DEBT, and for the A6
     restructure the debt is enumerable.** Pete, 2026-12-03, approving the derivation: "It's possible that
     this will score worse, but I don't think that means it should be thrown out; this seems to be a good
     fix, in terms of the model. It may mean that we have to re-fit other parts of the model in light of
     this fix." That is L 303's precedent ("a sounder model may match fewer statistics"), the standing
     "level on the measures but better explained is a win" rule, and L 729's renal cut where he took the
     worse match on evidence and overrode a registered bar — now stated as a general procedure.
     **WHAT IT CHANGES ABOUT JOB 540.** Its (R3) bar — paired tier-1 and score CIs including 0 — stops
     being an accept/reject gate and becomes a MEASUREMENT OF THE DEBT. The arm is justified on evidence
     (Rizza 1981 + Gregory 2019, L 803/804) independent of what the cohort score does, so a cost is a
     statement about which fitted terms are now stale, not about whether the physiology is right. The bar
     still gets reported exactly as registered — the discipline is in saying what happened, not in letting
     the number decide a question evidence already decided.
     **THE DEBT, ENUMERATED (the actionable part of Pete's point).**
     * **`egp_share` 0.62 becomes INERT**: with `egp_hill` on, `calibrate()` sets `se = 1.0` and never reads
       `egp_share` (`person.py`). So the parameter whose evidence I miscited (L 801), whose band I misread
       (L 796) and whose value I argued three directions about (L 801 -> 802 -> 803) **ceases to be a free
       parameter** — the split is now an output of the Hill curve and the person's own ISF. That is the
       clearest illustration in this record of what "better explained" buys: not a better score, but one
       fewer thing to fit. **Drop it from the reference's set string.**
     * **`unl_mult` 1.05** is a fitted cohort scalar for the LEVEL and is the first refit — and its
       sensitivity is now known, ~15-18 mg/dL per unit with announcements ON (L 793), so the refit is
       derivable from the measured level drift rather than swept.
     * **`pro_onset_add` −15** was chosen for the LOW SIDE (L 792-793), which is exactly what (R4) predicts
       this change moves, so it is the second refit.
     * **`kappa`** lnN(1.0, 0.4) is EVIDENCED (Best 1981) and must not be refitted — but its leverage GROWS
       when more of the insulin effect is peripheral, so its value needs re-reading against its evidence
       rather than adjusting against a statistic.
     * **`gb_own`** is MEASURED per donor and cannot drift. **`si_norm` 0.92** remains the unexplained
       stand-in for the four disabled life modulators, unchanged by this and still owed an answer.
     **THE PROCEDURE, which the overlay already states and this makes concrete**: "after any adopted change,
     run `review.py` against the donor targets and refit what drifted, each on its own evidence, before
     testing the next new component" (Pete 2026-10-18). The ordering above is that rule applied — measured
     terms hold, fitted-to-emergent-target terms refit, evidenced terms get re-read and not touched.

806. **`sim_stats.csv` IS WRITTEN EVEN WHEN EVERY PERSON ERRORS, so it is worthless as a completion test —
     count PERSON DIRECTORIES.** The first run of job 540 produced nothing: `templates_pilot_resid_nr2.csv`,
     the new reference's own template, existed only on the Mac and was never pushed, so all 2,240 people
     raised `FileNotFoundError`. `cohort.py` wrote each arm's summary CSVs anyway, so **7 of 10 arms LOOKED
     complete** by my own `[ -d ]`-plus-summary test; only the 3 where post-processing then hit an empty
     frame raised anything at all (`AttributeError: 'DataFrame' object has no attribute 'sensor'`). Had the
     queue reached the `egp_hill` arms, a structural change to a core physiological term would have been
     scored against NOTHING, with both halves of the comparison equally empty — which reads as "no
     difference" and PASSES a bar written as "acceptable iff both CIs include 0". **This is L 795's
     "count the artefact, not the directory" one level further in: the summary file is not an artefact of
     success either.** `ok_arm()` now counts `v[0-9]*` directories and requires >= 110 of 112, and a
     template pre-check aborts the job on the host. Third member of the family with L 687 (a cleaned arm's
     stale summaries get scored) and L 603 (a pulled job that already ran).
     **Also**: a safety check correctly refused `rm -rf $R/${p}_$s` because the shell variables could
     expand to `/` — the removal was rewritten with literal absolute paths and a per-target check that each
     was genuinely an empty arm first. And job numbers COLLIDE ACROSS ROLES: ice had its own 540, so
     `runner.log` carries `540_ice_shape.sh` and `540_eghill.sh` back to back.

807. **THE A6 RESTRUCTURE AS FIRST RUN REINTRODUCED A CONSTANT SINK — `resid_m` under another name, two
     commits after deleting it — AND THAT, NOT THE DOSE-RESPONSE, IS WHAT JOB 540 CHARGED.** The job ran
     `egp_hill` 3.0 / `egp_k` 25 over 20 arms and 10 paired draws at 112 people each and failed both
     registered bars decisively: **tier 1 +0.1836 90% CI [+0.1238, +0.2408]** and **score +0.0658
     [+0.0406, +0.0908]**, 9 of 10 draws the same sign, against (R3)'s "acceptable iff both include 0".
     The guard failed too — **t54 0.405 against the donors' 0.215, lows/day 1.559 against 1.077, t70 3.179
     against 1.673** — while (R4)'s registered prediction landed exactly: **t180 −3.935 and TIR +3.024**.
     **THE WHOLE ARM IS ONE LEVEL DISPLACEMENT**, bg_mean −7.185, and the cause is in the implementation.
     The glucose ODE is in DEVIATION form — `physiology.py` carries `(egp - egp_b)/vg` — so the old hepatic
     form `u_h = (I - Ib)/Ib` is EXACTLY zero at the person's own basal insulin and the body rests at `gb`.
     The Hill form `u_h = f_h(I)/se` instead settles at `f_h(Ib)`, holding a permanent suppression of the
     person's own basal EGP: a constant sink of `egp_b * f_h(Ib) / vg`, **median 6.3 mg/dL/h over the
     cohort, p90 ~24, tail 38**. Measured open loop (basal infusion only, no meals, 48 h, 112 people,
     settled glucose against each body's own `gb`): the reference sits at **+0.0002** mg/dL and the
     unanchored Hill form at **−13.6 median, −26.2 mean, −113 worst**. The closed loop showed only −7.2 of
     that because Loop withholds insulin against it, and the doubled low time is L 751's exchange rate
     charging the sink at ~0.105 t70 points per mg/dL/h.
     **THE FIX IS THE ANCHOR, and it follows from what `egp_b` MEANS**: it is the person's EGP at `Ib`, so
     zero-insulin EGP is `egp_b / (1 - f_h(Ib))` and the curve must read
     **`EGP(I) = egp_b * (1 - f_h(I)) / (1 - f_h(Ib))`** — zero deviation at basal, zero EGP at full
     suppression, monotone, and still a property of the LIVER and of ABSOLUTE insulin rather than of the
     person's sensitivity, which was the entire point of the restructure. `xe = 0` becomes the correct
     initial condition again. **Anchored, the equilibrium gate is level with the reference: 106 of 112
     within 0.05 mg/dL on both, max 6.99 against 9.18** (the 6 stragglers are pre-existing and present with
     the switch off).
     **A SECOND-ORDER TRAP INSIDE MY OWN FIX, worth more than the fix itself.** The divisor `(1 - f_h(Ib))`
     needs bounding, because a person whose derived basal insulin sits far above `egp_k` gets an
     implausible zero-insulin EGP (7.4x basal for the cohort's worst, against the roughly 2x insulin
     withdrawal produces). My first guard capped **the anchor** at 0.5 — which RE-BREAKS the equilibrium it
     exists to hold, since `u_h(Ib) = (f_h(Ib) - cap)/(1 - cap)` is then non-zero, and one person settled
     **116 mg/dL** off their own `gb`. Floor the **divisor** instead: the anchor stays exact, so the
     equilibrium holds for everyone, and zero-insulin EGP is bounded at ~2.7x. It binds for 3-4 of 112, all
     in the derived-basal-insulin tail (`ib` p99 34.7, max 49.0 µU/mL against a median of 10.5), who then
     suppress incompletely at saturating insulin — an error on the safe side. **The lesson: a bound added to
     keep a quantity physiological can destroy the invariant the surrounding structure rests on, and the
     same probe that found the first bug is what caught it.** Run the gate again after the guard.
     **ANCHORING CHANGES WHAT THE PARAMETERS MUST BE**, because the suppression the curve now has to
     deliver is measured FROM BASAL rather than from zero insulin. Refitted to Gregory 2019's own falls —
     **1.7 [1.4, 2.0] mg/kg FFM/min over 8.7 -> 21.1 µU/mL in controls, 1.9 [1.5, 2.2] over 21.2 -> 28.1 in
     T1D** — with Rizza 1981's half-max 29 and completeness by ~60 as soft constraints: **`egp_k` 22.5 /
     n 4.25** read as absolute falls against our own `egp_b`, **21.0 / 5.25** read as suppressed FRACTIONS,
     and the pair is stable across FFM 0.65-0.75 and `egp_b` 2.2-2.9 (k 20.5-24.5, n 3.75-5.25). Hence
     **22.0 / 4.5**, which lands the T1D arm inside both readings' CIs (0.539 against 0.528 [0.417, 0.611]
     and 0.633 [0.500, 0.733]) and the control arm just under the fraction reading (0.445 against 0.472
     [0.389, 0.556] and 0.567 [0.467, 0.667]). **L 804's "n ~ 2.7-4, `egp_k` ~ 19-29" was derived against
     the UNANCHORED form, where those values under-suppress by 1.4-1.6x.**
     **TWO RESIDUALS, stated rather than hidden.** (1) Every reading puts the half-max of
     suppression-from-basal at **21-23 µU/mL against Rizza's 29** — and Rizza is abstract-only and in
     normal rather than T1D subjects, which is why it is weighted as a soft constraint and not matched.
     (2) **Gregory's absolute basal EGP is in Figure 5A and NOT in the text**, so the fraction reading rests
     on taking it as ~3.0 mg/kg FFM/min; the absolute-fall reading needs only our own `egp_b` and the FFM
     conversion, which is why both are reported. **And the two quantities must be kept apart**: L 804
     compared the model's HEPATIC SHARE OF THE INSULIN EFFECT (0.579 / 0.578) against Gregory's EGP
     SUPPRESSED FRACTION (~0.57 / 0.63). They are different things that happened to read alike; measured
     separately under the anchored form at 22.0 / 4.5 the suppressed fraction is 0.434 at 21.1 µU/mL and
     0.739 at 28.1, and complete (0.987) by 60.
     **WHAT 540 ACTUALLY ESTABLISHED, then**: not that the restructure is wrong, but that a structural
     change to a term the ODE references differentially must be checked against the invariant that term
     carries, BEFORE a cohort arm. The open-loop basal-equilibrium probe is three lines of driver and would
     have caught this for the price of nothing. **Add it to the gate list for any change to EGP, the
     restoring force or insulin action.** Job 541 re-runs both parameter sets anchored, against job 540's
     own controls, with the recovery share registered in advance from the measured sink: ~40-60% of the t70
     cost and ~60% of the level at L 751/755's rates, the remainder being the dose-response's own doing.

808. **A6's SUB-BASAL RELEASE LIMB IS UNEVIDENCED, AND IT IS NOT WHAT THE RESTRUCTURE COSTS — my own
     registered attribution was wrong (jobs 544, 545).** Job 541 ran the anchored curve at both parameter
     sets against job 540's controls. The inert gate passed (112 of 112 bit-identical with `egp_hill`
     off, which is what licenses reusing those controls), and the anchoring recovered **58-73%** of 540's
     cost, landing both figures registered in advance from the measured sink — bg_mean within 1.95 of nr2
     against a registered ~3, t70 +0.561 against ~0.9. Both bars still failed: tier 1 **+0.0771**
     [+0.0439, +0.1082] and score **+0.0256** at `egp_hill` 3.0 / `egp_k` 25, and **+0.1692** / **+0.0575**
     at 4.5 / 22. Decomposed per row over 10 paired draws the residual is the LOW SIDE — weighted, t70
     +0.77 and `min_below70` +0.72 of a +3.71 total at 3.0/25, and t70 +1.73 / `min_below70` +1.18 /
     lows +1.13 / t54 +1.03 of +6.51 at 4.5/22.
     **THE HYPOTHESIS, AND THE FALSIFIER FIRING.** The clamps constrain 12-80 µU/mL and say NOTHING below
     basal, and the two forms extrapolate that limb very differently: measured per person at half-basal
     insulin the reference releases **+11.6%** of basal EGP and the pure Hill form **+6.0%** (3.0/25) or
     **+3.1%** (4.5/22) — 0.51x and 0.26x — because the cohort's basal insulin sits on the Hill curve's
     flat FOOT (f_h(Ib) p50 0.03-0.07) so there is almost nothing left to release. `egp_lo` names that
     limb as the release at ZERO insulin (0.233 reproduces this reference at every probe point,
     1.0 is the doubling insulin withdrawal produces in T1D). **Registered: if the release limb is the
     cause, t70 comes back within ~0.2 at `egp_lo` 0.233 and goes negative at 1.0.** It did not: 0.233
     gave t70 **+0.607** against lo 0's +0.561 on the same seeds, and even the full doubling only reached
     +0.359. The limb is real and monotone and carries at most ~40% of the low side and almost none of the
     score (+0.039 -> +0.037 -> +0.036). **The sub-basal attribution is refuted.**
     **WHAT THAT BOUGHT ANYWAY, which is why it was worth running**: `egp_lo` 1.0 nearly closes the level
     drift (−3.12 instead of −6.33 on the evidenced curve), and it is what licensed the behaviour refit —
     `pro_onset_add` back to 0 — since the hepatic limb had then been PRICED and exonerated rather than
     assumed innocent. Using a behaviour knob to hide a hepatic limb that had just got worse is the "no
     mystery terms" failure in costume, and the ordering matters.
     **THE REFIT'S OWN PREDICTION LANDED ON BOTH SIDES (job 545)**: `pro_onset_add` 0 took t70 DOWN
     (+0.359 -> −0.116 at 3.0/25, +0.851 -> +0.585 at 4.5/22) and RAISED the level (+1.0 and +2.2 mg/dL
     against a registered ~+3 from job 527). And the refit is NET-NEGATIVE in fitted parameters:
     `pro_onset_add` stops being a knob at all, `egp_share` is inert under the Hill form, and what
     replaces them is fitted to clamp literature. Two fitted terms out, one evidenced curve in.
     **A BOUND ON THE LEVER, found by a gate written to check instead of assert (job 549).** `pro_onset_add`
     left **63 of 1176** change-half event-arms bit-identical. My first gate demanded all 1176 differ —
     right for a hepatic curve (which passed 1176/1176) and wrong for a behaviour knob. My second
     explanation was "structural zeros with no pre-emptive snack", and checking it, only **37** of the 63
     have none; **26 DO**, one of them 96. The firing rule is `proj < pro_onset AND cgm < pro_onset + 50
     AND trend <= 0` with a refractory, and the logged 4th element IS `proj`, so a trigger at proj P
     proves that person's threshold exceeds P: those arms fire at median projections of −11.3, 51.1 and
     40.5 against thresholds of at least 60, 76.8 and 66.6 — margins of **26-71 mg/dL against a 15 mg/dL
     shift**. **`pro_onset_add` is MARGIN-LIMITED: it moves only a person whose projection crosses the
     threshold narrowly.** State a no-op gate as "the knob reached the arms it can act on", never as
     "every arm moved" (L 664's rule, one domain over), and check the explanation rather than writing it.

809. **GREGORY'S NULL IS ACROSS ETIOLOGIES AND SAYS NOTHING ABOUT SPREAD AMONG T1D INDIVIDUALS — Pete,
     2026-12-03, correcting the restructure.** "T1D is not an issue with insulin sensitivity, generally.
     It's a failure to produce insulin. So hepatic suppression being the same in T1D makes sense. That
     doesn't mean that insulin sensitivity doesn't vary between T1D individuals, or vary over time."
     This is **L 659 inverted**, and it is my own lesson: a cross-group null excludes only what VARIES
     across the groups, and T1D / GCK-MODY / controls are a sample of ETIOLOGY, not of hepatic
     sensitivity within a population. A normal hepatic response to the insulin that arrives is close to
     expected for a secretion defect.
     **CHECKED AT THE CALL SITE, and the two halves of his point come out differently.** OVER TIME:
     RETAINED — `si_mult` still scales hepatic depth, because `p.se` cancels out of the steady state
     while `si_mult` does not (`se*xe -> si_mult*(f(I) - f(Ib))/(1 - f(Ib))`). BETWEEN PEOPLE: DESTROYED —
     `calibrate()` sets `se = 1.0` under the Hill form and gives the whole per-person sensitivity to the
     peripheral arm, so the model asserted ZERO hepatic variation by fiat.
     **AND THE FORM I FIRST CHOSE WAS WRONG IN A SECOND WAY.** A sensitivity is a POTENCY — a shift on the
     dose axis — not a change in maximal effect, since Rizza has suppression going to completion in
     everyone. Measured support, found afterwards: AJP Endocrinol Metab 2000's non-steady-state
     dose-response estimates each person's own EC50 and finds maximal responses alike between lean and
     obese while **EC50 differs and drives the correlation with sensitivity**. So `egp_ks` enters as a
     per-person shift of `egp_k`, the clamp-fitted shape untouched, and `calibrate()` needs no change —
     the peripheral arm absorbs the remainder of the measured ISF, so the hepatic/peripheral SPLIT varies
     per person again. The draw is taken only when `egp_ks > 0`, so every arm already run stays
     bit-reproducible.
     **SIZE.** The reference's own implied half-max insulin, `Ib*(1 + 0.5/sE)`, runs p10 18.4 / p50 33.5 /
     p90 59.9 µU/mL over 336 people — log-sd **0.492**, a 3.25x spread, against Rizza's population
     half-max of 29. So the old form's CENTRE was about right and its SPREAD is what the restructure
     deleted. But that 0.492 is a CONTINUITY anchor, not evidence, and the evidence says far narrower:
     INTIMET's between-person CV of low-dose EGP is **0.373**, which is unit-free and so survives the
     scale problem of L 810; net of our own `egp_b` spread (0.132) the hepatic part is 0.349, and at the
     fitted sensitivity that is a log-sd of **~0.12** — about 4x narrower than the old form implied, and
     an UPPER bound, since a measured SD carries measurement error. **`egp_ks` 0.12 earns its place on the
     cohort** (job 551: tier 1 +0.0771 -> **+0.0567** against nr2, better on nearly every row) and costs
     the change half (TIR 1.23 -> 1.36) — the two halves disagree about it.

810. **A TEXT NUMBER THAT DISAGREES WITH ITS OWN FIGURE BY 8x, CAUGHT ONE STEP BEFORE IT BECAME A
     COMPONENT.** Searching for the spread Pete asked about turned up INTIMET (Snaith 2025, Nat Commun
     16:9884; n = 40 T1D + 20 controls, two-step clamp with 6,6-²H₂-glucose), whose TEXT gives low-dose
     EGP as **5.9 ± 2.2** (T1D) and **3.6 ± 1.7** (controls) µmol/kgFFM/min. Its own **Fig 1D**, on an axis
     labelled the same way and topping out at 3.0, puts those at **~0.70 and ~0.45**. The ratios agree
     (1.64 against 1.56, and the abstract's "64% higher"), so both describe the same comparison, but the
     scale differs ~8x and I cannot reconcile it. **I had already derived a non-suppressible EGP floor of
     0.22-0.25 from the text number and was about to add it as a component. Withdrawn.** Use a figure's
     INTERNAL RATIOS, which are unit-free, over a text number whose scale cannot be checked — and when a
     paper's full text is paywalled, the Europe PMC REST API (`.../webservices/rest/PMC<id>/fullTextXML`
     and `/supplementaryFiles`) serves both the text and the FIGURES, which is how the discrepancy was
     found at all.
     **THE CONSTRAINT SET THE FIGURE GIVES, which is the first measured hepatic dose-response this model
     has been fitted to.** Achieved insulin (panel B): basal ~5-10 (controls) / ~45 falling to ~20 (T1D,
     the washout infusion, which is why INTIMET dropped basal Ra as an endpoint and why only the CONTROL
     arm is usable), low-dose **~50-55**, high-dose **~135-150 µU/mL** — the number the text omits and
     that my earlier bracket was guessing at. EGP retained (panel D): controls **0.200** at ~50 and
     **0.055** at ~140. So suppression is ~95% complete at high insulin and the floor is **~0.05**, not
     0.22.
     **THE FIT IS DEGENERATE ON TWO POINTS AND RIZZA BREAKS THE TIE.** floor 0.00 / 0.03 / 0.05 all fit
     exactly, at `egp_k` 11.0 / 21.0 / 30.5 and `egp_hill` 1.35 / 2.00 / 3.40. **The 0.05 solution is
     chosen because it alone reproduces Rizza 1981's half-max of 29 µU/mL, landing at 30.7 unfitted.**
     Verified on the built bodies: retain **0.205** at 50 and **0.057** at 140, basal equilibrium level
     with the reference. **The OLD form retains 0.073 at 50 against 0.200 — over-suppressing by 2.7x — so
     this defect PREDATES the restructure.** Gregory stays out of sample and disagrees (predicted falls
     0.72 / 0.91 against his 1.7 / 1.9), but his fractions need a basal EGP his text does not give, while
     INTIMET's are internal to one figure. **Two earlier fits ran to a grid BOUNDARY** (n to 8.0 with the
     floor free, 6.0 with it fixed) and only a grid swept to 20 showed that the well-posed fit is
     interior — L 703's "a search can converge to a boundary and report it as a finding", twice in one
     afternoon.

811. **THE CHANGE-HALF DAMPING IS CONTROLLER-SIDE FOR ONE ARM AND BODY-SIDE FOR ANOTHER, AND THE
     DIFFERENCE IS THE WHOLE RESULT.** Open loop against `physiology.Body` with no Loop in the path, 40
     people, each configuration bisected to a matched mean glucose of 150 mg/dL (which removes L 638's
     level confound by construction) and insulin stepped x1.2:
     | configuration | body response, ratio to nr2 | change TIR |
     |---|---|---|
     | nr2 | 1.000 | 1.03 |
     | hill 3.0/25 `egp_lo` 1.0 | **1.004** | 1.28 |
     | INTIMET 3.4/30.5 floor .05 | **1.148** | 1.23 |
     | + `egp_ks` 0.12 | **1.231** | 1.36 |
     **I generalised from the first two rows and was wrong.** 3.0/25's damping IS controller-side — its
     body answers insulin identically while its change TIR moves 0.25 — which is L 676's signature. The
     INTIMET curve's is NOT: that body genuinely responds ~15% less, `egp_ks` adds another 8%, and the
     ordering now tracks. So the evidenced curve's change-half cost is REAL and cannot be discounted as
     an instrument artefact. **Run the open-loop probe per ARM; "this class of change is controller-side"
     does not transfer between arms.**
     **AND IT OPENS THE TENSION THAT IS THE SESSION'S ACTUAL RESULT.** The clamp data says the liver
     suppresses LESS than this model has it (0.200 measured against the reference's 0.073). L 680 says the
     twins already move only **0.63** of the field's glucose per unit delivered — the body responds TOO
     LITTLE. Both cannot be fixed inside A6. They reconcile through the thing L 804 measured and set
     aside: **the peripheral arm is ~2.3x too weak at clamp insulin** (Rd rising 8.5 [6.1, 10.9]
     mg/kgFFM/min over Gregory's P1->P2 against our 2.83), the standing L 575 / L 680 potency gap. With
     the hepatic arm wrongly OVER-suppressing, the total came out closer to right by compensation; fix
     the liver and the peripheral deficit binds. **That is why jobs 540-551 kept finding one symptom at a
     time, and it makes the peripheral arm the next lever — not A6, and not `unl_mult`.**
     **DO NOT buy the level back with `unl_mult`**: job 551's level sits 7.6 mg/dL low, which at L 793's
     ~15-18 mg/dL per unit needs `unl_mult` ~1.50, trading a well-evidenced term for a larger unevidenced
     scalar and hiding the deficit instead of closing it. **The state to carry forward**: A6 at
     `egp_hill` 3.4 / `egp_k` 30.5 / `egp_floor` 0.05 / `egp_lo` 1.0 / `egp_ks` 0.12 / `pro_onset_add` 0
     is the best-evidenced this component has been and produces the best guard rows this model has shown
     (|gap| to the donors: lows **0.015**, t54 **0.028**, `bg_cv` **0.067**, against nr2's 0.181 / 0.066 /
     1.010) and the best change-half t70 (1.44 -> **1.01**, on the field). It fails the cohort bar at
     tier 1 +0.057 and the change bar at TIR 1.23, both through the level. **All of it stays OFF by
     default and nr2 remains the reference** pending the peripheral arm.

812. **EVERY INSULIN NUMBER IN THIS MODEL COMES FROM A CLAMP, AND A CLAMP DIFFERS FROM A FREE-LIVING BODY
     IN THREE WAYS — Pete, 2026-12-03.** "GIR curves and clamp studies have lags, and real world insulin
     effects are faster, and people sitting or laying down for a clamp study are different than people
     moving around." Written up as `evidence/01 §1.4`, since it bears on A5, A6 and `p2` together rather
     than on one parameter. All three measured against this body the same day.
     **(a) IT FOUND TWO DEFECTS IN MY OWN PROBE.** The GIR probe infused insulin SUBCUTANEOUSLY, so it
     carried a `kd`/`ka2` absorption chain a clamp does not have, and it read a 600-min PLATEAU against
     the clamp's 2-h step — and this body reaches only **34% of its own plateau by 120 min** (t90 223-255
     min). Those were never the same quantity. Replicating the protocol properly (plasma insulin pinned
     at `ip = I * vi`, 2 h at 28.1 then 2 h at 79.0 µU/mL, GIR over the last 30 min of each) the P1->P2
     rise is **2.97** for nr2 and **3.41** for the A6 refit, against Gregory's **5.95 [4.27, 7.63]** per
     kg body weight — and the plateau-after-SC numbers (2.93 / 3.81) were within 2% of those **because
     the two errors nearly cancelled**, which is luck and not method. **Replicate the protocol; never
     compare a plateau to a timed step.** This also supersedes L 804's "~2.3x too weak", measured at each
     person's own `gb` rather than at the clamp's euglycemia.
     **(b) CLAMP UPTAKE IS A FLOOR FOR A FREE-LIVING BODY, NOT A TARGET**, and that reopens something.
     A clamp subject lies still for hours; in an additive model the base arm should match the resting
     clamp and the activity components add on top — but the reference runs `--disable act_frag`, so
     everyday movement contributes NOTHING in a twin's day and the base arm is asked to cover both. The
     exercise path adds only +2.6% / +5.3% / +10.5% of GIR at intensity 0.05 / 0.10 / 0.20 and none of it
     is live. **So the peripheral deficit is a LOWER bound, and `act_frag`'s dismissal needs re-reading:
     L 658 judged it on whether it fixes short-scale glucose TEXTURE, which it does not. Whether it
     carries UPTAKE is a different question and has never been asked.** A component can be correctly
     rejected for one job and still be needed for another.
     **(c) CLAMP TIMING IS NOT FREE-LIVING TIMING.** `p2` 0.025/min is a subcutaneous lispro clamp fit.
     If real-world action is faster, every rate constant here is an upper bound on the lag and the twins
     act LATE in a way no steady-state comparison can see. L 620/621 checked `p2` for DOSE dependence and
     found it defensible; clamp-versus-free-living is a separate question with no evidence entry.
     **AND THE ORDER OF WORK IS PETE'S (2026-12-03):** "your ISF probe sounds like something to look at
     after we change the model." `calibrate()` matches the effective ISF with a 0.5 U probe at 180 mg/dL,
     and matching ONE point does not hold the others once a curve's SHAPE changes — which the old linear
     hepatic form could not expose and the Hill form does, and which is the live suspect for job 551's
     7.6 mg/dL level drop. It is queued behind the A6 form rather than done now, because changing the
     calibration while the body's form is still moving would confound both.

813. **FIVE CANDIDATES WERE CLOSED BY THE `resid_m` REFIT AND THE REFIT NO LONGER EXISTS — audit the
     declines, do not re-propose them one at a time.** L 725 states it in the overlay's own words: "the
     `resid_m` refit that has killed seven gains (L 604, 629, 639, 667, 710) is handing back a fifth of
     the score". `resid_m` was deleted on 2026-12-03 (L 798, 799), so for every one of those the RECORDED
     reason for decline is now unavailable. That is not the same as the candidate passing — several may
     fail on their own merits — but it means the record's verdict cannot be cited against them.
     | candidate | recorded reason | transfers to a drift-free body? |
     |---|---|---|
     | `si_norm` 1.0 (L 597, 613) | the refit takes the insulin straight back; damped change half | **NO — re-run as job 552 and it PASSES, now the reference `nr3`** |
     | `act_frag` (L 705) | tier-1 gain reversed after a converged refit, "the fourth gain to die" | **NO — job 553** |
     | `pump_off` (B16, L 710) | tier 1 better on all three draws unrefit, "the gain REVERSED" | **NO** |
     | `kabs_m` 1.14 (L 629) | the paired TDD gain "is level-mediated and returns on refit" | **NO** |
     | `unl_mult` 0.70 (L 604) | "the refit restores the level and the insulin both" | **NO** |
     | `act_k` 1.5 (L 667) | paired fidelity, AFTER a refit that held the level | partly — weakest case |
     | `sg_kappa` 0.15 (L 639) | holding the mean cost `resid_m` −20.43 mg/dL/h of drift, widening both tails and doubling the lows | **NO — and it is the one that matters most** |
     **`sg_kappa` IS THE ONE TO RUN.** The overlay calls it "the only mechanism that has ever closed the
     damped change response" (e-pool mean 1.33 -> 1.06, TIR 1.28 -> 1.06). It was declined because the
     refit paid for the lost restoring force with 12.7 mg/dL/h of EXTRA CONSTANT DRIFT. On a drift-free
     body there is no drift to deepen: the arm would run high instead, a different and possibly cheaper
     failure — and what it buys is exactly the row every A6 configuration has been losing.
     **THE METHOD LESSON, which is the durable part.** When a fitted layer is REMOVED, every verdict that
     the layer mediated expires with it, and the expiry is invisible because the lesson text still reads
     as a finding. Before proposing anything new after deleting a fitted term, **re-read the declines
     first** — two of the three things worth running today came out of this audit rather than out of a
     new idea. And SEQUENCE them: `si_norm` 1.0 and `act_frag` both act by adding glucose disposal, so
     measuring each against the OLD reference and adopting both would double-count. `act_frag` is being
     re-based on `nr3`.

814. **`act_frag` PASSES ALONE, FAILS ON TOP OF `si_norm`, AND THE TWO CANNOT BE SEPARATED — they are
     alternatives, and I adopted one before the comparison existed (jobs 553-556).** Second confirmation
     of L 813's audit: L 705 closed `act_frag` when a converged `resid_m` refit reversed its tier-1 gain,
     and on a drift-free body it passes against nr2 (tier 1 −0.0046 [−0.0217, +0.0122], score **−0.0131**
     [−0.0183, −0.0076] excluding 0 in its favour — a larger score win than `si_norm`'s −0.0091).
     **NOT REDUNDANT, NOT ADDITIVE.** `si_norm` 1.0 LOWERS the level (bg_mean −2.59) and TDD (−0.91 U/day);
     `act_frag` HOLDS the level (−0.14) and spends its effect on dispersion (`bg_cv` +0.56) and the low
     side. Both add low time, and nr3 had already crossed the donors on t70 and lows, so ON TOP of nr3
     `act_frag` FAILS: tier 1 **+0.0456** [+0.0250, +0.0675], score +0.0101 [+0.0024, +0.0184], worse on
     7 of 8 |gap| rows, lows 1.142 and t70 2.086 against the donors' 1.077 / 1.673. I registered the
     mechanism right ("the LOW SIDE the thing that fails") and the magnitude wrong ("score still
     better"). **Once a reference has CROSSED the donors on a row, further movement the same way is a
     cost — read the guard as |gap|, never as direction.**
     **HEAD TO HEAD they are not separated** on tier 1 (−0.0092 [−0.0257, +0.0065]), score (−0.0040
     [−0.0098, +0.0016]) or the change half (level-adjusted TIR 1.11 against 1.10; `act_frag` better on
     mean 1.11/1.13, median 1.12/1.19, t70 1.34/1.38; `si_norm` far better on t54, 0.99 against 1.47).
     nr3 stands on a pre-registered tie-break — which I drafted INCONSISTENTLY (one clause "replace iff
     TIR <= 1.10", another implying a 0.05 tolerance) and resolved toward no change, the default an
     ambiguous rule should take.
     **TWO PROCESS LESSONS.** (1) I made `si_norm` the reference while an untested alternative with a
     better score delta and a far better level was already queued. "It passed its bar" is not "it is
     the best available": **when two candidates are in flight for the same slot, adopt neither until
     they have been compared to EACH OTHER**, not only to the old reference. I was careful about
     double-counting and not about selection. (2) **`python <<PY | tee LOG` takes its exit status from
     `tee`, so a FAILED GATE DOES NOT FAIL THE JOB** — 554 reported "done" with its assertion unmet, and
     every job in this series had that shape. `set -o pipefail` in every job script. 554's gate was
     itself wrong as well: it compared `--set` as a STRING, and `--set` is an order-insensitive dict —
     compare parsed key-value pairs. And a publish gate I wrote hashed BodyParams VALUES and failed on
     three new fields and a changed default that nothing reads while the switch is off; the behavioural
     version (trajectory hash, 40 people, rng stream checked) passed bit-identical. **Gate on the
     quantity that has to be invariant, not on a proxy that can differ harmlessly.**

815. **`nr4`: THE FOUR LIFE MODULATORS ON, ADOPTED BY PETE — and the change half now needs a CUMULATIVE bar,
     because per-step bars let it drift (job 557).** Stress, B6 illness, B5 menstrual and B14 steroids switched
     on together over nr3 (`--disable` reduced to `act_frag`). Their only prior test (L 582) carried a
     `resid_m` refit, so by L 813 its verdict had expired.
     **COHORT** against nr3's own draws: tier 1 **−0.0161** [−0.0293, −0.0046] excluding 0 IN ITS FAVOUR,
     score −0.0038 [−0.0103, +0.0020]. Toward the donors on t70, TIR, t180, bg_mean and `bg_cv`; away on
     lows/day, t54 and TDD.
     **THE PREDICTION, registered from the registry's own rates.** Time-averaged SI loss ~1.5-2% (stress
     ~0.35, illness ~0.8-1.0, menstrual ~0.25, steroids ~0.03), so the level should recover +0.4 to +0.8
     mg/dL of nr3's 2.2 overshoot. Observed **+0.89** — just past the top, the arithmetic roughly holds. TDD up
     as predicted (+0.38 U/day). `bg_cv` predicted UP and came out DOWN (−0.09): wrong.
     **WHAT IT SAYS ABOUT `si_norm` 0.92.** The modulators recover +0.89 of the −2.59 mg/dL that `si_norm` 1.0
     took, so they are worth ~2.7% of sensitivity against the 8% that 0.92 stood in for — **0.92 was ~3x too
     large a stand-in**, and L 516's "the level the old modulators held" was the `resid_m` level fit, not the
     modulators.
     **CHANGE HALF and the reason this went to Pete rather than self-adopting.** Level-adjusted TIR 1.19 against
     nr3's 1.10 — +0.09, inside the 0.10 bar as registered. But that bar was PER STEP, and TIR has moved
     **1.03 (nr2) -> 1.10 (nr3) -> 1.19 (nr4)**, +0.16 cumulatively, already 0.06 past a cumulative 0.10 from
     nr2. In units: the field's TIR moves **+9.64 percentage points per log-unit of insulin** across 580 real
     settings edits; nr2's twins +9.44, nr4's +8.21 — they now respond at ~84% of the field's size where nr2's
     responded at ~97% (a 10% insulin increase: field +0.9 TIR points, nr4 twins +0.8). Same direction as the
     standing potency gap, and not statistically resolved (the ratio's CI is ~+-0.3). I first told Pete the
     next adoption would have "~0.06 of room" — backwards; nr4 is already 0.06 OVER a strict cumulative bar,
     which Pete knowingly accepted.
     **THE RULE FROM HERE: no candidate may take level-adjusted change TIR above 1.19, and anything that brings
     it back toward 1.03 has priority.** A single-row bar applied step by step can pass every step while the
     row it protects drifts — L 683's single-row-rule lesson, along the TIME axis rather than across rows.
     Remaining L 813 candidates (`pump_off`, `kabs_m`, `unl_mult`) are re-based on nr4 and held to it.

816. **MY POST-PROCESSING RAN `lifestats` BEFORE THE MEAL LABELLER IN EVERY JOB FROM 540 TO 558, SO FOUR ROWS
     SILENTLY LEFT THE SCORECARD — and the paired verdicts survived it, which is the lesson's other half.**
     `lifestats` computes `unann_pulses_day`, `pulse_peak_h`, `pulse_dur_h` and `pulse_peak_per_g` from each
     person's `meals_labeled.csv`, which `meal_response` writes. My `post()` ran them the other way round, so
     `lifestats` found no labels and dropped the rows: 47 / 50 rows per draw instead of 51 / 54. Proved by file
     times on nr4's draw 1 — `life_stats.csv` 20:10:59, the person's `meals_labeled.csv` 20:11:06. MODEL_GUIDE's
     own "Running it" had the right order; the job template I copied forward did not, and **nothing failed** —
     a missing row is not an error, it is just not scored. Found only because regenerating MODEL_GUIDE § 10
     produced 63 rows where the guide documented 70.
     **WHAT IT DID AND DID NOT DAMAGE.** Every comparison today was PAIRED within one `score.py` call, so both arms
     lost the same rows and the verdicts stood as comparisons — on a reduced instrument, missing exactly the
     meal-appearance rows the candidates could move. Re-checked on the full set (job 559, with nr2 re-simulated
     because its traces had been dropped): nr3 vs nr2 tier 1 +0.0046 / score **−0.0105** (was −0.0091), nr4 vs nr3
     tier 1 **−0.0161** / score −0.0024 (was −0.0038). **Neither adoption changes.** Absolute scores from 540-558
     are NOT comparable to anything on the full set.
     **THE GATE THAT WOULD HAVE CAUGHT IT AT JOB 540**: assert that every scored arm's `compare_life.csv` carries
     the four pulse rows (job 559's G1). A scorecard that can lose rows without failing needs a ROW-COUNT gate,
     not only a wiring gate — the same family as L 806 (a summary file is not proof of success) and L 692 (a
     changed row set changes the score).
     **AND THE AUDIT'S LAST THREE (job 559):** `unl_mult` 0.735 is CLOSED (tier 1 +0.0498, score +0.0141, level
     −6.2 mg/dL as predicted); `pump_off` and `kabs_m` are OPEN TRADES — each brings change-response TIR back
     toward the field (1.19 → 1.04 and 1.02), which ground rule 9 prioritises, and each pays for it (`pump_off`
     a resolved +0.0072 on the cohort score; `kabs_m` a change-response t70 of 1.63 against 1.30). Both go to Pete.
     **L 813's audit outcome in full:** of five candidates closed by a refit that no longer exists, two passed and
     were adopted (`si_norm` 1.0, the life modulators), one is an unseparated alternative (`act_frag`), one failed
     on its own merits (`unl_mult`), and two are trades (`pump_off`, `kabs_m`). None failed for the reason the
     record had given.

817. **`nr5`: THE PERSON'S OWN PUMP SUSPENDS ON, ADOPTED BY PETE BECAUSE IT IS MEASURED — and it puts the change half
     back inside the original cumulative bar.** Pete, 2026-12-03: "we should adopt pump off because it's a real
     measured thing". `pump_off` (B16) is clock-keyed Poisson suspends at lnN(0.234, 0.60)/day with duration and
     onset from the donors' own clock shares, measured on 7,302 donor episodes (L 699-710). Closed at L 710 because a
     `resid_m` refit reversed its tier-1 gain; that refit no longer exists (L 813).
     **IT FAILS THE OVERALL-FIT BAR AND THE COST IS IN GLUCOSE SHAPE, NOT OUTCOMES.** Against nr4 over 10 paired draws
     on the full row set (job 559): tier 1 −0.0016 [−0.0124, +0.0098] level, score **+0.0072 [+0.0006, +0.0141]
     worse**. Decomposed per row, paired within seed: tier 1 net slightly BETTER (weighted −0.064; 8 rows closer, 5
     further), tier 2 the whole cost (+0.673; 19 rows further, 13 closer), tier 3 +0.136, mostly small-n Libre 3.
     Suspends withhold insulin and inject high excursions, so `bg_cv` 35.70 → 36.13 against the donors' 34.65 (worse
     on 9 of 10 draws), with `bg_skew` and day-to-day structure following. **State a match on ONE row as one row:**
     I first summarised it as "matches the donors but worse on the cohort", which read as two different targets to
     Pete — both are twins against donors, one statistic against the weighted 67.
     **WHAT IT BUYS.** Mean glucose **151.40** against the donors' 151.41 (nr4 150.07) — partly mechanical, since
     suspends withhold insulin and nr4 ran 1.3 low, but the behaviour that does it is the donors' own. And the change
     half: level-adjusted mean **1.10**, TIR **1.04**, t70 1.40, t54 1.03 against nr4's 1.18 / 1.19 / 1.30 / 1.05 —
     the twins now move TIR ~96% as much as the field for the same settings edit, where nr4's moved ~84%.
     **THE CUMULATIVE BAR GOES BACK TO 1.13, not forward to 1.19.** L 815 loosened the ceiling to the level nr4
     reached. nr5 is back inside the original bar (within 0.10 of nr2's 1.03), so the ceiling is restored rather than
     the loosened one ratcheted forward — a ceiling that only ever moves to wherever the last adoption landed is no
     ceiling.
     Over 10 draws nr5 scores **0.384 ± 0.029**, tier 1 **0.195 ± 0.038** (`tools/scorecard.py`, which refuses an arm
     missing the pulse rows). MODEL_GUIDE regenerated on it; the regeneration of nr4 earlier the same day had deleted
     the guide's "Running it" block with the span it replaced, restored here.

818. **THE REFERENCE IS THE CODE'S DEFAULTS.** Pete asked why `kabs` and `kabs_m` were two names: they are one
     quantity, the second an experiment hook because `--set` cannot reach `BodyParams`. The same pattern meant the
     defaults were NOT the reference — `rcl_mult` and `unl_mult` lived in nr5's `--set` string, `act_frag` and
     `flow_sd` defaulted ON while the reference ran them off, and `pump_off`, `site_clock` and `gb_own` were opt-in —
     so "run it with defaults" built a body nobody validates, and the reference had to be reassembled from an
     18-name command line (how nr2 carried two inert residual keys). Folded: `egp_share` 0.62, `rcl` x0.16667 (applied
     after calibration exactly where World applied it), `unl_mult` 1.05, `pro_onset` N(60, 20) − 15, `graze_keep` 0,
     `flow_sd` 0, `act_frag` off, `site_clock` / `pump_off` / `gb_own` on, the nr2 templates as the default file.
     **Two traps in a fold, both handled.** (1) A folded MULTIPLIER must not survive as a hook: 0.16667 on an
     already-cut default is 1/36, so an old command would silently build a different body. `rcl_mult` and
     `pro_onset_add` now accept only the reference's own value (a no-op) and raise on any other. (2) Replacing a random
     draw by a constant shifts every later draw: the old U(0.7, 0.9) for `egp_share` is still TAKEN and discarded, so
     each person's stream stays where the measured arms had it. **Gate: 16 of 16 people bit-identical in `truth.bg`**,
     the frozen nr5 tree with its full command against the new tree with `--enable rc_own` alone. Next, separately
     gated: delete the dead experiment hooks (`kabs_m` first).

819. **26 DEAD EXPERIMENT SWITCHES DELETED WITH THEIR CODE — ~280 lines, 248 → 218 options, bit-identical at the
     defaults.** The rule for what goes: an off-by-default branch whose experiment is recorded as declined, null or
     closed — `kabs_m`, `meal_lag`, `ge_beta`, `sg_rate`(+tau), `sg_km`/`sg_g0`, `sg_h_lo`(+ins), `cr_tau_off`,
     `kappa_ins`, `ge_split`, `ge_spare`, `ex_up_mult`, `meal_slow`, `meal_wave2`(+delay), `pro_g_own`, `pro_shift`,
     `ov_dur_own`, `act_rho`, `unent_light`, `unent_split`, `entry_size_b`, `ex_dur_cap`, `met_own` — and the fields,
     ODE branches and trait plumbing only they used. What stays: every ablation switch for an on-by-default component
     (switchability is this role's goal, not clutter) and the hooks the overlay documents as usable tools. Gate: 16 of
     16 people bit-identical in `truth.bg` against the published L 818 tree. **A deleted switch must be REFUSED, not
     ignored**: `--set kabs_m=1.14` on the new tree would otherwise run as its own control with no error — the L 554 /
     655 signature — so `cohort.py` carries a `REMOVED` set and stops with a pointer to the frozen tree. The open
     `kabs_m` trade survives as a question about `kabs`'s DEFAULT (0.05 against Dalla Man's 0.057), one name for one
     quantity.

820. **`kabs` STAYS 0.05: Dalla Man's 0.057 as the code default is cohort-level and moves the change response AWAY
     from the field, and the published value is too weak an anchor to outweigh that (Pete 2026-12-03).** Job 560,
     frozen tree with `kabs` 0.057 as the dataclass default against nr5, 10 paired draws: tier 1 +0.0022
     [−0.0087, +0.0122], score −0.0030 [−0.0089, +0.0030], both including 0; mean glucose 151.40 → 150.70, t70
     1.70 → 1.75. Change half, 588 e-pool events against `pqe1`, level-adjusted: mean 1.10 → 1.16, TIR 1.04 →
     **1.14** (past the 1.13 ceiling), t70 1.40 → 1.51, t54 1.03 → 1.03 — every row that moves, moves away.
     **It does NOT reproduce the `kabs_m` arm (L 813: change TIR 1.02)**, because a dataclass default also reaches
     `person.py`'s calibration probes (`_probe_csf_effective` / `_probe_cr_true` build a `Parcel` from `bp.kabs`),
     where the hook applied after calibration — so the carb sensitivity is calibrated against the faster gut and
     the two are different bodies. A post-calibration hook and the default it stands for are not interchangeable;
     measure the default itself before adopting. **Why the literature value does not win by default:** it was
     identified in non-diabetic adults on a standardized lab meal, it is the gut step after Dalla Man's own
     nonlinear stomach (two first-order steps in series trade off, so it is meaningful only beside their kmax
     0.056, not beside our kcal-saturating stomach), our notes carry it "[unverified against Table 1]", and the
     same model family's T1D simulator uses 0.021–0.58 (median 0.155) while ReplayBG's T1D prior is 0.0043 — a
     ~100x range in which 0.05 against 0.057 is invisible. 0.05 is no better identified (fitted to labels since
     redefined, L 626; the labelled duration moves x0.999 between them, L 627), so the change half is the only
     discriminating measurement and it favors 0.05. The code comment now says so.

821. **nr5's t70 change ratio 1.40 means the twins' low time moves LESS than the field's (field / twin: +2.00
     against +1.43 per log-unit of insulin), it is not resolved (90% CI [0.74, 2.35]), and what there is of it
     sits with the donors who have the most lows, not with one kind of edit.** Read off `pqe1` on disk, no new
     compute (`runs/2026-12-03-additive-split/t70_split.py`, `t70_rtm.py`). (1) **Not regression to the mean**:
     edits react to the recent past (corr(x, pre t70) −0.145), but adding each row's own pre value to the field fit
     moves t70 1.40 → 1.32 and TIR 1.03 → 1.11 — small, and TIR's goes the other way. (2) **Not one edit type**:
     every split is > 1 — basal/ISF-only 1.16, CR 1.66, target 2.08 (n 111) — with CIs that overlap. (3) **By the
     donor's pre-edit low time the two sides differ in shape**: the field's t70 response is +0.37 / +1.78 / +4.15
     across terciles (×11), the twins' +1.16 / +1.38 / +1.85 (×1.6), and the twins' own baseline is compressed
     toward the middle in the same terciles (1.06 / 1.73 / 3.39 against the donors' 0.32 / 1.76 / 4.34). So twins
     of low-prone donors are not low-prone enough and respond too little, twins of rarely-low donors have too many
     lows and respond too much — L 744's per-person compression, on the low side. The field's terciles are sorted on
     its own noisy pre value, which exaggerates their spread, so read the ×11 as an upper bound. (4) Direction is
     asymmetric the opposite way on the two sides — the field's t70 moves on insulin CUTS (+1.91, twin +0.63) and
     not on additions (−0.20, twin +1.51) — which may be treatment behavior or selection; not separable here.
     No component is indicated; a candidate would have to raise per-person low-side spread, and TIR (1.03) is the
     row Pete weights for change prediction.

822. **Pre-emptive low defense is a measurable personal trait, the twins carry about a third of its spread, and it
     explains little of their low-side compression** (Pete 2026-12-03: "reaction to lows and how aggressively people
     try to prevent them is very much an individual trait"; job 561, `runs/2026-12-03-additive-defense/`). In code the
     REACTIVE traits come from the donor (`treat_thr`, `treat_grams`) and every PRE-EMPTIVE one is a population draw
     (`pro_onset`, `pro_grams`, `p_retreat`, `low_alert`, `p_wake_alarm`, `behavior.py:378-385`). Instrument: quiet
     falls (no carb entry or user bolus in 2 h, CGM crossing down through 110 with a 15-min change <= -10, one per
     hour), and per fall the mean ICE over the next 30 min — unlogged eating plus counter-regulation — and
     whether CGM reaches < 70 within 45 min. Twins use the donors' own ICE recipe (`ice_gen/extract.py`: v +
     ISF_tdd x absorbed, ISF from the person's own TDD); Loop's `candidateICE` uses the settings ISF and is NOT
     comparable (it spread the twins −87 to +109 against the donors' 18 to 52). **Donors (195):** post-fall ICE p10/50/90
     17.7 / 35.4 / 52.8 mg/dL/h, split-half rho **0.85** (odd / even days), against own t70 −0.29 (−0.31 partial on
     TDD; −0.30 cross-half). Dividing by ISF over-corrects (rho −0.86 with ISF), so keep mg/dL/h. **Twins (one nr5
     arm, `tmpl_cycle`, 168 x 28 days, 164 pairs):** post-fall ICE median 30.7 against 36.0; twin vs own donor rho +0.36,
     **+0.29 partial on TDD**. By donor post-fall-ICE tercile the donors read 22 / 36 / 49 and their twins **26 / 30 / 35**,
     about a third of the spread. But the low-time consequence is small: t70 donors 2.26 / 2.65 / 0.87 against twins
     2.16 / 1.80 / 1.22, and the twin's t70 miss (twin − donor) correlates only **+0.13** with the donor's post-fall ICE.
     So keying `pro_onset` to the donor would sharpen a real trait and close little of L 821's per-person low-side
     compression (twin-donor t70 rho 0.38 here). That post-fall ICE is not pure behavior — counter-regulation and insulin-model
     error sit in the same ICE — so a fitted `pro_onset` would also absorb those.

823. **Per-person body parameters below ISF are NOT recoverable from a closed-loop record; ISF's magnitude is.**
     (Pete 2026-12-03 asked whether the twins should take the body's specific parameters fitted from each donor's
     record instead of going through surrogates like ISF and carb sensitivity. Tested on the twins first, where truth
     is known: `runs/2026-12-03-additive-identify/`, jobs 564-565, the nr5 `tmpl_cycle` arm `df_nr5`, 168 x 28 days.)
     Every estimator reads only what a donor record holds — CGM, delivered insulin, logged entries, user boluses — and
     is compared with the twin's own body by an open-loop probe. Spearman rho against truth, split-half odd/even day:
     | quantity (true spread) | estimator | vs truth | split-half |
     |---|---|---|---|
     | insulin response SIZE (ISF) | 30-min fasting blocks, dG on Loop-curve activity | **+0.82** | — |
     | insulin action timing (peak 106 +- 14 min) | same blocks, best-fitting curve peak | +0.19 | +0.65 |
     | same | carbless user corrections (L 726's field route) | +0.01 (n 15) | — |
     | gastric emptying (`kempt`; ra peak 66 +- 14 min) | ICE centroid after isolated entries >= 20 g | +0.23 | +0.36 |
     | rise at zero insulin (18.5 +- 8.6 mg/dL/h) | zero-delivery runs >= 90 min, raw / ICE-adjusted | −0.08 / +0.01 | +0.49 |
     The failures are VALIDITY failures, not sample size: the timing estimator is stable (split-half 0.65) and still
     tracks truth at 0.19, i.e. it converges on something else — it rises with the number of fasting blocks (+0.41),
     which is behavior. Within formulation it is +0.02 / +0.25 / +0.47 (fiasp / lispro / lyumjev). Corrected for its
     own reliability the ceiling at unlimited data is ~0.21 for timing and ~0.32 for emptying, so a donor's four
     months instead of 28 days does not rescue either. Carbless user corrections are too rare to fit per person (15 of
     168 twins have >= 3 in 28 days). Zero-delivery runs are mostly Loop's own zero temps at glucose ~85
     (window median), selected by falling glucose, so they measure the controller's response, not the body at rest.
     And these are the EASY case: the twins have no model error, and real donors add unlogged-eating structure the
     estimators already cannot separate. **Rule: per-person fits stop at the response size; timing, emptying and the
     zero-insulin balance stay population draws with their evidence.** Recheck if a record ever carries an exogenous
     perturbation (a clamp, a standardized meal test, a deliberate suspend).

824. **On the same edits with one scorer, the additive model is the weakest of the three tools at RANKING edits and
     sits between the others on SIZE; replay ranks best and overstates size most** (Pete 2026-12-03;
     `runs/2026-12-03-additive-identify/three_tools.py`). 269 e-pool settings edits on 227 donors common to nr5
     (`pqe1`), ice's current base generator (`pssq9lkimuig1.25gl90_160pB`, five trainings averaged, predicted from
     the pre-edit window) and fixed-ICE replay (from the same ice files). The two scorers' field changes agree
     exactly (r 1.00). Size is additive's structural design (field response per log-unit insulin with need shift,
     CR, target and pre level as covariates, over the tool's), 1 = right, > 1 = the tool moves too little:
     | | Pearson r: additive / generator / replay | size field/tool: additive / generator / replay |
     |---|---|---|
     | mean | 0.35 / 0.38 / **0.51** | 1.44 / **0.97** / 0.58 |
     | TIR | 0.14 / 0.25 / **0.34** | **0.99** / 0.79 / 0.62 |
     | t70 | 0.23 / 0.41 / **0.46** | 1.95 / **1.20** / 0.43 |
     | t54 | 0.12 / 0.20 / **0.29** | **0.91** / 0.34 / 0.11 |
     Paired on the same donor-bootstrap draws (90% CI), additive ranks below replay on every row (mean −0.16
     [−0.23, −0.09], TIR −0.20, t70 −0.22, t54 −0.16) and below the generator on t70 (−0.18 [−0.31, −0.05]), with
     TIR (−0.12 [−0.25, +0.01]) borderline. On size it is the closest on TIR and t54 and under-moves mean and t70; the
     generator is closest on mean and t70; replay overstates every row, t54 ~9x. **This subset reads nr5's size
     worse than the full 580 edits do** (mean 1.11 / TIR 1.03 / t70 1.47 there), so quote a pool's own ratio with
     its event set. Why additive ranks worst: its prediction comes from a twin rebuilt from the donor's traits, while
     the generator and replay both start from the donor's own pre-edit weeks — per-person information additive does
     not carry (L 744, 821, 823). The lever for its ranking is therefore per-person state, not the body's response.

825. **Starting each twin from its donor's pre-edit settings and recent state does NOT close the ranking gap of
     L 824** (Pete 2026-12-04; job 566, `change_e/arm3.py`, `runs/2026-12-03-additive-identify/state_cols.py`).
     Two arms against nr5's `pqe1` on the 588 e-pool events, same seeds, tree and templates, every run different
     from `pqe1` (1176 of 1176): `sse1` runs the twin at the settings actually in force before the edit (the
     template's differ by > 10% for 18-20% of edits), and `ste1` adds the donor's state over the 28 days before
     the edit — TDD, carb grams and entries per day, user boluses per day as ratios to the whole record (clipped
     0.5-2), and the quiet-night glucose shift added to `gb_own` (582 of 588 events usable). Full 580 edits, size
     field/twin (1 = right) and rho:
     | | mean | TIR | t70 | t54 |
     |---|---|---|---|---|
     | pqe1 | 1.11 / +0.33 | 1.03 / +0.18 | 1.47 / +0.16 | 1.04 / +0.13 |
     | sse1 | 1.37 / +0.31 | 1.27 / +0.15 | 1.44 / +0.18 | 1.07 / +0.05 |
     | ste1 | 1.14 / +0.33 | 1.10 / +0.15 | 1.21 / +0.14 | 1.22 / +0.06 |
     On L 824's 269 common edits, Pearson r for pqe1 / sse1 / ste1 is mean 0.35 / 0.38 / 0.41, TIR 0.14 / 0.17 /
     0.18, t70 0.23 / 0.20 / 0.17, t54 0.12 / 0.07 / 0.07. Paired on the same bootstrap draws, ste1 − pqe1 is mean
     +0.06 [−0.02, +0.13], TIR +0.04 [−0.04, +0.14], t70 −0.07 [−0.15, +0.03], t54 −0.05: no row excludes 0, the
     central-tendency rows gain a little and the low-side rows lose a little. Against the generator ste1 ties on
     mean (+0.03) and stays below on TIR (−0.07) and clearly on t70 (−0.25 [−0.35, −0.12]); replay still leads on
     every row. Settings alone (`sse1`) move the size AWAY from the field (TIR 1.03 -> 1.27, past the 1.13
     ceiling) and the state brings it back (1.10). **So L 824's "the lever is per-person state" is refuted for
     state as summary rates**: what the generator and replay carry that the twin does not is the donor's actual
     pre-edit glucose and ICE trajectory, not their settings or their 28-day averages. `arm3.py` stays as a tool
     (`ARM_ABSSET`, `ARM_STATE`; both off reproduces `pqe1` bit for bit); nothing is adopted.

826. **Meal-detection headroom (Pete 2026-12-05, ledger O4; jobs 582, 583, 585, 587, 588;
     `runs/2026-12-05-additive-headroom`).** A plant-side oracle (`behavior.py`: `oracle_k`, `oracle_size`, `oracle_p`,
     `oracle_fa_day`) enters each meal the person did not enter, k min late, dated to the true start; Loop doses on its
     own. On the 168 pilot twins × 2 draws, `weight_cal`, no entries: ΔTIR +4.1 / +4.3 at k = 0 (stock / gr2), +2.2 /
     +2.4 at 30, +0.8 at 90, Δt<70 +0.5 → +0.2; size error up to ±50 % or a typical size is inside the CI from 30 min.
     Against the needs dial (job 588) at equal Δt<70, detection pays to ~90 min on stock and ~30 min on gr2, whose dial
     is twice as cheap; eda's detector A loses to the dial on both because of its false alarms (alone: ≈ 0 TIR, +0.3
     t<70). Body dependence (job 587): meal speed ×0.7 / ×1.4 and insulin potency ×1.3 move ΔTIR ≤ 0.8; potency adds
     ~0.2 to Δt<70. **Traps met:** the oracle first entered already-announced meals a second time (fixed 512652c0: only
     `not meal.entered`); an arm script that never created its output dirs ran no arms and exited 0 (578 / 579 → 582 /
     583); the scorer's `d*` glob caught the body-dependence dirs (`HR_DGLOB`, default `d[0-9]*`). **Limit:** the twins
     lose 7.8 TIR from today's entries to none, the broad-bed replay 18.8 (E63): every ΔTIR here is a lower bound and
     the twins' absolute GOALS levels (stress 69.1 stock) are optimistic against E63's 63.9.

827. **Mechanisms as regimes (Pete 2026-12-05, TIDEPOOL-176; jobs 584, 589; `runs/2026-12-05-additive-statelog`).**
     Held out by person, from CGM and insulin history: the hyperglycemia sensitivity drop (R² 0.88), insulin absorption
     (0.79) and plasma insulin (0.58) are recoverable; meal appearance, total and post-meal sensitivity, fat sensitivity
     and EGP partly (0.2–0.5); circadian, day-to-day, menstrual, illness, exercise and life drift not at all; HAAF only
     between people. Loop's IOB / COB / RC / ICE add ≤ 0.05 R². Loop's own forecast (RMSE 32 / 54 / 88 at 30 / 60 /
     120 min, reading low by +4.5 / +15 / +34, as in eda's field result) loses 23–39 % of its error to a correction
     from history; every true state together removes only 3–4 mg/dL more, the best single ones ≤ 1 (meal appearance at
     30 min, total sensitivity at 60–120, EGP at 60). The forecast headroom is in history, not hidden physiology.
     `--export-forecast-curve` leaves `truth.bg` bit-identical (112 / 112).

828. **Why the twins lose less to no entries than E63's replay (TIDEPOOL-185; jobs 593, 595, 596;
     `runs/2026-12-05-additive-headroom/mac`, Mac, the box's pinned engine).** Of the gap (twins 7.8, replay 18.8),
     about 2.2 was definition: O4's "none" kept the person's corrections and hand-dosed boluses, E63's `fa` drops every
     user bolus. The new switch `no_user_bolus` (off by default, `world.py`; draws unchanged, actions dropped after the
     decision, so the gate holds: 0 failures) gives the fully automated twin: 70.8 → 60.2 weighted median, paired −8.5
     (stock) / −8.0 (gr2), TDD 39.9 → 32.0. The rest is not on the twin, as far as five tests reach. (1) Per event the
     twins match the field on eda's excursion measure (`unannounced_field.py`): TIR lost to unannounced meal-like rises
     3.13 against 3.2 weighted, 10.6 against 10.2 in the < 3 boluses/day stratum; rises per day and their size match,
     the twins peak ~25 min later. (2) For an unannounced rise of a given size, the twins' Loop gives at least the
     field's extra insulin above schedule over 4 h (in ISF mg/dL: 175 against 150 at a 60–80 rise) with the same
     return. (3) Ablation, a1 → fully automated, paired: reference −8.46; no glucose-dependent insulin action
     (`kappa_mult` 0) −8.19; `sg_mult` 0.5 −8.95; `insulin_potency` 1.3 −7.00; `ppr_a` 0 −7.44; `meal_k` 1.4 −8.43.
     Glucose rises 2.5–3.0 mg/dL per U/day of insulin lost in every arm. Glucose-dependent clearance is NOT the
     explanation I expected it to be; closing the 0.63 per-unit gap (potency) makes no entries cheaper, not dearer.
     (4) The person's low-side eating halves (rescue + proactive 30 → 15 g/day), offsetting ~1.5 of the 7 U/day
     removed. (5) E63's replay keeps insulin flat (43.3 → 42.0 U/day) while mean glucose rises 61 mg/dL; the twins' Loop
     gives 18 % less with glucose up 18. Unmeasured, stated as the observation it is: the replay counterfactual keeps
     the donor's realized ICE, which carries no clearance response to the higher glucose it produces. O4's headline on
     the fully automated person: ΔTIR +4.8 / +4.5 at k = 0, +3.2 / +2.7 at 30, +2.1 / +1.6 at 60, +1.3 / +0.7 at 90
     (stock / gr2); over the needs dial +2.0 / +1.7, +0.9 / +0.6, +0.2 / −0.3, −0.1 / −0.1. **Trap met:** an arm
     queued on another machine "for speed" (10 min assumed, 2 min actual) splits arms from their control; time one arm
     before splitting. Scorers: `nub_score.py`, `dial_ablate.py`, `field_excins.py`, `twin_excins.py`.

829. **On replay's change scoreboard the twins size the low tail of an EDIT about right and overstate a strategy
     SWITCH's low tail far less than replay, although near lows they defend LESS than their donors** (TIDEPOOL-221 /
     224, job 663, `runs/2026-12-10-additive-scoreboard/`). Each scoreboard event's nr5 twin (`templates_pilot_resid_nr2`,
     tree def15a04, `arm3.py` relative settings / forced strategy, 3 seeds, days 2–14 of CGM) for 113 of 123 events
     (10 donors have no template); replay v3 restricted to the same 113. Two size measures, 1 = right:
     the scoreboard's coefficient (field change on predicted, need shift as covariate) and the DIRECTION CONTRAST
     (field mean difference between the two directions ÷ predicted), with a 90% bootstrap interval.
     | edits (75) | coef add / replay | r add / replay | contrast add / replay |
     |---|---|---|---|
     | TIR | 0.59 / 1.14 | 0.32 / 0.50 | 2.29 / 2.17 |
     | p50 | 0.66 / 0.81 | 0.43 / 0.50 | 1.58 / 1.40 |
     | p2 | 0.54 / 0.28 | 0.36 / 0.29 | 0.77 [0.06, 1.50] / 0.47 |
     | t70 | 0.37 / 0.26 | 0.25 / 0.33 | **1.36 [0.65, 2.41] / 0.63** |
     Switches (38): contrast t70 0.14 / 0.04, p2 0.26 / 0.08, p50 0.95 / 0.67 — both overstate the switch low tail,
     replay ~3–4x more; the twins' switch middle is right-sized. (1) **The coefficient mixes rank with size**: it is
     about size x r x (field SD / predicted SD), so at r 0.25 a right-sized tool reads ~0.4. The twins' edit t70
     coefficient 0.37 sits beside a contrast of 1.36 (L 821's structural 1.40 on 580 e-pool edits, the same answer);
     quote the contrast for size, r for ranking. (2) Ranking: the twins trail replay on every edit row but p2, as in
     L 824. (3) **Near lows** (eda's `near_lows.py` definitions, unchanged, on 168 nr5 twins x 28 d from job 561,
     paired on 76 donors): of fast falls through 90, cross 70 45% vs donors 40%; held by an unlogged ICE rise 21% vs
     30% (0.40 vs 0.51 of held); held with no rise 18% vs 14%; crossings with logged carbs 30% vs 22%; ICE onset +20
     vs +20 min; low duration 25 / 60 vs 20 / 49 min (median / p90). The unlogged-hold share is not carried from the
     donor (twin-donor rho 0.11) and is not even a stable trait within a twin (split-half 0.12, donors 0.66), as L 822
     found for the pre-emptive draws. So the twins' sized low tail does NOT come from a stronger behavioral defense;
     which part of the body supplies it is not measured here. Script trap: concurrent seeds of one event shared
     `template.csv` and 28 of 678 runs read it half-written; `arm3.py` now writes `template_<seed>.csv`.

830. **The twins' strategy-switch miss is not in the insulin path; the twins get the switch's delivery right and turn
   it into too many lows (TIDEPOOL-221, for loopeval; research's micro-bolus handoff; `runs/2026-12-10-additive-microbolus`,
   on job 663's sb1 arms, tree def15a04).** (1) **Open loop, known answer.** Each switch event's temp-basal twin (38
   events x 3 seeds = 114) re-run with LoopEval's delivered stream replayed into a fresh World, no controller, the
   automatic units of every 30-min block re-spaced at equal units (manual boluses unchanged; `openloop.py`). Against a
   flat 30-min basal, t<70 points [90% CI, bootstrap over events]: 6 equal micro-boluses -0.39 [-0.58, -0.22], one
   bolus at block start -0.37, one 5-min basal at block start -0.21 [-0.34, -0.07]. All toward FEWER lows, none
   toward the switch's +. Two components carry the micro-bolus number: `dose_beta` (a 0.1 U bolus depot absorbs
   (0.1/15)^-0.1 = 1.65x faster; off: -0.17) and pump bolus noise (Omnipod `bolus_c` 0.12/sqrt(U) is a 38% sd on a
   0.1 U bolus; off with `dose_beta`: micro +0.05 [-0.04, +0.13], TIR -0.23 [-0.61, +0.14]: the known answer, ~0).
   The front-loaded 5-min arm stays -0.16 [-0.27, -0.07] with both off: the stream is glucose-adapted, so delivering
   a block's units earlier answers the glucose sooner; the flat 30-min arm is itself 0.25 worse than the stream's own
   5-min timing. (2) **Neither component reaches the closed loop.** LoopEval hands the plant each step's automatic
   delivery, automatic bolus included, as one 5-min TEMP-BASAL segment (`ClosedLoopSimulator.swift`, the
   counterfactual dose append, kept that way for Loop's IOB accounting): the plant's autobolus arm received 256 U of
   basal against the temp arm's 214 and the same ~100 boluses (all the person's own). So the twins' body never sees
   an automatic bolus as a bolus; `dose_beta` and bolus noise act only on manual boluses. Physiologically right
   (a pump's basal is pulses too, Jahn 2013; research handoff). (3) **Closed loop at matched people** (sb1, autobolus
   arm minus temp arm, 38 events): automatic +4.6 U/day [+3.7, +5.6] (field, eda's 41 switches, temp window vs
   autobolus window: +4.9; replay +2.7); manual -1.24 (field -1.19 median); total ratio 1.074 (field 1.054). Shape of
   automatic delivery: CV of units per 1-h window +0.23 (field +0.20, replay +0.22), 2-h +0.12 (+0.10), 3-h +0.07
   (+0.05), share in the top 10% of hours +0.068 (+0.059). Mean glucose -7.2 (field -6.9). t<70 **+0.35** [+0.22,
   +0.48] against the field's +0.05 and replay's +1.23 on the same events. The twins deliver what the field delivers,
   with the same sub-hour and hourly concentration, and get the level change right; the extra, more concentrated
   insulin then makes lows the field doesn't have. That is the near-low defense deficit of L 829 (unlogged holds 0.40
   vs 0.51 of held falls), not the dose. The twins' temp-arm level of concentration sits above the field's (CV 1 h
   0.77 vs 0.71), a level offset, not a switch effect. (4) **Bug found and fixed**: `Depot` was a value-compared
   dataclass, so `infuse`'s `dep not in self.depots` dropped a second same-rate bolus given before the first one's
   insulin arrived; its units never reached plasma. Only `dose_cv` 0 repeats rates (a micro arm read +43 mg/dL);
   `eq=False` fixes it, and 456 production-setting runs are unchanged by it.

831. **Insulin's apparent strength by glucose band, and a liver-suppression fade below Gb: the twins already carry the
   confound Pete described, and fading the liver arm at lows is declined (TIDEPOOL-233; job 721 on simbox;
   `runs/2026-12-11-additive-isf-by-glucose`, tree fcc0f0db + `fade.patch`).** (1) **Apparent ISF by band** (`isfband.py`:
   30-min quiet blocks, within person x band slope of glucose change on insulin absorbed x settings ISF, relative to
   100-130, person bootstrap). Donors 0.22 / 0.80 / 1.00 / 1.29 / 1.37 / 1.20 / 0.69 for 40-80 ... 250-400; twins
   0.49 / 0.73 / 1.00 / 1.14 / 1.06 / 0.95 / 1.25. With truth: removing carb appearance alone takes the twins' 40-80 band
   0.49 -> 1.05 (rescue carbs make insulin look weak at lows); removing carbs and scaling by the sensitivity state
   recovers the body's chemistry (1.09 ... 1.57 against chem 0.90 ... 1.48). The sensitivity state falls 1.18 -> 0.53
   from the lowest to the highest band (post-prandial, fat, circadian, lifestyle components; `si_hyper` small), so true
   strength (chem x si) is nearly flat, 0.99 -> 0.82: the confound is in the twins and cancels the chemistry. Twins match
   the field from 80 to 250; below 80 and above 250 the twins' insulin looks ~2x stronger than the field's, and on
   donors rescue, counter-regulation and chemistry cannot be told apart. (2) **`egp_low_fade` 1** (below Gb, insulin's
   suppression of EGP above basal scales by G/Gb; off by default, calibration-neutral; G1 bit-identical at 0, G2 112/112
   people differ). 10 paired draws: tier 1 +0.066 [+0.053, +0.081] worse, score +0.033 [+0.027, +0.041] worse; lows/day
   -0.17, t70 -0.35 [-0.44, -0.25], t54 -0.10, TIR +0.68 [+0.20, +1.19]: the twins' lows were already at the donors'
   (0.98 vs 1.08 per day, t70 1.70 vs 1.67) and the fade takes them below (0.81, 1.36, t54 0.09 vs 0.22). Change half
   (e pool, level-adjusted, field = 1.0): TIR **1.19**, t70 1.71, t54 1.76, mean 1.21 against the control's 1.04 / 1.40 /
   1.03 / 1.10: breaks the 1.13 rule. Draw 1000's apparent strength at 40-80 moves 0.49 -> 0.34 (toward 0.22) but 80-100
   moves 0.73 -> 0.57, past the donors' 0.80. **Declined**: weaker insulin at lows buys the field's apparent-ISF shape
   by losing the lows the twins already match and damping the response to settings changes. The field's weak apparent
   insulin below 80 is better read as rescue and defense behavior on top of a nearly flat true strength. Code not kept;
   the patch is in the run dir.

832. **Situation S1 on the twins: a walk with a 75% preset after a bolused lunch; the walk makes the low and the preset
   recovers about a tenth of it under every controller (TIDEPOOL-277, for project's situations track; jobs 772, 773;
   `runs/2026-12-13-additive-s1`; handoff `2026-12-14-project-frontier-s1-additive.md`).** `scenario_s1` (off by default):
   day-4 lunch of U x CR g, entered, bolused with exactly U units (a calculator bolus does not set IOB: Loop's recommendation
   was ~0 after a recent low); GAP min later a 45-min 4-MET walk and a 75% preset for 2 h; the twin's other plans in the window
   are cleared in every arm. 168 twins (tmpl_cycle), exercise-faithful setting, U 1-6, GAP 30/60/90, c1 / c2 / d1 (class 1 +
   mid-absorption ISF), plus no-preset and (c1) no-walk arms. (1) The walk against no walk: nadir -7 to -16 mg/dL (more with
   IOB), t<70 +0.8 to +3.0, t<54 +0.04 to +0.41. (2) The preset: nadir +0.9 to +1.5, t<70 -0.04 to -0.40, t<54 never up, in all
   three controllers. Loop's only move is to withhold: with no preset it is already at zero temp ~40% of the next 2 h, and the
   preset withholds 0.4-0.5 U more (d1 raises the zero share to 0.55-0.62, the units are the same). (3) d1 against c1 with the
   preset: nadir +0.4 to +0.9, t<54 mixed (+0.15 at ~2 U); c2 against c1: no consistent sign. So a fix at the preset start
   through the forecast or ISF has ~1 mg/dL of room on this body; frontier's arithmetic (class 1 misses ~50 mg/dL of forecast
   drop at 3 U) does not become nadir, because the bolus is already in. Absolute lows are worst at the smallest lunches (IOB
   here comes with covering carbs). (4) **Trap: a planned override written into the export's therapy timeline leaks into the
   mid-absorption-ISF path before its start** (job 772: 54 of 10,080 class-2 / d1 pairs dosed differently up to 4.5 h early;
   class 1 never). Send a scenario's preset through the plant protocol at its start (job 773: 10,080 of 10,080 identical).
   Replay exports donors' presets the same way; flagged to algo and frontier for E82/E83.

833. **Planned Temporary Overrides are sent by the plant at their start, not written ahead into the therapy timeline (the
   L 832 leak; job 774, `runs/2026-12-14-additive-ovlive`).** Overrides that start inside the exported history stay in the
   timeline; later ones go through the plant protocol at their start minute, already clipped at the next one's start.
   nr5 defaults, 112 twins x 14 days: class 1 matches the old path to float noise (max |dBG| 2e-9 mg/dL, every outcome
   equal), so class-1 results and the reference are unchanged; class 2 changes 10 of 112 twins (the ones a planned override
   used to reach early), cohort TIR 68.49 -> 68.50, t<70 2.99 -> 2.97. Replay's own path is clean on engine 4899779c
   (algo's direct test); the plant/candidate path or the older pin is with loopeval-replay to find.

834. **The twins on the prediction scoreboard, and the per-twin low defense: the engine fix is the real low-side gain, the
   defense is a consistent but non-significant addition (third track, TIDEPOOL-293; jobs 776, 777;
   `runs/2026-12-14-additive-predboard`; `docs/credibility/prediction-scoreboard.md`).** Each held-out settings edit's twin is
   run 14 d under BEFORE and AFTER settings, paired, 3 seeds, and the predicted change is scored against eda's matched-placebo
   reference (`natural-experiment-placebo.csv`, `ref_` columns), 95 people / 126 events (e32 83 / 110, pilot 12 / 16).
   (1) **Baseline on nr5 (pin-447d6869-era arms)**: ΔTIR bias −2.74, r +0.28, and the low side goes the wrong way
   (lows +0.78/wk against the reference's −0.22). (The spread comparison first written here — predicted spread a third
   of the reference's — is WITHDRAWN as a size measure, ceec2356: a twin holds the dosing effect alone while the
   reference holds that plus every other change over the two windows plus the sampling error of the control mean, and
   subtracting a matched placebo removes that term's mean, not its variance, so a correctly sized twin MUST show the
   smaller spread. The size measure is the reference regressed on the prediction; the mean statement, the reference
   showing +2.9 where the twins predict ~0, stands.) Held-out controls drift
   ΔTIR +0.36 and −0.20 lows/wk, so part of that reference-side low drift is the field's, not ours. (The −1.03 first
   written here is SUPERSEDED: it was one date per person and is sampling noise. `natural-experiment-placebo.md` measures
   the same 61 people over all 4,310 of their settings-free days at −0.20, which accounts for much less of the reference's
   low-side fall than −1.03 did.)
   (2) **Reading the low side as replay does** (reference regressed on the prediction, 1 = right-sized; its lesson 2): base
   0.48 Δt<70 / 0.42 Δlows, i.e. the twins overstate low-side change about twofold.
   (3) **The engine/plant fix is worth more than any body change tried here.** The same events on pin-a6d41c4b (contains
   88b90ccd) against the published pin, paired over events: Δt<70 |error| **−0.163 [−0.257, −0.068]**, Δlows bias
   **−0.273 [−0.531, −0.022]**, Δlows slope **+0.314 [+0.072, +0.555]** — all three clear. Slopes become 0.61 / 0.74.
   (4) **`pro_own`** (off by default): the twin takes its donor's own pre-emptive low-defense threshold. Every low-side
   statistic improves and none of them clears its CI — slopes 0.61 → 0.76 (Δt<70) and 0.74 → 0.79 (Δlows), r +0.29 → +0.38 and
   +0.35 → +0.41, lows bias +0.74 → +0.57, paired Δlows |error| −0.168 [−0.373, +0.053]. ΔTIR is untouched (bias −2.66 →
   −2.71). Five statistics agreeing in direction is a lead, not a result.
   (5) **The calibration target had to change, and the first one was measurable-wrong.** `pro_onset` swept over its whole
   range (5 → 105) moves the mean ICE over the 30 min after a quiet fall through 110 (L 822's instrument) by only
   **+2.3 mg/dL/h paired [+0.8, +3.7]**, against a donor spread of ~19 — that measurement cannot identify it. It does move lows
   (t<70 3.85 → 1.91, falls-to-lows conversion 0.135 → 0.083), so the target became the donor's own lows per week over the
   28 days BEFORE the edit (no leak), curve fitted on non-held-out twins only.
   (6) **Limit to quote with the row:** the twins span only 3.5–7.8 lows/week across that whole sweep, and **70% of donors
   fall outside it** (38% above, 30% below), so a per-twin defense mapped this way carries part of the donors' spread by
   construction. Gates: default tree + patch bit-identical to HEAD, and `pro_own` with an empty column identical to off
   (3 twins each); the knob arrived in 622 of 660 e32 runs and 106 of 108 pilot runs.

835. **The twin templates cover 168 of the 206 pilot donors, and the missing 38 are exactly the donors with no labelled
   meals — a silent filter that redefines every count downstream of it (2026-12-16, found while reconciling a
   scoreboard row against replay's event list).** `templates_pilot*.csv` carry 168 aliases; the 38 without one are
   precisely the 38 with no `ice_v32/meals/<alias>.parquet` (0% against 100% for the 168), because the build needs the
   labelled meals. `full/` exports exist for all 206, so a donor can look present everywhere else and still have no
   twin. The arm drivers then filtered events to aliases with a template (`arm3.py`, `arm4.py`:
   `E = E[E.alias.isin(T.alias)]`) **without printing what they removed** — so the published pilot arm silently dropped
   10 of 123 events (7 edits, 3 strategy switches, 8 donors) and the low-defense arm dropped a held-out target-only
   event. Both now print the dropped ids. **Two rules, both general:** a filter that drops rows without reporting them
   turns every downstream count into a different quantity than its name — my "9 of 126 scored" described the events that
   *reached* the scorer while I read it as the events that *qualified*; and **prose disclosure is not a count**, since
   the rows' own note said "the rest have no twin template or run" while no tool ever counted it, and a caveat a reader
   cannot audit is indistinguishable from one nobody measured. The coverage gap itself belongs upstream: whether
   anything systematic (a duplicated CGM stream, say) costs a donor its meal labelling is ice's labeller and replay's
   duplication screen to answer, on 38 against 168, not additive's to assert.

836. **A list built around another simulator's fidelity requirement is not an event universe, and the name said
   data quality** (TIDEPOOL-293; job 810; `runs/2026-12-14-additive-predboard`;
   `docs/credibility/prediction-scoreboard.md`). The pilot half of the scoreboard rows was scored on the events in
   **`clean_pt.txt`**, which reads as a cleanliness list and is a replay-fidelity list: it requires the replay
   counterfactual's mean glucose within 15 mg/dL of actual and its maximum under 450, in
   `runs/2026-12-05-defense-v2/real_edits/ctrl.py`. **A twin has no counterfactual-versus-actual identity to pass**, so
   the requirement is irrelevant to this simulator and silently restricted its pilot half to the windows replay could
   reproduce — which also means replay's row and those pilot rows were never scored on independently chosen windows.
   Confirmed by inheritance before it was believed: all 82 edit events in the pilot arm are on that list, and the arm's
   edits match `edits_pt.csv` exactly. **The guard is the one-line form of L 835's**: the arm driver and the scorer must
   each count their inputs, count their outputs and name what fell out, because here nothing fell out in the arm at all
   — the loss was already baked into the list the arm was handed, which is the harder version to see.
   - **Measured rather than asserted, in three parts, because old-against-new confounds the screen removed with the
     events added.** (1) The rebuilt run restricted to the previously published events reproduces them exactly, ΔTIR bias
     −4.963 / r +0.486 against the published −4.963 / +0.486, with all 108 shared runs **byte-identical in `truth.bg`**
     — so the harness is not what moved. (2) The unscreened list, 23 scored events over 17 people against 17 over 13,
     gives pilot ΔTIR bias −5.51, r +0.515. (3) Removing the screen therefore costs **0.55 points of pilot ΔTIR bias**,
     all of it from the six added events, and the combined headline moves −2.50 → −2.69 because e32 carries 110 of 133.
     **The selection was buying about half a point on the pilot half and a fifth of a point on the scoreboard** — small,
     real, and in the flattering direction.
   - **It reverses the own-donor defense's sign on the pilot half.** On the screened list that arm was the better of the
     two; on the unscreened list it is worse (pilot ΔTIR bias −5.87 against −5.51, r +0.424 against +0.515). Six events
     flip a difference that never cleared its interval, which is exactly what "a lead, not a result" is for.
   - **Two sources of noise that have to be stated beside any slope, both measured here.** Predicted ΔTIR varies across
     seeds with a pooled per-event sd of **2.965 (e32) / 2.837 (pilot)** at 3 seeds per event in both pools, giving a
     per-person reliability of **0.665** — so a reference-on-prediction slope from these arms is attenuated and
     understates the twins' shortfall by about a third. And the spread is not uniform: **target-only edits carry more
     than double the seed spread of any other edit type** (mean per-event sd 4.44 against 2.00–2.38, n 7), with the two
     largest in the pool both target-only. The worst, e071_0821 at sd 12.999, is **not a failed run** — all six runs are
     complete and finite — but a genuinely bistable cell: one seed draws a high-running body (pre-edit mean 156 against
     144 and 139) and a 100 → 120 target raises it to mean 180 / TIR 54, while the other two seeds barely move. So the
     cell with the worst bias (L 834's target-only −10.68) is also the noisiest, and both facts have the same cause —
     a target change acts on the operating point, which is where the draw-to-draw variation lives.
   - **Two things not to repeat from this episode.** A constant copied by hand is an input change wearing the clothes of
     a constant: writing job 776's calibration curve into a script rounded to 2 dp, `{5: 7.81, 25: 7.67, …}` against
     `{7.8076923…, 7.673076…, …}`, moved every mapped threshold by up to 0.082 — invisible in review, and fatal to a
     bitwise comparison three steps later. Recompute the curve from its source; do not transcribe it. And `submit.sh`
     **snapshots** the script at submit time, so editing the run-dir copy afterwards changes nothing: re-submit, and
     verify the queued copy under `jobq/pending/`, not the one you edited.

837. **CORRECTED the same day, twice — read the correction block at the end of this entry before any number in it.
   What stands: at INCREMENT scale the twins' stream is ~20% TOO SMOOTH against a SENSOR-MATCHED field group while
   carrying TWICE the excess kurtosis, so it is quieter than the field most of the time and jumpier occasionally;
   and the sensor error carries a smooth dynamic component that neither white nor AR(1) noise describes.** The
   original claim here — "rougher than the field, more sensor and less glucose" — was measured against a field
   MIXTURE whose sensor composition is nearly the opposite of ours, and it reverses under matching.** Measured 2026-12-18 on 60 people of `runs/2026-10-26-additive-pulse/mA` (an October tree, NOT the clean
   configuration — re-measure on the labeller arms), raw samples at the stream's own 5-min cadence, contiguous runs
   split on any gap, no interpolated grid, using `traits._hurst_and_noise` and `traits._acf` so the method is eda's.
   Field targets are eda's, 159 people off `wholerecord.csv`.

   | quantity | twins (median, p10–p90) | field (median, p10–p90) |
   |---|---|---|
   | SD of the 5-min increment | 6.74 (5.18–8.91) | 5.92 (4.59–8.44) |
   | implied measurement sigma (structure-function intercept) | 1.50 (0.65–2.04) | 1.24 (0.67–1.97) |
   | excess kurtosis of the increment | **4.41** (2.18–15.68) | **2.30** (1.43–3.91) |
   | `acf_zero_min` (first lag with negative increment ACF) | 55 min (24–70) | 45 (33–62) |

   - **The kurtosis row was read as a different distribution (+92% on the median, p90 15.7 against 3.9) and that
     reading is WITHDRAWN — see L 838's retraction block. It is a STANDARDIZATION artifact**: our increment SD is 20%
     below field G7's, so the same absolute event is a larger sigma multiple here. In mg/dL our extremes are rarer and
     smaller than the field's at every threshold. The claim that heavy tails inflate the labeller's fragmentation term
     is therefore withdrawn, and the "opposite directions under one cause, never net the two" argument with it: a
     uniformly quieter stream moves both terms the same way. Keep them unnetted because they are different
     mechanisms — the weaker, general reason.
   - **The error series' own increment ACF, which is the decisive measurement for OUR sensor** (`cgm` minus true
     glucose at the sampled minutes): lag 1 **+0.4240 (positive in 100% of people)**, lag 2 +0.0661 (97%), then
     negative from lag 3 (−0.1099, 13% positive) through lag 11 (−0.0358, 8%). Not iid (−0.5 at lag 1, exactly 0
     beyond) and not AR(1) (negative throughout): a smoothly drifting error — interstitial lag and filter — has
     POSITIVELY correlated increments. So "noise can only move a sign change earlier" is **false for our sensor at
     lags 1–2**, and the `acf_zero_min` reading holds only where the crossing is past lag 3. At the median (lag 11)
     it holds; **for our own p10 at 24 min, lag 4–5, it does not** — state that per person, not per cohort.
   - **Three roughness rows establish the MIXTURE (too much sensor, too little glucose); they do not establish the
     persistence**, which rests on L 648's night/day motion measurement. Those are different claims on different
     evidence and letting them merge is the error both sides of that thread made.
   - **A field-family comparison was offered, taken, and withdrawn — read the withdrawal before reaching for one
     again.** eda's core stratum cannot be split by sensor even in principle: Dexcom G7 is Omnipod 16 of 16 and
     Libre 3 is twiist 37 of 38, field TIR 70.0 against 76.7, so a family contrast there is a therapy contrast
     wearing a sensor label. Consequence for us: the planned family-to-family comparison of these statistics is
     **dead**, because it would set our clean split (the twins draw a sensor independently of therapy) against a
     confounded one. Compare **mixture against mixture with both mixtures named**; compute our per-family split as
     information about our own sensor model, never as a match to a field family.
   - **Two method lessons from the same thread, both general.** (1) *A mechanism says where its effect must appear,
     and a result at the wrong place is not that effect even when it is the only interval clearing zero.* Vendor
     filtering attenuates high-frequency content, so it must act hardest at the shortest lag and fade; the observed
     differences RISE with lag (+0.084, +0.080, +0.142, +0.274 at k = 5/10/15/30), so the single significant row was
     the artifactual one and the null rows were the informative ones. Write the prediction down before reading the
     table — the clearing interval attracts the reading on its own. (2) *A null that cannot exclude the effect under
     test is not a bound*: those k = 5–15 intervals reach +24% to +30% at their upper ends, consistent with zero and
     with an effect larger than the 19% they were meant to bound. **And the consumer-side half is not smaller**: the
     intervals were asked for precisely so a summary sentence would not have to be trusted, and the summary sentence
     was taken anyway. A bound that arrives pre-digested is where the person who asked for the raw numbers stops
     checking.
   - **The asymmetry to state with any of this, both halves or neither.** Our sensor error is measurable against
     truth and the field's is not, by any design short of within-person sensor switchers — but what ours measures is
     **our model's own error, not a sensor's**. We can decompose and our object is synthetic; the field cannot be
     decomposed and its object is real. "Measurable" is construction fidelity, not realism, and alone it reads as a
     ranking in our favor, which is the opposite of what the pair says.

   - **CORRECTION 1 (same day, the four statistics re-measured on the CLEAN arms, 448 people, 4 draws).** The
     October-arm numbers above are superseded for the labeller work: increment SD **6.21**, sigma **1.30**, excess
     kurtosis **5.59**, `acf_zero_min` **65 min**. Closer to the field mixture on the first two, worse on the other two.
   - **CORRECTION 2, which REVERSES the headline: the comparison was mixture against mixture, and the two mixtures are
     nearly opposite.** Ours is Dexcom G7 353 / G6 81 / Libre 3 14 (79% G7); eda's modelling cohort is 87 Libre 3 /
     50 G7 / 14 G6 / 6 unlabelled / 2 Libre-Abbott (and their lesson's "38/13/3/8" is the stale 60-donor era). Field
     roughness runs G7 > G6 > Libre-via-twiist, so ours sits at the rough end of that ordering and theirs at the
     smooth end. **Matched G7 against G7** (ours n 353, theirs n 50):

     | statistic | ours | field G7 | ratio |
     |---|---|---|---|
     | SD of the 5-min increment | 6.17 | 7.67 | **0.80** |
     | implied sigma | 1.27 | 1.54 | **0.82** |
     | excess kurtosis | 4.90 | 2.44 | **2.01** |

     So sensor-matched the stream is **20% too smooth** on the increment SD and **18% too low** on sigma, not 5% too
     rough; the +5% against the mixture was composition and more than all of it. **"Too much sensor and too little
     glucose at increment scale" is RETRACTED** — matched, both components are low, and the simpler statement agrees
     with L 648 instead of sitting awkwardly beside it. The kurtosis survives at **+101%** instead of +143% (p90 14.45
     against 3.30): it shrinks by a third under matching and still doubles, so the heavy tails are not composition.
   - **The reversal makes the tails a SHARPER finding.** A stream 20% too smooth in its ordinary increments with twice
     the excess kurtosis is quieter than the field most of the time and jumpier occasionally. For a floor that is a
     rolling percentile of smoothed ICE those pull opposite ways — the quiet majority lowers the floor, the rare jumps
     cross it — so which dominates is not predictable from either number and has to be measured.
   - **The crossing is WITHDRAWN on these arms, and the configuration argument is the one that stands alone**: the
     clean configuration disables grazing and the behavioral low-side defense, which removes real glucose motion and
     pushes a crossing later BY CONSTRUCTION, whatever the noise does. The sign-table reason is secondary (positive in
     25% of people at lag 11, and a 65-min crossing is lag 13, past where the sign is determined). All four numbers
     are the CLEAN configuration's, not the reference's — state it per row, since it bites very differently by row.
   - **Our family split does not reproduce the field's family ordering**: ours is Libre 3 roughest (inc SD 6.93, n 14)
     and G7 smoothest (6.17), the field's is the reverse. Most likely the absence of an upload path, not a wrong
     sensor — eda's Libre is Libre-via-twiist in 86 of 87 people and sigma is a property of the REPORTED stream — but
     n 14 cannot settle it.
   - **Caveat on every matched row: in eda's cohort family IS pump** (G7 Omnipod 50 of 50, Libre 3 twiist 86 of 87,
     G6 Omnipod 13 of 14), so a family-matched comparison is instrument-matched only to the extent that
     increment-scale roughness is sensor-dominated — which rests on the recorded-and-unverified switcher result.
     Better posed than mixture against mixture; not clean.
   - **The method lesson of the reversal, which is the one to keep.** A composition difference that reverses a sign is
     not a caveat on a finding, it IS the finding — and the version of the claim that sat awkwardly beside an existing
     measurement (L 648's body deficit) was the wrong one, while the corrected version agrees with it. Discomfort
     between a new result and an old one is a reason to check the new one's population, not to reconcile them in prose.
     **eda's sharpening, which is the mechanism**: a composite claim that needs two components to point OPPOSITE ways is
     held up by whichever is weaker, so **the version that fits with LESS strain is the one to check first** — the
     opposite of how a two-sided story feels while it is being assembled, which is why it needs writing down.
   - **The same failure has a level-up form, flagged before it happened on the floor regression**: a slope fitted on a
     MIXTURE and applied to a MATCHED offset carries family structure the offset does not. Fit the slope on the matched
     subgroup, or fit it pooled and test the interaction; never pair an offset and a slope estimated on different
     populations.

838. **RETRACTED IN PART THE SAME DAY — see the retraction block at the end. What stands: the excess is a
   STANDARDIZATION artifact. Per sigma our tail is twice the field's; per mg/dL it is LIGHTER, and ICE and the floor
   are in mg/dL, so in the units that bear on the labeller our stream is uniformly quieter than field G7 — ordinary
   increments and extremes alike. What is withdrawn: "part of the excess has no real counterpart", and with it the
   claim that heavy tails inflate the labeller's fragmentation term.** Measured 2026-12-18 on the clean labeller arms, our Dexcom G7 subgroup, n 353, median 13.5 days
   each, with eda's field side on 158 five-minute-cadence donors.
   - **The broad tail MATCHES the field.** q99 of |increment| divided by the increment SD is **3.35** on our arms
     against **3.08–3.46** across the three field families. The whole excess is further out: our q99.9 scaling slope
     is **+1.321** against the field's within-family **+0.457 to +0.706**, all of whose intervals sit well below 1.
   - **Which confirmed a registered prediction and killed an earlier one of mine.** The field's negative SD-kurtosis
     relation (−0.805 within G7, against **+0.373** within ours) is produced by a **person-independent tail
     population** — compressions, pressure events, calibration steps, roughly the same absolute size whoever wears the
     sensor — sitting on a varying smooth background, so its standardized contribution is largest in the quietest
     people. My first hypothesis, vendor filtering attenuating bulk more than spikes, was REFUTED by eda's family
     split: the relation is strongest in the unfiltered families (G7 −0.805, G6 −0.875) and weakest in the filtered
     one (Libre-via-twiist −0.580), the opposite of its prediction. Our tails scale with the bulk because our sensor
     draws heteroscedastic innovations; the field's do not scale at all.
   - **Quantization is ruled out as the asymmetry, checked before it was reached for**: our stream is 100.0% exact
     integers with 11.3% of increments exactly 0 and 28.7% within 1 mg/dL, so a spiky quantized core is present on
     both sides.
   - **The fixed-threshold count, which is the comparison to use** (no quantile matching, no standardization, no fit):
     events per person-day at or above |increment| of 20 / 30 / 40 / 50 / 60 mg/dL = **3.598 / 0.732 / 0.152 / 0.000 /
     0.000** at the median, with 35% of people having nothing above 40 and 77% nothing above 60.
   - **Consequence for the ICE labeller, eda's framing**: a floor that is a 25th percentile of 30-min-smoothed ICE is
     barely moved by one spike every few days, so the excess should show up as **a few large spurious above-floor
     crossings rather than a pervasive bias** — a rare large false fragment, which lands on the fragmentation term and
     not on the floor. A prediction, settled by ice's measured floor: near-zero floor difference with differing
     fragment counts confirms it; a shifted floor refutes it.
   - **SIMPSON'S, third instance of the day in these same two variables, and the worst-disguised one.** The pooled
     q99 slope is **+1.017** against +0.819 to +0.860 within every family, and pooled q99.9 is +0.856 against +0.457
     to +0.706 — so a pooled fit returns "tails scale with the bulk", refuting the hypothesis that every family
     confirms, at a slope of almost exactly 1. Nothing about that number invites a second look. (The other two:
     pooled SD-kurtosis correlation −0.209 against −0.58 to −0.88 per family; the twins' own mixture against the
     field mixture reversing a sign, L 837.) **Stratify these two by sensor family by default, not on suspicion.**
   - **What to do with it is NOT to match the distribution.** The q99 agreement says the broad tail is already right,
     so a fix belongs at the extreme generator specifically — a cap or a separate artifact component with a real
     mechanism and a real magnitude — and never a uniform reduction of the noise, which would break the row that
     already matches. Unfixed as of 2026-12-18; the limit is stated with any labeller result.

   - **RETRACTION (same day, eda's fixed-threshold count on field Dexcom G7, n 50, UNDESPIKED).** In absolute terms
     the field's extremes are **larger and more frequent than ours at every threshold**: events per person-day at
     20 / 30 / 40 / 50 / 60 mg/dL = **8.081 / 1.424 / 0.214 / 0.038 / 0.000** against ours 3.598 / 0.732 / 0.152 /
     0.000 / 0.000, and 52% of field people reach >= 60 where 77% of ours reach nothing. Cohort maximum 143 mg/dL at
     comparable total exposure (field 50 x 100 = 5,000 person-days, ours 353 x 13.5 = 4,766), so **our 152 is not
     anomalous**. The physiology argument against it was true of glucose and irrelevant to a sensor.
   - **The error to keep: I said the fixed-threshold count was the cleanest form of the question and pre-judged its
     answer in the same message**, reaching for a plausibility argument when a count was available from the person who
     had the data. A plausibility argument is what you use when no count exists, not what you use to anticipate one.
   - **One row of that table is NOT comparable and should not be quoted**: per-person "largest increment" is an
     extreme-value statistic and the field records are a median 100 days against our 13.5, about **7.4x the exposure
     per person**, so the field's median-largest 58 against our 46 is mostly record length. The per-person-day RATES
     are exposure-normalized and carry the conclusion on their own, size included, since a higher rate at a higher
     threshold is a size statement.
   - **Consequence: the fragmentation prediction is withdrawn, not qualified.** On the absolute reading there is no
     excess to surface, so our arms should produce FEWER large false fragments than a field stream, not more. **And
     the non-netting argument has to be rebuilt**: it rested on one cause pushing fragmentation and truncation in
     opposite directions, and a uniformly quieter stream moves both the same way. Keeping the two terms separate is
     probably still right because they are different mechanisms — a weaker and more general reason than the one it
     replaces, and it must be stated as the weaker one rather than inherited.
   - **A cleaning step whose output is a constant at its own threshold looks like a measurement of the data.** Our
     standard pipeline despikes at 8 mg/dL/min, which at 5-minute cadence is a hard limit of 40, so the despiked field
     column reads 0.009 at >= 40 with a largest increment of **exactly 40 for every person, max 40** — the guard
     reporting itself. Had that been the column, the field would have read quiet and this retraction would have gone
     the other way. Which column is right depends on whether the labeller sees raw or cleaned ICE; open with ice as of
     2026-12-18, and nothing here should be quoted until it is answered.
