# LoopEval in the literature: how AID algorithms are built, evaluated and optimized, and where we go next

*Literature swept 2026-10-08 (simulators, algorithm design and tuning, unannounced meals, evaluation metrics and counterfactual methods, DIY-AID practice), with the cycle and Boost sweeps of late October. Project status as of 2026-12-05: the frontier ledger through C43/E62, plus goal5, guard + runway and the generator results recorded in handoffs and run directories. It is pointed at the current goal (`docs/GOALS.md`): a representative population above 70% TIR with no meal entries. Every reference in §7 was checked against its source on 2026-12-05; a † marks an item whose source could only be partly checked.*

---

## 0. TL;DR

1. **Our simulator is a known method with known limits, and our own tests have now measured them.** Holding ICE fixed is, in substance, the UVA **"net effect" replay** (Patek, Kovatchev, Breton).
   - Published: Vettoretti et al. 2016 found it reliable for **small (~±10%) basal changes**, biased for large ones, and biased in characteristic ways around **hypotreatments and correction boluses**. The best clinical validation of a mature replay method (Villa-Tamayo et al. 2024) found **TIR, TAR, LBGI and HBGI equivalent to observed, but time-below-range not equivalent.**
   - Measured here: on real settings edits, replay predicts the change in TIR (coefficient 0.66–0.98) but not the change in lows. Against a known answer it overstates the change in t<70 4.5–7.6×. Its level fidelity is good: replay sits within 0.2 TIR of the field. t<70 is now the low-side axis and t<54 a guard only.
2. **Our evaluation method is stricter than the field's, and probably novel.** Most comparisons test a candidate against one fixed, often weak, baseline. Sweeping both arms on a matched aggressiveness dial and requiring frontier dominance is rare; CVGA and the GRI grid do not do this. One qualification, measured: a single pooled dial overstates mechanisms that act as per-person settings corrections (slow RC +1.47 pooled, +0.39 against each control tertile's own dial), so lift is now reported against tailored dials too.
3. **Our negative results match the literature.**
   - "Dosing logic is exhausted" still holds at the guarded operating point: no single mechanism adds more than about +0.5 TIR on real data. The exception is **guard + runway** (gr2: +1.5 TIR over the stock dial in replay, no rise in lows), now in Loop next-dev and the baseline every candidate must beat.
   - C12 circadian failure: Hinshaw 2013 found no population diurnal pattern; individual patterns are noisy.
   - C19 learned forecaster fails in closed loop: Lee et al. 2024, an LSTM that beat Loop on RMSE but lost in closed loop.
   - UAM is mixed: detect-and-dose add-ons improve post-meal glucose and are not significant over 24 h in trials. Our bounded priming bolus beat the dial in replay and not on the generator.
4. **The biggest levers are settings and operating point, in the literature and now in our data.**
   - Published: on 780G days without user boluses, people using the recommended 100 mg/dL target and 2 h active insulin time ran 76.3% TIR against 69.3% for the rest (Niu 2026, industry-authored, observational; an association between people, not a within-person effect); DreaMed Advisor Pro, an RCT non-inferior to physician titration; the UVA digital-twin co-adaptation RCT, +5 pp TIR.
   - Measured here: a per-person needs rule decided on the previous month gives **+1.5 to +2.5 TIR over stock Loop on real data (+1 to +1.5 over gr2)**, without meal entries. The generator put the same rule at +4.5; the gap is the main lesson about which evidence to trust.
5. **The goal now set is ambitious against the clinical record.** No meal entries and median TIR above 70% on a representative population. Published commercial real-world median TIR is 64.2% for Omnipod 5 overall and 68.8% at its most common 110 mg/dL target, where people bolusing fewer than 4 times a day ran 59.9% against 72.4% for the rest (Forlenza 2024) and a mean of 70.5% in the first 3 months of Control-IQ (Kovatchev 2022), both *with* announcement. Published costs of not announcing are about −10 pp on 780G and RocketAP and −2 pp on oref-style open-source FCL (CLOSE IT). The meal-detection brief (`docs/research/MEAL_DETECTION_BRIEF.md`) ranks the methods and maps them to testable candidates.
6. **Where the paths stand** (§5 has the detail):
   - (A) natural-experiment validation: **done**, and it is what set the evidence hierarchy;
   - (B) known-answer test: **done**; replay reversed the true order of candidates on lows; the ReplayBG cross-check is still open;
   - (C) hypotreatment model: **built; calibrates, does not discriminate**;
   - (D) hold-out: a shared 30% natural-experiment holdout exists; no locked candidate set yet;
   - (E) operating point: **became the main line**;
   - (F) Loop vs oref: **oref behind Loop at equal lows**, but the no-entry regime that CLOSE IT tested is still unrun;
   - (G) new mechanisms: priming tested (generator null); late announcement and calibrated bands untested;
   - (H) write-up: open;
   - (I) menstrual cycle: replayed; removing the override costs −7.6 TIR on override days;
   - (J) Boost: moved-insulin and faster-insulin findings do not carry over to Loop donors.

---

## 1. Where LoopEval sits: the simulator

### 1.1 Families of simulator

| Approach | Counterfactual assumption | Validation | Relationship to LoopEval |
|---|---|---|---|
| UVA/Padova S2008 → S2013 → S2017 (Kovatchev 2009; Dalla Man 2014; Visentin 2018) | Full mechanistic re-simulation of a virtual population | FDA preclinical acceptance (2008); trace matching; S2008 under-predicted hypo, which led to S2013's low-BG nonlinearity and glucagon | Population model, not individual. simglucose is open-source S2008 only. TidepoolSim is the same kind of thing for Loop's FDA risk analysis |
| **Net effect replay** (Patek; Kovatchev 2015 DT&T) | Individual residual held fixed while insulin changes | **Vettoretti 2016**: valid for ±10% basal; ±50% basal over-estimates time hypo and hyper; under-estimates the bolus cut needed to prevent hypo; under-estimates time hyper when corrections are added; over-estimates time hypo when hypotreatments are added | **This is LoopEval's ICE method** |
| Personalized replay (Hughes 2021 JDST; Diaz 2023) | Personalize ISF and meal parameters first, *then* replay the residual | Hughes: in-silico MARD 9.1 (basal changes) and 6.1 (bolus changes) units better than the earlier net-effect replay. Diaz uses it to optimize Control-IQ profiles in silico | Our `m(t)` fidelity model and `--patient-isf` are partial versions |
| **UVA replay, clinical validation** (Villa-Tamayo, Colmegna, Breton, DT&T 2024) | Same as above | Replayed each subject of an HCL-vs-FCL crossover RCT into the arm *not* observed (64 pairs). TIR, TAR, LBGI, HBGI equivalent; **TBR not equivalent** | The validation design we should copy (§5A) |
| UVA digital twin RCT (Kovatchev, npj Digit Med 2025) | Daily-identified minimal model + inferred unannounced meals, used to re-tune settings every 2 weeks | 72 adults, 6 months: TIR 72 → 77%, A1c 6.8 → 6.6 | Proof that "replay-optimized operating point" moves real outcomes. Authors note it is Control-IQ-specific, and that porting it needs an accurate representation of the controller, which we have for Loop |
| ReplayBG (Cappon et al., IEEE TBME 2023; open source) | MCMC-identified individual model, **no residual**; posterior gives a credible interval on the counterfactual | 100 virtual subjects × 5 scenarios; beat "a state-of-art method" in almost all of them (the abstract does not name it) | Natural independent second engine for cross-checking rankings (§5B) |
| oref0-simulator, APS-what-if, trio-algorithm-validator | Toy forward model, or dose-only replay with no glucose | None / equivalence only | Community state of the art: none of these give *outcome* counterfactuals |

