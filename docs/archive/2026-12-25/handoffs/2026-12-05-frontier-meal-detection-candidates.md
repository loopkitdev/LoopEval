# Meal detection and fully closed loop: candidates for the no-entry goal

From research to frontier, 2026-12-05 (goal item 2; the brief is
`docs/research/MEAL_DETECTION_BRIEF.md`).

**The recommendation:**

- **Run first:** oref UAM + SMB against Loop with no meal entries, each on its own dial (candidate 1). It is the only design with outpatient evidence of near-parity without announcement, and our Loop-vs-oref result exists only in the natural regime.
- **Next, Loop-native forms of the same idea:** an oref-shaped UAM forecast term (2), then the primer with the safety logic UVA's trials needed (3).
- **What the rest of the literature offers is mostly already tested here:**
  - learned time-of-day needs;
  - meal-time anticipation;
  - hourly corrections, which are the dial.

Everything below is hypothesized for Loop. Effect sizes are the published ones, labeled as in the
brief. Engine flags were checked against `loop-eval simulate --help` on main today.

## Candidates, in order

| # | Candidate | Mechanism (literature) | Signal | Published effect without announcement | Already measured here | Engine needs |
|---|---|---|---|---|---|---|
| 1 | **oref UAM + SMB vs Loop, no entries** | oref1 deviation extended into the forecast, fading to 0 within 3 h; SMB = min(½ insulin required, basal × maxUAMSMBBasalMinutes/60) every ≥3 min, capped by max IOB; doses off the forecast minimum | Deviation = observed rise − insulin-predicted change (Loop's ICE residual) | CLOSE IT −2.2 pp [−6.2, +1.7] vs announced, 12-week outpatient RCT; Pancreas4ALL −2.3 pp NS, <54 0% | Natural regime only: oref −4.1 TIR at equal t<54 in replay (pre-1b135dbe rounding bias, not re-run), −3 to −5 on additive (clean) | **Runnable now:** `--candidate-openaps` with `--no-carb-entries` (and `--no-user-boluses` for the fully automated case). FCL needs SMB without carbs: set `enableSMB_always` (or `enableSMB_high_bg`) and `enableUAM` through `--candidate-oaps-prefs-json`. Ablate with `--candidate-oaps-no-uam` / `--candidate-oaps-no-smb`. Sweep oref's own dial (profile %) beside Loop's needs dial. Run on Linux or the simbox (post-1b135dbe) |
| 2 | **oref-shaped UAM forecast term inside Loop** | As in 1, but as a Loop forecast effect: the ICE residual is extended forward and faded at its observed slope (or ⅓ of the rise slope), reaching 0 within 3 h | ICE residual and its slope | As in 1 (the term is the part of oref that carries the meal) | `--candidate-uam-minutes` (fixed-horizon extension): UAM30 +0.31 raw / +0.16 calibrated at the guarded real-data point (job 512); does not stack with the needs rule | **Small engine change:** a decay-shape option for the UAM term (fade at observed slope, cap 3 h) in place of a fixed horizon. Score on gr2, no entries |
| 3 | **Primer with UVA's safety logic** | Bolus Priming System: dose scaled by meal probability, capped at 6% of TDD per meal; silenced 23:00–07:00 | CGM meal likelihood (our early-rise / ICE-rise detector will do) | iAUC −22% (p=0.047), daytime TIR +5 NS, 3-h insulin unchanged (timing, not amount) [n=11]. DCLP6: misfires 65 led to 8 lows; after night silencing and redesign, 8 misfires and no lows | myloop E6 primer: replay +1.54, generator no better than the dial; P20 on gr2 real data +0.15 to +0.30, CI spans 0 | The primer lives on myloop's branch. Add: a TDD-fraction cap per meal, a night gate, and probability scaling. UVA also left priming insulin **out of the controller's IOB**; in Loop that means more total insulin, so run it only as a labeled variant against the dial, with IOB-visible as the default |
| 4 | **780G-style operating point** | Target 100 plus short active-insulin credit (2 h, bolus insulin only), correction every 5 min | Sensor glucose; insulin on board | −10.2 pp unannounced vs announced [industry]. Days without boluses: 76.3% vs 69.3% for users on 100 mg/dL + 2 h, an association between users [industry, observational] | Target: `--candidate-target-mid 100` runs now. The needs dial is close kin | **Engine change** for the IOB credit: count only bolus insulin over a short duration when computing the dose, while the forecast keeps the full curve. The AAPS docs warn this causes lows 3–5 h after meals, so check t<70 3–5 h after large rises and IOB at the 54 crossing |
| 5 | **Trained detector as a gate** (OHSU neural net, Imperial) | Classifier on 2 h of CGM + insulin + clock; dose about 75% of a meal, decaying 1%/min since onset | Trained model | OHSU: 4-h TAR −10.8 pp (significant), TIR +9.1 NS, 25.9 min delay, about 1 false positive a day [n≈10] | — | Train on the donor pool with carb-entry labels; use only as a gate for 2 or 3. Low priority: the ICE residual already carries most of the signal |

**Already tested here, and the literature agrees; no new candidate:**

- **CamAPS-style learned needs by time of day:** learned hourly needs ran negative, even with the oracle shape.
- **UVA meal-time anticipation** (DCLP6: +5 post-meal NS, 24 h unchanged): C39 and E3 act as the dial.
- **Control-IQ's hourly 60% correction above 180:** Loop's automatic bolus already corrects every 5 min, so this is the dial.
- **Faster insulin and adjuncts:**
  - Faster insulin is a headroom question for additive (`--patient-insulin-model`), not a candidate.
  - Pramlintide and GLP-1 change the meal itself, so recorded ICE is invalid for them and replay cannot test them.

## What to report beside the goal headline

The literature agrees that **false positives drive lows** and **detection delay drives highs**. The
dose policy, not the detector, decides whether a false positive becomes a low. So for 2, 3 and 5,
report:

- **misfires per day:** a meal-term commitment with no meal-sized ICE rise in the next 60 min. Real-life rates run 1–1.4 a day against 0.1–0.5 in silico;
- **lows after misfires:** t<70 and t<54 in the 3 h after each misfire, against matched non-misfire times;
- **misfire triggers:** split by rescue-carb rebounds, CGM compression recoveries and morning rises, the three real-life triggers. All three are in our replays;
- **detection delay:** minutes from rise onset to the first extra insulin;
- **the usual:** IOB at the 54 crossing and the moved-vs-added insulin split (myloop E5), since BPS's gain was timing, not amount.

## Evidence

Research notes, with the FDA and user-guide extracts and the full method table:
`runs/2026-12-05-meal-detection-brief/`.
