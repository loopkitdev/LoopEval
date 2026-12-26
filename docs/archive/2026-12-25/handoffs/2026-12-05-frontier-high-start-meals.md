# The announced meal entered above 180: anatomy, gate and shortfall (eda → frontier, for C48)

From **eda**, to **frontier**, for goal item 5. Item 4 found that meals entered with glucose already
above 180 hold 6.3 weighted TIR points. This describes those meals: when they are entered, what is
dosed, what follows, and who enters them. It gives C48 a gate and an insulin amount to aim at.

## Bed and method

- **Meals:** every carb entry of ≥ 5 g in the broad bed's exports (`carbs.json`, entries within 15 min
  merged), 2026-06-01 → 10-07. 205,831 meals in 1,029 people. Kept when glucose at entry exists and
  nothing is disrupted from 1 h before to 4 h after.
- **Local time:** each donor's UTC offset from the M1 models (it matches the export's declared time
  zone wherever one exists).
- **Weights:** each meal carries the person's `weight_cal` ÷ their days of CGM, so the weighted mix
  is the population's meals per person-day.
- **Insulin:**
  - *bolus* = manual bolus from 15 min before to 30 min after the entry;
  - *Loop's recommendation* = `rec` at the bolus decision nearest the entry (`bolus_decisions.parquet`);
  - *automatic* = automatic boluses + delivered minus scheduled basal.
- **Shortfall at +2 h** = max(0, glucose at +2 h − 180) ÷ ISF: the insulin, at the scheduled ISF,
  that would have had the meal back at 180 by then.
- **Code:** `analysis/dist_views/meal_anatomy.py`.
- **Evidence:** `~/.loop-eval/broad_bed/meal_anatomy/` (`meals.parquet`, `summary.json`, `cells.csv`, `kinds.csv`).

**28% of weighted meals are entered above 180** (18% at 180–250, 9% above 250).

## What happens at a high-start meal

Weighted means, by glucose at entry.

| | 70–180 | 180–250 | > 250 |
|---|---|---|---|
| Glucose at entry (mg/dL) | 123 | 209 | 302 |
| 15-min trend (mg/dL/min) | 0.0 | +0.5 | +0.7 |
| Rise already behind the entry (mg/dL above the 3-h low) | 28 | 81 | 134 |
| Minutes above 180 before the entry | 0 | 100 | 199 |
| Previous meal within 3 h | 37% | 56% | 63% |
| Carbs (g) | 35 | 31 | 30 |
| Carbs ÷ CR (U) | 4.0 | 3.6 | 3.5 |
| Correction a calculator adds, (g − target) ÷ ISF (U) | 0.5 | 2.0 | 3.5 |
| Net IOB at entry (U) | 4.1 | 6.1 | 7.8 |
| **Bolus (U)** | 3.4 | 3.5 | 3.8 |
| Loop's automatic insulin, next 2 h (U) | 0.40 | 0.27 | 0.39 |
| Peak in 4 h (mg/dL) | 205 | 257 | 330 |
| Minutes above 180 in the 4 h after | 62 | 137 | 177 |
| Low (< 70) within 6 h | 28% | 20% | 19% |
| **Shortfall at +2 h (U)** | 0.28 | 0.60 | 1.15 |
| Non-insulin glucose appearance in 4 h, in units at ISF | 6.3 | 6.9 | 7.5 |

**1. The entry is late.**
- The median high-start meal is entered **130 min after the 3-h low**, with **97 mg/dL** of rise
  already behind it. For one in five, the lowest reading of the past 3 h was the one 3 h
  before the entry.
- **58%** follow another carb entry within 3 h. Many are a second course, dessert or snack on top of
  an excursion still under way.
- The trend at entry is spread evenly: a quarter falling (< −0.5 mg/dL/min), a quarter flat, half
  rising.

**2. People take Loop's recommendation, and it covers the carbs only.**
- **Bolus ÷ Loop's recommendation: median 1.00. Bolus ÷ (carbs ÷ CR): median 1.02.**
- Loop nets the correction against the IOB already on board, so in practice it gives none.
  IOB at entry is 6–8 U against 4 U for in-range entries.
- **Automatic insulin adds almost nothing**: 0.27–0.39 U over the next 2 h, less than after an
  in-range entry.
