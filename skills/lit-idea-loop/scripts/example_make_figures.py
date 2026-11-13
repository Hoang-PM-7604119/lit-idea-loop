#!/usr/bin/env python3
"""Concept and data figures for the report of this run.

Run:  python3 figures/make_figures.py        (from the run folder)

Data sources:
  fig2_pilot_toy      analysis/pilot/run3_registered.json (synthetic toy, NOT NIDS evidence)
  fig3_literature     01_literature_map.md (qualitative reading, abstract level)
  fig5_guarantees     closed-form consequences of the design (no data, proofs not written)
  fig1, fig4, fig8    schematics (no data)
The loop figures (trajectory, gate, sensitivity) come from the skill script loop_figures.py.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, os.path.expanduser("~/.claude/skills/lit-idea-loop/scripts"))
from loop_figures import PALETTE, apply_publication_style, finalize_figure  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

P = PALETTE
INK = "#272727"


def box(ax, x, y, w, h, text="", fc="white", ec=INK, fs=11, lw=1.6, tc=INK, bold=False, hatch=None, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.08", fc=fc, ec=ec, lw=lw,
                                hatch=hatch, ls=ls))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
                fontweight="bold" if bold else "normal")


def arrow(ax, p, q, color=INK, lw=1.6, rad=0.0, ls="-", ms=12):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def blank(ax, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_axis_off()


# --------------------------------------------------------------------------- Fig 1
def fig1_problem():
    fig, (a, b) = plt.subplots(2, 1, figsize=(12.5, 8.2))
    n = 6
    xs = [1.0 + 1.75 * i for i in range(n)]

    # (a) what the certificate assumes
    blank(a, (0, 13), (0, 4.6))
    a.text(0, 4.35, "(a) What aggregation certificates assume: labels are part of the data",
           fontsize=14, fontweight="bold", va="center")
    for i, x in enumerate(xs):
        bad = i == 1
        box(a, x, 3.0, 1.35, 0.75, f"slot {i + 1}\n(x, y, t)", fc=P["red_1"] if bad else "#F2F2F2",
            ec=P["red_strong"] if bad else INK, fs=10.5)
    a.text(xs[1] + 0.675, 3.92, "poisoned", color=P["red_strong"], ha="center", fontsize=11, fontweight="bold")
    mx = [2.2, 5.7, 9.2]
    for k, x in enumerate(mx):
        bad = k == 1
        box(a, x, 1.2, 1.7, 0.75, f"sub-model {k + 1}", fc=P["red_1"] if bad else "#DCE8F6",
            ec=P["red_strong"] if bad else P["blue_main"], fs=11)
    for i, x in enumerate(xs):
        k = i % 3
        col = P["red_strong"] if i == 1 else "#8A8A8A"
        arrow(a, (x + 0.675, 3.0), (mx[k] + 0.85, 1.95), color=col, lw=2.0 if i == 1 else 1.2)
    box(a, 11.3, 1.2, 1.3, 0.75, "vote", fc=P["green_1"], ec=INK, fs=11)
    for x in mx:
        a.plot([x + 0.85, x + 0.85], [1.2, 0.85], color="#8A8A8A", lw=1.3)
    a.plot([mx[0] + 0.85, 11.95], [0.85, 0.85], color="#8A8A8A", lw=1.3)
    arrow(a, (11.95, 0.85), (11.95, 1.2), color="#8A8A8A", lw=1.3)
    a.text(6.5, 0.3, "One poisoned slot reaches one sub-model. The vote is certified against it.",
           ha="center", fontsize=12, color=P["blue_main"])

    # (b) label-free adaptive NIDS
    blank(b, (0, 13), (0, 4.6))
    b.text(0, 4.35, "(b) What a label-free adaptive NIDS does: the deployed model writes the labels",
           fontsize=14, fontweight="bold", va="center")
    for i, x in enumerate(xs):
        bad = i >= 1
        box(b, x, 3.0, 1.35, 0.75, f"slot {i + 1}\n(x, t)  no y", fc=P["red_1"] if bad else "#F2F2F2",
            ec=P["red_strong"] if bad else INK, fs=10.5, ls="--" if i > 1 else "-")
    b.text(xs[1] + 0.675, 3.92, "poisoned", color=P["red_strong"], ha="center", fontsize=11, fontweight="bold")
    b.text(xs[4] + 0.2, 3.92, "pseudo-labels now come from a poisoned model", color=P["red_strong"],
           ha="center", fontsize=11)
    sx = [0.1] + [x + 0.3 for x in xs]
    for j, x in enumerate(sx):
        bad = j >= 2
        box(b, x, 1.2, 0.8, 0.7, f"$M_{j}$", fc=P["red_1"] if bad else "#DCE8F6",
            ec=P["red_strong"] if bad else P["blue_main"], fs=12)
    for j in range(n):
        col = P["red_strong"] if j >= 2 else P["blue_main"]
        # previous model labels the slot, slot updates the next model
        arrow(b, (sx[j] + 0.6, 1.9), (xs[j] + 0.3, 3.0), color=col, lw=1.5, ls="--")
        arrow(b, (xs[j] + 0.9, 3.0), (sx[j + 1] + 0.4, 1.9), color=P["red_strong"] if j >= 1 else "#8A8A8A", lw=1.5)
    b.plot([], [], ls="--", color=P["blue_main"], label="model labels the slot ($\\hat{y}$)")
    b.plot([], [], ls="-", color="#8A8A8A", label="slot updates the model")
    b.legend(loc="lower right", fontsize=10.5, bbox_to_anchor=(1.0, 0.1))
    b.text(0.1, 0.35, "Every later slot inherits the poison through its labels. Partition independence is lost,\n"
                      "so the certificate of (a) does not apply, and nothing bounds how long the damage lasts.",
           ha="left", va="center", fontsize=12, color=P["red_strong"])
    return finalize_figure(fig, os.path.join(HERE, "fig1_problem"))


# --------------------------------------------------------------------------- Fig 2
def fig2_pilot():
    d = json.load(open(os.path.join(RUN, "..", "..", "analysis", "pilot", "run3_registered.json")))
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), gridspec_kw={"width_ratios": [1, 1, 1.5]})
    a, b, c = axes
    kw = dict(edgecolor="black", linewidth=1.5)

    ks = ["3", "5", "8", "10"]
    v = [d["A6"][k] for k in ks]
    bars = a.bar(ks, v, color=[P["neutral"], P["neutral"], P["red_strong"], P["red_strong"]], width=0.6, **kw)
    for r, x in zip(bars, v):
        a.text(r.get_x() + r.get_width() / 2, x + 0.02, f"{x:.2f}", ha="center", fontsize=12)
    a.set_ylim(0, 1.15)
    a.set_xlabel("features the attacker controls (of 10)")
    a.set_ylabel("recall gap after attack stops")
    a.set_title("(a) Damage needs enough control", fontsize=13.5, loc="left")

    labs = ["self-labels\n1x suffix", "self-labels\n4x suffix", "labels from\nfrozen anchor"]
    v = [d["A8"]["x1"], d["A8"]["x4"], d["A7"]["anchor"]]
    bars = b.bar(labs, v, color=[P["red_strong"], P["red_strong"], P["blue_main"]], width=0.6, **kw)
    for r, x in zip(bars, v):
        b.text(r.get_x() + r.get_width() / 2, max(x, 0) + 0.02, f"{abs(x):.2f}", ha="center", fontsize=12)
    b.set_ylim(0, 1.15)
    b.tick_params(axis="x", labelsize=11.5)
    b.set_ylabel("recall gap after attack stops")
    b.set_title("(b) It persists, and self-labels carry it", fontsize=13.5, loc="left")

    modes = [("frozen", "frozen (no adaptation)", P["blue_main"]),
             ("ungated", "self-training, ungated", P["red_2"]),
             ("ema_ref", "gated, EMA reference", P["red_1"]),
             ("frozen_ref", "gated, frozen reference", P["green_3"])]
    groups = [("B6_footprint", "benign drift\nwith witness footprint"),
              ("B7_nofootprint", "benign drift\nwithout footprint")]
    w = 0.19
    for j, (key, lab, col) in enumerate(modes):
        vals = [d[g][key]["auc"] for g, _ in groups]
        bars = c.bar(np.arange(2) + (j - 1.5) * w, vals, w, color=col, label=lab, **kw)
        for r, x in zip(bars, vals):
            c.text(r.get_x() + r.get_width() / 2, x + 0.002, f"{x:.3f}", ha="center", fontsize=10, rotation=90,
                   va="bottom")
    c.set_xticks(np.arange(2))
    c.set_xticklabels([g[1] for g in groups], fontsize=11.5)
    c.set_ylim(0.92, 1.035)
    c.set_yticks([0.92, 0.94, 0.96, 0.98, 1.00])
    c.set_ylabel("AUC on clean test set")
    c.set_title("(c) No adaptive mode beats the frozen model", fontsize=13.5, loc="left")
    c.legend(fontsize=10, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.2), columnspacing=1.0)
    fig.suptitle("Synthetic toy stream (d = 10, project pilot run 3, pre-registered). Not evidence about real NIDS.",
                 fontsize=12.5, color=P["red_strong"], y=1.0)
    return finalize_figure(fig, os.path.join(HERE, "fig2_pilot_toy"))


# --------------------------------------------------------------------------- Fig 3
def fig3_literature():
    rows = ["B1  Poisoning of self-labeling learners",
            "B2  NIDS poisoning through traffic",
            "B3  Adaptive NIDS (the target)",
            "B4  Defenses with guarantees",
            "B5  Reset, rollback, unlearning",
            "B6  Evaluation and realism",
            "This proposal (planned)"]
    cols = ["label-free\nlearner", "traffic-only\nattacker", "NIDS\ndomain", "provable bound\non damage",
            "bound on persistence\nafter attack stops"]
    # 2 addressed, 1 partial or empirical only, 0 not found. Reading at abstract level (01_literature_map.md).
    m = np.array([
        [2, 0, 0, 0, 1],
        [1, 2, 2, 1, 0],
        [2, 0, 2, 0, 0],
        [1, 0, 0, 2, 0],
        [2, 0, 0, 0, 1],
        [0, 2, 2, 0, 0],
        [3, 3, 3, 3, 3],
    ])
    txt = {0: "not found", 1: "partial /\nempirical", 2: "yes", 3: "target"}
    cmap = ListedColormap(["#F2F2F2", P["green_1"], P["green_3"], "#C9DBF0"])
    fig, ax = plt.subplots(figsize=(11.5, 5.6))
    ax.imshow(m, cmap=cmap, vmin=0, vmax=3, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax.text(j, i, txt[m[i, j]], ha="center", va="center", fontsize=10.5,
                    color="#8A8A8A" if m[i, j] == 0 else INK, fontweight="bold" if m[i, j] == 3 else "normal")
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, fontsize=11.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(rows, fontsize=12)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.get_yticklabels()[-1].set_color(P["blue_main"])
    ax.set_xticks(np.arange(-.5, len(cols), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(rows), 1), minor=True)
    ax.grid(which="minor", color="white", lw=3)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.add_patch(Rectangle((-0.5, 5.5), 5, 1, fill=False, ec=P["blue_main"], lw=2.5, zorder=10, clip_on=False))
    ax.add_patch(Rectangle((2.5, -0.5), 2, 6, fill=False, ec=P["red_strong"], lw=2.5, ls="--", zorder=10, clip_on=False))
    ax.text(3.5, 6.72, "no row combines a bound with a self-labeling NIDS",
            ha="center", va="top", fontsize=11, color=P["red_strong"])
    return finalize_figure(fig, os.path.join(HERE, "fig3_literature_matrix"))


# --------------------------------------------------------------------------- Fig 4
def fig4_method():
    fig = plt.figure(figsize=(15.5, 6.6))
    a = fig.add_axes([0.0, 0.0, 0.66, 1.0])
    b = fig.add_axes([0.69, 0.1, 0.31, 0.88])
    K = 4
    lin_col = [P["blue_secondary"], P["teal"], P["violet"], P["green_3"]]
    n = 16
    blank(a, (-1.9, 17.2), (-1.5, 7.4))
    a.text(-1.9, 7.1, "(a) Lineage-isolated adaptation with expiry", fontsize=14, fontweight="bold", va="center")
    a.text(-1.8, 6.05, "sensor\ntime slots", fontsize=10.5, va="center")
    attack = (5, 6)
    for t in range(n):
        k = t % K
        hit = t in attack
        box(a, t, 5.7, 0.9, 0.7, str(t + 1), fc=lin_col[k], ec=P["red_strong"] if hit else INK,
            lw=3 if hit else 1.2, fs=10.5, tc="white")
    a.annotate("", xy=(16.6, 5.45), xytext=(0, 5.45), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    a.text(16.7, 5.45, "t", fontsize=12, va="center")
    a.text(6.0, 6.72, "attack traffic (2 slots)", color=P["red_strong"], ha="center", fontsize=11, fontweight="bold")
    L = 6  # expiry in slots
    for k in range(K):
        y = 4.1 - 1.15 * k
        a.text(-1.8, y + 0.3, f"lineage {k + 1}", fontsize=11, va="center", color=lin_col[k], fontweight="bold")
        a.plot([0, 16.4], [y + 0.3, y + 0.3], color="#D8D8D8", lw=1.2, zorder=0)
        own = [t for t in range(n) if t % K == k]
        dirty, was = False, False
        for t in own:
            if t in attack:
                dirty, was, t_hit = True, True, t
            if dirty and t >= t_hit + L:
                dirty = False
            box(a, t, y, 0.9, 0.6, "poison" if t in attack else ("tainted" if dirty else ("rebuilt" if was else "self-label")),
                fc=P["red_1"] if dirty else "white", ec=P["red_strong"] if dirty else lin_col[k], fs=7.5,
                lw=2 if dirty else 1.6)
        for t0, t1 in zip(own[:-1], own[1:]):
            arrow(a, (t0 + 0.9, y + 0.3), (t1, y + 0.3), color=lin_col[k], lw=1.3, ms=9)
        if k in (attack[0] % K, attack[1] % K):
            t_hit = [t for t in attack if t % K == k][0]
            xr = t_hit + L + 0.45
            a.plot([xr, xr], [y - 0.1, y + 0.7], color=P["blue_main"], lw=2.5)
            a.text(xr, y + 0.74, "expires, rebuilt from anchor", fontsize=8.5, color=P["blue_main"], ha="center",
                   va="bottom")
    a.annotate("", xy=(6.9 + L, -0.62), xytext=(6.9, -0.62), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.4))
    a.text(6.9 + L / 2, -0.85, "within L after the attack stops, no state depends on attack data", ha="center", va="top", fontsize=10.5)
    a.text(-1.8, -1.3, "Each lineage updates only on its own slots and labels them itself. "
                       "2 of 4 lineages touched here; a larger K keeps the majority clean.",
           fontsize=10.5, va="center", color=INK)

    # (b) trust region
    blank(b, (-2.4, 2.6), (-2.6, 2.9))
    b.set_aspect("equal")
    b.text(-2.4, 2.75, "(b) Each head stays near the anchor", fontsize=14, fontweight="bold", va="center")
    b.add_patch(Circle((0, 0), 1.5, fc="#EAF1FA", ec=P["blue_main"], lw=2.2, ls="--"))
    b.plot(0, 0, marker="*", ms=20, color=P["highlight"], mec="black", zorder=5)
    b.text(0.12, -0.3, "anchor head $w_0$\n(frozen, trusted)", fontsize=10, ha="left", va="top")
    pts = [(0.55, 0.75), (-0.7, 0.45), (-0.35, -0.9)]
    for (x, y), col in zip(pts, [lin_col[0], lin_col[2], lin_col[3]]):
        arrow(b, (0, 0), (x, y), color=col, lw=1.6, ms=10)
        b.plot(x, y, "o", ms=10, color=col, mec="black", zorder=5)
    ang = math.radians(20)
    edge = (1.5 * math.cos(ang), 1.5 * math.sin(ang))
    far = (2.45 * math.cos(ang), 2.45 * math.sin(ang))
    arrow(b, (0, 0), edge, color=P["red_strong"], lw=2.2, ms=12)
    b.plot(*edge, "o", ms=11, color=P["red_strong"], mec="black", zorder=6)
    b.plot([edge[0], far[0]], [edge[1], far[1]], ls=":", color=P["red_strong"], lw=2)
    b.plot(*far, "x", ms=10, color=P["red_strong"], mew=2.5)
    b.text(far[0] + 0.05, far[1] + 0.2, "where poison\npushes", fontsize=9.5, color=P["red_strong"], ha="right",
           va="bottom")
    b.annotate("", xy=(0, -1.5), xytext=(0, 0), arrowprops=dict(arrowstyle="<->", color=P["blue_main"], lw=1.3))
    b.text(0.08, -1.15, "R", fontsize=12, color=P["blue_main"], fontweight="bold")
    b.text(0, -1.85, "score of x moves by at most  R·‖h(x)‖\nno matter how long the attack lasts.\n"
                     "Benign drift beyond R needs a\nhuman-approved anchor update.", fontsize=10, ha="center", va="top")
    return finalize_figure(fig, os.path.join(HERE, "fig4_method"), tight=False)


# --------------------------------------------------------------------------- Fig 5
def fig5_guarantees():
    fig, (a, b) = plt.subplots(1, 2, figsize=(13.5, 4.8))
    d = np.linspace(0, 20, 801)
    for K, col in [(8, P["teal"]), (16, P["blue_main"]), (32, P["violet"])]:
        frac = np.minimum(K, np.ceil(d) + 1) / K
        a.step(d, frac, where="post", color=col, lw=2.8, label=f"K = {K} lineages")
        dstar = K / 2 - 1  # from this duration on, the bound reaches K/2
        a.plot(dstar, 0.5, "v", ms=12, color=col, mec="black", zorder=5)
    a.axhline(0.5, color=INK, ls=":", lw=1.5)
    a.text(12.2, 0.525, "half of the lineages", ha="center", fontsize=11)
    a.axhspan(0, 0.5, color=P["green_1"], alpha=0.45, lw=0)
    a.text(19.8, 0.06, "vote can still be certified", ha="right", fontsize=11, color="#2E7D32")
    a.set_xlim(0, 20)
    a.set_xticks(range(0, 21, 4))
    a.set_ylim(0, 1.08)
    a.set_xlabel("attack duration d (in slots of length s)")
    a.set_ylabel("fraction of lineages\nthe attacker can touch")
    a.set_title("(a) Tier 1: touched lineages ≤ ⌈d/s⌉ + 1", fontsize=13.5, loc="left")
    a.legend(fontsize=11, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, columnspacing=1.2)

    K, L, t0, dur = 16, 12, 4, 4
    t = np.linspace(0, 24, 961)
    env = np.where(t < t0, 0, np.where(t < t0 + dur, np.minimum(K, np.ceil(t - t0) + 1),
                                       np.where(t < t0 + dur + L, dur + 1, 0)))
    b.axvspan(t0, t0 + dur, color=P["red_1"], alpha=0.7, lw=0)
    b.text(t0 + dur / 2, 9.3, "attack", ha="center", color=P["red_strong"], fontsize=12, fontweight="bold")
    b.step(t, env, where="post", color=P["blue_main"], lw=3, label="lineage isolation + expiry (upper bound)")
    b.plot([t0, 24], [K, K], color=P["red_strong"], lw=2.5, ls="--")
    b.plot([0, t0], [0, 0], color=P["red_strong"], lw=2.5, ls="--")
    b.plot([t0, t0], [0, K], color=P["red_strong"], lw=2.5, ls="--", label="shared self-labeler (no bound known)")
    b.annotate("", xy=(t0 + dur + L, 6.6), xytext=(t0 + dur, 6.6), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.4))
    b.text(t0 + dur + L / 2, 7.0, "expiry L", ha="center", fontsize=11.5)
    b.text(t0 + dur + L + 0.3, 1.0, "influence = 0", fontsize=11, color=P["blue_main"])
    b.axhline(K / 2, color=INK, ls=":", lw=1.3)
    b.text(23.9, K / 2 + 0.3, "majority (K/2)", ha="right", fontsize=10.5)
    b.set_xlim(0, 24)
    b.set_ylim(-0.4, 18.5)
    b.set_xlabel("time (slots)")
    b.set_ylabel("sub-models that depend on attack data")
    b.set_title("(b) Tier 3: influence ends L after the attack stops", fontsize=13.5, loc="left")
    b.legend(fontsize=10.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1)
    fig.suptitle("Closed-form consequences of the design (K = 16, L = 12 slots in panel b). "
                 "No data; proofs are not written yet.", fontsize=12, color=P["red_strong"], y=1.0)
    return finalize_figure(fig, os.path.join(HERE, "fig5_guarantees"))


# --------------------------------------------------------------------------- Fig 8
def fig8_roadmap():
    exps = [("E0", "Is adaptation worth protecting?\nfrozen + recalibration vs self-training vs K lineages", 0, 3,
             "STOP the method if lineages do not beat frozen"),
            ("E1", "Labeler-leak attack: shared labeler vs lineages", 3, 2, "DROP contribution 1 if no leak"),
            ("E2", "Certificate tightness vs K, s, L, R  (= analyst load)", 5, 2, "NARROW to tier 3 if unusable"),
            ("E3", "Persistence after attack stops", 7, 1, None),
            ("E4", "Repeat E0-E3 on Android malware", 8, 4, None)]
    fig, ax = plt.subplots(figsize=(13, 4.8))
    for i, (name, desc, start, dur, gate) in enumerate(exps):
        y = len(exps) - 1 - i
        col = P["blue_main"] if i == 0 else P["blue_secondary"] if i < 3 else P["neutral"]
        ax.barh(y, dur, left=start, height=0.55, color=col, edgecolor="black", lw=1.5)
        ax.text(start + dur / 2, y, name, ha="center", va="center", color="white" if i < 3 else INK, fontsize=13,
                fontweight="bold")
        ax.text(start + dur + 0.75, y + 0.05, desc, va="center", fontsize=10.5)
        if gate:
            ax.plot(start + dur, y, marker="D", ms=13, color=P["highlight"], mec="black", mew=1.5, zorder=5)
            ax.text(start + dur + 0.75, y - 0.4, gate, va="center", fontsize=10, color=P["red_strong"],
                    fontweight="bold")
    ax.plot([], [], marker="D", ls="", ms=11, color=P["highlight"], mec="black", label="go / no-go gate, criterion written before the run")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 19.5)
    ax.set_xticks(range(0, 13, 2))
    ax.set_ylim(-0.9, len(exps) - 0.4)
    ax.set_xlabel("weeks from start (upper estimates, one researcher, one 12 GB GPU; hours per week not confirmed)",
                  fontsize=12, loc="left")
    ax.legend(fontsize=10.5, loc="lower right")
    return finalize_figure(fig, os.path.join(HERE, "fig8_roadmap"))


if __name__ == "__main__":
    apply_publication_style(font_size=13, axes_linewidth=2.0)
    for f in (fig1_problem, fig2_pilot, fig3_literature, fig4_method, fig5_guarantees, fig8_roadmap):
        print(f()[0])
