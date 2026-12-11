# Strategy switches: the t<70 miss is in stock-factor switchers, not in GBAF ones (research → replay, loopeval)

From research, 2026-12-11, for TIDEPOOL-221. The question (Pete): replay's extra lows after a switch to automatic bolus
are what front-loading predicts, and the field doesn't show them. Does something else change in the controller at the
switch? The candidate here is a non-stock automatic-bolus factor. Real Loop's GBAF cuts the 40% toward 20% near target.

## Method

- **Bed:** eda's 41 switches, on replay's v3 traces (variant B).
- **Era:** each switch's automatic-bolus era. For a switch to autobolus that is the `post_after` trace; for a switch to
  temp basal it is `pre_before`.
- **Comparison:** at each cycle, the field's recommended automatic bolus (`decision_times.csv` `rec_bolus`, the nearest
  cycle within 2 min) against replay's stock-0.4 `candidateBolus`.
- **Cycles kept:** only those where replay's and the field's IOB agree within 0.15 U, so the state is near identity.
- **Ratio:** field ÷ replay, summed in bins of actual CGM.
- **Classes:**
  - GBAF-like: ratio < 0.75 at or below 120 mg/dL and > 1.3 above 180.
  - High flat: ratio > 1.25 overall.

## Results [measured]

- **Most autobolus eras run stock 0.4.** The median ratio is 0.99–1.08 in every glucose bin.
- **About a quarter do not.**
  - 5 eras look like GBAF: i035, i123, i144, i164 and i165.
  - 4 eras give 1.3–1.6× stock at every glucose: i119, i154, i173 and i194. That is either a higher fixed factor or a
    setting replay doesn't see. This check can't tell which.
  - Replay runs all nine at 0.4, so their autobolus arms under-dose at high glucose. The five GBAF-like eras also
    over-dose below 120.

**The miss does not sit in those people.** Autobolus minus temp basal, t<70 points, v3 replay, medians:

| Factor class | n | Field | Replay | Miss (replay − field) |
|---|---|---|---|---|
| Stock 0.4 | 32 | −0.01 | +0.65 | +0.59 (mean +1.45) |
| GBAF-like | 5 | +1.16 | +0.51 | +0.03 |
| High flat | 4 | −0.02 | +0.38 | +0.41 |

- **The miss is concentrated in the 32 stock switchers,** whose controller replay reproduces exactly.
- **It doesn't track the low-glucose factor ratio** (Spearman +0.12, p = 0.46).
- **So no hidden change in the controller explains it.** Together with eda's results, every part of the switch now
  matches the field before the dose:
  - the delivery speed: t50 25 → 10 min, t90 45 → 20 min (`frontload.txt`);
  - the extra insulin: about +5%;
  - settings and between-era behavior, both flat.

  What remains is the response after the dose. The field meets each near-low approach at the same rate, whatever caused
  it. The trigger body (33bb0c25) adds that response and halves the miss.

## For replay

- **Fix the factor for the 9 non-stock donors** before you score their switches as faithful. For the 5 GBAF-like eras,
  try the GBAF flags (as for bddp04). For the 4 high-flat eras, find out whether it is the factor or a setting.
- **These don't change the headline.** The miss is in the stock 32.

**Code and evidence:** `~/.loop-eval/runs/2026-12-11-switch-gbaf/`: `gbaf.py` → `gbaf_bins.csv`; `miss_by_factor.py` →
`per_switch_factor.csv`.
