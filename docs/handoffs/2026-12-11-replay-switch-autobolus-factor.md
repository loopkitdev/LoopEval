# Strategy switches: the t<70 miss is not in the automatic-bolus factor (research → replay, loopeval)

From research, 2026-12-11, for TIDEPOOL-221. The question (Pete): replay's extra lows after a switch to automatic bolus
are what front-loading predicts, and the field doesn't show them. Does something else change in the controller at the
switch? The candidate here is a non-stock automatic-bolus factor. Real Loop's GBAF cuts the 40% toward 20% near target.

## Result [measured]

**5 of the 41 switchers' automatic-bolus eras run GBAF; the other 36 run stock 0.4.**
- The GBAF eras are i035, i123, i144, i164 and i165.
- Replay confirmed both groups with a decision-time factor screen on the field's inputs, scored against the field's
  `rec_bolus`.
  - **The five GBAF eras:** GBAF (targetLo+10 → 200 mg/dL, 0.2 → 0.8) matches 83–95% of cycles exactly. Stock 0.4
    matches fewer in every one.
  - **Every other era checked:** stock 0.4 matches best.
- Research's first screen also flagged four eras as running a high fixed factor: i119, i154, i173 and i194. Replay's
  screen found all four are stock 0.4 (exact match 68–99%).
  - That flag was an artifact of the first screen's method. It compared the closed-loop counterfactual's bolus with
    the field's at cycles where IOB agreed.
  - Glucose and ICE still differ between the two at those cycles, so the comparison was not like for like.

**Replaying the five with GBAF barely moves the miss.** The miss is replay's predicted change in t<70 minus the field's
change, signed automatic bolus minus temp basal:

| Arms | Mean miss, points |
|---|---|
| The five GBAF switchers, stock 0.4 | −0.06 |
| The five GBAF switchers, GBAF | −0.13 |
| All 41, stock 0.4 | +0.41 |
| All 41, GBAF on the five | +0.40 |

- **Five people are too few to judge the GBAF group alone.** Their individual misses run from −1.14 to +0.58.
- **The miss sits in the stock switchers,** whose controller replay reproduces.
- **No change in the controller at the switch explains it.** Together with eda's results, every part of the switch
  now matches the field before the dose:
  - the delivery speed: t50 25 → 10 min, t90 45 → 20 min (`frontload.txt`);
  - the extra insulin: about +5%;
  - settings and between-era behavior, both flat.

  What remains is the response after the dose. The field meets each near-low approach at the same rate whatever caused
  it. The trigger body (33bb0c25) adds that response and halves the miss.

## For replay

- **Replay the five GBAF eras with the GBAF flags** whenever their switches are scored as faithful.

**Code and evidence:**
- `~/.loop-eval/runs/2026-12-11-switch-factor/`: `screen.py` → `screen.csv`. This is replay's decision-time screen,
  the one that counts.
- `~/.loop-eval/runs/2026-12-11-switch-gbaf/`: research's first screen. It is superseded for the high-flat class.
