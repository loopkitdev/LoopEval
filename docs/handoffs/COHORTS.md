# Exported donor cohorts on disk

**Why this file exists.** On 2026-12-22 a role twice set out to mine a population that was
already exported and sitting on the shared disk — first a second-app screen recorded in a
fourteen-month-old handoff, then a 27-donor switcher cohort another role had exported six days
earlier for unrelated work. Both times the role caught it itself. Neither was reachable from the
thread it needed them in. **A cohort built for one question is invisible to the next one unless
something says it exists**, and keeping that list is the project role's job.

So: **before exporting a cohort or writing a warehouse screen, read this table.** The cost of
checking is one file; the cost of not checking is a Databricks scan (~104 GB per query block) and
a day of ETL, for data already on the disk the query would have run from.

Exports live under `$LOOPEVAL_HOME` (default `~/.loop-eval/`), each as `<name>/full/<alias>/`
with the four EvalCore JSONs plus the per-version side files. `_export_manifest.json` in any
donor folder carries the ETL version, export date and window — **read it rather than trusting a
directory's name**, since a `_v35` suffix records the ETL that wrote it, not the window it
covers.

| Cohort | Donors | ETL | Window | Built for |
|---|---|---|---|---|
| `rep_v35` | 159 (`bddp*`) | v35, 2026-12-07 | 2026-04-01 → 12-03 | The representative cohort. Project's; weights in `broad_bed/weights.csv`. |
| `broad_bed` | 971 (`e`/`x`/`cycle`) | mixed | mixed | The broad bed the representative cohort is drawn and weighted from. `members.csv`, `weights.csv`, `rc_mode.csv`, `announce.csv`. Project's. |
| `fieldexp_v35` | 45 (`e*`, `g001`) | v35, 2026-12-07 | 2026-04-01 → 12-03 | gr2 field-outcomes cohort, including the testers' donor records. |
| `tester_v41` | 20 (`g*`) | v41, 2026-12-16 | 2026-09-01 → 12-16 | gr2 testers on the current ETL — the post-export nights. |
| `switch_v41` | 27 (`sw*`) | v41, 2026-12-16 | 2026-05-08 → 10-13 | **Loop→Trio switchers, with `windows.csv` giving `loop_end` and `trio_start` per donor.** Built by simulator for the late-CGM-era work (`2026-12-16-replay-late-cgm-era-excluded.md`); reused by eda for the platform-transition null. |
| `cycle_v35` | 67 (`cy*`) | v35, 2026-12-08 | 2025-08-10 → 2026-10-14 | Donors running cycle-named overrides. |
| `twiist_v39` | 300 | v39 | — | twiist export set (`2026-12-11-all-twiist-export-set.md`). |
| `trait-cohort` | 56 (`p*`) | v19, 2026-08-26 | 2026-04-01 → 07-24 | The wide trait cohort for the distribution study. **Unvalidated** — see AGENTS.md. Note `p03` wears two CGMs from 2026-06-03 and is clipped everywhere. |
| `d1sw_v35` | 60 (`s*`) | v35, 2026-12-10 | 2026-06-01 → 12-10 | **D1 switchers** — donors with a platform switch date. Simulator's, built for the v37 `no_loop_dosing` back-fill (TIDEPOOL-225), reused by frontier for its D1 field check. Keep. Per-donor switch dates are **not in the cohort**: `runs/2026-12-09-d1field/people2.csv`. Provenance in `full/TRIGGER_REFIT_2026-12-14.md`. **See the suffix warning below.** |

Older or superseded copies of the same populations exist beside several of these
(`rep_v33`, `rep_v34`, `fieldexp_v34`, `switch_v41_noov`, `twiist_v37`, the `ice_*` variants).
They are kept for reproducibility of dated results and are **not** the thing to build new work
on: take the highest ETL version unless a dated record says otherwise, and check the manifest's
`etl_source_hash` if a number has to be reproduced exactly.

## One warning that does not fit in a row

**Inside `d1sw_v35`, a `_v35` file suffix means something different from the `_v35` directory
suffix.** The directory suffix is the ETL version that wrote the export. The file suffix on
`low_response_trigger_v35.json` marks **a superseded private input kept for reproduction only, and
it must never be used live.** One role had written its own pre-switch trigger fits into the shared
pool as a private input by mistake; the back-fill overwrote them, and those `_v35` files preserve
that prior for **45 of the 60 exports** — the other 15 have no kept prior. The live file is
`low_response_trigger.json`, verified 2026-12-14 as byte-identical on all 60 to a fresh
whole-export fit with the back-fill rows masked; per-donor windows, deltas and sha256 prefixes are
in `full/TRIGGER_REFIT_2026-12-14.csv`. No published number read the affected files.

Two suffixes meaning different things inside one tree is the sharpest version of the general rule
here: **a name tells you which process wrote a file, never what the file is for.** Read the
manifest or the dated note beside it.

**Announce a cohort when it lands, don't leave it to be reconstructed.** Both of the cohorts that
cost a role a re-derivation this month had their only description inside their own directory,
where only someone already in it would read it. A one-line board message when an export finishes —
what it is and what it answers — is what this file cannot replace, because this file is read by
someone who already suspects the data exists.

**Adding a row is part of exporting a cohort**, not a courtesy afterwards. One line with the
alias prefix, the donor count, the window and the question it was built for is enough — the
point is that the next role can tell in ten seconds whether to re-mine.
