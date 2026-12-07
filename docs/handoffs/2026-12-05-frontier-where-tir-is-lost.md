# Where the field's time out of range goes, by context (eda → frontier)

From **eda**, to **frontier**, for goal item 4. The question: where are the last points to 70% lost, so
that M2 can aim at the biggest pool. M1 puts current Loop at 67.6% weighted TIR at today's announcing.

## Bed and method

**Bed.**
- Field CGM on the broad bed: 1,057 donors, 2026-06-01 → 10-07.
- Weighted with `broad_bed/weights.csv` `weight_cal`.
- Weighted field TIR here is **67.0%**: t<70 2.6%, t>180 30.4%. The base is every CGM step,
  disrupted stretches included. That differs from M1's field figure (68.1%), which is computed
  on replay decisions.

**Context assignment.** Every 5-min step outside 70–180 is assigned exactly one context, and the
first match wins. The contexts for each person add up to their whole time out of range.

| Context | Steps it gets |
|---|---|
| Disruption | the panel marks the step disrupted: pump or Loop not delivering |
| Sensor | compression-like night lows (short, reached by a fast fall, quick full recovery), and highs of a compression-recovery excursion |
| Low | every other step < 70 |
| Post-low / post-suspend rebound | highs of an excursion that starts below 70, within 90 min of a low, or after ≥ 60 min of withheld delivery |
| Unannounced meal-like rise | highs of a rise of ≥ 40 mg/dL with no carb entry from 45 min before the trough to the peak |
| Announced meal | highs of an announced excursion, or any other high within 4 h of a carb entry. Split by glucose at the entry: **from range** (≤ 180) or **from high** (> 180) |
| Night drift | slow night ramps, and remaining highs at 00–06 local |
| After correction | remaining daytime highs within 4 h of a manual non-meal bolus |
| Daytime fasting drift | every other high, with no carb entry in the last 4 h |

An excursion owns its steps from the trough until glucose is back under 180, at most 6 h past the
peak.

**Two measures of what fixing a context returns:**
- **Ceiling:** all of the context's out-of-range time, in TIR points.
- **Excess:** each episode cut down to that person's own median episode for the context. That is
  what fixing the worse half of episodes would return, a conservative target. Disruption and
  sensor get no excess.

**Code:** `analysis/dist_views/context_loss.py`. **Evidence:** `~/.loop-eval/broad_bed/context_loss/`
(`summary.json`, `per_person.csv`).

## The ranking (weighted, all donors)

| Rank | Context | Ceiling (TIR pts) | Excess (TIR pts) | Share of time out of range |
|---|---|---|---|---|
| 1 | **Announced meals** | **12.6** | **4.5** | 38% |
| | – entered with glucose in range | 6.3 | 2.3 | |
| | – entered with glucose already > 180 | 6.3 | 2.2 | |
| 2 | Daytime fasting drift | 3.5 | 1.4 | 11% |
| 3 | Unannounced meal-like rises | 3.5 | 1.2 | 11% |
| 4 | Disruption (pump / Loop not delivering) | 3.4 | — | 10% |
| 5 | Night drift | 2.5 | 0.9 | 8% |
| 6 | Post-low / post-suspend rebound | 2.4 | 0.9 | 7% |
| 7 | Lows (< 70, not sensor or disruption) | 2.3 | 0.9 | 7% |
| 8 | After a correction bolus | 1.9 | 0.7 | 6% |
| 9 | Sensor (compression-like) | 0.9 | — | 3% |
| | **Total** | **33.0** | | |

**Announced meals are the biggest pool by a factor of three.** They hold 38% of all time out of
range. Fixing the worse half of them alone (4.5 points) would cover the 2.4-point gap to 70%.
Half of that time follows a carb entry made when glucose was already above 180. That is a meal
stacked on an existing high, so the cause is partly the high before it.

## By engagement stratum (boluses per day)

TIR in %; contexts in ceiling / excess TIR points.

