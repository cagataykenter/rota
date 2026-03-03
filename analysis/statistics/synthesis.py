"""Cross-experiment synthesis: simulation vs field (Chapter 6, Section 7)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from analysis.statistics._field_shared import CLUSTER_COLORS, SIM_OUTPUT_DIR, save_figure

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------


def _load_sim_archetype_alignment() -> pd.Series | None:
    """Load simulation alignment means per archetype, or None if unavailable."""
    sim_path = SIM_OUTPUT_DIR / "agent_results.csv"
    if not sim_path.exists():
        print("  [SKIP] fig_6_6: simulation output not found")
        return None

    sim = pd.read_csv(sim_path)
    sim_persona = sim[sim["condition"] == "persona"]

    if "cluster_label" not in sim_persona.columns:
        print("  [SKIP] fig_6_6: no cluster_label in simulation data")
        return None

    return sim_persona.groupby("cluster_label")["avg_alignment"].mean()


def _plot_sim_vs_field_scatter(
    ax: plt.Axes,
    common: list[str],
    sim_vals: np.ndarray,
    field_vals: np.ndarray,
    r: float,
    p: float,
) -> None:
    """Draw scatter points, trend line, and labels on axis."""
    for i, arch in enumerate(common):
        color = CLUSTER_COLORS[i % len(CLUSTER_COLORS)]
        ax.scatter(sim_vals[i], field_vals[i], s=120, color=color, zorder=5)
        ax.annotate(
            arch,
            (sim_vals[i], field_vals[i]),
            textcoords="offset points",
            xytext=(8, 8),
            fontsize=9,
        )

    z = np.polyfit(sim_vals, field_vals, 1)
    x_line = np.linspace(sim_vals.min(), sim_vals.max(), 100)
    ax.plot(x_line, np.polyval(z, x_line), "--", color="gray", alpha=0.6)

    ax.set_xlabel("Simulation Alignment Score", fontsize=12)
    ax.set_ylabel("Field Deviation Score", fontsize=12)
    ax.set_title(
        f"Simulation vs Field Study (r={r:.3f}, p={p:.4f})",
        fontsize=14,
        fontweight="bold",
    )
    ax.grid(True, alpha=0.2)


# ---------------------------------------------------------------------------
# Figure 6.6
# ---------------------------------------------------------------------------


def figure_6_6_sim_vs_field(dev: pd.DataFrame) -> None:
    """Figure 6.6: Simulation alignment vs field deviation scatter."""
    sim_by_arch = _load_sim_archetype_alignment()
    if sim_by_arch is None:
        return

    field_by_arch = dev.groupby("archetype")["deviation"].mean()
    common = sorted(set(sim_by_arch.index) & set(field_by_arch.index))
    if len(common) < 3:
        print(f"  [SKIP] fig_6_6: only {len(common)} common archetypes")
        return

    sim_vals = np.array([sim_by_arch[a] for a in common])
    field_vals = np.array([field_by_arch[a] for a in common])
    r, p = stats.pearsonr(sim_vals, field_vals)

    fig, ax = plt.subplots(figsize=(8, 7))
    fig.patch.set_facecolor("white")
    _plot_sim_vs_field_scatter(ax, common, sim_vals, field_vals, r, p)
    save_figure("fig_6_6_sim_vs_field.png")
