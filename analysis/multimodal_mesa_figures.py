"""Generate thesis figures from multi-modal Mesa experiment results."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def generate_all_figures(
    results: list,
    analysis: dict,
    output_dir: Path,
) -> None:
    """Generate all multi-modal Mesa experiment figures."""
    output_dir.mkdir(parents=True, exist_ok=True)

    fig_mode_split(results, analysis, output_dir)
    fig_alignment_comparison(results, analysis, output_dir)
    fig_co2_time_tradeoff(results, output_dir)
    fig_alignment_distribution(results, output_dir)
    fig_mode_preference_actual(analysis, output_dir)
    print(f"All figures saved to {output_dir}")


# ---------------------------------------------------------------------------
# Figure 1: Mode split comparison
# ---------------------------------------------------------------------------


def fig_mode_split(
    results: list,
    analysis: dict,
    output_dir: Path,
) -> None:
    """Stacked bar: walk-only vs multi-modal mode split."""
    modes = ["walk", "bicycle", "scooter", "shuttle", "car"]
    mode_colors = {
        "walk": "#4CAF50",
        "bicycle": "#2196F3",
        "scooter": "#FF9800",
        "shuttle": "#9C27B0",
        "car": "#F44336",
    }

    split = analysis.get("avg_mode_split", {})
    mm_vals = [split.get(m, 0) for m in modes]
    walk_vals = [1.0, 0, 0, 0, 0]  # walk-only baseline

    fig, ax = plt.subplots(figsize=(8, 5))

    x = np.array([0, 1])
    bottom_w = np.zeros(2)

    for i, mode in enumerate(modes):
        vals = [walk_vals[i], mm_vals[i]]
        color = mode_colors[mode]
        ax.bar(
            x,
            vals,
            bottom=bottom_w,
            label=mode.capitalize(),
            color=color,
            width=0.5,
            edgecolor="white",
            linewidth=0.5,
        )
        bottom_w += vals

    ax.set_xticks(x)
    ax.set_xticklabels(["Walk-Only\n(Baseline)", "Multi-Modal\n(Persona-Aware)"])
    ax.set_ylabel("Mode Share")
    ax.set_title("Transport Mode Split: Walk-Only vs Multi-Modal")
    ax.legend(loc="upper right")
    ax.set_ylim(0, 1.05)

    plt.tight_layout()
    path = output_dir / "fig_mesa_mode_split.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 2: Alignment comparison
# ---------------------------------------------------------------------------


def fig_alignment_comparison(
    results: list,
    analysis: dict,
    output_dir: Path,
) -> None:
    """Bar chart: alignment scores for walk-only vs multi-modal."""
    d = analysis.get("avg_alignment", {})
    if not d:
        return

    fig, ax = plt.subplots(figsize=(7, 5))

    labels = ["Walk-Only", "Multi-Modal"]
    means = [d["walk_mean"], d["mm_mean"]]
    stds = [d["walk_std"], d["mm_std"]]
    colors = ["#78909C", "#26A69A"]

    bars = ax.bar(
        labels,
        means,
        yerr=stds,
        capsize=5,
        color=colors,
        edgecolor="white",
        linewidth=0.5,
        width=0.5,
    )

    # Annotate effect size
    sig = (
        "***"
        if d["p_value"] < 0.001
        else ("**" if d["p_value"] < 0.01 else ("*" if d["p_value"] < 0.05 else "ns"))
    )
    ax.text(
        0.5,
        max(means) * 1.08,
        f"Cohen's d = {d['cohens_d']:+.3f} {sig}",
        ha="center",
        fontsize=11,
        style="italic",
    )

    ax.set_ylabel("Mean Alignment Score")
    ax.set_title("Route-Persona Alignment: Walk-Only vs Multi-Modal")
    ax.set_ylim(0, min(max(means) * 1.25, 1.0))

    plt.tight_layout()
    path = output_dir / "fig_mesa_alignment_comparison.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 3: CO2 vs time trade-off
# ---------------------------------------------------------------------------


def fig_co2_time_tradeoff(results: list, output_dir: Path) -> None:
    """Scatter: avg time vs avg CO2 per run, colored by condition."""
    walk = [r for r in results if r.condition == "walk_only"]
    mm = [r for r in results if r.condition == "multimodal"]

    fig, ax = plt.subplots(figsize=(7, 5))

    ax.scatter(
        [r.avg_time_s for r in walk],
        [r.avg_co2_g for r in walk],
        c="#78909C",
        label="Walk-Only",
        s=60,
        alpha=0.8,
        edgecolors="white",
    )
    ax.scatter(
        [r.avg_time_s for r in mm],
        [r.avg_co2_g for r in mm],
        c="#FF9800",
        label="Multi-Modal",
        s=60,
        alpha=0.8,
        edgecolors="white",
    )

    ax.set_xlabel("Average Trip Time (s)")
    ax.set_ylabel("Average CO₂ per Trip (g)")
    ax.set_title("Time-Emission Trade-off by Condition")
    ax.legend()
    ax.grid(alpha=0.3)

    plt.tight_layout()
    path = output_dir / "fig_mesa_co2_time_tradeoff.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 4: Alignment distribution
# ---------------------------------------------------------------------------


def fig_alignment_distribution(results: list, output_dir: Path) -> None:
    """Box plot: alignment distributions for both conditions."""
    walk_aligns = [r.avg_alignment for r in results if r.condition == "walk_only"]
    mm_aligns = [r.avg_alignment for r in results if r.condition == "multimodal"]

    fig, ax = plt.subplots(figsize=(6, 5))

    bp = ax.boxplot(
        [walk_aligns, mm_aligns],
        labels=["Walk-Only", "Multi-Modal"],
        patch_artist=True,
        widths=0.4,
    )
    bp["boxes"][0].set_facecolor("#78909C")
    bp["boxes"][1].set_facecolor("#26A69A")

    for box in bp["boxes"]:
        box.set_alpha(0.7)

    ax.set_ylabel("Alignment Score (per run)")
    ax.set_title("Alignment Score Distribution Across Runs")
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = output_dir / "fig_mesa_alignment_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 5: Mode preference radar (actual usage)
# ---------------------------------------------------------------------------


def fig_mode_preference_actual(analysis: dict, output_dir: Path) -> None:
    """Radar chart of actual mode usage from multi-modal runs."""
    split = analysis.get("avg_mode_split", {})
    if not split:
        return

    modes = ["walk", "bicycle", "scooter", "shuttle", "car"]
    labels = [m.capitalize() for m in modes]
    values = [split.get(m, 0) for m in modes]
    values.append(values[0])  # close the polygon

    angles = np.linspace(0, 2 * np.pi, len(modes), endpoint=False).tolist()
    angles.append(angles[0])

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={"polar": True})
    ax.fill(angles, values, alpha=0.25, color="#26A69A")
    ax.plot(angles, values, color="#26A69A", linewidth=2)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_title("Actual Mode Usage (Multi-Modal Simulation)", pad=20)

    plt.tight_layout()
    path = output_dir / "fig_mesa_mode_radar.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")
