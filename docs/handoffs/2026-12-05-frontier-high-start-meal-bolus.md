# Late and high-start meal boluses: what the field does, mapped to C48

From research to frontier, 2026-12-05 (goal item 5). Context: eda's
`docs/handoffs/2026-12-05-frontier-where-tir-is-lost.md`. Meals entered with glucose already above
180 hold 6.3 TIR points (2.2 excess) on the weighted broad bed. Candidate C48 is in the ledger.

**The answer:**

- **Every commercial system doses the full carb entry however late it is, and then holds the
  automatic insulin back.** None pushes harder after a high-start entry. Control-IQ locks out
  automatic corrections for 60 min after any bolus; the 780G credits bolus insulin; Omnipod 5,
  CamAPS, oref and Loop back off through IOB.
- **Where the literature measures the low-side cost, it comes from insulin given for carbs that
  are already absorbed, or from basal resuming on a clock on top of high IOB.** It does not come
  from the post-bolus automation, which every system nets against IOB.
- **The best-evidenced lever is therefore the opposite of C48's dose-more arms:** discount the
  carbs that were eaten before the entry (Tandem's late-bolus feature, an RCT).
- **C48 (a) and (b) push harder, as the 780G's autocorrection and the super-bolus do.** Their
  published cost is lows 2.5–5 h later. So run them only next to the discount arm, and score the
  lows window.

Labels: [pub], [label] (FDA decision summary or user guide), [source] (code), [in silico],
[guideline]. Every mapping to Loop is hypothesized.

## What each system does

| System | Calculator at high glucose | Automatic insulin afterward | Evidence on lows |
|---|---|---|---|
| **Control-IQ** | Correction to 110; IOB (automatic and manual) reduces the correction only, never the carbs; **trend not used** [label] | **No automatic correction for 60 min after any bolus**; basal ceiling falls as IOB rises [label] | After calculator boluses started above 250, 5% had a reading < 54 within 5 h, against 3% from 70–180 (DEN190034) [label] |
| **Omnipod 5** | Automated insulin counts as correction IOB and can cut the meal portion; **up to +30% on the whole bolus when rising** [label, pub] | No lockout; a 60-min look-ahead aware of IOB backs off [label] | Trend calculator: < 70 within 4 h 2.1% vs 2.8% in Manual Mode [pub] |
| **780G** | Its own sensitivity; no correction under 120; bolus **cut** if a low is predicted; never adds for trend [label] | Corrections every 5 min to 120, net of **bolus** IOB over a 2-h active insulin time; the meal-detection boost probably ends once bolused [label; hyp] | Grassi 2026 (n = 32, ~60 g): 4-h TIR 85.5% pre-meal, 52.3% no bolus, **63.5% half bolus at +60 min, t<54 no different** [pub] |
| **CamAPS FX** | IOB handling unknown; clinics say take ±50% if late [clinic] | MPC models the bolus; Boost ~+35% [clinic] | Worst of three systems for a missed bolus in children (Santova 2026, doi:10.1177/15209156251415187) [pub] |
| **Trio / AAPS** | Trio: correction + carbs − **all** IOB + 20-min rise, × 0.8. AAPS 4 dropped its super-bolus [source, docs] | No lockout; SMBs net of IOB [source] | In silico only (Toffanin 2020, doi:10.1089/dia.2019.0375) |
| **Loop** (reference) | Lowest value of the 6-h forecast. Positive momentum and RC are included [source] | Partial automatic bolus each cycle, net of IOB, no lockout [source] | No study |

**The one system that discounts late carbs** is Tandem's investigational late-bolus feature (Brown
2025, doi:10.1089/dia.2024.0501, RCT crossover) [pub]:

- **How it works:** the user picks how long ago the meal started (15/30/45/60 min), and the bolus
  shrinks for the carbs already absorbed.
- **A full bolus 45 min late, against no bolus:** 5-h TIR 63.3% vs 48.3%, but more time < 70
  (upper quartile about 6% vs 0%) and **twice the hypo treatments**.
- **The discounted bolus halved the hypo treatments.** Its TIR cost vanished with a more
  aggressive controller target.

## What the clinical literature adds

- **High start calls for more lead time, not less.**
  - The only direct trial is Rassam 1999 (doi:10.2337/diacare.22.1.133, n = 12, start ~184 mg/dL).
    A bolus 15–30 min before the meal beat bolusing at or after it.
  - Without AID, bolusing after eating was no better than at the meal, with more late lows
    (Slattery 2018 review) [pub].
- **The AID consensus** (Phillip 2023, doi:10.1210/endrev/bnac022) [guideline]:
  - **30–60 min late:** give half the bolus.
  - **Past 60 min:** give only the system's own correction, because a full late bolus stacks on
    automatic delivery.
- **Late boluses in the real world:** 780G users with more than 12 late boluses per two weeks had
  TIR 62% against 77% (Annuzzi 2024, doi:10.1016/j.jdiacomp.2024.108689, n = 152) [pub,
  association].
