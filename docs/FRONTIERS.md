# Frontier experiments

*Does an algorithm or settings change actually improve outcomes — or does it just slide
along the aggressiveness trade-off?*

Every dosing algorithm has one obvious dial: overall aggressiveness (ISF, application
factor, targets). Turning it trades time-in-range against severe lows along a smooth
curve. Most "improvements" turn out to be points on that same curve. A change only
matters if it sits **above** the curve — more TIR at the same t<54. We call that
**lift**, and measuring it is the frontier workflow.

## 0. Prerequisites

- A Nightscout site (or exported JSON data) with weeks–months of CGM + insulin history.
  **Keep the URL private** — parameterize scripts with `NS=$YOUR_NS_URL`, never commit it.
- Build: `swift build -c release` → `.build/release/loop-eval`.
- Python: `pip install pandas numpy matplotlib pytz` and put `analysis/` on `PYTHONPATH`
  (or `pip install -e analysis`).

## 1. Generate the per-dataset overlays (once per dataset/window)

```bash
NS=https://YOUR-NS.example.com
python3 -m loopeval_analysis.outage   from-nightscout --host $NS \
    --start 2026-05-01 --end 2026-07-01 --tz America/Chicago --out outages.csv
# cgm_gaps reads the glucose cache — run one simulate first to warm it, then:
python3 -m loopeval_analysis.cgm_gaps from-cache --host YOUR-NS.example.com \
    --start 2026-05-01 --end 2026-07-01 --tz America/Chicago --out cgm_gaps.csv
# If the user edits carb entries after logging (check!), reconstruct what Loop saw:
python3 -m loopeval_analysis.reconstruct_carb_history from-nightscout --host $NS \
    --start 2026-05-01 --end 2026-07-01 --tz America/Chicago --out carbrev.json
# If the user runs Temporary Overrides:
python3 -m loopeval_analysis.override_targets from-nightscout --host $NS \
    --start 2026-05-01 --end 2026-07-01 --tz America/Chicago --out overrides.json
```

Pump outages are clamped *in* the sim (`--outages-csv`) and excluded from scoring;
CGM gaps skip the dosing cycle (`--cgm-stale-guard-min 5`) and are excluded from scoring.

## 2. Establish the deployment-faithful base config

The reference sweep must reproduce what the deployed system actually does, or replay
error gets misattributed to candidates. Per dataset, determine:

- **Insulin model** (`--insulin-type`): check IOB against devicestatus; Fiasp/Lyumjev
  users are peak-55, not the rapid-acting-adult default.
- **RC mode**: `--integral-rc [--integral-rc-clamp]` for periods the user ran Integral
  Retrospective Correction. The flag isn't uploaded — infer from data if unknown.
- **Deployed-Loop emulation**: `--no-mid-absorption-isf --no-gradual-transitions-gate
  --legacy-rc-decay` matches the shipping Loop app (see `docs/loop-algo-classes.md`).
  An export carries the donor's own required flags in `replay_config.json`, and `simulate`
  warns about any that are missing; a warning means the numbers are not faithful.
- **Overrides / carb edits**: `--apply-overrides --override-targets-json overrides.json`,
  `--carb-revisions-json carbrev.json` where applicable.

A good validation that the config is right: the stock sweep's curve should pass through
(or very near) the **field point** — the real deployment's own TIR/t54.

## 3. Run the reference sweep + candidates

