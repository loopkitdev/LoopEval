"""External plant (protocol v2) driven by the v3 meal-event generator.

Run with `simulate --candidate-counterfactual --plant-behavior --external-plant ...`. Each sample t:
  1. inputs from the plant's own world (BG as a CGM reports it, background ICE, current pulse
     rate, meal history, its own actions, clock) -> the generator
  2. background ICE ~ the model
  3. a meal anchor? -> ONE draw sets the pulse (size, peak, duration, absorption onset) AND the
     person's actions for it (carb entry: when, how much logged; bolus: when, calculator ratio or
     override units). Pulse and actions are scheduled from that draw, so they cannot drift apart.
  4. a correction bolus (no meal)? -> calculator ratio or override units
  5. ICE(t) = background + sum of active pulses (kernel.py: each integrates to its size and ends)
  6. BG(t) = BG(t_prev) + (ICE - ISF_tdd * insulin absorption) * dt
  7. with --noise: the CGM reports BG + e, e the person's level noise (noise.py); the generator, Loop
     and the scores all see the reported value, and the logged ICE is the reported one
  7a. with --compression: the CGM also reports compression artifacts (sensor.CompressionLayer), an offset on
     the reported value only; readings the sensor withholds are sent as null (no reading: the engine keeps them
     out of Loop's glucose history, b09888b) and marked in the log; artifact time is left out of the scores
  7b. with --slow: background ICE += u(t), the person's persistent slow level (slow.py)
  8. actions now due -> reply {"carbs": [...], "boluses": [...]}
Warmed up on the real 24 h before the first request (real meals still absorbing carry over).

  python -m loopeval_analysis.ice_gen.plant_v3 --alias i005 --ckpt icegen_v3.pt --log out.parquet
"""
from __future__ import annotations

import argparse
import os
import zlib
import json
import sys

import numpy as np
from scipy.special import ndtr
import pandas as pd
import torch

from . import dataset_v3 as D3
from .dataset import ICE_SCALE
REC_ZERO_U = D3.REC_ZERO
# PLANT_IOBNET_SCALE (diagnostic): scales the pending-insulin input the network sees (iob_net); 0 hides it (LESSONS 145)
IOBNET_SCALE = float(os.environ.get("PLANT_IOBNET_SCALE", "1"))
# PLANT_BASE_IOB_OWN=1: the basal-level IOB under iob_net is the median of this run's own IOB at 02-05 local
# over its last 3 nights, so a settings arm's basal is its own baseline (not the record's) (ice LESSONS 174, 191)
BASE_IOB_OWN = os.environ.get("PLANT_BASE_IOB_OWN") == "1"
from .extract import MODELS, RAPID_ACTING_ADULT
from .kernel import params, rate, remaining
from .model_v3 import ICEGenV3
from .model_v3j import ICEGenV3J, ICEGenV3K
from .model_v3m import ICEGenV3M, ICEGenV3M3, ICEGenV3M4, ICEGenV3M5, ICEGenV3M6, ICEGenV3M7, ICEGenV3M8, ICEGenV3M9, ICEGenV3M10, ICEGenV3M11, ICEGenV3M12, ICEGenV3M13, ICEGenV3M14, ICEGenV3M15, ICEGenV3M16, ICEGenV3M17, ICEGenV3M18, ICEGenV3M19, ICEGenV3M20, ICEGenV3M21, ICEGenV3M22, ICEGenV3M23, ICEGenV3M24
from .model_v4 import ICEGenV4, ICEGenV4R

# ---- the architecture table: ONE copy of the order, flags derived from it ----------------------
# Capabilities accrete along the chain - each of the four membership tuples this replaced was "this
# architecture or any later one" - so a flag is a threshold into ARCH_CLASSES rather than a list to
# re-type. Every class declares its own `arch` (asserted below, 27 of 27 as of 2026-12-16); ICEGenV3
# declares none, because a plain-v3 checkpoint carries no `arch` key at all - it is the one
# legitimate user of the old silent default (ice LESSONS 305, review TIDEPOOL-336).
ARCH_CLASSES = (ICEGenV3J, ICEGenV3K, ICEGenV3M, ICEGenV3M3, ICEGenV3M4, ICEGenV3M5, ICEGenV3M6,
                ICEGenV3M7, ICEGenV3M8, ICEGenV3M9, ICEGenV3M10, ICEGenV3M11, ICEGenV3M12,
                ICEGenV3M13, ICEGenV3M14, ICEGenV3M15, ICEGenV3M16, ICEGenV3M17, ICEGenV3M18,
                ICEGenV3M19, ICEGenV3M20, ICEGenV3M21, ICEGenV3M22, ICEGenV3M23, ICEGenV3M24,
                ICEGenV4, ICEGenV4R)
NET = {c.arch: c for c in ARCH_CLASSES}
NET["v3"] = ICEGenV3
ARCH_ORDER = {c.arch: i for i, c in enumerate(ARCH_CLASSES)}
# Documents an invariant; it passes today and is here so a renamed class cannot quietly desync the
# key from the attribute. It is not catching a known defect.
assert not [k for k, c in NET.items() if k != "v3" and getattr(c, "arch", None) != k], \
    "generator class declares an arch that is not its loader key"
from . import dataset_v3m3 as D3M3
from . import dataset_v3m as D3M
from .noise import LevelNoise
from .plant import GAP_H
from .slow import SlowLevel
from .sensor import CompressionLayer
from .plant import ROOT, Insulin, _ts, LOW, HIGH

WARMUP = 288


def mdn_quantile(params, k, q):
    """Inverse CDF of a 1-D Gaussian mixture (logits, means, log sds) at probability q, by bisection."""
    lg, mu, ls = [t.double().numpy() for t in params.split(k, -1)]
    w = np.exp(lg - lg.max()); w /= w.sum(); sd = np.exp(np.clip(ls, -5, 3))
    lo, hi = float((mu - 8 * sd).min()), float((mu + 8 * sd).max())
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if float((w * ndtr((mid - mu) / sd)).sum()) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


