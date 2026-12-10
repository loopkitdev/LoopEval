"""Change-prediction scoreboard: one event set, one scorer, for every simulator (TIDEPOOL-221).

The events are real changes in the donor record: settings edits and dosing-strategy switches. For each,
the field's own outcome change between a pre window [day - 13 d, day) and a post window [day + 1 d, day + 14 d)
is computed here from the export's CGM, independent of any simulator. A simulator scores itself by writing one
predicted change per event; `score` regresses the field change on it.

    python -m loopeval_analysis.change_scoreboard build OUT_DIR --edits E.csv --clean C.txt --switches S.csv \
        --controls K.csv [--data-root DIR] [--covariates COV.csv]
    python -m loopeval_analysis.change_scoreboard score OUT_DIR/events.csv PRED.csv [PRED.csv ...]

`build` writes events.csv (one row per event, field changes `field_d_<metric>`) and controls.csv (the same
field changes around dates with no event: the noise floor). A covariates file (event_id, d_ice) adds the
need-shift covariate: the change in mean ICE between the windows. People mostly edit settings because their
needs changed, so the regression controls for it.

A prediction file has `event_id` and any of `pred_<metric>` for metrics TIR, t70, t54, mean, lbgi, auc70 (mean depth
below 70), p2, p5, p10, p25, p50 (glucose quantiles, mg/dL): predicted after minus before. Predict each event however the simulator does it;
the replay harness averages the two windows, each run on both settings.

`score` prints, per metric: the coefficient of field change on predicted change (1 = right-sized, below 1 = the
simulator overstates the change), with d_ice in the regression when present and a person-cluster bootstrap 90%
interval; r; mean absolute error against "no change"; the direction contrast (field mean difference between the two
directions over the predicted one: it doesn't fold in r, so a right-sized but noisy tool still reads 1); and, for the
low-side metrics, the split by direction and, for edits, by implied insulin change below or above 20%. Field definitions: CGM from glucose.json, the first 6 h of each window dropped (a simulator's burn-in),
disruption intervals (disruptions.csv) excluded, at least one day of readings per window.
"""
from __future__ import annotations

import argparse, json, os, sys
from pathlib import Path

import numpy as np
import pandas as pd

D1 = pd.Timedelta(days=1)
METRICS = ["TIR", "t70", "t54", "mean", "lbgi", "auc70", "p2", "p5", "p10", "p25", "p50"]
LOWSIDE = ["t70", "lbgi", "auc70"]
DATA_ROOT = Path(os.environ.get("LOOPEVAL_DATA", Path.home() / ".loop-eval/ice_v32/full"))


def windows(day: pd.Timestamp) -> dict:
    return {"pre": (day - 13 * D1, day), "post": (day + D1, day + 14 * D1)}


_cache: dict = {}


def _donor(root: Path, alias: str):
    if alias not in _cache:
        g = pd.DataFrame(json.load(open(root / alias / "glucose.json")))
        g = pd.Series(g.quantity.astype(float).values, index=pd.to_datetime(g.startDate, utc=True, format="mixed")).sort_index()
        g = g[~g.index.duplicated()]
        out = []
        p = root / alias / "disruptions.csv"
        if p.exists():
            d = pd.read_csv(p)
            out = list(zip(pd.to_datetime(d.start, utc=True, format="mixed"), pd.to_datetime(d.end, utc=True, format="mixed")))
        _cache[alias] = (g, out)
    return _cache[alias]


def field_stats(root: Path, alias: str, w0: pd.Timestamp, w1: pd.Timestamp) -> dict | None:
    g, out = _donor(root, alias)
    x = g[(g.index >= w0 + pd.Timedelta(hours=6)) & (g.index < w1)]
    if out and len(x):
        keep = np.ones(len(x), bool); t = x.index
        for a, b in out:
            keep &= ~((t >= a) & (t < b))
        x = x[keep]
    if len(x) < 288:
        return None
    return glucose_metrics(x.values)


def glucose_metrics(v) -> dict:
    """The scoreboard's metrics of one window's glucose (mg/dL, 5-min samples). lbgi: Kovatchev's low blood glucose
    index; auc70: mean depth below 70 (mg/dL, averaged over all samples)."""
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    f = 1.509 * (np.log(np.clip(v, 10, None)) ** 1.084 - 5.381)
    r = {"TIR": 100 * ((v >= 70) & (v <= 180)).mean(), "t70": 100 * (v < 70).mean(), "t54": 100 * (v < 54).mean(),
         "mean": v.mean(), "lbgi": float(np.mean(np.where(f < 0, 10 * f ** 2, 0))), "auc70": float(np.mean(np.clip(70 - v, 0, None)))}
    for q in (2, 5, 10, 25, 50):
        r[f"p{q}"] = float(np.percentile(v, q))
    return r


