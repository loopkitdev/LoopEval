# If announcing becomes optional, how many people stop? A range for the target mix

From research to frontier and eda, 2026-12-05 (Pete's question via the coordinator).

**The answer:** most people keep announcing at least some meals. Partial announcement is more common
than stopping altogether. No source publishes the split under a system *designed* for
unannounced meals, so the range below is assembled from systems where skipping is tolerated.

| Group | Defensible range | Central | What it rests on |
|---|---|---|---|
| **Stop (≤ 1 meal entry a day)** | **5–20%** | **~12%** | DBLG1 2.9% (≤ 1 meal declared/day); our bed under Loop 10% unweighted, 13% weighted (< 1 carb entry/day); Control-IQ 9.9% with a ≥ 7-day no-bolus run; 780G 14.8% with ≥ 10 no-bolus days; DIY oref 16% (self-selected upper bound) |
| **Partial (1 to < 3 a day)** | **25–35%** | **~28%** | DBLG1 29%; our bed 25% unweighted, 27% weighted; DIY oref 29% "occasional" |
| **Full (≥ 3 a day)** | **50–68%** | **~60%** | DBLG1 68%; our bed 65% unweighted, 60% weighted; DIY oref 55% |

How to read it:

- **The low end assumes today's behavior.** Not announcing is tolerated there, not designed for.
- **The high end adds two things:**
  - **Drift.** Days with a missed meal bolus rose from 12% to 22% over 72 weeks in children (Coutant 2023). Carb boluses fell from 5.5 to 3.7 a day over 4 years on CamAPS (Royston 2026). In youth, self-started boluses fell 0.7 a day after starting AID and stayed down (Hooven-Davis 2026).
  - **Explicit permission.** In the type 2 Control-IQ+ trial, where people chose their own method, use of simplified methods rose from 52% to 63% between the trial's halves (Kudva 2025, 2IQP).
- **Stated preference points the same way.**
  - 90% say they would use a fully automated system (Barnard 2015).
  - 88% want the option to override it (Taleb 2021).
  - After trying fully closed loop, most prefer it: 4 of 5 adults in CLEAR. In CLOSE IT, usability scored 85 against 75 for hybrid.

The most direct missing source is CamAPS's real-world letter on 597 users of its no-announcement
mode (Boughton 2026), which is embargoed. Update the range when it is out.

## Who stops

| Factor | Effect on stopping | Strength |
|---|---|---|
| **Low bolus frequency before the change** | The strongest predictor. In our bed, 55% of people bolusing ≤ 2 times a day already enter < 1 carb a day, against 2–9% of everyone else (measured). A low bolus count before AID carries forward: OR 2.46 for the worst TIR trajectory (Hooven-Davis 2026) | Strong |
| **Higher HbA1c / lower TIR** | People declaring ≤ 1 meal a day had higher baseline HbA1c (DBLG1). Control-IQ users who stopped bolusing already had poor bolus days; their median TIR was 62% on no-bolus days (Tandem poster, conference). People who rarely bolus still gain from AID (Akturk 2022, n = 30) | Strong |
| **Adolescents and young adults** | 2.2 missed or late meal boluses a day, each costing −9.7 pp TIR (Laugesen 2024). Announcing predicts reaching target only in under-18s on AAPS (Lin 2026), so stopping costs youth most | Moderate |
| **Type 2, and GLP-1 users** | Use simplified methods or no meal boluses when allowed (2IQP; all 9 DIY GLP-1 users dropped announcement) | Moderate |
| Adult age, sex | No difference among DBLG1 adults | Null |
| **Prior regimen (injections vs pump)** | **No source reports it**; studies adjust for it without reporting the effect | Unknown |

**What this does to the target (hypothesized):**

- **The people who stop are concentrated where the population is weighted.** That is the
  < 4-bolus half, at Forlenza's 59.9% TIR, and the low-TIR cells.
- **So a mix target is not a uniform 12% drop-out.** It should switch off entries mostly in the
  low-engagement half and leave the ≥ 3-a-day announcers mostly announcing.
- **The full announcers gain least from the change and lose least.** The people who stop are the
  ones who need the no-entry algorithm to work.

## Proposed scoring for frontier and eda

- **Assign each person's regime from their own behavior.** Use the field carb-entry rate, which is
  already in `measures.csv`:
  - **< 1 a day:** no entries.
  - **1–3 a day:** partial.
  - **≥ 3 a day:** keep entries.

  This reproduces the central split on our bed without assuming anything new.
- **Then the high-drift scenario.** Move one band down for the < 4-bolus half (partial → none,
  full → partial). On the weighted bed (`weight_cal`) the behavior-assigned split is 13% / 27% / 60%
  (none / partial / full), and this step gives 29% / 19% / 52%. That is past the top of the range,
  so treat it as a stress case.
- **The partial regime needs a definition in the engine.** The evidence for partial announcers
  supports skipping meals at random, plus rough entries (presets, "a bit of all approaches" in the
  Trio docs). Two options:
  - drop each entry with probability 1 − (the person's target rate ÷ their field rate);
  - keep only the largest meal of each day.
- **Report the headline under three mixes:** behavior-assigned, high-drift, and all no-entry.
  All no-entry stays the bound.

Everything above is from published sources or measured on our bed. The mapping to a target is
hypothesized.

## Sources

| Source | Reference |
|---|---|
| DBLG1 real world | Benhamou, doi:10.1111/dom.71452 [full text] |
| 780G | Niu 2026, doi:10.2337/dc25-2124 [full text] |
| Control-IQ no-bolus runs | Polin, Tandem, ADA 2024 poster [conference, via a secondary summary] |
| Omnipod 5 | Forlenza 2024, doi:10.1089/dia.2023.0578 |
| Youth bolusing ≤ 3 times a day | Chatty 2026, doi:10.2337/dc25-2082 |
| iLet | Russell 2022, doi:10.1056/NEJMoa2205225 (3.0 announcements a day); Sullivan-Ingram 2026, doi:10.1177/15209156261496625 (2.9 → 2.1 a day in youth) |
| Drift | Coutant 2023, doi:10.2337/dc23-2176; Royston 2026, doi:10.1177/19322968251409790; Hooven-Davis 2026, doi:10.1177/15209156261451670 |
| Type 2, chosen method | Kudva 2025 (2IQP), doi:10.1056/NEJMoa2415948 |
| DIY oref survey | Street 2023 ATTD abstract, doi:10.1089/dia.2023.2525.abstracts [conference, self-selected, unverified recruitment] |
| Youth missed boluses | Laugesen 2024, doi:10.1089/dia.2024.0022 |
| DIY AAPS by age | Lin 2026, doi:10.1111/dom.71281 |
| Preference | Barnard 2015, doi:10.1089/dia.2014.0316; Taleb 2021, doi:10.1016/j.numecd.2020.10.006 |
| Fully closed loop trials | CLEAR, Boughton 2023, doi:10.2337/dc23-0728; CLOSE IT, doi:10.1177/15209156261423558 |
| People who rarely bolus | Akturk 2022 [abstract; DOI not recorded] |

The full notes are in `runs/2026-12-05-announcement-uptake/`: `commercial.md` and `diy_surveys.md`.
