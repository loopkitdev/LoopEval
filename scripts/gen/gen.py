"""The ICE generator (plant_v3, pilot ice_v32 pool) in closed loop: each donor's held-out last 28 days after one warm-up
day, the generator plant against the donor's deployed controller config.
  S=0 RUN_DIR=<run dir> RC=deployed|std ARMS=stock,gr2 [RECIPE=mu|v32] [ARMS_FILE=<run dir>/arms.py] [BIN=<engine>]
  [DONORS=a,b] [SEEDS=1] [PAR=6] [RC_MIXED=1]
  python3 scripts/gen/gen.py run|score
RC has no default and the run refuses to start without it (2026-12-24, project's ruling; ice LESSONS 360):
  std       every arm runs standard retrospective correction. Use for anything judged against GOALS.md -- current Loop /
            stock, gr2, B, a candidate's lift over them, any level quoted against the 70% target. GOALS.md defines
            current Loop as stock (no integral RC, no GBAF) and "as deployed" as a separate named arm, so an arm called
            stock or gr2 that inherited a donor's integral RC is misnamed.
  deployed  each donor's own recovered RC mode, i.e. the controller they really ran. Use on BOTH sides when comparing
            against what people actually ran: the measured-ICE anchor, field fidelity, the tier-3 change bar.
Until 2026-12-24 every arm silently inherited the deployed mode, so 45 of the 189 donors (23.8%) carried --integral-rc
--integral-rc-clamp even in arms labeled stock and gr2. Worth, on B, over the 39 of 166 affected donors that run:
TIR +2.28, t<70 +0.265, t<54 +0.117; over the whole bed TIR +0.54, t<70 +0.062 (frontier C83, job 877). It is a level
error, not a ranking one, EXCEPT where only one arm of a comparison is a Loop arm -- an external controller with no
integral RC of its own (Loop Adaptive) takes the flag on one side only, and then nothing survives the difference.
Every run writes controller_<TAG>.csv: the resolved controller per donor and arm (rc_deployed, rc_effective, strategy,
the full engine flag list), so what a run deployed is on disk and is never inferred from this code again. An RC mode
mixed with an earlier invocation's in the same run dir is refused unless RC_MIXED=1.
RECIPE (default mu) picks the generator:
  mu   the reference (ice base recipe since 2026-12-03): checkpoint v32oc<S>TcB2FGUCGLBGGSKaLKELpssq9lki, patient
       insulin gain 1.25 ramped over 90-160 mg/dL, own-IOB baseline, per-person mealtimes, meal size by hour and person
       size scale. Five trainings, S=0..4. Bundle ~/.loop-eval/gen-mu.
  v32  the earlier bundle (v32oc<S>TcB2FGUCGLBGGSKaLK, gain 1.0, S=0..1), kept so older results reproduce. ~/.loop-eval/gen-v32.
Run it with a Python that has torch: the plant inherits this interpreter. One RUN_DIR per experiment: scores go to
scores_<TAG>.csv.
Donors: those in the bundle's r2_multipliers.csv that also have a profile in the checkpoint and both full/<alias>/ and
steps/<alias>.parquet in the pool. A donor missing any of the three is skipped silently — the run line prints the count.
The plant reads ~50 further settings of its own from the environment (PLANT_*, PATIENT_INSULIN_GAIN*, DRAW_*, LEVEL_*,
GE_SG, SLOW_SCALE, ANNOUNCE, ...). The reference values are PLANT_ENV below; an arm overrides them through its env hook.
They are documented where they were measured, in docs/ice/LESSONS.md, and the bundle's plant/ tree is a FROZEN copy of
analysis/loopeval_analysis/ice_gen -- it does not follow this checkout, which is what keeps old results reproducible.
Scores: cgm_ / true_ TIR, t70, t54, mean (_c: clean time), insulin_u, and plant IOB at 54 crossings
(scoring.crossing_iob_stats; clean time, compression artifacts excluded: compare with cgm_t54_c, not cgm_t54).
Built-in arms: stock (Loop with no guard/runway, no slow RC and no GBAF, class 1; its RC follows RC above, so it is
"current Loop" under RC=std and "as deployed" only under RC=deployed), gr2 (the baseline: guard + runway 2, class 2), B (gr2 + slow RC B,
gain 0.10, clip 3; not slow RC as shipped), gr (guard + runway at the frozen constants, per-donor band k from sigma5_p50).
Any other arm is the experiment's own, in ARMS_FILE:
  arm(a, name, gr) -> None (built-in) | False (skip this donor) | [flags] | {"flags": [...], "env": {...}, "bin": ...,
  "class2": True (drop the class-1 emulation flags)}
  gr(a) is a fresh copy of the gr flag list. env overrides that arm's simulator and plant env (REGIME, ANNOUNCE, SG,
  ICE_TREE = the plant tree, ...); bin is an engine path. Keep the hook pure.
Inputs, each an env var:
  GEN_DATA (default ~/.loop-eval/gen-<RECIPE>): the generator bundle, everything the run reads besides donor data:
    checkpoints icegen_<TAG>.pt, config.csv, controller_curves.json, donor_extra_flags.json, eoff_map_oc.json,
    size_person_oc.json (v32) or size_person_e_s<S>.json, hour_person_mu_s<S>.json, size_hour_s<S>.json (mu), rc_mode.csv, sigma5_p50.json, r2_multipliers.csv, compression_layer.json, and plant/ (the
    frozen plant tree, not this checkout's analysis/). Its MANIFEST lists where each file came from, with md5s.
  ICE_ROOT (default ~/.loop-eval/ice_v32): the donor pool, steps/ and full/<alias>/.
  BIN (default this checkout's .build/release/loop-eval). A frozen engine for an arm: build a detached worktree of the
  commit and pass its binary as the arm's bin."""