### 1.2 What LoopEval already does better than the published replay work

- **Controller fidelity.** Published replay papers assume the controller is implemented correctly. We have a two-step validation bar: decision-time-replay (DTR) forecasts match the field's recorded forecast in the worst case, then doses match to ≤0.05 U. That is backed by an instrumented-Loop rig showing bit-exact forecast components, and a mandatory identity check. The 2025 digital-twin paper says porting it to another system needs an accurate representation of that controller; we have cleared it for Loop. DEKA's 510(k) equivalence testing (~10⁶ random 24-h simulations) is the closest regulatory analogue.
- **Data-pipeline forensics.** The ledger and memory record dozens of ETL defects, each of which moved results:
  - HealthKit duplicates
  - phantom basal
  - override over-extension
  - future-override leaks
  - stale exports
  - 1-min CGM σ grids

  None of the replay papers report this kind of auditing. Real-world data (RWD) replay is only as good as this layer, and it is our quiet comparative advantage.
- **Patient-vs-controller sensitivity decoupling.** Showing that patient ISF is a nuisance parameter for *verdicts* (M8: lift moves less than 1% across ±10%) is exactly the kind of robustness analysis the net-effect literature lacks.

### 1.3 Where the literature says we are exposed

1. **The lows axis.** Villa-Tamayo found TBR not equivalent even with a personalized replay. Our own tests agree and extend it to t<70 [meas]:
   - On real settings edits and strategy switches (ledger M11; about 500 edits in the ice change test), replay predicts ΔTIR but not Δt<70 or Δt<54 (r ≈ 0–0.3, worse than predicting no change).
   - Against the generator as a known answer (E7), replay's Δt<70 slope is 0.12: it overstates the change 4.5–7.6×. In research's oracle worlds (E56) static replay put three candidates in the reverse of their true order.
   - Adding glucose effectiveness fixes most of this on the generator but not on field edits, where Δt<70 stays about 5× overstated. The cause on real records is still unidentified.
   - Consequence, adopted 2026-10-26: t<70 is the low-side axis, t<54 a guard only, and field-calibrated replay (scaled by factors fitted on 335 real edits) is the primary evidence for the current goal.
2. **Hypotreatment / rescue carbs.** Vettoretti's two hypotreatment findings map directly onto our documented rescue-carb confound: rescues baked into ICE, and no extra rescues for candidate-created lows. Our counter-regulation floor (onset 54, gain 0.4, max 8) is a proxy. The simulator guide already says its shape is unphysical (≈5.6 mg/dL/min at 40 vs an observed maximum of 2.6–3.3). The literature's answer is an explicit behavior model: ReplayBG hypotreatment handlers, and the Vettoretti 2018 "patient decision simulator." We built one (§5 C); it calibrates the size of low changes but does not improve their ranking.
3. **Distance from the observed trajectory.** Net-effect error grows with the size of the change. We don't currently report how far each sweep point's insulin is from the field's. The insulin-needs reference itself spans ×0.7–1.3 (±30%), outside the ±10% "safe" zone. Lift is computed between two counterfactuals that are both off-support, which partly cancels the bias but doesn't remove it.
4. **Uncorrected field highs → fictional lows** (our own diagnosis: on bddp10, 54% of counter lows follow a field 3-h mean BG above 200). This is the residual-absorbs-model-error failure in another form: occlusions and absorption failures look like extra carbs.

---

## 2. Where LoopEval sits: evaluation methodology

| Practice | Field norm | LoopEval | Comment |
|---|---|---|---|
| Outcome axes | TIR primary, TBR/t<54 as safety (Battelino 2019/2023); composites GRI, LBGI/BGRI, CVGA | TIR × t<70, t<54 as a guard | Standard. LBGI and HBGI (Kovatchev) are now reported beside every screen, as two axes never summed, with median BG. GRI is the alternative reviewers may ask for |
| Baseline | Fixed: usual care, SAP, basal-bolus or PID; in-silico RL papers often compare against a weak baseline | Insulin-needs dial sweep on both arms; dominance in the operating band | **Stricter than the norm.** The "halve meal boluses" example (+0.185 → +0.036 lift once the dial is matched) is a good illustration of how the field over-reports |
| Trade-off handling | Scalar composite, or "non-inferior on TBR" | Pareto dominance with re-tuning allowed | Closest analogues: CVGA (Magni 2008, built to compare tunings), GRI grid. Frontier dominance as a decision rule appears unpublished |
| Uncertainty | Mixed models / ANCOVA on per-subject summaries | Paired weekly block bootstrap, two-level cohort CI | Sound; uncommon in AID papers |
| Data length | ≥14 days for TIR (Riddlesworth 2018: R² 0.84–0.86 at 14 d, but 0.76 for time below 70); 29 days for 90% of people to have TIR within 5 points of their 90-day value (Zoet 2025) | 28-day decide and score windows; 6-month v33 export | Fine for TIR. Per-person t<54 is a rare-event metric (0.1–0.5%), which is why it is a guard, not an axis |
| Learned components | Chronological per-patient split; patient-level leakage is a common critique | Hold-out + leakage audit + drift (GOALS) | Matches best practice |
| Multiplicity | Trials: pre-registration and hierarchical testing. Algorithm search: largely ignored | Dozens of candidates scored on the 189-donor pilot; a shared 30% natural-experiment holdout since 2026-11-18; pre-registration in E40, the R2 rules and myloop E1–E8 | Still the main methodological gap: no locked confirmation set or multiplicity budget (§5D) |
| Heterogeneity | Subgroups; "bigger gains from worse baselines" | Per-person newly-over-budget share, worst person, results by control tertile and engagement stratum | Good; the representative cohort is scored per stratum |
| Off-policy evaluation (IS, DR, FQE, g-computation) | Used in offline-RL diabetes work (Zhu 2023), validated only in-simulator; other offline-RL papers evaluate by simulator rollout (Emerson 2023) | Not used | OPE needs overlap, which aggressiveness sweeps break. Our model-based approach is the right primary tool. OPE-style **overlap diagnostics** are still worth borrowing (§5B) |

**Our dial is close to what commercial systems already expose.** The insulin-needs dial approximates what Omnipod 5, the 780G and Control-IQ offer users (target, sleep/exercise modes, TDD adaptation). "Beat the dial" is therefore "beat what a well-tuned commercial-style system can do."

---

## 3. Where LoopEval sits: algorithm design and optimization

### 3.1 What the field converged on

Every cleared system ended up with roughly the same set of features:
- **A short-horizon prediction or PID core.** Examples: Control-IQ predicts about 30 min ahead; Loop about 6 h.
- **One user-facing aggressiveness dial**, usually the target.
- **Slow adaptation from total daily dose (TDD) or delivered insulin**: CamAPS, Omnipod 5, 780G, iLet.
- **Asymmetric hypo protection.** Examples: IOB constraints (Ellingsen 2009), insulin feedback (Steil), safety supervisors, zone-MPC's asymmetric costs (Gondhalekar 2016), and Control-IQ's 60% corrections.
- **Learning that transfers to humans is slow and low-dimensional.** Run-to-run basal/CR (Dassau 2017, single-arm), AI settings advisors (Nimri 2020, an RCT in youths on pumps), RL that personalizes a few dose ratios (Jafar 2024, single-arm, 15 adults on injections). Deep-RL state→insulin policies remain in-silico only.

