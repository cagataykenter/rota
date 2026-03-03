"""Custom satisfaction items analysis (Chapter 6, Section 5)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis.statistics._field_shared import COLORS, CUSTOM_ITEMS, CUSTOM_LABELS, save_figure

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _grouped_bar_stats(
    survey: pd.DataFrame,
    items: list[str],
    group: str,
) -> tuple[list[float], list[float]]:
    """Compute means and SEMs for a list of survey items within a group."""
    sub = survey[survey["group"] == group]
    return [sub[c].mean() for c in items], [sub[c].sem() for c in items]


# ---------------------------------------------------------------------------
# Figure 6.5
# ---------------------------------------------------------------------------


def figure_6_5_satisfaction_bars(survey: pd.DataFrame) -> None:
    """Figure 6.5: Custom satisfaction items comparison (grouped bar)."""
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("white")

    x = np.arange(len(CUSTOM_ITEMS))
    width = 0.35

    ctrl_means, ctrl_sems = _grouped_bar_stats(survey, CUSTOM_ITEMS, "control")
    pers_means, pers_sems = _grouped_bar_stats(survey, CUSTOM_ITEMS, "persona")

    ax.bar(
        x - width / 2,
        ctrl_means,
        width,
        yerr=ctrl_sems,
        capsize=4,
        label="Control",
        color=COLORS["control"],
        alpha=0.85,
    )
    ax.bar(
        x + width / 2,
        pers_means,
        width,
        yerr=pers_sems,
        capsize=4,
        label="Persona",
        color=COLORS["persona"],
        alpha=0.85,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(CUSTOM_LABELS, fontsize=10, rotation=15, ha="right")
    ax.set_ylabel("Mean Rating (1-5)", fontsize=12)
    ax.set_title("Satisfaction Items by Group", fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.2, axis="y")
    ax.set_axisbelow(True)
    ax.set_ylim(0, 5.5)

    save_figure("fig_6_5_satisfaction_bars.png")
