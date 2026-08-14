"""Generate the house-style narrative figures and core LaTeX macros.

Every measured panel reads canonical JSON outputs. The schematic contains no
measurement and is labelled accordingly. The generated macros keep headline
numbers in the abstract and prose tied to the analysis pipeline.
"""

from __future__ import annotations

import json
import os

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

from common import ORDER, SHORT
from figure_style import C, PAPER, apply_style, save, size


HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")


def read(name):
    with open(os.path.join(RESULTS, name), encoding="utf-8") as stream:
        return json.load(stream)


def panel_label(ax, label, title):
    ax.text(0.0, 1.04, rf"\textbf{{{label}}} {title}", transform=ax.transAxes,
            ha="left", va="bottom", fontsize=8.8)


def story_schematic():
    fig = plt.figure(figsize=size(0.47))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.02, 1.14, 0.86], wspace=0.34)

    # (a) A cross-sectional mean.
    ax = fig.add_subplot(gs[0, 0])
    t = np.linspace(0, 1, 200)
    curve = np.exp(-2.3 * t**0.62)
    ax.plot(t, curve, color=C["mean"], lw=1.8)
    sample_t = np.array([0.08, 0.20, 0.34, 0.49, 0.66, 0.84])
    sample_y = np.exp(-2.3 * sample_t**0.62)
    ax.scatter(sample_t, sample_y, s=13, color=C["mean"], zorder=3)
    ax.fill_between(t, curve - 0.025, curve + 0.025, color=C["mean"], alpha=0.12)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.set_xticks([0, 0.5, 1.0], [r"short", "", r"long"])
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_xlabel(r"task length $T$")
    ax.set_ylabel(r"mean success $m(T)$")
    ax.grid(axis="y")
    panel_label(ax, "(a)", "one run reveals a mean")
    ax.text(0.53, 0.76, r"same $m(T)$", color=C["mean"], fontsize=7.4)

    # (b) Same mean, different repeat structure.
    ax = fig.add_subplot(gs[0, 1])
    ax.set_xlim(0, 4.6)
    ax.set_ylim(-0.55, 6.45)
    ax.axis("off")
    panel_label(ax, "(b)", "repeats reveal the mechanism")

    def tiles(y0, matrix, title, subtitle, verdict, color):
        ax.text(0.0, y0 + 1.48, title, fontsize=7.8, fontweight="bold", color=color)
        ax.text(0.0, y0 + 1.12, subtitle, fontsize=6.7, color="#4A4A52")
        for row in range(matrix.shape[0]):
            for col in range(matrix.shape[1]):
                face = C["repeat"] if matrix[row, col] else "white"
                edge = C["repeat"] if matrix[row, col] else C["reference"]
                ax.add_patch(Rectangle((0.18 + col * 0.61, y0 - row * 0.43),
                                       0.43, 0.31, facecolor=face,
                                       edgecolor=edge, lw=0.65))
        ax.text(3.02, y0 - 0.58, verdict, fontsize=6.8, ha="left",
                va="center", color=color)

    fresh = np.array([[1, 0, 1, 0], [0, 1, 0, 1], [1, 1, 0, 0], [0, 0, 1, 1]])
    fixed = np.array([[1, 1, 1, 1], [1, 1, 1, 1], [0, 0, 0, 0], [0, 0, 0, 0]])
    tiles(4.45, fresh, "fresh-draw reading", r"$p_i=m(T_i)$",
          "mixed\npairs", C["mean"])
    tiles(1.20, fixed, "persistent-task reading", r"$p_i$ varies across tasks",
          "repeat\npairs", C["persistent"])

    # (c) Exact first-retry implication.
    ax = fig.add_subplot(gs[0, 2])
    ax.bar([0, 1], [1.0, 0.30], width=0.62,
           color=[C["reference"], C["persistent"]])
    ax.set_xticks([0, 1], ["fresh\ndraws", "persistent\ntasks"])
    ax.set_ylim(0, 1.08)
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_ylabel("relative second-attempt gain")
    ax.grid(axis="y")
    panel_label(ax, "(c)", "retry value changes")
    ax.annotate(r"factor $1-\rho$", xy=(1, 0.30), xytext=(0.82, 0.64),
                arrowprops=dict(arrowstyle="->", lw=0.7, color=C["persistent"]),
                ha="center", color=C["persistent"], fontsize=7.4)

    fig.text(0.5, -0.01,
             r"one attempt: $\mathbb{E}[p\mid T]$ only"
             r"$\qquad\longrightarrow\qquad$"
             r"repeated attempts: $\mathbb{E}[p^r\mid T]$, $r\leq n$"
             r"$\qquad\longrightarrow\qquad$"
             r"$\Delta_2=m(1-m)(1-\rho)$",
             ha="center", va="top", fontsize=7.6)
    save(fig, "story_schematic.pdf")


