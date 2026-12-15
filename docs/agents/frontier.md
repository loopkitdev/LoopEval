<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: frontier / algorithm improvement

Read with **AGENTS.md** (shared) and **docs/agents/verification.md** (faithful replay,
identity checks, case studies) — every frontier claim rests on those.

## Current goal (set 2026-12-05, Pete)

Serve **docs/GOALS.md** directly: the representative cohort above 70% weighted median TIR under the
guard, at today's announcing (central case) and at the high-drift mix (stress case), with
non-announcers gaining most; no entries at all is the stretch. `mixcurve.py`
(runs/2026-12-05-m1) scores all three. Everything below this section is method; this is the work.

1. **M1, the baseline**, starts as soon as `~/.loop-eval/rep_v33/full` is complete. Run a no-entry,
   field-calibrated replay of the cohort for two arms: current Loop (stock, the person's own
   settings) and the best candidate so far (sc3g10 + per-person needs rule). Report the weighted
   headline and every stratum, with the field record beside them.
   *Done when* a ledger entry has the table and a handoff names the gap to 70%.
2. **Toward M2** (halfway from the baseline to 70%):
   - First, make the per-person needs rule deployable: a leakage audit, data needed, drift, and a
     form that fits LoopAlgorithm's interface.
   - Then take meal-handling candidates, sized by additive's headroom curve, eda's detection
     numbers and research's mapped methods.
   - Every candidate goes in the ledger before it runs.
3. **Stay on candidates.** Tooling for the shared compute boxes belongs to simulator. Tuning the
   additive body belongs to additive: frontier runs candidates on it and doesn't tune it.
4. **Next candidates (Pete, 2026-12-12), in this order, after the morning-highs study (done):**
   1. Needs tracking: slow RC that responds more to background rises in insulin need (ledger C56).
   2. Early primer.
   3. Slow RC changes that make it respond less to unannounced meals.

   For each: a ledger entry before results; scored on the trigger body against gr2 + slow RC B at
   equal t<70, with the usual guard columns; no entries and the stress mix on rep_v33 beside the
   broad bed.
5. **Tight-control mornings and median BG on gr2 + slow RC (Pete, 2026-12-12).** People in tight
   control wake higher, and likely run a higher median, on gr2 + slow RC. It is judged on item 4's
   needs-tracking arms (C56).
   1. Measure it on the field gr2 testers with high pre-switch TIR and their replay: median BG and
      the 0–8 am median against the pre-switch weeks, and how many people it affects. Check whether
      the median rise is the overnight-need change the morning-highs study found, or something gr2
      or slow RC does in tight control.
   2. Judge every candidate, the early primer included, on the tight-control subgroup's median and
      morning BG as well as the cohort headline, at equal t<70.
   3. Register a fix arm in the ledger before results: anything that brings tight-control mornings
      back without raising t<70. The overnight-basal result points to a needs-tracking route.
   4. **Status: closed (Pete, 2026-12-13).** At equal subgroup t<70 there is no tight-morning gap against current Loop
      (0–8 am median +0.3 [−1.9, +3.2]). What remains is the cohort-setting effect, which the stop share's lows set
      (ledger C64).


### 1. Frontier experiments — "does this change actually help?"

Run a candidate algorithm/settings change through the closed-loop counterfactual
simulator over weeks–months of real data, score **TIR and t<54**, and compare against a
**reference curve** (the stock algorithm swept over ISF multipliers). A change matters
only if it has **lift** — more TIR at equal severe-lows than aggressiveness tuning alone
reaches. See **[docs/FRONTIERS.md](docs/FRONTIERS.md)**.

**The scorer for cohort results is `loopeval_analysis.one_setting`** (GOALS: one setting per candidate). It places each arm's dial
once, where every guard group (central, no entries, stress stop / partial / full) holds weighted t<70 ≤ current Loop's and
≤ 5 % newly over 4 %. It reports central, stress and no-entry rows, the burden condition and A-vs-B comparisons, with the
placement redone on every resample. Every stress or burden row goes through it. `frontier.lift` below is the single-donor
sweep method of the earlier ledger entries; it ranks on t<54, and no current result uses it.