### 3.2 Mapping our ledger onto that literature

| Our mechanism family | Nearest literature | Read-across |
|---|---|---|
| aIRC (C01), C20 post-low rise-cut, Negative Insulin Damper (C37) | Asymmetric zone-MPC costs; insulin feedback; IOB constraints | We are rediscovering the asymmetric-cost principle. Our contribution is showing **which state-gated forms** beat the dial (C20 is now part of guard + runway) and which are just the dial |
| σ-band C22/C29/C35 (volatility-widened lower forecast) | Chance-constrained / stochastic MPC (Lackinger 2017; Sonzogni 2023, in-silico only); conformal prediction for glucose used for alerts and forecasting (Lops 2026, type 2 diabetes; Maqsood 2026); one preprint uses a conformal layer to scale insulin actions, in silico (TSODE, arXiv 2025) | **No peer-reviewed or clinical dose-capping use of calibrated uncertainty bands in AID.** The C29 band is the guard in guard + runway, now in Loop next-dev. Formalizing it with adaptive conformal methods would be novel |
| Calm-high licence C23/C31 | Control-IQ's automatic corrections; 780G auto-correction; oref SMB | The σ gate as the information carrier ("without σ it's the dial") is new |
| UAM / early-rise / ICE-boost (C05–C07), primer (myloop E6) | Meal detection: 25–40 min delay, ~88% sensitivity, median precision 93%, false positives reported at about 0.05–1 a day (Ibrahim 2026); GRID fixed bolus; UVA Bolus Priming System; oref1 UAM | Trials: about +5 to +11 pp post-meal, none significant, no 24-h gain (DCLP6, Bolus Priming System, OHSU detector). Our results match: the bounded primer beat the dial in replay, not on the generator |
| Circadian needs C12, daily-habit C39 | Hinshaw 2013: no population diurnal ISF pattern; individual patterns noisy. Meal anticipation (Corbett 2022 in silico: +3 pp alone, roughly additive with priming; DCLP6 clinical: not significant, no added lows) | Our C12 failure is expected from physiology. C39 (habit) neutral matches DCLP6 |
| Learned forecaster C19, oracle O1 | **Lee et al. 2024 IEEE TBME**: LSTM beat Loop's forecaster on RMSE but lost in closed loop (77% vs 86% TIR in silico, both inside the authors' controller) because carbs and insulin are confounded in observational data. GlucoBench: deep models not uniformly better out of distribution | Strong independent confirmation of our "R² ≳ 0.7 or it hurts" bar and of judging forecasters only by closed-loop counterfactual. It also suggests why C19 per-patient GBM underperformed (§5G) |
| Slow RC C38, glucose-level ISF C14 | oref autosens/autotune/dynamic ISF: community-only, no controlled data; Trio docs: "no empirical data analysis to support Sigmoid" | Measured: slow RC is mostly an automatic settings correction (+0.39 tailored, about +0.2 on gr2); shipped off by default |
| Loop and Learn ports C36/C37; GBAF C03; IRC C02 | Shipped "Algorithm Experiments" and customizations backed by n-of-1 data and "people like it" | We have **feature-level evidence nobody else has**: GBAF is a slider; IRC is a hotter dial; Basal Lock adds lows; the Negative Insulin Damper gives the largest single lows reduction |
| oref as engine (C17) | Loop vs oref head-to-head on the same subjects: one pig study (Lal 2021, AAPS 58% vs Loop 35% TIR, unannounced meals); FINESSE planned (Loop vs Loop + GBPA + IRC vs iAPS + autoISF), no results | Measured in the natural regime: oref behind at equal lows (§5F). The no-entry comparison is open |

---

## 4. The no-meal-entry goal against the clinical evidence

| Quantity | Literature | LoopEval |
|---|---|---|
| 24-h TIR cost of not announcing, same system | 780G −10.2 pp (Shalit 2023); UVA RocketAP −9 pp (DCLP6); **open-source AID −2.2 pp [−6.2, +1.7], not significantly different (CLOSE IT 2026; no non-inferiority margin stated; settings not reported)**; AAPS adolescents ~−2 pp (Pancreas4ALL) | Natural vs suppressed regimes; "announcement is the largest factor" |
| Post-meal (4–6 h) cost | 15–33 pp; a late 50% bolus at +60 min recovers about a third (Grassi 2026) | Meal-window score: +1.4 to +2.1 TIR on 6 bed-windows from the C30 stack |
| Ceiling from information | Faster insulin 2–3× in silico: unannounced post-meal TIR 80 → 89–94% (Colmegna 2021); meal detection limited by a 25–40 min delay | O1 60-min perfect ICE: **+10 TIR / −0.31 t<54**; O2 carbs 30 min early: +6–8 TIR |
| Gains from settings, not logic | 780G non-bolus days: 76.3% vs 69.3% TIR with 100 mg/dL target + 2 h active insulin time (Niu 2026, industry, observational); digital-twin re-tuning +5 pp | Per-person needs rule: +1.5 to +2.5 TIR over stock Loop on real data, no entries (§5 E) |
| Safety of aggressive FCL | Several trials found *less* hypoglycemia without announcement (user boluses cause lows); MMPPC's authors judged their FCL at higher hypo risk than announced-meal algorithms (no announced arm in the study). Separately, a pediatric registry found more lows on AAPS than on commercial HCL, all with meal boluses (Santova 2023) | Our D1 rule: under suppression the stack costs +0.115 t<54 and the band alone −0.031 |

**What this means for us.**
- Our oracle headroom of about +10 TIR sits right at the clinical gap. The ceiling is consistent with the field.
- The CLOSE IT result (−2.2 pp for open-source FCL vs HCL, not significant) and the pig study suggested **oref's SMB/UAM stack handles unannounced meals better than Loop's**. Our matched tests run the other way at equal lows, but in the natural regime only [meas]: oref −4.1 TIR in replay on 40 Loop donors, −3 to −5 on the additive simulator. The no-entry regime CLOSE IT tested has not been run (§5 F).
- Against the current goal: the commercial real-world figures (Omnipod 5 median 64.2% overall, Control-IQ 70.5% mean) include announced meals. A representative population above 70% with *no* entries would beat what the commercial systems achieve with them.

---

## 5. New paths for exploration (prioritized)

### A. Validate the counterfactual on natural experiments we already have *(highest value)*

**Status (2026-12-05): done** [meas]. Ledger M11 (102 edits and 41 strategy switches), the ice change test (about 500 edits) and the three-tool comparison (2026-10-21) all find the same thing: replay ranks ΔTIR and overstates its size about 1.7×; it does not predict low changes. Regression coefficients were used rather than Villa-Tamayo's per-metric equivalence. A field calibration fitted on 335 real edits (replay/field factors 3.3 for t<70, 2.2 for t>180, replicated on held-out edits) now scales replay results. Only 5 RC-mode switches exist, too few to test. Insulin-needs override episodes as a direct dial test remain undone.

Villa-Tamayo's design needs a person observed under two policies. BDDP has these, recorded:
- **Insulin-needs overrides.** `pumpSettingsOverride` events carry `isf/basal/cr` scale factors, so the field contains **episodes of our own reference dial being turned**. Replay a no-override segment at the override's scale and compare with the observed override segment, matched on time of day and announcement behavior. This tests the reference curve itself, which is the foundation of every lift number.
- **Settings eras** (`runs/2026-08-08-settings-eras`; bddp05/10/02 edit settings often): replay era 1 under era 2's settings and compare with observed era 2.
- **Dosing-strategy switches** (autobolus ↔ temp basal; bddp08 has 129 temp-basal eras): a within-person crossover of two controllers.
- **Loop version upgrades / IRC toggles** where they can be inferred.

