"""The earned-complexity body as an `--external-plant` for `loop-eval simulate` (protocol v1/v2, no actions).

Per requested CGM sample at t (previous sample t_prev, dt in hours):
    BG(t) = BG(t_prev) + (N(t) - ISF_tdd * insulin_absorption_rate(t_prev, t)) * dt
N is the NET disturbance: ice's ICE less the effect of the person's own manual boluses, so the
person's behavior is folded into the disturbance and LoopEval's automation is the only controller
(run with `--plant-behavior`, which drops the real carb entries and manual boluses; this plant returns
none). ISF_tdd and the insulin model are ice's (persons.csv), so N is defined like ICE.

Rungs (params JSON from `earned.fit`, one entry per alias):
    B0   N = mu                                   constant
    B1   N ~ i.i.d. from the fitted marginal       (inverse-CDF on 101 quantiles)
    B2a  N = mu + AR(1) Gaussian, per-step phi and SD matched to the 5-min series
    B2r  N = mu + AR(1) on the residual after the event and low-response kernels (needs "el"), fitted on
         15-min means
    B3p  N = mu + one-signed rises (needs "el"): Poisson onsets at the residual's pulse rate, sizes resampled
         from the fitted pulses, one mean 3 h shape; B3pr adds the AR(1) remainder after the pulses.
    B3sf  B3sr with the remainder's AR(1) fitted on the 5-min series instead of 15-min means
    B3sk  B3sf with innovations resampled from the remainder's own standardized innovations (heavy tails)
    B3s / B3sr  the same with one pooled smooth shape (gamma, peak 45 min) in place of the fitted one
  A trailing "e" (B1ge, ...) adds event kernels: the mean ICE in the 4 h after each of the person's
  carb entries and stand-alone manual boluses, fitted before the window, at their real actions.
  A trailing "l" (B0gel, ...) adds the low response: the mean ICE in the 2 h after the field's downward
  crossings of 70, fitted before the window, fired when the MODEL's CGM crosses 70 (30 min refractory).
  A final "_d" adds a random level per day (fitted spread beyond within-day variation, AR(1) across days).
  A final "_m" makes insulin act in proportion to glucose: c x ISF x BG / the person's mean BG.
  A suffix "_jNN" (after _kNN) adds NN/100 more pull below the person's level only (counter-regulation).
  A suffix "_kNN" (B2rgel_k20, after any _c) adds glucose-level feedback: N -= NN/100 x (BG - the person's
  mean field BG) per hour, with the residual's AR(1) refitted on the exogenous part at that strength.
  A suffix "_cNN" (B0gel_c75) sets the body's sensitivity to NN% of ISF_tdd, with ICE redefined at that
  sensitivity (velocity + c x the insulin term) for every fitted quantity.
  A trailing "g" (Rg, B0g, B1g, B2ag) models GROSS ICE instead, and the run passes the person's real carb
  entries and manual boluses through as observed inputs (no --plant-behavior).
    R    the measured net disturbance replayed at its own times: the harness check (with the real
         controller it should land near the field, less what folding behavior into N costs)
Inside a field disruption the plant follows the field CGM (as ice's v1 plant does): the score
excludes those intervals, and integrating through a multi-day outage only produces nonsense.

  python -m earned.plant --alias i004 --rung B1 --params fit.json --seed 0 --log out.parquet
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from loopeval_analysis.ice_gen.plant import Insulin, _ts
from loopeval_analysis.ice_gen.extract import MODELS, RAPID_ACTING_ADULT

ROOT = Path(os.path.expanduser(os.environ.get("ICE_ROOT", "~/.loop-eval/ice_v32")))
LOW, HIGH = 40.0, 400.0
STEP_H = 5 / 60


class Body:
    def __init__(self, alias, rung, par, seed):
        self.daylevel = rung.endswith("_d")              # + a random level per day, AR(1) from day to day
        rung = rung[:-2] if self.daylevel else rung
        self.bilinear = rung.endswith("_m")             # insulin acts in proportion to glucose (minimal model)
        rung = rung[:-2] if self.bilinear else rung
        self.ge = self.ge_lo = 0.0                     # pull per h above / below the person's level
        if "_j" in rung:                                 # extra pull only below the person's level (counter-regulation)
            rung, ks = rung.split("_j"); self.ge_lo = int(ks) / 100
        if "_k" in rung:                                 # glucose-level feedback ge per h (residual refitted at ge)
            rung, ks = rung.split("_k"); self.ge = int(ks) / 100
        self.ge_lo += self.ge
        c = 1.0
        if "_c" in rung:                                 # body sensitivity c x ISF_tdd (params fitted at the same c)
            rung, cs = rung.split("_c"); c = int(cs) / 100
        assert abs(par.get("c", 1.0) - c) < 1e-9, "params were fitted at another c"
        self.lowresp = rung.endswith("l")                # + the low response, triggered by the model's own CGM
        rung = rung[:-1] if self.lowresp else rung
        self.events = rung.endswith("e")                 # + event kernels at the person's observed actions
        rung = rung[:-1] if self.events else rung
        self.gross = rung.endswith("g")
        rung = rung[:-1] if self.gross else rung
        suf = "_g" if self.gross else ""
        kern = par.get("kern")
        par = {k: par[k + suf] for k in ("mu", "sd", "phi", "q")} | {"series": par["series"]}
        if self.events:                                   # the baseline carries what the kernels don't
            pm = kern["pulse_mean"]
            par["mu"] -= pm; par["q"] = [v - pm for v in par["q"]]
        if self.lowresp:
            lm = kern["low_mean"]
            par["mu"] -= lm; par["q"] = [v - lm for v in par["q"]]
            par["res_phi5"] = kern["res_phi5"]; par["res_sd"] = kern["res_sd"]
            self.bg_ref = kern["bg_ref"]
            if self.ge_lo:
                if self.ge:
                    par["res_phi5"], par["res_sd"] = kern[f"res_k{round(self.ge * 100)}"]
            if rung.startswith(("B3p", "B3s")):                    # unannounced rises: their mean comes out of the baseline too
                par["mu"] -= kern["up_mean"]
                par.update({k: kern[k] for k in ("up_rate_h", "up_area", "up_shape", "rem_phi5", "rem_sd")})
                if rung.startswith(("B3sf", "B3sk")):     # remainder fitted on the 5-min series
                    par["rem_phi5"], par["rem_sd"] = kern["rem5_phi"], kern["rem5_sd"]
                if rung.startswith("B3sk"):               # ... with its own innovation distribution
                    par["rem_eq"] = kern["rem5_eq"]
                if rung.startswith("B3s"):                # one pooled smooth shape: gamma(k=2), peak 45 min, 3 h
                    tm = (np.arange(36) + 0.5) * 5
                    g = tm * np.exp(-tm / 45); par["up_shape"] = (g / (g.sum() * STEP_H)).tolist()
            self.day = (kern.get("day_sd", 0.0), kern.get("day_phi", 0.0)) if self.daylevel else None
            self.low_k = np.asarray(kern["low"]); self.low_buf = {}; self.last_low = None; self.prev_cgm = None
        self.alias, self.rung, self.p = alias, rung, par
        P = pd.read_csv(ROOT / "persons.csv").set_index("alias")
        self.isf = c * float(P.isf_tdd[alias])
        d = ROOT / "full" / alias
        th = json.load(open(d / "therapy.json"))
        self.ins = Insulin(MODELS.get(th.get("insulinType"), RAPID_ACTING_ADULT))
        self.doses_real = json.load(open(d / "doses.json"))
        self.steps = pd.read_parquet(ROOT / "steps" / f"{alias}.parquet",
                                     columns=["t1", "bg1", "hour", "local_day", "carbs_g", "bolus_manual_u"])
        self.pulse = None
        if self.events:
            # the person's real actions (observed inputs) each bring their kernel; summed where they overlap
            g = self.steps.set_index("t1")[["carbs_g", "bolus_manual_u"]].resample("5min").sum()
            ent = g.carbs_g.to_numpy() > 0
            near = np.convolve(ent.astype(float), np.ones(13), "same") > 0
            cor = (g.bolus_manual_u.to_numpy() > 0) & ~near
            n = len(g); pl = np.zeros(n + 48)
            for ev, k in ((ent, kern["entry"]), (cor, kern["corr"])):
                for i in np.flatnonzero(ev):
                    pl[i:i + len(k)] += k
            self.pulse = pd.Series(pl[:n], index=g.index)
        dp = d / "disruptions.csv"
        dis = pd.read_csv(dp) if dp.exists() else pd.DataFrame(columns=["start", "end", "reason"])
        if "reason" in dis:
            dis = dis[dis.reason != "manual_temp"]
        self.out = [(_ts(a), _ts(b)) for a, b in zip(dis.start, dis.end)]
        self.rng = np.random.default_rng(seed)
        self.day_rng = np.random.default_rng(seed + 7919); self.day_key = None; self.day_dev = 0.0
        self.t = None; self.bg = None; self.running = None; self.x = 0.0; self.step_i = 0; self.up_buf = {}
        self.log = []

    def _start(self, t0):
        for x in self.doses_real:
            s, e = _ts(x["startDate"]), _ts(x.get("endDate", x["startDate"]))
            if s >= t0:
                continue
            v = float(x.get("volume") or 0)
            if x["deliveryType"] != "bolus" and e > t0:
                self.running = (s, e, v)
            self.ins.add(s, e, v)
        prior = self.steps[self.steps.t1 <= t0]
        self.t = prior.t1.iloc[-1] if len(prior) else t0
        self.bg = float(prior.bg1.iloc[-1]) if len(prior) else 120.0
        if self.rung == "B2a":
            self.x = self.rng.normal(0, self.p["sd"])
        if self.rung == "R":
            r = pd.read_parquet(self.p["series"])
            self.rs = pd.Series((r.ice if self.gross else r.n).values, index=pd.DatetimeIndex(r.t1))

    def _disrupted(self, t):
        return any(a <= t < b for a, b in self.out)

    def _field_bg(self, t):
        s = self.steps
        i = min(s.t1.searchsorted(t), len(s) - 1)
        return float(s.bg1.iloc[i])

    def _n(self, dt_h, t=None):
        """Mean net disturbance over an interval of dt_h hours (mg/dL/h)."""
        p = self.p
        if self.rung == "R":                       # the measured net disturbance, replayed (the harness check)
            w = self.rs[t - pd.Timedelta(hours=dt_h) + pd.Timedelta(seconds=1): t].dropna()
            if len(w):
                self.last_r = float(w.mean())
            return getattr(self, "last_r", p["mu"])
        if self.rung == "B0":
            return p["mu"]
        if self.rung in ("B3p", "B3pr", "B3s", "B3sr", "B3sf", "B3sk"):           # Poisson onsets of one-signed rises, resampled sizes, mean shape
            k = max(1, int(round(dt_h / STEP_H)))
            acc = 0.0
            for j in range(k):
                i = self.step_i + j
                if p["up_area"] and self.rng.random() < p["up_rate_h"] * STEP_H:
                    a = p["up_area"][self.rng.integers(len(p["up_area"]))]
                    for m, v in enumerate(p["up_shape"]):
                        self.up_buf[i + m] = self.up_buf.get(i + m, 0.0) + a * v
                acc += self.up_buf.pop(i, 0.0)
                if self.rung in ("B3pr", "B3sr", "B3sf", "B3sk"):
                    z = (np.interp(self.rng.random(), np.linspace(0, 1, len(p["rem_eq"])), p["rem_eq"])
                         if "rem_eq" in p else self.rng.normal())
                    self.x = p["rem_phi5"] * self.x + z * p["rem_sd"] * np.sqrt(1 - p["rem_phi5"] ** 2)
                    acc += self.x
            return p["mu"] + acc / k
        if self.rung == "B1":
            k = max(1, int(round(dt_h / STEP_H)))
            u = self.rng.random(k)
            return float(np.mean(np.interp(u, np.linspace(0, 1, len(p["q"])), p["q"])))
        if self.rung == "B2r":                     # residual AR(1), fitted after the kernels at the 15-min scale
            k = max(1, int(round(dt_h / STEP_H)))
            acc = 0.0
            for _ in range(k):
                self.x = p["res_phi5"] * self.x + self.rng.normal(0, p["res_sd"] * np.sqrt(1 - p["res_phi5"] ** 2))
                acc += self.x
            return p["mu"] + acc / k
        if self.rung == "B2a":
            k = max(1, int(round(dt_h / STEP_H)))
            acc = 0.0
            for _ in range(k):
                self.x = p["phi"] * self.x + self.rng.normal(0, p["sd"] * np.sqrt(1 - p["phi"] ** 2))
                acc += self.x
            return p["mu"] + acc / k
        raise ValueError(self.rung)

    def advance(self, req):
        t0 = _ts(req["t0"])
        if self.t is None:
            self._start(t0)
        for d in req["doses"]:
            s_, e_ = _ts(d["start"]), _ts(d["end"])
            if self.running is not None and d["type"] == "basal":
                rs, re_, rv = self.running
                cut = min(max(s_, rs), re_)
                if re_ > cut:
                    self.ins.add(cut, re_, -rv * (re_ - cut) / (re_ - rs))
                self.running = None
            self.ins.add(s_, e_, float(d["volume"]))
        out = []
        for ts in req["samples"]:
            t = _ts(ts)
            dt_h = (t - self.t).total_seconds() / 3600
            if dt_h > 0:
                if self._disrupted(t):
                    self.bg = self._field_bg(t)
                    n = np.nan
                else:
                    a = self.ins.absorbed(self.t, t)
                    n = self._n(dt_h, t)
                    if getattr(self, "day", None) and self.day[0] > 0:
                        dk = t.floor("D")
                        if dk != self.day_key:
                            sd, ph = self.day
                            self.day_dev = (ph * self.day_dev + self.day_rng.normal(0, sd * np.sqrt(1 - ph ** 2))
                                            if self.day_key is not None else self.day_rng.normal(0, sd))
                            self.day_key = dk
                        n += self.day_dev
                    if self.ge_lo:
                        d = self.bg - self.bg_ref
                        n -= (self.ge if d > 0 else self.ge_lo) * d
                    k5 = int(round(dt_h / STEP_H)) or 1
                    if self.lowresp:
                        n += sum(self.low_buf.pop(j, 0.0) for j in range(self.step_i, self.step_i + k5)) / k5
                    self.step_i += k5
                    if self.pulse is not None:
                        w = self.pulse[t - pd.Timedelta(hours=dt_h) + pd.Timedelta(seconds=1): t]
                        n += float(w.mean()) if len(w) else 0.0
                    eff = self.isf * a * (self.bg / self.bg_ref if self.bilinear else 1.0)
                    self.bg = float(np.clip(self.bg + n * dt_h - eff, 20.0, 600.0))
                if self.lowresp and not self._disrupted(t):
                    cgm = min(max(self.bg, LOW), HIGH)
                    if (self.prev_cgm is not None and cgm < 70 <= self.prev_cgm
                            and (self.last_low is None or (t - self.last_low).total_seconds() >= 1800)):
                        for j, v in enumerate(self.low_k):       # the response starts with the next step
                            self.low_buf[self.step_i + j] = self.low_buf.get(self.step_i + j, 0.0) + v
                        self.last_low = t
                    self.prev_cgm = cgm
                self.log.append((t, dt_h * 60, n, self.bg, self.ins.iob(t)))
                self.t = t
            out.append(min(max(self.bg, LOW), HIGH))
        self.ins.prune(self.t)
        return {"bg": out}

    def write_log(self, path):
        lg = pd.DataFrame(self.log, columns=["t1", "dt", "n", "bg_true", "iob"])
        lg["bg1"] = lg.bg_true.clip(LOW, HIGH)
        lg.insert(0, "alias", self.alias)
        lg.to_parquet(path, index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alias", required=True); ap.add_argument("--rung", required=True)
    ap.add_argument("--params", required=True); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log", required=True)
    a = ap.parse_args()
    body = Body(a.alias, a.rung, json.load(open(a.params))[a.alias], a.seed)
    for line in sys.stdin:
        if line.strip():
            sys.stdout.write(json.dumps(body.advance(json.loads(line))) + "\n"); sys.stdout.flush()
    body.write_log(a.log)


if __name__ == "__main__":
    main()
