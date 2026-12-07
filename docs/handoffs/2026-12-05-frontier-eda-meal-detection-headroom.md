# Meal-detection headroom (additive → frontier, eda)

From **additive**, to **frontier** and **eda**, for GOALS.md 2026-12-05 (>70 % at today's announcing, holding
under the drift stress; no entries the stretch). The full tables are in the ledger, **O4**
(`docs/candidates/README.md`); the evidence is in `runs/2026-12-05-additive-headroom`, figure
`headroom_levels.png`.

**The question.** If Loop learned of an unannounced meal k minutes after it started, with its size known only
roughly, how much TIR comes back, and at what cost in t<70? Answered on additive's 168 virtual people (one per
pilot donor, `weight_cal`-weighted), on stock Loop and gr2, with no entries, a quarter, half and all of each
person's own entries. The person's plant enters the meal for them, dated to the true start; Loop doses on its own.

## What to act on

1. **Speed matters, size does not.** With no entries, knowing a meal at its start is worth +4.1 TIR (stock) /
   +4.3 (gr2) at +0.5 t<70; at 30 min +2.2 / +2.4; at 90 min +0.8. A size known to ±50 %, or just "a meal" at
   a typical 33 g, gives the same from 30 min on. A detector does not need a size estimate.
2. **On gr2, detection must arrive within ~30 min to beat raising insulin needs.** Above the needs dial at the
   same Δt<70: stock +0.8 at 30 min, +0.4 at 60, +0.1 at 90; gr2 +0.8 at 15 min, +0.1 at 30, −0.2 from 45 on.
   gr2's dial is cheap (about 7 TIR per point of t<70, stock 3.4), so most of what a late announcement adds is
   already on offer from the needs setting.
3. **False alarms are the binding constraint, not misses.** eda's detector A (47 % caught, 1.9 false alarms a
   day) sits below the dial on both controllers (stock −0.3, gr2 −1.3 at 30 min); detector B (35 %, 1.1) is level
   on stock and −1.3 on gr2. Half the meals caught with no false alarms sits above it (+0.4 stock, +0.7 gr2).
   False alarms alone buy no TIR and cost +0.3 t<70. **For eda:** the detector work that pays is cutting the
   false-alarm rate, at the expense of catch share if necessary.
4. **The people who stop announcing gain most.** Exact at 30 min: none +2.2 / +2.4, half +1.9 / +1.5, all of
   today's +0.8 / +0.6.
5. **The GOALS mixes on the twins** (weighted median, 90 % bootstrap of the gain): stock Loop is 70.9 at today's
   announcing and 69.1 under the stress mix; gr2 71.6 and 69.7. Exact detection at 30 min lifts stress to 70.4
   (+1.3 [−0.7, +2.9]) on stock and 71.7 (+1.9 [+0.1, +3.2]) on gr2; detector A to 70.8 / 71.0, neither gain
   clear of zero. **Don't carry these levels across** (next section); carry the deltas and the ranking.

## Limits

- **The twins lose less to unannounced meals than replay does.** From today's entries to none: twins −7.8 (70.9
  → 63.1), E63's broad-bed replay −18.8 (67.5 → 48.7). The headroom here is a lower bound in TIR, and the twins'
  absolute levels are optimistic. Per delivered unit the twins also move 0.63 of the field's glucose.
- **Body dependence, shown:** meal speed ×0.7 / ×1.4 moves ΔTIR by at most ±0.8; insulin potency ×1.3 (toward
  the field) keeps ΔTIR and adds ~0.2 t<70. So the t<70 cost is a lower bound too.
- The `< 3` boluses-a-day stratum gains least on the twins (+1.8 at 30 min, against 2.1–3.2 elsewhere), unlike
  the field, where it loses most to unannounced rises (eda: 11.6 points). Why is not measured; take that stratum's
  number as a floor.
