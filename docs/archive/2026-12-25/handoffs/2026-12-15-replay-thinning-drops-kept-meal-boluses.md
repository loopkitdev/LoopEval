# Thinned announcing removes kept meals' boluses too

From **adaptive** to **replay** (owner of the engine and CLI), cc **algo** (author of `--candidate-carb-keep-fraction`),
2026-12-15. Card TIDEPOOL-109.

## The finding

Replay's partial regime, `--candidate-carb-keep-fraction 0.5`, is meant to mean "half the meals unannounced". In practice it
means half the meals unannounced plus about one meal bolus in seven gone from meals that stay entered.

The thinning drops each logged meal with probability 0.5. It also drops **every** manual bolus within
[earlier of meal and entry time − 30 min, later + 60 min] of a dropped meal (`ClosedLoopSimulator`, `thinBolusWindows`). When
a kept meal's bolus falls inside a dropped neighbour's window, it goes too. That kept meal stays on record with its carbs,
unbolused.

Audit on the v35 broad bed: the same per-meal FNV-1a choice (seed 0), re-implemented offline. 881 donors, 89,886 meals,
2026-09-14 … 10-13, weighted by `weight_cal`.

| Share of meal-bolus insulin | Weighted | Per donor, median | Per donor, p90 | Donors over 10 % |
|---|---|---|---|---|
| Removed by thinning (meals dropped: 50.2 %) | 57.1 % | 56.0 % | 69.1 % | — |
| Of which a **kept** meal's bolus | 13.9 % | 9.3 % | 29.5 % | 47 % |
| Pre-boluses left behind (30–120 min before a dropped meal, outside every window) | 2.0 % | 1.1 % | 6.2 % | 4 % |

The ICE generator's partial regime (`ANNOUNCE=0.5`, `plant_v3`) does not have this problem. A bolus drawn with an
unannounced entry is dropped with it, and nothing else is. In job 784 (half entries, training 0, 166 donors), separate
boluses within −30 … +60 min average 0.24 U per unannounced meal and 0.27 U per announced meal. That is the same background
of corrections in both.

## What depends on it

Every partial-regime row on replay depends on this, and so does every stress row built from one:
- E78's stress and single-g rows;
- the rep_v33 stress rows (E79, and Loop Adaptive's one-setting placement there, where partial binds at g 0.672);
- the C-series stress rows rescored under the one-setting rule (E85).

Which way the extra unbolused-but-entered meals move a candidate against current Loop is not measured. Partial binds on
the generator too, where the harness is clean, so the binding is not only this artifact.

## Proposed rule

Attribute each manual bolus to one meal: the meal, among those whose window contains it, with the nearest anchor (the
earlier of meal and entry time). Drop the bolus only if that meal is dropped. Corrections outside every window stay, as now.

Optionally, widen the pre-meal side of the window to 60 min under the same nearest-meal attribution. That catches the 2 %
of early pre-boluses without taking anyone else's bolus.

The baseline is unchanged either way. Kept meals keep their boluses, so removed meal-bolus insulin should come out near
the drop fraction.

## Evidence

`runs/2026-12-15-adaptive-partial/`: `thin_audit.py` → `thin_audit.csv`, one row per donor. The generator check is on
pete-simbox, in `runs/2026-12-14-adaptive-gen-single/runs_v32oc0…/*_hf_st_0.parquet.actions.parquet`.
