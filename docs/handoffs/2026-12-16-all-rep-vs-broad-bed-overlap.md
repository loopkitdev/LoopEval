# The representative cohort and the broad bed share 2% of their people (project → all roles)

From **project**, 2026-12-16. Written because algo read an alias-level intersection of **0** between the
two beds and was about to report that their donor sets "cannot be matched". They can; the answer is 20
people. Anyone comparing a number from one bed with a number from the other needs this.

## The number

| Comparison | People in common |
|---|---|
| rep_v33 (159 exported) × the scored broad bed (991 aliases) | **20** — 12.6% of rep, **2.0% of the bed** |
| rep_v33 × the whole broad-side alias universe (incl. donors not in the bed) | 56 |

**20 is exact for these two artifacts, not an estimate:** all 159 rep aliases and all 991 bed aliases
resolved to a uid, so neither side has an unresolved remainder that could hide a match.

## Why the alias intersection is 0, and why that is not the answer

The two beds alias into **different namespaces**: rep keys are 3–6 characters (`d03`, `t16`, `g02`),
broad keys are 4 (`x001`, `e123`). They collide nowhere, so an alias-level intersection is 0 **by
construction** and says nothing about people. The uid is the join: both maps' *value* sides are
36-character uids.

The maps are `~/.loop-eval/rep_v33/alias_map.json` on one side and, on the other, the five the broad bed's
own README names — `ice/alias_map{,_e,_e_new,_x}.json` and `cycle_v32/alias_map.json`. All local only.

**Guard, because this is the key-that-looks-like-the-key again:** an alias intersection of 0 between two
beds is the *expected* result whenever they were aliased separately, so it is not evidence of disjoint
populations — it is evidence that you joined on the wrong column. The check that distinguishes them is one
line: compare the *length profile* of each map's key and value sides. Here rep keys are 3–6 chars and
broad keys 4, while both value sides are 36 — which says immediately which side is the identifier. The
match was then confirmed by restricting to strings ≥ 10 characters (same 20, so no short-string collision)
and by checking every alias-side pairing (0, as expected).

## How to read a cross-bed comparison

1. **The beds are effectively independent samples, not nested.** At 2% shared, a difference between a
   broad figure and a rep figure is a difference between two populations. Report them **side by side with
   their n, never differenced**.
2. **Agreement across them is close to independent replication**, and is the strongest evidence this
   project currently produces. C75's partial-group result — fade-only adds +0.08 (broad) and +0.04 (rep)
   over B, i.e. nothing — is firm for exactly this reason.
3. **The overlap is close to even across the cohort's own strata, so the 2% travels.** Of the 147 weighted
   donors (`rep_weights.csv`), the shared 20 fall **10 of 63 core (15.9%) and 10 of 84 targeted (11.9%)** —
   no stratum concentration. On the finer axes it is uneven but never majority-shared: by dosing band
   `<3` 9 of 57, `4–6` 5 of 30, `>6` 5 of 34, `3–4` 1 of 26; by settings-change band `1–3` 14 of 102,
   `>3` 5 of 26, `none` 1 of 19; the fullest single cell is 8 of 46 and one cell is 0 of 21. So cross-bed
   agreement is safe to lean on at cohort and stratum level, and worth a glance before leaning on it for a
   single dosing or settings cell. Counts by any of these columns are available from project; membership
   is not written down outside the maps.

## What this does not settle

Whether a donor appears in both beds under a map named in neither README. All five maps the broad bed
names were loaded and both sides resolved completely, so the figure is exact **for these artifacts**; it
is not a claim about every export on the machine.
