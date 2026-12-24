#!/usr/bin/env python3
"""Figures v01-v06 for the falls-and-reversals study. Reads runs/.../falls/
(written by falls.py and falls_claims.py). Run web_figs.py afterwards."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S   # noqa: E402

O = S.OUT / "falls"
FAM = {"Libre 3": "#3b6ea5", "Dexcom G7": "#c94a26", "Dexcom G6": "#158f64"}
OTHER = "#8a949e"
rng = np.random.default_rng(7)


def fam_color(s):
    return FAM.get(s, OTHER)


def strip(ax, groups, labels, colors, fmt="{:.1f}", unit=""):
    """One row per group: jittered dots, median tick, p10-p90 bar."""
    for i, (v, lab) in enumerate(zip(groups, labels)):
        v = np.asarray(v, float); v = v[np.isfinite(v)]
        y = i + rng.uniform(-0.28, 0.28, len(v))
        ax.scatter(v, y, s=13, color=colors[i], alpha=0.55, lw=0)
        m, lo, hi = np.median(v), *np.percentile(v, [10, 90])
        ax.plot([lo, hi], [i, i], color=S.INK, lw=1.4, solid_capstyle="butt")
        ax.plot([m, m], [i - 0.36, i + 0.36], color=S.INK, lw=2.2)
        ax.text(1.01, i, f"{fmt.format(m)}{unit}  ({fmt.format(lo)}–{fmt.format(hi)})",
                transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color=S.INK2)
    ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=9, color=S.INK)
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.grid(axis="y", visible=False)


def main():
    P = pd.read_csv(O / "person_full.csv")
    L = pd.read_pickle(O / "legs2.pkl")
    T = pd.read_pickle(O / "turns.pkl")
    Tp = T[T["trough"].isna()] if "trough" in T else T
    Tt = T[T["trough"] == True] if "trough" in T else T.iloc[:0]   # noqa: E712
    fams = ["Dexcom G7", "Dexcom G6", "Libre 3"]
    byf = lambda c: [P[c]] + [P.loc[P.sensor == f, c] for f in fams]
    labs = [f"everyone ({len(P)})"] + [f"{f} ({(P.sensor == f).sum()})" for f in fams]
    cols = [S.INK2] + [FAM[f] for f in fams]

    # v01 how often
    fig, ax = S.figure(1, 2, figsize=(13, 4.3))
    strip(ax[0], byf("fast_day"), labs, cols, "{:.1f}")
    ax[0].set_title("Fast falls per day (≥ 2 mg/dL/min held 15 min)", loc="left", fontsize=10.5, color=S.INK)
    ax[0].set_xlabel("falls per day", fontsize=9, color=S.INK2)
    strip(ax[1], [x * 7 for x in byf("vfast_day")], labs, cols, "{:.1f}")
    ax[1].set_title("Very fast falls per week (≥ 3 mg/dL/min held 15 min)", loc="left", fontsize=10.5, color=S.INK)
    ax[1].set_xlabel("falls per week", fontsize=9, color=S.INK2)
    S.title(fig, "How often people meet a fast fall",
            "One dot per person. Tick = median, bar = middle 80% of people; the same numbers are printed at right.")
    S.save(fig, "v01_fall_frequency", tight=dict(top=0.74, bottom=0.14, left=0.11, right=0.86, wspace=0.75), check=False)

    # v02 how fast: biggest drops by window
    fig, ax = S.figure(1, 2, figsize=(13, 4.6))
    g = [P.drop15_p999, P.drop30_p999, P.drop60_p999, P.drop15_max, P.drop30_max, P.drop60_max]
    strip(ax[0], g, ["15 min · 1-in-1000", "30 min · 1-in-1000", "60 min · 1-in-1000",
                     "15 min · largest seen", "30 min · largest seen", "60 min · largest seen"],
          ["#3b6ea5"] * 3 + ["#c94a26"] * 3, "{:.0f}")
    ax[0].set_xlabel("drop over the window, mg/dL", fontsize=9, color=S.INK2)
    ax[0].set_title("Each person's biggest drops", loc="left", fontsize=10.5, color=S.INK)
    x = np.array([1, 2, 3])
    for sign, col, lab in ((-1, "#c94a26", "falling"), (1, "#3b6ea5", "rising")):
        k = "fall" if sign < 0 else "rise"
        M = np.array([[P[f"share_{k}{i}"].quantile(q) * 100 for i in x] for q in (0.1, 0.5, 0.9)])
        ax[1].fill_between(x + (0.03 if sign > 0 else -0.03), M[0], M[2], color=col, alpha=0.15, lw=0)
        ax[1].plot(x, M[1], "-o", color=col, lw=2, ms=5, label=f"{lab} (median person)")
        for xi, m in zip(x, M[1]):
            ax[1].text(xi + 0.06, m * (1.25 if sign > 0 else 0.72), f"{m:.1f}%", fontsize=8.5, color=col)
    ax[1].set_yscale("log"); ax[1].set_xticks(x)
    ax[1].set_xticklabels(["≥ 1", "≥ 2", "≥ 3"]); ax[1].set_xlim(0.7, 3.5)
    ax[1].set_xlabel("15-minute rate, mg/dL per minute", fontsize=9, color=S.INK2)
    ax[1].set_ylabel("% of time", fontsize=9, color=S.INK2)
    ax[1].set_title("Share of time spent moving this fast", loc="left", fontsize=10.5, color=S.INK)
    ax[1].legend(frameon=False, fontsize=8.5, loc="lower left")
    S.title(fig, "How fast glucose falls",
            "Left: one dot per person. Right: median person, band = middle 80% of people. Rises are faster than falls at every speed.")
    S.save(fig, "v02_fall_speed", tight=dict(top=0.76, bottom=0.14, left=0.14, right=0.97, wspace=0.62), check=False)

    # v03 turnaround
    fig, ax = S.figure(1, 2, figsize=(13, 4.4))
    bins = np.arange(2.5, 127.5, 5)
    for c, col, lab in (("turn1", "#c94a26", "rising ≥ 1 → falling ≥ 1 mg/dL/min"),
                        ("turn2", "#7c4fe0", "rising ≥ 2 → falling ≥ 2 mg/dL/min")):
        v = Tp[c].dropna()
        h, _ = np.histogram(v, bins); cum = np.cumsum(h) / len(v) * 100
        ax[0].plot(bins[1:] - 2.5, cum, color=col, lw=2, label=f"{lab} (n = {len(v):,})")
    v = Tt.turn1.dropna(); h, _ = np.histogram(v, bins)
    ax[0].plot(bins[1:] - 2.5, np.cumsum(h) / len(v) * 100, color="#3b6ea5", lw=1.6, ls="--",
               label="the other way: falling ≥ 1 → rising ≥ 1")
    ax[0].set_xlabel("minutes from the last rising window to the first falling window", fontsize=9, color=S.INK2)
    ax[0].set_ylabel("% of turnarounds completed", fontsize=9, color=S.INK2)
    ax[0].set_xlim(5, 120); ax[0].set_ylim(0, 100); ax[0].legend(frameon=False, fontsize=8.5, loc="lower right")
    ax[0].set_title("How quickly a rise becomes a fall", loc="left", fontsize=10.5, color=S.INK)
    pm = Tp.groupby("alias").turn1.median(); P["tm"] = P.alias.map(pm)
    strip(ax[1], [P.tm] + [P.loc[P.sensor == f, "tm"] for f in fams], labs, cols, "{:.0f}", " min")
    ax[1].set_xlabel("each person's median turnaround (1 mg/dL/min each side), minutes", fontsize=9, color=S.INK2)
    ax[1].set_title("The typical turnaround, person by person", loc="left", fontsize=10.5, color=S.INK)
    S.title(fig, "From rising to falling",
            "Rates are 15-minute averages on a 5-minute clock, so 10–15 minutes is the shortest turnaround this can see.")
    S.save(fig, "v03_turnaround", tight=dict(top=0.76, bottom=0.15, left=0.07, right=0.87, wspace=0.55), check=False)

    # v04 how far
    fig, ax = S.figure(1, 2, figsize=(13, 4.5))
    edges = [0, 100, 140, 180, 250, 400]; names = ["< 100", "100–140", "140–180", "180–250", "> 250"]
    F2 = L[L.bg_at2.notna()].copy(); F2["b"] = pd.cut(F2.bg_at2, edges, labels=names)
    q = F2.groupby("b").rem_after2.quantile([0.1, 0.5, 0.9]).unstack()
    xs = np.arange(5)
    ax[0].bar(xs, q[0.9] - q[0.1], bottom=q[0.1], width=0.5, color="#c94a26", alpha=0.22, lw=0)
    ax[0].plot(xs, q[0.5], "o", color="#c94a26", ms=7)
    for xi, (lo, m, hi) in enumerate(q.to_numpy()):
        ax[0].text(xi + 0.3, m, f"{m:.0f}", va="center", fontsize=9, color=S.INK)
    ax[0].set_xticks(xs); ax[0].set_xticklabels(names)
    ax[0].set_xlabel("glucose at the moment the fall reaches 2 mg/dL/min", fontsize=9, color=S.INK2)
    ax[0].set_ylabel("further drop before it turns, mg/dL", fontsize=9, color=S.INK2)
    ax[0].set_title("How much further a fast fall goes", loc="left", fontsize=10.5, color=S.INK)
    tab = pd.read_csv(O / "ahead.csv")
    bl = ["70–100", "100–140", "140–180", "180–250", "> 250"]
    sl = ["steady or rising", "0.5–1", "1–2", "2–3", "≥ 3"]
    M = tab.pivot(index="s", columns="b", values="low70").loc[sl, bl].to_numpy() * 100
    im = ax[1].imshow(M, cmap="OrRd", vmin=0, vmax=65, aspect="auto")
    for i in range(5):
        for j in range(5):
            v = M[i, j]
            ax[1].text(j, i, f"{v:.0f}%" if v >= 9.5 else f"{v:.1f}%", ha="center", va="center",
                       fontsize=10, color="white" if v > 38 else S.INK)
    ax[1].set_xticks(range(5)); ax[1].set_xticklabels(bl); ax[1].set_yticks(range(5)); ax[1].set_yticklabels(sl)
    ax[1].grid(False)
    ax[1].set_xlabel("glucose now, mg/dL", fontsize=9, color=S.INK2)
    ax[1].set_ylabel("falling at, mg/dL per minute", fontsize=9, color=S.INK2)
    ax[1].set_title("Chance of being below 70 within the next hour", loc="left", fontsize=10.5, color=S.INK)
    S.title(fig, "How far a fall goes once it is fast",
            "Left: dot = median, bar = middle 80% of falls. Right: every reading in the record, by where glucose is and how fast it is falling.")
    S.save(fig, "v04_how_far", tight=dict(top=0.76, bottom=0.15, left=0.07, right=0.97, wspace=0.38), check=False)

    # v05 context + hour
    E = pd.read_csv(O / "exposure.csv").set_index("alias")
    L["c"] = L.ctx.map({"carb entry <=4h": 0, "manual bolus <=3h, no carbs": 1, "neither": 2})
    rates = []
    for c in range(3):
        k = L[L.fast & (L.c == c)].groupby("alias").size().reindex(E.index).fillna(0) / E[f"e{c}"].where(E[f"e{c}"] >= 3)
        rates.append(k.dropna())
    fig, ax = S.figure(1, 2, figsize=(13, 4.3))
    strip(ax[0], rates, ["within 4 h of a carb entry", "within 3 h of a manual bolus,\nno carbs", "neither"],
          ["#c94a26", "#7c4fe0", "#3b6ea5"], "{:.1f}")
    ax[0].set_xlabel("fast falls per day spent in that situation", fontsize=9, color=S.INK2); ax[0].set_xlim(0, 10)
    ax[0].set_title("Where fast falls start", loc="left", fontsize=10.5, color=S.INK)
    hh = np.load(O / "hourly.npy")
    m = np.nanmedian(hh, 1); lo, hi = np.nanpercentile(hh, [25, 75], axis=1)
    ax[1].fill_between(range(24), lo, hi, color="#c94a26", alpha=0.18, lw=0)
    ax[1].plot(range(24), m, "-o", color="#c94a26", lw=2, ms=4)
    ax[1].set_xticks(range(0, 24, 3)); ax[1].set_xlim(0, 23); ax[1].set_ylim(0)
    ax[1].set_xlabel("local hour the fall began (clock inferred, ± 2 h)", fontsize=9, color=S.INK2)
    ax[1].set_ylabel("fast falls per day at that hour's rate", fontsize=9, color=S.INK2)
    ax[1].set_title("By time of day", loc="left", fontsize=10.5, color=S.INK)
    S.title(fig, "When fast falls happen",
            "Left: one dot per person, rate per day actually spent in each situation. Right: median person, band = middle half.")
    S.save(fig, "v05_context", tight=dict(top=0.76, bottom=0.15, left=0.17, right=0.97, wspace=0.42), check=False)

    # v06 who
    A = pd.read_csv(S.OUT / "age.csv"); ac = [c for c in A.columns if "age" in c.lower()][0]
    P2 = P.merge(A[["alias", ac]], on="alias", how="left"); P2.loc[P2[ac] < 3, ac] = np.nan
    fig, ax = S.figure(1, 3, figsize=(13, 4.3))
    cc = [fam_color(s) for s in P2.sensor]
    ax[0].scatter(P2[ac], P2.fast_day, c=cc, s=16, alpha=0.7, lw=0)
    ax[0].set_xlabel("age, years", fontsize=9, color=S.INK2); ax[0].set_ylabel("fast falls per day", fontsize=9, color=S.INK2)
    ax[0].set_title("Younger people fall fast more often", loc="left", fontsize=10.5, color=S.INK)
    ax[1].scatter(P2.bg_cv, P2.fast_day, c=cc, s=16, alpha=0.7, lw=0)
    ax[1].set_xlabel("glucose variability (CV, %)", fontsize=9, color=S.INK2)
    ax[1].set_title("…and so do people with more variable glucose", loc="left", fontsize=10.5, color=S.INK)
    h = pd.read_csv(O / "halves.csv")
    hc = [fam_color(s) for s in h.sensor]
    ax[2].scatter(h.first_half, h.second_half, c=hc, s=16, alpha=0.7, lw=0)
    mx = max(h.first_half.max(), h.second_half.max()); ax[2].plot([0, mx], [0, mx], color=S.MUTED, lw=1, ls="--")
    ax[2].set_xlabel("fast falls per day, first half of record", fontsize=9, color=S.INK2)
    ax[2].set_ylabel("second half", fontsize=9, color=S.INK2)
    ax[2].set_title("A person's rate is their own", loc="left", fontsize=10.5, color=S.INK)
    for f, c in FAM.items():
        ax[0].scatter([], [], c=c, s=22, label=f)
    ax[0].scatter([], [], c=OTHER, s=22, label="other / unlabelled")
    ax[0].legend(frameon=False, fontsize=8, loc="upper right")
    S.title(fig, "Who falls fast", "One dot per person, colored by sensor.")
    S.save(fig, "v06_who", tight=dict(top=0.78, bottom=0.15, left=0.06, right=0.98, wspace=0.26), check=False)


if __name__ == "__main__":
    main()
