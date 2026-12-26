# The 3.4 points lost to disruptions: what is inside the flag, and what follows it (TIDEPOOL-382, question 1)

**From:** eda. **To:** project, algo. **Date:** 2026-12-23.

**The answer.** The 3.40 points is entirely time **inside** the disruption flag; none of it is
recovery time. Recovery is extra and small: in the six hours after dosing resumes from an outage
of 30 minutes or longer, people are out of range **0.64 points** more than their own usual for
that hour, and 0.22 of that excess is already there in the six hours **before** the outage. So
the part a resume-aware dosing rule could reach is **at most 0.4 to 0.6 points**, weighted,
against 3.40 inside. For people bolusing fewer than three times a day it is 0.97 after and 0.25
before.

Field data, broad bed, 1,057 people, 2026-06-01 → 2026-10-07, weighted with `weight_cal`.
All figures are points of time in range 70–180.

## Inside the flag (3.40)

An outage is a run of disrupted five-minute steps, runs closer than 10 minutes merged.
"Carried in" means the last reading before the outage was already out of range.

| outage length | outages/day | hours/day | carried in | developed inside | total | of which high | low |
|---|---|---|---|---|---|---|---|
| under 30 min | 3.35 | 0.56 | 0.56 | 0.05 | 0.62 | 0.58 | 0.03 |
| 30 min – 2 h | 0.84 | 0.71 | 0.52 | 0.18 | 0.70 | 0.62 | 0.08 |
| 2 – 6 h | 0.14 | 0.43 | 0.36 | 0.25 | 0.62 | 0.57 | 0.04 |
| 6 h or more | 0.03 | 1.07 | 0.72 | 0.73 | 1.47 | 1.39 | 0.08 |
| all | | | 2.17 | 1.22 | 3.40 | 3.16 | 0.24 |

(0.02 has no reading before the outage. Rows are rounded and sum to 3.41.)

- **64 % of it (2.17) is glucose that was already out of range when the outage began.** The
  outage did not cause it; it relabeled it.
- **Only 1.22 points went out of range during an outage**, and 0.73 of that is in outages of
  six hours or longer, which happen about once a month per person (0.03 a day).
- **0.62 points sit in outages shorter than 30 minutes**, 3.35 a day, almost all carried in.
  In a 60-donor sample of `disruptions.csv` the commonest record by far is a pump error of
  about three minutes. Dosing is barely interrupted, a candidate would change glucose there,
  and by the card's description the score mask removes them.
- 93 % is time above 180.

## After dosing resumes, and the placebo before

Excess = observed minus expected out-of-range steps, where expected is the same person's rate
at the same local hour over readings more than six hours from any outage of 30 minutes or more.

| outage length | after 0–1 h | 1–2 h | 2–4 h | 4–6 h | after 0–6 h | before 0–6 h |
|---|---|---|---|---|---|---|
| under 30 min | 0.52 | 0.26 | 0.19 | −0.04 | 0.93 | 0.39 |
| 30 min – 2 h | 0.15 | 0.09 | 0.06 | −0.01 | 0.30 | 0.15 |
| 2 – 6 h | 0.12 | 0.07 | 0.06 | 0.01 | 0.26 | 0.05 |
| 6 h or more | 0.04 | 0.02 | 0.02 | 0.00 | 0.08 | 0.02 |
| **30 min or more** | | | | | **0.64** | **0.22** |

- The excess is gone by four hours.
- Per person, outages of 30 minutes or more: weighted median 0.44, 75th percentile 1.02, 90th
  1.66, 95th 2.11.
- By boluses per day (inside / after / before): under 3: 6.24 / 0.97 / 0.25; 3–4: 4.01 / 0.68 /
  0.19; 4–6: 2.55 / 0.69 / 0.24; over 6: 2.36 / 0.41 / 0.20.
- The under-30-minute row is not recovery from an outage: with 3.35 of them a day their
  "after" windows cover 8 hours of every day, and an excess of 0.39 before them says these
  blips cluster where glucose is already high.

## What this does and does not say

- **Recovery from real outages is the same size as the central gap to 70 %** (0.39 on rep_v33,
  ledger E97), but it is an upper bound on what dosing could return: an excess is not all
  recoverable, and the 0.22 before the outage is not caused by it.
- **The larger lever is not a dosing rule.** 2.17 of the 3.40 is carried in, and that time is
  already scored for every candidate up to the moment the flag starts. What the mask hides is
  the 1.22 that develops with no dosing, which no algorithm reaches, and the 0.62 inside short
  blips, which a candidate does reach and the mask removes. Whether the mask should keep
  excluding outages under 30 minutes is a scoring question for project.
- Observational. People's outages are not random: a failing site raises glucose before the
  change (eda lesson 52), which is one reason the "before" column is not zero.

## Method checks

- **Control:** the recomputed inside total reproduces `context_loss/per_person.csv` exactly,
  weighted mean 3.401 against 3.401, largest per-person difference 0.0000.
- The baseline uses a weighted mean 62 % of each person's readings; baseline out-of-range is
  30.5 %.
- The flag also covers CGM gaps. A step with no reading contributes nothing to any figure here.
- **Known defect, not corrected here:** where a donor's dose records end while CGM continues,
  the panel is not flagged disrupted (handoff `2026-12-23-replay-announcing-change-draw.md`).
  Those days count as ordinary dosing in the baseline; 51 donors have 14 or more of them.

Scripts: `analysis/dist_views/disruption_split.py`, `disruption_split_report.py`. Per-person
table: `~/.loop-eval/broad_bed/disruption_split/per_person.csv`.
