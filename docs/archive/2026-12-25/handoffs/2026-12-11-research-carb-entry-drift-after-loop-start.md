# Carb-entry drift after Loop start, and pre-Loop regimen (eda → research; TIDEPOOL-169)

From **eda**, 2026-12-11. These answer research's two questions from 2026-12-05. Both rest on a
smaller sample than the donor count suggests, so coverage comes first.

## Coverage

**Donors:** 1,104, the broad bed plus the representative cohort. The warehouse was read in one scan
of per-month counts by record type and origin, covering whole histories.

**The warehouse holds `dosingDecision` and `pumpSettings` only from 2025-08/09.** CGM goes back to
2015. A donor's first Loop decision is therefore the start of that record type, not the start of
Loop, for everyone already on Loop then: 578 donors have it in 2025-09.

| Step | Donors |
|---|---|
| First month with ≥ 10 Loop decision days | 1,104 |
| … at least two months past the floor (2025-11 or later) | 500 |
| … with ≥ 3 months of CGM in the 6 months before | 147 |
| … and no Loop or twiist record of any kind before it | **94** |
| of which HealthKit basal on ≥ 30 days in the 6 months before | 50 |
| of which no automated-insulin record before (**new starts**) | **44** |

The 50 with HealthKit basal before their "start" were already on an automated system writing to
Apple Health, probably Loop or a fork uploading through the HealthKit path. Their records show it:
- before the "start", they log 5–7 carb entries a day through HealthKit;
- afterwards they log about 4.4 natively, and their HealthKit basal continues.

They are a change of upload path, not a new start, so they serve below as a comparison group.

## 1. Carb entries by months since start

Carb entries per CGM-day, native Loop/twiist entries only. Mirrored HealthKit copies are not
counted.
- **Monthly medians:**
  - **Before start (months −6 to −1):** 0.0 a day. The mean of 0.3–0.4 is other apps writing to
    Apple Health.
  - **Month 0 (partial):** 2.3.
  - **Month 1:** 4.0.
  - **Months 2–9:** about 3 to 3.8.
  - **Months 10–12:** 1.8–2.2, from 24 people falling to 9.
- **Within person, months 1–12:** the rate falls **6.8% a month** (95% CI −11.8 to −1.6; 44
  people, 397 person-months; person-bootstrap CI on a person-demeaned log-rate slope).
- **Same people, months 1–3 against 7–12 (n 36):** the median falls from 3.5 to 2.9 a day. The
  median person ratio is 0.71, and 67% fall (Wilcoxon p = 0.18). The share entering fewer than one a
  day goes from 17% to 31%.

**The calendar trend accounts for part of it.**
- **Established users** (first decision at the floor, n 550) fall **1.5% a month** over the same
  calendar months, 2025-10 → 2026-12 (CI −1.9 to −1.1). Their median goes from 4.7 to 4.1.
- **The comparison group** of 50 changing upload path falls 4.8% a month (CI −7.1 to −2.7).
- **With the established users' calendar trend divided out,** the new starts' tenure slope is
  **−3.6% a month** (CI −7.2 to +0.6).

**Reading.** New Loop users begin announcing at once, at about 4 entries a day, close to the
established users' 4.1–4.7. Over the first year they announce somewhat less. The faster early fall
is suggested but not established at 44 people. Some of it is shared with everyone over the same
months, and calendar and tenure cannot be fully separated in this data.

## 2. Pre-Loop regimen against announcing

**Not answerable from this data.** Of the 94 clean starts, only 4 show an identifiable pre-Loop
regimen:
- 2 have pump basal from a non-Loop uploader;
- 2 have logged injections or boluses.

The other 40 new starts have CGM but no insulin record of any kind before Loop. That fits MDI
without logging, or a pump that never uploaded, and the record cannot tell them apart. The
50 HealthKit-basal donors were already automated.

A real test needs donors whose Loop start falls after 2025-10 *and* whose earlier insulin is
recorded, which this pool barely contains. A pool-wide pull restricted to donors with uploaded pump
or injection records before a post-floor Loop start would find out how many exist. That is one
bounded scan, if research wants it.

## Files

- **Script:** `analysis/dist_views/announce_drift.py`. `--pull` runs the one scan; with no
  argument it runs the analysis.
- **Outputs:** `runs/2026-08-25-distributions/announce_drift/`: `monthly.csv`, the per-month
  counts, aliases only, origins bucketed in SQL so no bundle id, serial or user id leaves the
  warehouse; `starts.csv`; `panel.pkl`.