Report equivalence per metric, as Villa-Tamayo did. Expect TIR to pass. **What matters is whether t<54 passes, and in which direction it is biased.** If the bias is directional, it can be calibrated out, or at least the lows axis can be given a stated error bar. The same data also answer whether the counter-reg floor parameters are right.

### B. Measure and bound counterfactual distance; run a "sim-of-the-sim"

**Status: sim-of-the-sim done; cross-engine check not done** [meas]. Research's oracle worlds (E56) and the known-answer test against the generator (E7) are the Vettoretti replication: replay's ΔTIR slope 0.62, Δt<70 0.12, and static replay reversed the true order of C01/C20/C30. Missing glucose effectiveness explains most of the gap on the generator. The ReplayBG cross-engine check and per-candidate distance reporting are still open.

1. **Report the distance of every sweep and candidate point from the field**: Δ total insulin, Δ IOB distribution, fraction of cycles whose dose differs by more than X. Flag verdicts that depend on far-off-support points.
2. **Replicate Vettoretti 2016 for our method.** Generate synthetic "field" histories with a parametric plant where the true counterfactual is known: TidepoolSim is local, or simglucose / ReplayBG. Include hypotreatments, unannounced meals and sensitivity drift. Run LoopEval's ICE replay of a candidate and compare with the plant's truth. This gives:
   - LoopEval's own domain of validity: error as a function of the Δinsulin size;
   - whether **lift ranking** survives even where absolute values don't. Colmegna 2014 found that conclusions about robust controllers depend on which simulator tests them.
3. **Cross-engine check.** Run the top candidates (C30 stack, C37 damper, aIRC) through ReplayBG (no residual, posterior credible intervals) on the same donors. A ranking that agrees across two engines with different failure modes is much stronger evidence than either alone.

### C. Replace the counter-reg floor with a hypotreatment behavior model

**Status: built and tested; does not fix the lows axis** [meas]. Glucose effectiveness plus an expected low-response hazard cut over-prediction in simulation, but on 58 real edits it calibrates without discriminating (t<70 slope 0.08 → 0.30, r unchanged), and low changes stay at least 6× over-predicted under any defense model. Low response is now modeled as a per-person trait inside the generator and the additive simulator.

Already on our roadmap. The literature gives a template (ReplayBG hypotreatment handlers; Vettoretti 2018 patient decision simulator):
- detect rescue carbs in the field (carb entries or ICE spikes inside low windows; our lows study has 4,639 clean lows across 57 donors to fit from);
- remove them from ICE;
- trigger modeled rescues in the counterfactual from the counterfactual BG, using each donor's empirical rescue size and latency distribution.

Score with and without (the "dual scoring" already proposed). Calibrate against (A).

### D. Evaluation hygiene against forking paths

**Status: partly done.** t<54 demoted to a guard and t<70 made the lows axis (2026-10-26); a shared 30% natural-experiment holdout (2026-11-18), which caught the needs rule failing its guard on held-out donors before a v33 re-score passed; per-person "newly over budget" and worst-donor reporting. Pete's call (2026-11-18): no freezing or pre-registration yet. The 159-donor representative cohort is now the scoring population for the goal.

- **Lock a confirmation set.** The EDA pool has 159 screened donors, yet frontier verdicts rest on about 10. Freeze, say, 15–20 donors that no one looks at until a candidate and the scorer are frozen. Confirm the C30 headline there.
- **A multiplicity budget.** Keep a running count of candidates × variants scored on the development donors, and report the headline with that count (or a simple Bonferroni/Holm across mechanism families). Pre-register band, guards and verdict rule before confirmation. E40 shows the team already does this well; make it the default.
- **Settle M10's verdict rule before** the next batch, not after.
- **Add GRI** and "% donors improved / worst donor" to every headline.
- **Flag beds where t<54 events are too sparse** for a band verdict (Riddlesworth: time-below-range needs more than 14 days; our per-donor t<54 is 0.1–0.5%). Use t<70 or LBGI as the lows axis there.

### E. Make the operating-point recommender a first-class output

**Status: the main line of the project** [meas]. The R2 outcome-keyed needs rule (C43, per-person ×0.95–1.10 from the prior 28 days) gives +1.98 TIR in replay on 189 donors and +1.29 on the generator. Goal5 (2026-12-02 to 05) forward-tested it as this section asks: decided on one month, scored on the next, history saturating at about 2 months. Result: about +4.5 on the generator under the guard, **+1.5 to +2.5 over stock Loop on field-calibrated replay, +1 to +1.5 over gr2**. The behavior-adaptive selector and the max-basal recommendation were not built.

The literature's largest demonstrated algorithmic-adjacent gains come from re-tuning settings (Kovatchev 2025 +5 pp; Nimri 2020; Niu 2026, a +7 pp association between users' settings choices), not new logic. LoopEval already computes, per donor, the whole insulin-needs curve and where the field point sits on it. Concretely:
- **How far is each donor from their own best in-band point**, and what is that worth (Δ TIR at matched t<54)? Run this over the 159-donor EDA pool, not just the frontier beds.
- **Forward-test it the way GOALS demands for learned candidates**: fit the recommended dial on month 1, score on months 2–3; measure drift and data needed. Results are weak or strong depending on (A).
- **Recommend more than the single needs dial**: correction-range target, max-basal cap (the EDA found max-basal headroom governs mild lows independently of ISF, and raising the cap gives +2.9 TIR / +0.6 t<70), and dosing strategy and partial-application factor.
- **Behavior-conditioned defaults**: the D1 rule (announcers vs non-announcers get different configurations) is already a behavior-adaptive policy. Generalize it to *estimate the announcement rate online and select the configuration*, analogous to Medtronic's non-bolusers result. No trial has done this adaptively.

This is also the most directly regulator-relevant output. Tidepool Loop's 510(k) was justified by retrospectively subsetting real-world data to an intended-use settings range.

### F. Loop vs oref on the same real patients

**Status: done in the natural regime; the no-entry regime is open** [meas]. At equal t<54 oref (Trio 1.0.2 defaults) runs −4.1 TIR [−6.8, −1.9] in replay on 40 Loop donors and −3 to −5 on the additive simulator (re-run free of a rounding bias, 2026-12-04). The replay figure predates that fix and has not been re-run. In the field, 28 Loop→Trio switchers gained +1.45 TIR [+0.22, +2.63]. No Trio feature helps Loop. **The announcement-suppressed comparison, the one CLOSE IT bears on, is the open item and matters for the current goal.**

The OpenAPSSwift engine exists and is Trio-matched (C17), but there is no frontier result. Run oref (SMB + UAM, with and without dynamic ISF) against Loop:
- on the hands-off beds and in the announcement-suppressed regime;
- each arm on its own aggressiveness dial (oref needs an equivalent profile-percentage sweep), with dominance compared between the two frontiers.

This directly tests the CLOSE IT / pig-study signal (oref-style FCL is close to HCL) with matched patients, which no one has published. It also gives the community its first counterfactual evidence on dynamic ISF, sigmoid ISF and autoISF, features that are widely used with no data behind them. Note C17's own safety signal first: summed IOB at the 54 mg/dL crossing was 8.6 for Loop vs 41.7 for oref.

### G. Mechanisms the literature suggests that we haven't tried in this form

