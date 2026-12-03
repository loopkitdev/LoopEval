"""A virtual person's world, minute by minute: body + modulators + exercise + pump + sensor + behavior.

Everything a simulation needs to be reproducible is in (person, seed): the world re-simulates
deterministically, so the history exported for LoopEval's burn-in and the plant's own state at the
first request agree exactly.

Two drives:
  internal  `run_internal(until)` — a simple open-loop pump user (scheduled basal, calculator meal
            boluses and corrections with the person's own ratios). Used for the burn-in history and
            for quick tests. NOT a model of Loop.
  plant     `advance(t0, t1, doses, samples, state)` — LoopEval commands the doses (protocol v2,
            Sources/EvalCore/Engine/ExternalPlant.swift); the world returns CGM at the sample times
            and the person's carb entries and bolus requests.

Ground truth (true BG, IG-free CGM error, carbs eaten, insulin delivered vs absorbed, every behavior
event) is kept in `self.truth` for scoring.
"""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd

from .behavior import Behavior, sample_behavior_traits
from .device import Pump, SiteTraits
from .exercise import Exercise
from .modulators import Modulators, sample_mod_traits
from .physiology import Body
from .sensor import Sensor

EPOCH = pd.Timestamp("2026-01-05T00:00:00Z")      # a Monday; local time = UTC in the simulation
AUTOBOLUS_AF = 0.4                                 # LoopEval's default auto-bolus application factor (SimulateCommand)
import os as _os
NET_AF = _os.environ.get("PLANT_NET_AF") == "1"     # workaround for binaries older than main 8e86860 -> ead37028 (post-2026-10-25-rewrite hash; the old one is NOT an ancestor of current main, so test against ead37028)
DAY = 1440.0


# Loop not acting (donors' disruptions.csv, 168 pilot donors; LESSONS 60): offline gaps and merged mixed windows run the
# scheduled basal with nothing corrected — 0.9/day mean (0.6 median), duration lnN(32 min, 0.86) in 5–360 (2.9% of
# windows ran longer: mostly pumpless stretches, insulin unknown, left out); pump-error cycles keep the last command for
# ~3 min, 2.4/day median. Start hours follow the pooled donor distribution (daytime-heavy).
OUTAGE_HOURS = [0.03, 0.027, 0.018, 0.017, 0.017, 0.019, 0.027, 0.037, 0.041, 0.045, 0.046, 0.047, 0.05, 0.05, 0.05,
                0.056, 0.054, 0.06, 0.06, 0.058, 0.055, 0.056, 0.046, 0.033]




def _num(v) -> bool:
    """True for a real number passed through `--set` or an ARM_ENABLE JSON dict.

    The guard used to be `isinstance(v, float)`, which silently DROPPED integers:
    `"ge_order": 3` in a JSON arm file is an int, `isinstance(3, float)` is False, and the
    knob never reached the body - the arm then ran as its own control and scored
    bit-identical to it (LESSONS 655; it cost the `ge_order` change-response verdict, which
    was recorded as "prediction neutral" on the strength of a no-op). bool is excluded
    because `True` is an int in Python and a switch must not be read as the number 1.
    """
    return isinstance(v, (int, float)) and not isinstance(v, bool)

def plan_outages(person, days: int, rng, missed: bool = False) -> list:
    """[(start_min, end_min, reason)] for the whole run, at the donor's own rates (templates.add_disruption_rates).
    `missed` (LESSONS 377): also the donor's short missed Loop cycles (gaps of 1 and 2–3 five-minute slots without a
    dosing decision, templates.add_missed_cycles) as pump_error windows — the pump keeps its last command."""
    rates = person.traits.get("template_rates", {})
    def num(k, default):
        v = rates.get(k)
        try:
            v = float(v)
        except (TypeError, ValueError):
            return default
        return v if np.isfinite(v) else default
    off_day, perr_day = num("offline_day", 0.75), num("perr_day", 2.4)
    h = np.array(OUTAGE_HOURS); h = h / h.sum()
    out = []
    rm = np.random.default_rng(int(getattr(person, "seed", 0)) + 29)     # own stream: the other outages are unchanged
    for d in range(days):
        for _ in range(rng.poisson(off_day)):
            st = d * DAY + (rng.choice(24, p=h) + rng.random()) * 60
            dur = float(np.clip(np.exp(rng.normal(math.log(32.0), 0.86)), 5.0, 360.0))
            out.append((st, st + dur, "loop_offline"))
        for _ in range(rng.poisson(perr_day)):
            st = d * DAY + (rng.choice(24, p=h) + rng.random()) * 60
            out.append((st, st + 3.0, "pump_error"))
        if missed:
            for k, n_slots in (("miss1_day", (1,)), ("miss23_day", (2, 3))):
                for _ in range(rm.poisson(num(k, 0.0))):
                    st = d * DAY + (rm.choice(24, p=h) + rm.random()) * 60
                    out.append((st, st + 5.0 * float(rm.choice(n_slots)), "pump_error"))
    return sorted(out)


def activity_carbs(person, bt, g_clamp: float = 140.0, ex_b: float | None = None, frag: bool = False,
                   frag_on: float | None = None, alpha: float | None = None, sat_k: float | None = None) -> float:
    """Grams of glucose per day the person's EXPECTED everyday activity disposes of: the same body over one day
    at its true basal insulin, glucose clamped at g_clamp, with and without the activity (episodes at the person's
    rate and mean duration, mid-day; waking background), difference of the glucose the clamp had to add."""
    from .exercise import ExerciseParams
    import math as _m
    bp = person.body
    out = []
    for active in (True, False):
        b = Body(bp, person.formulation); br = b.basal_rate_u_per_h(); b.prime(br)
        kw = {} if ex_b is None else dict(b=ex_b[0], z_power=ex_b[1])
        if alpha is not None: kw["alpha"] = alpha
        if sat_k is not None: kw["sat_k"] = sat_k
        ex = Exercise(ExerciseParams(gain=bt.act_gain, background=bt.act_bg if active else 0.0, frag=frag,
                                     frag_seed=int(person.seed) + 1811, **({"frag_on_med": frag_on} if frag_on else {}), **kw))
        if active:
            dur = bt.act_dur * _m.exp(0.75 ** 2 / 2)
            inten = 0.7 * (3.0 * _m.exp(0.2 ** 2 / 2) - 1.0) / (bt.metmax - 1.0)
            n = bt.act_rate
            k = int(n); frac = n - k
            for i in range(k + (1 if frac > 0 else 0)):
                ex.add(9 * 60 + i * 150, dur * (frac if i == k else 1.0), inten, 0.0)
        added = 0.0
        for m in range(1440):
            awake = 7 * 60 <= m < 23 * 60
            e = ex.at(m, awake=awake)
            b.infuse(br / 60.0, m)
            b.g = g_clamp
            b.step(1.0, ex_intensity=e["ex_intensity"], ex_si_boost=e["ex_si_boost"], abs_mult=e["abs_mult"])
            added += (g_clamp - b.g) * bp.vg * bp.bw / 1000.0      # g of glucose to restore the clamp
        out.append(added)
    return max(0.0, out[0] - out[1])


def ts(minute: float) -> str:
    return (EPOCH + pd.Timedelta(minutes=float(minute))).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def minute_of(iso: str) -> float:
    return (pd.Timestamp(iso) - EPOCH).total_seconds() / 60.0


def _gap_mult(person):
    """The donor's own CGM gap rates over the family's measured ones (templates.add_gap_rates; LESSONS 107)."""
    from .sensor import MEASURED_GAPS
    fam = MEASURED_GAPS.get(person.sensor, MEASURED_GAPS["Dexcom G7"])
    r = person.traits.get("template_rates", {})
    gs, gl = r.get("gap_short", np.nan), r.get("gap_long", np.nan)
    ms = float(gs) / sum(fam[:4]) if np.isfinite(gs) else 1.0
    ml = float(gl) / sum(fam[4:]) if np.isfinite(gl) else 1.0
    return (ms, ml)


