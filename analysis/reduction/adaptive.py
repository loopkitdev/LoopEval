"""Loop Adaptive Algorithm (and its reduced-input predecessors), run as a --candidate-external-controller process.

usage: python adaptive.py <family> '<json params>'
The process reads one decision request per line (protocol: Sources/EvalCore/Engine/ExternalControllerAdapter.swift)
and answers {"bolus": U, "temp_rate": U/h}. The algorithm never reads the request's "loop" block or the person's
schedules (basal / ISF / CR / target); it may read the safety limits (max bolus, max basal) and the pump increments.
Everything person-specific comes from `tdd` (U/day, measured on days BEFORE the scored window) and the params.

Families
  tdd_pd   predictive correction on an insulin-only forecast, every scale from TDD:
           ISF_T = isf_k / TDD^isf_e   (eda population fit 688 / TDD^0.74 by default)
           b     = basal_frac * TDD / 24                       U/h, the 'need' the temp falls back to
           G_h   = G + clamp(slope, ±slope_cap) * h            momentum over the next h minutes
           net   = IOB_abs - manual_w * IOB_manual - b * IOB_eq  insulin on board above steady basal; manual_w > 0
                                                          treats that share of a user bolus as already spent on food
           carb  = COB / (cr_k / TDD)  if cr_k > 0             optional: entered carbs not yet absorbed (linear),
                                                          at a TDD carb ratio (500-rule form)
           need  = (min(G_h, G + rise_cap) - T) / ISF_T - net + carb   U still owed to bring G_h to T
           bolus = af * need       when need > 0 and G >= T_bolus and slope > fall_gate
           temp  = 0               when G_h < T_low or need < -withhold_u ; else b
           manual_tau > 0: the meal-bolus discount fades linearly to zero over manual_tau minutes from each bolus
           prop_temp: temp = b * clip((G_ev - temp_floor_bg) / (T - temp_floor_bg), 0, 1), G_ev = G_h - (net - carb) * ISF_T
           adaptive scale (ad_sp > 0): TDD above is TDD0 * m(t), log m integrating glucose error against the set
           point ad_sp (ad_k per mg/dL per day), ad_klo times faster below ad_lo, clipped to [ad_min, ad_max];
           ad_brake_h > 0: the scale does not rise for ad_brake_h hours after any glucose below 70 (it may still fall).
           ad_win_h > 0: above ad_lo the integrand is the mean of the readings over the last ad_win_h hours (minus the set
           point), not the newest reading, so m learns the person's level and does not swing within the day; readings
           below ad_lo still pull it down at once.
           basal_uh > 0: b = basal_uh (the person's pre-window background rate, tdd.basal_hat) instead of basal_frac TDD/24
           rc_k > 0: retrospective correction, D = ΔG_30 + ISF_T * (U absorbed in 30 min - b/2), G_h += clamp(rc_k D, ±rc_cap)
           rc_rise_gate: a positive RC counts only while glucose is rising (15-min slope > 0): on a meal's slow tail,
           glucose falling under a large IOB reads as unexplained rise and would keep adding insulin.
           af_rise > 0: the application factor while the 15-min slope is at least rise_s mg/dL/min (the early rise).
           iob_cap_h > 0: a bolus never lifts net IOB above iob_cap_h * TDD/24 (hours of average delivery)
           the correction ISF follows m ** ad_isf; the basal follows m ** ad_basal (0 = basal stays at its TDD0 value, only ISF adapts).
           User inputs (the only settings it may take; Pete 2026-10-30):
           use_target: T = midpoint of the request's "user_target" (the person's own target) instead of `target`;
           use_override: an active override's needs factor f scales the dose (b x f, ISF / f, carb ratio / f, as Loop's
           insulin-needs factor does) and its target replaces T. Either target is floored at target_min. t_bolus and
           ad_sp move with T (T - `target`); t_low does not. The adaptive scale does not learn while an override is on.
           own_manual: also answer the bolus calculator ("manual_rec" = max(0, need), the full need with no
           application factor or glucose gate), so a user's meal bolus is sized from the TDD carb ratio and ISF,
           not the person's schedules.
           gsl > 0: glucose safety limit, as Loop's suspend threshold. L = the request's settings "suspend" when
           gsl_settings and it is set, else gsl. Forecast over gsl_h minutes, 5-min steps: momentum (capped slope over
           h), RC (ramped in over h), insulin (net IOB above b absorbed, x ISF_T), entered carbs (linear absorption, at
           the TDD carb ratio, only when cr_k > 0). Glucose or the forecast minimum below L: no automatic bolus, temp 0.
           The bolus-calculator answer (own_manual) is capped, as Loop's is, so the forecast WITH the bolus stays at or
           above L: x <= (fc(k) - L) / (ISF_T * absorbed fraction of x by k) at every k. Glucose below L alone does not
           block a meal bolus; a forecast that cannot carry any insulin above L does.
           hab_k > 0: gated daily habit (frontier's --candidate-habit-gain / -skill-ref, in the controller). Each new CGM
           interval feeds its unexplained change, per 5 min: ΔG + ISF_T * (U absorbed - b * span/60) - ISF_T * (g of
           entered carbs absorbed, linear) / CR_T (carbs only when cr_k > 0), into 30-min clock bins (none while an
           override is on). habit = mean over the previous hab_days days (at least hab_min_days) of the next 2 h of bins,
           minus 4 x the mean bin over those days. G_h += clamp(hab_k * habit, hab_lo, hab_hi) * strength, where
           strength = clamp(rho / hab_ref, 0, 1) and rho is an EWMA correlation (half-life hab_hl days) of each
           prediction with the 2 h of residual that followed; 0 until 576 scored predictions. The offset moves the need,
           the automatic bolus and the temp taper; it does not move the G_h < t_low stop, the GSL forecast or the
           bolus-calculator answer (manual_rec).
           dn_k > 0: day/night shape, a needs factor by clock hour learned from the person's own meal-free hours. Each new
           CGM interval with no carb entry and no manual bolus in the previous 5 h (and no override) gives the need it
           implies, U/h = U absorbed / span + ΔG / (ISF_T * span), filed by UTC hour. Shape s(h) = 3-h circular smoothing
           of each clock hour's median over the last dn_days days of its daily means (hours with >= 3 intervals), / their
           mean, shrunk toward 1 by n/(n + dn_n0) days, clipped to [dn_lo, dn_hi], mean 1. Nothing before dn_min_days.
           Skill rho: every 24 h, corr(the shape held 24 h ago, the 24 h of hourly need that followed), EWMA half-life
           dn_hl days. Applied at t + dn_lead minutes as factor 1 + dn_k * clamp(rho / dn_ref, 0, 1) * (s - 1): b x f,
           ISF / f (as Loop's insulin-needs factor; carb ratio unchanged). A person whose day does not repeat (rotating
           shifts) gets low rho and so the flat profile; a stable night-shift pattern is learned like any other.
           Guard + runway ports (gr's mechanisms, ClosedLoopSimulator.swift; all off by default):
           pl_rc < 1: post-low RC cut, as --candidate-postlow-rc-rise-scale: while G < pl_bg_max and a reading in the
           request below 70 lies within pl_win minutes, a positive RC is scaled by pl_rc (gr: 0.3, 720 min).
           sigma5: as GlucoseVolatility.sigma5 (readings thinned to >= 4 min apart, the last 60, EWMA lambda sig_lam of the
           squared 5-min increment, variance floored at 2 sig_noise^2, restarted at a gap > 7 min).
           band_k > 0: the volatility band, guard-only (--candidate-sigma-band-k, -guard-only, -cob-gate): with no entered
           carbs on board (band_cob_gate), the forecast over 5..band_tp min (momentum, RC, insulin above b, entered carbs)
           is lowered by band_k sigma5 (tau/5)^band_H up to band_hz min, tapering to 0 at band_tp. The banded curve feeds the
           low-side checks only: its minimum below L (the settings' suspend threshold, else band_L) stops all insulin; its
           30-min point below t_low stops the temp, as G_h does; an automatic bolus is capped so the banded forecast with it
           stays at or above L. The dose size (need, eventual) reads the unbanded forecast.
           rw_f > 0: the runway (--candidate-runway-fraction, -z, -horizon-min, -max-mgdl, -bg-min, -cob-gate, -cob-fade-g):
           with G >= rw_bg, eventual E = min(G_h, G + rise_cap) - (net - carb) ISF_T and excess = max(0, E - T), over
           tau <= rw_h with d(tau) = 1 - remaining(tau) > 0.05: e = min (fc(tau) - excess d - rw_z sigma5 (tau/5)^band_H
           + ISF_T withheld(tau) - L) / (ISF_T d), withheld = basal b not delivered from now (b/60 x the integral of d).
           The aim T drops by min(rw_max, rw_f ISF_T max(0, e)), faded to 0 as entered COB goes from rw_cob_max to
           rw_cob_max + rw_cob_fade g. The lowered aim sizes need and the temp taper; t_bolus does not move.
           guard: input guardrails (the Swift LoopAdaptive package has them on by default).
             - Readings that are not finite, <= 0 or dated after t + 60 s are dropped; readings are sorted; at a
               repeated time the last wins. Doses with non-finite or negative units, or that start after t + 60 s, are
               dropped. Carb entries that are not finite or <= 0 are dropped; each is capped at g_carb_max g.
             - Sensor limits (Pete 2026-11-11): a reading >= g_cgm_hi means at least g_cgm_hi, one <= g_cgm_lo means
               below g_cgm_lo. Such a reading counts as the limit (a bound: the dose for at least 400 is the dose for
               400) and is censored: momentum and RC read uncensored readings only, and are 0 when the newest reading
               is censored; the habit is not fed across a censored reading.
             - Upward jumps of more than g_jump mg/dL between readings <= 10.5 min apart:
               - an isolated spike (above both neighbours by more than g_jump) is dropped;
               - a jump on the newest reading waits for the next reading;
               - a confirmed jump is a level change, not a rate (momentum and RC read only readings from it on).
               Downward jumps are kept: they only ever withhold insulin.
             - Newest reading older than g_stale_min minutes: no automatic bolus; the temp is 0 below t_low, else b
               (the pump's own fallback); the scale m does not learn.
             - No usable reading: no automatic bolus, temp b, no bolus-calculator answer; m does not learn.
             - Automatic boluses keep net insulin on board at or below g_iob_mult x max bolus (Loop's
               maxActiveInsulin, 2 x max bolus).
             - Carb entries dated after t + 60 s are left out of automatic dosing (and of the GSL forecast); the
               bolus-calculator answer still counts them (a pre-bolus).
"""
import collections, json, math, sys
from datetime import datetime, timezone
import numpy as np

