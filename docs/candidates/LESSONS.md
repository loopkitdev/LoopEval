# Lessons — frontier

Numbered, newest last. Method notes, negative results and housekeeping that don't belong in a ledger row.

1. **Opt-in experiment flags on main, to remove once no E-row cites them (2026-12-12).** Merging sim/needs-rule (f7cf746e)
   brought the engine E78/E79 ran onto main, with every experiment flag on that branch. All are off by default (golden
   23/23 identical). Cleanup should shrink main. Remove a group, with its engine code, once no current ledger row depends on
   it. The rows each group is cited in, as of today:
   - **Keep (current rows):**
     - needs rule: `--candidate-needs-rule` (E68b–E68f, E78, E79);
     - thinned announcing: `--candidate-carb-keep-fraction` (E64, E73, E78, E79), with `-seed` and
       `--candidate-carb-thin-bolus-before-min/-after-min` at their defaults.
   - **Removal candidates once their C-row is closed:**
     - C50 entry-rate gate: `--candidate-entry-gate`, `--candidate-stop-entries-after-days`;
     - C54 one-tap entries: `--candidate-extra-carbs-csv`;
     - C45 slow-RC quiet period: `--candidate-slow-rc-quiet-min`;
     - C48/C51 meal entered high: `--candidate-entry-high-min/-bg/-trend-min/-window-min/-absorption-min/-af-scale/-carb-scale`,
       `--candidate-entry-backdate-min/-bg`;
     - C47 signal screen: `--candidate-signal-csv`, `--candidate-primer-det-threshold`, `--candidate-withhold-p/-raise`.
   - **Cited by no row; removal candidates now:**
     - IOB-cover hedge: `--candidate-cover-k/-bg-min/-isf-scale/-rc-rise-scale`;
     - post-meal descent damper: `--candidate-descent-isf-scale/-target-raise`;
     - smooth primer: `--candidate-slow-rc-clip-p`, `--candidate-primer-smooth`, `--candidate-primer-slope-w/-rise-w/-low-w`.
   - **Check before removing:** `--candidate-primer-slope/-rise/-lockout-min`. These carry the sc3g10 primer of the earlier M1
     and M2 arms (E6x), cited there by the candidate name, not the flag.

2. **Check a candidate's input shape before the box run (2026-12-13, C63).** C63 would have fed the person's own overnight
   residual habit into the forecast, on the premise that tight-control people need more insulin at dawn. Its inputs, built
   on workmac in minutes, showed the opposite shape: residual rise at 0–1 am, relative falls at 3–6 am. The term would have
   moved insulin the wrong way for the aim, and for everyone else it was a positive all-night offset, a dial in disguise.
   For any learned input (habit, offset, per-person level), tabulate it by hour and by subgroup and check its sign against
   the hypothesis before registering the arms. A failed premise belongs in the ledger as a withdrawn row, so nobody
   re-proposes it.


3. **Sweep the knob; if nothing moves, the knob isn't connected (2026-12-16, C75).** Testing whether a bootstrap bound was
   stable across resample counts, I set `O.N_RESAMPLES` to 300, 1000 and 3000 and got **identical output to the third
   decimal every time** — and nearly reported it as "stable". It wasn't stable, it wasn't running:
   `compare(self, a, b, case, bind, n=N_RESAMPLES)` binds the default **at function-definition time**, so reassigning the
   module constant after import does nothing and all three runs were 300. Passing `n=` explicitly, the mean's lower bound
   moves **−0.310 at n=300 to −0.300 from n=1000 up** — across the −0.30 margin bar, which means the leg had not failed,
   it was never evaluable at that n. **The heuristic is the lesson and it is more general than bootstraps or Python: a
   parameter you vary over a 10× range that changes nothing has not been shown to be unimportant; first check it reached
   the code.** A result that is *too* clean is the signal — real sampling wiggles. Default-argument capture is one way to
   disconnect a knob; an env var read at import, a cached frame, and a config key the consumer spells differently are
   others, and the sweep catches all of them for the cost of one extra run at a value that should visibly break something.

4. **One defect in two renderings: a NaN placement printed as a coverage caveat (2026-12-16, C75, main 899fa400 and
   958dd155).** `one_setting.place()` returns NaN only when the guard admits **no** setting on the whole dial. Two separate
   functions then described that as being off the grid:
   - `format_rows` → `EXTRAPOLATED: stop (w 0.29, nan grid steps out) … (within half a step, or a light regime)`
   - `Bed.compare` → `Bu placed xnan outside the replayed dial`

   Both read as coverage problems. C75's Bu had failed the t<70 bar in all five guard groups at all 601 scanned settings,
   missing it by 60–76 %. Both sites built their test from `inside()`, which is False for NaN as well as for a genuine
   off-grid placement, so the two cases shared a code path and a sentence. **Three causes of a NaN placement need three
   different sentences** — rejected-everywhere, placed-but-extrapolated, and off-the-end-of-the-dial — and the first and
   third are opposites that both print as NaN: one is a comparison made everywhere and lost, the other a comparison never
   made (see AGENTS.md on which end it falls off).

   **What caught the second site is the part worth keeping:** re-entering the compare block for an unrelated reason, when a
   different bed sent me back into the code. The broad run had printed that sentence hours earlier and I read straight past
   it. That is the character of this family — **a wrong-but-plausible sentence in output you have already accepted reads as
   confirmation every time you meet it again**, so re-reading is not the guard. Fixing one site is also not the guard: ask
   which *other* function builds the same test, because a predicate like `inside()` that silently accepts NaN will have been
   used more than once.