**Status:** G1 tested as myloop E6 (one bounded bolus at a detected rise): +1.54 TIR in replay, no better than the dial on the generator; on gr2 in real-data replay +0.15 to +0.30, CI spanning zero. The habit prior (E3, C39) acts as the dial. G5-type pull-backs all lost. G2 and G3 are untested. The best guarded real-data mechanism so far is a high-glucose-only ISF ×0.7 above 180 mg/dL, at about +0.4.

1. **Capped, probability-scaled meal priming plus a habit prior.**
   - UVA Bolus Priming System: a dose scaled by the probability of a meal, capped at 6% of TDD per meal and silenced overnight; post-meal incremental AUC 2530 vs 3228 (p=0.047, 43 meals, n=11); median time below 70 was 0% in both arms, with no severe adverse events.
   - Corbett 2022: priming and history-based anticipation are roughly **additive**.
   - Our C05–C07 boosted gain or extrapolated the rise. C39 shifted the forecast. None was a *bounded, one-shot priming bolus* gated by a detector *and* by the donor's habit prior. Test it in the suppressed regime, and include IOB-at-54-crossing in the safety check.
2. **Late announcement as its own regime and candidate.**
   - As an evaluation regime: shift real carb entries +30/+60 min and scale them to 50%. This is what many people actually do (Laugesen 2024: about 2.2 missed or late boluses/day, each costing ~10 pp TIR). It sits between "natural" and "suppressed."
   - As a candidate: when carbs are entered after a detected rise has begun, backdate the carb absorption start to the detected onset, and credit the automatic insulin already delivered against the meal. This needs no new information, only better use of a late entry.
3. **Calibrated lower bands (adaptive conformal) instead of a hand-tuned σ multiplier.** CGM residuals aren't exchangeable, so use ACI/EnbPI-style online quantile tracking of realized forecast error per horizon, and dose to a calibrated p10 (or a chance constraint). This turns C22–C35 from tuned constants into a principled, self-calibrating mechanism. Peer-reviewed work uses conformal bands for alerts and forecasts only; the one dosing use is an in-silico preprint (TSODE). It is publishable either way.
4. **Pooled, structure-preserving learned forecasters.** C19 was per-patient GBM, hold-out R² 0.16. Lee 2024 shows observational confounding breaks pure-ML forecasters in closed loop. Instead:
   - keep Loop's insulin and carb physics and learn only the **ICE residual**;
   - pool training across the 159-donor pool or MetaboNet (3,135 subjects; the Loop Observational Study is public, OpenAPS Commons needs a data use agreement), with per-donor fine-tuning;
   - judge only by closed-loop counterfactual against the R² ≳ 0.7 bar.

   O1 shows the prize is large (+10 TIR), so even partial skill at the right horizon may matter.
5. **Situation-class pull-back, guided by the event study.** "Predictable is not exploitable" (C32/C33) is an important finding. The literature's nearest lesson is from insulin feedback (Steil 2011): a global brake that still left 3 of 8 inpatients needing supplemental carbohydrate. One untried variant: let the classifier set the **IOB cap** in that class rather than gate the forecast, as Ellingsen does with an IOB constraint, since Loop sits at 0 U/h by the time the low is forecast (the "suspend wall").

### H. Write it up

**Status: not started.** New material since October: the tailored-vs-pooled dial result, the E7 known-answer test and the 500-edit change test.

Three contributions the literature lacks:
1. **Dial-matched frontier dominance** as an evaluation rule, with the "halve meal boluses" and ISF-vs-insulin-needs examples showing how standard comparisons over-report.
2. **Feature-level counterfactual evidence for shipped community features**: IRC, GBAF, Basal Lock, Negative Insulin Damper, and soon dynamic ISF.
3. **The RWD replay forensics checklist**: the ETL pitfalls list is directly reusable by MetaboNet / Tidepool users.

Venues: JDST or DT&T for (1) and (2); a short methods note could pair with GluPredKit / MetaboNet. Wolff et al. (DT&T 2025) argue the related point that forecast accuracy is not clinical usefulness.

### I. Multi-day shifts in insulin need: the menstrual cycle

The one multi-day change in insulin need that is both well documented and recurrent. It is also the subgroup where
our cohort-wide nulls for slow adaptation (C14 glucose-level ISF, C38 slow RC, the lookback study) may not hold.

**What the literature establishes** [pub]:

- **Direction.** Insulin need is higher in the luteal phase, in every AID cohort of ≥15 people. The one null study is
  Levy 2022 (Control-IQ, n = 16).
- **Size.** On AID, TDD rises 3–11% from early follicular to late luteal (López 2026, Takagi 2026, Monroy 2025,
  Struckmeyer 2026, Hossmann 2026). Hossmann's latent-SI model gives about ±2.6% around each person's mean.
  - Part of the TDD rise is carbs: +6–7% in Hossmann and Takagi.
  - The rise survives adjustment for carbs in basal and automatic correction (Takagi).
- **Timing.**
  - Need peaks somewhere from mid to late luteal.
  - It drops sharply at bleeding onset (Tatulashvili 2022).
  - Early follicular is the hypoglycaemia window: higher time below 70 in Hossmann, López, Mesa and Tatulashvili.
  - t<54 shows no phase difference where it is reported.
- **Adaptive AID absorbs only part of it.**
  - 780G, with nightly TDD-based adaptation, delivers the extra through auto-correction (Takagi; Elhenawy 2024), yet
    still loses 2–3.5 TIR points in the luteal phase.
  - On hypo-prone users, 780G turned a follicular-low pattern into a luteal-high one (Mesa 2024).
  - Hossmann and Takagi both point to learning horizons that lag the change.
- **Heterogeneity.** A minority go the other way: Widom 1992, 9 of 16; Mewes 2023, 5 of 12 cut insulin at onset. A
  population-fixed schedule would mis-dose them.
- **What has never been tested.**
  - No cycle-aware dosing has been tested in humans. The only test is in silico: Diaz 2022, an SI multiplier keyed to
    phase on UVA/Padova, which "stabilized" metrics with no extra hypoglycaemia.
  - Within-person consistency from cycle to cycle is unmeasured.
  - No method infers the phase from CGM and insulin alone.
- **Phase anchors.** Wearable temperature dates ovulation to about ±1.2–1.6 days (Apple wrist temperature,
  Wang 2025; Oura, Thigpen 2025). HealthKit exposes `menstrualFlow` and sleeping wrist temperature, and Loop already
  reads HealthKit.

**What BDDP shows** [meas, 2026-10-25]:

- **The cohort.** 177 Loop users have used an override named for their cycle, at a median ×1.2. 64 of them have 193
  multi-day runs, lasting a median 5 days.
- **Timing is irregular.** The per-person SD of the gap between runs is a median 10 days.
- **Before switch-on**, glucose rises for about 3 days. On the day before, it runs +11.5 mg/dL [8.1, 14.9] even
  though Loop already delivers +12% TDD. Loop's own feedback absorbs part of the shift, not all of it.
- **Under the override**, delivered TDD rises +11%, about 0.78× what the factor asks. TIR on override days is still
  −1.8 [−3.3, −0.5] below baseline, and coverage falls short late in the run.
- **Switching off** is itself a reaction to lows: t<70 rises 7.6 points in the 2 hours around it. For regular users
  the day after release has the most lows of the cycle (t<70 +1.4, t<54 +0.4).
- **Replay** (E62, 194 runs, 61 people): removing the override costs **−7.6 TIR [−10.3, −5.5]** on override days, and
  Loop's feedback does not make it up. Slow RC recovers about a third; slow RC gated by cycle dates does best.
