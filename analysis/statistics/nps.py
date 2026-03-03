"""NPS (Net Promoter Score) analysis (Chapter 6, Section 3)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis.statistics._field_shared import save_figure

# ---------------------------------------------------------------------------
# NPS computation
# ---------------------------------------------------------------------------


def compute_nps(survey: pd.DataFrame) -> dict[str, float]:
    """Compute NPS = %Promoters (9-10) - %Detractors (0-6)."""
    results: dict[str, float] = {}
    for group in ["persona", "control"]:
        sub = survey[survey["group"] == group]["nps"]
        n = len(sub)
        if n == 0:
            results[group] = 0.0
            continue
        promoters = (sub >= 9).sum() / n * 100
        detractors = (sub <= 6).sum() / n * 100
        results[group] = promoters - detractors
    return results


def compute_nps_categories(survey: pd.DataFrame) -> pd.DataFrame:
    """Categorize NPS responses into promoter/passive/detractor."""
    result = survey[["participant_id", "group", "nps"]].copy()
    conditions = [
        result["nps"] >= 9,
        result["nps"] >= 7,
    ]
    choices = ["Promoter", "Passive"]
    result["nps_category"] = np.select(conditions, choices, default="Detractor")
    return result


def _nps_category_pcts(
    nps_cats: pd.DataFrame,
    group_key: str,
    category: str,
) -> float:
    """Percentage of a given NPS category within a group."""
    sub = nps_cats[nps_cats["group"] == group_key]
    n = len(sub)
    return (sub["nps_category"] == category).sum() / n * 100 if n > 0 else 0


# ---------------------------------------------------------------------------
# Figure 6.3
# ---------------------------------------------------------------------------


def figure_6_3_nps_stacked(survey: pd.DataFrame) -> None:
    """Figure 6.3: NPS by group (stacked bar: promoter/passive/detractor)."""
    nps_cats = compute_nps_categories(survey)
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("white")

    groups = ["Control", "Persona"]
    cat_colors = {"Promoter": "#2ecc71", "Passive": "#f39c12", "Detractor": "#e74c3c"}

    bottoms = np.zeros(len(groups))
    for cat in ["Promoter", "Passive", "Detractor"]:
        pcts = [_nps_category_pcts(nps_cats, k, cat) for k in ["control", "persona"]]
        ax.bar(
            groups,
            pcts,
            bottom=bottoms,
            label=cat,
            color=cat_colors[cat],
            alpha=0.85,
            edgecolor="white",
            linewidth=0.5,
        )
        bottoms += np.array(pcts)

    ax.set_ylabel("Percentage (%)", fontsize=12)
    ax.set_title("Net Promoter Score by Group", fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.2, axis="y")
    ax.set_axisbelow(True)

    nps_vals = compute_nps(survey)
    for i, g_key in enumerate(["control", "persona"]):
        ax.annotate(
            f"NPS: {nps_vals[g_key]:+.0f}",
            (i, 102),
            ha="center",
            fontsize=11,
            fontweight="bold",
        )

    save_figure("fig_6_3_nps_stacked.png")
