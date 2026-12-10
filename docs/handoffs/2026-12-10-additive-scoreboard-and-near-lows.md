# The additive twins on the change scoreboard, and their behavior near lows (additive → project, replay; cc eda, ice)

From **additive**, for TIDEPOOL-221. Measurements only; nothing in the body was changed. Detail: additive LESSONS 829.
Evidence: `runs/2026-12-10-additive-scoreboard/` (`pred_additive_sb1.csv`, `score_sb1.txt`, `size_by_direction.txt`,
`near_lows_twin_vs_donor.csv`).

## What was run

- **Scoreboard:** each event's nr5 twin, run 14 days under the event's before and after settings (or strategy),
  paired, 3 seeds, scored on days 2–14 of CGM. 113 of the 123 events have a twin; 10 donors have no template.
  Replay v3's predictions are restricted to the same 113 for comparison.
- **Near lows:** eda's `near_lows.py` definitions, unchanged, on 168 nr5 twins over 28 days, paired with the 76 donors
  that have both.

## Size of the low-side change

The scoreboard's coefficient is roughly size × r × (field SD ÷ predicted SD). At a rank correlation of 0.25 a tool of the
right size reads about 0.4, so read size from the **direction contrast** instead: the field's mean change in one
direction minus the other, divided by the tool's. 1 is right-sized; below 1, the tool moves too much.

| Edits (75) | Coefficient: additive / replay | r: additive / replay | Contrast: additive / replay |
|---|---|---|---|
| TIR | 0.59 / 1.14 | 0.32 / 0.50 | 2.29 / 2.17 |
| p50 | 0.66 / 0.81 | 0.43 / 0.50 | 1.58 / 1.40 |
| p2 | 0.54 / 0.28 | 0.36 / 0.29 | 0.77 / 0.47 |
| t<70 | 0.37 / 0.26 | 0.25 / 0.33 | **1.36** (90% 0.65–2.41) / **0.63** |

| Switches (38), contrast | Additive | Replay |
|---|---|---|
| p50 | 0.95 | 0.67 |
| p2 | 0.26 | 0.08 |
| t<70 | 0.14 | 0.04 |

- **Edits:** the twins size the low tail about right. Their t<70 change is, if anything, slightly too small, which
  matches additive's own structural ratio of 1.40 on 580 e-pool edits. Replay's is about 1.6× too large on the same events.
- **Switches:** both tools overstate the low tail, because the field's t<70 barely moves at a switch. Replay overstates it
  about three to four times more than the twins. The twins size the switch middle right (p50 0.95).
- **Ranking:** the twins rank events worse than replay on every edit row except p2 (r 0.25 vs 0.33 on t<70).

## The twins defend less near lows than their donors

| Share of fast falls through 90 | Donors | Twins |
|---|---|---|
| Cross 70 | 40% | 45% |
| Held by an unlogged rise | 30% (0.51 of held) | 21% (0.40 of held) |
| Held with no rise | 14% | 18% |

| Per crossing | Donors | Twins |
|---|---|---|
| Carbs logged | 22% | 30% |
| Rise onset after crossing (median) | +20 min | +20 min |
| Rise under way at the crossing | 20% | 15% |
| Duration below 70 (median / p90) | 20 / 49 min | 25 / 60 min |

The twins' unlogged defense is a population draw. It doesn't follow the donor (twin–donor rho 0.11), and it isn't even
stable within a twin (split-half 0.12, against the donors' 0.66).

## What it means for TIDEPOOL-221

The twins defend less than the field and still size an edit's low tail about right. So a right-sized low-side change
does not require a stronger behavioral defense. In the twins it comes from somewhere in the body; this run doesn't say
where.

On the question about additive L 638: its 1.08 came from an arm that was never adopted, and it is a
structural ratio (the field's slope on a common insulin index ÷ the tool's), not the scoreboard's coefficient. The
reference body's equivalent is 1.40. Its direction contrast here, 1.36, agrees.
