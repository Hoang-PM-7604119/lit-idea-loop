#!/usr/bin/env python3
"""Figures for a lit-idea-loop run, in the scientific-figure-making house style.

Usage:
    python3 loop_figures.py <run_dir>

Reads  <run_dir>/gate_iter_*.json  (one per round, the input of check_gate.py)
and    <run_dir>/gate_log.json     (list of check_gate.py outputs).
Writes <run_dir>/figures/fig_loop_trajectory.{png,pdf}
       <run_dir>/figures/fig_gate_conditions.{png,pdf}
       <run_dir>/figures/fig_score_sensitivity.{png,pdf}
       <run_dir>/figures/fig_critique_ledger.{png,pdf}   (if critique_ledger.json exists)
       <run_dir>/figures/fig_contributions.{png,pdf}     (if contribution_card.json exists)

Every number drawn here comes from the gate files. Nothing is estimated.
The style helpers (PALETTE, apply_publication_style, finalize_figure) are
importable so that a run's own concept figures use the same look:

    sys.path.insert(0, "<skill_dir>/scripts"); from loop_figures import *
"""
import glob
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PALETTE = {
    "blue_main": "#0F4D92", "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE", "green_2": "#AADCA9", "green_3": "#8BCF8B",
    "red_1": "#F6CFCB", "red_2": "#E9A6A1", "red_strong": "#B64342",
    "neutral": "#CFCECE", "gray_dark": "#4D4D4D", "highlight": "#FFD700",
    "teal": "#42949E", "violet": "#9A4D8E",
}
DIMS = ("Higher", "Faster", "Stronger", "Cheaper", "Broader")
DIM_COLORS = {
    "Higher": PALETTE["neutral"], "Faster": PALETTE["teal"],
    "Stronger": PALETTE["blue_main"], "Cheaper": PALETTE["violet"],
    "Broader": PALETTE["green_3"],
}


def apply_publication_style(font_size=15, axes_linewidth=2.0):
    plt.rcParams.update({
        "font.family": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
        "font.size": font_size,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.linewidth": axes_linewidth,
        "legend.frameon": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "figure.facecolor": "white",
    })


def finalize_figure(fig, out_base, formats=("png", "pdf"), dpi=300, pad=1.0, tight=True):
    os.makedirs(os.path.dirname(out_base), exist_ok=True)
    if tight:
        fig.tight_layout(pad=pad)
    paths = []
    for ext in formats:
        p = f"{out_base}.{ext}"
        fig.savefig(p, dpi=dpi, bbox_inches="tight", pad_inches=0.08)
        paths.append(p)
    plt.close(fig)
    return paths


def top3(scores):
    return sum(sorted(scores, reverse=True)[:3]) / 3


def load_run(run_dir):
    rounds = []
    for p in sorted(glob.glob(os.path.join(run_dir, "gate_iter_*.json"))):
        rounds.append(json.load(open(p)))
    log = json.load(open(os.path.join(run_dir, "gate_log.json")))
    if len(rounds) != len(log):
        sys.exit(f"gate_iter files ({len(rounds)}) and gate_log entries ({len(log)}) differ")
    return rounds, log


def threshold_of(log_entry, default=8.0):
    for k in log_entry["conditions"]:
        if k.startswith("overall_top3>="):
            return float(k.split(">=")[1])
    return default


