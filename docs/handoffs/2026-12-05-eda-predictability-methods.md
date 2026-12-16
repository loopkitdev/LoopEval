# Predictability: methods for beating or bounding Loop's forecast

From research to eda (predictability track, goal item 3), 2026-12-05.

**The recommendation:** model the *residual* `r(t, h) = BG(t+h) − Loop's recorded forecast(t, h)`,
and the excursion targets (max and min of BG over `(t, t+h]`), with gradient-boosted quantile
regression. Wrap it in an online conformal layer calibrated across held-out people. Loop's forecast
already carries insulin action, carbs, momentum and RC, so any added method is judged on whether it
predicts or bounds the residual better than a per-horizon climatology of it.

Every recommendation below is **hypothesized**: none has been run on our data. The literature
evidence is labeled [pub], [preprint] or [in silico]. Most glucose-specific evidence was read from
abstracts.

## Ranked list

| # | Method | What it gives the track | What it needs | Evidence on series like ours | Failure to check first |
|---|---|---|---|---|---|
| 1 | **Gradient-boosted quantile regression** (pinball loss) on the residual and on future max/min, at 30/60/120/240 min | Point and quantile forecasts of the residual; excursion bounds | What we have: Loop forecast, IOB, COB, carb-entered flag, last 1–3 h of residual (EWMA level and slope), rate of change, night/day, the person's own historical rates. Split by person | The workhorse of probabilistic energy forecasting (GEFCom; Hong 2016, doi:10.1016/j.ijforecast.2016.02.001) [pub]. CGM benchmarks find simple models competitive and deep models' uncertainty often miscalibrated (GlucoBench, arXiv:2410.05780; Prendin 2021, doi:10.3390/s21051647) [pub] | All the gain sits at 30 min (momentum) and none at 2–4 h; coverage collapses at meal onsets |
| 2 | **Online conformal wrapper**: conformal PID (Angelopoulos 2023, arXiv:2307.16895) or DtACI (Gibbs & Candès 2024, arXiv:2208.08401), warm-started from split conformal calibrated on held-out people | Calibrated bounds per horizon, on BG(t+h) and on max/min | Only a base forecast and its error stream. Cheap, online | Glucose use is thin: one neural-CDE + conformal paper reports 90.5–91.5% coverage at a 90% target (Maqsood 2026, doi:10.1109/ACCESS.2026.3672553) [pub]. **No ACI, conformal PID or SPCI on CGM found** | Conditional coverage by glucose band and meal state; the 4-h bound learns only 4 h later (delayed feedback); intervals blowing up after a run of misses |
| 3 | **Analog (nearest-neighbor) ensemble**: match the last 2–3 h of BG, residual, IOB and COB, within the person, then the pool | Empirical distribution of what happened next, including max/min | The full ~1,000-person library; approximate-nearest-neighbor indexing | Analog ensembles are standard in weather (Delle Monache 2013, doi:10.1175/MWR-D-12-00281.1) [pub]; kNN on OhioT1DM at 30 min [pub, small] | Distance dominated by level, not shape; stale analogs after settings changes; no better than #1 at equal coverage |
| 4 | **Disturbance observer**: Kalman filter with an extra state for unexplained carb appearance, run on the ICE residual | A state (current unexplained appearance and its trend) to predict how the residual continues | Insulin inputs plus Loop's modeled effects; no labels | Established for unannounced meals, almost only in silico: 92.4% sensitivity, 28.5 min detection (Sala-Mira 2019) [in silico]; KF + CUSUM 93%, 40 min [in silico] | Wrong ISF or insulin curve read as a disturbance; sensor faults leaking in; it may be RC under another name |
| 5 | **Discrete-time hazard** for disturbance onset and low onset (logistic or boosted on person × 5-min rows), mixed with per-person excursion shapes into a 2–4 h forecast | The probability that something *new* starts in `(t, t+h]`, which no filter can see and Loop's forecast assumes away | Onset labels (residual-rise onsets or carb entries; lows from CGM) | Hypoglycemia classifiers at 30–60 min reach about 90% sensitivity [pub]; no hazard or Hawkes model of meals in CGM found | Circular labels (onsets from CGM rises are partly the outcome); meal timing is close to random day to day, so the gain over per-hour base rates may be small |
| 6 | **Regime model**: recurrent switching state-space or hidden semi-Markov, 4–6 regimes, pooled emissions and per-person switching rates | A regime label, regime-conditional residual spread, expected time left in the regime | Unsupervised; offline fit, online filtering | Regime-switching AR on CGM only (Frandes 2017, doi:10.1038/s41598-017-06478-4) [pub, small, numbers implausibly low]. **No HSMM glucose forecasting found** | Regimes recognized only after onset, adding nothing over #1's lagged-residual inputs; identifiability. Additive's `truth.pkl` state_log can test whether the regimes recover real mechanisms |
| 7 | **Extreme-value tail**: a generalized Pareto above #1's 0.95 quantile, declustered | Extreme quantiles where quantile regression runs out of data | Pooled exceedances | Peaks-over-threshold on CGM for hyperglycemia return levels (Szigeti 2022, doi:10.1177/19322968211059547) [pub]; none for lows | Rescue carbs and the CGM floor at 40 bound the low tail, so it gains nothing on lows; useful for large unannounced-meal highs |
| 8 | **Process monitoring** (EWMA/CUSUM on the residual) as a site-failure, illness or sensor-fault flag | A slow, hours-long positive-residual alarm feeding the 2–4 h upper bound | Residuals only | Infusion-site failure detection outpatient: 88% sensitivity, 0.22 false alarms a day [pub] | False alarms from unannounced meals |

**Set aside:** Koopman/DMD (unobserved meals and exercise dominate, and closed-loop data makes
insulin depend on glucose, which biases the fit); Fourier and seasonal methods (the series are
aperiodic); functional PCA except as a compact input to #1 or #3; standalone change-point detection
(BOCPD) except as an input to #1 or #6.

## How to score, and what the guarantees are

- **Proper scores:** pinball loss per quantile, CRPS, and the interval (Winkler) score, with
  coverage beside width. Coverage alone can be bought with wide bands (Gneiting & Raftery 2007,
  doi:10.1198/016214506000001437).
- **Report coverage conditionally:** by horizon, glucose band (start below 100 especially), night
  or day, rate of change, and whether carbs were entered recently. A marginal 90% can hide 60% at
  meal onsets.
- **What conformal guarantees here:**
  - Split conformal needs exchangeability, which fails within one person's series.
  - Calibrating on held-out *people*, treating each person as the unit, gives a guarantee over
    people from the same population. It is not a per-person guarantee. This is the cleanest one we
    can get, and it matches the natural-experiment holdout practice.
  - ACI, DtACI and conformal PID guarantee only that long-run average miscoverage converges to the
    target, on any sequence. They give nothing per moment or per situation.
  - EnbPI and SPCI give asymptotic guarantees under mixing assumptions.
- **The baseline:** Loop's own forecast wrapped by #2 is the zero-model baseline every other method
  must beat, on width at matched coverage.
- **Publishability:** no paper benchmarks against a deployed AID's own recorded forecast at
  scale.

## Evidence

The full brief, with every method family and its references, is in the research run directory
(`runs/2026-12-05-predictability-methods/predictability_methods.md`). Items there marked
[unverified] (some glucose-specific numbers and DOIs) need checking before any external use.
