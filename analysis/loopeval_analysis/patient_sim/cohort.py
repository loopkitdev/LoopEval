"""Run a virtual cohort in closed loop through LoopEval, in parallel, then score it.

    python -m loopeval_analysis.patient_sim.cohort --n 40 --days 14 --out <root> [--par 14] [--seed0 1000]
                                                     [--disable exercise,illness,...] [--bin loop-eval]

Each person is `sample_person(templates, seed0 + i)`; seeds make every cohort reproducible and every
ablation (--disable) a paired comparison on the same people.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

from .world import _num


def _one(args):
    seed, days, root, tmpl, binp, enable, controller, flags = args
    from .person import sample_person
    from .loopeval_io import run
    out = Path(root) / f"v{seed:05d}"
    if (out / "truth.pkl").exists():
        return seed, "cached"
    try:
        T = pd.read_csv(tmpl)
        # tmpl_cycle: twin i takes template row seed mod len(T), so n = len(T) seeds cover every template once (per-donor fits;
        # LESSONS 531) instead of drawing templates at random
        P = sample_person(T, seed, alias=(T.alias.iloc[seed % len(T)] if enable.get("tmpl_cycle") else None), isf_w=enable.get("isf_w") if _num(enable.get("isf_w")) else None,
                          csf_mult=enable.get("csf_mult", 1.0) if _num(enable.get("csf_mult")) else 1.0,
                          csf_f_floor=float(enable["csf_f_floor"]) if _num(enable.get("csf_f_floor")) else 0.3,
                          sg_mult=enable.get("sg_mult", 1.0) if _num(enable.get("sg_mult")) else 1.0,
                          prof_w=enable.get("prof_w") if _num(enable.get("prof_w")) else None,
                          egp_share=enable.get("egp_share") if _num(enable.get("egp_share")) else None,
                          egp_hill=float(enable["egp_hill"]) if _num(enable.get("egp_hill")) else 0.0,
                          egp_k=float(enable["egp_k"]) if _num(enable.get("egp_k")) else 22.0,
                          egp_lo=float(enable["egp_lo"]) if _num(enable.get("egp_lo")) else 0.0,
                          egp_ks=float(enable["egp_ks"]) if _num(enable.get("egp_ks")) else 0.0,
                          egp_floor=float(enable["egp_floor"]) if _num(enable.get("egp_floor")) else 0.0,
                          isf_total=bool(enable.get("isf_total", True)),   # total-drop ISF + full intake budget, the base since 2026-10-18 (Pete; LESSONS 143)
                          kappa_mult=enable.get("kappa_mult", 1.0) if _num(enable.get("kappa_mult")) else 1.0,
                          ge_var=bool(enable.get("ge_var", True)), basal_own=bool(enable.get("basal_own", False)),
                          egp_sat=bool(enable.get("egp_sat", True)),   # default since 2026-10-18 (A5 review loop, LESSONS 196)
                          p2e=enable.get("p2e_cal") if _num(enable.get("p2e_cal")) else None,
                          prof_deliv=bool(enable.get("prof_deliv", True)),   # default since 2026-10-19 (LESSONS 250)
                          csf_own=bool(enable.get("csf_own", False)),
                          twin=bool(enable.get("twin", False)),
                          lvl_own=bool(enable.get("lvl_own", False)),
                          egp_own=bool(enable.get("egp_own", False)),   # L 769: per-person hepatic/peripheral split
                          basal_fit=bool(enable.get("basal_fit", False)),
                          gb_own=bool(enable.get("gb_own", True)),     # ON since L 818: each donor's MEASURED quiet-night glucose
                          suspend_own=bool(enable.get("suspend_own", True)),   # default since 2026-10-19 (LESSONS 232)
                          night_add=bool(enable.get("night_add", True)),   # night need added on top; default since 2026-10-19 (LESSONS 263)
                          night_own=bool(enable.get("night_own", False)),   # body night need from the donor's steady nights (LESSONS 251); off since 2026-10-19: the evening's own fat carries it (LESSONS 370)
                          basal_share=enable.get("basal_share") if _num(enable.get("basal_share")) else 0.42,
                          isf_blend=enable.get("isf_blend") if _num(enable.get("isf_blend")) else 0.0,
                          csf_w=enable.get("csf_w") if _num(enable.get("csf_w")) else 0.5,
                          isf_level=enable.get("isf_level") if _num(enable.get("isf_level")) else 1.0,
                          intake_own=bool(enable.get("intake_own")),
                          csf_geq=bool(enable.get("csf_geq", True)),
                          csf_lvl=enable.get("csf_lvl") if _num(enable.get("csf_lvl")) else 1.05,   # LESSONS 401
                          csf_lvl_keepg=bool(enable.get("csf_lvl_keepg")),
                          csf_sd_w=float(enable["csf_sd_w"]) if _num(enable.get("csf_sd_w")) else 1.0,   # L 632
                          strategy_ab=bool(enable.get("strategy_ab")),
                          strategy_temp=bool(enable.get("strategy_temp")),
                          prof_np=bool(enable.get("prof_np")))   # default since 2026-10-19 (LESSONS 358)   # default since 2026-10-19 (LESSONS 300)   # per-person gastric emptying, default on (Pete 2026-10-16, LESSONS 88)
        if enable.get("settings_mismatch") is False:      # ablation: the person tells Loop the truth
            P.settings.update(isf=P.truth["isf"], cr=P.truth["cr"], basal_uh=P.truth["basal_uh"])
        if enable.get("flat_basal_schedule"):
            # ablation: Loop's basal schedule is flat at the person's own daily mean; the body's need keeps its shape
            # (truth["basal_profile"] untouched), so this is the controller losing the day's shape, not the body
            P.settings["basal_profile"] = [1.0] * 24
        if _num(enable.get("preg_week")) and P.sex == "F" and 13 <= P.age <= 50:
            # X9: settings titrated to the need at the starting week (clinic care adjusts doses as pregnancy goes on), so
            # only the change inside the window is new to the controller
            from .modulators import Modulators
            n = Modulators.pregnancy_need(enable["preg_week"])
            P.settings.update(basal_uh=P.settings["basal_uh"] * n, isf=P.settings["isf"] / n, cr=P.settings["cr"] / n,
                              max_basal=P.settings["max_basal"] * n)
        run(P, days, out, binp, enable=enable, controller=controller, extra_flags=flags.get(P.name, flags.get("*", [])))
        return seed, "ok"
    except Exception as e:                                       # noqa: BLE001
        (Path(root) / f"v{seed:05d}.err").write_text(traceback.format_exc())
        return seed, f"FAIL {e}"[:200]


def _known_switches():
    """Every switch name the package can read, scanned from the source rather than listed, so it
    cannot drift from the code. Three forms: `enable.get("x")` / `"x" in enable`, a trait field a
    switch sets (`night_pro: bool = False`), and a modulator turned on by keyword (`menstrual=True`).

    A misspelled --enable name used to be accepted and the arm then ran as its own control without a
    word; that is what voided the ex_surge_mets arms (2026-11-01), the same trap as the --enable k=v
    check below. The scan is deliberately generous: a name it cannot see is a false error, which is
    worse than a name it lets through."""
    import re
    pats = [re.compile(r"""\.get\(\s*["']([a-z_0-9]+)["']|["']([a-z_0-9]+)["']\s+in\s+(?:enable|en)\b"""),
            re.compile(r"""enable\[\s*["']([a-z_0-9]+)["']"""),
            re.compile(r"^\s{4}([a-z][a-z_0-9]*)\s*:\s*[A-Za-z\[\"']", re.M),    # a trait field
            re.compile(r"\b([a-z][a-z_0-9]*)=(?:True|False)\b")]                  # a modulator default
    names = set()
    for f in Path(__file__).parent.rglob("*.py"):
        t = f.read_text()
        for pat in pats:
            for m in pat.findall(t):
                names |= {x for x in ((m,) if isinstance(m, str) else m) if x}
    return names


