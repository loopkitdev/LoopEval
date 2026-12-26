# One retrospective-correction term: design note and premise checks

From frontier to loopeval, 2026-12-13. Pete's question: Loop has three RC terms reacting over different spans
(standard RC, integral RC, slow RC). Could one term replace them, reacting more over short spans and less over
long ones, possibly looking back beyond 72 h, and should it be tuned per person? Design and offline work only.
Nothing is registered and nothing has run on the box.

Evidence: `runs/2026-12-13-rcker/` (`run.py`, `ker.py`, `ker2.py`, outputs `k2_nat3.txt`, `k2_fa3.txt`).

## (a) What the three terms read today

All three read the same signal, the **residual** r = ICE − carb effect. That is the part of the glucose change that
the insulin and carb models don't explain. None of them reads raw BG.

| Term | Input | Span | Response | How it acts |
|---|---|---|---|---|
| Standard RC (current Loop) | r summed over the last 30 min | 30 min | Projected forward and decayed to 0 over 60 min | Additive forecast effect |
| Integral RC (IRC; in iN8z only 0–8 am local) | Run of same-sign r, at most 180 min | ≤ 3 h | PID-like: proportional 1.0, integral with 60 min forgetting (persistent gain 2.0), differential 2.0. The effect lasts 10 min longer per integrated discrepancy, up to 180 min. | Additive forecast effect |
| Slow RC (B / qZ240 arms) | r per 5 min from a forecast at scheduled ISF, clipped ±3 mg/dL | EWMA τ 24 h over a stateless 72 h window. Frozen 240 min after a meal-like rise in qZ240. | mult = 1 − 0.10·level, clamped 0.7–1.3 | Multiplies ISF; the needs form also scales basal ×1/m and carb ratio ×m |

They stack. RC and IRC shift the forecast, and slow RC changes the settings that forecast is built from. So a
sustained residual is counted by all three at once: as a short additive bump and as a settings change.

Shipped slow RC in LoopAlgorithm is gain 0.05 with no clip. The arms above use gain 0.10 with clip 3.

## (b) The proposed form

One response kernel over the residual's history. The predicted residual over the next H hours is the kernel
applied to past residual: ŷ(t) = Σ_lag K(lag)·r(t − lag). A sum of a few decaying exponentials is the smooth
form. With time constants of 15 min, 3 h, 24 h and 7 d, it fits held-out data within 0.006 R² (nat) and 0.015 (fa) of a free 7-EWMA bank.

**Why the residual.** It is what all three terms already read. It is also the model's own error, with the insulin
and carbs Loop already counted taken out. BG would re-count insulin that is already in the forecast, so a kernel
on BG would fight the insulin model.

**The data say the long part should not be applied around the clock** (section c, points 3 and 4). The form the
evidence supports:
- **Short part** (≤ 3 h, the 15 min and 3 h exponentials): additive forecast effect, in place of RC and IRC.
- **Long part** (24 h to 7 d): a needs-like level, as slow RC is today. It would be estimated from overnight hours
  only, so the day's meal load is not carried into the night.

That is still one kernel over one signal. Its long tail is fitted on, and acts on, fasting hours.

## (c) Premise checks

**Data.** Current Loop (class 1) replays at ×1.00 of 154 rep_v33 donors, with own entries (nat) and with no entries
(fa). Target: mean r over the next 3 h. Samples every 30 min after a 7-day burn-in, split 60/40 by time within each
donor. R² is held out and measured **over an intercept-only baseline**, so it counts only what history adds beyond a
person-free constant.

The mean residual is large and positive: 1.76 mg/dL per 5 min with own entries, 2.89 with none. It is mostly
unentered and partly entered meals.

**1. Shape: most of the value is in the first 3 hours; beyond 72 h it is small but present.** Held-out R², adding
lag bins in order:

| Lag added | nat | fa |
|---|---|---|
| 0–0.5 h | 0.058 | 0.061 |
| … to 3 h | 0.111 | 0.101 |
| … to 12 h | 0.133 | 0.108 |
| … to 24 h | 0.180 | 0.197 |
| … to 72 h | 0.208 | 0.233 |
| … to 168 h | 0.214 | 0.239 |