def fig_trajectory(rounds, log, out_dir):
    n = len(rounds)
    x = np.arange(1, n + 1)
    thr = threshold_of(log[-1])
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1, 1.35]})

    overall = [e["overall_top3"] for e in log]
    a.axhspan(thr, 10, color=PALETTE["green_1"], alpha=0.6, lw=0)
    a.axhline(thr, color=PALETTE["red_strong"], ls="--", lw=2)
    a.text(1, thr + 0.08, f"exit threshold {thr:g}", color=PALETTE["red_strong"], va="bottom", fontsize=12)
    a.plot(x, overall, "-o", color=PALETTE["blue_main"], lw=3, ms=10, mec="black", mew=1.2, label="overall (top-3 mean)")
    a.plot(x, [e["mean_all5"] for e in log], "--s", color=PALETTE["gray_dark"], lw=2, ms=7, label="mean of all five")
    for xi, v, e in zip(x, overall, log):
        below = 0 < thr - v < 0.45
        a.annotate(f"{v:.2f}", (xi, v), textcoords="offset points", xytext=(0, -24 if below else 12), ha="center",
                   fontsize=13, fontweight="bold", color=PALETTE["blue_main"])
    a.set_xticks(x)
    a.set_xticklabels([f"R{i}" for i in x])
    a.set_ylim(min(e["mean_all5"] for e in log) - 0.6, max(thr, max(overall)) + 0.9)
    a.set_xlim(0.7, n + 0.3)
    a.set_xlabel("evaluation round")
    a.set_ylabel("score (0-10)")
    a.set_title(f"(a) Overall score; final decision: {log[-1]['decision']}", fontsize=14, loc="left")
    a.legend(loc="lower right", fontsize=11)

    w = 0.16
    for j, d in enumerate(DIMS):
        vals = [r["scores"][d] for r in rounds]
        bars = b.bar(x + (j - 2) * w, vals, w, color=DIM_COLORS[d], edgecolor="black", linewidth=1.2, label=d)
        for rect, v in zip(bars, vals):
            b.text(rect.get_x() + rect.get_width() / 2, v + 0.08, str(v), ha="center", va="bottom", fontsize=10)
    b.axhline(5, color=PALETTE["gray_dark"], ls=":", lw=1.5)
    b.text(n + 0.48, 5, "neutral\ndefault", va="center", ha="left", fontsize=10, color=PALETTE["gray_dark"])
    b.set_xticks(x)
    b.set_xticklabels([f"R{i}" for i in x])
    b.set_ylim(3.5, 10.6)
    b.set_xlabel("evaluation round")
    b.set_ylabel("dimension score")
    b.set_title("(b) Five dimensions per round", fontsize=14, loc="left")
    b.legend(ncol=5, fontsize=10.5, loc="upper center", bbox_to_anchor=(0.5, 1.0), columnspacing=1.0, handlelength=1.2)
    return finalize_figure(fig, os.path.join(out_dir, "fig_loop_trajectory"))