def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

class ExpCurve:
    """Loop's exponential insulin model: remaining fraction after t minutes (delay included)."""
    def __init__(self, peak=75.0, dur=360.0, delay=10.0):
        self.tp, self.td, self.delay = peak, dur, delay
        self.tau = peak * (1 - peak / dur) / (1 - 2 * peak / dur)
        self.a = 2 * self.tau / dur
        self.S = 1 / (1 - self.a + (1 + self.a) * math.exp(-dur / self.tau))
    def remaining(self, t):
        t = np.clip(np.asarray(t, float) - self.delay, 0, None)
        tau, td, a, S = self.tau, self.td, self.a, self.S
        r = 1 - S * (1 - a) * ((t ** 2 / (tau * td * (1 - a)) - t / tau - 1) * np.exp(-t / tau) + 1)
        return np.where(t >= td, 0.0, np.clip(r, 0, 1))
    def iob_eq(self):
        """IOB (in hours of rate) of a constant infusion that has run forever: ∫ remaining dt / 60."""
        t = np.arange(0, self.td + self.delay + 5, 1.0)
        return float(self.remaining(t).sum() / 60.0)

def future(m, curve, t, ks):
    """U of insulin and g of entered carbs absorbed in (t, t + k min] for each k in ks."""
    pts, w = [], []
    for s0, s1, u, kind, _a in m["doses"]:
        a0, a1 = ts(s0), ts(s1)
        if kind == "bolus" or a1 - a0 < 1: pts.append(a0); w.append(u)
        else:
            n = max(1, int(round((a1 - a0) / 300))); pts += list(a0 + (np.arange(n) + 0.5) * (a1 - a0) / n); w += [u / n] * n
    pts, w = np.array(pts, float), np.array(w, float); k = pts < t; pts, w = pts[k], w[k]
    ks = np.asarray(ks, float); ins = np.zeros(len(ks))
    if len(pts):
        age = (t - pts) / 60.0
        ins = (w[:, None] * (curve.remaining(age)[:, None] - curve.remaining(age[:, None] + ks[None, :]))).sum(0)
    carbs = np.zeros(len(ks))
    for c0, g_, ab in m["carbs"]:
        el = (t - ts(c0)) / 60.0; dur = (ab or 10800) / 60.0
        frac = lambda e: np.clip(e / dur, 0, 1)
        carbs += g_ * (frac(el + ks) - frac(np.array(el)))
    return ins, carbs