def core_evidence(q0, q3, q3b):
    fig, axes = plt.subplots(1, 2, figsize=size(0.72), sharey=True,
                             gridspec_kw={"width_ratios": [1.0, 1.08],
                                          "wspace": 0.10})
    y = np.arange(len(ORDER))[::-1]

    ax = axes[0]
    rho = np.array([q0[m]["rho"]["isotonic"] for m in ORDER])
    ci = np.array([q0[m]["cluster_intervals"]["isotonic"]["rho_ci"] for m in ORDER])
    ax.errorbar(rho, y, xerr=np.vstack([rho - ci[:, 0], ci[:, 1] - rho]),
                fmt="o", color=C["persistent"], ecolor=C["persistent"],
                capsize=1.8, lw=0.9)
    ax.axvline(0, color=C["reference"], lw=0.8)
    ax.axvline(rho.mean(), color=C["persistent"], lw=0.9, ls="--")
    ax.text(rho.mean() + 0.025, len(ORDER) - 0.25,
            rf"mean ${rho.mean():.3f}$", color=C["persistent"], fontsize=7.0)
    ax.set_yticks(y, [SHORT[m] for m in ORDER])
    ax.set_xlim(-0.02, 1.42)
    ax.set_xlabel(r"persistence $\widehat\rho$ [95\% CI]")
    ax.grid(axis="x")
    panel_label(ax, "(a)", "persistent task variation is large")

    ax = axes[1]
    own = np.array([
        q3[m]["predictors"]["empirical_bayes"]["delta_logscore_vs_weibull"]
        for m in ORDER
    ])
    own_ci = np.array([
        q3[m]["predictors"]["empirical_bayes"]["delta_logscore_cluster_ci"]
        for m in ORDER
    ])
    cross = np.array([
        q3b[m]["predictors"]["cross_only"]["delta_logscore_vs_weibull"]
        for m in ORDER
    ])
    cross_ci = np.array([
        q3b[m]["predictors"]["cross_only"]["delta_logscore_vs_weibull_cluster_ci"]
        for m in ORDER
    ])
    ax.errorbar(own, y + 0.13,
                xerr=np.vstack([own - own_ci[:, 0], own_ci[:, 1] - own]),
                fmt="o", color=C["repeat"], ecolor=C["repeat"], capsize=1.5,
                lw=0.85, label="own-task probes")
    ax.errorbar(cross, y - 0.13,
                xerr=np.vstack([cross - cross_ci[:, 0], cross_ci[:, 1] - cross]),
                fmt="s", color=C["cross"], ecolor=C["cross"], capsize=1.5,
                lw=0.85, label="other models, zero target attempts")
    ax.axvline(0, color=C["reference"], lw=0.8)
    ax.set_xlim(-0.03, 0.43)
    ax.set_xlabel("held-out log-score gain / attempt")
    ax.grid(axis="x")
    panel_label(ax, "(b)", "task information predicts unseen attempts")
    handles, labels = ax.get_legend_handles_labels()
    ax.tick_params(axis="y", left=False, labelleft=False)
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False,
               fontsize=6.8, handlelength=1.2, bbox_to_anchor=(0.69, -0.01))
    save(fig, "core_evidence.pdf")


