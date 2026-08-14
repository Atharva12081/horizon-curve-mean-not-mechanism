"""House figure style matching paper3/paper/premium.sty.

Figures are rendered through pdflatex with XCharter/newtxmath, the same type
system as the manuscript. Colours are semantic, colour-blind-safe, and remain
stable across the paper.
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("pgf")
import matplotlib.pyplot as plt  # noqa: E402


PAPER = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "paper"))
TEXTWIDTH = 6.0

C = {
    "mean": "#2F5D8C",
    "persistent": "#B5443C",
    "repeat": "#17706E",
    "cross": "#B07A28",
    "reference": "#9BA1A8",
    "ink": "#22222B",
    "light": "#E8E8EA",
    "purple": "#6F5192",
}


def apply_style():
    preamble = "\n".join([
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{amsmath}",
        r"\usepackage{XCharter}",
        r"\usepackage[charter,vvarbb,scaled=1.02]{newtxmath}",
    ])
    plt.rcParams.update({
        "pgf.texsystem": "pdflatex",
        "pgf.rcfonts": False,
        "pgf.preamble": preamble,
        "font.family": "serif",
        "font.size": 8.4,
        "axes.labelsize": 8.8,
        "axes.titlesize": 9.0,
        "xtick.labelsize": 7.6,
        "ytick.labelsize": 7.6,
        "legend.fontsize": 7.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.6,
        "axes.edgecolor": "#4A4A52",
        "axes.axisbelow": True,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.color": "#4A4A52",
        "ytick.color": "#4A4A52",
        "grid.color": C["light"],
        "grid.linewidth": 0.45,
        "lines.linewidth": 1.15,
        "lines.markersize": 3.0,
        "legend.frameon": False,
        "savefig.dpi": 600,
    })


def size(aspect=0.55):
    return TEXTWIDTH, TEXTWIDTH * aspect


def save(fig, filename):
    out = os.path.join(PAPER, "figures", filename)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.035)
    plt.close(fig)
    print(f"wrote {out}")