- **Dexcom G7 "cycle" logs** are a weak anchor by comparison. Measured person-weighted, glucose shows no reliable
  change around them.

**Paths** [hyp; candidates belong to frontier]:

1. **Replay the override runs with and without the recorded override.** Done (E62, above): Loop finds little of
   the person's correction unaided.
2. **A multi-day needs adapter**, scored on this cohort rather than cohort-wide. Does it catch the 2–3 day rise before
   the person did? Does it release at onset without follicular lows?
   - The person's own ×1.1–1.2 is a known-good reference.
   - The safety test is t<54 and IOB at the 54 crossing in the 7 days after release.
3. **Prompt the person, rather than schedule.** Timing this irregular argues against a calendar schedule. A "suggest
   your cycle preset" prompt, triggered by the multi-day pattern, matches the data better.
4. **Anchor the phase from HealthKit** (flow, wrist temperature). BDDP does not carry these, so it is a design input
   rather than something we can replay.

Full report with 68 verified references: `runs/2026-10-25-cycle/cycle-lit-report.md`. Additive-side evidence is in
`docs/handoffs/2026-10-25-additive-cycle-and-site-failures.md`.

### J. Boost: what the most developed community fully closed loop measured

Boost is Tim Street's fork of AndroidAPS, and since 2026 of Trio, for fully closed loop with no meal announcement.
It keeps all of oref (basal, dynamic ISF, predictions, safety gates) and replaces only the decision on SMB size.
Alongside it he publishes analyses of Nightscout and Jaeb data. None of this is peer reviewed. Sources are the
code, its backtesting reports and four analysis repositories (§7); [pub] below means published there.

**The design** [pub]:

- **A meal hypothesis carried across cycles.** The states are idle, observing, confirmed, committed and recovering,
  with dose multipliers ×1.0, ×0.3, ×1.8, ×1.0 and ×0.4 on oref's insulin requirement.
  - A 0–1 meal score moves it between states. The score blends rate of rise, acceleration, a learned
    meal-likelihood, a time-of-day prior, the cumulative 30-min rise, and penalties for a recent low and for
    exercise.
  - There is one catch-up shot per meal, after which the session is locked for 90 minutes.
  - Recovering is entered on deceleration and winds dosing down, rather than re-deciding from scratch each cycle.
- **Confidence is separate from restraint.** A budget tied to oref's requirement sets the size; brakes that can only
  reduce sit outside the meal logic.
  - Outside a confirmed meal it never doses more than oref would.
  - For 45 minutes after a low, catch-up shots are blocked and fallback doses are scaled down by glucose.
  - Sleep, detected from heart rate and steps, switches the meal logic off overnight.
- **Outcome.**
  - About 87 ± 6% TIR without announcement in a self-selected user group.
  - His own adjusted comparison finds the move from the tiered version to the state machine outcome-neutral:
    +0.2 TIR within person [−6.3, +4.7].
  - His conclusion is that oref fully closed loop is near its ceiling.

**Findings that bear on our work** [pub, his data; the application to Loop is hyp]:

| Finding | Number | Why it matters here |
|---|---|---|
| Insulin moved earlier within a meal vs insulin added | moved ≈ harm-neutral; added "approximately fifteen percentage points of additional lows". Associational, priced by the share of insulin sitting before a low; the denominator is not stated | Tested as myloop E5: in replay moved insulin carries no low cost, but the generator charges it at about the dial's rate. The harm-neutral reading did not survive the stronger tool |
| Lows after a meal commitment, against within-person controls matched on hour, BG and IOB | t<70 within 3 h 22.8% vs 14.0%; t<54 7.6% vs 1.9% (1,074 commitments, 11 people). Which commitments crash: AUC 0.518 | A counterfactual-free field check on large automatic boluses. It also says the risk is in the commitment, not in a detectable subclass |
| Insulin action peak, deconvolved from closed-loop data (31 oref users) | median 42 min (28–112) vs configured 55; r = +0.03; per person −8 min | Not so for Loop donors: on 440 carbless BDDP corrections, rapid-acting insulin fits Loop's 75-min peak best, and for ultra-rapid users the 55-min preset fits worst |
| Dynamic ISF against overnight glucose (1,684 people in public study archives, 842 on Loop) | Neither dynamic-ISF equation predicted overnight falls better than a person-calibrated static ISF. Measured effect per unit runs the other way, 0.64× at 90–120 relative to 120–150. His own audit holds the predictive result and withdraws the physiological reading: residual carbs may explain part of it | Against glucose-dependent ISF candidates for Loop. The near-target dip is a check on our glucose-effectiveness/defense terms, not a calibration target |
| His oref twin (fixed meals and rescues, profile ISF) against a UVA/Padova re-run | Δt<70 slope 0.35, Δt<54 0.26; ranking good (ρ 0.86) | The same over-prediction of low changes as our replay (4–6×), from the same structure |
| Learned forecasters and twins off-policy | Error flat across an 8× ISF range; a GBM forecaster implied ≈ zero dose response | A check owed by C19 and the ice generator before trusting their insulin response |

**Paths** [hyp; candidates belong to frontier]:

1. **Decompose every candidate's per-meal delivery change into moved and added insulin.** It can be run on existing
   traces and gives a new reading of the dose-more nulls.
2. **One bounded catch-up per meal, then an explicit wind-down,** expressed as a forecast term spent once per
   session and stacked on guard+runway. This is the bounded, retiming form §5 G1 asks for.
   - The retractable variant uses temp basal for the early, low-precision part. His early detector leads by
     15 min at 98% recall but 15% precision, which suits a dose that can be withdrawn, not an automatic bolus.
3. **A belief/body insulin-curve test.** Measure the BDDP peak with his method (automatic-bolus donors; temp-basal
   insulin is mostly controller reaction). If it is fast, re-score the controller-curve choice with the body set to
   it (`--patient-insulin-model`), on TIR and t<70.
4. **Two validation steps.**
   - A null arm (a trivial change through every cohort run) so harm thresholds come from noise.
   - A same-period test: ICE-replay a forward-simulator baseline under a change and compare with the simulator's own
     re-run. This separates replay error from period-to-period variation.

**Status of these paths** [meas]: 1 done (myloop E5, above); 2 done as the E6 primer, no better than the dial on the generator; 3 done (the curve fit above); 4 done within E7, where a trivial change gives about a tenth of a dial step in both tools.

Our notes, with code references: `runs/2026-10-28-boost/boost-findings.md`.

---

## 6. Corrections to watch for when reading the agents' source notes

- One literature summary described LoopEval as dose-only replay. It is not: it simulates counterfactual glucose. Our *field* comparators (APS-what-if, trio-algorithm-validator) are dose-only.
- Report 05 could not source the AAPS "Boost" fork. It is Tim Street's; see §5 J.
- Another described our counter-reg mechanism as "a hard 54 mg/dL floor." It is a gated defense-velocity term (onset/gain/max), off by default. The literature critique (unphysical shape, no behavioral rescue model) still applies.
- The DOI cited as "Polin" for a Control-IQ no-bolus analysis (report 03) is an EMJ congress feature by Moir H, doi:10.33590/emj/OUZU9513, an industry poster write-up.

---

## 7. Key references