**Lift — the definition (in `frontier.lift`):** the signed, **axis-normalized closest
distance** from a candidate `(TIR, t<54)` point to the reference-sweep polyline. Both axes
are scaled by the reference sweep's span (TIR ≈ tens of %, t<54 ≈ fraction of a %) so
neither dominates — a raw Euclidean distance would be swamped by TIR. Sign is **+** when
the point is **below-and-right** of the sweep (better: more TIR / less t<54) and **−** when
above-left (worse). **Greatest positive lift = best.** (This replaced an older "TIR gap at
matched t<54", which blew up wherever the reference curve runs flat.)

**Two things lift is fragile about — both have produced confidently wrong rankings:**

- **Compare on ONE dial.** Sweeping the candidate over ISF while the reference sweeps
  insulin-needs measures the *dial* as much as the mechanism — the two trace different
  paths through (TIR, t<54). Sweep the candidate over **insulin-needs too**, or include a
  plain (mechanism-off) control swept on the candidate's dial to subtract the dial's share.
- **Lift is span-normalized, so it is NOT comparable across reference extents.** Extending
  a reference (e.g. needs ×1.3 → ×2.0) grows the t<54 span and silently shrinks *every*
  lift value — 6.6× on one dataset. Only rank within one reference; never compare lift
  magnitudes across runs whose reference differs.

**Never read a lift number without looking at the plot.** Lift is a scalar summary of a
geometric fact; if the sign disagrees with where the point sits relative to the gray line,
believe the plot. That check is what caught both hooked-curve bugs (fixed 2026-07-17).

**Sweep the candidate, rank by mean.** A candidate parameterization is a *mechanism*; sweep
it over its own ISF multipliers and rank mechanisms by the **mean (or median) lift across
the sweep** (`frontier.summarize_mechanisms`) — not by any single point. Best-of-sweep max
is optimistically biased (it grabs the highest jitter point); report the peak multiplier
only as a secondary "where it peaks". The multiplier that pairs best with a mechanism is
**dataset-dependent**: a non-announcer may want *lower* ISF (dose more aggressively, let the
mechanism catch the added lows), a heavy announcer *higher* ISF (gentler automation, since
meal boluses already carry TIR). **Canonical scoring definition now lives in [docs/FRONTIERS.md → Scoring](docs/FRONTIERS.md)**:
a candidate improves iff, with the needs dial free to move, it reaches an operating point
better on BOTH axes (TIR up AND t<54 down; t<70 when t<54≈0) than the reference curve —
strict dominance, judged in the operating band, re-tuning allowed. That section supersedes
any other scoring guidance here or elsewhere.

**Current frontier picture (qualitative — regenerate numbers per dataset/window):**

- **Leading with lift:** **Asymmetric Integral RC** (`--candidate-integral-rc
  --candidate-irc-drop-scale/-rise-scale` — weight the drop side of retrospective
  correction more than the rise side) and **double-low prevention**
  (`--candidate-sensitive-mode-tau-min/-gain` — an EWMA of recent negative discrepancy
  that raises effective ISF on subsequent cycles, damping re-dosing into the rebound
  after a low).
- **Sliders (no lift, still available):** flat ISF multiplier, application factor, and
  **GBAF** (`--candidate-gbaf`, glucose-based application factor). These move along the
  reference curve, not above it. GBAF in particular has *not* shown lift under the
  current fidelity stack — don't present it as a frontier lever.
- **No lift, rejected 2026-08-25:** the volatility-scaled forecast band (`--candidate-vol-band-k`) and
  VBAF. σ lags lows rather than leading them. The full record, including two method warnings on coarse
  references and endpoint projections, is ledger entry
  [C55](../candidates/README.md#c55--volatility-scaled-forecast-band-and-vbaf--rejected).
- Meal announcement dominates everything: an announcing user's real-world point sits far
  above anything hands-off automation reaches. The residual gap is a forecasting
  problem (anticipating carbs), not a dosing-logic problem.
