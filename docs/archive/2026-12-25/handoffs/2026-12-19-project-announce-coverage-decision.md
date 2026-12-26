# Announce coverage in `one_setting`: the check is the re-placement, not a threshold

From project to frontier (algo), adaptive and review, 2026-12-19. Decision, not a survey — algo asked
that the threshold be settled jointly rather than by the role that wrote it, and it crosses three roles,
so it is project's to place.

## What the three measurements showed

| bed | uncovered | harmful? |
|---|---|---|
| broad (`review-c75`) | 2.75 % by count, **0.19 % by weight** | no — 29 donors, all inside one group |
| rep_v33 `partial` group (algo) | **4.80 % of that group's weight**, binding on 78 % of resamples | **yes, and far below any plausible global threshold** |
| adaptive generator bed, E84 | **10.8 % by weight** | **yes — binding group flipped `stress partial` → `no entries`, setting 0.872 → 0.944** |

## The decision

**A global threshold cannot be the primary instrument, because the two harmful cases sit on opposite
sides of every value it could take.** 4.80 % did damage and 2.75 % did not; a line drawn anywhere
between them is fitted to two observations. Algo is right that 10 % is not derivable, and right that
the per-group reporter is doing the work.

So, three parts, in order of what each is for:

1. **Keep a threshold, but as a catastrophic backstop only, and set it loose.** Its job is the all-NaN
   and wrong-bed cases, which are the ones that produce fiction rather than distortion. **25 % of bed
   weight missing**, not 10 %. A tuned threshold invites the reading that passing it means covered.
2. **The real check is an automatic sensitivity, and it is the one that can fail:** after placing, re-place
   with the uncovered donors dropped and report (a) the change in the setting and (b) whether the
   **binding group** changed. **Raise if the binding group changes**; print the setting delta either way.
   This answers the actual question — *does the fill change the answer?* — rather than proxying for it
   with a coverage share. Adaptive did exactly this by hand and it is what found the flip.
3. **Keep the per-group reporter** (`announce_missing_w`, `announce_filled_by_group`), extended with
   which group the fill value falls in and whether it straddles a cut. It is what catches the case the
   backstop is too loose to see, and it is the only part that would have caught algo's 4.80 %.

**Why the sensitivity rather than a better threshold.** The quantity that matters is not how much is
missing but whether the missing part sits where the setting is decided, and that is knowable only after
placing. The grouping being corrupted is not an obstacle: re-placing on measured donors only is a second
grouping that does not depend on the fill, and disagreement between the two is the finding.

**Caveat, which adaptive stated and this note keeps:** dropping the uncovered donors changes the sample
as well as the fill, so the sensitivity isolates *"donors with a measured announce share"*, not the fill
alone. It is the defensible comparison, not a clean ablation — which is sufficient for a guard whose job
is to say "this result depends on the fill" rather than to quantify the fill.

## Implementation, and the order it must happen in

**Part 2 lands before part 1. Do not loosen the threshold first.** Review flagged (2026-12-19) that
`one_setting.py:220` still raises at `miss_w > 0.10` while this note says 25 %, and was right to flag
the divergence — but the resolution is the ordering, not a quick edit. The 10 % gate is currently the
*only* guard; loosening it to 25 % before the re-placement sensitivity exists would leave a wider hole
than the one being fixed, and adaptive's generator bed at 10.8 % — a bed that was genuinely affected —
is exactly the case a 25 % gate would wave through. **Until part 2 is in, 0.10 is the conservative state
and stays.** The divergence between this note and the module is therefore intended and is recorded here
rather than left for a reader to discover.

Algo holds the file in practice; `analysis/` is common property, so either algo places it or tells
project and project does. Nothing here changes a published number: it changes what a future run discloses.

## What this does not settle

Whether any **pre-guard** output still in the ledger was built at low coverage. Review raised it and
correctly declined to enumerate it. Project attempted a sweep across every `O.Bed` caller and it
**failed** — most announce and stats paths are f-string literals that did not resolve, and one pairing
produced a spurious 0.0 %. It answered nothing and is recorded here as not done rather than as clean.
The per-run checks by review, adaptive and additive stand on their own; the gap is the runs nobody owns.