class PlantV3:
    def __init__(self, alias, ckpt, seed=0, feedback="mean", noise=None, rewarm_h=0.0, slow=None, compression=None):
        # every random stream is per donor: seeded from the rollout seed AND the donor. Seeded from the rollout seed alone, every
        # donor on a seed shared one slow-level path and one stream of uniforms for its event draws, so all generated people
        # moved together (slow level +2.55 mg/dL/h averaged over 72 runs, standard error 0.26) and pooled results were not
        # independent across donors. PLANT_SHARED_SEED=1 restores the old behavior.
        if os.environ.get("PLANT_SHARED_SEED") != "1":
            seed = int(seed) * 1_000_003 + zlib.crc32(alias.encode()) % 1_000_003
        torch.manual_seed(seed); np.random.seed(seed % (2 ** 32))
        # what the generator sees as its own last background ICE: "sample" (the noisy draw) or
        # "mean" (the predictive mean). Fed its own noisy draws, the head reads them as volatility,
        # widens, and the background ICE spread runs away (i005: p5/p95 -289/340 vs real -69/177).
        self.feedback = feedback
        self.couple_meal_bolus = False
        self.alias = alias
        P = pd.read_csv(ROOT / "persons.csv").set_index("alias")
        self.isf, self.tdd = float(P.isf_tdd[alias]), float(P.tdd[alias])
        self.act_typ = self.tdd / 24.0                                  # the person's typical insulin activity, U/h
        d = ROOT / "full" / alias
        therapy = json.load(open(d / "therapy.json"))
        self.ins = Insulin(MODELS.get(therapy.get("insulinType"), RAPID_ACTING_ADULT))
        self.doses_real = json.load(open(d / "doses.json"))
        self.carbs_real = json.load(open(d / "carbs.json"))
        self.steps = pd.read_parquet(ROOT / "steps" / f"{alias}.parquet")
        self.follow_disrupted = True   # --no-follow-disrupted turns it off
        # PLANT_FOLLOW_MIN=<m>: follow the field only through disruption runs of at least m minutes. 85% of runs are under
        # 30 min (median 10, ~3.6 a day, up to 15 for some donors); following each one snapped generated glucose onto the
        # field's several times a day, jumps Loop saw as real (LESSONS 108). 0 = every disrupted step (the old behavior).
        fm = float(os.environ.get("PLANT_FOLLOW_MIN", "0"))
        dis = self.steps.disrupted.astype(bool).to_numpy(); run = np.zeros(len(dis)); i = 0
        while i < len(dis):
            if dis[i]:
                j = i
                while j < len(dis) and dis[j]:
                    j += 1
                run[i:j] = self.steps.dt.to_numpy()[i:j].sum(); i = j
            else:
                i += 1
        self.follow_mask = dis & (run >= fm)
        # PATIENT_INSULIN_GAIN g: insulin activity away from the person's typical rate (TDD / 24 U/h) lowers glucose at g times the
        # ISF_tdd rule. In fasting overnight hours real background ICE rises with insulin activity (slope +0.43, 163 donors;
        # confounded by Loop reacting to ICE), and the field moved 0.6-0.9x what replay predicted for real settings edits (LESSONS
        # 40): the rule likely overstates the effect of insulin the person did not get in the field. Replay is unaffected.
        self.ins_gain = float(os.environ.get("PATIENT_INSULIN_GAIN", "1"))
        # PATIENT_INSULIN_GAIN_TAU=<h>: apply the gain to sustained changes only, the person's own insulin activity averaged over
        # ~tau hours (exponential) against the typical rate; each bolus pulse then acts at the ISF_tdd rule the ICE was
        # extracted at. Unset: the gain applies to every deviation from the typical rate (ice LESSONS 210-211).
        self.ins_gain_tau = float(os.environ.get("PATIENT_INSULIN_GAIN_TAU", "0"))
        self.act_ema = self.act_typ
        # PATIENT_INSULIN_GAIN_BG_LO / _HI: the gain ramps from 1 at plant glucose <= LO to its full value at >= HI. At the full
        # gain generated lows last twice the field's (insulin too strong where the person is defending a low) and the change in
        # t<70 after settings edits reads ~1.7x the field; 90 / 160 brings it to ~1.4x on five trainings (ice LESSONS 223, 225).
        self.gain_lo = float(os.environ.get("PATIENT_INSULIN_GAIN_BG_LO", "nan")); self.gain_hi = float(os.environ.get("PATIENT_INSULIN_GAIN_BG_HI", "nan"))
        # PATIENT_INSULIN_GAIN_BG_POS=1: ramp only insulin above the typical rate; a cut or suspension keeps the full gain at
        # every glucose. Ramping both sides weakened suspensions near a low and lengthened lows without carb entries (ice LESSONS 230, 232).
        self.gain_pos = os.environ.get("PATIENT_INSULIN_GAIN_BG_POS") == "1"
        # PLANT_AUTO_AF=<f> (auto-bolus donors): the engine decides the automatic dose at a decision without that decision's
        # plant boluses, so a calculator bolus lands on top of ~f x the recommendation (handoff
        # 2026-10-15-simulator-plant-bolus-autodose). Until the engine orders them, ask for ratio - f so the step totals ~ratio x rec.
        self.auto_af = float(os.environ.get("PLANT_AUTO_AF", "0"))
        self.bgband_after = os.environ.get("PLANT_BGBAND_AFTER") == "1"   # apply calib_bg_band after feedback
        self.fb_lambda = float(os.environ.get("PLANT_FB_LAMBDA", "1"))   # with feedback=sample: share of the draw's deviation fed back
        # PLANT_RATIO_MAP=<json> (build_ratio_map.py): map a drawn calculator ratio through its generated quantile onto the
        # field's ratio distribution at the size of the recommendation it will meet (LESSONS 109)
        rm = os.environ.get("PLANT_RATIO_MAP")
        self.ratio_map = json.load(open(rm)) if rm else None
        self.rec_now = float("nan")
        self.zero_units = os.environ.get("PLANT_ZERO_UNITS", "0") == "1"
        self.ratio_cap = float(os.environ.get("PLANT_RATIO_CAP", "inf"))   # diagnostic: cap on calculator ratios (LESSONS 109)
        self.eoff_scale = float(os.environ.get("PLANT_EOFF_SCALE", "1"))   # diagnostic: scale entry -> pulse onset delay
        em = os.environ.get("PLANT_EOFF_MAP"); self.eoff_map = json.load(open(em)) if em else None   # build_eoff_map.py
        self.eatfirst_q = float(os.environ.get("PLANT_EATFIRST", "0")); self.rng_ef = np.random.default_rng(zlib.crc32(f"{alias}-ef-{seed}".encode()))
        sz = os.environ.get("PLANT_SIZE_MAP"); self.size_map = json.load(open(sz)) if sz else None   # build_size_map.py
        sp_ = os.environ.get("PLANT_SIZE_PERSON")
        self.size_person = float(json.load(open(sp_)).get(alias, 1.0)) if (sp_ and os.environ.get("DRAW_PERSON") in (None, "")) else 1.0
        # monthly-cycle dial (off by default): the person's insulin need swings on a 28-day sinusoid, amplitude MONTH_CYCLE x their
        # typical insulin action (ISF x TDD/24, mg/dL/h) added to background ICE, random phase per run
        self.mc_amp = float(os.environ.get("MONTH_CYCLE", "0"))
        self.mc_phase = float(np.random.default_rng(seed + 32452843).uniform(0, 2 * np.pi))
        # PLANT_REAL_BG=1 (diagnostic): background ICE from the field at the same time (measured ICE minus labeled pulses),
        # meals and behavior still generated; steps with no real value keep the draw
        self.real_bg = None
        # True only for the FIELD substitution: that series is the person's whole background, so this run's model
        # background calibrations (near_low_bgice, calib_bg_band, calib_level, calib_level_band) must not ride on top
        # of it. They were fitted to correct the model's own draw. PLANT_BG_FILE substitutes a model draw and keeps
        # them (ice LESSONS 355).
        self.real_bg_field = False
        if os.environ.get("PLANT_REAL_BG") == "1":
            self.real_bg_field = True
            from .dataset import to_grid
            from .kernel import reconstruct
            g_ = to_grid(self.steps); mr_ = pd.read_parquet(ROOT / "meals" / f"{alias}.parquet")
            pu_ = reconstruct(g_.index, mr_, self.isf / (500 / self.tdd)) if len(mr_) else 0.0
            self.real_bg = pd.Series(g_.ice.to_numpy() - pu_, index=g_.index)
        # PLANT_BG_FILE=<parquet> (diagnostic): background ICE read from an earlier run's log (bgice_draw, the value the model
        # drew there; bgice if that column is absent) instead of drawn here. The open-loop counterpart of PLANT_REAL_BG: the
        # same substitution with a generated series in place of the field's, so an arm pair differs only in the background's
        # shape and not in how it answers this run's glucose. Steps the file does not cover keep the draw.
        bf_ = os.environ.get("PLANT_BG_FILE")
        if bf_:
            b_ = pd.read_parquet(bf_)
            if "alias" in b_:
                b_ = b_[b_.alias == alias]
            col = "bgice_draw" if "bgice_draw" in b_ else "bgice"
            # on the same 5-min grid the field path uses, since that is what the lookup below asks for; a log can hold
            # more than one sample in a slot (the engine's cycle and its CGM sample), and the first of them stands for it
            self.real_bg = (pd.Series(b_[col].to_numpy(float), index=pd.DatetimeIndex(b_.t1).floor("5min"))
                            .groupby(level=0).first().sort_index())
        # bgice_rho > 0: successive background-ICE draws share an AR(1) quantile (5-min coefficient). Independent draws are
        # near white (lag-5 autocorrelation 0.26-0.31, lag-10 ~0) where real background ICE is 0.48 / 0.19 (median of 41
        # donors), and integrated they made generated glucose 1.3-2.3x rougher than real CGM at 5 min
        self.bgice_rho = float(os.environ.get("BGICE_RHO", "0")); self.bg_z = 0.0
        # PLANT_DAMP_K / PLANT_DAMP_TAU (LESSONS 135): mean reversion of the background's slow drift. Each draw minus K x an EMA
        # (time constant TAU min) of its deviation from the exogenous baseline + defense, fed back and seen by the body; the
        # 5-min structure is left alone. Off by default.
        self.damp_k = float(os.environ.get("PLANT_DAMP_K", "0")); self.damp_tau = float(os.environ.get("PLANT_DAMP_TAU", "180"))
        # PLANT_DAMP_SLOW_H > 0: band-pass, damp only the EMA's departure from a slower EMA (hours) of the same deviation, so the
        # day-scale level the closed-loop calibrations were fitted on stays (LESSONS 135: plain damping moved it 22 mg/dL down)
        self.damp_slow_h = float(os.environ.get("PLANT_DAMP_SLOW_H", "0"))
        self.damp_e = 0.0; self.damp_s = None
        self.rng_z = np.random.default_rng(seed + 104729)
        self.rng_v4 = np.random.default_rng(seed + 7_368_787); self.seed_v4 = seed % 2_147_483_647
        self.xlog = [] if os.environ.get("PLANT_XLOG") else None   # PLANT_XLOG=1: write the inputs fed each step beside the log
        self.base_iob = D3.basal_iob(self.steps)
        self.own_night_iob = []
        bd = pd.read_parquet(ROOT / "bolus_decisions.parquet"); self.bd_real = bd[bd.alias == alias]
        self.meals_real = pd.read_parquet(ROOT / "meals" / f"{alias}.parquet")
        self.corr_real = pd.read_parquet(ROOT / "meals" / f"{alias}_corrections.parquet")
        ck = torch.load(ckpt, map_location="cpu", weights_only=False)
        self.ge_sg = float(os.environ.get("PLANT_GE_SG", ck.get("ge_sg", 0.0)))
        os.environ["GE_SG"] = str(ck.get("ge_sg", 0.0))   # the warm-up history is built as the network was trained
        # iob_net net of entered carbs on board (dataset_v3m3.iob_net, LESSONS 145): as trained; PLANT_IOBNET_COB overrides
        cm = {True: "1", False: "0", None: "0"}.get(ck.get("iobnet_cob"), str(ck.get("iobnet_cob")))   # older checkpoints: bool
        self.iobnet_cob = os.environ.get("PLANT_IOBNET_COB", cm)
        os.environ["IOBNET_COB"] = cm
        self.bg_bolus = ck.get("calib_bg_bolus")   # bolus heads by glucose band (calibrate_bolus_bg.py)
        es = ck.get("calib_entry_state")
        self.entry_state = (np.asarray(es["bands"]), np.asarray(es["trends"]), np.asarray(es["offset"])) if es else None
        ws = ck.get("calib_bwith_state")   # calibrate_bwith_state.py (LESSONS 122)
        self.bwith_state = (np.asarray(ws["bands"]), np.asarray(ws["trends"]), np.asarray(ws["offset"])) if ws else None
        mk = ck.get("calib_meal_kernel")   # closed-loop meal-response kernel after each meal bolus (calibrate_meal_kernel.py, LESSONS 111)
        # PLANT_MEAL_KERNEL_SCALE / _NEAR_LOW_SCALE / _BG_BAND_SCALE (diagnostic, default 1, 0 = off): the ablation
        # switches the LESSONS 285 bisection needs, in the pattern of PLANT_LOW_KERNEL_SCALE above
        self.meal_kernel = np.asarray(mk["k"], float) * float(os.environ.get("PLANT_MEAL_KERNEL_SCALE", "1")) if mk else None; self.mk_step = (mk or {}).get("step_min", 5); self.meal_bolus_t = []
        lk = ck.get("calib_low_kernel")   # closed-loop low-response kernel after each entry below 70 (calibrate_low_kernel.py, LESSONS 136)
        self.low_kernel = np.asarray(lk["k"], float) * float(os.environ.get("PLANT_LOW_KERNEL_SCALE", "1")) if lk else None
        self.lk_thr = float((lk or {}).get("thr", 70.0)); self.lk_ref = pd.Timedelta(minutes=(lk or {}).get("ref_min", 120))
        self.lk_t = None; self.lk_prev_bg = None
        # calib_low_kernel_iob: an extra low-response kernel chosen at the entry below 70 by the insulin acting (by="effect": ISF x
        # insulin activity, mg/dL/h) or by insulin on board (by="iob"); real people size their rescue to the insulin acting
        # (calibrate_low_kernel_iob.py, ice LESSONS 236). PLANT_LOW_KERNEL_IOB=0 turns it off, _SCALE scales it.
        lki = ck.get("calib_low_kernel_iob") if os.environ.get("PLANT_LOW_KERNEL_IOB", "1") != "0" else None
        self.lki = (np.asarray(lki["edges"], float), np.asarray(lki["k"], float) * float(os.environ.get("PLANT_LOW_KERNEL_IOB_SCALE", "1"))) if lki else None
        self.lki_row = None; self.lki_by = (lki or {}).get("by", "iob")   # by "effect": keyed on ISF x insulin activity at the crossing
        hk = ck.get("calib_high_kernel")   # the same after each crossing above 250 (calibrate_low_kernel.py HIGH=1)
        self.high_kernel = np.asarray(hk["k"], float) * float(os.environ.get("PLANT_HIGH_KERNEL_SCALE", "1")) if hk else None
        self.hk_thr = float((hk or {}).get("thr", 250.0)); self.hk_ref = pd.Timedelta(minutes=(hk or {}).get("ref_min", 120)); self.hk_t = None
        # An UNRECOGNIZED arch used to fall through to ICEGenV3 - a different model family, with every
        # capability flag then False and no `features=` kwarg, and nothing said so. Raise instead; the
        # default survives only for a checkpoint with no arch key, which is what plain v3 looks like.
        arch = ck.get("arch")
        if arch is None:
            arch = "v3"
            print("ICE plant: checkpoint carries no 'arch' key -> loading ICEGenV3", flush=True)
        elif arch not in NET:
            raise ValueError(f"unknown generator arch {arch!r} (known: {sorted(NET)}). The trainer "
                             "that writes this key lives outside the repo, so a new architecture has "
                             "to be added to ARCH_CLASSES before its checkpoints can load.")
        Net, _i = NET[arch], ARCH_ORDER.get(arch, -1)
        self.v3m, self.v3m3 = _i >= ARCH_ORDER["v3m"], _i >= ARCH_ORDER["v3m3"]
        self.v4 = _i >= ARCH_ORDER["v4"]     # entries and boluses drawn as their own events (dataset_v3m)
        self.net = (Net(len(ck["features"]), len(ck["people"]), features=list(ck["features"]))
                    if _i >= ARCH_ORDER["v3m9"] else Net(len(ck["features"]), len(ck["people"])))
        self.net.load_state_dict(ck["state"]); self.net.eval()
        self.features = list(ck["features"]); self.F = {f: i for i, f in enumerate(self.features)}
        self.drop = list(ck.get("drop", []))
        self.pid = torch.tensor([ck["people"].index(alias)])
        # DRAW_PERSON=<seed>: a new person drawn from the population, not the host donor. The host supplies only the deployed
        # controller, insulin and warm-up context; the person's profile (and explicit trait) vector is another trained person's,
        # jittered (DRAW_MODE=gauss: a Gaussian fitted to all trained people's), and nothing personal to the host is used (no per-person calibrations, population
        # slow-state scale). For the generalization check: drawn people should match the real population's spread and co-variation.
        self.drawn = os.environ.get("DRAW_PERSON") not in (None, "")
        # closed-loop level calibration (calibrate_level.py, Pete 2026-10-15): the model's own noise ratchets its background
        # level up in closed loop (LESSONS 76-77, cause known, structural fixes 78-86 not clean); a per-person offset
        # (mg/dL/h) measured on the TRAINING window is subtracted from each draw. Drawn people get the population median.
        cl = ck.get("calib_level", {})
        self.level_off = float(os.environ.get("LEVEL_OFF", cl.get("_median", 0.0) if self.drawn else cl.get(alias, cl.get("_median", 0.0))))
        self.level_off += float(os.environ.get("LEVEL_ADD", "0"))   # per-run shift on top (pre-window enrolment, LESSONS 144)
        # by clock band (calib_level_band: {alias or "_median": [offset 00-06, 06-12, 12-18, 18-24]}); added to level_off
        # behavior-head logit offsets by clock band (00-06 / 06-12 / 12-18 / 18-24), pooled (calibrate_band.py): the pooled
        # calibration matches each head's daily total but not its daily profile (night meals 1.13x, entries 5x, LESSONS 94)
        self.calib_band = dict(ck.get("calib_band", {}))
        if not self.drawn and alias in ck.get("calib_band_person", {}):   # per-person daily rhythm (fit_traits_band.py)
            self.calib_band.update(ck["calib_band_person"][alias])
        cb = ck.get("calib_level_band", {})
        self.level_band = cb.get("_median") if self.drawn else cb.get(alias, cb.get("_median"))
        # PLANT_LEVEL_BAND_SCALE (diagnostic, default 1, 0 = off): this term had no switch, so the registered all-off
        # control of the body bisection ran with the largest single term in the arm still on (ice LESSONS 355)
        if self.level_band is not None:
            self.level_band = [v * float(os.environ.get("PLANT_LEVEL_BAND_SCALE", "1")) for v in self.level_band]
        # PLANT_HOUR_PERSON (ice LESSONS 241): per-person hour-of-day logit offsets for the meal / entry heads, so a person eats
        # and logs at their own hours ({alias: {head: [24]}}, fit_hour.py); off when unset or the person is drawn
        hp_ = os.environ.get("PLANT_HOUR_PERSON"); self.hour_person = (json.load(open(hp_)).get(alias) if (hp_ and not self.drawn) else None)
        # PLANT_SIZE_HOUR (ice LESSONS 241): per-person meal-size-by-hour log offsets ({alias: [24]}, size_hour.py), applied to every
        # pulse size; centered on the person's meal hours so their overall size (PLANT_SIZE_PERSON) is unchanged
        sh_ = os.environ.get("PLANT_SIZE_HOUR"); self.size_hour = (json.load(open(sh_)).get(alias) if (sh_ and not self.drawn) else None)
        # PLANT_ENTRY_SIZE_GAIN="15:1.15[,60:1.1]" (ice LESSONS 365, a probe, off by default): scale the pulse of a meal STARTED BY AN
        # ENTRY by the grams entered (factor of the highest threshold the entry reaches). Entry and bolus are untouched, so it moves
        # glucose appearance per gram entered and nothing else.
        eg_ = os.environ.get("PLANT_ENTRY_SIZE_GAIN", "")
        self.entry_size_gain = sorted(((float(a_), float(b_)) for a_, b_ in (kv.split(":") for kv in eg_.split(",") if kv)), reverse=True)
        self.hour_now = 12.0
        self.announce = float(os.environ.get("ANNOUNCE", "1")); self.rng_ann = np.random.default_rng(seed + 15485863)
        if self.drawn:
            with torch.no_grad():
                W = [self.net.profile.weight] + ([self.net.trait.weight] if hasattr(self.net, "trait") else [])
                Z = torch.cat(W, 1).double(); mu = Z.mean(0); C = torch.cov(Z.T) + 1e-6 * torch.eye(Z.shape[1], dtype=Z.dtype)
                g = torch.Generator().manual_seed(int(os.environ["DRAW_PERSON"]) * 7919 + seed)
                if os.environ.get("DRAW_MODE", "kernel") == "gauss":
                    z = mu + torch.linalg.cholesky(C) @ torch.randn(Z.shape[1], generator=g, dtype=Z.dtype)
                else:   # a trained person other than the host, jittered: keeps the population's modes (non-announcers vs announcers:
                        # the entry trait is bimodal, a Gaussian put drawn people in the gap) and how traits co-vary
                    others = [i for i in range(Z.shape[0]) if i != int(self.pid[0])]
                    j = others[int(torch.randint(len(others), (1,), generator=g))]
                    if os.environ.get("DRAW_MODE") == "self":   # a new person around the host itself, so the host's deployed
                        j = int(self.pid[0])                    # settings fit them as a real person's do (LESSONS 114)
                    h = float(os.environ.get("DRAW_JITTER", "0.3"))
                    z = Z[j] + h * (torch.linalg.cholesky(C) @ torch.randn(Z.shape[1], generator=g, dtype=Z.dtype))
                k = self.net.profile.weight.shape[1]
                self.net.profile.weight[self.pid[0]] = z[:k].float()
                if hasattr(self.net, "trait"):
                    self.net.trait.weight[self.pid[0]] = z[k:].float()
        self.geq = ck["constants"][alias]["geq"]
        self.calib = dict(ck.get("calib", {}))      # logit offsets on event-start heads (calibrate.py)
        # bg_spread < 1: closed-loop inputs (denser generated meal activity, higher glucose) make the head predict 30-65%
        # wider background ICE than it does fed real history (i001/i005/i022, v3m4); BGICE_SPREAD or ck["calib_bg_spread"]
        self.bg_spread = float(os.environ.get("BGICE_SPREAD", ck.get("calib_bg_spread", 1.0)))
        # per-person spread (calibrate_spread_person.py): the generator pulls each person's hourly background spread toward the
        # population's (calm low-insulin people too wide, volatile ones too narrow; LESSONS 104)
        if not self.drawn and alias in ck.get("calib_bg_spread_person", {}) and "BGICE_SPREAD" not in os.environ:
            self.bg_spread *= float(ck["calib_bg_spread_person"][alias])
        # low-side spread (ice LESSONS 203, 207): an extra factor on the draw's glucose-lowering deviations only (below the
        # predicted mean). BGICE_SPREAD_LO, or per person from ck["calib_bg_spread_lo_person"] (the pssq9 base)
        self.bg_spread_lo = float(os.environ.get("BGICE_SPREAD_LO", "1"))
        if not self.drawn and alias in ck.get("calib_bg_spread_lo_person", {}) and "BGICE_SPREAD_LO" not in os.environ:
            self.bg_spread_lo = float(ck["calib_bg_spread_lo_person"][alias])
        # per-person logit offsets on the behavior heads (meal, m_ann, m_hasbol, corr), stacked on the pooled ones
        # (calibrate_closed_rates_person.py): how often a person eats, announces, boluses and corrects is their own
        for k, b in ({} if self.drawn else ck.get("calib_person", {}).get(alias, {})).items():
            self.calib[k] = self.calib.get(k, 0.0) + float(b)
        # additive background-ICE offset (mg/dL/h) in the near-low state: heading low or BG < 70 (calibrate_state.py)
        cs = ck.get("calib_state", {})              # per person, shrunk to the pooled value, where fitted
        self.near_low_bgice = float(cs.get("near_low_bgice", 0.0) if self.drawn else cs.get("near_low_bgice_person", {}).get(alias, cs.get("near_low_bgice", 0.0))) * float(os.environ.get("PLANT_NEAR_LOW_SCALE", "1"))
        # meal-start logit offset per glucose band x 15-min trend cell (calibrate_meal_state.py); none unless fitted
        ms = None if os.environ.get("PLANT_NO_MEAL_STATE") == "1" else ck.get("calib_meal_state")   # off: LESSONS 273 test
        self.meal_state = (np.asarray(ms["bands"]), np.asarray(ms["trends"]), np.asarray(ms["offset"])) if ms else None
        # additive shift on the sampled log time-to-peak per glucose band at the start (calibrate_closed_peak.py); none unless fitted
        ps = ck.get("calib_peak_state")
        self.peak_state = (np.asarray(ps["bands"]), np.asarray(ps["shift"])) if ps else None
        # additive background-ICE offset (mg/dL/h) per glucose band of the input step (calibrate_closed_bg.py); none unless fitted
        bb = ck.get("calib_bg_band")
        self.bg_band = (np.asarray(bb["bands"]), np.asarray(bb["offset"]) * float(os.environ.get("PLANT_BG_BAND_SCALE", "1"))) if bb else None
        self.t = None; self.running = None; self.h = None
        # rewarm_h > 0: every rewarm_h hours rebuild the GRU state from zero over the last 24 h of inputs, so
        # the network always runs with 24-48 h of memory as in training (a 29-day continuous state
        # under-generates meals by ~15%: runs/2026-10-10-ice-noise/mealrate.py)
        self.rewarm_h = rewarm_h; self.xbuf = []; self.since_rewarm = 0.0
        # noise: {"a1", "a2", "var": {alias: mg/dL^2}} from fit_noise; None = no level noise
        self.noise = LevelNoise(noise["a1"], noise["a2"], noise["var"].get(alias, 0.0), seed) if noise else None
        self.e = self.noise.e1 if self.noise else 0.0
        # slow: {"fast_var", "fast_tau_h", "slow_var", "slow_tau_h", "scale": {alias: s}} from fit_slow; None = off
        self.slow = SlowLevel(slow["fast_var"], slow["fast_tau_h"], slow["slow_var"], slow["slow_tau_h"],
                              float(os.environ.get("SLOW_SCALE", "1")) *   # slow-state dial
                              (float(np.median(list(slow.get("scale", {1: 1.0}).values()))) if self.drawn else slow.get("scale", {}).get(alias, 1.0)), seed) if slow else None
        # fed into the generator's own background input, the level is amplified ~6x (it reads a shifted day
        # as its own persistent state and generates more of it: daily variance 611 vs real 174); default: not fed
        self.slow_in_input = bool(slow.get("into_input", False)) if slow else False
        # compression: (fit json, templates DataFrame, scale) from fit_layer.py; None = off
        self.comp = CompressionLayer(compression[0], compression[1], alias, compression[2], seed) if compression else None
        self.c, self.c_miss = 0.0, False
        self.pulses = []           # (onset Timestamp, size mg/dL, m, s)
        self.due = []              # (due Timestamp, kind, payload)
        self.anchor_times = []
        self.log, self.actions_log, self.doses_log = [], [], []
        # One row per low- or high-kernel firing, written unconditionally beside the log. Without it
        # "the generator put a low here" and "the low kernel fired and did not prevent it" are the
        # same row in the trace, and the kernel's own dependence on how deep the approach is heading
        # cannot be measured at all. Deliberately NOT behind an env var: a quantity behind one is a
        # quantity every bed has to know to keep (simulator, 2026-12-20).
        self.treat_log = []

    def _start(self, t0):
        for x in self.doses_real:
            s, e = _ts(x["startDate"]), _ts(x.get("endDate", x["startDate"]))
            if s >= t0:
                continue
            if x["deliveryType"] != "bolus" and e > t0:
                self.running = (s, e, float(x.get("volume") or 0))
            self.ins.add(s, e, float(x.get("volume") or 0))
        hist = self.steps[self.steps.t1 <= t0]
        mr = self.meals_real[self.meals_real.onset <= t0]
        cr = [c for c in self.carbs_real if _ts(c.get("entryDate") or c["startDate"]) <= t0]
        bdr = self.bd_real[self.bd_real.t <= t0]
        if self.v3m:
            g, X, Yh = (D3M3 if self.v3m3 else D3M).build(hist, mr, bdr, cr, self.geq, self.features, self.isf)
        else:
            g, X, _ = D3.build(hist, mr, self.corr_real[self.corr_real.t <= t0] if len(self.corr_real) else self.corr_real,
                               bdr, cr, self.geq, self.features, self.isf)
        # recent actions, for the v3m inputs (since_entry, unbolused grams, units in the last 3 h)
        w3 = t0 - pd.Timedelta(hours=3)
        self.entries = [(_ts(c.get("entryDate") or c["startDate"]), float(c["grams"])) for c in cr
                        if _ts(c.get("entryDate") or c["startDate"]) > w3 and float(c["grams"]) > 0]
        self.bols = [(r.t, float(r.requested)) for r in bdr.itertuples() if r.t > w3 and r.requested and r.requested > 0]
        ce = [_ts(c.get("entryDate") or c["startDate"]) for c in cr if float(c["grams"]) > 0]
        self.last_entry = max(ce) if ce else None
        for f in self.drop:
            X[:, self.F[f]] = 0.0
        with torch.no_grad():
            o_w, self.h = self.net(torch.from_numpy(X[-WARMUP:])[None], self.pid)
        if getattr(self, "v4", False):   # two-stream: the latent outside stream's state, filtered over the real warm-up, then drawn
            yw = torch.from_numpy(Yh[-WARMUP:, D3M3.TARGETS.index("bgice")])   # row i holds slot i+1's value, as out[i] predicts
            mpost, Ppost = self.net.filter_state(o_w, yw)
            L = torch.linalg.cholesky(Ppost + 1e-8 * torch.eye(2))
            self.fs = (mpost + L @ torch.randn(2, generator=torch.Generator().manual_seed(int(self.seed_v4)))).tolist()
        self.xbuf = [torch.from_numpy(r)[None, None] for r in X[-WARMUP:]]
        self.t = hist.t1.iloc[-1]; self.bg = float(hist.bg1.iloc[-1]) - self.e     # reported = real CGM at start
        # pull toward the person's level (LESSONS 277; a staged-body harness): ICE += lo*(ref-bg) below ref, -hi*(bg-ref) above,
        # 1/h; ref = mean field CGM before the rollout start (causal). PLANT_PULL_LO / _HI, 0 = off
        self.pull_lo = float(os.environ.get("PLANT_PULL_LO", "0")); self.pull_hi = float(os.environ.get("PLANT_PULL_HI", "0"))
        self.pull_ref = float(self.steps.bg1[self.steps.t1 <= self.t].mean()) if (self.pull_lo or self.pull_hi) else 0.0
        m_, s_ = params(mr.peak_h.to_numpy() + 2.5 / 60, mr.dur_h.to_numpy()) if len(mr) else ([], [])
        for i, r in enumerate(mr.itertuples()):
            if (t0 - r.onset) < pd.Timedelta(hours=12):
                self.pulses.append((r.onset, r.size_g * self.geq, m_[i], s_[i]))
        # PLANT_REAL_MEALS=1 (diagnostic): the person's real meals (labeled pulses at their onsets), carb entries and manual boluses
        # (requested units) replayed; the generator supplies background ICE only
        self.real_meals = os.environ.get("PLANT_REAL_MEALS") == "1"
        if self.real_meals:
            mall = pd.read_parquet(ROOT / "meals" / f"{self.alias}.parquet"); ma, sa = params(mall.peak_h.to_numpy() + 2.5 / 60, mall.dur_h.to_numpy())
            for i, r in enumerate(mall.itertuples()):
                if r.onset > t0:
                    self.pulses.append((r.onset, r.size_g * self.geq, ma[i], sa[i]))
                    self.actions_log.append(dict(t=r.onset, kind="meal", size_g=r.size_g, peak_h=r.peak_h + 2.5 / 60, dur_h=r.dur_h, onset=r.onset))
            for c in self.carbs_real:
                te = _ts(c.get("entryDate") or c["startDate"])
                if te > t0 and float(c["grams"]) > 0:
                    self.due.append((te, "carb", float(c["grams"])))
            bd = pd.read_parquet(ROOT / "bolus_decisions.parquet"); bd = bd[(bd.alias == self.alias) & (bd.requested > 0)]
            bd = bd.assign(s=bd.t.dt.floor("5min")).groupby("s").requested.max()
            for tb, u in bd.items():
                if _ts(tb) > t0:
                    self.due.append((_ts(tb), "bolus", dict(units=float(u))))
        last = X[-1]; F = self.F
        self.bgice = float(last[F["bgice"]]) if "bgice" in F else 0.0
        self.own_bg = []                                          # (t, background ICE scaled) for the dataset_v3m.OWN_MEANS channels
        if "bgice_24h" in F:
            ok = X[:, F["bgice_ok"]] > 0.5
            self.own_bg = [(ti, float(v)) for ti, v, o in zip(g.index[-len(X):][-288:], X[-288:, F["bgice"]], ok[-288:]) if o]
        self.ema = float(last[F["bgice_ema"]]) * ICE_SCALE if "bgice_ema" in F else np.nan
        self.since_meal = float(last[F["since_meal"]]) * 24
        self.last_size = float(last[F["last_size"]]) * 50; self.since_bolus = float(last[F["since_bolus"]]) * 24
        tail = hist[hist.t1 > hist.t1.iloc[-1] - pd.Timedelta(minutes=35)]
        self.bg_hist = list(zip(tail.t1, np.clip(tail.bg1.to_numpy(float), LOW, HIGH)))   # reported CGM, last ~30 min
        self.anchor_times = [t0 - pd.Timedelta(hours=self.since_meal)] if self.since_meal < 3 else []
        self.slot_carbs = 0.0; self.slot_bolus = 0.0

    def _pulse_rate(self, t):
        return sum(float(rate([(t - on).total_seconds() / 3600], sz, m, s)[0]) for on, sz, m, s in self.pulses)

    def _x(self, t):
        r = self.steps.t1.searchsorted(t)
        row = self.steps.iloc[min(max(r, 1), len(self.steps)) - 1]
        hour = (float(row.hour) + (t - row.t1).total_seconds() / 3600) % 24; dow = float(row.dow); self.hour_now = hour
        n3 = sum(1 for a in self.anchor_times if (t - a) < pd.Timedelta(hours=3))
        F = self.F
        x = np.zeros(len(F), np.float32)
        x[F["bg"]] = min(max(self.bg + self.e + self.c, LOW), HIGH) / 100; x[F["bg_ok"]] = 1
        if "bgice" in F:
            x[F["bgice"]] = self.bgice
        if "bgice_ema" in F:
            x[F["bgice_ema"]] = self.ema / ICE_SCALE
        x[F["bgice_ok"]] = 1
        if "bg_trend" in F:                       # same definitions as dataset_v3 (15-min slope, minutes < 70 in 30)
            tl, now = self.bg_hist[-1]            # the latest reading is the one x carries as bg
            past = [b for tt, b in self.bg_hist if tl - tt >= pd.Timedelta(minutes=14)]
            x[F["bg_trend"]] = (now - past[-1]) / 15 / 2 if past else 0.0
            x[F["low30"]] = sum(1 for tt, b in self.bg_hist if tl - tt < pd.Timedelta(minutes=29) and b < 70) * 5 / 30
            if "bg_pred30" in F:
                tr = x[F["bg_trend"]] * 2
                p_, hl = D3.predicted(np.array([now]), np.array([tr]))
                x[F["bg_pred30"]] = float(p_[0]) / 100; x[F["heading_low"]] = float(hl[0])
            if "eventual" in F:
                to_come = sum(float(remaining([(t - on).total_seconds() / 3600], sz, m, s_)[0]) for on, sz, m, s_ in self.pulses)
                x[F["eventual"]] = float(D3.eventual(np.array([now]), np.array([self.ins.iob(t)]), self.isf, self.base_iob, to_come)[0]) / 100
        if BASE_IOB_OWN and 2 <= hour < 5:
            self.own_night_iob = (self.own_night_iob + [self.ins.iob(t)])[-108:]
            if len(self.own_night_iob) >= 12:
                self.base_iob = float(np.median(self.own_night_iob))
        if "iob_net" in F:
            net_ = self.isf * (self.ins.iob(t) - self.base_iob)
            if self.iobnet_cob == "1":   # pending insulin net of the glucose entered carbs still to absorb add (linear over 3 h)
                net_ -= sum(g * self.geq * (1 - (t - te).total_seconds() / 10800) for te, g in self.entries
                            if pd.Timedelta(0) <= t - te < pd.Timedelta(hours=3))
            elif self.iobnet_cob == "2":  # net of the meal glucose still to come from the drawn pulses (dataset_v3m3.iob_net)
                net_ -= sum(float(remaining([(t - on).total_seconds() / 3600], sz, m, s_)[0]) for on, sz, m, s_ in self.pulses)
            elif self.iobnet_cob == "3":  # net of the smaller of entered carbs still to add and drawn pulse glucose to come
                net_ -= min(sum(g * self.geq * (1 - (t - te).total_seconds() / 10800) for te, g in self.entries
                                if pd.Timedelta(0) <= t - te < pd.Timedelta(hours=3)),
                            sum(float(remaining([(t - on).total_seconds() / 3600], sz, m, s_)[0]) for on, sz, m, s_ in self.pulses))
            x[F["iob_net"]] = IOBNET_SCALE * max(net_, 0.0) / 100
        x[F["pulse"]] = self._pulse_rate(t) / ICE_SCALE
        x[F["since_meal"]] = min(self.since_meal, 24) / 24; x[F["last_size"]] = self.last_size / 50; x[F["n_3h"]] = n3 / 3
        x[F["carbs"]] = self.slot_carbs / 50; x[F["bolus"]] = self.slot_bolus / 5
        x[F["since_bolus"]] = min(self.since_bolus, 24) / 24
        if "since_entry" in F:                    # dataset_v3m.action_inputs
            x[F["since_entry"]] = min((t - self.last_entry).total_seconds() / 3600, 24) / 24 if self.last_entry is not None else 1.0
            lb = max([bt for bt, _ in self.bols], default=None)
            x[F["unbolused"]] = sum(g for et, g in self.entries if t - et < pd.Timedelta(hours=3) and (lb is None or et > lb)) / 50
            x[F["bolus_3h"]] = sum(u for bt, u in self.bols if t - bt < pd.Timedelta(hours=3)) / 5
        for k, n in (("bgice_6h", 72), ("bgice_24h", 288)):     # dataset_v3m.OWN_MEANS: own background over the last 6 / 24 h
            if k in F:
                w = [v for tt, v in self.own_bg if (t - (tt.tz_convert("UTC") if getattr(tt, "tzinfo", None) else tt.tz_localize("UTC"))) <= pd.Timedelta(minutes=5 * n)]
                x[F[k]] = float(np.mean(w)) if len(w) >= n // 6 else 0.0
        if "entered_unabsorbed" in F:             # dataset_v3m.entered_since_meal: an entry the pulse has not followed yet
            lm = max(self.anchor_times, default=None)
            x[F["entered_unabsorbed"]] = sum(g for et, g in self.entries if t - et < pd.Timedelta(hours=3) and (lm is None or et >= lm)) / 50
        x[F["hour_sin"]], x[F["hour_cos"]] = np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)
        x[F["dow_sin"]], x[F["dow_cos"]] = np.sin(2 * np.pi * dow / 7), np.cos(2 * np.pi * dow / 7)
        return torch.from_numpy(x)[None, None], hour, dow

    def _bolus(self, s, prefix):
        u_ = float(np.clip(np.exp(float(s[f"{prefix}_lu"][0])), 0.05, 30))
        if bool(s[f"{prefix}_mode"][0]):
            return dict(units=u_)
        return dict(ratio=float(np.clip(np.exp(float(s[f"{prefix}_lr"][0])), 0.0, 5.0)), units_alt=u_)

    def _size_hour(self):
        return float(np.exp(self.size_hour[int(self.hour_now) % 24])) if self.size_hour else 1.0

    def _draw_m(self, s, t, x):
        """v3m: a meal pulse, a carb entry and a manual bolus, each its own draw (all due now)."""
        if self.real_meals:
            return
        if bool(s["meal"][0]):
            size = float(np.clip(np.exp(float(s["m_lsize"][0])), 5, 250)) * self._size_hour()
            lpk = float(s["m_lpeak"][0])
            if self.peak_state is not None and float(x[0, -1, self.F["bg_ok"]]) > 0.5:
                lpk += float(self.peak_state[1][int(np.searchsorted(self.peak_state[0], float(x[0, -1, self.F["bg"]]) * 100, side="right"))])
            peak = float(np.clip(np.exp(lpk), 5 / 60, 4)); dur = float(np.clip(np.exp(float(s["m_ldur"][0])), 0.25, 10))
            m, sd = params(peak, dur)
            self.pulses.append((t, size * self.geq, float(m), float(sd)))
            self.anchor_times.append(t); self.since_meal = 0.0; self.last_size = size
            self.actions_log.append(dict(t=t, kind="meal", size_g=size, peak_h=peak, dur_h=dur))
        entry = bool(s["entry"][0])
        # announcement dial: a meal the person would log is logged with probability ANNOUNCE; otherwise its pulse still
        # comes, but the carb entry and the bolus that goes with it are dropped (eating unchanged, logging and dosing not)
        ann = entry and (self.announce >= 1 or self.rng_ann.random() < self.announce)
        lag_ = pd.Timedelta(0)
        if entry:
            # v3m3: an entry that starts a meal brings its pulse; one that joins a meal with none begun in 2 h starts one
            starts_ = self.v3m3 and (bool(s["e_new"][0]) or not any(t - a < pd.Timedelta(hours=2) for a in self.anchor_times))
            # PLANT_EATFIRST=q: a meal the person logs after starting to eat (49% of field announced meals, 17% generated,
            # LESSONS 116): the food starts now, the entry and its bolus come after a lag drawn from the field's
            eat_first = starts_ and self.eatfirst_q > 0 and self.eoff_map is not None and self.rng_ef.random() < self.eatfirst_q
            if eat_first:
                lag_ = pd.Timedelta(minutes=float(np.interp(self.rng_ef.random(), self.eoff_map["q"], self.eoff_map["late"])))
            if ann:
                self.due.append((t + lag_, "carb", float(np.clip(np.exp(float(s["e_lg"][0])), 1, 250))))
            if starts_:
                size = float(np.clip(np.exp(float(s["e_lsize"][0])), 5, 250))
                if self.size_map is not None:   # pulse / entered grams onto the field's ratio (LESSONS 115)
                    g_e = float(np.clip(np.exp(float(s["e_lg"][0])), 1, 250)); sm = self.size_map
                    u_ = float(np.clip(np.interp(size / g_e, sm["gen"], sm["q"]), 0.01, 0.99))
                    size = float(np.clip(g_e * np.interp(u_, sm["q"], sm["field"]), 5, 250))
                size = float(np.clip(size * self.size_person, 5, 250)) * self._size_hour()   # per-person pulse / entry scale (build_size_person.py)
                if self.entry_size_gain:
                    ge_ = float(np.clip(np.exp(float(s["e_lg"][0])), 1, 250))
                    size *= next((f_ for thr_, f_ in self.entry_size_gain if ge_ >= thr_), 1.0)
                peak = float(np.clip(np.exp(float(s["e_lpeak"][0])), 5 / 60, 4)); dur = float(np.clip(np.exp(float(s["e_ldur"][0])), 0.25, 10))
                m, sd = params(peak, dur)
                off_ = float(np.clip(np.expm1(float(s["e_off"][0])), 0, 120))
                if self.eoff_map is not None:   # onto the field's delay for meals logged before eating (LESSONS 115)
                    off_ = float(np.interp(float(np.interp(off_, self.eoff_map["gen"], self.eoff_map["q"])), self.eoff_map["q"], self.eoff_map["field"]))
                on = t if eat_first else t + pd.Timedelta(minutes=self.eoff_scale * off_)
                self.pulses.append((on, size * self.geq, float(m), float(sd)))
                self.anchor_times.append(t); self.since_meal = 0.0; self.last_size = size
                self.actions_log.append(dict(t=t, kind="meal", size_g=size, peak_h=peak, dur_h=dur, announced=ann, from_entry=True, onset=on))
        if bool(s["bolus"][0]) and not (entry and not ann):
            self.due.append((t + (lag_ if entry else pd.Timedelta(0)), "bolus", self._bolus(s, "b")))

    def advance(self, req):
        t0 = _ts(req["t0"])
        if self.t is None:
            self._start(t0)
        self.doses_log.extend(req["doses"])
        self.rec_now = float((req.get("state") or {}).get("rec_bolus", float("nan")))
        for d in req["doses"]:
            s_, e_ = _ts(d["start"]), _ts(d["end"])
            if self.running is not None and d["type"] == "basal":
                rs, re_, rv = self.running
                cut = min(max(s_, rs), re_)
                if re_ > cut:
                    self.ins.add(cut, re_, -rv * (re_ - cut) / (re_ - rs))
                self.running = None
            self.ins.add(s_, e_, float(d["volume"]))
        bgs, carbs, boluses = [], [], []
        iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
        for ts in req["samples"]:
            t = _ts(ts)
            dt_h = (t - self.t).total_seconds() / 3600
            if dt_h <= 0:
                bgs.append(min(max(self.bg + self.e + self.c, LOW), HIGH)); continue
            absorbed = self.ins.absorbed(self.t, t)
            x, hour, dow = self._x(t)
            with torch.no_grad():
                if self.rewarm_h and self.since_rewarm >= self.rewarm_h:
                    _, self.h = self.net(torch.cat(self.xbuf[-WARMUP:], 1), self.pid)
                    self.since_rewarm = 0.0
                if self.xlog is not None:
                    self.xlog.append(x[0, -1].numpy().copy())
                out, self.h = self.net(x, self.pid, self.h)
                self.xbuf.append(x); self.xbuf = self.xbuf[-WARMUP:]; self.since_rewarm += dt_h
                cb_ = {k: v[min(int(hour // 6), 3)] for k, v in self.calib_band.items()}   # by clock band (calibrate_band.py)
                if self.hour_person:   # the person's own hours (PLANT_HOUR_PERSON)
                    for k_, v_ in self.hour_person.items():
                        cb_[k_] = cb_.get(k_, 0.0) + float(v_[int(hour) % 24])
                if self.entry_state is not None and float(x[0, -1, self.F["bg_ok"]]) > 0.5:   # entry head by glucose x trend (LESSONS 122)
                    eb_, et_, eo_ = self.entry_state
                    ii = int(np.searchsorted(eb_, float(x[0, -1, self.F["bg"]]) * 100, side="right")); jj = int(np.searchsorted(et_, float(x[0, -1, self.F["bg_trend"]]) * 2, side="right"))
                    cb_["entry"] = cb_.get("entry", 0.0) + float(eo_[ii, jj])
                if self.bwith_state is not None and float(x[0, -1, self.F["bg_ok"]]) > 0.5:   # bolus-given-entry by glucose x trend
                    wb_, wt_, wo_ = self.bwith_state
                    ii = int(np.searchsorted(wb_, float(x[0, -1, self.F["bg"]]) * 100, side="right")); jj = int(np.searchsorted(wt_, float(x[0, -1, self.F["bg_trend"]]) * 2, side="right"))
                    cb_["b_with"] = cb_.get("b_with", 0.0) + float(wo_[ii, jj])
                if self.bg_bolus is not None and float(x[0, -1, self.F["bg_ok"]]) > 0.5:   # bolus heads by glucose band (LESSONS 110)
                    bb_ = int(np.searchsorted(self.bg_bolus["bands"], float(x[0, -1, self.F["bg"]]) * 100, side="right"))
                    for k_ in ("b_with", "b_alone"):
                        cb_[k_] = cb_.get(k_, 0.0) + float(self.bg_bolus[k_][bb_])
                for k, b in self.calib.items():
                    if k in out and not (self.v3m and k in ("entry", "bolus", "b_with", "b_alone")):
                        out[k] = out[k] + b + cb_.get(k, 0.0)
                if self.meal_state is not None and float(x[0, -1, self.F["bg_ok"]]) > 0.5:
                    bands, trends, off = self.meal_state
                    i = int(np.searchsorted(bands, float(x[0, -1, self.F["bg"]]) * 100, side="right"))
                    j = int(np.searchsorted(trends, float(x[0, -1, self.F["bg_trend"]]) * 2, side="right"))
                    out["meal"] = out["meal"] + float(off[i, j])
                s = self.net.sample(out, {k: v + cb_.get(k, 0.0) for k, v in self.calib.items() if k in ("entry", "bolus", "b_with", "b_alone")}) if self.v3m else self.net.sample(out)
            self.slot_carbs = 0.0; self.slot_bolus = 0.0
            self.since_meal += dt_h; self.since_bolus += dt_h
            if self.v3m:
                self._draw_m(s, t, x)
            elif bool(s["meal"][0]):
                size = float(np.clip(np.exp(float(s["m_lsize"][0])), 5, 250)) * self._size_hour()
                lpk = float(s["m_lpeak"][0])
                if self.peak_state is not None and float(x[0, -1, self.F["bg_ok"]]) > 0.5:
                    lpk += float(self.peak_state[1][int(np.searchsorted(self.peak_state[0], float(x[0, -1, self.F["bg"]]) * 100, side="right"))])
                peak = float(np.clip(np.exp(lpk), 5 / 60, 4))
                dur = float(np.clip(np.exp(float(s["m_ldur"][0])), 0.25, 10))
                m, sd = params(peak, dur)
                on = t + pd.Timedelta(minutes=float(np.clip(np.expm1(float(s["m_onset"][0])), 0, 120)))
                self.pulses.append((on, size * self.geq, float(m), float(sd)))
                self.anchor_times.append(t); self.since_meal = 0.0; self.last_size = size
                t_entry = None
                if bool(s["m_ann"][0]):
                    g = float(np.clip(np.exp(float(s["m_lg"][0])), 1, 250))
                    t_entry = t + pd.Timedelta(minutes=float(np.clip(np.expm1(float(s["m_entry"][0])), 0, 120)))
                    self.due.append((t_entry, "carb", g))
                if bool(s["m_hasbol"][0]):
                    b = self._bolus(s, "m")
                    t_bol = t + pd.Timedelta(minutes=float(np.clip(np.expm1(float(s["m_bolus"][0])), 0, 120)))
                    # the bolus calculator doses for carbs entered with it: a calculator bolus drawn
                    # before its own entry would see no carbs and deliver ~0 (29% of drawn meal boluses)
                    if self.couple_meal_bolus and t_entry is not None and "ratio" in b:
                        t_bol = max(t_bol, t_entry)
                    self.due.append((t_bol, "bolus", b))
                self.actions_log.append(dict(t=t, kind="meal", size_g=size, peak_h=peak, dur_h=dur,
                                             announced=bool(s["m_ann"][0]), meal_bolus=bool(s["m_hasbol"][0])))
            if not self.v3m and bool(s["corr"][0]):
                self.due.append((t, "bolus", self._bolus(s, "c")))
                self.actions_log.append(dict(t=t, kind="correction"))
            # actions now due
            keep = []
            for due_t, kind, pay in self.due:
                if due_t > t:
                    keep.append((due_t, kind, pay)); continue
                if kind == "bolus" and self.zero_units and "ratio" in pay and np.isfinite(self.rec_now):
                    # PLANT_ZERO_UNITS: the mode label is the recommendation on screen (ratio only above REC_ZERO, dataset_v3m),
                    # which the bolus head cannot see; a ratio bolus meeting a zero recommendation would deliver nothing, where
                    # a real person types units (LESSONS 125)
                    g_ = sum(v for (te, v) in self.entries if (t - te) <= pd.Timedelta(minutes=15))
                    if max(self.rec_now, 0.0) + g_ * self.geq / self.isf <= REC_ZERO_U:
                        pay = dict(units=float(pay["units_alt"]), from_ratio=float(pay["ratio"]))
                if kind == "bolus" and "ratio" in pay and float(pay["ratio"]) > self.ratio_cap:
                    pay = dict(pay, ratio=self.ratio_cap, ratio_raw=float(pay["ratio"]))
                if kind == "bolus" and self.ratio_map is not None and "ratio" in pay and np.isfinite(self.rec_now):
                    # the recommendation this bolus will meet: Loop's at t0 plus the carbs entered with it (grams / CR, CR = 500 / TDD)
                    g_ = sum(v for (te, v) in self.entries if (t - te) <= pd.Timedelta(minutes=15))
                    est = max(self.rec_now, 0.0) + g_ * self.geq / self.isf
                    rm_ = self.ratio_map; u = float(np.clip(np.interp(float(pay["ratio"]), rm_["gen"], rm_["q"]), 0.01, 0.99))
                    band = int(np.searchsorted(rm_["bands"], est, side="right"))
                    pay = dict(pay, ratio=float(np.interp(u, rm_["q"], rm_["field"][band])), ratio_raw=float(pay["ratio"]), rec_est=est)
                if kind == "bolus" and self.auto_af and "ratio" in pay:
                    pay = dict(pay, ratio=max(float(pay["ratio"]) - self.auto_af, 0.0))
                if kind == "carb":
                    carbs.append(dict(t=iso(t), grams=round(pay, 1), absorption_s=10800))
                    self.slot_carbs += pay; self.entries.append((t, pay)); self.last_entry = t
                    self.actions_log.append(dict(t=t, kind="carb", grams=pay))
                else:
                    boluses.append(dict(t=iso(t), **{k_: v_ for k_, v_ in pay.items() if k_ in ("ratio", "units")})); self.since_bolus = 0.0
                    if self.meal_kernel is not None and any(abs((t - te).total_seconds()) <= 900 for (te, _) in self.entries[-5:]):
                        self.meal_bolus_t.append(t)
                    self.bols.append((t, pay.get("units", 2.0)))
                    self.slot_bolus += pay.get("units", 2.0)
                    self.actions_log.append(dict(t=t, kind="bolus_units" if "units" in pay else "bolus_ratio", **pay))
            self.due = keep
            bgice = float(s["bgice"][0])
            if self.v4:   # two-stream draw: expected outside level + reaction to the observable state + latent persistence
                pf, ps, qs = [float(v) for v in self.net.phis()]
                sg = float(out["lsig"][0, -1].exp()); n5 = max(1, round(dt_h * 12))
                for _ in range(n5):
                    self.fs[0] = pf * self.fs[0] + sg * np.sqrt(1 - pf * pf) * self.rng_v4.standard_normal()
                    self.fs[1] = ps * self.fs[1] + np.sqrt(qs) * self.rng_v4.standard_normal()
                bgice = float(out["mu"][0, -1]) + float(out["react"][0, -1]) + self.fs[0] + self.fs[1]
            if self.bg_spread != 1.0 or self.bg_spread_lo != 1.0:   # shrink the draw's deviation from the predicted mean (closed-loop spread calibration)
                lg_, mu_, _ = out["bgice"][0, -1].split(self.net.K_ICE)
                m_ = float((torch.softmax(lg_, -1) * mu_).sum())
                bgice = m_ + self.bg_spread * (self.bg_spread_lo if bgice < m_ else 1.0) * (bgice - m_)
            if self.bgice_rho > 0:   # correlated draw: the model's distribution this step, at a quantile that follows an AR(1)
                rho = self.bgice_rho ** (dt_h * 12)
                self.bg_z = rho * self.bg_z + np.sqrt(1 - rho ** 2) * self.rng_z.standard_normal()
                bgice = mdn_quantile(out["bgice"][0, -1], self.net.K_ICE, float(ndtr(self.bg_z)))
            if self.damp_k > 0 and "base" in out:
                dev = bgice - float(out["base"][0, -1]) - (float(out["defense"][0, -1]) if "defense" in out else 0.0)
                self.damp_e += (1.0 - np.exp(-dt_h * 60.0 / self.damp_tau)) * (dev - self.damp_e)
                if self.damp_slow_h > 0:
                    self.damp_s = dev if self.damp_s is None else self.damp_s + (1.0 - np.exp(-dt_h / self.damp_slow_h)) * (dev - self.damp_s)
                    bgice -= self.damp_k * (self.damp_e - self.damp_s)
                else:
                    bgice -= self.damp_k * self.damp_e
            if (self.near_low_bgice and not self.real_bg_field
                    and (float(x[0, -1, self.F["heading_low"]]) > 0.5 or float(x[0, -1, self.F["bg"]]) * 100 < 70)):
                bgice += self.near_low_bgice / ICE_SCALE
            bb_off = (float(self.bg_band[1][int(np.searchsorted(self.bg_band[0], float(x[0, -1, self.F["bg"]]) * 100, side="right"))]) / ICE_SCALE
                      if self.bg_band is not None and float(x[0, -1, self.F["bg_ok"]]) > 0.5 else 0.0)
            if not self.bgband_after:
                bgice += bb_off
            bgice_draw = bgice * ICE_SCALE   # what the model drew here, before any substitution (PLANT_REAL_BG / PLANT_BG_FILE)
            sub_now = False      # did the substituted series cover this step? steps it misses keep the draw, and
            if self.real_bg is not None:   # therefore keep the calibrations that belong to the draw
                k_ = self.real_bg.index.searchsorted(t.floor("5min"))
                if k_ < len(self.real_bg) and self.real_bg.index[k_] == t.floor("5min") and np.isfinite(self.real_bg.iloc[k_]):
                    bgice = float(self.real_bg.iloc[k_]) / ICE_SCALE
                    sub_now = True
            field_now = sub_now and self.real_bg_field
            if self.feedback == "mean":
                lg_, mu_, _ = out["bgice"][0, -1].split(self.net.K_ICE)
                self.bgice = float((torch.softmax(lg_, -1) * mu_).sum())
            elif self.fb_lambda != 1.0:   # feed back only part of the draw's deviation from its predicted mean (LESSONS 106)
                lg_, mu_, _ = out["bgice"][0, -1].split(self.net.K_ICE)
                m_ = float((torch.softmax(lg_, -1) * mu_).sum())
                self.bgice = m_ + self.fb_lambda * (bgice - m_)
            else:
                self.bgice = bgice
            if "bgice_24h" in self.F:
                self.own_bg = [(tt, v) for tt, v in self.own_bg if (t - (tt.tz_convert("UTC") if getattr(tt, "tzinfo", None) else tt.tz_localize("UTC"))) <= pd.Timedelta(hours=24)] + [(t, self.bgice)]
            pulse = self._pulse_rate(t)
            u = self.slow.step(dt_h) if self.slow else 0.0
            if self.level_off and not field_now:   # applied to the ICE the body sees, AFTER the draw was fed back: an offset on the fed-back draw
                bgice -= self.level_off / ICE_SCALE   # went round the same channel that ratchets and overshot (LESSONS 89)
            if self.level_band is not None and not field_now:
                bgice -= self.level_band[min(int(hour // 6), 3)] / ICE_SCALE
            if self.bgband_after and not field_now:   # the glucose-band offset on the ICE the body sees, not on the draw fed back (LESSONS 89)
                bgice += bb_off
            if self.meal_kernel is not None and self.meal_bolus_t:
                self.meal_bolus_t = [tb for tb in self.meal_bolus_t if (t - tb).total_seconds() < len(self.meal_kernel) * self.mk_step * 60]
                for tb in self.meal_bolus_t:
                    bgice += float(self.meal_kernel[min(int((t - tb).total_seconds() // (self.mk_step * 60)), len(self.meal_kernel) - 1)]) / ICE_SCALE
            if (self.low_kernel is not None or self.high_kernel is not None) and float(x[0, -1, self.F["bg_ok"]]) > 0.5:
                bg_in = float(x[0, -1, self.F["bg"]]) * 100
                if (self.low_kernel is not None and self.lk_prev_bg is not None and bg_in < self.lk_thr <= self.lk_prev_bg
                        and (self.lk_t is None or t - self.lk_t >= self.lk_ref)):
                    self.lk_t = t
                    lki_idx = -1
                    if self.lki is not None:
                        lki_idx = int(np.searchsorted(self.lki[0], self.isf * absorbed / dt_h if self.lki_by == "effect" else self.ins.iob(t), side="right"))
                        self.lki_row = self.lki[1][lki_idx]
                    self.treat_log.append({"t": t, "kind": "low", "bg": bg_in, "prev_bg": self.lk_prev_bg,
                                           "thr": self.lk_thr, "lki_idx": lki_idx})
                if (self.high_kernel is not None and self.lk_prev_bg is not None and bg_in >= self.hk_thr > self.lk_prev_bg
                        and (self.hk_t is None or t - self.hk_t >= self.hk_ref)):
                    self.hk_t = t
                    self.treat_log.append({"t": t, "kind": "high", "bg": bg_in, "prev_bg": self.lk_prev_bg,
                                           "thr": self.hk_thr, "lki_idx": -1})
                self.lk_prev_bg = bg_in
            if self.high_kernel is not None and self.hk_t is not None:
                i_ = int((t - self.hk_t).total_seconds() // 300)
                if i_ < len(self.high_kernel):
                    bgice += float(self.high_kernel[i_]) / ICE_SCALE
            if self.low_kernel is not None and self.lk_t is not None:
                i_ = int((t - self.lk_t).total_seconds() // 300)
                if i_ < len(self.low_kernel):
                    bgice += float(self.low_kernel[i_]) / ICE_SCALE
            if self.lki_row is not None and self.lk_t is not None:
                i_ = int((t - self.lk_t).total_seconds() // 300)
                if i_ < len(self.lki_row):
                    bgice += float(self.lki_row[i_]) / ICE_SCALE
            # glucose effectiveness (GE_SG, from the checkpoint; PLANT_GE_SG overrides, 0 = off): the network drew the residual
            ge = 60.0 * self.ge_sg * self.bg if self.ge_sg else 0.0
            ice = bgice * ICE_SCALE + u + pulse - ge
            if self.pull_lo or self.pull_hi:
                d_ = self.pull_ref - self.bg
                ice += self.pull_lo * d_ if d_ > 0 else self.pull_hi * d_
            mc = self.mc_amp * self.isf * self.act_typ * np.sin(2 * np.pi * (t.value / 8.64e13) / 28.0 + self.mc_phase) if self.mc_amp else 0.0
            ice += mc
            act = absorbed / dt_h
            g_ = self.ins_gain
            if g_ != 1.0 and self.gain_lo == self.gain_lo and not (self.gain_pos and act <= self.act_typ):   # PATIENT_INSULIN_GAIN_BG_LO / _HI / _POS
                g_ = 1.0 + (g_ - 1.0) * min(1.0, max(0.0, (self.bg - self.gain_lo) / (self.gain_hi - self.gain_lo)))
            if self.ins_gain != 1.0 and self.ins_gain_tau > 0:   # gain on the sustained part only (PATIENT_INSULIN_GAIN_TAU)
                self.act_ema += (act - self.act_ema) * min(1.0, dt_h / self.ins_gain_tau)
                act = act + (g_ - 1.0) * (self.act_ema - self.act_typ)
            elif self.ins_gain != 1.0:   # insulin above / below the person's typical rate acts at a gain (PATIENT_INSULIN_GAIN)
                act = self.act_typ + g_ * (act - self.act_typ)
            self.bg = max(self.bg + (ice - self.isf * act) * dt_h, 20.0)
            j = self.steps.t1.searchsorted(t)
            near = [k for k in (j - 1, j) if 0 <= k < len(self.steps) and abs((self.steps.t1.iloc[k] - t).total_seconds()) < 600]
            k = min(near, key=lambda k: abs((self.steps.t1.iloc[k] - t).total_seconds())) if near else None
            # a CGM gap: resume from the field reading, as the replay plant and the engine do. Inside a field disruption,
            # follow the field: the harness delivers what the pump recorded, and a long one (i061: 14 days the field record
            # fills with scheduled basal, the dose input has none) drove generated glucose into the thousands (v3k and v3m4)
            # and into the closed-loop calibrations; outcomes leave those windows out anyway
            if k is not None and np.isfinite(self.steps.bg1.iloc[k]) and (dt_h > GAP_H or (self.follow_disrupted and bool(self.follow_mask[k]))):
                self.bg = float(self.steps.bg1.iloc[k]) - self.e
            if self.noise:
                e0 = self.e
                for _ in range(max(1, round(dt_h * 12))):
                    self.e = self.noise.step()
                ice += (self.e - e0) / dt_h
            if self.comp:
                c0 = self.c
                self.c, self.c_miss = self.comp.step(t, dt_h, hour)
                ice += (self.c - c0) / dt_h
            # smoothed background as the CGM would show it (what dataset_v3 computes from real data)
            self.ema = D3.ema_step(self.ema, ice + ge - pulse - (0.0 if self.slow_in_input else u))   # of the residual, as in training
            self.bg_hist = [(tt, b) for tt, b in self.bg_hist if t - tt < pd.Timedelta(minutes=35)] + [(t, min(max(self.bg + self.e + self.c, LOW), HIGH))]
            self.pulses = [p for p in self.pulses if (t - p[0]) < pd.Timedelta(hours=12)]
            self.anchor_times = [a for a in self.anchor_times if (t - a) < pd.Timedelta(hours=3)]
            self.entries = [e for e in self.entries if (t - e[0]) < pd.Timedelta(hours=3)]
            self.bols = [b for b in self.bols if (t - b[0]) < pd.Timedelta(hours=3)]
            self.log.append(dict(t1=t, dt=dt_h * 60, ice=ice, bgice=bgice * ICE_SCALE + u + mc - ge, bgice_draw=bgice_draw, ge=ge, pulse=pulse, slow=u, cycle=mc, bg1=self.bg + self.e + self.c, e=self.e, comp=self.c, comp_missing=self.c_miss,
                                 iob=self.ins.iob(t), ins_activity_uhr=absorbed / dt_h, hour=hour, dow=dow))
            self.t = t
            if len(self.log) % 288 == 0:
                self.ins.prune(t)
            bgs.append(None if self.c_miss else min(max(self.bg + self.e + self.c, LOW), HIGH))
        return {"bg": bgs, "carbs": carbs, "boluses": boluses}

    def write_log(self, path):
        lg = pd.DataFrame(self.log)
        if len(lg):
            off = (((lg.hour - (lg.t1.dt.hour + lg.t1.dt.minute / 60) + 36) % 24) - 12)
            lg["local_day"] = (lg.t1.astype("int64") + (off * 3.6e12).astype("int64")) // 86_400_000_000_000
            lg["clean"] = True
            lg.insert(0, "alias", self.alias)
        lg.to_parquet(path, index=False)
        pd.DataFrame(self.actions_log).to_parquet(str(path) + ".actions.parquet", index=False)
        tl = pd.DataFrame(self.treat_log, columns=["t", "kind", "bg", "prev_bg", "thr", "lki_idx"])
        tl.insert(0, "alias", self.alias)
        tl.to_parquet(str(path) + ".treatments.parquet", index=False)
        if self.xlog:
            pd.DataFrame(np.array(self.xlog), columns=self.features).to_parquet(str(path) + ".x.parquet", index=False)
        with open(str(path) + ".doses.json", "w") as f:
            json.dump(self.doses_log, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alias", required=True); ap.add_argument("--ckpt", required=True)
    ap.add_argument("--seed", type=int, default=0); ap.add_argument("--log", required=True)
    ap.add_argument("--feedback", choices=["mean", "sample"], default=os.environ.get("PLANT_FEEDBACK", "mean"))
    ap.add_argument("--noise", help="level-noise parameters (json from fit_noise)")
    ap.add_argument("--slow", help="slow-level parameters (json from fit_slow, optional per-alias 'scale')")
    ap.add_argument("--compression", help="compression layer fit json (fit_layer.py); templates parquet beside it")
    ap.add_argument("--compression-scale", type=float, default=1.0, help="dial on the compression rate (0 = off)")
    ap.add_argument("--rewarm-h", type=float, default=0.0, help="rebuild the GRU state over the last 24 h every N hours (0 = never)")
    ap.add_argument("--couple-meal-bolus", action="store_true", help="a meal's calculator bolus no earlier than its carb entry")
    ap.add_argument("--no-follow-disrupted", action="store_true", help="keep generating glucose through field disruptions")
    a = ap.parse_args()
    plant = PlantV3(a.alias, a.ckpt, a.seed, a.feedback, json.load(open(a.noise)) if a.noise else None, a.rewarm_h,
                    json.load(open(a.slow)) if a.slow else None,
                    (json.load(open(a.compression)), pd.read_parquet(a.compression.replace("_layer.json", "_templates.parquet")),
                     a.compression_scale) if a.compression else None)
    plant.couple_meal_bolus = a.couple_meal_bolus
    plant.follow_disrupted = not a.no_follow_disrupted
    for line in sys.stdin:
        if line.strip():
            sys.stdout.write(json.dumps(plant.advance(json.loads(line))) + "\n"); sys.stdout.flush()
    plant.write_log(a.log)


if __name__ == "__main__":
    main()
