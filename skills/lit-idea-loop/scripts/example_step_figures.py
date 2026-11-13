#!/usr/bin/env python3
"""Template for the per-step figures of the formal description (figure row 5).

Each numbered step of 03_formal.md gets one figure that shows what the step
does and, when the step is a derived formula, the formula against a
synthetic check. This template uses a deliberately generic textbook example
so it carries no research content of its own:

  Step 1  estimate a mean by averaging n noisy samples        (schematic + samples)
  Step 2  derived: the error of that estimate is sigma/sqrt(n) (formula vs Monte Carlo)
  Step 3  consequence: samples needed for a target error eps   (prediction vs simulation)

Replace the three functions with the run's own steps. The checks test the
algebra of the report only. Raw numbers are saved to figures/sim_steps.json.

Run:  python3 figures/step_figures.py        (from the run folder)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.environ.get("LIT_IDEA_LOOP_SCRIPTS", ""), HERE,
           os.path.expanduser("~/.claude/skills/lit-idea-loop/scripts")):
    if _p and os.path.exists(os.path.join(_p, "loop_figures.py")):
        sys.path.insert(0, _p)
        break
from loop_figures import PALETTE as P, apply_publication_style, finalize_figure  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

out = lambda n: os.path.join(HERE, n)
TAG = "synthetic check of the algebra, not evidence about a real system"
SIM = {}
MU, SIGMA = 2.0, 1.5


def step1_estimator():
    rng = np.random.default_rng(0)
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.4))
    for n, col in ((5, P["red_2"]), (50, P["blue_secondary"])):
        x = rng.normal(MU, SIGMA, n)
        a.plot(x, np.full(n, n), "|", ms=18, color=col)
        a.plot(x.mean(), n, "o", ms=11, color=col, mec="black")
    a.axvline(MU, color="black", ls="--", lw=1.5)
    a.set_yscale("log")
    a.set_yticks([5, 50])
    a.set_yticklabels(["n = 5", "n = 50"])
    a.set_xlabel("sample value (dot: the average)")
    a.set_title("(a) Step 1: average n samples", fontsize=13, loc="left")
    means = [rng.normal(MU, SIGMA, 20).mean() for _ in range(2000)]
    b.hist(means, bins=40, color=P["blue_secondary"], edgecolor="black", lw=0.6)
    b.axvline(MU, color="black", ls="--", lw=1.5)
    b.set_xlabel("estimate over 2000 repetitions, n = 20")
    b.set_title("(b) The estimate is itself random", fontsize=13, loc="left")
    fig.text(0.5, -0.02, TAG, ha="center", fontsize=10, color=P["gray_dark"])
    return finalize_figure(fig, out("fig_step1"))


def step2_error_law():
    rng = np.random.default_rng(1)
    ns = np.array([2, 5, 10, 20, 50, 100, 200, 500])
    emp = np.array([np.std([rng.normal(MU, SIGMA, n).mean() for _ in range(4000)]) for n in ns])
    SIM["step2"] = {"n": ns.tolist(), "empirical_sd": emp.round(5).tolist(), "formula": (SIGMA / np.sqrt(ns)).round(5).tolist()}
    fig, ax = plt.subplots(figsize=(7, 4.6))
    grid = np.logspace(np.log10(2), np.log10(500), 100)
    ax.plot(grid, SIGMA / np.sqrt(grid), color=P["blue_main"], lw=2.5, label=r"formula $\sigma/\sqrt{n}$")
    ax.plot(ns, emp, "o", ms=9, color=P["highlight"], mec="black", label="Monte Carlo (4000 runs)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("error of the estimate (sd)")
    ax.set_title("Step 2: derived error law against simulation", fontsize=13, loc="left")
    ax.legend()
    ax.text(0.02, 0.03, TAG, transform=ax.transAxes, fontsize=9.5, color=P["gray_dark"])
    return finalize_figure(fig, out("fig_step2"))


def step3_budget():
    rng = np.random.default_rng(2)
    eps = np.array([0.5, 0.3, 0.2, 0.1])
    pred = np.ceil((SIGMA / eps) ** 2).astype(int)
    real = [float(np.std([rng.normal(MU, SIGMA, n).mean() for _ in range(3000)])) for n in pred]
    SIM["step3"] = {"eps": eps.tolist(), "predicted_n": pred.tolist(), "achieved_sd": np.round(real, 5).tolist()}
    fig, ax = plt.subplots(figsize=(7, 4.6))
    x = np.arange(len(eps))
    ax.bar(x - 0.18, eps, 0.36, color=P["neutral"], edgecolor="black", label="target error")
    ax.bar(x + 0.18, real, 0.36, color=P["green_3"], edgecolor="black", label="achieved with predicted n")
    ax.set_xticks(x)
    ax.set_xticklabels([f"eps={e}\nn={n}" for e, n in zip(eps, pred)])
    ax.set_ylabel("error (sd)")
    ax.set_title("Step 3: predicted sample budget meets the target", fontsize=13, loc="left")
    ax.legend()
    ax.text(0.02, 0.93, TAG, transform=ax.transAxes, fontsize=9.5, color=P["gray_dark"])
    return finalize_figure(fig, out("fig_step3"))


if __name__ == "__main__":
    apply_publication_style()
    for f in (step1_estimator, step2_error_law, step3_budget):
        for p in f():
            print(p)
    json.dump(SIM, open(out("sim_steps.json"), "w"), indent=1)