def field_change(root: Path, alias: str, day: pd.Timestamp) -> dict | None:
    w = windows(day)
    a, b = field_stats(root, alias, *w["pre"]), field_stats(root, alias, *w["post"])
    if a is None or b is None:
        return None
    return {f"field_d_{k}": b[k] - a[k] for k in METRICS}


def needs_index(e) -> float:
    """Implied insulin change of a settings edit, basal / (ISF x CR) after over before (eda's measure); > 1 = more."""
    r = 1.0
    for k, inv in (("basal", False), ("isf", True), ("cr", True)):
        b, a = float(e[f"{k}_before"]), float(e[f"{k}_after"])
        if b > 0 and a > 0:
            r *= b / a if inv else a / b
    return r


def build(out: Path, edits: Path, clean: Path | None, switches: Path, controls: Path, root: Path, covariates: Path | None):
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    E = pd.read_csv(edits); E["t_edit"] = pd.to_datetime(E.t_edit, utc=True)
    keep = set(l.strip() for l in open(clean) if l.strip()) if clean else None
    for _, e in E.iterrows():
        eid = f"{e.alias}_{e.t_edit:%m%d}"
        if keep is not None and eid not in keep:
            continue
        f = field_change(root, e.alias, e.t_edit)
        if f is None:
            continue
        ni = needs_index(e); dt = float(e.target_after) - float(e.target_before)
        direction = "more" if (ni > 1.0 or (ni == 1.0 and dt < 0)) else "less"
        rows.append(dict(event_id=eid, type="edit", alias=e.alias, day=f"{e.t_edit:%Y-%m-%d}", direction=direction,
                         needs_index=ni, d_target=dt, **f))
    S = pd.read_csv(switches); S["t_edit"] = pd.to_datetime(S.t_edit, utc=True)
    for _, s in S.iterrows():
        eid = f"s_{s.alias}_{s.t_edit:%m%d}"
        f = field_change(root, s.alias, s.t_edit)
        if f is None:
            continue
        rows.append(dict(event_id=eid, type="switch", alias=s.alias, day=f"{s.t_edit:%Y-%m-%d}",
                         direction="to_autobolus" if s.after == "bolus" else "to_temp", **f))
    ev = pd.DataFrame(rows)
    if covariates is not None:
        cv = pd.read_csv(covariates)[["event_id", "d_ice"]]
        ev = ev.merge(cv, on="event_id", how="left")
    ev.to_csv(out / "events.csv", index=False)
    K = pd.read_csv(controls); K["t_edit"] = pd.to_datetime(K.t_edit, utc=True); crow = []
    for _, c in K.iterrows():
        f = field_change(root, c.alias, c.t_edit)
        if f is not None:
            crow.append(dict(event_id=f"c_{c.alias}_{c.t_edit:%m%d}", alias=c.alias, day=f"{c.t_edit:%Y-%m-%d}", **f))
    pd.DataFrame(crow).to_csv(out / "controls.csv", index=False)
    print(f"{len(ev)} events ({(ev.type == 'edit').sum()} edits, {(ev.type == 'switch').sum()} switches), {len(crow)} controls -> {out}")


def _coef(x, y, d=None):
    X = np.c_[x, np.ones(len(x))] if d is None else np.c_[x, d, np.ones(len(x))]
    return np.linalg.lstsq(X, y, rcond=None)[0][0]


def _boot(D: pd.DataFrame, xcol: str, ycol: str, use_d: bool, n=2000, seed=1):
    """Person-cluster bootstrap 90% interval of the coefficient."""
    rng = np.random.default_rng(seed); people = D.alias.unique(); g = {p: D[D.alias == p] for p in people}; bs = []
    for _ in range(n):
        s = pd.concat([g[p] for p in rng.choice(people, len(people))])
        bs.append(_coef(s[xcol].values, s[ycol].values, s.d_ice.values if use_d else None))
    return np.percentile(bs, [5, 95])