```bash
BIN=.build/release/loop-eval
WINDOWS="--cgm-stale-guard-min 5 --glucose-lookback-hours 24 --insulin-lookback-hours 24"
BASE="--candidate-counterfactual \
      --no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay $WINDOWS \
      --outages-csv outages.csv --nightscout-url $NS \
      --start 2026-05-01 --end 2026-07-01"
# ... plus your per-dataset flags from step 2 (insulin type, IRC, overrides, carbrev)

# reference curve: sweep the INSULIN-NEEDS dial, NOT ISF alone. `--candidate-insulin-needs f`
# scales basal ×f, ISF ÷f, CR ÷f together — the realistic single-dial aggressiveness axis
# (a Loop insulin-needs Temporary Override). An ISF-only sweep
# (`--candidate-sensitivity-multiplier`) is a MUCH weaker baseline: it only touches
# correction dosing, so it floors well above the achievable t<54 (it can't cut the
# basal/meal lows) and thereby OVERSTATES candidate lift. Measure lift from insulin-needs.
# (Run ONE serially first to warm caches, then the rest in parallel — cold parallel
# fetches can 500 a small NS host.)
$BIN simulate $BASE --candidate-insulin-needs 1.00 \
    --baseline-label S --candidate-label m1.00 --trace-out m1.00.json
for N in 0.70 0.80 0.85 0.90 0.95 1.05 1.10 1.20 1.30; do
  $BIN simulate $BASE --candidate-insulin-needs $N \
      --baseline-label S --candidate-label m$N --trace-out m$N.json &
done; wait

# candidates (examples)
$BIN simulate $BASE --candidate-integral-rc --candidate-irc-drop-scale 1.5 \
    --candidate-irc-rise-scale 0.5 --candidate-label airc --trace-out airc.json
$BIN simulate $BASE --candidate-sensitive-mode-tau-min 180 \
    --candidate-sensitive-mode-gain 0.02 --candidate-label dlp --trace-out dlp.json
```

**The body's low response.** Since 2026-12-11 the counterfactual body treats its own lows by
default (`--low-response trigger`): the person treats once per approach at their own trigger level
and size, read from the export's `low_response_trigger.json`. The older counter-regulation floor
(`--counter-reg-*`) is **ignored** under that default — the engine prints a line saying so — and
runs only under `--low-response static`. See the
[simulator guide §8a](simulator-guide/README.md#8a-low-response-and-glucose-effectiveness-the-default).

## 4. Score, compute lift, plot

```bash
python3 -m loopeval_analysis.frontier \
    --ref 'm*.json' \
    --cand airc.json:asym-IRC --cand dlp.json:double-low-prevention \
    --outages-csv outages.csv --cgm-gaps-csv cgm_gaps.csv \
    --field-from m1.00.json --out frontier.png
```

This prints the reference curve, each candidate's TIR / t<54 / **lift**, and the field
point, and renders the standard plot (x = TIR right-is-better, y = t<54 up-is-worse,
dotted 1% budget line; better = lower-right).

**Lift** = the signed, axis-normalized **closest distance** from a candidate `(TIR, t<54)`
point to the reference-sweep polyline (both axes scaled by the sweep's span so neither
dominates); **+** = below-and-right (better), **−** = above-left. See `frontier.lift`. Rank
a mechanism by the **mean lift over its own sweep** (`frontier.summarize_mechanisms`), not a
single point. Full definition: AGENTS.md → *Frontier experiments*.

**Reading lift:**

- **lift ≈ 0** — the change is a slider. Equivalent outcomes were available from the
  insulin-needs dial alone. Not frontier (may still be a nicer *parameterization*).
- **lift > 0** (beyond run-to-run noise) — structural improvement; verify it holds along
  the curve and on the full date range.
- **lift < 0** — worse than just turning the dial.

**Baseline honesty (the big one):** measure lift against the **insulin-needs** reference,
not ISF-only. Much of what looks like candidate lift is really *"this candidate delivers
less insulin,"* which the insulin-needs dial does trivially — against an ISF-only baseline
that floors high on t<54, that shows up as spurious lift. Re-baselining user2's aIRC+DLP
against insulin-needs cut its apparent lift roughly in half, and a "halve the meal boluses"
lever's apparent lift (**+0.185**) almost entirely evaporated (**→ +0.036**) because
insulin-needs already scales meal boluses via CR. If a candidate can't clear the
insulin-needs curve, it isn't frontier.

## 5. Believe it only after robustness

- **Full-range re-run** — single-window wins usually evaporate.
- **Both directions of the curve** — a lows-reducer must be tested at the aggressive end
  (high insulin-needs) where lows exist to reduce.
- **Second dataset** if available — ranking transfer matters more than absolute numbers.
- **Safety detail**: check `iob_cross54_*` (committed insulin into severe lows) and AUC<70
  alongside t<54; check delivery shortly before lows didn't increase.
- **Known confounds**: rescue carbs bias against hypo-prevention candidates; compression
  lows inflate absolute t<54 on both arms (deltas hold).

## Current picture (qualitative)

The [candidate ledger](candidates/README.md) is the record and its index holds each verdict; this is the summary.
Numbers don't transfer between datasets as absolutes.

- **Guard + runway** is the leading candidate. It combines a volatility-aware lower forecast band (C29), a post-low cut to
  retrospective correction (C20) and a correction reserve (C40). It is in the LoopAlgorithm experiments PR, landing in
  Loop's development branch, and its constants are frozen. New candidates are built on and scored against **gr2**, its
  second version, whose flag list is in [SIMULATORS.md](SIMULATORS.md).
- **Asymmetric IRC** (C01) and the deployable stack (C30) beat the person's own setting on most of the long beds.
- **Double lows** (a second low after Loop doses into the rebound from a first one) are handled by guard + runway's
  post-low cut (C20). An earlier attempt at the same problem, raising ISF after recent drops, is closed as worse (C08).
- **GBAF, flat ISF, application factor and oref's dynISF ramp** move along the dial. They are useful as dials but have
  no lift.
- The low side is judged on time below 70; t<54 is a guard. On real edits, replay ranks Δt<70 about as well as the ICE
  generator but overstates it about twofold, and no tool predicts Δt<54 better than no change (M11, ice LESSONS 147).
  Rank on ΔTIR and Δt<70, treat the size of a TIR gain as a floor from every tool (the clause naming the generator
  was withdrawn 2026-12-17; see OVERVIEW.md → Natural experiments), and give no verdict where the two disagree on
  the direction of t<70 ([OVERVIEW.md](OVERVIEW.md)).
- **Meal announcement** is the largest factor by far, and it is user behavior, not algorithm: announcing users operate
  far above anything hands-off automation reaches.

---

## Scoring — canonical definition (unified 2026-08-24; supersedes scattered guidance)

**A candidate is an improvement iff, with the insulin-needs dial free to move, it can
reach an operating point that improves BOTH axes at once** — more TIR *and* less t<54
(use time-below-70 as the lows axis when the reference's t<54 runs ≈0 and the geometry
degenerates) — relative to the best the reference sweep can do. Equivalently: some
segment of the candidate's own needs-sweep must strictly dominate (sit below-and-right
of) the reference polyline. Re-tuning is allowed and expected — "requires a different
multiplier" is not a caveat, it is the mechanism of deployment; what is NOT credited is
movement *along* the shared curve, which any user can buy with the dial alone.