import json, os, subprocess, sys, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../analysis"))
from loopeval_analysis.scoring import clean_mask, crossing_iob_stats
warnings.filterwarnings("ignore")
H = os.path.expanduser
RECIPE = os.environ.get("RECIPE", "mu")
if RECIPE not in ("mu", "v32"): raise SystemExit(f"RECIPE={RECIPE!r}: mu or v32")
RC = os.environ.get("RC")   # deliberately no default: see the RC section of the docstring, and ice LESSONS 360
if RC not in ("deployed", "std"):
    raise SystemExit(
        f"RC={RC!r}: set RC=deployed or RC=std explicitly -- there is no default.\n"
        "  RC=std       every arm runs standard retrospective correction. Use for anything judged against GOALS.md:\n"
        "               current Loop / stock, gr2, B, a candidate's lift over them, any level quoted against the 70% target.\n"
        "               GOALS.md defines current Loop as stock -- no integral RC, no GBAF -- and 'as deployed' as a separate,\n"
        "               named arm, so an arm called stock or gr2 that inherited a donor's integral RC is misnamed.\n"
        "  RC=deployed  each donor's own recovered RC mode (rc_mode.csv, else config.csv), i.e. the controller they really ran.\n"
        "               Use on BOTH sides when comparing against what people actually ran: the measured-ICE anchor, field\n"
        "               fidelity, the tier-3 change bar. A std arm against a deployed anchor puts the level error INTO the\n"
        "               difference the bar is scored on (frontier C83, job 877: 0.54 TIR / 0.062 t<70 over the bed,\n"
        "               2.28 / 0.265 on the 45 donors that deploy integral RC).")
GEN = H(os.environ.get("GEN_DATA", f"~/.loop-eval/gen-{RECIPE}"))
S = os.environ["S"]; HERE = os.path.abspath(H(os.environ["RUN_DIR"])); ROOT = H(os.environ.get("ICE_ROOT", "~/.loop-eval/ice_v32"))
TAG = f"v32oc{S}TcB2FGUCGLBGGSKaLK" + ("ELpssq9lki" if RECIPE == "mu" else ""); CKPT = f"{GEN}/icegen_{TAG}.pt"; OUT = f"{HERE}/runs_{TAG}"
# plant_v3 settings, read by the plant from its env
PLANT_ENV = dict(ICE_ROOT=ROOT, ICE_TREE=f"{GEN}/plant", PYTHONWARNINGS="ignore", IOBNET_COB="1", PUMPLESS="1",
                 BOLUSMASK="1", ARCH="m21", FEATS="m2i", LOWW="5", TRAIT_SD="3", PLANT_FEEDBACK="sample", PLANT_BGBAND_AFTER="1",
                 PLANT_FOLLOW_MIN="60", PLANT_EOFF_MAP=f"{GEN}/eoff_map_oc.json", PLANT_SIZE_PERSON=f"{GEN}/size_person_oc.json")