def retry_bounds(q6):
    fig = plt.figure(figsize=size(0.56))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.12, 1.0, 1.0], wspace=0.34)

    ax = fig.add_subplot(gs[0, 0])
    iid, identified = [], []
    for model in ORDER:
        item = q6[model]
        m = item["moments"][0]
        iid.append(m * (1 - m))
        identified.append(item["observed_pass"]["2"] - m)
    iid, identified = np.asarray(iid), np.asarray(identified)
    ax.plot([0, 0.27], [0, 0.27], color=C["reference"], ls="--", lw=1,
            label="fresh-draw prediction")
    shades = plt.get_cmap("Blues")(np.linspace(0.42, 0.92, len(ORDER)))
    ax.scatter(iid, identified, c=shades, s=17, edgecolors="white", linewidths=0.35)
    # Compact point offsets keep the two callouts clear of the data cloud and
    # stable if the panel limits change during layout work.
    callout = dict(arrowstyle="-", color=C["mean"], lw=0.55,
                   shrinkA=1.5, shrinkB=1.5)
    ax.annotate(SHORT[ORDER[0]], (iid[0], identified[0]),
                xytext=(-17, 15), textcoords="offset points",
                ha="left", va="bottom", fontsize=6.2, color=C["mean"],
                arrowprops=callout)
    ax.annotate("frontier", (iid[-1], identified[-1]),
                xytext=(-8, -4), textcoords="offset points",
                ha="right", va="top", fontsize=6.2, color=C["mean"],
                arrowprops=callout)
    ax.set_xlim(0, 0.27)
    ax.set_ylim(0, 0.27)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("fresh-draw second-attempt gain")
    ax.set_ylabel("repeat-identified gain")
    ax.grid(True)
    panel_label(ax, "(a)", "the first retry is smaller")

    for slot, model, color, title in [
        (gs[0, 1], ORDER[0], C["mean"], "GPT-4 (1106)"),
        (gs[0, 2], ORDER[-2], C["persistent"], "Claude Opus 4.6"),
    ]:
        ax = fig.add_subplot(slot)
        item = q6[model]
        x_obs = np.arange(1, 5)
        y_obs = np.array([item["observed_pass"][str(k)] for k in x_obs])
        x = np.arange(5, 51)
        lo = np.array([item["pass_bounds"][str(k)][0] for k in x])
        hi = np.array([item["pass_bounds"][str(k)][1] for k in x])
        homogeneous = np.array([item["homogeneous_pass"][str(k)] for k in range(1, 51)])
        # At k=4 the identified set collapses to the observed point. Starting
        # the ribbon there keeps the k>=5 bounds visually connected without
        # implying additional observations.
        x_band = np.r_[4, x]
        lo_band = np.r_[y_obs[-1], lo]
        hi_band = np.r_[y_obs[-1], hi]
        ax.fill_between(x_band, lo_band, hi_band, color=color, alpha=0.18,
                        label="95% identified-set CI")
        ax.plot(np.arange(1, 51), homogeneous, color=C["reference"], ls="--",
                label="fresh-draw extrapolation")
        ax.scatter(x_obs, y_obs, color=color, s=15, zorder=3,
                   label=r"identified, $k\leq4$")
        # Log spacing gives the four identified attempts room to breathe while
        # retaining the scientifically important long horizon at k=50.
        ax.set_xscale("log")
        # Leave room for the complete k=1 marker instead of clipping it on the
        # left spine.
        ax.set_xlim(0.86, 50)
        ax.set_ylim(0, 1.03)
        ax.set_xticks([1, 2, 4, 10, 50], ["1", "2", "4", "10", "50"])
        ax.minorticks_off()
        ax.set_yticks([0, 0.5, 1.0])
        ax.set_xlabel("attempts $k$")
        ax.grid(axis="y")
        panel_label(ax, "(b)" if model == ORDER[0] else "(c)", title)
    axes = fig.axes
    axes[2].tick_params(axis="y", labelleft=False)
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.69, 0.015),
               ncol=3, frameon=False, fontsize=5.8, handlelength=1.25,
               columnspacing=1.0)
    fig.subplots_adjust(bottom=0.24)
    save(fig, "retry_identification.pdf")


def replication(q7):
    submissions = list(q7["submissions"].values())
    submissions.sort(key=lambda row: row["rho"])
    rho = np.array([row["rho"] for row in submissions])
    ci = np.array([row["task_bootstrap_ci"] for row in submissions])
    y = np.arange(len(rho))
    fig, ax = plt.subplots(figsize=size(0.52))
    ax.errorbar(rho, y, xerr=np.vstack([rho - ci[:, 0], ci[:, 1] - rho]),
                fmt="o", color=C["purple"], ecolor=C["purple"], capsize=1.4,
                lw=0.8)
    ax.axvline(q7["summary"]["mean_rho"], color=C["purple"], ls="--", lw=1)
    ax.text(q7["summary"]["mean_rho"] + 0.02, len(y) - 0.7,
            rf"mean ${q7['summary']['mean_rho']:.3f}$", color=C["purple"],
            fontsize=7.2)
    ax.axvline(0, color=C["reference"], lw=0.8)
    ax.set_xlim(0, 1.18)
    ax.set_ylim(-0.8, len(y) - 0.2)
    ax.set_yticks(y, [str(i + 1) for i in y])
    ax.set_xlabel(r"Terminal-Bench persistence $\widehat\rho$ [95\% CI]")
    ax.set_ylabel("eligible submission")
    ax.grid(axis="x")
    panel_label(ax, "", "independent-benchmark persistence replication")
    save(fig, "terminal_replication.pdf")


def design_widths(q6_design):
    designs = q6_design["designs"]
    n = np.array([row["attempts"] for row in designs])
    fig, axes = plt.subplots(1, 2, figsize=size(0.38), sharey=True)
    for ax, key, title in [
        (axes[0], "near_zero_0_10", r"$\Pr(p\leq0.10)$"),
        (axes[1], "pass_50", "pass@50"),
    ]:
        max_t = np.array([row["expected_95pct_max_t_tube"][key]["width"]
                          for row in designs])
        oracle = np.array([row["oracle_moment_bounds"][key]["width"]
                           for row in designs])
        ax.plot(n, max_t, "o-", color=C["persistent"], label="expected max-$t$ tube")
        ax.plot(n, oracle, "s--", color=C["mean"], label="oracle moments")
        ax.set_xticks(n)
        ax.set_xlabel("attempts per task")
        ax.set_title(title)
        ax.grid(axis="y")
    axes[0].set_ylabel("identified-set width")
    axes[0].set_ylim(0, 0.68)
    axes[1].legend(loc="upper right", fontsize=6.5)
    save(fig, "repeat_budget_design.pdf")


