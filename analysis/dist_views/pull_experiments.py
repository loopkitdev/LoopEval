#!/usr/bin/env python3
"""Census of Loop's algorithm experiments in the field (gr2 = Guard + Runway, slow RC, ...).

Loop next-dev records the experiments in effect on every dosingDecision; TidepoolService uploads them as
payload.algorithmExperiments ([{identifier, parameters}]). One bounded scan: dosingDecision rows since
LO, grouped by user x experiment list x app version (origin.version), with first/last time and count.

Ids stay in memory except in ~/.loop-eval/fieldexp/alias_map.json (local, never committed), which maps
the users who ran any experiment to aliases g001...; uid_fingerprint = sha256(id)[:12] links them to
existing exports. Outputs (aliases only): ~/.loop-eval/fieldexp/census.csv
Run:  python3 pull_experiments.py
"""
import hashlib
import json
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from loopeval_analysis.tidepool.conn import query  # noqa: E402

TBL = os.environ.get("TIDEPOOL_TABLE") or "prod.default.device_data"
# Tidepool stores `time` two ways and reading only the $numberLong form gives the
# other a NULL time, which then fails every window filter silently. Use the ETL's
# one definition rather than a local copy (eda lesson 78).
from loopeval_analysis.tidepool.etl import T_MS as T  # noqa: E402
LO = int(pd.Timestamp("2026-10-01", tz="UTC").timestamp() * 1000)
OUT = Path(os.environ.get("LOOPEVAL_HOME", Path.home() / ".loop-eval")) / "fieldexp"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = query(f"""
      SELECT _userId,
             COALESCE(get_json_object(CAST(payload AS STRING), '$.algorithmExperiments'), '') AS exps,
             COALESCE(get_json_object(CAST(origin AS STRING), '$.name'), '') AS app,
             COALESCE(get_json_object(CAST(origin AS STRING), '$.version'), '') AS version,
             COUNT(*) AS n, MIN({T}) AS t_min, MAX({T}) AS t_max
      FROM {TBL}
      WHERE type = 'dosingDecision' AND {T} >= {LO}
      GROUP BY 1, 2, 3, 4""")
    for c in ("n", "t_min", "t_max"):
        d[c] = pd.to_numeric(d[c])
    users = d._userId.unique()
    exp_users = sorted(d.loc[d.exps.str.len() > 2, "_userId"].unique(),
                       key=lambda u: hashlib.sha256(u.encode()).hexdigest())
    # research's tester names are these aliases: keep existing ones, append new users after them
    mp = OUT / "alias_map.json"
    amap = json.loads(mp.read_text()) if mp.exists() else {}
    known = set(amap.values())
    for u in exp_users:
        if u not in known:
            amap[f"g{len(amap) + 1:03d}"] = u
    mp.write_text(json.dumps(amap))
    rev = {u: a for a, u in amap.items()}
    fp = {u: hashlib.sha256(u.encode()).hexdigest()[:12] for u in exp_users}
    print(f"dosingDecision users since 2026-10-01: {len(users)}; with any experiment: {len(exp_users)}")
    e = d[d._userId.isin(exp_users)].copy()
    e["alias"] = e._userId.map(rev)
    e["uid_fingerprint"] = e._userId.map(fp)
    e = e.drop(columns="_userId")
    for c in ("t_min", "t_max"):
        e[c] = pd.to_datetime(e[c], unit="ms", utc=True)
    e.sort_values(["alias", "t_min"]).to_csv(OUT / "census.csv", index=False)
    # aggregate-only version census over all users (no ids)
    v = d.groupby(["app", "version"]).agg(users=("_userId", "nunique"), n=("n", "sum"),
                                          t_max=("t_max", "max")).reset_index()
    v["t_max"] = pd.to_datetime(v.t_max, unit="ms", utc=True)
    v.sort_values("users", ascending=False).to_csv(OUT / "versions_all.csv", index=False)
    print("snapshot latest dosingDecision:", pd.to_datetime(d.t_max.max(), unit="ms", utc=True))
    print(e.groupby("exps").alias.nunique().sort_values(ascending=False).head(30).to_string())


if __name__ == "__main__":
    main()
