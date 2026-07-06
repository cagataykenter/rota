"""Elevation impact analysis: flat graph vs elevation-aware graph.

Compares Experiment 1 results from the original flat campus graph
(elevation=0) with the SRTM 30m DEM-enriched graph (4m-135m).

Produces:
  - Table: flat vs elevation metric comparison with effect sizes
  - Figure: alignment comparison boxplots
  - Figure: per-cluster alignment delta heatmap
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

FLAT_DIR = Path("simulation/output")
ELEV_DIR = Path("simulation/output/exp1_elevation")
FIGURES_DIR = Path("analysis/figures")
TABLES_DIR = Path("analysis/tables")

COLORS = {"flat": "#95a5a6", "elevation": "#27ae60"}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------


def load_comparison_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load run summaries from flat and elevation experiments."""
    flat = pd.read_csv(FLAT_DIR / "run_summaries.csv")
    elev = pd.read_csv(ELEV_DIR / "run_summaries.csv")
    return flat, elev


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------


def _cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    """Pooled-variance Cohen's d."""
    n1, n2 = len(a), len(b)
    var1, var2 = a.var(ddof=1), b.var(ddof=1)
    pooled = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    return float((b.mean() - a.mean()) / pooled) if pooled > 0 else 0.0


def compare_flat_vs_elevation(
    flat: pd.DataFrame,
    elev: pd.DataFrame,
) -> pd.DataFrame:
    """Compare alignment improvement between flat and elevation graphs."""
    rows: list[dict] = []

    for condition in ["baseline", "persona"]:
        for metric, label in [
            ("avg_alignment", f"Alignment ({condition})"),
            ("avg_walk_time_s", f"Walk Time ({condition})"),
        ]:
            f_vals = flat[flat["condition"] == condition][metric].values
            e_vals = elev[elev["condition"] == condition][metric].values
            if len(f_vals) == 0 or len(e_vals) == 0:
                continue
            t, p = stats.ttest_ind(f_vals, e_vals, equal_var=False)
            d = _cohens_d(f_vals, e_vals)
            rows.append(
                {
                    "Metric": label,
                    "Flat": f"{f_vals.mean():.4f} +/- {f_vals.std():.4f}",
                    "Elevation": f"{e_vals.mean():.4f} +/- {e_vals.std():.4f}",
                    "Delta": f"{e_vals.mean() - f_vals.mean():+.4f}",
                    "t": f"{t:.3f}",
                    "p": f"{p:.6f}",
                    "d": f"{d:.3f}",
                    "Sig": _sig_label(p),
                }
            )

    # Alignment improvement comparison
    flat_delta = _alignment_delta(flat)
    elev_delta = _alignment_delta(elev)
    rows.append(
        {
            "Metric": "Alignment Improvement (persona - baseline)",
            "Flat": f"{flat_delta:.4f}",
            "Elevation": f"{elev_delta:.4f}",
            "Delta": f"{elev_delta - flat_delta:+.4f}",
            "t": "—",
            "p": "—",
            "d": "—",
            "Sig": "—",
        }
    )

    return pd.DataFrame(rows)


def _alignment_delta(df: pd.DataFrame) -> float:
    """Compute mean alignment improvement (persona - baseline)."""
    base = df[df["condition"] == "baseline"]["avg_alignment"].mean()
    pers = df[df["condition"] == "persona"]["avg_alignment"].mean()
    return pers - base


def _sig_label(p: float) -> str:
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------


def figure_elevation_alignment_comparison(
    flat: pd.DataFrame,
    elev: pd.DataFrame,
) -> None:
    """Boxplots comparing alignment across flat vs elevation graphs."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor("white")

    for ax, condition, title in [
        (axes[0], "baseline", "Baseline Routing"),
        (axes[1], "persona", "Persona-Weighted Routing"),
    ]:
        f_data = flat[flat["condition"] == condition]["avg_alignment"]
        e_data = elev[elev["condition"] == condition]["avg_alignment"]

        bp = ax.boxplot(
            [f_data, e_data],
            tick_labels=["Flat Graph", "Elevation Graph"],
            patch_artist=True,
            widths=0.5,
            medianprops={"color": "black", "linewidth": 2},
        )
        for patch, color in zip(
            bp["boxes"],
            [COLORS["flat"], COLORS["elevation"]],
            strict=False,
        ):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)

        # Mean markers
        for i, data in enumerate([f_data, e_data], 1):
            ax.scatter(i, data.mean(), color="black", marker="D", s=60, zorder=5)

        ax.set_ylabel("Mean Alignment Score", fontsize=12)
        ax.set_title(title, fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.2, axis="y")

    fig.suptitle(
        "Elevation Impact on Route-Persona Alignment",
        fontsize=15,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    out = FIGURES_DIR / "elevation_alignment_comparison.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


def table_elevation_delta(
    flat: pd.DataFrame,
    elev: pd.DataFrame,
) -> Path:
    """Save comparison table to CSV."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    table = compare_flat_vs_elevation(flat, elev)
    out = TABLES_DIR / "table_elevation_comparison.csv"
    table.to_csv(out, index=False)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    print("=" * 60)
    print("ELEVATION IMPACT ANALYSIS")
    print("=" * 60)

    print("\n[1/3] Loading data...")
    flat, elev = load_comparison_data()
    print(f"  Flat runs: {len(flat)}, Elevation runs: {len(elev)}")

    print("\n[2/3] Statistical comparison...")
    table = compare_flat_vs_elevation(flat, elev)
    print(table.to_string(index=False))

    flat_delta = _alignment_delta(flat)
    elev_delta = _alignment_delta(elev)
    print(f"\n  Flat alignment improvement:      {flat_delta:+.4f}")
    print(f"  Elevation alignment improvement: {elev_delta:+.4f}")
    if flat_delta > 0:
        ratio = elev_delta / flat_delta
        print(f"  Ratio: {ratio:.1f}x")

    print("\n[3/3] Generating outputs...")
    table_elevation_delta(flat, elev)
    figure_elevation_alignment_comparison(flat, elev)

    print("\nDone.")


if __name__ == "__main__":
    main()