The pooled weights sum to 0.91. Nearly all of a sustained residual carries forward, and more than half (58%) of the carried
share comes from lags beyond 24 h.

Smooth kernels:

| Kernel | nat | fa |
|---|---|---|
| Proxy for today's terms (last 30 min + EWMA 1 h + clipped EWMA 24 h, weights fitted) | 0.191 | 0.149 |
| Same + EWMA 7 d | 0.217 | 0.189 |
| 4 exponentials | 0.218 | 0.191 |

So a 7-day component adds about +0.03 to +0.04 R² over today's spans, measured over all hours.

**2. A large part of the long-lag value is the same clock time, i.e. meal habit.** In fa, lags of 21–24 h and 45–48 h
add +0.06 and +0.03 R². Leaving them out drops the bin model from 0.239 to 0.175. A smooth kernel that decays with
lag cannot use this, and the same-clock route was already considered and not built (ledger, C65 notes).

**3. Overnight, the long part adds little, and an all-hours kernel predicts badly.** Targets starting 00:00–03:30
local:

| Kernel | nat | fa |
|---|---|---|
| Short (15 min + 3 h), fitted on overnight | 0.345 | 0.353 |
| + 24 h + 7 d | 0.360 | 0.363 |
| Today's proxy + 7 d | 0.375 | 0.380 |
| 4-exponential kernel fitted on **all hours**, scored overnight | 0.260 | 0.020 |

The overnight mean residual is 1.3–1.4, against 1.8–2.9 over all hours. A kernel fitted on all hours carries the
day's meal load into the night: it over-predicts the overnight residual and would dose for it. The 7-day weight
fitted on overnight data alone is 0.35–0.42, so the week-level residual does carry overnight. It adds about +0.01 R²
there.

**4. At the stop share's falls, the long part keeps pushing insulin.** This is the binding case. fa, 1,433 first
crossings below 70 after ≥ 2 h at or above 70; mean predicted residual (mg/dL per 5 min):

| Point | All-hours kernel | That donor's typical prediction | Today's proxy | 7-day component alone |
|---|---|---|---|---|
| 60 min before the crossing | +2.28 | +2.70 | +2.08 | +2.63 |
| At the crossing | +1.42 | +2.70 | +1.11 | +2.59 |

