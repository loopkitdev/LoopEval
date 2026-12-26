"""Per-person low-defense trigger for the replay's default body (TIDEPOOL-221).

The replay's counterfactual body treats an approaching low once per approach, when glucose projected 15 min ahead
(CGM + 15 x 15-min trend) first passes the person's trigger level (LowResponse.swift, `trigger`). This module fits
that person's level and treatment size from their own field record and writes them next to the export, where
`loop-eval simulate` finds them:

    python -m loopeval_analysis.low_response_trigger EXPORT_DIR [EXPORT_DIR ...] [--start ISO --end ISO]

writes EXPORT_DIR/low_response_trigger.json. Without that file simulate uses the population trigger.

Approach: CGM crosses down through 90 falling >= 1 mg/dL/min, at least 2 h after the last. Defense onset: the first
step from -30 to +60 min with ICE >= the person's typical ICE + 60 mg/dL/h, or a carb entry. Approaches already
defending by -15 min are left out. Level: median running minimum of the projection up to onset, shrunk toward the
population with 10 pseudo-onsets. Size: mean integrated ICE excess over the hour after onset (mg/dL), shrunk the same
way, clipped to 10..200. The population values and the treatment kernel were fitted on 85 donors (2026-06-01..10-01).

**TWO of the three written numbers are per person; `sigma` is NOT.** The file carries `level`, `sigma` and
`sizeMgdl`, and the engine reads them as a probit, P(treated by depth d) = Phi((level - d) / sigma) -- but this module
writes POP_SIGMA unchanged into every file, so `sigma` is 16.3308 for everyone (verified 2026-12-21: one distinct
value across 400 of the 5,512 written files, while level ranges 23.7..62.0 and sizeMgdl 11..133). Nothing above said
so, and a `sigma` key sitting beside two fitted ones reads as fitted (ice, 2026-12-21). **It governs how sharply the
chance of responding grows as the low deepens, so a population constant there is the model saying every person's
response sharpens at the same rate**, which is not something this module measured.

That constant is the subject of TIDEPOOL-364: fitted on the field it is 40.8 by day and 35.7 at night against this
16.3308, i.e. 2.2-2.5x too small in both blocks, and the field's `level` carries a day/night difference of about
41 mg/dL that this module has no term for at all. Do not read a per-person `sigma` out of these files until that
refit lands.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from loopeval_analysis.glucose import effective_delivery_rate
from loopeval_analysis.iob import (AFREZZA, FIASP, LYUMJEV, RAPID_ACTING_ADULT, RAPID_ACTING_CHILD,
                                   percent_effect_remaining)

# Population trigger: must match LowResponseModel.populationTrigger in LowResponse.swift.
POP_LEVEL = 50.0
POP_SIGMA = 16.3308
POP_SIZE = 72.25
HORIZON_MIN = 15.0
RESET_ABOVE = 20.0
PSEUDO = 10
FILE = "low_response_trigger.json"

_MODELS = {"rapidActingAdult": RAPID_ACTING_ADULT, "rapidActingChild": RAPID_ACTING_CHILD,
           "fiasp": FIASP, "lyumjev": LYUMJEV, "afrezza": AFREZZA}


def _steps(blocks, grid):
    if not blocks:
        return np.full(len(grid), np.nan)
    df = pd.DataFrame(blocks)
    st = pd.to_datetime(df["startDate"], utc=True).to_numpy()
    val = df["value"].astype(float).to_numpy()
    o = np.argsort(st)
    idx = np.clip(np.searchsorted(st[o], grid.to_numpy(), side="right") - 1, 0, len(val) - 1)
    return val[o][idx]


def load_series(d: Path) -> dict:
    """5-min grid of CGM, net delivered insulin vs schedule, scheduled ISF, carb grams and disruption mask."""
    g = pd.DataFrame(json.load(open(d / "glucose.json")))
    if g.empty:
        raise ValueError("no CGM in glucose.json")
    g["t"] = pd.to_datetime(g["startDate"], utc=True)
    g = g.sort_values("t").set_index("t")["quantity"].astype(float)
    g = g[~g.index.duplicated()]
    grid = pd.date_range(g.index.min().ceil("5min"), g.index.max().floor("5min"), freq="5min", tz="UTC")
    bg = g.reindex(grid, method="nearest", tolerance=pd.Timedelta("5min")).to_numpy()

    dj = pd.DataFrame(json.load(open(d / "doses.json")),
                      columns=["startDate", "endDate", "deliveryType", "volume", "tempRate", "automatic"])
    dj["t"] = pd.to_datetime(dj["startDate"], utc=True)
    dj["endDate"] = pd.to_datetime(dj["endDate"], utc=True)
    dj["delivery_type"] = dj["deliveryType"]
    dur = (dj["endDate"] - dj["t"]).dt.total_seconds() / 3600.0
    derived = np.where(dur > 0, dj["volume"].astype(float) / dur.where(dur > 0, np.nan), np.nan)
    rate = dj["tempRate"].astype(float).to_numpy() if "tempRate" in dj else np.full(len(dj), np.nan)
    dj["rate_uhr"] = np.where(dj["deliveryType"].to_numpy() == "basal", np.where(np.isnan(rate), derived, rate), np.nan)
    dj["volume"] = dj["volume"].astype(float)
    doses = dj.set_index("t").sort_index()

    th = json.load(open(d / "therapy.json"))
    isf = _steps(th.get("sensitivity"), grid)
    sched = _steps(th.get("basal"), grid)
    edges = grid.to_numpy()
    bol = doses[doses["delivery_type"] != "basal"]
    bi = np.searchsorted(edges, bol.index.to_numpy(), side="left")
    u_bol = np.zeros(len(grid))
    ok = (bi >= 0) & (bi < len(grid))
    np.add.at(u_bol, bi[ok], bol["volume"].to_numpy()[ok])
    # No basal record at all: the scheduled basal ran (a NaN rate means scheduled, never a suspend).
    eff = (effective_delivery_rate(doses, str(d / "therapy.json"), target_index=grid, interval_minutes=5).to_numpy()
           if (doses["delivery_type"] == "basal").any() else sched)
    u_net = u_bol + (eff - sched) * (5 / 60.0)

    carb_g = np.zeros(len(grid))
    cj = pd.DataFrame(json.load(open(d / "carbs.json")))
    if len(cj):
        ci = np.searchsorted(edges, pd.to_datetime(cj["startDate"], utc=True).to_numpy(), side="left")
        ok = (ci >= 0) & (ci < len(grid))
        np.add.at(carb_g, ci[ok], cj["grams"].astype(float).to_numpy()[ok])

    excl = np.zeros(len(grid), bool)
    p = d / "disruptions.csv"
    if p.exists():
        dd = pd.read_csv(p)
        sc = [c for c in dd.columns if "start" in c.lower()]
        ec = [c for c in dd.columns if "end" in c.lower()]
        if sc and ec:
            for s, e in zip(pd.to_datetime(dd[sc[0]], utc=True, format="mixed"), pd.to_datetime(dd[ec[0]], utc=True, format="mixed")):
                excl |= (grid >= s) & (grid <= e)
    return dict(grid=grid, bg=bg, u_net=u_net, isf=isf, carb_g=carb_g, excl=excl,
                model=_MODELS.get(str(th.get("insulinType")), RAPID_ACTING_ADULT))


def approaches(S: dict, start=None, end=None) -> pd.DataFrame:
    """One row per approach: trig (defense onset seen), m (running min of the projection to onset, or over the
    episode if none), size (integrated ICE excess over the hour after onset, mg/dL)."""
    k = int(np.ceil(S["model"].effect_duration_min / 5)) + 2
    act_k = -np.diff(percent_effect_remaining(np.arange(k) * 5.0, model=S["model"]))
    bg = S["bg"]
    act = np.convolve(S["u_net"], np.r_[0.0, act_k])[:len(bg)]
    ice = pd.Series(np.r_[np.nan, np.diff(bg)] * 12.0 + S["isf"] * act * 12.0).rolling(3, min_periods=3).mean().to_numpy()
    carb = S["carb_g"] > 0
    nc = pd.Series(carb.astype(float)).rolling(36, min_periods=1).max().shift(-12).fillna(0).to_numpy() > 0
    ok = ~S["excl"] & ~np.isnan(ice)
    typ = np.nanmedian(ice[ok & ~nc & (bg > 90) & (bg < 180)])
    tr = (bg - np.r_[[np.nan] * 3, bg[:-3]]) / 15.0
    P = bg + HORIZON_MIN * tr
    g = S["grid"]
    inwin = np.ones(len(g), bool)
    if start is not None:
        inwin &= g >= pd.Timestamp(start)
    if end is not None:
        inwin &= g < pd.Timestamp(end)
    bad = S["excl"] | np.isnan(bg)
    eps, last = [], -10**9
    for i in range(7, len(bg) - 13):
        if not inwin[i] or bad[i] or i - last < 24:
            continue
        if not (bg[i - 1] >= 90 > bg[i] and tr[i] <= -1):
            continue
        last = i
        lo = i - 6
        if bad[lo:i + 13].mean() > 0.2:
            continue
        on = next((j for j in range(lo, i + 13) if (not np.isnan(ice[j]) and ice[j] >= typ + 60) or carb[j]), None)
        if on is not None and on <= i - 3:
            continue
        if on is None:
            eps.append(dict(trig=0, m=np.nanmin(P[lo:i + 13]), size=np.nan))
        else:
            eps.append(dict(trig=1, m=np.nanmin(P[lo:on + 1]), size=np.nansum((ice[on:on + 12] - typ) / 12.0)))
    E = pd.DataFrame(eps, columns=["trig", "m", "size"]).astype(float)
    return E[np.isfinite(E.m)]


def fit(E: pd.DataFrame) -> dict:
    on = E[E.trig == 1]
    n = len(on)
    level = (n * on.m.median() + PSEUDO * POP_LEVEL) / (n + PSEUDO) if n else POP_LEVEL
    size = (n * on["size"].mean() + PSEUDO * POP_SIZE) / (n + PSEUDO) if n else POP_SIZE
    # sigma is POP_SIGMA for EVERY person -- not fitted here. See the module docstring and TIDEPOOL-364.
    return dict(level=float(level), sigma=POP_SIGMA, sizeMgdl=float(np.clip(size, 10, 200)),
                horizonMin=HORIZON_MIN, resetAbove=RESET_ABOVE, approaches=int(len(E)), onsets=int(n))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("export_dir", nargs="+", type=Path)
    ap.add_argument("--start", help="first CGM time to fit from (ISO, UTC); default the whole export")
    ap.add_argument("--end")
    a = ap.parse_args(argv)
    for d in a.export_dir:
        try:
            t = fit(approaches(load_series(d), a.start, a.end))
        except Exception as e:  # an export with no CGM or doses: simulate falls back to the population trigger
            print(f"{d.name}: not fitted ({type(e).__name__}: {e})")
            continue
        t["window"] = [a.start, a.end]
        (d / FILE).write_text(json.dumps(t, indent=1) + "\n")
        print(f"{d.name}: level {t['level']:.1f} size {t['sizeMgdl']:.1f} ({t['onsets']}/{t['approaches']} approaches)")


if __name__ == "__main__":
    main()