# experiment switches deleted on 2026-12-03 with their code (L 819); each arm stays reproducible from its own frozen tree
REMOVED = set("""kabs_m meal_lag ge_beta sg_rate sg_rate_tau sg_km sg_g0 sg_h_lo sg_h_lo_ins pro_g_own pro_shift ov_dur_own act_rho
meal_slow meal_wave2 meal_wave2_delay ge_spare ge_split ex_dur_cap unent_light unent_split entry_size_b kappa_ins ex_up_mult
cr_tau_off met_own""".split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed0", type=int, default=1000)
    ap.add_argument("--par", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--out", required=True)
    ap.add_argument("--templates", default=str(Path.home() / ".loop-eval/runs/2026-10-15-additive-templates/templates_pilot_resid_nr2.csv"))   # the reference's (L 818)
    # no host or home-directory path in committed code (AGENTS.md): LOOPEVAL_BIN, else this checkout's build.
    # Pass an immutable copy of the engine for a real arm (L 728) — the checkout's binary moves under you.
    ap.add_argument("--bin", default=os.environ.get(
        "LOOPEVAL_BIN", str(Path(__file__).resolve().parents[3] / ".build/release/loop-eval")))
    ap.add_argument("--controller", default="loop-main", choices=["loop-main", "loopalgorithm"])
    ap.add_argument("--disable", default="")
    ap.add_argument("--enable", default="", help="switches to turn ON (e.g. perfect_person, menstrual)")
    ap.add_argument("--flags-json", default="", help="candidate flags for LoopEval: {person name or '*': [flag, ...]} — paired candidate arms")
    ap.add_argument("--set", default="", help="numeric component overrides, e.g. meal_k=0.6 (multiplies meal kempt/kabs)")
    a = ap.parse_args()
    enable = {k: False for k in a.disable.split(",") if k}
    # a numeric override belongs in --set: in --enable it becomes a switch NAMED "k=v", the code's isinstance(..., float)
    # check fails, and the arm runs as its own control without a word (it voided the ex_surge_mets arms, 2026-11-01)
    bad = [k for k in (a.enable + "," + a.disable).split(",") if "=" in k]
    if bad: ap.error(f"--enable/--disable take switch names, not values: {bad}. Pass numeric overrides in --set.")
    if "resid" in (a.enable + "," + a.disable).split(","):
        ap.error("`resid` switches nothing: the residual layer was deleted on 2026-12-03 (L 798, 799). Drop it.")
    gone = sorted(set(k.split("=")[0] for k in (a.enable + "," + a.disable + "," + a.set).split(",") if k) & REMOVED)
    if gone: ap.error(f"removed in L 819 (declined / null experiments): {gone}. A removed key would run as its own control "
                      f"without a word; use the frozen tree that arm was measured on.")
    known = _known_switches()
    unknown = sorted({k.split("=")[0] for k in (a.enable + "," + a.disable + "," + a.set).split(",") if k}
                     - known - REMOVED)
    if unknown:
        import difflib
        hint = "; ".join(f"{u} -> {', '.join(difflib.get_close_matches(u, sorted(known), 3)) or 'no near match'}"
                         for u in unknown)
        ap.error(f"no such switch: {unknown}. An unknown name changes nothing, so the arm would run as its own "
                 f"control without a word. Near matches: {hint}")
    enable.update({k: True for k in a.enable.split(",") if k})
    enable.update({kv.split("=")[0]: float(kv.split("=")[1]) for kv in a.set.split(",") if "=" in kv})
    root = Path(a.out); root.mkdir(parents=True, exist_ok=True)
    json.dump(vars(a), open(root / "cohort.json", "w"), indent=1)
    flags = json.load(open(a.flags_json)) if a.flags_json else {}
    jobs = [(a.seed0 + i, a.days, str(root), a.templates, a.bin, enable, a.controller, flags) for i in range(a.n)]
    with ProcessPoolExecutor(a.par) as ex:
        for f in as_completed([ex.submit(_one, j) for j in jobs]):
            s, st = f.result(); print(f"v{s:05d} {st}", flush=True)
    from .validate import main as vmain
    sys.argv = ["validate", str(root)]
    vmain()


if __name__ == "__main__":
    main()