The 15-min component has turned negative by the crossing (−5.5), but the 7-day component does not move. An
all-hours unified kernel would predict a *larger* positive residual than today's terms both at the fall's start and
at the crossing, so it would hold back less insulin into the fall. This is the mechanism by which qZ240's own dosing
makes its excess stop-share lows (replay's answer, debe0a51). Estimating the long level from overnight hours only
lowers the level it carries (point 3), but does not make it react within the fall. Only the short part does that.

**5. Per-person tuning is not justified on this evidence.** The 4-exponential kernel, fitted per person on each
donor's first 60% and scored on the last 40%:

| Per-person fit | nat | fa |
|---|---|---|
| Unshrunk (median MSE vs pooled; donors better) | +4.8% (54/153) | +4.3% (48/153) |
| Shrunk toward pooled (ridge 1000) | −0.7% (86/153) | −0.5% (83/153) |

The extra 7-day weight is a stable personal trait (split-half correlation 0.43 nat, 0.51 fa), but it is worth
little MSE. If anything is made personal, it should be that one weight, and only after a pooled version earns a
place.

**Limits.**
- This measures how predictable the residual is, not dosing value. Better prediction of a meal base rate becomes
  more insulin on the days the meal doesn't come.
- The traces are closed-loop replays of current Loop, with ICE from the replay body.
- "Today's proxy" is a regression on the same spans, not Loop's actual gains.

## What I'd propose, for loopeval to decide

1. **Not** an all-hours unified kernel with a long tail. Points 3 and 4 say it would add insulin at night and into
   falls, which is where the setting binds.
2. If we test anything, test one arm against qZ240 at equal t<70 under the per-regime guard: slow RC's level
   replaced by a 7-day residual level estimated on overnight hours (00–06 local) and applied as today's needs form,
   with RC as is.
   - Hypothesis, not measured: a level that carries no daytime meal load can take a higher gain before the stop
     share binds.
   - First, an offline check on these traces: does the overnight-estimated level predict the next night's residual
     better than slow RC's 24 h level? Only then the box.
3. Leave per-person tuning out until a pooled form wins.

## (d) One term in place of three: the simplification arm

Pete asked for this arm on 2026-12-13, through loopeval. The aim is a simpler algorithm, not more TIR. It is judged by
non-inferiority against shipped Loop with slow RC (gr2 + slow RC B), with qZ240 beside it.

### The term

The term reads the same residual all three terms read today: r = ICE − carb effect, as mg/dL per 5 min, at scheduled
settings. From the residual's history it computes one number, X, the forecast shift:

X = (sum of r over the last 30 min) + c · Z · (sum over the last 72 h of e^(−age / 24 h) · clip(r, ±3))

- **The first part is standard RC's discrepancy, unchanged.**
- **The second part is a slow tail.** It replaces slow RC's level and multiplier.
  - The clip is slow RC's ±3 mg/dL per 5 min, so one meal cannot carry for a day.
  - Z = ISF × basal × T_iob, from the scheduled settings and the insulin model. T_iob is the area under the IOB curve:
    2.0 h for the adult curve, 1.6 h for Fiasp. The cohort median Z is 73 mg/dL.
  - Z makes the tail supply insulin in proportion to the person's basal, as slow RC's needs form does today. No
    per-person tuning.
  - c is fitted, not tuned (see the premise check).
  - X's slow part is bounded to the range slow RC's multiplier clamp allows today (0.7–1.3): from −0.23·Z to +0.43·Z.
- **One effect path: the forecast.** X goes in exactly where RC's discrepancy goes today. It becomes a velocity, X / 30 min,
  that decays over 60 min, so its area in the forecast is X.
- **IRC and the multiplier are gone.**

**Why the forecast, not a settings multiplier.**
1. A forecast shift doesn't change the residual it reads. ICE is computed with the scheduled ISF, so the term never sees
   its own action. A multiplier changes the ISF that ICE is computed with. That is why slow RC today has to run a second
   prediction at scheduled settings every cycle, just to read a clean residual.
2. One path means no double counting. Each residual enters X once, by its age. Today, a sustained rise enters standard
   RC's discrepancy, and also slow RC's level, which then changes the ISF that the next discrepancy is measured
   against.
3. It already fits LoopAlgorithm's interface. A RetrospectiveCorrection implementation already receives the
   discrepancy history, the scheduled ISF and the basal (IRC's clamp uses them). Shipped slow RC already carries 72 h of
   history.

**What a multiplier does that the forecast shift doesn't.** The needs form also scales the ISF used for corrections and
the carb ratio used for meal boluses. The forecast shift adds X / ISF to what Loop gives, but it doesn't scale an
announced meal's bolus. That is the one real behavior difference, and it is what the box test measures. It matters most
for people who announce meals.

### How it behaves, in plain terms

| Situation | Unified term (uR) | Smooth unified (uS, secondary) | Today: standard RC | Today: slow RC (multiplier) | Today: IRC (not in shipped Loop) |
|---|---|---|---|---|---|
| How a change counts by its age | Fully for 30 min. Then about 1/35 as much, fading by half every ~17 h, and gone at 72 h | 1.5× at first, halving every 14 min. After about 2 h it is 1/40, fading by half every ~17 h, and gone at 72 h | Fully for 30 min, then not at all | About 1/40 as much from the start, fading by half every ~17 h, gone at 72 h | The current same-direction run, up to 3 h; forgotten when the direction flips |
| Reaction to a new rise or fall | Within 5 min; full by 30 min | Within 5 min, a little stronger at first: 3.7 mg/dL at 15 min, against 3.1 | Same as uR | Barely: about 0.3 mg/dL of forecast-equivalent after an hour | Faster and larger than standard RC: about 1.5× by 1 h, 2× by 3 h |
| A shift that lasts | Builds slowly: +1 mg/dL at 3 h, +3 at 12 h, +5 at 24 h (for a 12 mg/dL/h unexplained rise, median person); on top of the 6 from the last 30 min | Close to uR: 7.7 mg/dL in all at 3 h, against 7.0 | Stays at 6; doesn't build | Builds the same as the unified tail | Builds to about 12 within 3 h, then holds |
| When the shift ends | The 30-min part is gone in 30 min. The slow part fades by half every ~17 h | The fast part fades smoothly, mostly gone within 1.5 h. The slow part is as uR's | Gone in 30 min | Fades by half every ~17 h | Gone at the first reading in the other direction |

Measured on the cohort's replay traces, uR and today's shipped pair give the same forecast-equivalent response (next
section). So the table's uR and today's columns match by design. uR tests the one thing the table can't show: insulin
supplied as a forecast shift, against insulin supplied by scaling the settings.

uS (loopeval, 2026-12-13) is the smooth form Pete described, in which recent changes act fast and older ones fade
smoothly, with no step at 30 min. Its weights are fitted to the same target with weights kept ≥ 0:
- a 20 min exponential: weight 1.51 at age 0, c = 3.25e-4 / 3.43e-4 by fold;
- held-out R² 0.925 (0.899 for a 15 min fast part, 0.902 for 30 min);
- a 3 h component gets weight 0 at 20 and 30 min.
Its insulin differs from today's more than uR's does.

![Step and bump responses](img/2026-12-13-unified-rc-response.png)

*uR = dashed, uS = violet. A: how much a residual counts by its age. B: response to a sustained unexplained rise of 12 mg/dL/h lasting 12 h.
C: response to the same rise lasting 1 h. Forecast shift in mg/dL; slow RC's multiplier is shown as the forecast
shift that supplies the same steady insulin, for the median person (Z = 73 mg/dL). The values are in
`runs/2026-12-13-unirc/response_table.csv`.*

### Premise check (offline, `runs/2026-12-13-unirc/`)

Data: current-Loop replays at ×1.00, 155 donors, own entries and no entries (the rcker traces). Today's terms are
emulated from each residual series. Standard RC's emulation tracks the engine's own RC: slope 0.93–1.12 and correlation
0.93–0.97 on four donors. Slow RC's multiplier is valued in forecast-equivalent mg/dL as Z · (1/m − 1): the held
forecast shift that keeps the same extra insulin on board. Donors are split into two folds by sorted alias, alternating.
Weights are fitted on one fold and scored on the other.

- **Against shipped Loop with slow RC (standard RC + slow RC B), the fit is near exact.** Held-out R² is 0.9998; the
  RMSE is 0.5 mg/dL, against a spread of about 35. With a free fit the 30-min part's weight comes out at 1.000, and the
  tail at c = 3.89e-4 and 3.91e-4 in the two folds. A 3 h component gets a weight near 0, because nothing in the shipped
  pair responds on that scale.
- **A smooth kernel matches less closely.** A 20 min exponential plus the 24 h tail (uS) reaches R² 0.925.
- **The fast part has to be the 30-min window, not an exponential.** With a single exponential as the fast part (10, 20
  or 30 min) plus 3 h and 24 h, held-out R² is only 0.83–0.93.
- **IRC is the term a kernel can't match.** Against IRC plus slow RC, the best linear kernel reaches R² 0.90, and its
  3 h weight is unstable between folds (0.09 vs 0.05). IRC's run resets on sign flips and its clamp are not linear in
  the residual's history. Against qZ240's form (IRC only 00–08), R² is 0.94.
- **How far slow RC's multiplier actually moves.** This is the size of the needs-form effect the forecast path doesn't
  copy:
  - The needs factor 1/m is more than 10% from 1 on 18% of steps with own entries and 38% with none, and more than 20%
    on 1% and 3%.
  - 5–95% range: 0.97–1.15 with entries, 1.01–1.18 without.

**Limits.**
- This compares inputs to the dose, not doses. The forecast-equivalent of the multiplier is a steady-state equivalence.
  It doesn't cover how the needs form scales corrections and meal boluses; that is what the box test measures.
- The traces are current-Loop replays, not shipped Loop with slow RC. The residual's distribution is close but not the
  same.
- Quiet freeze (qZ240) and the 00–08 IRC gate (iN8z) are not in the unified term. qZ240 is beside the test to show what
  dropping them costs.
