"""The pump and the infusion site: what reaches the tissue, given what the controller commanded.

Structure (evidence/06 §5): LoopEval's trace holds what the controller COMMANDED (already
pulse-quantized by the engine for patch pumps, ice L25 — stage A). Everything after that is here,
and the controller never sees it: non-delivery becomes phantom IOB in Loop's own bookkeeping.

  B  mechanism     per-device bias + AR(1) basal flow error (τ 45 min, 1-h sd by pump family and
                   rate) + per-bolus error (sd ≈ c/√U) + start-up transient after each site change
                   (Freckmann 2019: first 12 h +0.1…+9.9%; 780G first hour −11%)
  C  environment   pressure/temperature bubbles — scenario only, OFF
  D  fluid path    state machine OK → {partial (silent), full occlusion, bubble, dislodged}; tracks
                   missed volume; a full occlusion alarms at V_alarm missed units (2–4.5 U, pump trait;
                   twiist detects early); a clearing occlusion releases part of the missed volume
                   (780G mean 1.12 U); dislodgement never alarms
  E  site          absorption speed over the site's life (Swan 2009), bioavailability of a failing
                   site (eda L52 early-change signature; Kanapka 2022 3.3% of sets), lipohypertrophy
                   (F ≈ 0.75–0.8, Famulla 2016) — OFF by default until a prevalence is assigned
  Leakage/backflow: no quantitative source (evidence/06 #11) — not modelled.

Rates of events per wear are [J] priors anchored on the evidence table; the calibration targets are
the eda L52 early-change signature and share, then Kanapka's failure rate (evidence/06 §5).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

DAY = 1440.0


@dataclass(frozen=True)
class PumpFamily:
    name: str
    basal_sd_1h: float          # 1-h window sd of basal delivery at 1 U/h (evidence/06 #2)
    rate_exp: float = -0.3      # sd ∝ rate^exp (Omnipod 10–13% at 1 U/h → ~22% at 0.1 U/h)
    bolus_c: float = 0.03       # per-bolus sd = c / sqrt(units), floor 0.6% (evidence/06 §1.4)
    v_alarm: float = 3.0        # U missed before an occlusion alarm (2–4.5 U)
    startup: tuple = (0.05, 0.05)   # mean, sd of the start-up deviation fraction, decays τ 4 h
    change_gap: float = 15.0    # min of no delivery at a site change [unverified: "minutes"]


PUMPS = {
    "Omnipod": PumpFamily("Omnipod", basal_sd_1h=0.11, bolus_c=0.12, v_alarm=3.0),
    "twiist": PumpFamily("twiist", basal_sd_1h=0.03, bolus_c=0.02, v_alarm=0.5, startup=(0.0, 0.01)),
    "Medtronic": PumpFamily("Medtronic", basal_sd_1h=0.045, bolus_c=0.03, v_alarm=2.5, startup=(-0.05, 0.05)),
    "Tandem": PumpFamily("Tandem", basal_sd_1h=0.045, bolus_c=0.03, v_alarm=3.0),
}


@dataclass
class SiteTraits:
    # sets ending early with prolonged hyperglycaemia, ALL causes: 3.3% (adults 1.9%, ages 14–17 5.8%; Kanapka 2022,
    # 22,741 wears). Split across failing absorption, full occlusion and dislodgement [J split]; the earlier 15% + 2% + 3%
    # was ~6× the measured rate and made whole days of highs (LESSONS 43)
    p_fail: float = 0.012           # sites whose absorption fails before the planned change
    site_cv: float = 0.27           # per-site absorption-speed spread (lognormal SD); Haidar 2013 per-site tmax CV ~27% (default since
                                    # 2026-10-18, review loop: lows and P(reach 54) toward the donors'; LESSONS 199)
                                    # (evidence/14 candidate 3). 0 = off (switch; LESSONS 115)
    fail_floor: float = 0.3         # absorbed fraction a failed site decays to [J]
    fail_tau: float = 240.0         # min
    p_partial: float = 0.4          # silent partial occlusions per wear (Gibney: 36–50% of standard-set wears)
    p_full: float = 0.003           # full occlusions per wear (within Kanapka's 1.9% adult total) [J split]
    p_bubble: float = 0.2           # bubbles per wear [J; common by self-report, no rate]
    p_dislodge: float = 0.004       # pull-outs ending a wear in prolonged hyperglycaemia (within Kanapka's total) [J split]
    lipo_bio: float = 1.0           # (legacy) bioavailability multiplier applied to every site
    lh_person: bool = False         # the person has lipohypertrophy: 26% of pump users self-report it (Pickup 2014),
                                    # 42–47% of children on examination (Heinemann & Krinelke 2012) (LESSONS 67)
    p_lh_site: float = 0.5          # share of their site changes that land in LH tissue (rotation) [J]
    lh_bio: float = 0.78            # LH site: insulin AUC −21%, Cmax −23% (Famulla 2016, lispro, n=13)
    lh_dose_cv: float = 0.5         # LH site: within-subject CV of insulin AUC 52% vs 11% (Famulla 2016)
    abs_new: float = 0.9            # absorption speed at insertion (relative)
    bio_decline: float = 0.025      # absorbed fraction lost per day of wear after day 1 (Sampson Perrin 2015) [I]
    abs_slope: float = 0.0625       # per day, to 1.15 at day 4 [derived from Swan 2009]
    planned_days: float = 3.0


class Pump:
    def __init__(self, traits: SiteTraits, rng: np.random.Generator, family: str = "Omnipod",
                 faults: bool = True, flow_bank: bool = False):
        self.t = traits
        self.f = PUMPS.get(family, PUMPS["Omnipod"])
        self.rng = rng
        self.faults = faults
        # flow_bank (experiment, LESSONS 790, Pete 2026-12-03): the AR(1) flow error CONSERVES mass -
        # insulin the path withholds is banked and delivered when the error reverses, instead of being
        # destroyed and then created. The fluid-path fraction already conserves (`missed` -> `release_pending`,
        # E7); this makes the continuous error behave the same way. Pete's mechanism: static friction holds
        # insulin back and it then arrives at once.
        self.flow_bank_on = flow_bank
        self.FLOW_BANK_REL = 1.0 - math.exp(-1.0 / 60.0)   # per-minute release fraction, tau 60 min [J]
        self.bias = float(rng.normal(0, 0.015))
        # its own stream for the per-site speed draw, seeded from a value already drawn, so other draws stay paired
        self.r_site = np.random.default_rng(int(abs(self.bias) * 1e12) % (2 ** 32))
        self.site_speed = 1.0
        self.flow_e = 0.0
        self.queue: list = []                  # (start, end, units, bolus)
        self.delivered = 0.0
        self.commanded = 0.0
        self.missed = 0.0                      # units commanded but not delivered by the fluid path
        self.flow_bank = 0.0                   # units withheld by the AR(1) flow error, awaiting release
        self.alarm = False
        self.log = []
        self._new_site(-rng.uniform(0, 2) * DAY, initial=True)

    # ------------------------------------------------------------------ site life
    def _new_site(self, start: float, initial: bool = False):
        r, t = self.rng, self.t
        self.site_start = start
        self.site_lh = bool(t.lh_person and r.random() < t.p_lh_site)
        cv = t.site_cv
        self.site_speed = float(np.exp(self.r_site.normal(-cv * cv / 2, cv))) if cv > 0 else 1.0
        self.gap_until = -1.0 if initial else start
        self.startup = float(r.normal(*self.f.startup))
        life = t.planned_days * DAY
        draw = lambda p: start + r.uniform(0.05, 1.0) * life if (self.faults and r.random() < p) else None
        self.fail_at = draw(t.p_fail)
        self.partials = []
        if self.faults:
            for _ in range(r.poisson(t.p_partial)):
                s = start + r.uniform(0, life)
                self.partials.append((s, s + float(np.clip(np.exp(r.normal(math.log(60), 0.6)), 10, 360)),
                                      float(r.uniform(0.0, 0.5))))
        self.full_at = draw(t.p_full)
        self.dislodge_at = draw(t.p_dislodge)
        self.bubble_at = draw(t.p_bubble)
        self.bubble_left = float(np.clip(np.exp(r.normal(math.log(0.5), 0.6)), 0.1, 3.0)) if self.bubble_at else 0.0
        self.missed = 0.0
        self.flow_bank = 0.0
        self.release_pending = 0.0
        self.alarm = False
        self.log.append((start, "site", dict(lh=self.site_lh, fail_at=self.fail_at, full_at=self.full_at, dislodge_at=self.dislodge_at)))

    def change_site(self, m: float):
        self._new_site(m + self.f.change_gap)
        self.gap_until = m + self.f.change_gap
        self.log.append((m, "site_change"))

    def command(self, start: float, end: float, units: float, bolus: bool = False):
        """A commanded dose (minutes); basal spread over [start, end), a bolus delivered in its first minute."""
        if units <= 0: return
        self.commanded += units
        self.queue.append((start, max(end, start + 1.0), units, bolus))

    def site_state(self, m: float) -> tuple[float, float]:
        """(absorption speed multiplier, absorbed fraction) of the current site."""
        age = max(0.0, (m - self.site_start) / DAY)
        absm = (self.t.abs_new + self.t.abs_slope * min(age, 4.0)) * self.site_speed
        # the extent of absorption falls with set age while its rate rises (Simic 2021 clamp): fasting glucose
        # 126 → 133 → 147 on days 1 / 3 / 5 with insulin unchanged (Sampson Perrin 2015) ≈ −2.5% per day after day 1
        # [I size] (LESSONS 43)
        bio = self.t.lipo_bio * (self.t.lh_bio if self.site_lh else 1.0) * (1.0 - self.t.bio_decline * max(0.0, age - 1.0))
        if self.fail_at is not None and m > self.fail_at:
            bio *= self.t.fail_floor + (1 - self.t.fail_floor) * math.exp(-(m - self.fail_at) / self.t.fail_tau)
        if self.dislodge_at is not None and m > self.dislodge_at:
            bio = 0.0
        return absm, bio

    def failing(self, m: float) -> bool:
        """A fault the person can only discover through glucose (no alarm)."""
        return (self.fail_at is not None and m > self.fail_at) or (self.dislodge_at is not None and m > self.dislodge_at) \
            or (self.full_at is not None and m > self.full_at)

    # ------------------------------------------------------------------ fluid path
    def _path_fraction(self, m: float) -> float:
        """Fraction of the pump's output that passes the fluid path this minute."""
        if self.full_at is not None and m > self.full_at:
            return 0.0
        frac = 1.0
        for (s, e, f) in self.partials:
            if s <= m < e: frac = min(frac, f)
            elif e <= m < e + 1 and self.missed > 0:          # clearing: release part of the missed volume
                self.release_pending += min(self.missed * self.rng.uniform(0.3, 1.0), 1.2); self.missed = 0.0
        return frac

    def deliver(self, m: float):
        """(basal U, bolus U) reaching the site during minute [m, m+1)."""
        if m < self.gap_until:
            self.queue = [q for q in self.queue if q[1] > m + 1]
            return 0.0, 0.0
        r = self.rng
        u = ub = 0.0
        keep = []
        rate = 0.0
        self.bolus_size = 0.0                 # full size of the bolus being delivered this minute (dose-dependent absorption)
        for (s, e, units, bolus) in self.queue:
            if e <= m: continue
            lo, hi = max(s, m), min(e, m + 1)
            if hi > lo:
                part = units * (hi - lo) / (e - s)
                if bolus:
                    self.bolus_size = max(self.bolus_size, units)
                    sd = max(0.006, self.f.bolus_c / math.sqrt(max(units, 0.05)))
                    ub += part * max(0.0, 1.0 + self.bias + r.normal(0, sd)) if self.faults else part
                else:
                    u += part; rate += units / ((e - s) / 60.0)
            if e > m + 1: keep.append((s, e, units, bolus))
        self.queue = keep
        if self.faults and u > 0:
            # AR(1) flow error, τ 45 min, 1-h sd scaled by rate; σ/0.82 makes the 60-min mean sd match
            sd1 = self.f.basal_sd_1h * max(rate, 0.05) ** self.f.rate_exp
            a = math.exp(-1 / 45.0)
            self.flow_e = a * self.flow_e + math.sqrt(1 - a * a) * r.normal(0, min(sd1 / 0.82, 0.6))
            startup = self.startup * math.exp(-max(0.0, m - self.site_start) / 240.0)
            if self.flow_bank_on:
                # the calibration bias and the start-up transient stay LOSSY (a mis-calibrated pump does not
                # bank what it never pushed); only the mean-zero flow fluctuation conserves.
                u_base = u * max(0.0, 1.0 + self.bias + startup)
                d = u_base * self.flow_e           # <0 withholding, >0 catching up
                if d < 0.0:
                    self.flow_bank += -d
                    u = u_base + d
                else:
                    take = min(d, self.flow_bank)  # never CREATE insulin: only release what was banked
                    self.flow_bank -= take
                    u = u_base + take
                # the bank MUST drain: insulin held by friction eventually flows. Without this the bank is
                # bounded below at 0, so it reflects and drifts UPWARD - measured 2.4 U still held after 20
                # days and a systematic -0.68% under-delivery, which is a slow leak, not conservation.
                # tau 60 min [J], the order of the flow error's own 45 min; peak bank then ~0.29 U and the
                # net mass error 0.014% against the LOSSY path's 0.88% sd (LESSONS 790).
                if self.flow_bank > 0.0:
                    rel = self.flow_bank * self.FLOW_BANK_REL
                    self.flow_bank -= rel
                    u += rel
                u = max(0.0, u)
            else:
                u *= max(0.0, 1.0 + self.bias + self.flow_e + startup)
        out = u + ub
        if self.faults:
            frac = self._path_fraction(m)
            if self.bubble_at is not None and m > self.bubble_at and self.bubble_left > 0:
                take = min(out, self.bubble_left); self.bubble_left -= take
                frac = min(frac, 1 - take / out) if out > 0 else frac
            passed = out * frac
            self.missed += out - passed
            if self.release_pending > 0:
                passed += self.release_pending; self.log.append((m, "release", self.release_pending)); self.release_pending = 0.0
            if not self.alarm and self.full_at is not None and m > self.full_at and self.missed >= self.f.v_alarm:
                self.alarm = True; self.log.append((m, "occlusion_alarm", self.missed))
            scale = passed / out if out > 0 else 1.0
            u, ub = u * scale, ub * scale
        self.delivered += u + ub
        return u, ub