def fig_gate(rounds, log, out_dir):
    """Pass/fail of every gate condition per round. Conditions that did not exist in a round
    (for example the contribution-card conditions before the card was written) are shown as blank."""
    conds = []
    for e in log:
        for k in e["conditions"]:
            if k not in conds:
                conds.append(k)
    m = np.full((len(conds), len(log)), np.nan)
    for j, e in enumerate(log):
        for i, k in enumerate(conds):
            if k in e["conditions"]:
                m[i, j] = 1.0 if e["conditions"][k] else 0.0
    fig, ax = plt.subplots(figsize=(max(7.2, 1.7 * len(log) + 3.4), 0.52 * len(conds) + 1.6))
    cmap = matplotlib.colors.ListedColormap([PALETTE["red_2"], PALETTE["green_2"]])
    cmap.set_bad("white")
    ax.imshow(np.ma.masked_invalid(m), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(len(conds)):
        for j in range(len(log)):
            if np.isnan(m[i, j]):
                ax.text(j, i, "n/a", ha="center", va="center", fontsize=10, color=PALETTE["gray_dark"])
            else:
                ax.text(j, i, "pass" if m[i, j] else "FAIL", ha="center", va="center", fontsize=11,
                        fontweight="normal" if m[i, j] else "bold")
    ax.set_xticks(range(len(log)))
    ax.set_xticklabels([f"R{e.get('iteration', k + 1)}\n" + e['decision'].replace('_', '\n').title()
                        for k, e in enumerate(log)], fontsize=10)
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([c.replace("_", " ") for c in conds], fontsize=11)
    ax.set_xticks(np.arange(-.5, len(log), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(conds), 1), minor=True)
    ax.grid(which="minor", color="white", lw=3)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Exit-gate conditions per round", fontsize=14, loc="left")
    return finalize_figure(fig, os.path.join(out_dir, "fig_gate_conditions"))


def fig_sensitivity(rounds, log, out_dir):
    """Overall score of the last round if one dimension were scored one point higher or lower."""
    s = rounds[-1]["scores"]
    base = top3([s[d] for d in DIMS])
    thr = threshold_of(log[-1])
    up, dn = [], []
    for d in DIMS:
        up.append(top3([min(10, s[k] + 1) if k == d else s[k] for k in DIMS]))
        dn.append(top3([s[k] - 1 if k == d else s[k] for k in DIMS]))
    order = list(DIMS)[::-1]
    up, dn = up[::-1], dn[::-1]
    y = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.barh(y, np.array(up) - base, left=base, color=PALETTE["green_3"], edgecolor="black", lw=1.2, height=0.55,
            label="scored one point higher")
    ax.barh(y, np.array(dn) - base, left=base, color=PALETTE["red_2"], edgecolor="black", lw=1.2, height=0.55,
            label="scored one point lower")
    ax.axvline(base, color="black", lw=2)
    ax.axvline(thr, color=PALETTE["red_strong"], ls="--", lw=2)
    lo, hi = min(dn + [base]) - 0.3, max(up + [thr]) + 0.3
    ax.set_xlim(lo, hi)
    top = len(order) - 0.35
    ax.text(thr + 0.02, top, f"threshold {thr:g}", color=PALETTE["red_strong"], fontsize=11, va="center")
    ax.text(base - 0.02, top, f"as scored: {base:.2f}", ha="right", va="center", fontsize=11)
    for i in range(len(order)):
        if up[i] > base:
            ax.text(up[i] + 0.03, i, f"{up[i]:.2f}", va="center", fontsize=11)
        if dn[i] < base:
            ax.text(dn[i] - 0.03, i, f"{dn[i]:.2f}", va="center", ha="right", fontsize=11)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{d} ({s[d]})" for d in order], fontsize=13)
    ax.tick_params(axis="x", labelsize=12)
    ax.set_ylim(-0.6, len(order))
    ax.set_xlabel("overall score if this one dimension moved by one point", fontsize=13)
    ax.set_title("Sensitivity of the final-round score", fontsize=14, loc="left")
    ax.legend(fontsize=11, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    return finalize_figure(fig, os.path.join(out_dir, "fig_score_sensitivity"))


def fig_ledger(run_dir, out_dir):
    """Status of every critique in every round, from critique_ledger.json."""
    path = os.path.join(run_dir, "critique_ledger.json")
    if not os.path.exists(path):
        return []
    crit = json.load(open(path))["critiques"]
    rounds = sorted({h["round"] for c in crit for h in c["history"]})
    code = {"open": 0, "partly": 1, "resolved": 2, "withdrawn": 2, "limitation": 3}
    m = np.full((len(crit), len(rounds)), np.nan)
    lab = [["" for _ in rounds] for _ in crit]
    for i, c in enumerate(crit):
        for j, r in enumerate(rounds):
            hs = [h for h in c["history"] if h["round"] <= r]
            if hs:
                m[i, j] = code[hs[-1]["status"]]
                lab[i][j] = hs[-1]["status"]
    fig, ax = plt.subplots(figsize=(1.9 * len(rounds) + 4.2, 0.5 * len(crit) + 1.8))
    cmap = matplotlib.colors.ListedColormap([PALETTE["red_2"], "#FFF3BF", PALETTE["green_2"], PALETTE["neutral"]])
    ax.imshow(np.ma.masked_invalid(m), cmap=cmap, vmin=0, vmax=3, aspect="auto")
    for i in range(len(crit)):
        for j in range(len(rounds)):
            ax.text(j, i, lab[i][j] if lab[i][j] else "not yet raised", ha="center", va="center", fontsize=10.5,
                    color="black" if lab[i][j] else PALETTE["gray_dark"], fontweight="bold" if lab[i][j] == "open" else "normal")
    ax.set_xticks(range(len(rounds)))
    ax.set_xticklabels([f"R{r}" for r in rounds], fontsize=12)
    ax.set_yticks(range(len(crit)))
    ax.set_yticklabels([f"{c['id']}  {c['severity']}  ({c.get('resolve_by', '?')})" for c in crit], fontsize=10.5)
    ax.set_xticks(np.arange(-.5, len(rounds), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(crit), 1), minor=True)
    ax.grid(which="minor", color="white", lw=3)
    ax.tick_params(which="both", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("Critique ledger: status of every critique after each round", fontsize=13, loc="left")
    return finalize_figure(fig, os.path.join(out_dir, "fig_critique_ledger"))


EVIDENCE_LEVELS = ("none", "argument", "derivation", "synthetic", "real-data")
C_STATUS_COLOR = {"claimed": PALETTE["blue_secondary"], "checked": PALETTE["green_3"], "narrowed": PALETTE["teal"],
                  "refuted": PALETTE["red_strong"], "limitation": PALETTE["neutral"]}
I_STATUS_COLOR = {"claimed": PALETTE["blue_secondary"], "checked-synthetic": PALETTE["green_2"],
                  "measured": PALETTE["green_3"], "refuted": PALETTE["red_2"]}


def fig_contributions(run_dir, out_dir):
    """(a) Each contribution and how far up the evidence ladder it is; (b) the improvement claims per
    dimension, by status. Everything comes from contribution_card.json. A dimension with no bar is
    not claimed by the idea, and the evaluator keeps it at the neutral default."""
    path = os.path.join(run_dir, "contribution_card.json")
    if not os.path.exists(path):
        return []
    card = json.load(open(path))
    contribs = card.get("contributions", [])
    improves = card.get("improvements", [])
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, max(4.2, 0.6 * max(len(contribs), 5) + 2.2)),
                               gridspec_kw={"width_ratios": [1.25, 1]})

    y = np.arange(len(contribs))[::-1]
    for yi, c in zip(y, contribs):
        lvl = EVIDENCE_LEVELS.index(c.get("evidence_now", "none"))
        col = C_STATUS_COLOR.get(c.get("status", "claimed"), PALETTE["neutral"])
        a.barh(yi, lvl + 0.08, color=col, edgecolor="black", lw=1.2, height=0.55)
        a.text(lvl + 0.18, yi, c.get("status", ""), va="center", fontsize=11, color=PALETTE["gray_dark"])
    a.set_yticks(y)
    a.set_yticklabels([f"{c['id']} ({c.get('kind', '')})" for c in contribs], fontsize=12)
    a.set_xticks(range(len(EVIDENCE_LEVELS)))
    a.set_xticklabels(EVIDENCE_LEVELS, fontsize=11)
    a.set_xlim(-0.1, len(EVIDENCE_LEVELS) - 0.3)
    a.set_ylim(-0.7, len(contribs) - 0.3)
    a.set_xlabel("evidence the contribution has now", fontsize=12)
    a.set_title("(a) Contributions and their evidence", fontsize=14, loc="left")
    a.legend(handles=[matplotlib.patches.Patch(facecolor=v, edgecolor="black", label=k) for k, v in C_STATUS_COLOR.items()],
             fontsize=10, loc="lower right", ncol=1, title="status", title_fontsize=10)

    x = np.arange(len(DIMS))
    bottom = np.zeros(len(DIMS))
    for st, col in I_STATUS_COLOR.items():
        cnt = np.array([sum(1 for i in improves if i.get("dimension") == d and i.get("status") == st) for d in DIMS])
        if cnt.sum():
            b.bar(x, cnt, bottom=bottom, color=col, edgecolor="black", lw=1.2, width=0.6, label=st)
            for xi, (c0, b0) in enumerate(zip(cnt, bottom)):
                if c0:
                    ids = [i["id"] for i in improves if i.get("dimension") == DIMS[xi] and i.get("status") == st]
                    b.text(xi, b0 + c0 / 2, ", ".join(ids), ha="center", va="center", fontsize=10)
            bottom += cnt
    for xi, d in enumerate(DIMS):
        if bottom[xi] == 0:
            b.text(xi, 0.08, "not\nclaimed", ha="center", va="bottom", fontsize=10, color=PALETTE["gray_dark"])
    b.set_xticks(x)
    b.set_xticklabels(DIMS, fontsize=12)
    b.set_ylim(0, max(2, bottom.max()) + 0.8)
    b.set_yticks(range(0, int(max(2, bottom.max())) + 1))
    b.set_ylabel("improvement claims", fontsize=12)
    b.set_title("(b) What the idea claims to improve, by dimension", fontsize=14, loc="left")
    b.legend(fontsize=10, loc="upper right", title="claim status", title_fontsize=10)
    return finalize_figure(fig, os.path.join(out_dir, "fig_contributions"))


def main(run_dir):
    apply_publication_style()
    rounds, log = load_run(run_dir)
    out = os.path.join(run_dir, "figures")
    for f in (fig_trajectory, fig_gate, fig_sensitivity):
        for p in f(rounds, log, out):
            print(p)
    for p in fig_ledger(run_dir, out):
        print(p)
    for p in fig_contributions(run_dir, out):
        print(p)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