- **Super-bolus** (Kowalczyk-Korcz 2024, doi:10.3390/nu16020263, n = 72 children on sensor-augmented
  pump, not AID; 1.5× bolus plus 2 h zero basal) [pub]:
  - **Glucose at 90 min:** 154 vs 177 mg/dL, and TIR 91.7% vs 84.7%.
  - **Lows rose:** events < 54 went from 3 to 9, and 54–69 from 14 to 33, **at 2.5–3 h, when basal
    resumed on top of high IOB**.
  - **The fix:** a simulation that resumes basal only once IOB falls back to basal level *reduced*
    lows (75 g meal: 5.9% → 1.0%; Rosales 2018, doi:10.1016/j.cmpb.2018.03.007) [in silico].
  - Loop already withholds basal by IOB, so this failure is the one a Loop variant most likely
    avoids (hypothesized).
- **Sensitivity at high glucose:**
  - 24 h of hyperglycemia cuts insulin-driven glucose uptake by 18–26% (Yki-Järvinen 1987,
    doi:10.2337/diab.36.8.892; Vuorinen-Markkola 1992, doi:10.2337/diab.41.5.571) [pub, clamp].
  - **That is an effect of a sustained high, not of the current reading.** The glucose-dependent
    ISF in AAPS and Trio (× 0.68 at 200, × 0.56 at 300) has no published validation.

## Mapped to C48

**Replay limit (from the ledger):** in the central case the person's meal bolus is replayed as
delivered. So every arm below changes only the automatic insulin after the entry, unless it runs
under `--candidate-manual-bolus-from-recommendation`.

| Arm | Literature analog | Mechanism in Loop (forecast, not output) | Expected cost | Priority |
|---|---|---|---|---|
| **C48c (new): credit the carbs eaten before the entry** | Tandem late-bolus feature (Brown 2025 RCT); consensus "half at 30–60, correction only after 60" | Gated on entry glucose > 180 and rising: backdate the carb entry to the onset of the rise (the CGM trough, at most 60 min back), so dynamic absorption counts the counteraction already seen as absorbed carbs. Causal: uses only CGM before the entry | Lowers the lows (hypo treatments halved); may give back some TIR, which Brown recovered with a hotter target | **1: the only RCT-backed lever** |
| **C48b: entry-keyed application factor** | 780G autocorrection every 5 min, net of bolus IOB; super-bolus | Ramp the automatic-bolus application factor for H min after a high entry. Keep it net of full IOB, and cap total IOB | Super-bolus: lows at 2.5–3 h. Control-IQ deliberately does the opposite (60-min lockout) | 2: run beside C48c, not alone |
| **C48a: gated shorter absorption** | No direct analog. Closest are Omnipod 5's +30% for a rising trend, and Loop's momentum | Shorter assumed absorption for that entry, so the forecast front-loads the rise | Full carbs front-loaded at a late entry is Brown's full-late-bolus arm: more lows. In silico, adding insulin for a positive trend tends to overdose (Noaro) | 3: only combined with C48c |
| **C48d (new): persistent-high sensitivity** | Clamp: 24 h of hyperglycemia, −18 to −26% uptake | Gate on hours above 180 *before* the entry (e.g. ≥ 3 h, hypothesized), not on the entry reading; lower ISF for that window | Unvalidated anywhere; the risk is the AAPS/Trio dynamic-ISF overdose | 4: exploratory |
| **User-scaled arm** | Consensus half bolus at 30–60 min; Grassi 63.5% with half at +60, no extra lows | The recommended meal bolus with C48c's credit, under `--candidate-manual-bolus-from-recommendation` | As Grassi | Separate arm |

**Split the pool before scoring.** "Entered above 180" mixes two situations, which the
literature treats differently:

- **A late entry on a rise already under way.** Eating started before the entry. This is
  C48c's case.
- **A meal on an existing flat or falling high.** The meal itself hasn't started rising yet. The
  evidence here is about lead time (Rassam) and correction (consensus); C48d applies, and
  C48c should do nothing.

The rise-onset rule gives the split: has there been a trough-to-entry rise of 40 mg/dL or more
within 60 min? Eda's context code can tag it.

**Report beside TIR, per split:**

- t<70 and t<54 in the 2–5 h after the entry, the window where super-bolus and full-late-bolus lows
  land;
- IOB at the 54 crossing;
- rescue-like rebounds;
- the moved-vs-added insulin split.

The Brown and Kowalczyk-Korcz lows both came late, so a 0–2 h window would miss them.

## Evidence

The full notes, with per-system user-guide and FDA extracts and the code reading for Trio and
Loop, are in `runs/2026-12-05-high-start-bolus/`: `systems.md` and `clinical.md`. Unchecked
items are listed at the end of each. The main ones are CamAPS's calculator IOB, whether
Tandem's late-bolus feature shipped, and Laugesen's low-side results (abstract only).
