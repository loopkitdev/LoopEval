#!/usr/bin/env python3
"""Item 3 models that a counterfactual engine can evaluate on a candidate's own state ("mech").

In field data insulin is endogenous: Loop delivers more when it sees a rise coming, so the
delivered-insulin memory (ins*, m_need12/24) predicts rises as much as it causes falls. A model
fed a candidate's different insulin through those features would answer with the field's
confounding. The mech variants drop every delivered-insulin feature: insulin reaches them only
through Loop's forecast deltas (lf_*), which the engine recomputes from the candidate's own IOB,
mechanistically. Monotone constraints keep the direction right:
  - the 4-h-min bound rises with Loop's predicted change (lf_dch60, lf_dch120, lf_dmin);
  - P(no rise) falls as Loop's predicted change rises (lf_dch60, lf_dch120, lf_dmax).

Same folds as predict_emit.py (folds.csv). For each fold, out of fold, it reports
E vs E-mech and X vs X-mech on bound coverage/width and no-rise share/precision, and det vs
det-mech detection AUC.
Export: per_decision/mech_models/fold<k>.json -- every tree (feature index, threshold, children,
missing-goes-left, leaf value), baselines, links, conformal shifts, feature lists -- plus
reference vectors (inputs and expected outputs, 1,000 per model) to verify an evaluator.
Run:  OMP_NUM_THREADS=8 nice -n 10 python3 predict_mech.py
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier as HC
from sklearn.ensemble import HistGradientBoostingRegressor as H
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predict_detect as PD                                  # noqa: E402
import predict_emit as PE                                    # noqa: E402
import predict_v2 as V                                       # noqa: E402

OUT = PE.OUT / "mech_models"
INS = {"ins30", "ins60", "ins120", "ins240", "ins_last30", "ins180", "m_need12", "m_need24"}
UP_LB = {"lf_dch60", "lf_dch120", "lf_dmin"}
DOWN_NR = {"lf_dch60", "lf_dch120", "lf_dmax"}
GB = dict(max_iter=300, learning_rate=0.08, max_leaf_nodes=63)


def cst(cols, up=(), down=()):
    return [1 if c in up else -1 if c in down else 0 for c in cols]


def export(m, cols, link, shift=0.0) -> dict:
    trees = []
    for it in m._predictors:
        nd = it[0].nodes
        trees.append({"feature": nd["feature_idx"].tolist(), "threshold": nd["num_threshold"].tolist(),
                      "left": nd["left"].tolist(), "right": nd["right"].tolist(),
                      "missing_left": nd["missing_go_to_left"].astype(int).tolist(),
                      "leaf": nd["is_leaf"].astype(int).tolist(), "value": nd["value"].tolist()})
    return {"features": cols, "baseline": float(np.ravel(m._baseline_prediction)[0]), "link": link,
            "shift": shift, "trees": trees,
            "rule": "raw = baseline + sum(tree(x)); tree: at node n, if leaf -> value; x[f] NaN -> left iff missing_left; "
                    "x[f] <= threshold -> left else right. identity: out = raw - shift; logistic: out = 1/(1+exp(-raw))"}


def evaluate(e: dict, X: np.ndarray) -> np.ndarray:
    raw = np.full(len(X), e["baseline"])
    for t in e["trees"]:
        for r in range(len(X)):
            n = 0
            while not t["leaf"][n]:
                v = X[r, t["feature"][n]]
                go_left = t["missing_left"][n] if np.isnan(v) else v <= t["threshold"][n]
                n = t["left"][n] if go_left else t["right"][n]
            raw[r] += t["value"][n]
    return raw - e["shift"] if e["link"] == "identity" else 1 / (1 + np.exp(-raw))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    fold = pd.read_csv(PE.OUT / "folds.csv").set_index("alias").fold.to_dict()
    t = PE.training_frame()
    t = t[t.alias.isin(fold)].reset_index(drop=True)
    ppl = sorted(t.alias.unique())
    with ProcessPoolExecutor(8) as ex:
        evs = {e["alias"]: e for e in ex.map(V.person_events, ppl, chunksize=4)}
        det = [r for r in ex.map(PD.person, sorted(fold), chunksize=4) if r is not None]
    V.add_context(t, evs)
    EV, EXP = V.finish(t)
    D = pd.concat([r[0] for r in det], ignore_index=True)
    t["fold"] = t.alias.map(fold); D["fold"] = D.alias.map(fold)
    VAR = {"E": EV, "X": EV + EXP,
           "Emech": [c for c in EV if c not in INS], "Xmech": [c for c in EV + EXP if c not in INS]}
    DV = {"det": PE.DET_X, "detmech": [c for c in PE.DET_X if c not in INS]}
    rng = np.random.default_rng(0)
    rows, R = [], {}
    for k in range(3):
        trp = sorted(p for p in ppl if fold[p] != k)
        calp = set(rng.choice(trp, len(trp) // 5, replace=False))
        tr_all = t[t.fold != k]
        tr = tr_all[~tr_all.alias.isin(calp)]; cal = tr_all[tr_all.alias.isin(calp)]; te = t[t.fold == k]
        trs = tr.sample(min(V.MAXN, len(tr)), random_state=k)
        okm, okc, okt = trs.mn240.notna(), cal.mn240.notna(), te.mn240.notna()
        okr, okrt = trs.mx120.notna(), te.mx120.notna()
        J = {}
        for nm, cols in VAR.items():
            mech = nm.endswith("mech")
            q = H(loss="quantile", quantile=0.1, monotonic_cst=cst(cols, up=UP_LB) if mech else None, **GB).fit(
                trs.loc[okm, cols], trs.loc[okm, "mn240"])
            shift = float(np.quantile(q.predict(cal.loc[okc, cols]) - cal.mn240[okc].to_numpy(), 0.9))
            lb = q.predict(te.loc[okt, cols]) - shift
            c = HC(monotonic_cst=cst(cols, down=DOWN_NR) if mech else None, **GB).fit(
                trs.loc[okr, cols], (trs.mx120[okr] < 30).astype(int))
            p = c.predict_proba(te.loc[okrt, cols])[:, 1]
            y = (te.mx120[okrt] < 30).to_numpy()
            rows.append({"fold": k, "model": nm,
                         "lb_coverage": float((te.mn240[okt].to_numpy() >= lb).mean()), "lb_depth": float(-lb.mean()),
                         "nr_share_ge0.9": float((p >= 0.9).mean()), "nr_right_ge0.9": float(y[p >= 0.9].mean()) if (p >= 0.9).any() else None,
                         "nr_brier": float(((p - y) ** 2).mean())})
            if mech:
                J[f"lb_{nm}"] = export(q, cols, "identity", shift)
                J[f"nr_{nm}"] = export(c, cols, "logistic")
                for key, mdl, link in ((f"lb_{nm}", q, "identity"), (f"nr_{nm}", c, "logistic")):
                    smp = te.loc[okt, cols].sample(1000, random_state=k)
                    exp = (mdl.predict(smp) - shift) if link == "identity" else mdl.predict_proba(smp)[:, 1]
                    got = evaluate(J[key], smp.to_numpy(float))
                    assert np.allclose(got, exp, atol=1e-6), (key, np.abs(got - exp).max())
                    J[key]["reference"] = {"inputs": np.where(np.isnan(smp.to_numpy(float)), None, smp.to_numpy(float)).tolist(),
                                           "outputs": exp.tolist()}
        dtr = D[D.fold != k].sample(min(500_000, (D.fold != k).sum()), random_state=k); dte = D[D.fold == k]
        for nm, cols in DV.items():
            c = HC(max_iter=300, learning_rate=0.05, max_leaf_nodes=31).fit(dtr[cols], dtr.real)
            rows.append({"fold": k, "model": nm, "det_auc": float(roc_auc_score(dte.real, c.predict_proba(dte[cols])[:, 1]))})
            if nm == "detmech":
                J[nm] = export(c, cols, "logistic")
                smp = dte[cols].sample(1000, random_state=k)
                exp = c.predict_proba(smp)[:, 1]
                assert np.allclose(evaluate(J[nm], smp.to_numpy(float)), exp, atol=1e-6), nm
                J[nm]["reference"] = {"inputs": np.where(np.isnan(smp.to_numpy(float)), None, smp.to_numpy(float)).tolist(),
                                      "outputs": exp.tolist()}
        (OUT / f"fold{k}.json").write_text(json.dumps(J))
        print(f"fold {k} done", flush=True)
    S = pd.DataFrame(rows).groupby("model").mean(numeric_only=True).drop(columns="fold").round(3)
    S.to_csv(OUT / "compare.csv")
    print(S.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