if RECIPE == "mu":   # ice LESSONS 241 and the base recipe: gain 1.25 ramped over 90-160, mealtimes and size by hour per training
    PLANT_ENV.update(PLANT_BASE_IOB_OWN="1", PATIENT_INSULIN_GAIN="1.25", PATIENT_INSULIN_GAIN_BG_POS="1",
                     PATIENT_INSULIN_GAIN_BG_LO="90", PATIENT_INSULIN_GAIN_BG_HI="160",
                     PLANT_SIZE_PERSON=f"{GEN}/size_person_e_s{S}.json", PLANT_HOUR_PERSON=f"{GEN}/hour_person_mu_s{S}.json",
                     PLANT_SIZE_HOUR=f"{GEN}/size_hour_s{S}.json")
PLANT_ARGS = f"--rewarm-h 24 --compression {GEN}/compression_layer.json --compression-scale 1"
BIN = H(os.environ.get("BIN", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.build/release/loop-eval")))

CONFIG = pd.read_csv(f"{GEN}/config.csv").set_index("alias")   # recovered deployed config (24 held-out donors)
CURVES = {k: v for k, v in json.load(open(f"{GEN}/controller_curves.json")).items() if not k.startswith("_")}
EXTRA_DONOR = {k: v for k, v in json.load(open(f"{GEN}/donor_extra_flags.json")).items() if not k.startswith("_")}   # GBAF, increments
# RC mode per donor and era, recovered by simulator from forecast match (docs/handoffs/2026-10-15-frontier-rc-switches.md)
RCM = pd.read_csv(f"{GEN}/rc_mode.csv").set_index("alias")
# per-donor sigma5 median (gr band k) and frontier's R2 donor list
SIG = json.load(open(f"{GEN}/sigma5_p50.json"))
M = pd.read_csv(f"{GEN}/r2_multipliers.csv").set_index("donor")
FLAGS = ["--candidate-counterfactual", "--no-mid-absorption-isf", "--no-gradual-transitions-gate", "--legacy-rc-decay",
         "--no-candidate-manual-bolus-from-recommendation", "--no-candidate-iob-adjust-manual-boluses", "--cgm-stale-guard-min", "5"]
CLASS1 = ("--no-mid-absorption-isf", "--no-gradual-transitions-gate", "--legacy-rc-decay")   # deployed Loop-main emulation


def window(a):
    end = pd.read_parquet(f"{ROOT}/steps/{a}.parquet", columns=["t1"]).t1.max().floor("D")
    return end - pd.Timedelta(days=28), end


def rc_window(a, w0, w1):
    """the recovered RC mode ('std' / 'ircc') covering most of [w0, w1); None when no std/ircc era overlaps it"""
    if a not in RCM.index or not isinstance(RCM.eras[a], str):
        return None
    cover = {}
    for era in RCM.eras[a].split(";"):
        mode, span = era.strip().split(" ")
        if mode not in ("std", "ircc"):
            continue
        d0, d1 = (pd.Timestamp(f"{w0.year}-{x}", tz="UTC") for x in span.split(".."))
        ov = (min(w1, d1 + pd.Timedelta(days=1)) - max(w0, d0)).total_seconds()
        if ov > 0:
            cover[mode] = cover.get(mode, 0) + ov
    return max(cover, key=cover.get) if cover else None


def donor_flags(a, w0, w1, rc_out=None):
    """the deployed controller: insulin curve, strategy (the window's majority mode), RC mode, GBAF / increments, disruptions

    The RC mode is the one place this function does not simply follow the deployment: under RC=std the integral-RC flags
    are left off whatever the donor ran, because an arm named for an algorithm is that algorithm (ice LESSONS 360).
    rc_out, when given, is filled with the resolved modes for controller_<TAG>.csv."""
    c = CONFIG.loc[a] if a in CONFIG.index else pd.Series(dict(strategy="bolus", rc="std")); f = []; cv = CURVES.get(a)
    rc = rc_window(a, w0, w1) or c.rc
    if cv and "from" not in cv:
        f += ["--controller-insulin-model", "custom", "--custom-insulin-duration-min", str(cv["duration_min"]), "--custom-insulin-peak-min", str(cv["peak_min"])]
    if cv and "from" in cv:
        f += ["--controller-insulin-switch", f"{cv['from']}={cv['duration_min']}/{cv['peak_min']}"]
    d = pd.read_csv(f"{ROOT}/full/{a}/decision_times.csv", usecols=["t", "mode"]); t = pd.to_datetime(d.t, utc=True, format="mixed")
    m = d["mode"][(t >= w0) & (t < w1)].value_counts()
    if (m.idxmax() if len(m) else c.strategy) == "temp":
        f.append("--temp-basal-strategy")
    rc_eff = rc if RC == "deployed" else "std"
    if rc_out is not None:
        rc_out.update(rc_deployed=rc, rc_effective=rc_eff, rc_source="rc_mode.csv" if rc_window(a, w0, w1) else "config.csv")
    if rc_eff in ("irc", "ircc"):
        f.append("--integral-rc")
    if rc_eff == "ircc":
        f.append("--integral-rc-clamp")
    f += EXTRA_DONOR.get(a, [])
    if os.path.exists(f"{ROOT}/full/{a}/disruptions.csv"):
        f += ["--outages-csv", f"{ROOT}/full/{a}/disruptions.csv"]
    return f


GBAF_VAL = ("--candidate-gbaf-low-anchor", "--candidate-gbaf-high-anchor", "--candidate-gbaf-factor-low", "--candidate-gbaf-factor-high")


def regime(f, env):
    """REGIME=ab: drops GBAF and the static temp-basal flag (automatic bolus at application factor 0.4 where the
    strategy is not given per cycle). Does NOT switch temp-basal cycles: the engine takes each cycle's strategy from
    the decision_times mode, which overrides the static flag."""
    if env.get("REGIME") != "ab": return f
    o, i = [], 0
    while i < len(f):
        if f[i] in ("--temp-basal-strategy", "--candidate-gbaf"): i += 1; continue
        if f[i] in GBAF_VAL: i += 2; continue
        o.append(f[i]); i += 1
    return o + ["--application-factor", "0.4"]


def gr(a):
    return ["--candidate-sigma-band-k", f"{min(1.0, 6.7 / SIG[a]) if SIG.get(a, 0) > 0 else 1.0:.3f}", "--candidate-sigma-band-cob-gate",
            "--candidate-postlow-rc-rise-scale", "0.3", "--candidate-postlow-window", "720", "--candidate-runway-fraction", "0.7",
            "--candidate-runway-cob-gate", "--candidate-runway-bg-min", "150"]


# gr2, the baseline (class 2), and B = gr2 + slow RC B (gain 0.10, clip 3; not slow RC as shipped): algo's canonical lists, 2026-12-14
GR2 = ["--candidate-sigma-band-k", "1.0", "--candidate-sigma-band-cob-gate", "--candidate-sigma-band-guard-only",
       "--candidate-postlow-rc-rise-scale", "0.3", "--candidate-postlow-window", "720", "--candidate-runway-fraction", "0.7",
       "--candidate-runway-cob-gate", "--candidate-runway-bg-min", "150", "--candidate-runway-cob-fade-g", "20"]
SLOW_RC_B = ["--candidate-slow-rc-tau-min", "1440", "--candidate-slow-rc-gain", "0.1", "--candidate-slow-rc-clip-mgdl", "3",
             "--candidate-slow-rc-min", "0.7", "--candidate-slow-rc-max", "1.3", "--candidate-slow-rc-schedule-feed",
             "--candidate-slow-rc-window-min", "4320"]
BUILTIN = {"stock": lambda a: [], "gr": gr, "gr2": lambda a: {"flags": list(GR2), "class2": True},
           "B": lambda a: {"flags": GR2 + SLOW_RC_B, "class2": True}}


HOOK = None
if os.environ.get("ARMS_FILE"):
    import importlib.util
    _sp = importlib.util.spec_from_file_location("arms", H(os.environ["ARMS_FILE"]))
    HOOK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(HOOK)


def spec(a, arm):
    """the arm for this donor: {"flags", "env", "bin"}, or None when it skips the donor"""
    s = HOOK.arm(a, arm, gr) if HOOK else None
    if s is None:
        if arm not in BUILTIN: raise KeyError(f"unknown arm {arm!r}: add it in ARMS_FILE")
        s = BUILTIN[arm](a)
    if s is False: return None
    s = {"flags": s} if isinstance(s, list) else dict(s)
    s["bin"] = H(s.get("bin") or BIN)
    s["env"] = env = {**os.environ, **PLANT_ENV, **{k: str(v) for k, v in s.get("env", {}).items()}}
    env["ICE_TREE"] = env["PYTHONPATH"] = H(env["ICE_TREE"])
    return s


def engine_flags(a, s, cut, end, rc_out=None):
    """exactly the flags run() passes the engine for this donor and arm, in order: the class-1/2 set, the resolved
    deployed controller under the arm's regime, then the arm's own. controller_<TAG>.csv is written from this same
    function, so the record is what was passed and not a second reading of this code."""
    return [*[f for f in FLAGS if not (s.get("class2") and f in CLASS1)],
            *regime(donor_flags(a, cut, end, rc_out), s["env"]), *s["flags"]]


def controller_rows(donors, arms):
    """one row per donor and arm: the resolved controller, for controller_<TAG>.csv"""
    rows = []
    for arm in arms:
        for a in donors:
            s = spec(a, arm)
            if s is None: continue
            cut, end = window(a); rc = {}
            f = engine_flags(a, s, cut, end, rc)
            rows.append(dict(alias=a, arm=arm, rc_setting=RC, **rc, strategy="temp" if "--temp-basal-strategy" in f else "bolus",
                             integral_rc=int("--integral-rc" in f), integral_rc_clamp=int("--integral-rc-clamp" in f),
                             regime=s["env"].get("REGIME", ""), class2=int(bool(s.get("class2"))), bin=os.path.basename(s["bin"]),
                             engine_flags=" ".join(f)))   # not "flags": that name shadows DataFrame.flags on the reader's side
    return pd.DataFrame(rows)


def write_controller_csv(donors, arms):
    """write the resolved controller for this run, and refuse an RC mode mixed with an earlier invocation's in the
    same run dir -- the arms of one comparison have to share a controller (set RC_MIXED=1 to override deliberately)."""
    path = f"{HERE}/controller_{TAG}.csv"
    new = controller_rows(donors, arms)
    if os.path.exists(path):
        old = pd.read_csv(path)
        other = sorted(set(old.rc_setting.astype(str)) - {RC})
        if other and not os.environ.get("RC_MIXED"):
            raise SystemExit(f"{path} already holds RC={other} and this run is RC={RC}: the arms of one comparison must "
                             f"share an RC mode (scores_{TAG}.csv pools them). Use a new RUN_DIR, or RC_MIXED=1 if the "
                             "mixture is deliberate and the arm names say so.")
        new = pd.concat([old[~old.set_index(["alias", "arm"]).index.isin(new.set_index(["alias", "arm"]).index)], new])
    os.makedirs(HERE, exist_ok=True); new.to_csv(path, index=False)
    print(f"controller_{TAG}.csv: {len(new)} rows, RC={RC}, "
          f"{int((new.rc_setting.eq(RC) & new.integral_rc.eq(1)).sum())} donor-arms with integral RC", flush=True)


def run(a, arm, seed):
    cut, end = window(a)
    log = f"{OUT}/{a}_{arm}_{seed}.parquet"
    if os.path.exists(log): return log
    s = spec(a, arm)
    if s is None: return None
    os.makedirs(OUT, exist_ok=True); env = s["env"]
    plant = (f"cd {env['ICE_TREE']} && OMP_NUM_THREADS=1 {sys.executable} -m loopeval_analysis.ice_gen.plant_v3 --alias {a} "
             f"--ckpt {CKPT} --seed {seed} --log {log} {PLANT_ARGS}")
    p = subprocess.run([s["bin"], "simulate", "--data-dir", f"{ROOT}/full/{a}", "--start", (cut - pd.Timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "--end", end.strftime("%Y-%m-%dT%H:%M:%SZ"), "--trace-out", f"{log}.trace.json",
                        *engine_flags(a, s, cut, end),
                        "--plant-behavior", "--external-plant", plant],
                       capture_output=True, text=True, env=env)
    if os.path.exists(f"{log}.trace.json"): os.remove(f"{log}.trace.json")
    if not os.path.exists(log): raise RuntimeError(f"{a} {arm}: {p.stderr[-400:]}")
    return log


def outc(bg, keep):
    bg = np.asarray(bg, float); ok = np.isfinite(bg)
    o = {}
    for lab, k in (("", ok), ("_c", ok & keep)):
        b = bg[k]; o.update({f"tir{lab}": 100 * ((b >= 70) & (b <= 180)).mean(), f"t70{lab}": 100 * (b < 70).mean(),
                             f"t54{lab}": 100 * (b < 54).mean(), f"mean{lab}": b.mean()})
    return o


def score(a, arm, seed):
    log = f"{OUT}/{a}_{arm}_{seed}.parquet"
    if not os.path.exists(log): return None
    cut, end = window(a); lg = pd.read_parquet(log); lg = lg[lg.t1 > cut]
    keep = clean_mask(pd.read_parquet(f"{ROOT}/steps/{a}.parquet"), cut)(lg.t1)
    art = ((lg.comp != 0) | lg.comp_missing).to_numpy()
    r = dict(alias=a, arm=arm, seed=seed)
    r.update({f"cgm_{k}": v for k, v in outc(lg.bg1, keep & ~art).items()})
    r.update({f"true_{k}": v for k, v in outc(lg.bg1 - lg.e - lg.comp, keep).items()})
    t = lg.set_index("t1")   # plant IOB at downward 54 crossings on CGM, as frontier scores it (n_cross54, iob_cross54_med, ...)
    r.update(crossing_iob_stats(t.bg1, t.iob, exclude=pd.Series(~keep | art, index=t.index)))
    r["insulin_u"] = pd.DataFrame(json.load(open(f"{log}.doses.json"))).volume.sum() / ((lg.t1.max() - lg.t1.min()).total_seconds() / 86400)
    return r


if __name__ == "__main__":
    import torch
    people = torch.load(CKPT, map_location="cpu", weights_only=False)["people"]
    donors = [a for a in M.index if a in people and os.path.isdir(f"{ROOT}/full/{a}") and os.path.exists(f"{ROOT}/steps/{a}.parquet")]
    if os.environ.get("DONORS"): donors = [a for a in donors if a in os.environ["DONORS"].split(",")]
    arms = os.environ["ARMS"].split(","); seeds = range(int(os.environ.get("SEEDS", 1)))
    try: os.nice(10)   # sims and plants inherit it
    except PermissionError: pass   # already at the limit (a runner at nice 20; macOS refuses a further increment)
    if sys.argv[1] == "run":
        jobs = [(a, arm, s) for s in seeds for arm in arms for a in donors if spec(a, arm) is not None]
        print(f"{TAG}: {len(donors)} donors, {len(jobs)} runs, RC={RC}", flush=True)
        write_controller_csv(donors, arms)
        def go(j):
            try: run(*j)
            except Exception as ex: print("FAILED", j, str(ex)[-300:], flush=True)
        with ThreadPoolExecutor(int(os.environ.get("PAR", 6))) as ex: list(ex.map(go, jobs))
        print("runs done", flush=True)
    else:
        with ThreadPoolExecutor(8) as ex:
            rows = [r for r in ex.map(lambda j: score(*j), [(a, arm, s) for s in seeds for arm in arms for a in donors]) if r]
        pd.DataFrame(rows).to_csv(f"{HERE}/scores_{TAG}.csv", index=False); print(len(rows), "scored")
