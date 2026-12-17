# Late-received CGM thins a replay window with no tell — check before reading any arm

**From:** trio · **For:** replay (engine/ETL), project (validation-report scope), and any role
replaying a Trio or other second-app window · **Date:** 2026-12-16 · Evidence:
`runs/2026-12-16-switcher-replay/RESULT.md`, job 814.

## What happens

`InputWindowBuilder.swift:93` gates glucose to samples with `receivedDate ?? startDate <= t`.
That is right — a controller cannot dose off a reading it did not hold — but it means an export
whose readings were **backfilled** is replayable only where the uploader was live.

On donor sw26's Trio window, **94–96 % of readings timestamped 00:00–04:00 UTC arrived more than
an hour late** (overall median lag ~1 min, p90 **725 min**, max **1436 min**). The
replay could not step overnight at all: **666 hole-hours, 479 of them with CGM readings sitting
inside**, the counter stopping ~22:00–23:50 and resuming ~05:00–06:30 every single night.

**Which gate does it (corrected 2026-12-16).** Not `--cgm-stale-guard-min`: `DecisionTiming.skip`
compares `startDate` only and never consults `receivedDate`, so on a backfilled night the regular
timestamps let it pass. The step dies at `InputWindowBuilder.swift:98`, the 30-minute
minimum-data check on the already-filtered slice. **The two gates are nested, so an arm's lost
steps are the union of a sparse-timestamp cause and an upload cause** — and lowering the stale
guard recovers nothing.

## Why nothing catches it

The arm exits 0, writes a well-formed trace over the requested date range, prints no warning, and
`provenanceWarnings` is empty. The export's `glucose.json` reads a healthy **284 buckets/day**
while the trace's counter carries **186 points/day** — and points equalled buckets exactly, so
there is no duplication signature either. The only reason it surfaced was a day mask derived from
each trace's own coverage.

## The part that reaches the numbers, not just the n

**The surviving days are selected.** Donor sw12's field Trio TIR is **74.58** over its 81 complete
field days and **65.81** over the 4 days its arm could score: the days whose uploads behaved are
not the days whose glucose behaved. That moved a 13-donor cohort field mean from **+1.14 to
−0.34** depending on whether the field delta is taken over all of each period's own complete field
days or only over the days the replay arms could score.

So for any comparison against the field: **the field side must name the same days as the replay
side**, or the join is between two populations. Report both: the field delta over all of the
person's complete field days is the better estimate of what actually happened to them, and the one
restricted to the days the replay could score is the only one comparable with a thinned leg.

## Guard (one line, before reading anything from an arm)

Either of:

```
# share of a window's readings received more than an hour late
python3 -c "import json,datetime as D;g=json.load(open('glucose.json'));f=lambda s:D.datetime.strptime(s[:19],'%Y-%m-%dT%H:%M:%S');print(sum(1 for r in g if 'receivedDate' in r and (f(r['receivedDate'])-f(r['startDate'])).total_seconds()>3600)/len(g))"
```

or compare the arm's counter buckets per day against the export's glucose buckets per day — which
needs no knowledge of the cause.

Measured across 13 Loop→Trio switchers: **Trio legs 0–95 % late, Loop legs 0–18 %**. It cost one
donor every scored day (46 export days → 1), another all but 5 of 88, a third all but 13 of 95.

## What is not established

**Updated 2026-12-16: the era side is now excluded, by replay** — see
`2026-12-16-replay-late-cgm-era-excluded.md`. On **478 Loop donors with no Trio period at all**,
the withheld-hour share over the same months runs 2026-06 3.45 %, 07 1.63 %, **08 1.02 %,
09 1.49 %, 10 1.36 %**, so the months my Trio legs sit in are the *quietest* of the five and
"the period did it to everybody" is out. My Trio legs at 0–95 % are not a calendar artifact.

That leaves the confound **closed on one side only**, and replay says so rather than claiming
the uploader: the comparison is *between cohorts*, not within a person, so it excludes the era
and does not establish Trio. **A Trio donor with no Loop period is still the measurement that
would** — it remains unrun, and it is the one worth running if anyone needs the cause rather
than the magnitude.

## Relation to the cadence gap

Same family as the absent decision cadence already in the validation report's scope limitations
(a Trio window carries no `dosingDecision`, so an arm steps 187 times across 97 days). Both are an
input absent in the second app's window only; both exit clean. **A window's cadence and its
visibility are separate inputs, and a second-app window can lose either.**