class World:
    def __init__(self, person, days: int, seed: Optional[int] = None, enable: Optional[dict] = None):
        # A4d dose-dependent bolus absorption, default since 2026-10-20 (LESSONS 155, 433, 437): Heise 2017 aspart tmax 65.7 /
        # 72.1 / 75.2 min at 0.1 / 0.2 / 0.4 U/kg → β ≈ 0.1; --set dose_beta=0 turns it off
        _db = float(enable["dose_beta"]) if enable and _num(enable.get("dose_beta")) else 0.1
        if _db != person.body.dose_beta:
            person = copy.copy(person); person.body = person.body.scaled(dose_beta=_db)
        if enable and enable.get("kappa_ins"):
            # experiment (LESSONS 292): insulin-dependent κ (Best 1981)
            person = copy.copy(person); person.body = person.body.scaled(kappa_ins=1.0)
        if enable and enable.get("ceiling_speed"):
            # experiment (LESSONS 150): the meal's own speed scales the stomach's energy ceiling
            person = copy.copy(person); person.body = person.body.scaled(ge_cap_speed=1.0)
        if enable and _num(enable.get("meal_k")):
            person = copy.deepcopy(person)        # calibration override: meal absorption speed multiplier
            person.body = person.body.scaled(kempt=person.body.kempt * enable["meal_k"], kabs=person.body.kabs * enable["meal_k"])
        if enable and _num(enable.get("ge_kcal_mult")):
            # experiment (LESSONS 301): the energy ceiling × m for everyone, the person's spread kept (Km fixed, so kempt follows)
            person = copy.deepcopy(person); m_ = enable["ge_kcal_mult"]
            person.body = person.body.scaled(ge_kcal_max=person.body.ge_kcal_max * m_, kempt=person.body.kempt * m_)
        if enable and _num(enable.get("ge_beta")):   # Elashoff power-exponential emptying shape (L 591)
            person = copy.copy(person); person.body = person.body.scaled(ge_beta=float(enable["ge_beta"]))
        if enable and _num(enable.get("kabs_m")):
            # GUT absorption alone, unlike `meal_k` which scales emptying with it (L 627). The default 0.05 was
            # calibrated to the donors' LABELLED small pulses, a target the stale-label fix moved (L 626); Dalla Man
            # identifies 0.057 and UVA/Padova 0.21 +/- 0.21. kabs sets the appearance TAIL, so it is the lever for
            # the corrected duration and peak-height rows that gastric order barely touches.
            person = copy.deepcopy(person)
            person.body = person.body.scaled(kabs=person.body.kabs * float(enable["kabs_m"]))
        if enable and _num(enable.get("ge_kcal")):
            person = copy.deepcopy(person)        # gastric-emptying energy ceiling, kcal/min (the body and behavior both read it)
            person.body = person.body.scaled(ge_kcal_max=enable["ge_kcal"])
        if enable and _num(enable.get("rcl_mult")):
            person = copy.deepcopy(person)        # renal clearance above threshold: Hovorka 0.003/min (default) vs UVA/Padova
            person.body = person.body.scaled(rcl=person.body.rcl * enable["rcl_mult"])   # ke1 0.0005 on Gp ≈ ×1/6 (evidence/01 §4.3)
        if enable and _num(enable.get("ge_mult")):
            person = copy.deepcopy(person)        # scales the person's emptying (Vmax and kempt together, Km fixed): centre of
            b = person.body                       # the between-person distribution, inside evidence/09's 2–5 kcal/min
            person.body = b.scaled(ge_kcal_max=b.ge_kcal_max * enable["ge_mult"], kempt=b.kempt * enable["ge_mult"])
        if enable and (_num(enable.get("ins_p2")) or _num(enable.get("ins_p2e"))):
            person = copy.deepcopy(person)        # insulin-action rates (ablation: clamp-fitted vs Loop-curve action)
            person.body = person.body.scaled(p2=enable.get("ins_p2", person.body.p2), p2e=enable.get("ins_p2e", person.body.p2e))
        if enable and _num(enable.get("ge_gamma")):
            person.body = person.body.scaled(ge_gamma=enable["ge_gamma"])
        if enable and _num(enable.get("ge_hyper")):
            person = copy.deepcopy(person)
            person.body = person.body.scaled(ge_hyper=enable["ge_hyper"])
        self.person = person
        self.days = days
        # per-bolus absorption spread (A4): 0.15 net of SI from repeat clamps (Heise 2017); free-living estimates are wider
        # (Schiavon ATTD 2020: intra-individual CV of absorption parameters 34–94% under closed loop) (LESSONS 209)
        self.dose_cv = float(enable["dose_cv"]) if enable and _num(enable.get("dose_cv")) else 0.15
        seed = person.seed if seed is None else seed
        ss = np.random.SeedSequence(seed)
        r_mod, r_beh, r_sen, r_pump, r_abs, r_misc = [np.random.default_rng(s) for s in ss.spawn(6)]
        self.mod_traits = person.traits.get("mod") or sample_mod_traits(r_misc, person.age, person.sex)
        if (enable or {}).get("circ_own") and person.truth.get("circ_levels") is not None:
            self.mod_traits.circ_levels = tuple(person.truth["circ_levels"])
        if person.truth.get("basal_profile") and self.mod_traits.dawn:
            # a donor's own basal profile already carries their dawn need (the body's EGP follows it); on quiet mornings
            # donors' delivered insulin falls 05–07 vs 01–03 (0.92) and glucose drifts −7 mg/dL 03→07, which the
            # profile alone reproduces (−5.6) while the extra dawn bump gave +11 (LESSONS 51)
            self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.dawn = False
        if enable:
            self.mod_traits.enabled.update({k: v for k, v in enable.items() if k in self.mod_traits.enabled})
            if _num(enable.get("heat_a")) or _num(enable.get("heat_T")):
                self.mod_traits = copy.deepcopy(self.mod_traits)
                if _num(enable.get("heat_a")): self.mod_traits.heat_a = enable["heat_a"]; self.mod_traits.enabled["heat"] = True
                if _num(enable.get("heat_T")): self.mod_traits.heat_T = enable["heat_T"]
            if _num(enable.get("day_rho")):
                # experiment (LESSONS 457): persistence of the intrinsic day-level SI (B3, sd from repeat clamps), which no
                # controlled study sizes; fitted to the donors' TDD day-to-day autocorrelation (Pete 2026-10-20: fit from data)
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.day_rho = enable["day_rho"]
            if enable.get("menstrual_late"):
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.menstrual_shape = "late"
                self.mod_traits.enabled["menstrual"] = True
            if "steroid" in enable and "steroid" not in self.mod_traits.enabled:      # persons sampled before B14
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.enabled["steroid"] = bool(enable["steroid"])
            if _num(enable.get("preg_week")) and getattr(self.mod_traits, "menstruating", False):
                # scenario X9: menstruating people are pregnant at this gestational week from day 0; no menstrual cycle
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.preg_week = enable["preg_week"]
                self.mod_traits.menstruating = False
            if enable.get("gh_pulse_net"):
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.gh_pulse_net = True
            if _num(enable.get("gh_pulse_amp")):
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.gh_pulse_amp = enable["gh_pulse_amp"]
            if "gh_pulse" in enable and "gh_pulse" not in self.mod_traits.enabled:      # persons sampled before B2b
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.enabled["gh_pulse"] = bool(enable["gh_pulse"])
            if _num(enable.get("ultra_amp")) or _num(enable.get("ultra_per")):
                self.mod_traits = copy.deepcopy(self.mod_traits)
                if _num(enable.get("ultra_amp")): self.mod_traits.ultra_amp = enable["ultra_amp"]
                if _num(enable.get("ultra_per")): self.mod_traits.ultra_per = enable["ultra_per"]
            if "ultradian" in enable and "ultradian" not in self.mod_traits.enabled:   # persons sampled before B4b
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.enabled["ultradian"] = bool(enable["ultradian"])
            if _num(enable.get("day_tau")):
                self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.day_tau = enable["day_tau"]
            if _num(enable.get("circ_uniform")) and enable["circ_uniform"] > 0:
                # experiment: the seven Visentin classes equally likely (Hinshaw 2013: no population B/L/D pattern in T1D)
                from .modulators import VISENTIN
                self.mod_traits = copy.deepcopy(self.mod_traits)
                self.mod_traits.circ_class = VISENTIN[int(np.random.default_rng(person.seed + 11).integers(len(VISENTIN)))][0]
            if _num(enable.get("circ_swing")):
                self.mod_traits = copy.deepcopy(self.mod_traits)
                self.mod_traits.circ_swing = enable["circ_swing"]
                self.mod_traits.circ_low = float(np.clip(1.0 - enable["circ_swing"] * (1.0 - self.mod_traits.circ_raw), 0.4, 1.0))
        self.enable = dict(exercise=True, site_failure=True, pump_faults=True, compression=True, behavior_defense=True, graze=True,
                           perfect_person=False, fat=True, lipohypertrophy=True)
        if enable: self.enable.update({k: v for k, v in enable.items() if k in self.enable and isinstance(v, bool)})
        if enable and enable.get("si_var_own"):
            # the residual in a form insulin acts on (LESSONS 543): the intraday log-SI OU (B4 slot), its size per person from
            # the template (`si_var`, fitted on the donor's glucose SD), in place of the meal-size spread fit (L 534)
            sv = (person.traits.get("resid") or {}).get("si_var")
            self.mod_traits = copy.deepcopy(self.mod_traits); self.mod_traits.enabled["intraday"] = True
            if sv is not None and np.isfinite(sv): self.mod_traits.intra_sd = float(sv)
        self.mods = Modulators(self.mod_traits, days)
        if enable and enable.get("steroid_course"):
            # scenario: one glucocorticoid course starting on day 3 (B14), whatever the person's own draw
            self.mods.gc = self.mods._glucocorticoid(self.mod_traits, force_day=3)
            self.mod_traits.enabled["steroid"] = True
        if enable and _num(enable.get("snack_minus")):
            person.traits["snack_minus"] = float(enable["snack_minus"])   # labeled pulses that are not eating (LESSONS 127)
        # window g-eq → grams by the donor's labelled-per-entered ratio: the donor's labelled morning load holds body-made
        # dawn rises the twin's own body adds again; default since 2026-10-19 (LESSONS 346); --disable slot_true
        person.traits["slot_true"] = bool((enable or {}).get("slot_true", True))
        if enable and "snack_entry_hours" in enable: person.traits["snack_entry_hours"] = bool(enable["snack_entry_hours"])
        # the donor's own meal / snack split of carb entries, default since 2026-10-19 (LESSONS 280); --disable entry_split
        person.traits["entry_split"] = bool(enable.get("entry_split", True)) if enable else True
        person.traits["entry_win"] = bool((enable or {}).get("entry_win", True))      # default since 2026-10-19 (LESSONS 345)
        # per-person aerobic capacity from the donor's own recorded workout intensity instead of the lnN(9, 0.25)
        # prior, for the donors who record them (templates.add_metmax_own; L 631)
        person.traits["met_own"] = bool((enable or {}).get("met_own", False))
        self.beh_traits = person.traits.get("behavior") or sample_behavior_traits(r_beh, person)
        if person.traits.get("beh_set"):     # diagnostic trait overrides carried on the Person (the plant runs in its own process)
            self.beh_traits = copy.deepcopy(self.beh_traits)
            for k_, v_ in person.traits["beh_set"].items(): setattr(self.beh_traits, k_, v_)
        if enable and _num(enable.get("meal_slow")):
            self.beh_traits.meal_slow_frac = enable["meal_slow"]
        if enable and _num(enable.get("meal_wave2")):      # A10c second gastric wave (L 573)
            self.beh_traits = copy.deepcopy(self.beh_traits); self.beh_traits.meal_wave2 = float(enable["meal_wave2"])
        if enable and _num(enable.get("meal_wave2_delay")):
            self.beh_traits = copy.deepcopy(self.beh_traits); self.beh_traits.meal_wave2_delay = float(enable["meal_wave2_delay"])
        if enable and _num(enable.get("main_w")):
            self.beh_traits.main_weight = enable["main_w"]
        if enable and _num(enable.get("meal_fast")):
            self.beh_traits.meal_fast_frac = enable["meal_fast"]
        if enable and _num(enable.get("lead_shift")):
            self.beh_traits.lead_shift = enable["lead_shift"]
        if enable and enable.get("lead_own") is False:      # back to the four category windows
            self.beh_traits.lead_own = False
        if enable and _num(enable.get("lead_sd")):
            self.beh_traits.lead_sd = enable["lead_sd"]
        if enable and _num(enable.get("meal_drink_p")):
            self.beh_traits.meal_drink_p = float(enable["meal_drink_p"])
        if enable and _num(enable.get("meal_drink_share")):
            self.beh_traits.meal_drink_share = float(enable["meal_drink_share"])
        if (enable or {}).get("count_brazeau", True):   # default since 2026-10-19 (Brazeau 2013; LESSONS 304); --disable count_brazeau
            self.beh_traits = copy.deepcopy(self.beh_traits); self.beh_traits.count_size = "brazeau"   # LESSONS 146
        if enable and _num(enable.get("pro_shift")):
            self.beh_traits.pro_onset = self.beh_traits.pro_onset + float(enable["pro_shift"])   # LESSONS 126
        if enable and enable.get("own_clock"):
            self.beh_traits.own_clock = True
        if enable and _num(enable.get("clk_sd_mult")):      # within-person meal-clock regularity (L 731)
            self.beh_traits.clk_sd_mult = float(max(0.0, enable["clk_sd_mult"]))
        if enable and enable.get("entry_clock"):
            self.beh_traits.entry_clock = True
        if enable and "graze_fast" in enable:
            self.beh_traits.graze_fast = bool(enable["graze_fast"])      # default on (LESSONS 158); --disable graze_fast
        if enable and _num(enable.get("graze_keep")):
            self.beh_traits.graze_keep = float(np.clip(enable["graze_keep"], 0.0, 1.0))
        if enable and _num(enable.get("corr_x_beta")):
            self.beh_traits.corr_x_beta = float(enable["corr_x_beta"])     # experiment (LESSONS 539)
        if enable and enable.get("corr_rec_gate"):
            self.beh_traits.corr_rec_gate = True       # experiment (LESSONS 538)
        if enable and enable.get("site_clock"):
            self.beh_traits.site_clock = True          # experiment (LESSONS 523)
        if enable and enable.get("pump_off"):
            self.beh_traits.pump_off = True            # B16, the person's own pump suspend (L 700)
        if enable and _num(enable.get("pump_off_rate")):
            self.beh_traits.pump_off_rate = float(enable["pump_off_rate"])
        if enable and _num(enable.get("announce_mult")):
            self.beh_traits.announce_mult = float(np.clip(enable["announce_mult"], 0.0, 1.0))
        if enable and enable.get("meal_gap_gev") is False:
            self.beh_traits.meal_gap_gev = False
        if enable and _num(enable.get("count_sd_mult")):
            # per-meal mismatch between the grams dosed for and the glucose delivered (ablation, LESSONS 149)
            self.beh_traits.count_sd = self.beh_traits.count_sd * enable["count_sd_mult"]
        if enable and _num(enable.get("graze_split")):
            # experiment (LESSONS 162): the same daily grazing grams as k times as many sips and bites, 1/k the size
            k_ = float(enable["graze_split"])
            self.beh_traits.graze_per_day = self.beh_traits.graze_per_day * k_
            self.beh_traits.graze_g = self.beh_traits.graze_g / k_
        if enable and enable.get("skip_drop"):
            self.beh_traits.skip_drop = True
        if enable and enable.get("split_full"):
            self.beh_traits.split_full = True
        if enable and enable.get("corr_own"):
            self.beh_traits.corr_own = True
        if enable and enable.get("corr_size_own"):
            self.beh_traits.corr_size_own = True
        if enable and enable.get("stack_own"):
            self.beh_traits.stack_own = True
        if enable and enable.get("graze_unann"):
            self.beh_traits.graze_unann = True
        if enable and enable.get("corr_trend"):
            self.beh_traits.corr_trend = True
        if enable and enable.get("ex_no_eat"):
            self.beh_traits.ex_no_eat = True
        if enable and _num(enable.get("course_p")):
            self.beh_traits.course_p = enable["course_p"]
        if enable and _num(enable.get("course_f")):
            self.beh_traits.course_f = enable["course_f"]
        if enable and _num(enable.get("main_speed")):
            self.beh_traits.main_speed = enable["main_speed"]
        if enable and _num(enable.get("count_shift")):
            self.beh_traits.count_shift = enable["count_shift"]
        if enable and _num(enable.get("pro_glc")):
            self.beh_traits.pro_glc = enable["pro_glc"]
        if enable and enable.get("ge_full_kcal"):
            self.beh_traits.ge_full_kcal = True
        if enable and enable.get("unent_light"):
            self.beh_traits.unent_light = True
        if enable and enable.get("unent_split"):
            self.beh_traits.unent_split = True
        if enable and _num(enable.get("entry_size_b")):
            self.beh_traits.entry_size_b = enable["entry_size_b"]
        if enable and enable.get("ex_mets"):
            self.beh_traits.ex_mets = True
        if enable and enable.get("ex_dur_cap"):      # C5 intensity capped by session length (LESSONS 554)
            self.beh_traits.ex_dur_cap = True
        if enable and "ex_cap_fit" in enable:        # that cap + METmax raised to what the person's sessions need.
            # Honour an explicit False: the trait defaults True since 2026-11-01, and a set-True-only branch made
            # `--disable ex_cap_fit` a silent no-op, so the previous reference could not be reproduced (L 580)
            self.beh_traits = copy.deepcopy(self.beh_traits)
            self.beh_traits.ex_cap_fit = bool(enable["ex_cap_fit"])
        if enable and _num(enable.get("meal_lag")):    # gastric lag phase, minutes (L 595)
            self.beh_traits = copy.deepcopy(self.beh_traits)
            self.beh_traits.meal_lag = float(enable["meal_lag"])
        if enable and enable.get("pro_g_own"):       # proactive snack size from the donor's own low-onset pulse (L 588)
            # the assignment happens HERE, not in sample_behavior_traits: that has already returned by now, so a
            # flag-only branch there would never fire (the ex_cap_fit / ov_dur_own wiring bug, L 580, 586)
            self.beh_traits = copy.deepcopy(self.beh_traits)
            self.beh_traits.pro_g_own = True
            if np.isfinite(self.beh_traits.low_pro_g):
                from .behavior import LABEL_PRO_F
                g0 = self.beh_traits.pro_grams
                self.beh_traits.pro_grams = float(np.clip(self.beh_traits.low_pro_g * LABEL_PRO_F, 6.0, 40.0))
                # the donors eat bigger AND less often at a low (0.548 pulses/h below 80 at 30 g against the twins'
                # 0.672 at 24 g), holding ~16.4 g/h; sizing alone raised the carbohydrate ~25% and the TDD gap with
                # it (L 588), so the refractory stretches by the same factor to conserve grams per hour below 80
                if self.beh_traits.pro_carb_fix and g0 > 0:
                    self.beh_traits.pro_refractory = float(np.clip(
                        self.beh_traits.pro_refractory * self.beh_traits.pro_grams / g0, 10.0, 240.0))
        if enable and "ov_dur_own" in enable:        # override length from the donor's own spread (L 586); default True
            self.beh_traits = copy.deepcopy(self.beh_traits)
            self.beh_traits.ov_dur_own = bool(enable["ov_dur_own"])
        if enable and _num(enable.get("ex_min")):        # usual session length, minutes (L 567)
            self.beh_traits = copy.deepcopy(self.beh_traits)
            self.beh_traits.ex_minutes = float(self.beh_traits.ex_minutes * enable["ex_min"] / 40.0)
        if enable and _num(enable.get("act_rho")):       # day-to-day persistence of everyday activity (L 584)
            self.beh_traits = copy.deepcopy(self.beh_traits); self.beh_traits.act_rho = float(enable["act_rho"])
        if enable and _num(enable.get("ex_headroom")):   # METs of capacity above the usual session (L 564)
            self.beh_traits = copy.deepcopy(self.beh_traits); self.beh_traits.ex_headroom = float(enable["ex_headroom"])
        if enable and enable.get("sleep_own"):
            # experiment (LESSONS 499): the sleep window centred on the donor's own quietest hours of user actions
            # (templates.add_sleep_mid), keeping the person's drawn sleep length
            try: sm_ = float(person.traits.get("template_rates", {}).get("sleep_mid_h"))
            except (TypeError, ValueError): sm_ = float("nan")
            if np.isfinite(sm_):
                self.beh_traits = copy.deepcopy(self.beh_traits); bt_ = self.beh_traits
                dur_ = (bt_.wake - bt_.bed) % 1440.0
                bt_.wake = (sm_ * 60.0 + dur_ / 2.0) % 1440.0
                bt_.bed = bt_.wake - dur_ + 1440.0       # the priors' convention: bed > wake, past 1440 after midnight
        if enable and enable.get("ex_time"):
            # experiment (LESSONS 497): sessions timed, counted and sized as the donor's recorded workouts where the donor
            # records consistently (templates.add_ex_timing), else on the recorders' pooled timing
            self.beh_traits = copy.deepcopy(self.beh_traits)
            bt_, tr_ = self.beh_traits, person.traits.get("template_rates", {})
            bt_.ex_time = True
            def _f(k):
                try: v = float(tr_.get(k)); return v if np.isfinite(v) else None
                except (TypeError, ValueError): return None
            if _f("ex_am_own") is not None: bt_.ex_am = _f("ex_am_own")
            if _f("ex_week_own") is not None: bt_.ex_per_week = _f("ex_week_own")
            if _f("ex_dur_own") is not None: bt_.ex_minutes = _f("ex_dur_own")
            hs = tr_.get("ex_hours_own")
            if isinstance(hs, str) and hs.strip(): bt_.ex_hours = [float(x) for x in hs.split()]
        if enable and _num(enable.get("wake_mult")):
            # experiment (LESSONS 274): the chance a night alarm wakes the person, scaled
            self.beh_traits.p_wake_alarm = float(min(0.98, self.beh_traits.p_wake_alarm * enable["wake_mult"]))
        if enable and _num(enable.get("ex_surge")):
            # C4 calibration: catecholamine EGP surge, mg/kg/min at intensity 1 for fully anaerobic work (LESSONS 247)
            person = copy.deepcopy(person); person.body = person.body.scaled(ex_egp_surge=enable["ex_surge"]); self.person = person
        if (enable or {}).get("skip_own", True):
            # default since 2026-10-19 (LESSONS 368; --disable skip_own): the donor's own breakfast-skip share (days with no labeled pulse >= 10 g-eq at
            # 05:00-10:30 local; donors median 0.18, the sim's constant 0.10)
            try:
                sk_ = float(person.traits.get("template_rates", {}).get("skip_bfast"))
                if np.isfinite(sk_): self.beh_traits.skip_breakfast = float(np.clip(sk_, 0.0, 0.9))
            except (TypeError, ValueError):
                pass
        if enable and enable.get("log_own"):
            # experiment (LESSONS 179): the donor's own treatment-logging rate (carb entries with no bolus within 30 min at
            # CGM < 130, per day) over the sim's median 1.4 treatments a day, as the person's logging probability
            # preferred: the donor's share of low-start labeled pulses (< 75 mg/dL) that were entered (LESSONS 179);
            # fallback: the logged-treatment rate over the sim's 1.4 treatments a day
            tr_ = person.traits.get("template_rates", {})
            try:
                sh_ = float(tr_.get("low_entered_share"))
            except (TypeError, ValueError):
                sh_ = float("nan")
            if np.isfinite(sh_):
                self.beh_traits.p_log_pro = self.beh_traits.p_log_rescue = float(np.clip(sh_, 0.0, 1.0))
            else:
                try:
                    r_ = float(tr_.get("treat_log_day"))
                    if np.isfinite(r_):
                        self.beh_traits.p_log_pro = self.beh_traits.p_log_rescue = float(np.clip(r_ / 1.4, 0.0, 1.0))
                except (TypeError, ValueError):
                    pass
        if enable and _num(enable.get("p_log_pro")):
            self.beh_traits.p_log_pro = enable["p_log_pro"]
        if enable and _num(enable.get("p_log_rescue")):
            self.beh_traits.p_log_rescue = enable["p_log_rescue"]
        if enable and _num(enable.get("pro_onset_add")):
            # pro_onset_add (experiment, LESSONS 791, Pete 2026-12-03): shift the PRE-EMPTIVE onset, the
            # projected glucose below which the person snacks before a low. mg/dL, NEGATIVE = acts later and
            # less often = more low time. It is the largest low-side lever in the model (1.44-1.58 events/day,
            # 80-86% of the twins' low-side treatment volume) and the least constrained: `pro_onset` is a
            # COHORT fit N(60, 20) "fitted to the donors' lows" (L 409), made when those lows came from
            # `resid_m`, and a donor record cannot tell a pre-emptive snack from any other unbolused entry,
            # so it has no donor counterpart. Stale for a drift-free body by L 785's argument.
            self.beh_traits = copy.deepcopy(self.beh_traits)
            self.beh_traits.pro_onset = float(self.beh_traits.pro_onset) + float(enable["pro_onset_add"])
        if enable and _num(enable.get("unl_mult")):
            # direct refit hook (L 603): `unl_mult` was readable only through the off-by-default `unl_own`
            # experiment and only from the template, so `--set unl_mult` was a silent no-op
            self.beh_traits = copy.deepcopy(self.beh_traits)
            self.beh_traits.unl_mult = float(enable["unl_mult"])
        if enable and enable.get("unl_own"):
            # unl_own (experiment, LESSONS 449): unlogged eating sized from the donor's own unannounced load more than 6 h from
            # a logged meal (labelled, like for like): the twins' far load is ~16 g-eq/day of body-made rises plus ~56 of
            # unlogged eating whatever the donor (LESSONS 448), so the eating part is scaled to the donor's far load less 16
            fu = person.traits.get("template_rates", {}).get("far_unann")
            um = person.traits.get("template_rates", {}).get("unl_mult")
            if um is not None and np.isfinite(float(um)):
                # a multiplier fitted on the person's own twins (template unl_mult, LESSONS 491): their far load measured
                # like for like against the donor's, instead of the cohort-average mapping below
                self.beh_traits = copy.deepcopy(self.beh_traits)
                self.beh_traits.unl_mult = float(np.clip(float(um), 0.3, 3.0))
            elif fu is not None and np.isfinite(float(fu)):
                self.beh_traits = copy.deepcopy(self.beh_traits)
                self.beh_traits.unl_mult = float(np.clip((float(fu) - 16.0) / 56.0, 0.3, 2.0))
        if enable and enable.get("entry_size_own"):
            # entry_size_own (experiment, LESSONS 491): the person's own size preference in what they enter (template entry_b)
            eb = person.traits.get("template_rates", {}).get("entry_b")
            if eb is not None and np.isfinite(float(eb)) and float(eb) > 0:
                self.beh_traits = copy.deepcopy(self.beh_traits)
                self.beh_traits.entry_b = float(eb)
        for k_ in ("night_pro", "uls"):     # default since 2026-10-20 (LESSONS 442–443; --disable night_pro,uls)
            if (enable or {}).get(k_, True):
                self.beh_traits = copy.deepcopy(self.beh_traits); setattr(self.beh_traits, k_, True)
        if enable and enable.get("graze_eve"):
            self.beh_traits.graze_eve = True
        if (enable or {}).get("macro_own", True):   # default since 2026-10-20 (Pete: the mix is a personal trait; LESSONS 432; --disable macro_own)
            self.beh_traits = copy.deepcopy(self.beh_traits); self.beh_traits.macro_own = True
        if enable and "slot_comp" in enable:
            self.beh_traits = copy.deepcopy(self.beh_traits); self.beh_traits.slot_comp = bool(enable["slot_comp"])
        if enable and _num(enable.get("snack_fast")):
            self.beh_traits.snack_fast_frac = enable["snack_fast"]          # snacks' fast share (LESSONS 159)
        if enable and _num(enable.get("gi_cv")):
            self.beh_traits.gi_cv = enable["gi_cv"]            # per-meal emptying-speed spread (ablation, LESSONS 147)
        if enable and _num(enable.get("meal_fast_sd")):
            self.beh_traits.meal_fast_sd = enable["meal_fast_sd"]
        if enable and _num(enable.get("meal_slow_k")):
            self.beh_traits.meal_slow_k = enable["meal_slow_k"]
        if enable and enable.get("perfect_person"):
            # diagnostic: every meal entered exactly and bolused at the meal; no snacks, no exercise
            t = self.beh_traits
            t.p_entry_meal = t.p_entry_snack = 1.0; t.count_bias = 0.0; t.count_sd = 0.0
            t.p_bolus_with_entry = 1.0; t.bolus_timing = "immediate"; t.lead_own = False; t.calc_up = t.calc_down = 0.0
            t.ex_per_week = 0.0; t.p_free_bolus = 0.0
        if not self.enable["graze"]: self.beh_traits.graze_per_day = 0.0
        if enable and enable.get("act_day_var") is False: self.beh_traits.act_day_var = False
        if enable and _num(enable.get("act_after_meal")): self.beh_traits.act_after_meal = enable["act_after_meal"]   # experiment (LESSONS 303)
        if enable and enable.get("intake_var") is False: self.beh_traits.intake_cv = 1e-6
        self.beh = Behavior(self.beh_traits, person, r_beh)
        self.beh.defense = self.enable["behavior_defense"]      # rescues and proactive snacks (switch was unwired before)
        if enable and enable.get("overrides") is False:       # ablation: no Temporary Overrides
            self.beh_traits.ov_less_day = 0.0; self.beh_traits.ov_tgt_day = 0.0; self.beh_traits.p_more = 0.0
        if enable and enable.get("reactive_overrides") is False:
            self.beh_traits.p_more = 0.0
        from .exercise import ExerciseParams
        self.ex_b = (enable.get("ex_b"), enable.get("ex_zp", 1.0)) if enable and _num(enable.get("ex_b")) else None
        # C1 / C2 sizes against T1DEXI (experiment, off; LESSONS 494): ex_up_mult scales the insulin-independent uptake
        # (ex_uptake, a [J] median), ex_alpha sets the acute SI boost per unit intensity (Romeres 2021: 2.0). Both reach the
        # activity-carbs probe, so the person still eats for the activity their body now spends
        if enable and _num(enable.get("ex_up_mult")):
            person.body = person.body.scaled(ex_uptake=person.body.ex_uptake * enable["ex_up_mult"])
        self.ex_alpha = float(enable["ex_alpha"]) if enable and _num(enable.get("ex_alpha")) else None
        # C2 saturating in intensity, k 0.1 (default since 2026-10-23, LESSONS 495; --set ex_sat=0 restores the linear α·Y)
        self.ex_sat = float(enable["ex_sat"]) if enable and _num(enable.get("ex_sat")) else 0.1
        if self.ex_sat <= 0: self.ex_sat = None
        if (enable or {}).get("ex_abs"):     # C1 keyed to absolute work rate (LESSONS 565)
            person.body = person.body.scaled(ex_abs=True)
        if (enable or {}).get("ex_post"):    # experiment (LESSONS 507): exercise boost on insulin's action, not its input
            person.body = person.body.scaled(ex_post=True)
        self.act_frag = bool((enable or {}).get("act_frag", True))     # default since 2026-10-18 (Pete, LESSONS 163)
        # posture (LESSONS 163; --disable posture): insulin clamps, the PK's reference, are done supine; sitting up cuts
        # subcutaneous blood flow 29–47% and insulin absorption 19–44% (Hildebrandt 1985, 17 patients with diabetes).
        # Awake = upright: absorption × (1 − p), p per person U(0.19, 0.44) on its own stream; asleep = supine
        # half of Hildebrandt's sitting-vs-flat-supine contrast by default: real evenings include reclining and real
        # sleep is not constant flat supine, so the full step at bedtime overstated the night/day contrast [J]
        # (LESSONS 169: night lows 53% -> 46%, CV and Hurst pass, 37 of 51)
        self.posture_p = (float(enable["posture_mult"]) if enable and _num(enable.get("posture_mult")) else 0.5) \
            * float(np.random.default_rng(int(person.seed) + 1907).uniform(0.19, 0.44)) \
            if (enable or {}).get("posture", True) else 0.0                   # default since 2026-10-18 (Pete, LESSONS 163)
        self.posture_ramp = bool((enable or {}).get("posture_ramp", False))   # experiment (LESSONS 172)
        # sleep_util (experiment, LESSONS 173): sleep lowers glucose utilisation (Van Cauter 1991/1997: at constant glucose
        # infusion glucose rises 20-30% during sleep, ~2/3 from sleep itself, through lower brain and peripheral use).
        # While asleep, net glucose rises by delta × ~1 mg/kg/min of insulin-independent (mostly brain) uptake, delta per
        # person U(0.05, 0.12) [J within the studies' size], ramping in over the first 30 min of sleep
        self.sleep_util = float(np.random.default_rng(int(person.seed) + 2011).uniform(0.05, 0.12)) \
            if (enable or {}).get("sleep_util", True) else 0.0     # default since 2026-10-18 (LESSONS 214)
        self._sleep_since = None
        self.ex_gut = bool((enable or {}).get("ex_gut", False))      # experiment (LESSONS 344)
        self.cr_sleep = float(enable["cr_sleep"]) if enable and _num(enable.get("cr_sleep")) else 0.0   # A9 × sleep (L 550)
        self.potency = float(enable["insulin_potency"]) if enable and _num(enable.get("insulin_potency")) else 1.0
        self.niacin_si = float(enable["niacin_si"]) if enable and _num(enable.get("niacin_si")) else 1.0
        self.ge_am = float(enable["ge_am"]) if enable and _num(enable.get("ge_am")) else 1.25
        self.ge_pm = float(enable["ge_pm"]) if enable and _num(enable.get("ge_pm")) else 0.8
        self.ge_circ = bool((enable or {}).get("ge_circ", True))     # default since 2026-10-19 (LESSONS 339)
        self.ex = Exercise(ExerciseParams(gain=self.beh_traits.act_gain, background=self.beh_traits.act_bg,
                                          frag=self.act_frag, frag_seed=int(person.seed) + 1811,
                                          **({"frag_on_med": float(enable["frag_on"])} if enable and _num(enable.get("frag_on")) else {}),
                                          **({} if self.ex_b is None else dict(b=self.ex_b[0], z_power=self.ex_b[1])),
                                          **({} if self.ex_alpha is None else dict(alpha=self.ex_alpha)),
                                          **({} if self.ex_sat is None else dict(sat_k=self.ex_sat)),
                                          # experiment (LESSONS 497): the C4 surge threshold, share of reserve (default 0.6)
                                          metmax=float(self.beh_traits.metmax),
                                          **({"surge_mets": float(enable["ex_surge_mets"])} if enable and _num(enable.get("ex_surge_mets")) else {}),
                                          **({"surge_width": float(enable["ex_surge_width"])} if enable and _num(enable.get("ex_surge_width")) else {}),
                                          **({"surge_thr": float(enable["ex_surge_thr"])} if enable and _num(enable.get("ex_surge_thr")) else {})))
        # energy balance: a person eats for their activity. The donor's TDD (the measured constraint, G4) was spent
        # in a life that included it, so the glucose their everyday activity uses is added to what they eat
        # (activity_carbs: clamp probe, active day vs rest day; LESSONS 34)
        if self.enable["exercise"] and not (enable or {}).get("perfect_person") and "act_carbs" not in person.traits:
            person.traits["act_carbs"] = activity_carbs(person, self.beh_traits, ex_b=self.ex_b, frag=self.act_frag, alpha=self.ex_alpha, sat_k=self.ex_sat,
                                                        frag_on=float(enable["frag_on"]) if enable and _num(enable.get("frag_on")) else None)
        if self.enable["exercise"]:
            self.beh_traits.carbs_day += person.traits.get("act_carbs", 0.0)
        if (enable or {}).get("budget_all", True) and not (enable or {}).get("perfect_person"):
            # default since 2026-10-18 (Pete, LESSONS 143; --disable budget_all): the donor's TDD covered ALL of their eating, unlogged grazing and hypo treatment
            # included, so the TDD budget pays for the person's expected grazing and the donor's measured rescue carbs
            # (template rescues_per_day × rescue_size_med); meals and snacks share what is left
            bt = self.beh_traits
            graze = bt.graze_per_day * bt.graze_g * float(np.exp(0.4 ** 2 / 2)) * min(1.0, bt.graze_keep)
            rr = person.traits.get("template_rates", {})
            try:
                resc = float(rr.get("rescues_per_day")) * float(rr.get("rescue_size_med"))
            except (TypeError, ValueError):
                resc = 0.0
            if not np.isfinite(resc): resc = 0.0
            bt = self.beh_traits = copy.deepcopy(bt)
            if (enable or {}).get("budget_tight", True):   # default since 2026-10-18 (review loop, LESSONS 202)
                # experiment (LESSONS 202): the TDD budget also pays for pre-emptive carbohydrate (the defense team eats
                # ~8% of the budget on the evidence base, c223) and heavy grazers are not floored at half
                pro = 0.08 * bt.carbs_day
                bt.carbs_day = max(0.2 * bt.carbs_day, bt.carbs_day - graze - resc - pro)
            else:
                bt.carbs_day = max(0.5 * bt.carbs_day, bt.carbs_day - graze - resc)
            if (enable or {}).get("budget_pro", True):
                # default since 2026-10-19 (LESSONS 378; --disable budget_pro): the TDD budget also pays for the meals' protein glucose (A12, pro_glc g per g of
                # protein; ~0.39 g protein per carbohydrate gram over meals and snacks, slot composition included)
                pr_ = 0.39
                if getattr(bt, "macro_own", False):
                    # the person's own protein per carb gram (LESSONS 431), meals and snacks (~0.87 of the meal ratio, as 0.39 / 0.45)
                    e_ = 30.0 * bt.bw; ec = float(np.clip(4.0 * bt.carbs_day, 0.15 * e_, 0.65 * e_))
                    pr_ = 0.87 * 0.31 * (e_ - ec) / 4.0 / (ec / 4.0)
                bt.carbs_day /= 1.0 + bt.pro_glc * pr_
            if enable and _num(enable.get("meal_budget")):
                bt.carbs_day *= enable["meal_budget"]       # experiment (LESSONS 327): meals' share of the TDD budget × this
            self.beh.t = bt                                  # the Behavior was built above with the old traits
        # every day planned now: the export writes the planned Temporary Overrides into the therapy timeline, and
        # the plant's re-simulation reproduces the identical plan (LESSONS 40)
        gi = (lambda d: 0.7 if self.mods.illness(d * DAY + 720)[2] else 1.0) if self.mod_traits.enabled.get("illness") else None
        # GLP-1 receptor agonist adjunct (glp1.py, evidence/16): a per-person trait, off unless --enable glp1
        self.glp1 = None
        if (enable or {}).get("glp1"):
            from .glp1 import GLP1, sample_glp1
            wk = enable.get("glp1_weeks") if _num(enable.get("glp1_weeks")) else None
            ag = ("semaglutide" if enable.get("glp1_sema") else "tirzepatide" if enable.get("glp1_tirz")
                  else "liraglutide" if enable.get("glp1_lira") else None)
            gt = sample_glp1(np.random.default_rng(person.seed + 41), weeks=wk, agent=ag)
            if _num(enable.get("glp1_hour")): gt.inj_hour = enable["glp1_hour"]
            self.glp1 = GLP1(gt)
            if self.glp1.t.retuned and self.glp1.t.weeks_at_start >= 11:
                # people re-tune on the drug: basal −8%, ISF +11%, CR +4% by day 77 (Pasqua 2025)
                self.person = person = copy.deepcopy(person)
                st = person.settings
                st.update(basal_uh=st["basal_uh"] * 0.92, isf=st["isf"] * 1.11, cr=st["cr"] * 1.04)
            g0 = gi
            gi = (lambda d, g0=g0: (g0(d) if g0 else 1.0) * self.glp1.carb_mult(d * DAY + 720))
        tgt_e = person.traits.get("template_rates", {}).get("entered_g_raw")
        if (enable or {}).get("entry_g_own") and tgt_e is not None and np.isfinite(float(tgt_e)) and float(tgt_e) > 0:
            # experiment (LESSONS 220): move grams between meals and unentered grazing so the planned ENTERED grams/day match
            # the donor's own, total intake unchanged (heavy announcers enter most of what they eat; the graze draw is not
            # from data and was taking their meal grams)
            bt = self.beh.t
            g_tot = bt.graze_per_day * bt.graze_g * float(np.exp(0.4 ** 2 / 2))
            for _ in range(3):
                tmp = copy.deepcopy(self.beh); tmp.plan_all(days, gi)
                got = sum(x[1][1].entered or 0.0 for x in tmp.planned if x[1][0] == "enter_meal") / max(days + 1, 1)
                if got <= 0: break
                k = float(np.clip(float(tgt_e) / got, 0.67, 1.5))
                add = bt.carbs_day * (k - 1.0)
                if add > 0: add = min(add, g_tot)                    # only as much as grazing can give up
                bt.carbs_day += add; g_tot = max(g_tot - add, 0.0)
                bt.graze_per_day = g_tot / max(bt.graze_g * float(np.exp(0.4 ** 2 / 2)), 1e-9)
                if abs(k - 1) < 0.03: break
        if (enable or {}).get("entry_own") and tgt_e is not None and np.isfinite(float(tgt_e)) and float(tgt_e) > 0:
            # experiment (LESSONS 205): entry probabilities scaled so the planned ENTERED grams/day match the donor's own
            # raw entered grams (paired, the sim entered 0.84× its donors'), measured on a dry-run copy of the plan, so
            # every random stream is unchanged; meal sizes and the count error (Brazeau) are left as drawn
            for _ in range(3):
                tmp = copy.deepcopy(self.beh); tmp.plan_all(days, gi)
                got = sum(x[1][1].entered or 0.0 for x in tmp.planned if x[1][0] == "enter_meal") / max(days + 1, 1)
                if got <= 0: break
                k = float(tgt_e) / got
                self.beh.t.p_entry_meal = float(min(1.0, self.beh.t.p_entry_meal * k))
                self.beh.t.p_entry_snack = float(min(1.0, self.beh.t.p_entry_snack * k))
                if abs(k - 1) < 0.03: break
        if self.beh.t.entry_b > 0:
            # entry_size_own (LESSONS 491): solve each window's normaliser on a dry run of the plan (a copy, so every random
            # stream of the real plan is unchanged)
            from .behavior import entry_norms
            tmp = copy.deepcopy(self.beh); tmp.pe_log = []; tmp.plan_all(max(days, 90), gi)
            self.beh.t.entry_norm = entry_norms(tmp.pe_log, self.beh.t.entry_b)
        self.beh.plan_all(days, gi)
        self._scenarios(enable or {})
        self.outages = plan_outages(person, days, np.random.default_rng(person.seed + 23), missed=bool((enable or {}).get("missed_own", True))) if (enable or {}).get("outages", True) is not False else []
        youth = 3.0 if person.age < 18 else 1.0          # Kanapka 2022: 5.8% of sets at 14–17 vs 1.9% in adults
        lh = bool(self.enable.get("lipohypertrophy", True)
                  and np.random.default_rng(person.seed + 31).random() < (0.42 if person.age < 18 else 0.26))
        site = SiteTraits(lh_person=lh, p_fail=SiteTraits.p_fail * youth if self.enable["site_failure"] else 0.0,
                          p_full=SiteTraits.p_full * youth, p_dislodge=SiteTraits.p_dislodge * youth,
                          planned_days=self.beh_traits.site_days)
        if enable and _num(enable.get("site_cv")):
            site.site_cv = float(enable["site_cv"])
        self.pump = Pump(site, r_pump, family=person.pump, faults=self.enable["pump_faults"],
                         flow_bank=bool((enable or {}).get("flow_bank", False)))   # NOT self.enable:
                         # that is a 9-key whitelist (world.py:255-257), so a new switch read from it
                         # is silently always False (L 791)
        self.sensor = Sensor(person.sensor, r_sen,
                             compression_rate=person.traits.get("compression_rate", float(r_misc.gamma(2.37, 1 / 75.7)))
                             if self.enable["compression"] else 0.0,
                             overrides={k: v for k, v in (enable or {}).items() if k.startswith("sensor_")},
                             gap_mult=_gap_mult(person) if (enable or {}).get("gap_own", True) else None)
        self.r_abs = r_abs
        # settings edits (LESSONS 41): dated, multiplicative changes to the basal / ISF / CR schedules at the donor's
        # measured rate per setting; size lnN(median 3.6%, σ 1.06 → p90 14%), sign random [J: donors' edits are only
        # weakly reactive, corr 0.16]. Applied by LoopEval through the exported therapy timeline, from day 2 on.
        r_edit = np.random.default_rng(np.random.SeedSequence(seed).spawn(7)[6])
        rates = person.traits.get("template_rates", {})
        cum = dict(basal=1.0, isf=1.0, cr=1.0); ev = []
        if not (enable and enable.get("edits") is False):
            for k in ("basal", "isf", "cr"):
                try: rate = float(rates.get(f"edit_{k}_day", 0.0) or 0.0)
                except (TypeError, ValueError): rate = 0.0
                if not np.isfinite(rate): rate = 0.0
                for _ in range(r_edit.poisson(rate * max(days - 2, 0))):
                    m = (2 + r_edit.uniform(0, days - 2)) * DAY
                    size = min(0.5, float(np.exp(r_edit.normal(math.log(0.036), 1.06))))
                    ev.append((m, k, size if r_edit.random() < 0.5 else -size))
        self.setting_eras = [(0.0, dict(cum))]
        for (m, k, d) in sorted(ev):
            cum[k] *= math.exp(d); self.setting_eras.append((m, dict(cum)))
        bp = person.body
        if enable and enable.get("risk") is False: bp = bp.scaled(risk_lambda=0.0)
        if enable and enable.get("counterreg") is False: bp = bp.scaled(cr_max=0.0)
        if enable and _num(enable.get("cr_mult")): bp = bp.scaled(cr_max=bp.cr_max * enable["cr_mult"])   # LESSONS 166
        if enable and _num(enable.get("ge_order")): bp = bp.scaled(ge_order=int(enable["ge_order"]))  # L 617
        if enable and _num(enable.get("sg_h_lo")): bp = bp.scaled(sg_h_lo=float(enable["sg_h_lo"]))  # A1b below basal (L 596)
        if enable and _num(enable.get("sg_kappa")): bp = bp.scaled(sg_kappa=float(enable["sg_kappa"]))  # insulin-independent uptake saturation (L 637)
        if enable and _num(enable.get("sg_km")): bp = bp.scaled(sg_km=float(enable["sg_km"]))            # smooth (MM) form of the same term (L 641)
        if enable and _num(enable.get("sg_g0")): bp = bp.scaled(sg_g0=float(enable["sg_g0"]))            # its full-strength threshold (L 641)
        if enable and _num(enable.get("sg_rate")): bp = bp.scaled(sg_rate=float(enable["sg_rate"]))      # A1e rate-keyed restoring force (L 642)
        if enable and _num(enable.get("sg_rate_tau")): bp = bp.scaled(sg_rate_tau=float(enable["sg_rate_tau"]))  # its averaging window (L 642)
        if enable and "sg_h_lo_ins" in enable: bp = bp.scaled(sg_h_lo_ins=bool(enable["sg_h_lo_ins"]))   # L 599
        if enable and _num(enable.get("cr_tau_off")): bp = bp.scaled(cr_tau_off=float(enable["cr_tau_off"]))  # L 601
        if enable and _num(enable.get("cr_g")): bp = bp.scaled(cr_g=float(enable["cr_g"]))   # A9 half-activation glucose (L 559)
        if enable and _num(enable.get("cr_tau")): bp = bp.scaled(cr_tau=enable["cr_tau"])   # experiment, LESSONS 274
        # X12 thyrotoxicosis (scenario, off): plasma insulin clearance × thyro_clear — 1.41 measured (1144 vs 812 ml/min,
        # 7 thyrotoxic patients vs controls, sensitivity unchanged; Horm Metab Res 1985 / PubMed 3887944); insulin-treated
        # people need 25–100% more insulin while hyperthyroid (mean 50%, 11 of 48; Arch Intern Med 1980). The settings stay
        # the person's euthyroid ones (LESSONS 336)
        if enable and _num(enable.get("thyro_clear")): bp = bp.scaled(ke=bp.ke * enable["thyro_clear"])
        self.body = Body(bp, person.formulation)
        br = self.body.basal_rate_u_per_h()
        self.body.prime(br)
        # the body starts at its true basal; the pump will deliver what is commanded from minute 0
        self.minute = 0.0
        self.readings: dict[int, Optional[float]] = {}     # minute -> reading (None = withheld)
        self.truth = []                                    # per minute: (m, bg, ra, egp, si, delivered, absorbed_mu)
        self.entries = []                                  # carb entries made (minute, grams, absorption_s)
        self.bolus_requests = []                           # (minute, ratio)
        self.loop_state = dict(iob=0.0, rec_bolus=0.0, cob=0.0, bg=np.nan)
        # internal controller state
        self.int_doses: list = []                          # exported history: (type, start_m, end_m, units, automatic)
        self.ex_log: list = []
        self.received: list = []                           # every dose LoopEval sent, as received: (type, start, end, U)
        self.fat_events: list = []                         # (minute, fat g) — transient fat-induced insulin resistance
        self.fat_log: list = []                            # every fat event, kept for the truth file (LESSONS 288)
        self.ppr_events: list = []                         # main-meal times for the post-meal insulin-action window (LESSONS 321)
        self.ppr_a = float(enable["ppr_a"]) if enable and _num(enable.get("ppr_a")) else 0.6   # Pete 2026-10-20: meal shape over lows (LESSONS 408); 0.4 relative since 2026-10-20 (LESSONS 436);
        # 0.6 since 2026-11-01 (LESSONS 558): A12b on its OWN target, meal_d3_p50 ratio 0.58 -> 0.97. Costs TIR on both draws
        self.ppr_shift = float(enable["ppr_shift"]) if enable and _num(enable.get("ppr_shift")) else 0.0
        self.ppr_periph = bool((enable or {}).get("ppr_periph", False))   # experiment (LESSONS 410)
        self.fat_periph = bool((enable or {}).get("fat_periph", False))   # experiment (LESSONS 481): fat resistance on disposal only
        self.ppr_end = float(enable["ppr_end"]) if enable and _num(enable.get("ppr_end")) else 240.0   # window out by (min; LESSONS 423)
        self.ppr_w = tuple(float(enable[k]) if enable and _num(enable.get(k)) else 1.0 for k in ("ppr_b", "ppr_l", "ppr_d"))   # per-slot window weights (LESSONS 429)
        # si_norm: the ISF yardstick measures the donor's average sensitivity across their real life (stress, sleep loss,
        # illness, cycle, glucose-induced resistance included), so the life-factor modulators should average 1 around it;
        # c446_npu's twins average 0.919 (LESSONS 468). Cohort-level test of the size; the per-person form is the next step
        self.si_norm = float(enable["si_norm"]) if enable and _num(enable.get("si_norm")) else 1.0
        self.night_si = float(enable["night_si"]) if enable and _num(enable.get("night_si")) else 1.0
        self.dawn_si = float(enable["dawn_si"]) if enable and _num(enable.get("dawn_si")) else 0.0
        _bpf = person.truth.get("basal_profile")
        self._bp_night = float(np.mean(_bpf[0:3])) if _bpf else 1.0
        self.flow_sd = float(enable["flow_sd"]) if enable and _num(enable.get("flow_sd")) else 0.5   # A4c, default since 2026-10-20 (Heinemann 2002; LESSONS 419)
        self.flow_tau = float(enable["flow_tau"]) if enable and _num(enable.get("flow_tau")) else 60.0
        self._flow_rng = np.random.default_rng(int(person.seed) + 4421); self._flow_z = 0.0; self._flow_last = None
        # data-driven residual (experiment, off; Pete 2026-10-27, LESSONS 514): the variability the named core does not carry,
        # as an exogenous glucose rate with no causal source, sized per person on the donor's own unexplained drive (ICE by
        # time scale). Fast and block parts are OU processes, the day part one level per local day (04:00), ramped in over 2 h.
        # Amplitudes (mg/dL/h SD) from the template (resid_f / resid_b / resid_d) or cohort-wide floats, × resid_mult
        rz = person.traits.get("resid") or {}
        en_ = enable or {}
        self.resid_on = bool(en_.get("resid"))
        mult_ = float(en_["resid_mult"]) if _num(en_.get("resid_mult")) else 1.0
        # PER-TIMESCALE multipliers (experiment, off): `resid_mult` scales the fast, block and day parts
        # TOGETHER, which is what L 592 rejected as a bundle at 0.6 - and the three have opposite costs. The
        # FAST part (tau 20 min, already L 650's measured 15-20 min band) is the only one that can supply
        # L 648's missing 4.31 mg/dL of 5-min increment rms, and by the OU identity a short correlation time
        # contributes little STATIONARY variance, so it is cheap on `bg_cv` - the row with no headroom
        # (L 697). The BLOCK part (tau 180 min) is the reverse: it buys stationary spread, which raises the
        # damping through L 678's identity. So the bundle confounds the benefit with the cost, and these
        # separate them. 1.0 each leaves `resid_mult` exactly as it was.
        mf_ = float(en_["resid_mult_f"]) if _num(en_.get("resid_mult_f")) else 1.0
        mb_ = float(en_["resid_mult_b"]) if _num(en_.get("resid_mult_b")) else 1.0
        md_ = float(en_["resid_mult_d"]) if _num(en_.get("resid_mult_d")) else 1.0
        self.resid_a = tuple(mult_ * mm_ * float(rz.get(k, en_.get(k, 0.0)) if _num(rz.get(k, en_.get(k, 0.0))) else 0.0)
                             for k, mm_ in (("resid_f", mf_), ("resid_b", mb_), ("resid_d", md_)))
        self.resid_tau = (float(en_["resid_tf"]) if _num(en_.get("resid_tf")) else 20.0,
                          float(en_["resid_tb"]) if _num(en_.get("resid_tb")) else 180.0)
        # a constant per-person drive (mg/dL/h) fitted to the donor's own glucose level (LESSONS 515): the unlogged load far
        # from meals that separates a tight donor from a loose one at the same settings (LESSONS 448), source unnamed
        self.resid_m = float(rz["resid_m"]) if "resid_m" in rz else (float(en_["resid_m"]) if _num(en_.get("resid_m")) else 0.0)
        # the residual's down side (experiment; LESSONS 521): after a carb entry (>= 5 g), with probability resid_drop_p, a
        # sharp negative drive from 40-90 min after it (the donors' fast falls come a median 61 min after an entry, at the
        # end of the rise; LESSONS 509-511), amplitude resid_drop_a x lnN(0, 0.3) mg/dL/h decaying with tau resid_drop_tau
        f_ = lambda k, d: float(en_[k]) if _num(en_.get(k)) else d
        # resid_m's SHAPE over the day (experiment, off; LESSONS 684-685). The level above is constant over 24 h, and for
        # the 310 of 408 e-pool people whose fit is NEGATIVE that is a glucose sink Loop can only oppose by withholding
        # insulin - which saturates at zero. Measured: the night zero-delivery share runs 23.9 -> 42.8% across |resid_m|
        # quartiles, the twin's night 2-h structure function tracks |resid_m| at rho +0.313 (DAY flat at -0.016) and night
        # t70 is graded 14-22x. Weight it by the same cosine peaking at 15:00 that resid_diurnal (LESSONS 568) already
        # applies to the residual's fast and block parts, but MEAN-preserving rather than variance-preserving, since this
        # is a drift and not an amplitude: cos has zero mean over the day, so (1 + k*cos) has a daily mean of EXACTLY 1
        # and the per-person level fit still holds by construction - which is what should stop the resid_m refit handing
        # the gain back as it did to five level-mediated candidates (LESSONS 604, 629). It adds no glucose dependence, so
        # `lam` is unchanged and the change response should be unmoved - the escape from LESSONS 684's tension, where a
        # glucose-KEYED level-holder would raise lam and damp the response further.
        self.resid_m_diurnal = f_("resid_m_diurnal", 0.0)
        self.drop_p, self.drop_a, self.drop_tau = f_("resid_drop_p", 0.0), f_("resid_drop_a", 100.0), f_("resid_drop_tau", 25.0)
        self._drop_rng = np.random.default_rng(int(person.seed) + 5141); self._drop_seen = 0; self._drops: list = []
        self.resid_skew = float(en_["resid_skew"]) if _num(en_.get("resid_skew")) else 0.0
        self.resid_diurnal = float(en_["resid_diurnal"]) if _num(en_.get("resid_diurnal")) else 0.9   # default since 2026-11-01 (L 568)
        self.resid_meal = float(en_["resid_meal"]) if _num(en_.get("resid_meal")) else 0.0   # L 569
        self.resid_day_ar = float(en_["resid_day_ar"]) if _num(en_.get("resid_day_ar")) else 0.0   # L 581
        self._resid_rng = np.random.default_rng(int(person.seed) + 5137)
        self._resid_x = [0.0, 0.0]; self._resid_last = None; self._resid_day = {}
        self.sent_overrides: list = []                     # reactive Temporary Overrides sent to LoopEval (plant-sent)
        # per person: Wolpert 2013 measured +42% insulin (mean) after a 60 g-fat dinner; 1 − ρ·60/50 at mean ρ 0.35 gives that,
        # with a wide individual spread (evidence/01 §6.3). U(0, 0.35) gave the median person half of it (LESSONS 46)
        self.fat_rho = float(r_misc.uniform(0.1, 0.6))
        if enable and _num(enable.get("fat_rho_mult")): self.fat_rho *= enable["fat_rho_mult"]   # experiment (LESSONS 508)
        # onset of the fat resistance, hours after the meal (default 2, ramp to full over 1 h): Laxminarayan 2015 (DTT,
        # doi:10.1089/dia.2015.0118) found SI 17% lower already in the high-fat DINNER window (LESSONS 352)
        self.fat_on = float(enable["fat_on"]) if enable and _num(enable.get("fat_on")) else 0.5   # default since 2026-10-19 (was 2)
        # fat_rel (default 2026-10-18 to 2026-10-19, Pete; LESSONS 151, 370; --enable fat_rel): the fat resistance relative to the person's own usual diet. Their ISF, CR and
        # TDD were tuned on their ordinary meals, average fat included, so the term is normalised to a mean of 1 over the
        # planned days (as caffeine is, relative to the person's habitual intake); fattier than usual still dips SI
        self.fat_norm = 1.0
        if (enable or {}).get("fat_rel", True) and self.enable.get("fat", True):   # on again since 2026-10-20 with macro_own (LESSONS 432; --disable fat_rel)
            ev = sorted((tm, a[1].fat) for (tm, a) in self.beh.planned if a[0] == "eat_meal" and getattr(a[1], "fat", 0) > 0)
            if ev:
                grid = np.arange(DAY, days * DAY, 5.0); mult = np.ones_like(grid)
                for (t0, fat) in ev:
                    x = (grid - t0) / 60.0
                    a_ = self.fat_on
                    w = np.where(x < a_, 0.0, np.where(x < a_ + 1, x - a_, np.where(x < 6, 1.0, np.where(x < 10, (10 - x) / 4, 0.0))))
                    mult *= 1.0 - self.fat_rho * min(fat, 80.0) / 50.0 * w
                self.fat_norm = float(np.maximum(mult, 0.4).mean())
        # ppr_rel (default since 2026-10-20, LESSONS 435–436; --disable ppr_rel): the post-meal insulin-action window relative to the person's
        # own meals, as fat_rel is — the donor's TDD already covered their post-meal need, so the window moves need into the
        # hours after meals instead of adding to it (mean 1 over the planned days)
        self.ppr_norm = 1.0
        if (enable or {}).get("ppr_rel", True) and self.ppr_a > 0:
            ev = sorted(tm for (tm, a) in self.beh.planned if a[0] == "eat_meal" and getattr(a[1], "kind", "") == "meal")
            if ev:
                grid = np.arange(DAY, days * DAY, 5.0); w = np.zeros_like(grid); end = self.ppr_end
                for t0 in ev:
                    x = grid - t0 - self.ppr_shift; hh = (t0 % 1440) / 60.0
                    sw = self.ppr_w[0] if hh < 10.5 else self.ppr_w[1] if hh < 16.0 else self.ppr_w[2]
                    wi = sw * np.where(x < 30, 0.0, np.where(x < 60, (x - 30) / 30, np.where(x < 180, 1.0, np.where(x < end, (end - x) / (end - 180), 0.0))))
                    w = np.maximum(w, wi)
                self.ppr_norm = float((1.0 - self.ppr_a * w).mean())
        # hyperglycaemia-induced insulin resistance (B11): 24 h at ~360 mg/dL lowers insulin-stimulated glucose uptake by
        # 26% in T1D (Vuorinen-Markkola 1992; Yki-Järvinen 1987). State H relaxes toward 0.26·clip((G − 140)/220, 0, 1)
        # building with τ 6 h, fading with τ 24 h (below); insulin sensitivity × (1 − H) (LESSONS 43, 80)
        self.hyper_res = 0.0
        self.hyper_on = not (enable and enable.get("glucotox") is False)
        # size at 360 mg/dL: 0.26 fits the T1D clamps (Vuorinen-Markkola 1992, Yki-Järvinen 1987); Boden 1996 measured −55%
        # after 68 h at 227 mg/dL in healthy people (evidence/15)
        self.hyper_max = enable.get("glucotox_max") if enable and _num(enable.get("glucotox_max")) else 0.26

    # ------------------------------------------------------------------ one minute
    # ------------------------------------------------------------------ stress scenarios (candidates.py; LESSONS 85)
    SCENARIO_DAY = 4

    def _scenarios(self, enable: dict):
        """Ground-truth events on day SCENARIO_DAY, switched on with --enable scenario_<name>; identical across arms."""
        d0 = self.SCENARIO_DAY * DAY
        self.scenario_at = {}
        L = float(enable.get("scenario_level", 1.0)) if _num(enable.get("scenario_level")) else 1.0
        self.scenario_level = L
        if enable.get("scenario_illness"):
            # non-gastrointestinal illness: SI −30%, EGP +10% (inside the B6 ranges), 3 days with ramps
            self.mods.ill.append(dict(start=d0, dur=3 * DAY, gi=False, si_drop=0.30 * L, egp=0.10 * L))
        if enable.get("scenario_exercise"):
            st = d0 + 17 * 60          # 60 min moderate (intensity 0.6) late-afternoon session: McMahon 2007's design
            self.beh.planned.append((st, ("exercise", st, 60.0 * L, 0.6, 0.1))); self.beh.planned.sort(key=lambda x: x[0])
        if enable.get("scenario_missed_bolus"):
            # dinner eaten with no carb entry and no bolus
            for i, (t, act) in enumerate(self.beh.planned):
                if act[0] == "eat_meal" and act[1].kind == "meal" and d0 + 16 * 60 <= t <= d0 + 22 * 60:
                    meal = act[1]
                    self.beh.planned = [(tt, a) for (tt, a) in self.beh.planned if not (a[0] == "enter_meal" and a[1] is meal)]
                    meal.entered, meal.bolus = None, None
                    meal.grams *= L; meal.fat *= L; meal.protein *= L      # level scales the unbolused meal
                    break
        if enable.get("scenario_site_failure"):
            self.scenario_at[d0 + 14 * 60] = "dislodge"      # no insulin reaches the tissue until the person changes the site
        if enable.get("scenario_sensor_fault"):
            self.scenario_at[d0 + 2 * 60] = "false_low"      # 45-min false low of 40 mg/dL at 02:00 (a compression-type dip)

    def _minute(self, pending_actions: list):
        m = self.minute
        ev = self.scenario_at.get(m) if getattr(self, "scenario_at", None) else None
        if ev == "dislodge":
            self.pump.dislodge_at = m
        elif ev == "false_low":
            self.sensor.comp = dict(start=m, dur=45.0, depth=40.0 * self.scenario_level, kind="dip", tau=8.0)
        si, egp, absm_env = self.mods.at(m)
        bprof = self.person.truth.get("basal_profile")
        if bprof:                                   # basal need by local hour (EGP at basal insulin), LESSONS 48
            hh = (m % DAY) / 60.0; k = int(hh) % 24; f = hh - int(hh)
            bp_ = bprof[k] * (1 - f) + bprof[(k + 1) % 24] * f
            egp *= bp_
            if self.night_si != 1.0:
                # night_si (experiment, LESSONS 440): the donors' quiet-hour insulin gain at night is 0.71 of the day's,
                # the twins' 0.83 (night_gain.py). SI and EGP × k over 00–06 h with 1-h ramps (need unchanged, gain × k)
                r_ = 1.0 if 0 <= hh < 6 else (hh - 23) if hh >= 23 else (7 - hh) if 6 <= hh < 7 else 0.0
                k_ = 1.0 + (self.night_si - 1.0) * r_
                si *= k_; egp *= k_
            if self.dawn_si > 0 and 3 <= hh < 11:
                # dawn_si (experiment, LESSONS 438): Perriello 1988 measured the GH-driven dawn as ~30% more hepatic output AND
                # ~25% less peripheral uptake; the basal profile carries all of it as EGP. Share s of the profile's rise over
                # its 00–03 h level moves into SI, EGP divided by the same factor, so the need at each hour is unchanged
                e_ = max(0.0, bp_ / self._bp_night - 1.0) * self.dawn_si
                si /= 1.0 + e_; egp /= 1.0 + e_
        fat_m = self._fat_si(m)
        if not self.fat_periph: si *= fat_m
        si *= self.si_norm   # si_norm (experiment, LESSONS 468): life-factor SI relative to the yardstick's own average
        if self.niacin_si != 1.0:
            # D14 niacin (scenario, off): 2 g/day nicotinic acid for 2 weeks cut minimal-model SI 6.72 → 2.47 (×0.37) in 11
            # normal men, fasting insulin doubled (Kahn 1989, Diabetes 38:562); hepatic insulin sensitivity −33% on 2 g/day
            # Niaspan (Blond 2014, Horm Metab Res 46:390). The settings stay the person's pre-niacin ones (LESSONS 354)
            si *= self.niacin_si
        si_d_only = fat_m if self.fat_periph else 1.0   # fat_periph (experiment, LESSONS 481): lipid resistance on disposal only
        if self.ppr_a > 0:
            if self.ppr_periph: si_d_only *= self._ppr_si(m)      # disposal only: the liver stays suppressed (Romeres 2025; LESSONS 410)
            else: si *= self._ppr_si(m)
        if self.glp1 is not None: si *= self.glp1.si_mult(m)
        if self.hyper_on:
            target = self.hyper_max * min(1.0, max(0.0, (self.body.g - 140.0) / 220.0))
            # asymmetric: builds over ~6 h (Fanelli 1995: −15% after 6 h at 243 mg/dL; −22% after 15 h at 306), fades over
            # ~24 h (resistance persisted 1.5–10 h after normoglycaemia; Vuorinen-Markkola 1992, Fanelli 1995) [J within the
            # studies' bounds; was 12 h both ways] (LESSONS 80)
            self.hyper_res += (target - self.hyper_res) / (360.0 if target > self.hyper_res else 1440.0)
            si *= 1.0 - self.hyper_res
        gi_ill = self.mods.illness(m)[2] if self.mod_traits.enabled.get("illness") else False
        ex = self.ex.at(m, awake=not self.beh.asleep(m)) if self.enable["exercise"] else dict(ex_intensity=0, ex_anaerobic=0, ex_si_boost=0, abs_mult=1)
        absm_site, bio = self.pump.site_state(m)
        if self.potency != 1.0:
            # D34 damaged insulin (scenario, off): bioactivity of every delivered unit × insulin_potency — human insulin
            # lost 14–18% after 28 days at 32–37 °C (BMJ Open Diabetes Res Care 2022, 10:e003105); analogues in a pump are
            # stable 6 days at 37 °C (PMC2825630), so this is heat-ruined stock, not pod wear (LESSONS 354)
            bio *= self.potency
        u_basal, u_bolus = self.pump.deliver(m)
        if u_basal > 0:
            self.body.infuse(u_basal, m)
        if u_bolus > 0:   # per-dose absorption jitter, CV 15% (Heise 2017 repeat clamps; evidence/07)
            cv = self.pump.t.lh_dose_cv if self.pump.site_lh else self.dose_cv
            self.body.infuse(u_bolus, m, omega=float(np.exp(self.r_abs.normal(0, cv) - cv ** 2 / 2)),
                             dose=getattr(self.pump, "bolus_size", 0.0) or u_bolus)
        u = u_basal + u_bolus
        ud = 0.0
        if self.sleep_util:
            if self.beh.asleep(m):
                if self._sleep_since is None: self._sleep_since = m
                ud = self.sleep_util * 1.0 * min(1.0, (m - self._sleep_since) / 30.0)
            else:
                self._sleep_since = None
        if self.resid_on: ud += self._resid(m) * self.body.p.vg        # mg/dL/min → mg/kg/min, as util_drop enters
        gm = 1.0
        if self.ge_circ:
            # circadian gastric emptying (Goo 1987: evening half-time ~54% longer than morning for the same solid meal):
            # x1.25 06-11 h, x0.8 17-23 h, x1.0 otherwise, ramped over an hour at each boundary [J shape] (LESSONS 180)
            hh = (m % DAY) / 60.0
            # Goo measured the evening / morning half-time RATIO (~1.54); how it splits around the day's baseline is [J]:
            # ge_am / ge_pm set the morning and evening factors (default 1.25 / 0.8; LESSONS 351)
            am, pm = self.ge_am, self.ge_pm
            def _seg(h):
                return am if 6 <= h < 11 else pm if 17 <= h < 23 else 1.0
            gm = 0.5 * (_seg(hh) + _seg((hh - 1.0) % 24))
        if self.ex_gut:
            # C8 activity and the gut (experiment, off; LESSONS 344): slow walking after a 576-kcal meal shortened
            # half-emptying 123 → 107 min (×1.15; Franke 2008, J Gastrointestin Liver Dis 17:27); emptying of liquids is
            # reduced above ~70% VO2max (≈ 0.65 of VO2-reserve) and splanchnic flow can fall ≥ 80% in hard or long
            # exercise (PubMed 22517770). Speed-up ramps in to 0.3 intensity, holds to 0.6, then falls to ×0.5 at 0.8 [J depth];
            # it follows the filtered intensity, so emptying resumes as a session ends
            I_ = float(ex["ex_intensity"])
            gm *= (1.0 + 0.15 * min(I_ / 0.3, 1.0)) if I_ <= 0.6 else float(np.interp(I_, [0.6, 0.8], [1.15, 0.5]))
        crm = 1.0
        if self.cr_sleep > 0 and self.beh.asleep(m):
            # A9 × sleep (experiment, off; LESSONS 550): asleep, the counter-regulatory answer to a low is roughly
            # halved — epinephrine responses are markedly reduced and people are much less likely to wake (Banarer &
            # Cryer 2003, Diabetes 52:1195, sleep-related HAAF in T1D). The only driver on A9 besides its own history.
            crm = 1.0 - self.cr_sleep
        self.body.step(1.0, si_mult=si, si_d_mult=si_d_only, egp_mult=egp, util_drop=ud, ge_mult=gm, ex_intensity=ex["ex_intensity"],
                       ex_anaerobic=ex["ex_anaerobic"], ex_si_boost=ex["ex_si_boost"], cr_mult=crm, ex_work=ex.get("ex_work", 0.0),
                       abs_mult=absm_env * absm_site * ex["abs_mult"] * self._posture_mult(m) * self._flow_mult(m), bio=bio)
        if int(m) % 5 == 0: self.ex_log.append((m, ex["ex_si_boost"]))     # exercise sensitivity, saved as truth ex_boost
        asleep = self.beh.asleep(m)
        reading = self.sensor.step(m, self.body.g, asleep=asleep, activity=float(ex["ex_intensity"]))
        if reading is not False:
            self.readings[int(round(m))] = reading
        acts = self.beh.minute(m, reading, self.loop_state, carb_scale=0.7 if gi_ill else 1.0)
        for a in acts:
            kind = a[0]
            if kind == "eat":
                if self.glp1 is not None and a[1].label not in ("protein",):
                    a[1].kempt /= self.glp1.ge_stretch(self.minute)     # slowed gastric emptying of oral carbohydrate
                self.body.eat(a[1])
            elif kind == "exercise": self.ex.add(*a[1:])
            elif kind == "site_change": self.pump.change_site(m)
            elif kind == "pump_off":
                # B16 (L 700): the person stops the pump. The existing gap mechanism IS a suspend - no
                # delivery, and queued doses are DROPPED rather than caught up, which is what a real pump
                # does. Extend the window rather than replacing it, so overlapping episodes do not shorten
                # one another. LIMIT: deployed Loop stops auto-dosing while suspended, whereas our Loop keeps
                # commanding into a pump that delivers nothing - the insulin delivered is the same (zero),
                # the recorded recommendations are not.
                self.pump.gap_until = max(self.pump.gap_until, m + float(a[2]))
            elif kind == "fat": self.fat_events.append((a[1], a[2])); self.fat_log.append((a[1], a[2]))
            elif kind == "ppr": self.ppr_events.append(a[1])
            else: pending_actions.append(a)
        # a failing site the person notices: a long high that corrections did not move (eda L52) [J: ~3 h]
        # (checked every minute on the latest reading the person can see: gated on report minutes only, the
        # hazard ran at 1/900 per minute and a dislodged site went unnoticed for ~15 waking hours; LESSONS 30)
        seen = self.beh.readings[-1][1] if self.beh.readings and m - self.beh.readings[-1][0] <= 15 else None
        if self.pump.failing(m) and seen and seen > 250 and not asleep \
                and self.beh.rng.random() < 1.0 / 180:
            self.pump.change_site(m); self.beh.log.append((m, "site_change_early", 0, reading))
        # an occlusion alarm: changed promptly if awake, or if the alarm wakes them (alarms repeat ~15 min)
        if self.pump.alarm and int(m) % 15 == 0:
            p = 0.5 if not asleep else self.beh_traits.p_wake_alarm
            if self.beh.rng.random() < p:
                self.pump.change_site(m); self.beh.log.append((m, "site_change_alarm", 0, reading))
        self.truth.append((m, self.body.g, self.body.ra, self.body.egp, si, u, self.body.insulin_absorbed * self.person.bw / 1000.0))
        self.minute = m + 1.0

    def _posture_mult(self, m: float) -> float:
        """Upright absorption × (1 − p) while awake, supine asleep (A4b). With posture_ramp the reduction fades linearly
        over the last 3 h before bedtime (evenings reclining before sleep) [J shape] (LESSONS 172)."""
        if not self.posture_p or self.beh.asleep(m): return 1.0
        if self.posture_ramp:
            tb = self.beh.minutes_to_bed(m)
            if tb < 180.0: return 1.0 - self.posture_p * tb / 180.0
        return 1.0 - self.posture_p

    def _resid(self, m: float) -> float:
        """The data-driven residual's glucose rate at minute m, mg/dL/min (0 when off)."""
        if not self.resid_on or not (any(self.resid_a) or self.resid_m or self.drop_p): return 0.0
        drop = 0.0
        if self.drop_p > 0:
            while self._drop_seen < len(self.entries):
                e = self.entries[self._drop_seen]; self._drop_seen += 1
                if e[1] >= 5 and self._drop_rng.random() < self.drop_p:
                    self._drops.append((e[0] + float(self._drop_rng.uniform(40, 90)),
                                        self.drop_a * float(np.exp(self._drop_rng.normal(0, 0.3)))))
            self._drops = [d for d in self._drops if m - d[0] < 8 * self.drop_tau]
            drop = sum(a * math.exp(-(m - t0) / self.drop_tau) for t0, a in self._drops if m >= t0)
        if self._resid_last is None or m > self._resid_last:
            dt = 1.0 if self._resid_last is None else m - self._resid_last
            for i, tau in enumerate(self.resid_tau):
                a = math.exp(-dt / tau)
                self._resid_x[i] = a * self._resid_x[i] + math.sqrt(1 - a * a) * float(self._resid_rng.normal())
            self._resid_last = m
        def lvl(d):
            # The day part was drawn INDEPENDENTLY per day, so nothing in the twin's unexplained drive carries from one
            # day to the next and TDD has no day-to-day persistence (ac1 ~0 against the donors' 0.09, a row failing on
            # both draws). resid_day_ar makes it AR(1): x_d = rho*x_{d-1} + sqrt(1-rho^2)*eps, which is exactly
            # variance-preserving, so the per-person amplitudes fitted on whole-record SD still hold and only the
            # day-to-day DEPENDENCE changes — the class of fix that worked for the diurnal shape (L 568, 581)
            if d not in self._resid_day:
                r_ = self.resid_day_ar
                prev = self._resid_day.get(d - 1)
                e_ = float(self._resid_rng.normal())
                self._resid_day[d] = e_ if (r_ <= 0 or prev is None) else r_ * prev + math.sqrt(1 - r_ * r_) * e_
            return self._resid_day[d]
        x = (m - 240.0) / DAY; d = int(math.floor(x)); w = min(1.0, (x - d) * DAY / 120.0)
        day = w * lvl(d) + (1 - w) * lvl(d - 1)
        af, ab, ad = self.resid_a
        if self.resid_diurnal > 0.0:
            # The residual's fast and block parts ran flat over 24 h, but the donors' unexplained drive lives in waking
            # hours — eating and movement are most of it. Flat, the twins get night dips the donors do not have:
            # ice_dip_day 1.42 / 1.67 against 0.692, with only 44.9% of them by day against the donors' 66%
            # (LESSONS 494, 568). Weight by a cosine peaking at 15:00, variance-preserving over the day (the mean of
            # w^2 is 1), so the per-person amplitudes fitted on whole-record SD still hold.
            # cos has zero mean over the day, so mean(w^2) = 1 exactly and no renormalisation is needed
            w = math.sqrt(max(0.0, 1.0 + self.resid_diurnal * math.cos(2 * math.pi * ((m % DAY) / DAY - 15.0 / 24.0))))
            af, ab = af * w, ab * w
        if self.resid_meal > 0.0:
            # The same distributional argument as resid_diurnal (L 568), now across the MEAL cycle: much of a donor's
            # unexplained drive is the food they did not log, so the fast part belongs in the hours after an entry.
            # Flat, the twins' entries end in a fast fall a third as often as the donors' (entry_fast_fall 5.3 against
            # 14.3). Variance-preserving: dividing by (1 + k·p), with p the long-run share of time in-window, keeps
            # mean(w^2) = 1, so the per-person amplitudes fitted on whole-record SD still hold (L 569)
            k = self.resid_meal
            ent = [e[0] for e in self.entries if e[1] >= 5]
            inw = any(0.0 <= m - t0 <= 180.0 for t0 in ent)
            # p, the share of time within 3 h of an entry, estimated from THIS person's own entries so far (they
            # accumulate as the run proceeds); the 0.375 prior only applies before the first few
            p_ = min(0.9, len(ent) * 180.0 / max(m - 2880.0, 1440.0)) if len(ent) >= 3 else 0.375
            af *= math.sqrt((1.0 + k * (1.0 if inw else 0.0)) / (1.0 + k * p_))
        z = self._resid_x[0]
        s = self.resid_skew
        if s > 0:    # standardised lognormal of the OU state: mean 0, SD 1, skewed toward rises as the donors' drive is
            z = (math.exp(s * z) - math.exp(s * s / 2)) / math.sqrt((math.exp(s * s) - 1) * math.exp(s * s))
        rm = self.resid_m
        if self.resid_m_diurnal > 0.0:
            # mean-preserving over the day: mean(1 + k*cos) = 1 exactly, so the fitted daily-mean drift is untouched
            rm *= 1.0 + self.resid_m_diurnal * math.cos(2 * math.pi * ((m % DAY) / DAY - 15.0 / 24.0))
        return (rm + af * z + ab * self._resid_x[1] + ad * day - drop) / 60.0

    def _flow_mult(self, m: float) -> float:
        """A4c subcutaneous blood-flow fluctuation (experiment, off): absorption rate × exp(z − sd²/2), z a log-OU (sd, τ)
        on its own stream. Heinemann 2002: under clamps the glucose infusion rate at each time 60–360 min after a dose
        varies 25–30% across occasions against 10–20% for the dose's summary measures, i.e. insulin action fluctuates
        along the curve, not only per dose (local blood flow: temperature, activity, massage; Table 1). sd and τ [J]
        (LESSONS 417)."""
        if self.flow_sd <= 0: return 1.0
        if self._flow_last is None or m > self._flow_last:
            dt = 1.0 if self._flow_last is None else m - self._flow_last
            a = math.exp(-dt / self.flow_tau)
            self._flow_z = a * self._flow_z + math.sqrt(1 - a * a) * float(self._flow_rng.normal(0.0, self.flow_sd))
            self._flow_last = m
        return math.exp(self._flow_z - self.flow_sd ** 2 / 2)

    def _ppr_si(self, m: float) -> float:
        """Post-meal insulin action window (experiment, LESSONS 321): after each eaten main meal, SI × (1 − a·w), w ramping
        in 30–60 min, full 60–180, out by 240 — sized from the donors' Loop-measured counteraction at 1–3 h (BDDP, LESSONS
        313–320), no tracer study sizes it."""
        keep, w = [], 0.0
        for t in self.ppr_events:
            x = m - t - self.ppr_shift
            end = self.ppr_end
            if x > end: continue
            keep.append(t)
            hh = (t % 1440) / 60.0                                   # the meal's local hour → slot weight (LESSONS 429)
            sw = self.ppr_w[0] if hh < 10.5 else self.ppr_w[1] if hh < 16.0 else self.ppr_w[2]
            w = max(w, sw * (0.0 if x < 30 else (x - 30) / 30 if x < 60 else 1.0 if x < 180 else (end - x) / (end - 180)))
        self.ppr_events = keep
        return (1.0 - self.ppr_a * w) / self.ppr_norm

    def _fat_si(self, m: float) -> float:
        """Fat-induced insulin resistance: 1 − ρ·fat/50 at full effect, ramping in from 2 h, full 3–6 h,
        gone by 10 h after the meal (evidence/01 §6.3)."""
        if not self.enable.get("fat", True): return 1.0
        if not self.fat_events: return 1.0 / self.fat_norm
        mult = 1.0
        keep = []
        for (t, fat) in self.fat_events:
            x = (m - t) / 60.0
            if x > 10: continue
            keep.append((t, fat))
            a_ = self.fat_on
            w = 0.0 if x < a_ else (x - a_) if x < a_ + 1 else 1.0 if x < 6 else (10 - x) / 4
            mult *= 1.0 - self.fat_rho * min(fat, 80.0) / 50.0 * w
        self.fat_events = keep
        return max(mult, 0.4) / self.fat_norm

    # ------------------------------------------------------------------ internal drive (burn-in)
    def _calc_iob(self, m: float) -> float:
        """Loop-style IOB of the internal history (exponential curve, net of scheduled basal) — what
        the person's app would show; the internal drive's stand-in for Loop's IOB."""
        peak, dia = (55.0, 360.0) if self.person.formulation in ("fiasp", "lyumjev") else (75.0, 360.0)
        tau = peak * (1 - peak / dia) / (1 - 2 * peak / dia)
        a = 2 * tau / dia; S = 1 / (1 - a + (1 + a) * math.exp(-dia / tau))
        def remain(t):
            if t <= 0: return 1.0
            if t >= dia: return 0.0
            return 1 - S * (1 - a) * ((t ** 2 / (tau * dia * (1 - a)) - t / tau - 1) * math.exp(-t / tau) + 1)
        sched = self.person.settings["basal_uh"] / 60.0
        iob = 0.0
        for (typ, s, e, units, auto) in self.int_doses[-200:]:
            if m - s > dia: continue
            net = units - (sched * (e - s) if typ == "basal" else 0.0)
            iob += net * remain(m - (s + e) / 2)
        return iob

    def run_internal(self, until: float):
        st = self.person.settings
        while self.minute < until:
            m = self.minute
            if int(m) % 5 == 0:
                prof = st.get("basal_profile") or [1.0] * 24
                rate = st["basal_uh"] * prof[int((m % DAY) // 60) % 24]
                self.pump.command(m, m + 5, rate / 12.0)
                self.int_doses.append(("basal", m, m + 5, rate / 12.0, True))
                self.loop_state["iob"] = self._calc_iob(m)
            acts: list = []
            self._minute(acts)
            for a in acts:
                if a[0] == "carb":
                    self.entries.append((a[1], a[2], a[3]))
                elif a[0] == "split_units":
                    first = sum(d[3] for d in self.int_doses if d[0] == "bolus" and a[2] <= d[1] <= a[2] + 2)
                    units = round(first * a[3] / 0.05) * 0.05
                    if units > 0:
                        self.pump.command(m + 1, m + 1, units, bolus=True)
                        self.int_doses.append(("bolus", m + 1, m + 1, units, False))
                    self.bolus_requests.append((a[1], -units))
                elif a[0] in ("bolus", "bolus_units", "bolus_min"):
                    if a[0] == "bolus_min":     # the larger of the person's own dialled size and the recommendation (LESSONS 224)
                        units = round(max(float(a[2]), self._internal_rec(a[1])) / 0.05) * 0.05
                    else:
                        units = float(a[2]) if a[0] == "bolus_units" else round(max(0.0, a[2] * self._internal_rec(a[1])) / 0.05) * 0.05
                    if units > 0:
                        self.pump.command(m + 1, m + 1, units, bolus=True)
                        self.int_doses.append(("bolus", m + 1, m + 1, units, False))
                    self.bolus_requests.append((a[1], a[2]))

    def _internal_rec(self, m: float) -> float:
        st = self.person.settings
        carbs = sum(g for (t, g, _) in self.entries if m - 30 <= t <= m + 1)
        bg = next((v for k, v in sorted(self.readings.items(), reverse=True) if v), st["target"])
        if self.enable.get("perfect_person"):
            # the diagnostic person doses each meal's own carbs exactly; netting the previous meal's bolus as IOB
            # (the calculator's way) under-doses stacked meals and reads as a units fault in the self-consistency check (LESSONS 40)
            return max(0.0, carbs / st["cr"])
        return max(0.0, carbs / st["cr"] + (bg - st["target"]) / st["isf"] - max(self._calc_iob(m), 0.0))

    # ------------------------------------------------------------------ plant drive (LoopEval)
    def advance(self, t0: float, t1: float, doses: list, samples: list, state: dict) -> dict:
        """Protocol v2 step. `doses`: [(type, start_m, end_m, units)] newly delivered by LoopEval.
        Returns dict(bg=[...], carbs=[...], boluses=[...])."""
        for (typ, s, e, units) in doses:
            self.received.append((typ, s, e, units))
            # The plant's clock is already past t0 (it advanced through the last request's t1), so a dose
            # starting at t0 lies in the past: deliver it from NOW with its full volume and duration.
            # Dropping it lost every bolus and a fifth of every basal segment (LESSONS 19).
            lag = max(0.0, self.minute - s)
            e2 = (e if typ == "basal" else s) + lag
            self.pump.command(s + lag, e2, units, bolus=(typ == "bolus"))
        if state:
            self.loop_state.update({k: v for k, v in state.items() if v is not None})
        carbs, boluses, overrides = [], [], []
        while self.minute <= t1:
            acts: list = []
            self._minute(acts)
            for a in acts:
                if a[0] == "carb":
                    carbs.append(dict(t=ts(a[1]), grams=float(a[2]), absorption_s=float(a[3])))
                    self.entries.append((a[1], a[2], a[3]))
                elif a[0] == "bolus":
                    # LoopEval before main 8e86860 -> ead37028 decided the automatic dose WITHOUT the plant bolus (~1.4x
                    # every meal; LESSONS 21). Fixed in the engine; PLANT_NET_AF=1 restores the old workaround
                    # (ask for ratio - AF) only for runs on an older binary.
                    r = float(a[2])
                    if NET_AF and self.person.strategy == "autobolus":
                        r = max(0.0, r - AUTOBOLUS_AF)
                    boluses.append(dict(t=ts(a[1]), ratio=r))
                    self.bolus_requests.append((a[1], a[2]))
                elif a[0] == "bolus_units":
                    boluses.append(dict(t=ts(a[1]), units=float(a[2])))
                    self.bolus_requests.append((a[1], -float(a[2])))     # negative = absolute units
                elif a[0] == "bolus_min":
                    # plant mode: the internal history is empty (LoopEval doses), so _internal_rec would ignore real IOB; the
                    # person's dialled amount is sent as is (donor requested sizes already include those at/below Loop's)
                    u_ = round(float(a[2]) / 0.05) * 0.05
                    boluses.append(dict(t=ts(a[1]), units=u_))
                    self.bolus_requests.append((a[1], -u_))
                elif a[0] == "split_units":
                    # LoopEval delivered the first part as a bolus dose starting within a few minutes of the request
                    first = sum(u for (typ, s0, e0, u) in self.received if typ == "bolus" and a[2] - 1 <= s0 <= a[2] + 10)
                    if first <= 0 and a[1] - a[2] < 15:
                        # LoopEval delivers a request at its next step: not here yet, look again in 5 min
                        self.beh.planned.append((a[1] + 5, ("split_rest", a[2], a[3]))); self.beh.planned.sort(key=lambda x: x[0])
                        continue
                    units = round(first * a[3] / 0.05) * 0.05
                    if units > 0:
                        boluses.append(dict(t=ts(a[1]), units=units))
                    self.bolus_requests.append((a[1], -units))
                elif a[0] == "override":
                    w = a[1]; d = dict(t=ts(w["start"]), end=ts(w["end"]), factor=float(w["factor"]))
                    if "lo" in w: d.update(targetLo=float(w["lo"]), targetHi=float(w["hi"]))
                    overrides.append(d); self.sent_overrides.append(w)
        bg = []
        for s in samples:
            k = int(round(s))
            v = self.readings.get(k, None)
            if v is None:   # nearest earlier report within the cadence (clock jitter)
                for j in range(1, 3):
                    if (k - j) in self.readings and self.readings[k - j] is not None and (k - j) > s - 3:
                        v = self.readings[k - j]; break
            bg.append(v)
        out = dict(bg=bg, carbs=carbs, boluses=boluses)
        if overrides: out["overrides"] = overrides
        return out