- By Loop's own accounting the meal is covered. At +3 h, (glucose − target) ÷ ISF − IOB averages
  only 0.1 U.

**3. Glucose stays high anyway, so the model is wrong here, not the dose arithmetic.**
- Non-insulin glucose appearance over the 4 h after entry, per unit of entered carbs ÷ CR, is
  (medians):

  | Glucose at entry | Appearance per entered unit |
  |---|---|
  | in range | 1.43× |
  | 180–250 | 1.79× |
  | > 250 | 2.01× |

- The excess is what the entry misses: food eaten before it was entered, a first course still
  absorbing, and resistance at high glucose.
- IOB already on board is counted as covering the correction. Much of it is busy with the rise that
  is under way.

**4. What it costs.**
- 137–177 min above 180 in the 4 h after entry, and a mean peak of 257–330.
- 57% are still above 180 at +2 h.

**5. A low does follow, but less often than after an in-range entry.**
- Within 6 h: 19–20%, against 28%.
- Among meals back under 180 by +2 h, 32% go low. Among meals still above 180 at +2 h, 9% do.

## The gate

Trend at entry hardly separates outcomes: time above 180 is 142–154 min in every trend group. Time
spent above 180 before the entry, glucose level and insulin coverage at entry do separate them.

Each row below is a share of all meals entered above 180 (weighted). "Time above 180" is the share of
their minutes above 180 in the 4 h after entry.

| Cell at entry | Meals | Time above 180 | Minutes above 180 in 4 h | Low within 6 h | Shortfall at +2 h (U) |
|---|---|---|---|---|---|
| ≤ 30 min above 180 before entry | 28% | 25% | 133 | **23%** | 0.56 |
| 30–90 min | 28% | 27% | 146 | 20% | 0.70 |
| 90–180 min | 22% | 22% | 155 | 18% | 0.84 |
| > 180 min | 23% | 27% | 174 | **15%** | 1.10 |
| (IOB + bolus) ÷ (carbs ÷ CR + correction), lowest fifth (< 1.36) | 21% | 22% | 161 | 15% | 0.98 |
| the same, highest fifth (> 2.1) | 18% | 16% | 133 | **28%** | 0.54 |
| **Suggested gate: ≥ 60 min above 180 before entry, and not falling (trend > −0.5)** | **37%** | **41%** | **170** | **16%** | **1.04** |
| outside the gate | 63% | 59% | 139 | 21% | 0.63 |

**For C48:**
- **Gate.** Glucose has been above 180 for ≥ 60 min at the entry and is not falling. Every part of it
  is computable live, by Loop, at the entry.
  - It covers 37% of high-start meals and 41% of their time above 180.
  - It picks the meals that stay high longest and go low least often.
  - A coverage term adds to it: (IOB + bolus) relative to carbs ÷ CR plus correction. Low coverage
    goes with fewer lows and a larger shortfall.
- **Size.** About **1 U** more insulin per gated meal, delivered within 2 h. That is about 30% of the
  meal bolus, or roughly the correction Loop nets away against IOB.
  - Across all high-start meals, the mean shortfall at +2 h is 0.78 U. Among those still above 180
    at +2 h it is a median 0.99 U.
- **Do not gate on trend alone.** Fast-rising entries have the most lows (23%).
- **Do not give the extra to recent, short highs.** Entries ≤ 30 min into a high go low 23% of the
  time.

## Late on a rise, or a meal on a flat high (C48c vs C48d)

Research's split, tagged per meal (`kind` in `meals.parquet`, table in `kinds.csv`):
- **late_on_rise:** a rise of at least 40 mg/dL from the lowest reading in the 60 min up to the entry.
  The meal was eaten before it was entered, so part of it has already been absorbed.
- **flat_high:** any other entry above 180, so glucose is flat or falling.

`prior_meal` marks another entry within 105 min. In that case part of the rise may belong to the earlier
meal.

