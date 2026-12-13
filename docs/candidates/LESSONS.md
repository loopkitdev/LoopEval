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