def score(events: Path, preds: list[Path], kinds=("edit", "switch")):
    ev = pd.read_csv(events)
    noise = None
    cpath = events.parent / "controls.csv"
    if cpath.exists():
        noise = pd.read_csv(cpath)
    for p in preds:
        P = pd.read_csv(p); D = ev.merge(P, on="event_id", how="inner")
        for kind in kinds:
            K = D[D.type == kind]
            if not len(K):
                continue
            use_d = "d_ice" in K and K.d_ice.notna().all()
            print(f"\n== {p.name}  {kind}s: {len(K)} events, {K.alias.nunique()} people  (need-shift covariate {'on' if use_d else 'off'})")
            print(f"  {'metric':6s} {'coef':>6s} {'90% (person)':>16s} {'r':>6s} {'MAE':>6s} {'MAE none':>8s} {'pred SD':>8s} {'field SD':>8s} {'noise SD':>8s}")
            for m in METRICS:
                if f"pred_{m}" not in K:
                    continue
                Z = K.dropna(subset=[f"pred_{m}", f"field_d_{m}"] + (["d_ice"] if use_d else []))
                x, y = Z[f"pred_{m}"].values, Z[f"field_d_{m}"].values
                c = _coef(x, y, Z.d_ice.values if use_d else None); lo, hi = _boot(Z, f"pred_{m}", f"field_d_{m}", use_d)
                ns = noise[f"field_d_{m}"].std() if noise is not None and f"field_d_{m}" in noise else np.nan
                print(f"  {m:6s} {c:+6.2f} [{lo:+6.2f},{hi:+6.2f}] {np.corrcoef(x, y)[0, 1]:+6.2f} {np.abs(y - x).mean():6.2f} "
                      f"{np.abs(y).mean():8.2f} {x.std():8.2f} {y.std():8.2f} {ns:8.2f}")
            dirs = sorted(K.direction.unique())
            if len(dirs) == 2:
                hi = "more" if "more" in dirs else "to_autobolus"; lo_ = [d for d in dirs if d != hi][0]
                def contrast(Z, m):
                    a, b = Z[Z.direction == hi], Z[Z.direction == lo_]
                    den = a[f"pred_{m}"].mean() - b[f"pred_{m}"].mean()
                    return (a[f"field_d_{m}"].mean() - b[f"field_d_{m}"].mean()) / den if den else np.nan
                rng = np.random.default_rng(2); people = K.alias.unique(); grp = {q: K[K.alias == q] for q in people}
                cells = []
                for m in METRICS:
                    if f"pred_{m}" not in K:
                        continue
                    bs = [contrast(pd.concat([grp[q] for q in rng.choice(people, len(people))]), m) for _ in range(1000)]
                    lo, hi_ = np.nanpercentile(bs, [5, 95])
                    cells.append(f"{m} {contrast(K, m):+.2f} [{lo:+.2f},{hi_:+.2f}]")
                print(f"  direction contrast ({hi} - {lo_}, field / predicted; 1 = right-sized):")
                for i in range(0, len(cells), 4):
                    print("    " + "   ".join(cells[i:i + 4]))
            G = K.copy()
            if kind == "edit" and "needs_index" in G:
                big = np.abs(np.log(G.needs_index)) >= np.log(1.2)
                G["group"] = G.direction + np.where(big, " >=20%", " <20%")
            else:
                G["group"] = G.direction
            for m in LOWSIDE:
                if f"pred_{m}" in G:
                    print(f"  {m:5s} by group (pred / field ± se):  " + "  ".join(
                        f"{d} n{len(g)}: {g[f'pred_{m}'].mean():+.3f} / {g[f'field_d_{m}'].mean():+.3f} ± {g[f'field_d_{m}'].sem():.3f}"
                        for d, g in G.groupby("group")))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("out", type=Path)
    b.add_argument("--edits", type=Path, required=True); b.add_argument("--clean", type=Path)
    b.add_argument("--switches", type=Path, required=True); b.add_argument("--controls", type=Path, required=True)
    b.add_argument("--data-root", type=Path, default=DATA_ROOT); b.add_argument("--covariates", type=Path)
    s = sub.add_parser("score"); s.add_argument("events", type=Path); s.add_argument("preds", type=Path, nargs="+")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        build(a.out, a.edits, a.clean, a.switches, a.controls, a.data_root, a.covariates)
    else:
        score(a.events, a.preds)


if __name__ == "__main__":
    sys.exit(main())
