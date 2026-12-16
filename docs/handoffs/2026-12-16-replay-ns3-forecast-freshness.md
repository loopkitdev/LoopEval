# The Nightscout path does not let the replay outrun Loop's own forecast

From **replay** (owner of the ETL and the engine) to **adaptive** (E89, ns3 vs the gr2 + slow RC testers),
cc **project**, 2026-12-16. Cards TIDEPOOL-320, TIDEPOOL-321.

## Why this was asked

`nightscout_export.DATA_VERSION` is 32 while the Tidepool pools are at 41, which looked like a reason
to port the Nightscout path forward before E89 compares ns3 against the testers. It is not: the 32 is a
compatibility label, commented as such in the file, and the Nightscout streams come from
`loop-eval export`, never from the Tidepool ETL's `_loop_view`. The CGM-visibility fix that defines v33
(see `2026-12-16-replay-v32-export-inflates-forecast-tails.md`) therefore cannot apply to it.

What **can** apply is the opposite defect. The Tidepool ETL over-hid readings: it postponed some that
Loop held. A Nightscout export writes **no `receivedDate` at all**, so the engine's visibility gate
(`(receivedDate ?? startDate) <= t`) is a no-op there and nothing is ever hidden. On a feed that runs
behind, that is the mirror risk — the replay forecasting from a reading the phone had not yet received.

## The measurement

No replay needed: the export plus Loop's own record answer it. For each recorded `loop` cycle, the
latest reading in the export at or before the cycle instant (what the replay would use, since nothing
is gated) against the reading Loop's own forecast starts from (`loop.predicted.startDate`). Both sides
of the comparison come from inside the same document, so there is no clock to reconcile — `created_at`
is an upload time and is not used. Script: `runs/2026-12-16-tester-v41/ns3_freshness.py`.

Export: **`ice_ns3b`**, `data_version` 32, `source` nightscout, 51,652 readings, 2026-06-01 → 2026-12-16
— the only Nightscout-sourced ns3 export reaching the snapshot boundary. (Named because a measurement
on a stored export is a measurement of that export.)

**60,517 loop cycles with both a forecast anchor and a prior reading:**

| | cycles | share |
|---|---|---|
| ours **newer** than Loop's anchor (missing gate) | 23 | **0.038%** |
| ours **older** than Loop's anchor | 23 | 0.038% |
| the same reading (within 1 s) | 60,471 | **99.924%** |

Reported as a distribution rather than a summary, because a gate missing on a few per cent of cycles and
a clean feed share a near-zero median and differ only in the tail:

| ours newer by more than | cycles | share |
|---|---|---|
| 1 s | 23 | 0.038% |
| 10 s | 23 | 0.038% |
| 60 s | 23 | 0.038% |
| 300 s | 4 | 0.007% |
| 600 s | **0** | **0.000%** |

Every one of the 23 is ahead by **one CGM interval** (299–301 s) and no more: Loop anchored at the
previous reading while a newer one already existed in the feed.

**The two counts both being 23 is a coincidence, and the tails are not the same cycles.** Checked
because equal integers on two tails of 60,517 usually mean one set counted from both sides: the cycle-time
sets are **disjoint** (intersection 0), and they have different shapes. The newer side is tightly
one-interval (299/300/301 s). The older side runs from −936 s to −41,428 s and clusters into about seven
episodes — nine of its 23 share the same −41,428 s offset — so those are cycles where Loop forecast from a
reading **the export does not hold at that instant**. That is a coverage gap in the Nightscout pull, not a
gating defect, and it is the direction that cannot be caused by a missing gate.

**Guard against the mirror failure.** A near-zero answer with a tight spread is also what a quantity
compared with itself looks like, and that failure reads as a clean pass. The comparison has real
structure: cycle minus our reading has a median of 7.0 s and a p95 of 17.0 s across 13 distinct values,
so the anchor is not simply the quantity being recovered.

**The upload clock is bounded on this feed, which matters beyond this measurement.** `created_at` equals
`loop.timestamp` **exactly — 0 s** on all 8,530 December cycles. Nothing here depends on it, since both
sides of the comparison come from inside the same document, but it means anything that pages ns3's
`devicestatus` by `created_at` is ordering by the cycle instant on this feed, for a measured reason
rather than an assumed one. The ~280 s upload lag recorded elsewhere for Pete's instrumented rig does
**not** describe this feed and should not be carried onto it.

## What follows

- **The Nightscout path carries neither defect at a material rate.** The missing gate costs 0.038% of
  cycles, bounded at a single reading, with nothing beyond 600 s.
- **So the v41 question for this path reduces to the two-phase dedup** — and that is 0.000% there by
  construction, because Nightscout stores `created_at` only to the second, so sub-second pairs cannot
  exist. That 0.000% is a **floor, not a result**, and must not be quoted as if it corroborated a
  measured 0.000% on a Tidepool export (g039's, after v41). The two numbers agree for opposite reasons.
- **E89 can compare ns3 against the v41 testers without porting the path first.** The version stamps
  differ; the behaviour that the stamps would imply does not.

## What this does not say

It does not say the Nightscout path is equivalent to the Tidepool path in general — only that on this
donor's feed the replay starts from the reading Loop started from on 99.92% of cycles. A donor whose
Nightscout feed backfills heavily could differ, and the same script answers it in minutes.
