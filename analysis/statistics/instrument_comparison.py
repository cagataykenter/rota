"""Instrument comparison: TIPI-TR vs BFI-2-XS convergent validity.

Compares trait scores from both instruments on the same participants
to assess convergent validity, cluster separation, and agreement.

Produces:
  - Table: per-trait Pearson r, mean difference, ICC
  - Figure: trait-by-trait scatter (TIPI vs BFI-2-XS)
  - Figure: silhouette score comparison (K=5 clusters)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src.core.persona import TRAIT_NAMES

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

FIGURES_DIR = Path("analysis/figures")
TABLES_DIR = Path("analysis/tables")

TRAIT_LABELS = {
    "openness": "Openness",
    "conscientiousness": "Conscientiousness",
    "extraversion": "Extraversion",
    "agreeableness": "Agreeableness",
    "neuroticism": "Neuroticism",
    "sensation_seeking": "Sensation Seeking",
}

COLORS = {
    "scatter": "#2980b9",
    "identity": "#e74c3c",
    "tipi": "#3498db",
    "bfi2xs": "#e67e22",
}


# ---------------------------------------------------------------------------
# Comparison metrics
# ---------------------------------------------------------------------------


def compare_instruments(
    tipi_scores: pd.DataFrame,
    bfi2xs_scores: pd.DataFrame,
) -> pd.DataFrame:
    """Compare trait scores from TIPI-TR and BFI-2-XS.

    Args:
        tipi_scores: DataFrame with columns matching TRAIT_NAMES, from TIPI-TR.
        bfi2xs_scores: DataFrame with same columns, from BFI-2-XS.

    Returns:
        DataFrame with per-trait: Pearson r, p-value, mean diff, Cohen's d.
    """
    rows: list[dict] = []

    for trait in TRAIT_NAMES:
        t_vals = tipi_scores[trait].values
        b_vals = bfi2xs_scores[trait].values

        r, p = stats.pearsonr(t_vals, b_vals)
        mean_diff = b_vals.mean() - t_vals.mean()
        d = _cohens_d_paired(t_vals, b_vals)

        rows.append(
            {
                "Trait": TRAIT_LABELS.get(trait, trait),
                "TIPI Mean": f"{t_vals.mean():.3f}",
                "BFI-2-XS Mean": f"{b_vals.mean():.3f}",
                "Mean Diff": f"{mean_diff:+.3f}",
                "Pearson r": f"{r:.3f}",
                "p-value": f"{p:.6f}",
                "Cohen's d": f"{d:.3f}",
                "Convergent": "Yes" if r > 0.5 else "Marginal" if r > 0.3 else "No",
            }
        )

    return pd.DataFrame(rows)


def _cohens_d_paired(a: np.ndarray, b: np.ndarray) -> float:
    """Cohen's d for paired samples."""
    diff = b - a
    if diff.std() == 0:
        return 0.0
    return float(diff.mean() / diff.std())


def compare_cluster_separation(
    tipi_scores: pd.DataFrame,
    bfi2xs_scores: pd.DataFrame,
    k: int = 5,
    random_state: int = 42,
) -> dict[str, float]:
    """Compare K-means cluster separation (silhouette) between instruments."""
    traits = list(TRAIT_LABELS.keys())
    scaler = StandardScaler()

    t_scaled = scaler.fit_transform(tipi_scores[traits].values)
    b_scaled = scaler.fit_transform(bfi2xs_scores[traits].values)

    km_t = KMeans(n_clusters=k, random_state=random_state, n_init=10)
    km_b = KMeans(n_clusters=k, random_state=random_state, n_init=10)

    labels_t = km_t.fit_predict(t_scaled)
    labels_b = km_b.fit_predict(b_scaled)

    sil_t = silhouette_score(t_scaled, labels_t)
    sil_b = silhouette_score(b_scaled, labels_b)

    return {
        "tipi_silhouette": float(sil_t),
        "bfi2xs_silhouette": float(sil_b),
        "delta": float(sil_b - sil_t),
    }


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------