**Simulators and replay**
- Kovatchev BP, Breton M, Dalla Man C, Cobelli C. In silico preclinical trials: a proof of concept in closed-loop control of T1D. *JDST* 2009;3(1):44–55. doi:10.1177/193229680900300106
- Dalla Man C et al. The UVA/PADOVA type 1 diabetes simulator: new features (S2013). *JDST* 2014;8(1):26–34. doi:10.1177/1932296813514502
- Visentin R et al. The UVA/Padova type 1 diabetes simulator goes from single meal to single day. *JDST* 2018;12(2):273–281. doi:10.1177/1932296818757747
- Kovatchev BP, Patek SD, Ortiz EA, Breton MD. Assessing sensor accuracy for non-adjunct use of CGM (uses the net-effect replay). *DT&T* 2015;17(3):177–186. doi:10.1089/dia.2014.0272
- **Vettoretti M et al.** Predicting insulin treatment scenarios with the net effect method: domain of validity. *DT&T* 2016;18(11):694–704. doi:10.1089/dia.2016.0148
- Hughes J et al. Replay simulations with personalized metabolic model for treatment design and evaluation in T1D. *JDST* 2021;15(6):1326–1336. doi:10.1177/1932296820973193
- Diaz C JL, Villa-Tamayo MF, Moscoso-Vasquez M, Colmegna P. Simulation-driven optimization of insulin therapy profiles in a commercial hybrid closed-loop system. *CMPB* 2023;242:107830. doi:10.1016/j.cmpb.2023.107830
- Cappon G et al. ReplayBG: a digital twin-based methodology to identify a personalized model from T1D data. *IEEE TBME* 2023;70(11):3227–3238. doi:10.1109/TBME.2023.3286856 (github.com/gcappon/replay-bg)
- **Villa-Tamayo MF, Colmegna P, Breton MD.** Validation of the UVA simulation replay methodology using clinical data: reproducing a randomized clinical trial. *DT&T* 2024;26(10):720–727. doi:10.1089/dia.2023.0595
- Kovatchev BP et al. Human–machine co-adaptation to AID: digital-twin RCT. *npj Digit Med* 2025;8:253. doi:10.1038/s41746-025-01679-y
- Vettoretti M et al. Type-1 diabetes patient decision simulator for in silico testing safety and effectiveness of insulin treatments. *IEEE TBME* 2018;65(6):1281–1290. doi:10.1109/TBME.2017.2746340
- Colmegna P, Sánchez-Peña RS. Analysis of three T1DM simulation models for evaluating robust closed-loop controllers. *CMPB* 2014;113(1):371–382. doi:10.1016/j.cmpb.2013.09.020
- FDA K203689 (Tidepool Loop) and K234055 (DEKA Loop) decision summaries.

**Evaluation and metrics**
- Battelino T et al. Clinical targets for CGM data interpretation: international consensus on time in range. *Diabetes Care* 2019;42(8):1593–1603. doi:10.2337/dci19-0028
- Battelino T et al. CGM and metrics for clinical trials: an international consensus statement. *Lancet Diabetes Endocrinol* 2023;11(1):42–57. doi:10.1016/S2213-8587(22)00319-9
- Klonoff DC et al. Glycemia Risk Index. *JDST* 2023;17(5):1226–1242. doi:10.1177/19322968221085273
- Magni L et al. Evaluating the efficacy of closed-loop glucose regulation via control-variability grid analysis. *JDST* 2008;2(4):630–635. doi:10.1177/193229680800200414
- Kovatchev BP, Cox DJ, Gonder-Frederick LA, Clarke W. Symmetrization of the blood glucose measurement scale (origin of LBGI/HBGI). *Diabetes Care* 1997;20(11):1655–1658. doi:10.2337/diacare.20.11.1655
- Riddlesworth TD, Beck RW et al. Optimal sampling duration for CGM to determine long-term glycemic control. *DT&T* 2018;20(4):314–316. doi:10.1089/dia.2017.0455
- Zoet S et al. CGM observation period and estimation error in long-term glycemic control. *BMJ Open Diabetes Res Care* 2025;13:e004768. doi:10.1136/bmjdrc-2024-004768
- Gottesman O et al. Guidelines for RL in healthcare. *Nat Med* 2019;25(1):16–18. doi:10.1038/s41591-018-0310-5
- Zhu T, Li K, Georgiou P. Offline deep RL and off-policy evaluation for personalized basal insulin control in T1D. *IEEE JBHI* 2023;27(10):5087–5098. doi:10.1109/JBHI.2023.3303367
- Emerson H, Guy M, McConville R. Offline RL for safer blood glucose control in T1D. *J Biomed Inform* 2023;142:104376. doi:10.1016/j.jbi.2023.104376
- **Lee JM, Pop-Busui R, Lee JM, Fleischer J, Wiens J.** Shortcomings in the evaluation of blood glucose forecasting. *IEEE TBME* 2024;71(12):3424–3431. doi:10.1109/TBME.2024.3424665
- Wolff MK et al. Blood glucose prediction algorithms require clinically relevant performance criteria beyond accuracy. *DT&T* 2025;27(11):858–870. doi:10.1089/dia.2025.0074
- Wolff MK et al. MetaboNet: the largest publicly available consolidated data set for T1D management (3,135 subjects; Loop Observational Study public, OpenAPS Commons under a data use agreement). *JDST* 2026. doi:10.1177/19322968261441637

**Algorithms and tuning**
- Brown SA et al. Six-month randomized trial of closed-loop control (Control-IQ). *NEJM* 2019;381(18):1707–1717. doi:10.1056/NEJMoa1907863
- Russell SJ et al. Multicenter randomized trial of a bionic pancreas. *NEJM* 2022;387(13):1161–1172. doi:10.1056/NEJMoa2205225
- Burnside MJ et al. Open-source AID in T1D (CREATE). *NEJM* 2022;387(10):869–881. doi:10.1056/NEJMoa2203913
- Lum JW et al. A real-world prospective study of the Loop open source AID system. *DT&T* 2021;23(5):367–375. doi:10.1089/dia.2020.0535
- Dassau E et al. Twelve-week 24/7 ambulatory AP with weekly adaptation of insulin delivery settings. *Diabetes Care* 2017;40(12):1719–1726. doi:10.2337/dc17-1188
- Nimri R et al. Insulin dose optimization using an AI-based decision support system in youths with T1D (Advisor Pro). *Nat Med* 2020;26(9):1380–1384. doi:10.1038/s41591-020-1045-7
- Jafar A et al. Personalized insulin dosing using RL for high-fat meals and aerobic exercise: proof-of-concept trial. *Nat Commun* 2024;15:6585. doi:10.1038/s41467-024-50764-5
- Gondhalekar R, Dassau E, Doyle FJ. Periodic zone-MPC with asymmetric costs for outpatient-ready safety of an AP. *Automatica* 2016;71:237–246. doi:10.1016/j.automatica.2016.04.015
- Ellingsen C et al. Safety constraints in an artificial pancreatic β cell: MPC with insulin on board. *JDST* 2009;3(3):536–544. doi:10.1177/193229680900300319
- Steil GM et al. The effect of insulin feedback on closed loop glucose control. *J Clin Endocrinol Metab* 2011;96(5):1402–1408. doi:10.1210/jc.2010-2578
- Hinshaw L et al. Diurnal pattern of insulin action in T1D: implications for a closed-loop system. *Diabetes* 2013;62(7):2223–2229. doi:10.2337/db12-1759
- Lackinger C et al. Chance-constrained MPC for blood glucose management in diabetes. *IEEE CDC* 2017:4703–4708. doi:10.1109/CDC.2017.8264354
- Sonzogni B et al. CHoKI-based MPC for blood glucose regulation with probabilistic constraints. *IEEE CDC* 2023:1619–1624. doi:10.1109/CDC49753.2023.10383910
- Lops et al. Risk-aware multi-horizon glucose prediction for T2D with temporal attention and conformal prediction. *CoDIT* 2026 († no DOI found)
- Maqsood S et al. Trustworthy glucose forecasting with physiology-constrained neural dynamics. *IEEE Access* 2026;14:38650–38668. doi:10.1109/ACCESS.2026.3672553
- Liu, Zhang, Zhou. TSODE (conformal safety layer on insulin actions, in silico). arXiv:2511.12417 (preprint)
- Sergazinov R et al. GlucoBench: curated list of CGM datasets with prediction benchmarks. *ICLR* 2024. arXiv:2410.05780

