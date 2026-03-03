"""SUS (System Usability Scale) analysis (Chapter 6, Section 2)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis.statistics._field_shared import COLORS, save_figure

# ---------------------------------------------------------------------------
# SUS computation
# ---------------------------------------------------------------------------


def compute_sus_scores(survey: pd.DataFrame) -> pd.DataFrame:
    """Compute SUS scores using the standard Brooke (1996) formula.

    Odd items (1,3,5,7,9): contribution = item_score - 1
    Even items (2,4,6,8,10): contribution = 5 - item_score
    SUS = sum_of_contributions * 2.5
    """
    result = survey[["participant_id", "group"]].copy()
    contributions = np.zeros(len(survey))

    for i in range(1, 11):
        col = f"sus_{i}"
        if i % 2 == 1:  # odd items
            contributions += survey[col].values - 1
        else:  # even items
            contributions += 5 - survey[col].values

    result["sus_score"] = contributions * 2.5
    return result


# ---------------------------------------------------------------------------
# Figure 6.2
# ---------------------------------------------------------------------------


def figure_6_2_sus_violin(sus: pd.DataFrame) -> None:
    """Figure 6.2: SUS score distribution by group (violin plot)."""
    persona_sus = sus[sus["group"] == "persona"]["sus_score"].values
    control_sus = sus[sus["group"] == "control"]["sus_score"].values

    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor("white")

    parts = ax.violinplot(
        [control_sus, persona_sus],
        positions=[1, 2],
        showmeans=True,
        showmedians=True,
    )

    for i, pc in enumerate(parts["bodies"]):
        color = COLORS["control"] if i == 0 else COLORS["persona"]
        pc.set_facecolor(color)
        pc.set_alpha(0.6)

    ax.set_xticks([1, 2])
    ax.set_xticklabels(["Control", "Persona"], fontsize=12)
    ax.set_ylabel("SUS Score", fontsize=12)
    ax.set_title(
        "System Usability Scale by Group",
        fontsize=14,
        fontweight="bold",
    )
    ax.axhline(y=68, color="gray", linestyle="--", alpha=0.5, label="Industry avg (68)")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.2, axis="y")

    save_figure("fig_6_2_sus_violin.png")
