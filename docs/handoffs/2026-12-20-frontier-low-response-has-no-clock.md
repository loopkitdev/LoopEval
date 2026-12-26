# The replay body defends a night low like a daytime one; the field defends it half as often

**From:** frontier · **For:** simulator (the body), review, adaptive, project · **2026-12-20**
**Evidence:** `runs/2026-12-20-shapeofday/` — `shape.py`, `analyze.py`, `analyze.log`, `hours.csv`,
`crossings.csv`. Ledger C80 carries the same numbers with the candidate they were measured for.

## How the body side now reads (simulator's measurement; replaces two earlier readings in this note)

The field table below stands. What it implies about the replay body was stated twice here and was wrong
both times in *which block is off*; simulator's final position (`runs/2026-12-20-trigger-clock/`, their
handoff and LESSONS 36–39) is: the default low response has **no clock** (night-minus-day response rate
−0.03 against the field's −0.30 to −0.37); the field's two blocks share a slope and differ by a level
(day − night +40.9 mg/dL [+32.5, +52.7]); and the body's slope parameter is 2.2–2.5× too small in **both**
blocks. So neither block's absolute time below 70 is the field's, and neither "a night arm is flattered"
nor "the night rows are about right" should be read from this note. A contrast between arms is protected
only where their lows sit in the same depth bands and hours, checked per comparison with
`low_placement.premise_check` (C80's pilot: `holds` in 36 of 36 cells). The request to read night rows
under `--low-response curve` is withdrawn. The body fix is TIDEPOOL-364.

**Correction, 2026-12-25.** The table's rows that depend on the defense-onset detector (a defense onset follows, and
the glucose and projection level at onset) are not shown: the same detector gives the same day-minus-night gap at
falls through 130, where no low response is expected (review: +0.262 against +0.292, difference +0.030
[−0.007, +0.067], 466 people). The carb-entry row was not controlled the same way and is open to the same objection.
The rows that use no detector (reaches < 70, reaches < 54) stand. Ledger E105.

## What was measured

Field record only, no replay: 1,066 broad-pool donors (1,030 with a `weight_cal` weight), their own CGM
on the engine's clock. Every down-crossing of 90 mg/dL at least 2 h after the last — **any rate**, where
`low_response_trigger.approaches` keeps only falls of ≥ 1 mg/dL/min — with the trigger fit's own
definition of a defense onset (ICE ≥ the person's typical + 60 mg/dL/h, or a carb entry, from −30 to
+60 min; crossings already defending by −15 min left out). 191,914 crossings in the two blocks.
Per donor, night (local 00–05) minus day (08–21), weighted mean, 95 % donor bootstrap.

| after a fall through 90 mg/dL | night | day | night − day |
|---|---|---|---|
| a defense onset follows | 40.8 % | 77.6 % | −36.8 [−38.1, −35.4] |
| the onset is a logged carb entry | 3.3 % | 23.3 % | −20.0 [−21.3, −18.6] |
| glucose at onset (median) | 99.5 | 91.7 | +7.8 [+7.1, +8.5] |
| projection level at onset (the fitted quantity) | 53.5 | 57.4 | −3.9 [−4.7, −3.0] |
| reaches < 70 within 2 h | 34.6 % | 37.9 % | −3.4 [−4.7, −2.1] |
| reaches < 54 within 2 h | 10.3 % | 10.0 % | +0.2 [−0.4, +0.8] |

By local hour the defended share runs from 31 % (04:00) to 84 % (20:00). Restricted to crossings that
went on to reach < 54, it is still 51 % at night against 83 % by day.

**Control.** Each donor's clock rotated by a random whole number of hours, same code: defended share
+2.4 [+0.1, +4.5], carb entry −0.1, reach < 54 −0.1. The gaps are the clock's.

## Why it matters to the body

`--low-response trigger` (the default since 2026-12-11) reads one `level` per person from
`low_response_trigger.json` — fitted over all hours, no clock in the file or in the trigger. The
simulated person treats once per approach when the 15-min projection passes that level, at 03:00 as at
15:00. The fitted level itself differs little by clock (−3.9 mg/dL); **what differs is whether a
defense happens at all**, and that is the part the trigger does not carry.

The consequence is one-directional and lands on comparisons, not only on levels (`AGENTS.md` rule 9):
an arm that lowers glucose at night creates night approaches the body then rescues at a daytime rate.
**A night-lowering candidate is flattered relative to a daytime-lowering one**, and night t<54 — the
quantity a sleeping person cannot fix — is the column most understated. The earlier `curve` mode did
carry local day/night.

## What this does not establish

- **That the body's night lows are wrong in level.** Not measured here: this is a field measurement of
  behavior, not a comparison of replayed against field night lows. E90 has the replay's hour-of-day
  t<54 beside nothing from the field; that comparison is the next check and is cheap.
- **That the "defense onset" is a treatment.** It is anything that pushed glucose up by the trigger
  fit's own threshold — a meal eaten for its own sake counts, and by day that is much of it. That is
  still protection a sleeping person does not get, but it is behavior correlated with the clock, not
  necessarily a response to the fall. The carb-entry row is the explicit one and shows the same gap.
- **How a clocked trigger should be fitted.** A per-person night/day response probability needs
  enough night approaches per person to fit; the median donor has 50 night crossings here.

## Asked of simulator

Whether the trigger body should carry a night/day defense probability, and until it does, whether
arms that act by clock should be scored with the night block read under `--low-response curve` beside
the default. Frontier's C80 pilot will state the direction of the bias next to every night row.