def absorbed(m, curve, t0, t1):
    """U absorbed in (t0, t1] from every dose in the request."""
    tot = 0.0
    for s0, s1, u, kind, _a in m["doses"]:
        a0, a1 = ts(s0), ts(s1)
        if kind == "bolus" or a1 - a0 < 1: pts, w = np.array([a0]), u
        else:
            n = max(1, int(round((a1 - a0) / 300))); pts = a0 + (np.arange(n) + 0.5) * (a1 - a0) / n; w = u / n
        pts = pts[pts < t1]
        if len(pts): tot += w * float((curve.remaining((t0 - pts) / 60.0) - curve.remaining((t1 - pts) / 60.0)).sum())
    return tot

def carbs_absorbed(m, t0, t1):
    """g of entered carbs absorbed in (t0, t1], linear over each entry's absorption time (default 3 h)."""
    tot = 0.0
    for c0, g_, ab in m["carbs"]:
        c = ts(c0); dur = ab or 10800
        tot += g_ * (min(max((t1 - c) / dur, 0), 1) - min(max((t0 - c) / dur, 0), 1))
    return tot

def features(m, curve, manual_tau=0.0):
    t = ts(m["t"])
    g = m["glucose"]
    gt = np.array([ts(x[0]) for x in g]); gv = np.array([x[1] for x in g], float)
    G = gv[-1]
    cens = np.array(m["_cens"], bool) if "_cens" in m else np.zeros(len(gv), bool)   # guard: censored at a sensor limit
    def slope(minutes):
        k = (gt >= gt[-1] - minutes * 60 - 30) & ~cens
        if cens[-1] or k.sum() < 2: return 0.0
        x = (gt[k] - gt[-1]) / 60.0; y = gv[k]
        return round(float(np.polyfit(x, y, 1)[0]), 9) if np.ptp(x) > 0 else 0.0   # mg/dL per min; rounded so an exact tie
                                                                                     # at a gate does not hang on the last bit
    # absolute insulin on board: boluses at their time, basal segments spread in 5-min pieces
    k30 = (gt >= gt[-1] - 30 * 60 - 30) & ~cens
    ok30 = k30.sum() >= 2 and not cens[-1]
    dG30 = float(gv[-1] - gv[k30][0]) if ok30 else 0.0
    span30 = float((gt[-1] - gt[k30][0]) / 60.0) if ok30 else 0.0
    ab30 = absorbed(m, curve, gt[-1] - span30 * 60, gt[-1]) if span30 > 0 else 0.0
    iob = iob_manual = 0.0
    for s0, s1, u, kind, auto in m["doses"]:
        a0, a1 = ts(s0), ts(s1)
        if kind == "bolus" or a1 - a0 < 1:
            r = u * float(curve.remaining((t - a0) / 60.0))
            iob += r
            if not auto: iob_manual += r * (max(0.0, 1 - (t - a0) / 60.0 / manual_tau) if manual_tau > 0 else 1.0)
        else:
            n = max(1, int(round((a1 - a0) / 300)))
            mids = a0 + (np.arange(n) + 0.5) * (a1 - a0) / n
            mids = mids[mids < t]
            if len(mids): iob += u / n * float(curve.remaining((t - mids) / 60.0).sum())
    # carbs entered and not yet absorbed: linear absorption over each entry's time (default 3 h)
    cob = 0.0
    for c0, g_, ab in m["carbs"]:
        el = (t - ts(c0)) / 60.0; dur = (ab or 10800) / 60.0
        if 0 <= el < dur: cob += g_ * (1 - el / dur)
        elif el < 0: cob += g_
    return dict(G=G, s15=slope(15), s30=slope(30), iob=iob, iob_manual=iob_manual, cob=cob, age=(t - gt[-1]) / 60.0,
                dG30=dG30, span30=span30, ab30=ab30, tg=float(gt[-1]), cens=bool(cens[-1]))