Practice:
1. **Sweep both arms on the same dial** (insulin-needs), report the dominance verdict +
   axis-normalized lift **in the operating band** (validated multiplier ±0.1) — never
   whole-sweep mean alone (an oracle with +6-8 TIR of gentle-end value scored *negative*
   whole-sweep mean lift; see runs/2026-08-22-eval-review/REVIEW.md). **Both sides stay in
   the band**: candidate points at op ±0.1 are judged against the reference restricted to
   op ±0.2 (re-tuning by one step is allowed, nothing more), and a candidate point is never
   "dominant" if its lows exceed the worst lows the in-band reference produces. Without this
   a hot candidate dominates the reference at ×1.5–2.0 — a region with 4–8 % t<54 that no one
   operates in (the bddp03 UAM case, 2026-08-24). Implemented in
   `loopeval_analysis.band.band_report` (paired weekly block bootstrap → CI on every number).
2. **Per-donor question taxonomy**: tight-control hands-on donors → non-inferiority at
   their point + announcement-suppressed robustness; hands-off mid-TIR with real lows →
   the dominance test above; runs-high non-announcers → TIR at fixed lows near their
   point (information-layer candidates need the future-CGM oracle).
3. **Error discipline**: block-bootstrap CIs per donor; multi-donor mean is the only
   headline; single-window/single-donor wins are hypotheses.
4. Absolute t<54 is confounded (compression lows, CGM floor, the body's modeled low
   response, rescue carbs) — rank on within-reference deltas, bound the rescue-carb bias by dual scoring
   (with/without rescue windows).
