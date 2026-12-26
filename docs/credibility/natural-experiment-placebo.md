# Matched-placebo field reference for settings edits

`natural-experiment-placebo.csv` gives, for every settings-edit event on the scoreboard, three changes over the
scoreboard's windows, [day−13, day) → [day+1, day+14):
- **field:** what the person's CGM did;
- **placebo:** the mean change over 10 matched placebo days;
- **ref:** field − placebo. This is the field reference a simulator's predicted change is scored against.

It covers the edits on two lists:
- the scoreboard's list (additive's change test, from the pooled edit screen): 658 of its 670 events;
- ice's e32 change list (`runs/2026-10-13-ice-change/edits_e.csv`), which adds 56 more.

Where the two lists date the same edit a day apart, it is one row on the scoreboard's day. The other list's event id is
kept locally as `other_eid`. 16 events are left out because a window has less than 5 days of CGM; they are listed, with
that reason, in the run's `skipped.csv`. `placebo_ref.py` can skip an event for three reasons — no export for the
alias, under 5 days of CGM in a window, no placebo candidate within ±28 days — and all 16 fall under the second,
none under the other two. **Those two zeros are structural, not screens that passed:** every asked alias has an
export, and candidates are drawn from 25,826 and 14,820 settings-free person-days.

**These are isolated edits, not edits.** The window pair spans [day−13, day+14), so an edit made less than 14 days
after the person's previous one would sit inside its own window and cannot be an event here. Over the 197
consecutive intervals in this file the minimum is **exactly 14.0 days, with none below it** (median 32, 8 at the
floor), and **349 of 517 donors contribute exactly one event**. This follows from the window pair rather than from
any screen, and it is the population every statistic built on this file describes — state it wherever those
statistics are read as being about settings changes in general.

Built by `analysis/dist_views/placebo_ref.py`, with `EXTRA_EVENTS="e32:ice:<path to ice's edits_e.csv>"`. The run is in
`runs/2026-12-14-placebo-ref/`, where `placebo_events.csv` keys the same rows by event id.

## Columns

| Column | Meaning |
|---|---|
| `eid`, `day` | **The join key.** The event id and its date. Added 2026-12-17; join on `eid` |
| `pool`, `alias`, `held_out` | As in `natural-experiment-holdout.csv` |
| `event` | The person's **scored** edits in date order, 1 = first. **Not a join key** — see below |
| `src` | Which list has the edit: `scoreboard`, `ice` or `both` |
| `pre_tir`, `pre_t70` | The edit's pre-window TIR and t<70, % |
| `n_placebo` | Placebo days averaged (always 10) |
| `{field,placebo,ref}_tir`, `_t70` | Change in TIR and time below 70, points |
| `{…}_lows` | Change in lows (≥ 3 readings < 70) per person-week |
| `{…}_b0` … `_b7` | Change in mean BG in local 3-hour bands (b0 = 00–03), mg/dL |

The metrics are the scoreboard scorer's. On additive's pilot control dates the two scorers agree exactly.

## Join on `eid`, never on the `event` ordinal

Until 2026-12-17 this file carried no event id, and the obvious substitute is wrong in a way that **looks like it
worked**. The `event` ordinal ranks the events that were **scored** — it is assigned after the 16 events with less
than 5 days of CGM are dropped — so for a person with a skipped edit, ordinal 2 here is their third edit. An outside
event list joined on (`pool`, `alias`, `event`) therefore matches every row and silently pairs some predictions with
the wrong event. Measured when eda hit it: the join succeeded on **128 of 128** events against replay's own event
table and still put a **maximum error of 11.9 points of TIR** into the reference column, moving replay's published
ΔTIR correlation from **+0.498 to +0.458**.

`eid` and `day` are now in the file for this reason; every pre-existing column is byte-identical to the 2026-12-14
publication, verified column by column against `runs/2026-12-14-placebo-ref/placebo_events.csv` (714 of 714 rows, all
numeric columns agreeing to the file's 2-decimal rounding; the `src` labels are the same three groups renamed,
365 / 293 / 56). **Anything computed off the ordinal needs re-deriving.**

## Placebo days and matching

- **Candidates:** person-days from the same pool with no material settings change anywhere in [day−13, day+14]. Material
  uses the edit screen's rule on the pumpSettings eras: basal, ISF or CR moving ≥ 10%, or target ≥ 10 mg/dL.
  That gives e32 25,826 candidate days from 468 donors and the pilot 14,820 from 198. e32 has few people who never
  edit (21), so most of its placebo days are editors' own settings-free stretches.
- **Matching, per edit:**
  - candidates within ±28 calendar days, from other people only, one day per person;
  - then the 10 nearest on pre-window TIR, pre-window t<70, and TIR over the last 4 days before the day, each scaled
    by the pool's SD.

  The matched sets agree with the edits on all three: for example, 73.6 / 3.32 / 72.2 for the e32 held-out edits
  against 73.8 / 3.20 / 72.5 for their placebos.

## What it shows (held-out people on the scoreboard list, per event then per person)

| | e32, 83 people | pilot, 15 people |
|---|---|---|
| ΔTIR field / placebo / **ref** | +2.33 / −0.43 / **+2.76** [+1.48, +4.04] | +5.27 / +1.30 / **+3.97** [−0.76, +8.48] |
| Δt<70 | −0.11 / −0.14 / **+0.03** | +0.00 / +0.13 / **−0.13** |
| Lows per person-week | −0.53 / −0.36 / **−0.17** | +0.34 / +0.21 / **+0.13** |

The brackets are 90% person-bootstrap intervals.

- **Edits are not preceded by a worse stretch than their placebos.** People who edit run the same pre-window TIR, and
  the same last-4-days TIR, as people who don't. In e32, matching moves the placebo drift by only 0.2 points against
  unmatched days (−0.43 against −0.24).
- **The TIR gain is mostly the edit's.** The exception is the low-TIR pilot people, whose placebos also rise
  (+1.3, regression toward the mean). There about a quarter of the raw gain is selection.
- **On the low side the reference is close to zero.** Matched placebos drift down a little on t<70 and on lows, much as
  the edits do, so an edit's net effect on lows is close to zero.
- **The −1.03 lows per week on pilot controls is sampling noise from one date per person.** On all settings-free days
  of those same 61 people (4,310 days), the drift is −0.20.

Subtracting the placebo barely changes who gained more than whom: per person, ref correlates 0.92–0.94 with the raw
field change. The reference mainly moves the bias column, not r.