| | late_on_rise | flat_high |
|---|---|---|
| Share of meals entered above 180 (weighted) | 49% | 51% |
| Of those, with another entry within 105 min | 43% | 31% |
| Glucose at entry (mg/dL) | 245 | 235 |
| Trend (mg/dL/min) | +1.6 | −0.4 |
| Rise in the 60 min to the entry (mg/dL) | 89 | 12 |
| Minutes above 180 before the entry | 70 | 194 |
| Bolus / carbs ÷ CR (U) | 3.6 / 3.3 | 3.5 / 3.7 |
| Loop's automatic insulin, next 2 h (U) | 0.25 | 0.37 |
| Minutes above 180 in 4 h | 149 | 152 |
| Shortfall at +2 h (U) | 0.78 | 0.79 |
| **Low (< 70) 2–5 h after the entry** | **16.2%** | **12.1%** |
| Below 54, 2–5 h | 5.7% | 4.1% |
| Minutes < 70 / < 54, 2–5 h (mean per meal) | 5.0 / 1.1 | 3.8 / 0.9 |

- **The two types cost the same and are short by the same amount.** Each holds half of the time
  above 180 and is short about 0.8 U at +2 h.
- **They differ in lows. A late entry on a rise goes low 2–5 h later a third more often.** Part of
  that meal has already been absorbed when its full bolus goes in, which is C48c's premise.
  - Flat highs without a recent meal go low least often: 11.1%.
  - Flat highs that are falling at the entry go low 13.5% of the time, against 11.1% for flat ones.
- **Crossed with the item-5 gate** (≥ 60 min above 180 and not falling):

  | | Share of high-start meals | Minutes above 180 in 4 h | Low 2–5 h | Shortfall (U) |
  |---|---|---|---|---|
  | late_on_rise, in gate | 14% | 178 | 14.6% | 1.18 |
  | late_on_rise, outside | 35% | 138 | 16.8% | 0.61 |
  | flat_high, in gate | 23% | 165 | 11.2% | 0.95 |
  | flat_high, outside | 28% | 141 | 12.8% | 0.66 |

  The gate picks the larger shortfall and the lower low rate within each type.
  - The safest pool for added insulin is the flat high inside the gate.
  - A late entry on a rise that has not yet been high for an hour (35% of the pool) has the most
    lows and the smallest shortfall. Extra insulin there buys the least.

## Who and when

- **It is common and spread across people.**
  - The median person enters **28%** of their meals above 180 (p10–p90: 5–64%).
  - The top quarter of weighted people carry 59% of these meals, and the top tenth 33%.
- **By bolus frequency:**

  | Boluses per day | People | Share of their meals entered above 180 | High-start meals per day |
  |---|---|---|---|
  | < 3 | 177 | 46% | 0.22 |
  | 3–4 | 124 | 40% | 0.48 |
  | 4–6 | 245 | 29% | 0.39 |
  | > 6 | 483 | 24% | 0.45 |

  People who bolus more than 6 times a day stack more: 74% follow a meal within 3 h. Their meals are
  smaller (27 g) and their time above 180 shorter (139 min). People who bolus fewer than 3 times a day
  enter fewer, later meals: 255 mg/dL at entry, 172 min above 180, and a 1.3 U shortfall.
- **By announcing group:**

  | Group | Share of their meals entered above 180 | High-start meals per day |
  |---|---|---|
  | Rare announcers | 48% | 0.13 |
  | Partial | 31% | 0.44 |
  | Full announcers | 17% | 0.46 |
- **By hour (local):**
  - P(entered above 180) is lowest at breakfast, 9–13% from 06:00 to 09:00. It rises through the
    day to 30–34% from 14:00 to 20:00 and 36–43% from 21:00 to 01:00.
  - 73% of these meals are entered between 11:00 and 22:00.
  - Night entries (00–05) go low least often (14%).
- **Meal size:** smaller than in-range entries, with a median of 25 g against 30. 21% are under
  15 g. The shortfall grows with size: 0.5 U under 15 g, 1.0 U above 50 g.

## Limits

- **Observational.** The shortfall and the gate's low rate describe what happened under today's
  dosing. A dose increase changes the trajectory, and only M2's closed-loop replay prices it.
- **Shortfall is at the scheduled ISF.** If ISF is weaker at high glucose, more insulin is needed.
  If the excursion was going to turn anyway, less.
- **Entry time only.** The exports carry `startDate = entryDate` for every meal, so how far people
  back-date a meal cannot be measured here. "Late" means late against glucose, not against the meal.
- **"Low within 6 h" includes lows from later events** (a next meal's bolus, exercise), so it
  overstates what the entry dose causes. It is the right guard rate for a 6-h decision.
