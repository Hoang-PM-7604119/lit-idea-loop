#!/usr/bin/env python3
"""Template for the idea-specific figures of a lit-idea-loop report (figures 1, 2, 4, 6).

Copy this file to <run_dir>/figures/make_figures.py, then replace every
placeholder text and the literature matrix with the content of the run.
All figures here are SCHEMATICS (no data), except figure 2, which is a
qualitative reading of 01_literature_map.md. Say so in each caption.

Run:  python3 figures/make_figures.py        (from the run folder)

Style helpers come from the skill's loop_figures.py. The import looks in
$LIT_IDEA_LOOP_SCRIPTS, then next to this file, then in the default install
location ~/.claude/skills/lit-idea-loop/scripts.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.environ.get("LIT_IDEA_LOOP_SCRIPTS", ""), HERE,
           os.path.expanduser("~/.claude/skills/lit-idea-loop/scripts")):
    if _p and os.path.exists(os.path.join(_p, "loop_figures.py")):
        sys.path.insert(0, _p)
        break
from loop_figures import PALETTE, apply_publication_style, finalize_figure  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

P = PALETTE
INK = "#272727"
out = lambda name: os.path.join(HERE, name)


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


# ------------------------------------------------------------------ Figure 1: the problem
def fig1_problem():
    """Two rows: (a) what existing work assumes, (b) what the target setting actually does."""
    fig, (a, b) = plt.subplots(2, 1, figsize=(12, 6.4))
    for ax, title, steps, bad in (
        (a, "(a) What existing work assumes", ["input", "existing method", "output"], None),
        (b, "(b) What the target setting does", ["input", "existing method", "output"], 1),
    ):
        blank(ax, (0, 12), (0, 3))
        ax.text(0, 2.75, title, fontsize=14, fontweight="bold", va="center")
        xs = [0.5, 4.5, 8.5]
        for i, (x, s) in enumerate(zip(xs, steps)):
            fail = bad == i
            box(ax, x, 0.8, 3.0, 1.2, s, fc=P["red_1"] if fail else "#F2F2F2",
                ec=P["red_strong"] if fail else INK, fs=12)
        for i in range(2):
            arrow(ax, (xs[i] + 3.0, 1.4), (xs[i + 1], 1.4))
        if bad is not None:
            ax.text(xs[bad] + 1.5, 0.45, "assumption broken here (replace with the gap)",
                    ha="center", color=P["red_strong"], fontsize=11)
    fig.suptitle("Schematic, no data", fontsize=11, color=P["gray_dark"], y=0.02)
    return finalize_figure(fig, out("fig1_problem"))


# ------------------------------------------------------------------ Figure 2: literature matrix
BRANCHES = ["B1  branch name", "B2  branch name", "B3  branch name", "B4  branch name"]
PROPERTIES = ["property\nP1", "property\nP2", "property\nP3", "property\nP4"]
# 0 = no paper in the branch has the property, 1 = some, 2 = most. Fill from 01_literature_map.md.
MATRIX = np.array([[2, 1, 0, 0],
                   [0, 2, 1, 0],
                   [1, 0, 2, 0],
                   [0, 1, 1, 0]])


def fig2_literature():
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    cmap = ListedColormap(["#F2F2F2", P["green_1"], P["green_3"]])
    ax.imshow(MATRIX, cmap=cmap, vmin=0, vmax=2, aspect="auto")
    lab = {0: "none", 1: "some", 2: "most"}
    for i in range(MATRIX.shape[0]):
        for j in range(MATRIX.shape[1]):
            ax.text(j, i, lab[int(MATRIX[i, j])], ha="center", va="center", fontsize=11)
    ax.set_xticks(range(len(PROPERTIES)))
    ax.set_xticklabels(PROPERTIES, fontsize=11)
    ax.set_yticks(range(len(BRANCHES)))
    ax.set_yticklabels(BRANCHES, fontsize=11)
    ax.set_xticks(np.arange(-.5, len(PROPERTIES), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(BRANCHES), 1), minor=True)
    ax.grid(which="minor", color="white", lw=3)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Branches against the properties the brief needs together\n(qualitative reading of the paper set)",
                 fontsize=13, loc="left")
    return finalize_figure(fig, out("fig2_literature"))


# ------------------------------------------------------------------ Figure 4: method overview
STEPS = ["S1  step name", "S2  step name", "S3  step name", "S4  step name"]
CARRIES = {"S2": "C1", "S4": "C2"}   # which contribution each step carries, from the card


def fig4_method():
    fig, ax = plt.subplots(figsize=(13, 3.6))
    blank(ax, (0, 13), (0, 3.2))
    w, gap = 2.6, 0.7
    for i, s in enumerate(STEPS):
        x = 0.3 + i * (w + gap)
        sid = s.split()[0]
        hit = sid in CARRIES
        box(ax, x, 1.0, w, 1.2, s, fc="#DCE8F6" if hit else "#F2F2F2", ec=P["blue_main"] if hit else INK, fs=12)
        if hit:
            ax.text(x + w / 2, 2.5, CARRIES[sid], ha="center", fontsize=12, fontweight="bold", color=P["blue_main"])
        if i < len(STEPS) - 1:
            arrow(ax, (x + w, 1.6), (x + w + gap, 1.6))
    ax.text(0.3, 0.35, "Schematic, no data. Blue: steps that carry a contribution of the card.",
            fontsize=10.5, color=P["gray_dark"])
    return finalize_figure(fig, out("fig4_method"))


# ------------------------------------------------------------------ Figure 6: roadmap
# (name, start week, duration in weeks, metric id and threshold from the card, is it a go/no-go gate)
PLAN = [("E0  setup", 0, 2, "", False),
        ("E1  first test", 2, 3, "M1 <= threshold", True),
        ("E2  main comparison", 5, 4, "M2 vs baseline", True),
        ("E3  ablation", 9, 3, "M1, M2", False)]


def fig6_roadmap():
    fig, ax = plt.subplots(figsize=(11, 3.8))
    for k, (name, start, dur, metric, gate) in enumerate(PLAN[::-1]):
        ax.barh(k, dur, left=start, height=0.55, color=P["blue_secondary"], edgecolor="black", lw=1.5)
        ax.text(start + dur + 0.15, k, metric, va="center", fontsize=10.5)
        if gate:
            ax.plot(start + dur, k, marker="D", ms=12, color=P["highlight"], mec="black", zorder=5)
    ax.set_yticks(range(len(PLAN)))
    ax.set_yticklabels([p[0] for p in PLAN[::-1]], fontsize=11)
    ax.set_xlabel("weeks from start (estimate)")
    ax.set_title("Experiment roadmap; diamonds are go / no-go gates written in advance", fontsize=13, loc="left")
    ax.set_xlim(0, max(s + d for _, s, d, _, _ in PLAN) + 4)
    return finalize_figure(fig, out("fig6_roadmap"))


if __name__ == "__main__":
    apply_publication_style()
    for f in (fig1_problem, fig2_literature, fig4_method, fig6_roadmap):
        for p in f():
            print(p)