def sigma5(m, lam=0.875, noise=1.4):
    """Short-range volatility (mg/dL per 5 min), as LoopAlgorithm's GlucoseVolatility.sigma5."""
    fv = 2.0 * noise * noise; kept = []
    for x in m["glucose"]:
        tt = ts(x[0])
        if kept and tt - kept[-1][0] < 240: continue
        kept.append((tt, float(x[1])))
    v = None; prev = None
    for tt, bg in kept[-60:]:
        if prev is not None:
            dt = (tt - prev[0]) / 60.0
            if 2.0 < dt <= 7.0:
                d5 = (bg - prev[1]) * 5.0 / dt
                v = max(d5 * d5, fv) if v is None else max(lam * v + (1 - lam) * d5 * d5, fv)
            elif dt > 7.0: v = None
        prev = (tt, bg)
    return math.sqrt(fv if v is None else v)

def sanitize(m, p):
    """guard: a cleaned copy of the request (rules in the module docstring). Also returns the carb entries dated
    after t + 60 s, which automatic dosing leaves out."""
    t = ts(m["t"]); J = p["g_jump"]
    fin = lambda x: x is not None and isinstance(x, (int, float)) and math.isfinite(x)
    by = {}
    for x in m["glucose"]:
        if fin(x[1]) and x[1] > 0 and ts(x[0]) <= t + 60: by[ts(x[0])] = (ts(x[0]), float(x[1]), x[0])
    lo, hi = p["g_cgm_lo"], p["g_cgm_hi"]
    g = [(z[0], min(max(z[1], lo), hi), z[2], z[1] <= lo or z[1] >= hi) for z in (by[k] for k in sorted(by))]
    close = lambda a, b: 0 < b[0] - a[0] <= 630
    g = [z for i, z in enumerate(g) if not (0 < i < len(g) - 1 and close(g[i - 1], z) and close(z, g[i + 1])
                                            and z[1] - g[i - 1][1] > J and z[1] - g[i + 1][1] > J)]
    if len(g) >= 2 and close(g[-2], g[-1]) and g[-1][1] - g[-2][1] > J: g = g[:-1]
    for i in range(len(g) - 1, 0, -1):
        if close(g[i - 1], g[i]) and g[i][1] - g[i - 1][1] > J: g = g[i:]; break
    doses = [d for d in m["doses"] if fin(d[2]) and d[2] >= 0 and ts(d[0]) <= t + 60]
    carbs = [[c[0], min(float(c[1]), p["g_carb_max"]), c[2]] for c in m["carbs"] if fin(c[1]) and c[1] > 0]
    now_c = [c for c in carbs if ts(c[0]) <= t + 60]
    return {**m, "glucose": [[z[2], z[1]] for z in g], "_cens": [z[3] for z in g], "doses": doses, "carbs": now_c}, carbs

def floor_to(x, inc):
    return math.floor(x / inc + 1e-9) * inc if inc and inc > 0 else x