def figure_instrument_scatter(
    tipi_scores: pd.DataFrame,
    bfi2xs_scores: pd.DataFrame,
) -> None:
    """Scatter plot: TIPI-TR vs BFI-2-XS per trait."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    traits = list(TRAIT_LABELS.keys())

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.patch.set_facecolor("white")

    for ax, trait in zip(axes.flat, traits, strict=False):
        t_vals = tipi_scores[trait].values
        b_vals = bfi2xs_scores[trait].values

        ax.scatter(
            t_vals,
            b_vals,
            alpha=0.5,
            s=30,
            color=COLORS["scatter"],
            edgecolors="none",
        )
        ax.plot([0, 1], [0, 1], "--", color=COLORS["identity"], alpha=0.6, label="Identity")

        r, _ = stats.pearsonr(t_vals, b_vals)
        ax.set_xlabel("TIPI-TR", fontsize=10)
        ax.set_ylabel("BFI-2-XS", fontsize=10)
        ax.set_title(
            f"{TRAIT_LABELS[trait]} (r = {r:.2f})",
            fontsize=11,
            fontweight="bold",
        )
        ax.set_xlim(-0.05, 1.05)
        ax.set_ylim(-0.05, 1.05)
        ax.set_aspect("equal")
        ax.grid(True, alpha=0.2)

    fig.suptitle(
        "TIPI-TR vs BFI-2-XS Trait Convergent Validity",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    out = FIGURES_DIR / "instrument_scatter.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


def figure_instrument_silhouette(
    tipi_scores: pd.DataFrame,
    bfi2xs_scores: pd.DataFrame,
) -> None:
    """Bar chart: silhouette scores for TIPI-TR vs BFI-2-XS clustering."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    sil = compare_cluster_separation(tipi_scores, bfi2xs_scores)

    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor("white")

    bars = ax.bar(
        ["TIPI-TR\n(10 items)", "BFI-2-XS\n(15 items)"],
        [sil["tipi_silhouette"], sil["bfi2xs_silhouette"]],
        color=[COLORS["tipi"], COLORS["bfi2xs"]],
        width=0.5,
        alpha=0.8,
    )

    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.01,
            f"{height:.3f}",
            ha="center",
            fontsize=12,
            fontweight="bold",
        )

    ax.set_ylabel("Silhouette Score (K=5)", fontsize=12)
    ax.set_title(
        "Persona Cluster Separation by Instrument",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_ylim(0, max(sil["tipi_silhouette"], sil["bfi2xs_silhouette"]) + 0.1)
    ax.grid(True, alpha=0.2, axis="y")

    plt.tight_layout()
    out = FIGURES_DIR / "instrument_silhouette.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


def table_instrument_comparison(
    tipi_scores: pd.DataFrame,
    bfi2xs_scores: pd.DataFrame,
) -> Path:
    """Save instrument comparison table to CSV."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    table = compare_instruments(tipi_scores, bfi2xs_scores)
    out = TABLES_DIR / "table_instrument_comparison.csv"
    table.to_csv(out, index=False)
    print(f"  Saved: {out}")
    return out


# ---------------------------------------------------------------------------
# Synthetic dual-instrument data (for validation before field data)
# ---------------------------------------------------------------------------


def generate_synthetic_dual_scores(
    n: int = 80,
    correlation: float = 0.7,
    rng: np.random.Generator | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate correlated TIPI-TR and BFI-2-XS scores for testing.

    Simulates participants who took both instruments, with expected
    convergent validity (r ~ correlation per trait).
    """
    if rng is None:
        rng = np.random.default_rng(42)

    traits = list(TRAIT_LABELS.keys())
    tipi_data: dict[str, np.ndarray] = {}
    bfi_data: dict[str, np.ndarray] = {}

    for trait in traits:
        # Generate correlated pairs using bivariate normal
        mean = rng.uniform(0.4, 0.6)
        cov = np.array(
            [
                [0.02, 0.02 * correlation],
                [0.02 * correlation, 0.02],
            ]
        )
        samples = rng.multivariate_normal([mean, mean], cov, size=n)
        samples = np.clip(samples, 0.0, 1.0)
        tipi_data[trait] = samples[:, 0]
        bfi_data[trait] = samples[:, 1]

    return pd.DataFrame(tipi_data), pd.DataFrame(bfi_data)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    print("=" * 60)
    print("INSTRUMENT COMPARISON: TIPI-TR vs BFI-2-XS")
    print("=" * 60)

    print("\n[1/4] Generating synthetic dual-instrument data...")
    tipi_scores, bfi2xs_scores = generate_synthetic_dual_scores(n=80)
    print(f"  Participants: {len(tipi_scores)}")

    print("\n[2/4] Computing convergent validity...")
    table = compare_instruments(tipi_scores, bfi2xs_scores)
    print(table.to_string(index=False))

    print("\n[3/4] Comparing cluster separation...")
    sil = compare_cluster_separation(tipi_scores, bfi2xs_scores)
    print(f"  TIPI-TR silhouette:  {sil['tipi_silhouette']:.3f}")
    print(f"  BFI-2-XS silhouette: {sil['bfi2xs_silhouette']:.3f}")
    print(f"  Delta: {sil['delta']:+.3f}")

    print("\n[4/4] Generating figures and tables...")
    table_instrument_comparison(tipi_scores, bfi2xs_scores)
    figure_instrument_scatter(tipi_scores, bfi2xs_scores)
    figure_instrument_silhouette(tipi_scores, bfi2xs_scores)

    print("\nDone.")


if __name__ == "__main__":
    main()
