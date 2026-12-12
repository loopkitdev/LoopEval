"""The staged dosing function (dose ladder), run as a --candidate-external-controller process.

usage: python -m earned.dose '<json params>'
Protocol: Sources/EvalCore/Engine/ExternalControllerAdapter.swift (one JSON request per line, reply
{"bolus": U, "temp_rate": U/h}). The function reads only the pre-window TDD (in the params), the decision's
glucose window, its own dose history and the pump's limits and increments; never the person's schedules or
the request's "loop" block. Each rung adds one term to the one before, and stays only if it earns lift over
gr2 within the low guard on held-out people (docs/agents/earned.md, dose ladder).

Params: {"tdd": U/day, "rung": 1..3, "g": gain, "kg": per h, "h": min}
  b      = g * TDD / 48                               U/h: half of TDD as background, times the one gain
  ISF_T  = 688 / TDD^0.74                             mg/dL/U, eda's population fit (as adaptive.py)
  rung 1 rate = b                                     one multiplier
  rung 2 rate = b + kg * (G - 110) / ISF_T            + glucose level: kg = share of the excess corrected per hour
  rung 3 G    = G + clamp(slope, +-3 mg/dL/min) * h   + trend: the level term acts on glucose h minutes ahead
  The rate is floored at 0; anything above the pump's max basal is delivered as a bolus over the 5-min cycle.
"""
import json, sys
from datetime import datetime

TARGET = 110.0


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def decide(req, p):
    tdd = p["tdd"]; g = p.get("g", 1.0)
    b = g * tdd / 48.0
    isf = 688.0 / tdd ** 0.74
    gl = req.get("glucose") or []
    s = req["settings"]
    if not gl:
        return {"bolus": 0.0, "temp_rate": b}
    G = float(gl[-1][1])
    if p["rung"] >= 3:
        t1 = ts(gl[-1][0]); prior = [(ts(t), v) for t, v in gl if 10 * 60 <= t1 - ts(t) <= 20 * 60]
        if prior:
            t0, v0 = prior[-1]
            slope = max(-3.0, min(3.0, (G - v0) / ((t1 - t0) / 60)))
            G = G + slope * p.get("h", 30)
    rate = b
    if p["rung"] >= 2:
        rate = b + p.get("kg", 0.5) * (G - TARGET) / isf
    rate = max(rate, 0.0)
    mx = float(s.get("max_basal") or rate)
    bolus = 0.0
    if rate > mx:
        bolus = (rate - mx) * 5 / 60
        rate = mx
    return {"bolus": bolus, "temp_rate": rate}


def main():
    p = json.loads(sys.argv[1])
    for line in sys.stdin:
        if not line.strip():
            continue
        out = decide(json.loads(line), p)
        sys.stdout.write(json.dumps(out) + "\n"); sys.stdout.flush()


if __name__ == "__main__":
    main()