class TddPD:
    defaults = dict(tdd=40.0, isf_k=688.0, isf_e=0.74, basal_frac=0.45, target=110.0, t_low=80.0, t_bolus=120.0,
                    h=30.0, slope_cap=3.0, rise_cap=80.0, af=0.4, fall_gate=-1.0, withhold_u=0.3, peak=75.0,
                    manual_w=0.0, cr_k=0.0,
                    manual_tau=0.0, prop_temp=0, temp_floor_bg=80.0,
                    basal_uh=0.0, ad_basal=1.0, ad_isf=1.0, iob_cap_h=0.0, rc_k=0.0, rc_cap=150.0,
                    ad_sp=0.0, ad_k=0.0139, ad_lo=80.0, ad_klo=3.0, ad_min=0.33, ad_max=3.0, ad_brake_h=0.0, ad_win_h=0.0,
                    rc_rise_gate=0, af_rise=0.0, rise_s=1.0,
                    use_target=0, use_override=0, target_min=87.0, own_manual=0,
                    gsl=0.0, gsl_settings=1, gsl_h=180.0,
                    hab_k=0.0, hab_ref=0.3, hab_days=7, hab_min_days=3, hab_hl=7.0, hab_lo=-60.0, hab_hi=80.0,
                    dn_k=0.0, dn_days=14, dn_min_days=5, dn_n0=4.0, dn_lo=0.75, dn_hi=1.33, dn_hl=7.0, dn_ref=0.3, dn_lead=60.0,
                    pl_rc=1.0, pl_win=720.0, pl_bg_max=180.0, sig_lam=0.875, sig_noise=1.4,
                    band_k=0.0, band_hz=60.0, band_tp=120.0, band_H=0.71, band_cob_gate=1, band_L=70.0,
                    rw_f=0.0, rw_z=1.0, rw_h=180.0, rw_max=60.0, rw_bg=150.0, rw_cob_max=0.0, rw_cob_fade=20.0,
                    guard=0, g_stale_min=15.0, g_iob_mult=2.0, g_carb_max=250.0, g_jump=40.0, g_cgm_lo=40.0, g_cgm_hi=400.0)
    def __init__(self, **p):
        self.p = {**self.defaults, **p}
        self.curve = ExpCurve(peak=self.p["peak"])
        self.ieq = self.curve.iob_eq()
        self.logm, self.last_t, self.last_low = 0.0, None, None
        self.awin = collections.deque()                           # (t, G) readings fed to the scale, for ad_win_h
        self.hsum, self.hcnt, self.hlast = {}, {}, None          # habit bins, last CGM point fed
        self.hpreds, self.hfeeds = [], []                         # (t, rel, base) awaiting scoring; (t, v) last 2 h
        self.hPP = self.hRR = self.hPR = 0.0; self.hN = 0
        self.hdecay = 0.5 ** (1.0 / max(1.0, self.p["hab_hl"] * 288))
        self.dsum, self.dcnt, self.dlast = {}, {}, None           # day/night: hour bins of implied need, last CGM point
        self.dsnap, self.dPP, self.dRR, self.dPR = None, 0.0, 0.0, 0.0  # shape held at the last 24 h mark; skill sums
        self.dshape_t, self.dshape = None, None
    def adapt(self, t, G, sp_shift=0.0, frozen=False):
        """Outcome-keyed scale: log m integrates glucose above the set point (+ad_k per mg/dL·day) and below ad_lo
        (ad_klo times faster, downward). Reads glucose only, never delivered insulin."""
        p = self.p
        if p["ad_sp"] <= 0: return 1.0
        if self.last_t is not None and not frozen and math.isfinite(G):
            sp = p["ad_sp"] + sp_shift
            dt = min(max(t - self.last_t, 0), 1800) / 86400.0
            if G < 70: self.last_low = t
            Gu = G
            if p["ad_win_h"] > 0:
                self.awin.append((t, G))
                while self.awin and self.awin[0][0] < t - p["ad_win_h"] * 3600: self.awin.popleft()
                Gu = sum(g for _, g in self.awin) / len(self.awin)
            d = dt * p["ad_k"] * ((Gu - sp) if G >= p["ad_lo"] else -p["ad_klo"] * (p["ad_lo"] - G) + (p["ad_lo"] - sp))
            if d > 0 and self.last_low is not None and t - self.last_low < p["ad_brake_h"] * 3600: d = 0.0
            self.logm += d
            self.logm = min(max(self.logm, math.log(p["ad_min"])), math.log(p["ad_max"]))
        self.last_t = t
        return math.exp(self.logm)
    def no_glucose(self, m):
        """guard, no usable reading: no automatic bolus, the background rate b (the pump's own fallback), m frozen."""
        p = self.p; T, fac = self.target_and_factor(m); fac = fac or 1.0
        self.adapt(ts(m["t"]), float("nan"), T - p["target"], frozen=True)
        scale = math.exp(self.logm) if p["ad_sp"] > 0 else 1.0
        b0 = p["basal_uh"] if p["basal_uh"] > 0 else p["basal_frac"] * p["tdd"] / 24.0
        r = dict(bolus=0.0, temp_rate=b0 * scale ** p["ad_basal"] * fac, _f=dict(no_glucose=True, scale=scale), _need=0.0)
        if p["own_manual"]: r["manual_rec"] = 0.0
        return r
    @staticmethod
    def hbin(t): return int(t // 1800)
    def hval(self, b):
        n = self.hcnt.get(b, 0)
        return self.hsum[b] / n * 6 if n >= 4 else None              # mg/dL per 30 min
    def habit_parts(self, t):
        """(rel, base): expected unexplained change over the next 2 h minus an average 2 h, from previous days."""
        b0, nd = self.hbin(t), int(self.p["hab_days"]); sums = []
        for k in range(1, max(1, nd) + 1):
            w = [self.hval(b0 - 48 * k + j) for j in range(1, 5)]
            if all(v is not None for v in w): sums.append(sum(w))
        if len(sums) < self.p["hab_min_days"]: return None
        vals = [v for v in (self.hval(b) for b in range(b0 - 48 * nd, b0)) if v is not None]
        if not vals: return None
        base = 4 * sum(vals) / len(vals)
        return sum(sums) / len(sums) - base, base
    def habit_skill(self):
        if self.p["hab_ref"] <= 0: return 1.0
        if self.hN < 576 or self.hPP <= 0 or self.hRR <= 0: return 0.0
        return max(0.0, min(1.0, self.hPR / math.sqrt(self.hPP * self.hRR) / self.p["hab_ref"]))
    def habit_feed(self, m, f, isf, b, cr, t, override):
        """Feed the unexplained change over the newest CGM interval, then score predictions whose 2 h has closed."""
        tg, G = f["tg"], f["G"]
        if self.hlast is not None and tg > self.hlast[0]:
            span = (tg - self.hlast[0]) / 60.0
            if span <= 15 and not override and not f["cens"] and not self.hlast[2]:
                r = (G - self.hlast[1]) + isf * (absorbed(m, self.curve, self.hlast[0], tg) - b * span / 60.0)
                if cr: r -= isf * carbs_absorbed(m, self.hlast[0], tg) / cr
                v = r * 5.0 / span
                bb = self.hbin(tg); self.hsum[bb] = self.hsum.get(bb, 0.0) + v; self.hcnt[bb] = self.hcnt.get(bb, 0) + 1
                self.hfeeds.append((tg, v))
        if self.hlast is None or tg > self.hlast[0]: self.hlast = (tg, G, f["cens"])
        self.hfeeds = [x for x in self.hfeeds if x[0] > t - 7200]
        while self.hpreds and self.hpreds[0][0] <= t - 7200 + 150:
            pt, pr, pb = self.hpreds.pop(0)
            w = [v for (u, v) in self.hfeeds if u >= pt]
            if len(w) < 18: continue
            r = sum(w) * 24 / len(w) - pb
            d = self.hdecay
            self.hPP = d * self.hPP + pr * pr; self.hRR = d * self.hRR + r * r; self.hPR = d * self.hPR + pr * r; self.hN += 1
        if len(self.hsum) > 48 * (int(self.p["hab_days"]) + 2):     # keep only the bins habit_parts can read
            lo = self.hbin(t) - 48 * (int(self.p["hab_days"]) + 1)
            for k in [k for k in self.hsum if k < lo]: del self.hsum[k]; del self.hcnt[k]
    def dn_feed(self, m, f, isf, t, override):
        """File the need implied by the newest CGM interval when the previous 5 h hold no entry and no manual bolus."""
        tg, G = f["tg"], f["G"]
        if self.dlast is not None and tg > self.dlast[0]:
            span = (tg - self.dlast[0]) / 60.0
            quiet = not any(ts(c0) > t - 18000 for c0, _g, _a in m["carbs"]) and \
                    not any(kind == "bolus" and not auto and ts(s0) > t - 18000 for s0, _s1, _u, kind, auto in m["doses"])
            if span <= 15 and quiet and not override and not f["cens"] and not self.dlast[2]:
                need = (absorbed(m, self.curve, self.dlast[0], tg) + (G - self.dlast[1]) / isf) / (span / 60.0)
                hb = int(tg // 3600); self.dsum[hb] = self.dsum.get(hb, 0.0) + need; self.dcnt[hb] = self.dcnt.get(hb, 0) + 1
        if self.dlast is None or tg > self.dlast[0]: self.dlast = (tg, G, f["cens"])
        lo = int(t // 3600) - 24 * (int(self.p["dn_days"]) + 1)
        for k in [k for k in self.dsum if k < lo]: del self.dsum[k]; del self.dcnt[k]
    def dn_hourly(self, h0, h1):
        """{clock hour: [daily means]} over absolute hour bins [h0, h1), hours with >= 3 intervals."""
        out = {}
        for hb in range(h0, h1):
            if self.dcnt.get(hb, 0) >= 3: out.setdefault(hb % 24, []).append(self.dsum[hb] / self.dcnt[hb])
        return out
    def dn_profile(self, t):
        p = self.p; h1 = int(t // 3600); d = self.dn_hourly(h1 - 24 * int(p["dn_days"]), h1)
        days = {hb // 24 for hb in range(h1 - 24 * int(p["dn_days"]), h1) if self.dcnt.get(hb, 0) >= 3}
        if len(days) < p["dn_min_days"]: return None
        med = np.array([np.median(d[h]) if h in d else np.nan for h in range(24)]); n = np.array([len(d.get(h, [])) for h in range(24)])
        sm = np.full(24, np.nan)
        for h in range(24):
            w = med[[(h - 1) % 24, h, (h + 1) % 24]]; w = w[np.isfinite(w)]
            if len(w): sm[h] = w.mean()
        if not np.isfinite(sm).any() or np.nanmean(sm) <= 0: return None
        sh = np.where(np.isfinite(sm), sm / np.nanmean(sm), 1.0)
        sh = np.clip(1 + (sh - 1) * n / (n + p["dn_n0"]), p["dn_lo"], p["dn_hi"])
        return sh / sh.mean()
    def dn_factor(self, t):
        """Factor applied now, and the skill update every 24 h."""
        p = self.p
        if self.dshape_t is None or t - self.dshape_t >= 3600:      # shape refreshed hourly
            self.dshape, self.dshape_t = self.dn_profile(t), t
        if self.dsnap is None: self.dsnap = (t, self.dshape)
        elif t - self.dsnap[0] >= 86400:
            t0, sh0 = self.dsnap; h0 = int(t0 // 3600); d = self.dn_hourly(h0, h0 + 24)
            if sh0 is not None and len(d) >= 6:
                x = np.array([sh0[h] for h in d]); y = np.array([d[h][0] for h in d])
                if x.std() > 0 and y.std() > 0:
                    x, y = x - x.mean(), y / y.mean() - 1; dec = 0.5 ** (1.0 / max(1.0, p["dn_hl"]))
                    self.dPP = dec * self.dPP + x @ x; self.dRR = dec * self.dRR + y @ y; self.dPR = dec * self.dPR + x @ y
            self.dsnap = (t, self.dshape)
        if self.dshape is None or self.dPP <= 0 or self.dRR <= 0: return 1.0, 0.0
        rho = self.dPR / math.sqrt(self.dPP * self.dRR)
        g = max(0.0, min(1.0, rho / p["dn_ref"])) if p["dn_ref"] > 0 else 1.0
        sh = self.dshape[int((t + 60 * p["dn_lead"]) // 3600) % 24]
        return 1 + p["dn_k"] * g * (sh - 1), rho
    def target_and_factor(self, m):
        """Correction target and the active override's needs factor (None = no override): the person's target when
        use_target, else `target`; an override's target and factor when use_override. Targets floored at target_min."""
        p = self.p; T = p["target"]; fac = None
        ut = m.get("user_target")
        if p["use_target"] and ut: T = (ut[0] + ut[1]) / 2
        ov = m.get("override") if p["use_override"] else None
        if ov:
            if ov.get("target_lo") is not None and ov.get("target_hi") is not None: T = (ov["target_lo"] + ov["target_hi"]) / 2
            fac = ov["factor"] if ov.get("factor") else 1.0
        return max(T, p["target_min"]), fac
    def __call__(self, m):
        p = self.p; st = m["settings"]
        all_carbs = None
        if p["guard"]:
            m, all_carbs = sanitize(m, p)
            if not m["glucose"]: return self.no_glucose(m)
        f = features(m, self.curve, p["manual_tau"])
        stale = bool(p["guard"]) and f["age"] > p["g_stale_min"]
        T, fac = self.target_and_factor(m)
        dT = T - p["target"]
        tdd = p["tdd"] * self.adapt(ts(m["t"]), f["G"], dT, frozen=fac is not None or stale)
        fac = fac or 1.0
        f["scale"] = tdd / p["tdd"]; f["T"] = T; f["factor"] = fac
        isf = p["isf_k"] / (p["tdd"] * f["scale"] ** p["ad_isf"]) ** p["isf_e"] / fac
        b0 = p["basal_uh"] if p["basal_uh"] > 0 else p["basal_frac"] * p["tdd"] / 24.0
        b = b0 * f["scale"] ** p["ad_basal"] * fac
        if p["dn_k"] > 0:
            t_ = ts(m["t"]); self.dn_feed(m, f, isf, t_, m.get("override") is not None and p["use_override"])
            dnf, f["dn_rho"] = self.dn_factor(t_); f["dn"] = dnf
            b, isf = b * dnf, isf / dnf
        s = max(-p["slope_cap"], min(p["slope_cap"], f["s15"]))
        Gh = f["G"] + s * p["h"]
        net = f["iob"] - p["manual_w"] * f["iob_manual"] - b * self.ieq
        # retrospective correction: 30-min glucose change the insulin model did not explain (insulin absorbed above
        # the basal need b lowers glucose by ISF_T per U), carried into the forecast like Loop's RC (effect ≈ rc_k x D)
        rc = 0.0
        if p["rc_k"] > 0 and f["span30"] >= 20:
            D = f["dG30"] + isf * (f["ab30"] - b * f["span30"] / 60.0)
            rc = max(-p["rc_cap"], min(p["rc_cap"], p["rc_k"] * D))
            if p["rc_rise_gate"] and rc > 0 and f["s15"] <= 0: rc = 0.0
            if p["pl_rc"] != 1.0 and rc > 0 and f["G"] < p["pl_bg_max"]:
                tn = ts(m["glucose"][-1][0])
                if any(x[1] < 70 and tn - ts(x[0]) <= p["pl_win"] * 60 for x in m["glucose"]): rc *= p["pl_rc"]
        f["rc"] = rc
        Gh = Gh + rc
        carb_u = f["cob"] / (p["cr_k"] / (tdd * fac)) if p["cr_k"] > 0 else 0.0
        hab = 0.0
        if p["hab_k"] > 0:
            t = ts(m["t"]); on_ov = m.get("override") is not None and p["use_override"]
            self.habit_feed(m, f, isf, b, p["cr_k"] / (tdd * fac) if p["cr_k"] > 0 else None, t, on_ov)
            hp = self.habit_parts(t); sk = self.habit_skill()
            if hp is not None:
                if p["hab_ref"] > 0: self.hpreds.append(((self.hbin(t) + 1) * 1800.0, hp[0], hp[1]))
                hab = max(p["hab_lo"], min(p["hab_hi"], p["hab_k"] * hp[0])) * sk
            f["hab_rel"] = hp[0] if hp else None; f["hab_skill"] = sk
        f["hab"] = hab
        # guard + runway ports: one forecast, the volatility band on it, the runway's lowered aim
        Taim = T; fcb = kz = None
        if p["band_k"] > 0 or p["rw_f"] > 0:
            t_ = ts(m["t"]); L0 = st.get("suspend") or p["band_L"]
            kz = np.arange(5.0, max(p["rw_h"], p["band_tp"]) + 1, 5.0)
            ins2, cg2 = future(m, self.curve, t_, kz)
            fc2 = f["G"] + s * np.minimum(kz, p["h"]) + rc * np.minimum(kz, p["h"]) / p["h"] - isf * (ins2 - b * kz / 60.0)
            if p["cr_k"] > 0: fc2 = fc2 + isf * cg2 / (p["cr_k"] / (tdd * fac))
            sig = sigma5(m, p["sig_lam"], p["sig_noise"]); f["sigma5"] = sig
            grow = (np.maximum(kz, 5.0) / 5.0) ** p["band_H"]
            if p["band_k"] > 0 and (not p["band_cob_gate"] or f["cob"] <= 0):
                hz, tp = p["band_hz"], max(p["band_tp"], p["band_hz"] + 1)
                sh = np.where(kz <= hz, grow, np.where(kz < tp, (max(hz, 5.0) / 5.0) ** p["band_H"] * (tp - kz) / (tp - hz), 0.0))
                fcb = fc2 - p["band_k"] * sig * sh
            if p["rw_f"] > 0 and f["G"] >= p["rw_bg"]:
                c = f["cob"]; cm, cf = p["rw_cob_max"], p["rw_cob_fade"]
                cobs = 1.0 if c <= cm else (max(0.0, 1 - (c - cm) / cf) if cf > 0 else 0.0)
                if cobs > 0:
                    E = min(Gh, f["G"] + p["rise_cap"]) - (net - carb_u) * isf
                    excess = max(0.0, E - T)
                    d = 1 - self.curve.remaining(kz)
                    withheld = np.cumsum(b / 60.0 * (1 - self.curve.remaining(kz - 2.5)) * 5.0)
                    ok = (kz <= p["rw_h"]) & (d > 0.05)
                    if ok.any():
                        path = fc2 - excess * d - p["rw_z"] * sig * grow
                        e = float(((path + isf * withheld - L0) / (isf * np.maximum(d, 1e-9)))[ok].min())
                        Taim = T - cobs * min(p["rw_max"], p["rw_f"] * isf * max(0.0, e))
            f["runway"] = T - Taim
        need0 = (min(Gh, f["G"] + p["rise_cap"]) - Taim) / isf - net + carb_u          # without the habit offset
        Ghh = Gh + hab
        need = (min(Ghh, f["G"] + p["rise_cap"]) - Taim) / isf - net + carb_u
        bolus = 0.0
        if need > 0 and f["G"] >= p["t_bolus"] + dT and s > p["fall_gate"]:
            af = p["af_rise"] if p["af_rise"] > 0 and f["s15"] >= p["rise_s"] else p["af"]
            bolus = min(af * need, st.get("max_bolus") or 1e9)
            if p["iob_cap_h"] > 0:   # net insulin on board never above iob_cap_h hours of average delivery
                bolus = max(0.0, min(bolus, p["iob_cap_h"] * tdd / 24.0 - net))
            if p["guard"] and st.get("max_bolus"):   # Loop's maxActiveInsulin
                capped = max(0.0, min(bolus, p["g_iob_mult"] * st["max_bolus"] - net)); f["iob_capped"] = capped < bolus; bolus = capped
        if p["prop_temp"]:
            # basal in proportion to where the IOB-aware forecast lands between temp_floor_bg and target
            Gev = min(Ghh, f["G"] + p["rise_cap"]) - (net - carb_u) * isf
            temp = b * min(1.0, max(0.0, (Gev - p["temp_floor_bg"]) / max(Taim - p["temp_floor_bg"], 5.0)))
            if f["G"] < p["t_low"] or Gh < p["t_low"]: temp = 0.0
        else:
            temp = 0.0 if (Gh < p["t_low"] or need < -p["withhold_u"] or f["G"] < p["t_low"]) else b
        if stale:
            bolus = 0.0; temp = 0.0 if f["G"] < p["t_low"] else b
        f["stale"] = stale
        if fcb is not None:   # guard-only band: the banded forecast feeds the low-side checks
            L0 = st.get("suspend") or p["band_L"]; f["band_min"] = float(fcb.min())
            if fcb.min() < L0: bolus, temp = 0.0, 0.0
            else:
                if float(np.interp(30.0, kz, fcb)) < p["t_low"]: temp = 0.0
                if bolus > 0:
                    fr = 1 - self.curve.remaining(kz); act = fr > 1e-6
                    if act.any(): bolus = max(0.0, min(bolus, float(((fcb[act] - L0) / (isf * fr[act])).min())))
        gsl_hold = False
        if p["gsl"] > 0:
            L = st.get("suspend") if p["gsl_settings"] and st.get("suspend") else p["gsl"]
            ks = np.arange(5.0, p["gsl_h"] + 1, 5.0)
            ins, cg = future(m, self.curve, ts(m["t"]), ks)
            fc = f["G"] + s * np.minimum(ks, p["h"]) + rc * np.minimum(ks, p["h"]) / p["h"] - isf * (ins - b * ks / 60.0)
            if p["cr_k"] > 0: fc = fc + isf * cg / (p["cr_k"] / (tdd * fac))
            f["fc_min"] = float(fc.min()); f["gsl"] = float(L)
            if f["G"] < L or fc.min() < L: bolus, temp, gsl_hold = 0.0, 0.0, True
        f["gsl_hold"] = gsl_hold
        r = dict(bolus=floor_to(bolus, st.get("bolus_inc")), temp_rate=temp, _f=f, _need=need)
        if p["own_manual"]:
            if all_carbs is not None and len(all_carbs) > len(m["carbs"]) and p["cr_k"] > 0:   # future entries: pre-bolus
                fm = dict(m, carbs=all_carbs)
                need0 += (features(fm, self.curve, p["manual_tau"])["cob"] - f["cob"]) / (p["cr_k"] / (tdd * fac))
            rec = max(0.0, need0)
            if p["gsl"] > 0 and rec > 0:
                fr = 1 - self.curve.remaining(ks)                       # share of a bolus given now absorbed by k
                act = fr > 1e-6
                if np.any(act & (fc < L)): rec = 0.0
                elif np.any(act): rec = min(rec, float(((fc[act] - L) / (isf * fr[act])).min()))
            r["manual_rec"] = rec
        return r

FAMILIES = {"tdd_pd": TddPD}

def main():
    fam = FAMILIES[sys.argv[1]](**(json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}))
    log = open(sys.argv[3], "w") if len(sys.argv) > 3 else None
    for line in sys.stdin:
        m = json.loads(line)
        r = fam(m)
        if log: log.write(json.dumps({"t": m["t"], **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r["_f"].items()},
                                      "need": round(r["_need"], 4), "bolus": r["bolus"], "temp": r["temp_rate"],
                                      "loop_bolus": m["loop"]["bolus"], "loop_temp": m["loop"]["temp_rate"], "loop_iob": m["loop"]["iob"]}, default=lambda o: o.item() if hasattr(o, "item") else str(o)) + "\n")
        sys.stdout.write(json.dumps({k: r[k] for k in ("bolus", "temp_rate", "manual_rec") if k in r}) + "\n"); sys.stdout.flush()

if __name__ == "__main__":
    main()
