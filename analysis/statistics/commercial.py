"""Commercial viability analysis (Chapter 6, Section 4)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis.statistics._field_shared import (
    ARCHETYPE_LABELS,
    CLUSTER_COLORS,
    COMMERCIAL_ITEMS,
    COMMERCIAL_LABELS,
    save_figure,
)

# ---------------------------------------------------------------------------
# Commercial computation
# ---------------------------------------------------------------------------


def analyze_commercial(survey: pd.DataFrame) -> pd.DataFrame:
    """Descriptive statistics for 8 commercial viability items."""
    rows: list[dict] = []
    for i, label in enumerate(COMMERCIAL_LABELS, 1):
        col = f"commercial_{i}"
        vals = survey[col]
        rows.append(
            {
                "Item": label,
                "Mean": round(vals.mean(), 2),
                "SD": round(vals.std(), 2),
                "Median": vals.median(),
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Figure 6.4
# ---------------------------------------------------------------------------


def figure_6_4_commercial_radar(survey: pd.DataFrame) -> None:
    """Figure 6.4: Commercial viability radar by archetype."""
    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw={"projection": "polar"})
    fig.patch.set_facecolor("white")

    n_items = len(COMMERCIAL_ITEMS)
    angles = np.linspace(0, 2 * np.pi, n_items, endpoint=False).tolist()
    angles += angles[:1]

    archetypes = [a for a in ARCHETYPE_LABELS if a in survey["archetype"].values]
    if not archetypes:
        archetypes = survey["archetype"].dropna().unique().tolist()

    for i, arch in enumerate(archetypes):
        sub = survey[survey["archetype"] == arch]
        means = [sub[c].mean() for c in COMMERCIAL_ITEMS]
        means += means[:1]
        color = CLUSTER_COLORS[i % len(CLUSTER_COLORS)]
        ax.fill(angles, means, alpha=0.12, color=color)
        ax.plot(angles, means, linewidth=2, color=color, label=arch)

    short_labels = [lbl.replace(" ", "\n") if len(lbl) > 10 else lbl for lbl in COMMERCIAL_LABELS]
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(short_labels, fontsize=9, fontweight="bold")
    ax.set_ylim(0, 5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=9, color="gray")
    ax.set_title(
        "Commercial Viability by Persona Archetype",
        fontsize=13,
        fontweight="bold",
        pad=25,
    )
    ax.legend(loc="upper right", bbox_to_anchor=(1.4, 1.1), fontsize=9)

    save_figure("fig_6_4_commercial_radar.png")
