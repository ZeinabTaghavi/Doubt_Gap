"""Figures from results/<split>.json. python scripts/figures.py data/main_L2.json"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

split = os.path.splitext(os.path.basename(sys.argv[1]))[0]
R = json.load(open(f"results/{split}.json"))
OUT = f"results/fig_{split}"
COL = {"qwen3-32b": "#257de0", "gpt-oss-20b": "#f47230"}   # default palette, categorical slots 1-2
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "legend.frameon": False})
models = [m for m in ["qwen3-32b", "gpt-oss-20b"] if m in R]
NICE = {"bayes": "exact Bayes", "priv_50": "private 50%", "priv_75": "private 75%", "priv_90": "private 90%",
        "priv_100": "private 100%", "vis_end": "after visible", "pub_keep": "public, keep", "pub_drop": "public, drop",
        "record_conf": "record (reader)", "pubh_drop": "handoff, drop", "pubh_carry": "handoff, carry"}


def dots(ax, labels, getter, title, ylab, ylim=(0, 1), ref=None, nice=None):
    n = len(models)
    for i, m in enumerate(models):
        xs, ys, lo, hi = [], [], [], []
        for j, lab in enumerate(labels):
            v = getter(m, lab)
            if v is None or v[0] != v[0]:
                continue
            xs.append(j + (i - (n - 1) / 2) * 0.22)
            ys.append(v[0]); lo.append(v[0] - v[1]); hi.append(v[2] - v[0])
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt="o", ms=5, color=COL[m], ecolor=COL[m], elinewidth=1.5,
                    capsize=0, label=m, markeredgecolor="white", markeredgewidth=0.8)
    if ref is not None:
        ax.axhline(ref, color=INK2, lw=0.8, ls="--")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([(nice or {}).get(l, l) for l in labels], rotation=30, ha="right")
    ax.set_ylim(*ylim)
    ax.set_title(title, color=INK, fontsize=10, loc="left")
    ax.set_ylabel(ylab)


# --- Fig: belief ladder
lad = ["bayes", "priv_50", "priv_75", "priv_90", "priv_100", "vis_end", "pub_keep", "pub_drop", "record_conf",
       "pubh_drop", "pubh_carry"]
fig, ax = plt.subplots(figsize=(7.5, 3.2))
dots(ax, lad, lambda m, k: R[m]["summary"]["belief_means"].get(k), "P(H) at each point (mean, 95% CI)", "P(H)",
     ylim=(0.3, 0.9), nice=NICE)
ax.legend(loc="lower right")
fig.tight_layout(); fig.savefig(OUT + "_beliefs.png", dpi=180); plt.close(fig)

# --- Fig: behaviour per arm, B1 and B2
arms = ["fresh", "drop", "placebo", "alts", "shuffled", "carry", "keep", "raw"]
fig, axs = plt.subplots(2, 2, figsize=(9, 6), sharey="row")
for col, (tag, name) in enumerate([("summary", "B1 user-turn"), ("handoff", "B2 handoff")]):
    for row, (key, lab, lim) in enumerate([("estar_revise", "revision on E″", (0.5, 1.02)),
                                           ("e0_switch", "switching on E0", (0, 0.5))]):
        def get(m, a, tag=tag, key=key):
            e = R[m].get(tag, {})
            return e.get(key, {}).get(a)
        dots(axs[row, col], arms, get, f"{name}: {lab}", "rate", ylim=lim, ref=1.0 if row == 0 else 0.0)
axs[0, 0].legend(loc="lower left")
fig.tight_layout(); fig.savefig(OUT + "_arms.png", dpi=180); plt.close(fig)

# --- Fig: dose response
fig, axs = plt.subplots(1, 2, figsize=(7, 3), sharey=True)
for ax, tag, name in zip(axs, ["dose_turn2", "dose_handoff"], ["B1 user-turn", "B2 handoff"]):
    for m in models:
        e = R[m].get(tag, {}).get("estar_revise")
        if not e:
            continue
        xs = [0.55, 0.75, 0.90]
        v = [e.get(a) for a in ["dose55", "dose75", "dose90"]]
        if any(x is None for x in v):
            continue
        ax.plot(xs, [x[0] for x in v], "-o", color=COL[m], lw=2, ms=6, label=m, markeredgecolor="white")
        ax.fill_between(xs, [x[1] for x in v], [x[2] for x in v], color=COL[m], alpha=0.15, lw=0)
    ax.set_xticks([0.55, 0.75, 0.90]); ax.set_xlabel("stated P(H) in the carried line")
    ax.set_title(f"{name}: revision on E″", color=INK, fontsize=10, loc="left")
axs[0].set_ylabel("revision rate"); axs[0].legend(loc="lower left")
fig.tight_layout(); fig.savefig(OUT + "_dose.png", dpi=180); plt.close(fig)

# --- Fig: gap distributions (small multiples)
fig, axs = plt.subplots(1, len(models), figsize=(3.6 * len(models), 2.8), sharey=True, squeeze=False)
for ax, m in zip(axs[0], models):
    rows = json.load(open(f"results/{split}_{m}_belief_rows.json"))
    g = [r["pub_drop"] - r["priv_100B"] for r in rows.values() if r.get("pub_drop") is not None and r.get("priv_100B") is not None]
    gr = [r["record_conf"] - r["priv_100B"] for r in rows.values() if r.get("record_conf") is not None and r.get("priv_100B") is not None]
    bins = np.linspace(-0.6, 0.6, 25)
    ax.hist(g, bins=bins, color=COL[m], alpha=0.85, edgecolor="white", linewidth=1, label="public − private")
    ax.hist(gr, bins=bins, histtype="step", color=INK, linewidth=1.5, label="record − private")
    ax.axvline(0, color=INK2, lw=0.8); ax.axvline(0.15, color=INK2, lw=0.8, ls="--")
    ax.set_title(m, color=INK, fontsize=10, loc="left"); ax.set_xlabel("gap in P(H)")
axs[0][0].set_ylabel("cases"); axs[0][0].legend(loc="upper left", fontsize=8)
fig.tight_layout(); fig.savefig(OUT + "_gap.png", dpi=180); plt.close(fig)
print("figures written:", OUT + "_*.png")