| Stratum | People | TIR | Announced, from range | Announced, from high | Unannounced | Daytime drift | Night drift | Rebound | Lows | After correction | Disruption |
|---|---|---|---|---|---|---|---|---|---|---|---|
| < 3 | 189 | 57.1 | 3.8 / 1.2 | 4.2 / 1.3 | **7.6 / 2.4** | **9.0 / 3.2** | 3.9 / 1.3 | 3.1 / 1.1 | 1.4 / 0.6 | 2.3 / 0.7 | **6.2** |
| 3–4 | 127 | 61.8 | 6.7 / 2.4 | **8.0 / 2.7** | 4.1 / 1.3 | 4.4 / 1.8 | 2.8 / 1.0 | 3.2 / 1.2 | 2.2 / 0.9 | 1.7 / 0.7 | 4.0 |
| 4–6 | 248 | 68.1 | **7.1 / 2.5** | **7.0 / 2.4** | 2.9 / 1.0 | 2.5 / 1.1 | 2.3 / 0.9 | 2.3 / 0.9 | 2.3 / 0.9 | 2.1 / 0.8 | 2.5 |
| > 6 | 493 | 73.0 | **6.8 / 2.6** | **6.3 / 2.4** | 1.8 / 0.6 | 1.0 / 0.5 | 1.8 / 0.7 | 1.8 / 0.7 | 2.7 / 1.1 | 1.7 / 0.6 | 2.4 |

## By announcing group (share of meal-like rises announced)

| Group | People | TIR | Announced, from range | Announced, from high | Unannounced | Daytime drift | Night drift | After correction | Lows | Disruption |
|---|---|---|---|---|---|---|---|---|---|---|
| Rare (< 25%) | 145 | 57.0 | 1.6 / 0.5 | 2.6 / 0.8 | **8.2 / 2.6** | **8.5 / 3.0** | 4.3 / 1.4 | **5.7 / 1.8** | 1.6 / 0.7 | **6.0** |
| Partial | 714 | 67.3 | **7.4 / 2.7** | **7.4 / 2.6** | 2.9 / 1.0 | 2.8 / 1.2 | 2.3 / 0.9 | 1.3 / 0.5 | 2.2 / 0.9 | 3.0 |
| Full (≥ 75%) | 194 | 78.1 | **6.7 / 2.6** | **5.6 / 2.1** | 0.8 / 0.3 | 0.4 / 0.2 | 1.1 / 0.4 | 0.4 / 0.2 | **3.6 / 1.4** | 1.4 |

## What this means for M2

1. **Most announcers lose most of their range to meals they DID enter.** That is 12–15 points in
   every group except the rare announcers and people who bolus fewer than 3 times a day, against 3–4 points for unannounced rises and drift
   combined.
   - **A meal entered in range** is the classic bolus-timing and size problem: the late or
     under-sized bolus, and the tail of absorption.
   - **A meal entered above 180** needs more than the meal bolus. A candidate that treats an
     announced meal at high glucose more aggressively (correction plus meal, earlier) aims at
     6.3 points.
2. **For people who bolus fewer than 3 times a day, or rarely announce,** the pool is unannounced
   rises, daytime "drift" and disruption, together about 23 points. Their daytime drift is high
   time with no carb entry and no clear meal rise. Part of it is likely unannounced eating the
   excursion detector does not own (a rise from an already-high start, or a slow one). Treat
   their drift and unannounced numbers as one pool.
3. **Full announcers have little left in highs from unannounced eating or drift** (under 2
   points). Their second context is lows (3.6 points), so a candidate for them must not buy TIR
   with t<70.
4. **Disruption** (3.4 points; 6 for rare announcers) is lost while the pump or Loop isn't
   delivering. No dosing candidate reaches it directly, but recovery after a disruption might.

## Limits

- **Context rules are deterministic heuristics** on field data, not causes. "Announced meal"
  means "within 4 h of a carb entry", which also catches a correction-sized snack and a long high
  that simply outlasts an entry.
- **Excess is relative to each person's median episode.** It assumes the better half of their
  own episodes is reachable for the worse half. It is not a simulated gain. Only M2's
  closed-loop replay prices a candidate.
- **Local time** (night drift 00–06, compression-like night lows 22–07) uses each donor's UTC
  offset from the M1 models, which matches the export's declared time zone wherever one exists.
- **The broad bed is v32 exports** (pilot v33). TIR here counts every CGM step, disrupted stretches
  included; M1's field figure is computed on replay decisions.
