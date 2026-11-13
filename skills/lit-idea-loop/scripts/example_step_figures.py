#!/usr/bin/env python3
"""Step-by-step figures for the formal description of the idea.

Run: python3 figures/step_figures.py        (from the run folder)

Every panel here is either a closed-form curve or a numerical check of a
formula on a SYNTHETIC QUADRATIC loss L(w) = 0.5 (w-w*)^T H (w-w*).
The checks test the algebra of the report. They are NOT evidence about
neural networks. Raw numbers are saved to figures/sim_quadratic.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/lit-idea-loop/scripts"))
from loop_figures import PALETTE as P, apply_publication_style, finalize_figure  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

out = lambda n: os.path.join(HERE, n)
TAG = "synthetic quadratic: checks the algebra, not evidence about neural networks"
SIM = {}


def zo_grad(g, k, rng):
    """k-direction zeroth-order estimate in the limit mu -> 0: (1/k) sum (u_i^T g) u_i."""
    U = rng.standard_normal((k, g.size))
    return (U @ g) @ U / k


def make_problem(rng, d=500, top=100):
    lam = np.concatenate([np.linspace(1.0, 0.2, top), np.full(d - top, 1e-3)])
    x = rng.standard_normal(d)          # w - w*
    return lam, x


# ------------------------------------------------------------------ step 1
def step1_estimator():
    rng = np.random.default_rng(0)
    lam = np.array([1.0, 0.25])
    x = np.array([1.6, 1.4])
    g = lam * x
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.9))
    xs, ys = np.meshgrid(np.linspace(-0.6, 2.6, 200), np.linspace(-0.9, 2.4, 200))
    Z = 0.5 * (lam[0] * xs ** 2 + lam[1] * ys ** 2)
    a = axes[0]
    a.contour(xs, ys, Z, levels=8, colors=P["neutral"], linewidths=1.2)
    u = np.array([0.35, 0.94])
    a.annotate("", xy=x - 0.9 * g, xytext=x, arrowprops=dict(arrowstyle="-|>", color=P["red_strong"], lw=2.5))
    a.annotate("", xy=x + 0.9 * u, xytext=x, arrowprops=dict(arrowstyle="-|>", color=P["gray_dark"], lw=2))
    proj = (u @ g) * u
    a.annotate("", xy=x - 0.9 * proj, xytext=x, arrowprops=dict(arrowstyle="-|>", color=P["blue_main"], lw=2.5))
    a.plot(*x, "o", color="black", ms=7)
    a.text(x[0] - 1.75, x[1] - 0.18, "-g (backprop)", color=P["red_strong"], fontsize=11.5)
    a.text(x[0] + 0.36, x[1] + 0.72, "random u", color=P["gray_dark"], fontsize=11.5)
    a.text(x[0] - 1.25, x[1] - 1.35, "-(u.g) u\n(one probe)", color=P["blue_main"], fontsize=11.5)
    a.set_title("(a) One probe keeps only the part of g along u", fontsize=13, loc="left")
    a.set_xlabel("$w_1$")
    a.set_ylabel("$w_2$")
    for ax, k in ((axes[1], 1), (axes[2], 10)):
        est = np.array([zo_grad(g, k, rng) for _ in range(400)])
        ax.scatter(est[:, 0], est[:, 1], s=9, color=P["blue_secondary"], alpha=0.45, label=f"400 estimates, k = {k}")
        ax.plot(*g, "*", color=P["red_strong"], ms=20, mec="black", label="true gradient g")
        ax.plot(*est.mean(0), "D", color=P["highlight"], ms=9, mec="black", label="mean of the estimates")
        ax.set_xlim(-6, 9)
        ax.set_ylim(-6, 7)
        ax.set_xlabel("$\\hat g_1$")
        ax.set_ylabel("$\\hat g_2$")
        ax.legend(fontsize=10, loc="lower right")
        ax.set_title(f"({'b' if k == 1 else 'c'}) k = {k}: unbiased, {'very noisy' if k == 1 else 'noise shrinks'}", fontsize=13, loc="left")
    fig.suptitle(f"Step 1, the estimator. 2-D {TAG}.", fontsize=11, y=1.02, color=P["gray_dark"])
    return finalize_figure(fig, out("fig_step1_estimator"))


# ------------------------------------------------------------------ step 2
def step2_multiplier():
    rng = np.random.default_rng(1)
    d = 500
    ks = [1, 2, 5, 10, 20, 50, 100, 200]
    specs = {"flat top-100": np.concatenate([np.linspace(1, 0.2, 100), np.full(400, 1e-3)]),
             "power law $i^{-1}$": 1.0 / np.arange(1, d + 1),
             "power law $i^{-2}$": 1.0 / np.arange(1, d + 1) ** 2}
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    cols = [P["blue_main"], P["teal"], P["violet"]]
    SIM["step2"] = {}
    for (name, lam), c in zip(specs.items(), cols):
        x = rng.standard_normal(d)
        g = lam * x
        gHg = g @ (lam * g)
        rt = lam.sum() * (g @ g) / gHg
        meas = []
        for k in ks:
            n = max(300, 6000 // k)
            v = [(lambda e: e @ (lam * e))(zo_grad(g, k, rng)) for _ in range(n)]
            meas.append(float(np.mean(v) / gHg))
        kk = np.logspace(0, 2.4, 100)
        ax.plot(kk, 1 + (rt + 1) / kk, color=c, lw=2.5, label=f"{name}: formula, $\\tilde r$ = {rt:.1f}")
        ax.plot(ks, meas, "o", color=c, ms=8, mec="black")
        SIM["step2"][name] = {"r_tilde": float(rt), "k": ks, "measured": meas, "formula": [float(1 + (rt + 1) / k) for k in ks]}
    ax.plot([], [], "o", color="white", mec="black", ms=8, label="Monte Carlo average")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("k = probes per step")
    ax.set_ylabel("step multiplier  $\\rho_k$")
    ax.legend(fontsize=10.5)
    ax.set_title("Step 2: $\\rho_k = 1 + (\\tilde r + 1)/k$", fontsize=14, loc="left")
    fig.suptitle(f"d = 500 {TAG}.", fontsize=10.5, y=1.0, color=P["gray_dark"])
    return finalize_figure(fig, out("fig_step2_multiplier"))


# ------------------------------------------------------------------ step 3
def step3_measure():
    d = 500
    rng0 = np.random.default_rng(2)
    lam, x = make_problem(rng0, d)
    g = lam * x
    truth = lam.sum() * (g @ g) / (g @ (lam * g))
    L = lambda z: 0.5 * np.sum(lam * z * z)
    mu = 1e-3
    Ns = np.unique(np.logspace(2, 5, 25).astype(int))
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    runs = []
    for seed in range(8):
        rng = np.random.default_rng(100 + seed)
        U = rng.standard_normal((Ns[-1], d))
        lp = np.array([L(x + mu * u) for u in U])
        lm = np.array([L(x - mu * u) for u in U])
        a = ((lp - lm) / (2 * mu)) ** 2                 # (u.g)^2   from two forward passes
        b = (lp - 2 * L(x) + lm) / mu ** 2              # u^T H u   from the same two plus L(w)
        est = []
        for n in Ns:
            cov = np.mean(a[:n] * b[:n]) - a[:n].mean() * b[:n].mean()
            est.append(a[:n].mean() * b[:n].mean() / (cov / 2) if cov > 0 else np.nan)
        runs.append(est)
        ax.plot(Ns, est, color=P["blue_secondary"], lw=1.3, alpha=0.7)
    ax.plot([], [], color=P["blue_secondary"], lw=1.3, label="estimate from probes (8 seeds)")
    ax.axhline(truth, color=P["red_strong"], ls="--", lw=2, label=f"exact $\\tilde r$ = {truth:.1f}")
    ax.set_xscale("log")
    ax.set_ylim(0, 3 * truth)
    ax.set_xlabel("number of probes N (3 forward passes each, $L(w)$ shared)")
    ax.set_ylabel("estimated $\\tilde r$")
    ax.legend(fontsize=11)
    ax.set_title("Step 3: measuring $\\tilde r$ with forward passes only", fontsize=14, loc="left")
    fig.suptitle(f"d = 500 {TAG}.", fontsize=10.5, y=1.0, color=P["gray_dark"])
    SIM["step3"] = {"truth": float(truth), "N": Ns.tolist(), "estimates": [[None if np.isnan(v) else float(v) for v in r] for r in runs]}
    return finalize_figure(fig, out("fig_step3_measure_r"))


# ------------------------------------------------------------------ step 4
def step4_cost(cB=3.0):
    """Trajectory-level test. Both methods use the greedy step that maximises the expected decrease."""
    d = 500
    lam, x0 = make_problem(np.random.default_rng(3), d)
    L = lambda z: 0.5 * np.sum(lam * z * z)
    tr = lam.sum()
    rt = lambda z: tr * ((lam * z) @ (lam * z)) / ((lam * z) @ (lam * lam * z))
    target = 0.01 * L(x0)
    x, t_gd = x0.copy(), 0
    while L(x) > target:
        g = lam * x
        x = x - (g @ g) / (g @ (lam * g)) * g
        t_gd += 1
    r0 = rt(x0)
    ks = [1, 2, 4, 8, 16, 32, 64, 128]
    steps, rmean = [], []
    for k in ks:
        S, R = [], []
        for seed in range(5):
            rng = np.random.default_rng(10 * k + seed)
            x, t, rs = x0.copy(), 0, []
            while L(x) > target and t < 300000:
                g = lam * x
                r = rt(x)
                rs.append(r)
                x = x - (g @ g) / ((g @ (lam * g)) * (1 + (r + 1) / k)) * zo_grad(g, k, rng)
                t += 1
            S.append(t)
            R.append(np.mean(rs))
        steps.append(float(np.median(S)))
        rmean.append(float(np.median(R)))
    pred = [t_gd * (1 + (r0 + 1) / k) for k in ks]
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, 5.0))
    kk = np.logspace(0, 2.15, 100)
    a.plot(kk, t_gd * (kk + 1) * (1 + (r0 + 1) / kk), color=P["blue_main"], lw=2.5,
           label="predicted from one measurement at the start")
    a.plot(ks, [s * (k + 1) for s, k in zip(steps, ks)], "o-", color=P["red_strong"], ms=9, mec="black", lw=1.5,
           label="simulated (median of 5 runs)")
    a.axhline(t_gd * cB, color=P["gray_dark"], ls="--", lw=2, label="backprop (3 passes per step, assumed)")
    a.set_xscale("log")
    a.set_yscale("log")
    a.set_xlabel("k = probes per step")
    a.set_ylabel("forward passes to reach 1% of initial loss")
    a.legend(fontsize=10.5, loc="center left", bbox_to_anchor=(0.0, 0.3))
    a.set_title("(a) Total compute: prediction vs. simulation", fontsize=14, loc="left")
    gap = [s / p for s, p in zip(steps, pred)]
    b.bar(range(len(ks)), gap, color=P["red_2"], edgecolor="black", lw=1.2)
    for i, v in enumerate(gap):
        b.text(i, v * 1.06, f"{v:.1f}x", ha="center", fontsize=11)
    b.axhline(1, color="black", lw=1.5)
    b.set_yscale("log")
    b.set_ylim(0.7, max(gap) * 1.8)
    b.set_xticks(range(len(ks)))
    b.set_xticklabels(ks)
    b.set_xlabel("k = probes per step")
    b.set_ylabel("simulated steps / predicted steps")
    b.set_title("(b) The simple prediction is too optimistic for small k", fontsize=14, loc="left")
    fig.suptitle(f"Step 4, trajectory level. d = 500, $\\tilde r_0$ = {r0:.1f}, greedy step sizes for both methods. {TAG}.",
                 fontsize=10.5, y=1.02, color=P["gray_dark"])
    SIM["step4"] = {"r_tilde_start": float(r0), "T_gd": t_gd, "cB_assumed": cB, "k": ks, "median_steps": steps,
                    "predicted_steps": [float(v) for v in pred], "gap": [float(v) for v in gap],
                    "mean_r_tilde_along_path": rmean}
    return finalize_figure(fig, out("fig_step4_cost"))


if __name__ == "__main__":
    apply_publication_style()
    for f in (step1_estimator, step2_multiplier, step3_measure, step4_cost):
        print(f()[0])
    json.dump(SIM, open(out("sim_quadratic.json"), "w"), indent=1)
    print(json.dumps(SIM["step4"]))
    print(json.dumps({n: [v["r_tilde"], v["measured"][:3], v["formula"][:3]] for n, v in SIM["step2"].items()}))
    e = np.array([[np.nan if v is None else v for v in r] for r in SIM["step3"]["estimates"]]); print("step3 truth", SIM["step3"]["truth"], "N", SIM["step3"]["N"][::6], "median est", np.nanmedian(e, 0)[::6].round(1), "min/max at last", np.nanmin(e[:, -1]).round(1), np.nanmax(e[:, -1]).round(1))
