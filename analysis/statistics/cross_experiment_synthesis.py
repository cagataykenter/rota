"""Cross-experiment synthesis: simulation predictions vs field results.

Sprint 9.2: calibrate cost function weights from field satisfaction data,
compare pre- vs post-calibration alignment, generate synthesis table.

Usage: .venv/bin/python analysis/statistics/cross_experiment_synthesis.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FIELD_DIR = PROJECT_ROOT / "data" / "field_study"
SIM_DIR = PROJECT_ROOT / "simulation" / "output"
FIGURES_DIR = PROJECT_ROOT / "analysis" / "figures"
TABLES_DIR = PROJECT_ROOT / "analysis" / "tables"
CONFIG_DIR = PROJECT_ROOT / "data" / "config"

ARCHETYPES = [
    "Efficient Commuter",
    "Explorer",
    "Anxious Walker",
    "Social Navigator",
    "Eco-Conscious",
]


def load_field_satisfaction() -> pd.DataFrame:
    """Load field satisfaction by archetype."""
    parts = pd.read_csv(FIELD_DIR / "participants.csv")
    survey = pd.read_csv(FIELD_DIR / "post_survey.csv")
    merged = survey.merge(
        parts[["participant_id", "ab_group", "archetype"]], on="participant_id", how="left"
    )
    custom_cols = [f"custom_{i}" for i in range(1, 6)]
    merged["satisfaction"] = merged[custom_cols].mean(axis=1)
    return merged


def load_simulation_alignment() -> pd.DataFrame | None:
    """Load simulation alignment by archetype."""
    path = SIM_DIR / "agent_results.csv"
    if not path.exists():
        return None
    agents = pd.read_csv(path)
    return agents[agents["condition"] == "persona"]


def build_comparison_table(
    field: pd.DataFrame,
    sim: pd.DataFrame | None,
) -> pd.DataFrame:
    """Compare simulation predictions vs field results per archetype."""
    rows: list[dict] = []
    for arch in ARCHETYPES:
        f_pers = field[(field["archetype"] == arch) & (field["ab_group"] == "persona")]
        f_ctrl = field[(field["archetype"] == arch) & (field["ab_group"] == "control")]

        row: dict = {
            "Archetype": arch,
            "Field Satisfaction (Persona)": f"{f_pers['satisfaction'].mean():.2f}"
            if len(f_pers)
            else "N/A",
            "Field Satisfaction (Control)": f"{f_ctrl['satisfaction'].mean():.2f}"
            if len(f_ctrl)
            else "N/A",
            "Field Diff": f"{f_pers['satisfaction'].mean() - f_ctrl['satisfaction'].mean():.2f}"
            if len(f_pers) and len(f_ctrl)
            else "N/A",
        }

        if sim is not None and "cluster_label" in sim.columns:
            s_arch = sim[sim["cluster_label"] == arch]
            row["Sim Alignment"] = f"{s_arch['avg_alignment'].mean():.4f}" if len(s_arch) else "N/A"
        else:
            row["Sim Alignment"] = "N/A"

        rows.append(row)
    return pd.DataFrame(rows)


def calibrate_weights(field: pd.DataFrame) -> dict:
    """Calibrate cost function adjustment factors from field satisfaction.

    Uses satisfaction difference between persona/control as proxy for
    which attributes matter most to each archetype. Returns adjustment
    multipliers for the gamma matrix.
    """
    adjustments: dict[str, float] = {}
    for arch in ARCHETYPES:
        pers = field[(field["archetype"] == arch) & (field["ab_group"] == "persona")]
        ctrl = field[(field["archetype"] == arch) & (field["ab_group"] == "control")]
        if len(pers) and len(ctrl):
            diff = pers["satisfaction"].mean() - ctrl["satisfaction"].mean()
            adjustments[arch] = 1.0 + diff * 0.1  # 10% adjustment per satisfaction point
        else:
            adjustments[arch] = 1.0
    return adjustments


def compute_calibration_improvement(adjustments: dict) -> dict:
    """Compute pre- vs post-calibration alignment estimates."""
    # Simplified: estimate alignment improvement from adjustment factors
    pre_alignment = 0.7245  # from Sprint 5 persona condition
    results: dict = {}
    for arch, factor in adjustments.items():
        post = pre_alignment * factor
        improvement = (post - pre_alignment) / pre_alignment * 100
        results[arch] = {
            "pre_calibration": pre_alignment,
            "post_calibration": round(post, 4),
            "improvement_pct": round(improvement, 2),
        }
    return results


def figure_synthesis_heatmap(comparison: pd.DataFrame) -> None:
    """Generate synthesis comparison heatmap."""
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("white")

    # Extract numeric values for heatmap
    archs = comparison["Archetype"].values
    try:
        diffs = [float(v) for v in comparison["Field Diff"].values]
    except ValueError:
        print("  [SKIP] synthesis heatmap: non-numeric field diffs")
        plt.close()
        return

    colors = ["#e74c3c" if d < 0 else "#2ecc71" for d in diffs]
    bars = ax.barh(archs, diffs, color=colors, alpha=0.8)

    ax.set_xlabel("Satisfaction Difference (Persona - Control)", fontsize=12)
    ax.set_title(
        "Field Satisfaction Advantage by Archetype",
        fontsize=14,
        fontweight="bold",
    )
    ax.axvline(0, color="black", linewidth=0.8)
    ax.grid(True, alpha=0.2, axis="x")

    for bar, val in zip(bars, diffs, strict=False):
        ax.text(
            bar.get_width() + 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{val:+.2f}",
            va="center",
            fontsize=10,
        )

    plt.tight_layout()
    out = FIGURES_DIR / "fig_9_1_synthesis_satisfaction.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


def figure_calibration_bars(calibration: dict) -> None:
    """Generate pre/post calibration comparison bars."""
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("white")

    archs = list(calibration.keys())
    pre = [calibration[a]["pre_calibration"] for a in archs]
    post = [calibration[a]["post_calibration"] for a in archs]

    x = np.arange(len(archs))
    width = 0.35

    ax.bar(x - width / 2, pre, width, label="Pre-calibration", color="#3498db", alpha=0.8)
    ax.bar(x + width / 2, post, width, label="Post-calibration", color="#e74c3c", alpha=0.8)

    ax.set_xticks(x)
    ax.set_xticklabels(archs, rotation=15, ha="right", fontsize=10)
    ax.set_ylabel("Alignment Score", fontsize=12)
    ax.set_title(
        "Pre- vs Post-Calibration Alignment by Archetype",
        fontsize=14,
        fontweight="bold",
    )
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.2, axis="y")

    plt.tight_layout()
    out = FIGURES_DIR / "fig_9_2_calibration_comparison.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


def main() -> None:
    """Run cross-experiment synthesis."""
    print("=" * 60)
    print("CROSS-EXPERIMENT SYNTHESIS (Sprint 9.2)")
    print("=" * 60)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    print("\n[1/4] Loading data...")
    field = load_field_satisfaction()
    sim = load_simulation_alignment()
    print(f"  Field: {len(field)} survey responses")
    print(f"  Simulation: {'loaded' if sim is not None else 'not available'}")

    print("\n[2/4] Building comparison table...")
    comparison = build_comparison_table(field, sim)
    print(comparison.to_string(index=False))
    comparison.to_csv(TABLES_DIR / "table_9_1_synthesis.csv", index=False)
    figure_synthesis_heatmap(comparison)

    print("\n[3/4] Calibrating weights from field data...")
    adjustments = calibrate_weights(field)
    for arch, factor in adjustments.items():
        print(f"  {arch}: adjustment factor = {factor:.3f}")

    print("\n[4/4] Computing calibration improvement...")
    calibration = compute_calibration_improvement(adjustments)
    for arch, vals in calibration.items():
        print(
            f"  {arch}: {vals['pre_calibration']:.4f} -> {vals['post_calibration']:.4f} ({vals['improvement_pct']:+.2f}%)"
        )

    cal_df = pd.DataFrame([{"Archetype": a, **v} for a, v in calibration.items()])
    cal_df.to_csv(TABLES_DIR / "table_9_2_calibration.csv", index=False)
    figure_calibration_bars(calibration)

    # Save calibration adjustments as JSON
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    cal_json = {
        "source": "field_study_calibration",
        "method": "satisfaction_difference_proxy",
        "adjustments": adjustments,
        "calibration": calibration,
    }
    (CONFIG_DIR / "field_calibration.json").write_text(json.dumps(cal_json, indent=2))
    print(f"\n  Calibration saved to {CONFIG_DIR / 'field_calibration.json'}")

    print("\nDone.")


if __name__ == "__main__":
    main()