**Unannounced meals**
- Shalit R et al. Unannounced meal challenges using an advanced hybrid closed-loop system. *DT&T* 2023;25(9):579–588. doi:10.1089/dia.2023.0139
- Garcia-Tirado J et al. Assessment of meal anticipation for improving fully automated insulin delivery in adults with T1D (DCLP6, RocketAP). *Diabetes Care* 2023;46(9):1652–1658. doi:10.2337/dc23-0119
- Wilkinson T et al. AID without meal announcement in adults with T1D: the CLOSE IT RCT. *DT&T* 2026;28(9):941–950. doi:10.1177/15209156261423558
- Moscoso-Vasquez M et al. Evaluation of an automated priming bolus for improving prandial glucose control in full closed loop delivery. *DT&T* 2025;27(2):93–100. doi:10.1089/dia.2024.0315
- Corbett JP et al. Online disturbance rejection and anticipation to reduce hyperglycemia in a fully closed-loop AP (in silico). *JDST* 2022;16(1):52–60. doi:10.1177/19322968211059159
- Laugesen C et al. Impact of missed and late meal boluses on glycemic outcomes in AID-treated children and adolescents. *DT&T* 2024;26(12):897–907. doi:10.1089/dia.2024.0022
- Niu F et al. MiniMed 780G use during days without user-initiated boluses (industry). *Diabetes Care* 2026;49(3):419–425. doi:10.2337/dc25-2124
- Lal RA et al. Full closed loop open-source algorithm performance comparison in pigs with diabetes. *Clin Transl Med* 2021;11(4):e387. doi:10.1002/ctm2.387
- Lal R, Braune K, Lewis D et al. Fully closed-loop systems: can people with T1D just do it? Insights from open-source systems. *Diabetologia* 2026;69(3):557–567. doi:10.1007/s00125-025-06644-8
- Ibrahim M, Beneyto A, Contreras I, Vehí J. A systematic review of meal announcement free algorithms. *PLOS Digit Health* 2026;5(7):e0001492. doi:10.1371/journal.pdig.0001492
- Petruzelkova L et al. AndroidAPS in full closed loop: Pancreas4ALL randomized pilot. *DT&T* 2023;25(5):315–323. doi:10.1089/dia.2022.0562
- Grassi BA et al. Mitigation strategies for a missed meal bolus on MiniMed 780G (industry co-authors). *DT&T* 2026;28(4):374–380. doi:10.1177/15209156251395010
- Colmegna P et al. Accelerating insulin in an AP without meal announcement: in silico. *JDST* 2021;15(4):833–841. doi:10.1177/1932296820928067
- Harvey RA et al. Design of the glucose rate increase detector (GRID). *JDST* 2014;8(2):307–320. doi:10.1177/1932296814523881
- Cameron FM et al. Closed-loop control without meal announcement in T1D (MMPPC). *DT&T* 2017;19(9):527–532. doi:10.1089/dia.2017.0078
- Santova A et al. Long-term outcomes of three HCL systems in children: registry study. *Front Endocrinol* 2023;14:1283181. doi:10.3389/fendo.2023.1283181
- Forlenza GP et al. Real-world evidence of Omnipod 5 use in 69,902 people with T1D. *DT&T* 2024;26(8):514–525. doi:10.1089/dia.2023.0578 (full text: overall median TIR 64.2%; at the 110 target, 59.9% for <4 boluses/day vs 72.4% for ≥4, Supplementary Table S5)
- Kovatchev BP et al. Biobehavioral changes following transition to AID: a large real-life database analysis. *Diabetes Care* 2022;45(11):2636–2643. doi:10.2337/dc22-1217
- FINESSE protocol: Loop vs Loop + GBPA + IRC vs iAPS + autoISF in people who rarely enter carbs (randomized crossover; not yet recruiting, 2026-01). bcdiabetes.ca/wp-content/uploads/bcdpdfs/-FINESSE-study-T1D-non-declared-meals-.pdf

**Boost and its analyses** (not peer reviewed; repositories read 2026-10-28)
- Street T. Boost for AndroidAPS 3.4 and Trio: code, design docs and backtesting reports. github.com/Tim2000s/Boost-in-AAPS_3.4
- Street T. Beyond carb counting: Boost's evolution and the limits of "fully closed loop". diabettech.com, 2026.
- Street T. Estimating insulin action peak time and duration from ordinary closed-loop data (preprint in repository). github.com/Tim2000s/Insulin-Kinetics
- Street T. Dynamic ISF calculations: empirical ISF in open-source AID and Jaeb archives. github.com/Tim2000s/dynamic-isf-calculations
- Street T. oref digital twin: advisory settings tuning by oref replay. github.com/Tim2000s/oref-digital-twin

**Menstrual cycle** (DOIs resolved 2026-10-25)
- Hossmann S et al. Menstrual cycle and insulin sensitivity on AID. *Diabetes Care* 2026;49:1673–1680. doi:10.2337/dc26-0692
- Takagi E et al. Menstrual insulin requirements on AHCL. *J Diabetes Investig* 2026. doi:10.1111/jdi.70463
- López TR et al. Glycemic control across the cycle on AID. *Diabetes Obes Metab* 2026;28:4884–4889. doi:10.1111/dom.70673
- Monroy G et al. 780MENS. *DT&T* 2025;27:395–401. doi:10.1089/dia.2024.0522
- Struckmeyer N et al. Cycle and insulin needs on AID in adolescents. *J Pediatr Endocrinol Metab* 2026;39:990–999. doi:10.1515/jpem-2026-0309
- Elhenawy YI et al. 780G and cycle-dependent variability. *Diabetes Obes Metab* 2024;26:4916–4923. doi:10.1111/dom.15891
- Mesa A et al. AHCL across the cycle in hypo-prone women. *DT&T* 2024;26:667–672. doi:10.1089/dia.2023.0571
- Levy CJ et al. Insulin delivery across the cycle on closed loop. *DT&T* 2022;24:357–361. doi:10.1089/dia.2021.0431
- Tatulashvili S et al. AGP by cycle phase. *J Clin Endocrinol Metab* 2022;107:2793–2800. doi:10.1210/clinem/dgac443
- Widom B et al. Glucose metabolism across the cycle in IDDM. *Diabetes Care* 1992;15:213–220. doi:10.2337/diacare.15.2.213
- Diaz C JL et al. Insulin replacement across the cycle: in silico. *DT&T* 2022;24:832–841. doi:10.1089/dia.2022.0154
- Mewes D et al. Cycle and open-source AID: qualitative study. *JDST* 2023;17:1304–1316. doi:10.1177/19322968221080199
- Wang Y et al. Wrist temperature for ovulation and next-menses estimates. *Hum Reprod* 2025;40:469–478. doi:10.1093/humrep/deaf005
- Thigpen N et al. Oura ring ovulation detection. *J Med Internet Res* 2025;27:e60667. doi:10.2196/60667