def write_macros(q0, q3, q3b, q4, q5, q6, q7, q15):
    rho = np.array([q0[m]["rho"]["isotonic"] for m in ORDER])
    rho_pos = sum(q0[m]["cluster_intervals"]["isotonic"]["rho_ci"][0] > 0
                  for m in ORDER)
    own = np.array([q3[m]["predictors"]["empirical_bayes"]["delta_logscore_vs_weibull"]
                    for m in ORDER])
    own_pos = sum(q3[m]["predictors"]["empirical_bayes"]["delta_logscore_cluster_ci"][0] > 0
                  for m in ORDER)
    cross = np.array([q3b[m]["predictors"]["cross_only"]["delta_logscore_vs_weibull"]
                      for m in ORDER])
    cross_pos = sum(q3b[m]["predictors"]["cross_only"]["delta_logscore_vs_weibull_cluster_ci"][0] > 0
                    for m in ORDER)
    brier_w = np.mean([q3[m]["predictors"]["weibull"]["heldout_brier"] for m in ORDER])
    brier_eb = np.mean([q3[m]["predictors"]["empirical_bayes"]["heldout_brier"] for m in ORDER])
    tail_up = np.array([q6[m]["near_zero_mass_bounds"]["0.10"][1] for m in ORDER])
    pass_lo = np.array([q6[m]["pass_bounds"]["50"][0] for m in ORDER])
    iid_gain, observed_gain = [], []
    for m in ORDER:
        mean = q6[m]["moments"][0]
        iid_gain.append(mean * (1 - mean))
        observed_gain.append(q6[m]["observed_pass"]["2"] - mean)
    selection = q15["selection"]
    commands = {
        "NumModels": f"{len(ORDER)}",
        "MeanRho": f"{rho.mean():.3f}",
        "RhoPositiveModels": f"{rho_pos}",
        "MeanHeldoutGain": f"{own.mean():.3f}",
        "HeldoutPositiveModels": f"{own_pos}",
        "MeanCrossGain": f"{cross.mean():.3f}",
        "CrossPositiveModels": f"{cross_pos}",
        "WeibullBrier": f"{brier_w:.3f}",
        "EmpiricalBayesBrier": f"{brier_eb:.3f}",
        "NativeRho": f"{q4['summary']['mean_native_binary_rho']:.3f}",
        "TemporalModels": f"{q5['summary']['temporal_supported_models']}",
        "FatalMaxMove": f"{q5['summary']['max_fatal_rho_movement']:.3f}",
        "TerminalSubmissions": f"{q7['summary']['eligible_submissions']}",
        "TerminalMeanRho": f"{q7['summary']['mean_rho']:.3f}",
        "TailUpperMin": f"{tail_up.min():.3f}",
        "TailUpperMax": f"{tail_up.max():.3f}",
        "PassFiftyLowerMin": f"{pass_lo.min():.3f}",
        "PassFiftyLowerMax": f"{pass_lo.max():.3f}",
        "MeanIidSecondGain": f"{np.mean(iid_gain):.3f}",
        "MeanObservedSecondGain": f"{np.mean(observed_gain):.3f}",
        "EligibleCellPercent": f"{100 * selection['eligible_fraction']:.1f}\\%",
    }
    out = os.path.join(PAPER, "generated", "core_macros.tex")
    with open(out, "w", encoding="utf-8") as stream:
        stream.write("% Generated by analysis/make_story_figures.py; do not edit.\n")
        for name, value in commands.items():
            stream.write(rf"\newcommand{{\{name}}}{{{value}}}" + "\n")
    print(f"wrote {out}")


def main():
    print("=== STORY FIGURES: finite-repeat persistence, prediction, and retry identification ===")
    apply_style()
    q0 = read("q0_mean_robust.json")
    q3_full = read("q3_heldout.json")
    q3 = q3_full["models"]
    q3b = read("q3b_crossmodel.json")["models"]
    q4 = read("q4_binarization.json")
    q5 = read("q5_confounds.json")
    q6_full = read("q6_moment_bounds.json")
    q6 = q6_full["models"]
    q7 = read("q7_terminal_bench.json")
    q15 = read("q15_selection_versioning.json")
    q6_design = read("q6_design_repeats.json")

    story_schematic()
    core_evidence(q0, q3, q3b)
    retry_bounds(q6)
    replication(q7)
    design_widths(q6_design)
    write_macros(q0, q3, q3b, q4, q5, q6, q7, q15)


if __name__ == "__main__":
    main()
