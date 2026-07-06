"""
figures.py — Figuras 4 e 5 (scatter real x previsto para SES/DES/OES).
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = {"SES": "#1f77b4", "DES": "#d62728", "OES": "#2ca02c", "OES-pond": "#9467bd"}


def _trend(ax, x, y, color):
    """Reta de tendencia linear (least squares)."""
    if len(x) >= 2 and np.std(x) > 0:
        a, b = np.polyfit(x, y, 1)
        xs = np.linspace(min(x), max(x), 100)
        ax.plot(xs, a * xs + b, color=color, lw=1.5)


def scatter_fig(path, title, ens_train, ens_test, y_train, y_test):
    """Fig 4/5: (a) Training e (b) Testing — Actual (x) vs Predicted (y)."""
    fig, axes = plt.subplots(2, 1, figsize=(7, 10))
    for ax, (subtitle, ens, ytrue) in zip(
            axes, [("(a) Training", ens_train, y_train),
                   ("(b) Testing", ens_test, y_test)]):
        for name in ["SES", "DES", "OES", "OES-pond"]:
            if name not in ens:
                continue
            ax.scatter(ytrue, ens[name], s=22, alpha=0.7,
                       color=COLORS[name], label=name)
            _trend(ax, ytrue, ens[name], COLORS[name])
        ax.set_xlabel("Actual"); ax.set_ylabel("Predicted")
        ax.set_title(subtitle); ax.legend(loc="upper left", fontsize=8)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
