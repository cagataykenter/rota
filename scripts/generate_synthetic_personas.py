#!/usr/bin/env python3
"""Generate synthetic personas, cluster them, and produce thesis figures.

Generates:
  - data/campus/synthetic_personas.parquet (2,000 persona vectors)
  - analysis/figures/persona_cluster_distribution.png (radar chart)
  - analysis/figures/persona_cluster_pairplot.png (trait scatter matrix)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

from src.core.persona import (
    TRAIT_NAMES,
    derive_weights,
    generate_synthetic_personas,
)

N_PERSONAS = 2000
N_CLUSTERS = 5
SEED = 42

CLUSTER_COLORS = ["#e74c3c", "#2ecc71", "#3498db", "#f39c12", "#9b59b6"]
CLUSTER_LABELS = [
    "Anxious-Cautious",
    "Open-Explorer",
    "Balanced-Moderate",
    "Conscientious-Planner",
    "Sensation-Seeker",
]

TRAIT_SHORT = ["O", "C", "E", "A", "N", "SS"]


def main() -> None:
    rng = np.random.default_rng(SEED)

    # --- Generate personas ---
    print(f"Generating {N_PERSONAS} synthetic personas...")
    personas = generate_synthetic_personas(N_PERSONAS, rng=rng)

    # Build DataFrame
    data = {name: [getattr(p, name) for p in personas] for name in TRAIT_NAMES}
    df = pd.DataFrame(data)
    print(f"  Shape: {df.shape}")
    print(f"  Means: {df.mean().to_dict()}")

    # --- K-means clustering ---
    print(f"\nClustering into {N_CLUSTERS} groups...")
    X = df.values
    kmeans = KMeans(n_clusters=N_CLUSTERS, random_state=SEED, n_init=20)
    df["cluster"] = kmeans.fit_predict(X)
    centroids = kmeans.cluster_centers_

    # Sort clusters by neuroticism (ascending) for consistent labeling
    cluster_order = np.argsort(centroids[:, 4])  # N is index 4
    remap = {old: new for new, old in enumerate(cluster_order)}
    df["cluster"] = df["cluster"].map(remap)
    centroids = centroids[cluster_order]

    # Assign descriptive labels based on dominant trait
    labels = _assign_cluster_labels(centroids)
    df["cluster_label"] = df["cluster"].map(lambda c: labels[c])

    print("\nCluster centroids:")
    for i, (label, centroid) in enumerate(zip(labels, centroids, strict=False)):
        traits_str = ", ".join(f"{t}={v:.2f}" for t, v in zip(TRAIT_SHORT, centroid, strict=False))
        count = (df["cluster"] == i).sum()
        print(f"  Cluster {i} ({label}, n={count}): {traits_str}")

    # --- Derive weights for each persona ---
    print("\nDeriving mobility weights...")
    weight_names = [
        "w_time",
        "w_scenic",
        "w_elevation",
        "w_reliability",
        "w_carbon",
        "w_crowding",
        "w_weather",
        "w_lighting",
    ]
    for wname in weight_names:
        df[wname] = 0.0

    for idx, persona in enumerate(personas):
        weights = derive_weights(persona)
        w_arr = weights.as_array()
        for j, wname in enumerate(weight_names):
            df.at[idx, wname] = w_arr[j]

    # --- Save to CSV ---
    out_path = Path("data/campus/synthetic_personas.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(str(out_path), index=False)
    print(f"\nSaved {len(df)} personas to {out_path}")

    # =================================================================
    # FIGURE 1: Cluster radar charts
    # =================================================================
    fig, axes = plt.subplots(1, N_CLUSTERS, figsize=(5 * N_CLUSTERS, 5), subplot_kw={"polar": True})
    fig.patch.set_facecolor("white")

    angles = np.linspace(0, 2 * np.pi, len(TRAIT_SHORT), endpoint=False).tolist()
    angles += angles[:1]

    for i, ax in enumerate(axes):
        values = list(centroids[i])
        values += values[:1]
        color = CLUSTER_COLORS[i % len(CLUSTER_COLORS)]

        ax.fill(angles, values, color=color, alpha=0.25)
        ax.plot(angles, values, color=color, linewidth=2, marker="o", markersize=5)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(TRAIT_SHORT, fontsize=10)
        ax.set_ylim(0, 1.0)
        ax.set_yticks([0.2, 0.4, 0.6, 0.8])
        ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8"], fontsize=7, color="#888")

        count = (df["cluster"] == i).sum()
        ax.set_title(
            f"{labels[i]}\n(n={count})", fontsize=10, fontweight="bold", color=color, pad=20
        )

    fig.suptitle(
        f"Persona Cluster Distribution (K={N_CLUSTERS}, N={N_PERSONAS})",
        fontsize=15,
        fontweight="bold",
        y=1.05,
    )
    plt.tight_layout()
    out_fig1 = Path("analysis/figures/persona_cluster_distribution.png")
    out_fig1.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(out_fig1), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Saved: {out_fig1}")
    plt.close()

    # =================================================================
    # FIGURE 2: Trait scatter matrix (O vs N, E vs SS, C vs A)
    # =================================================================
    fig2, axes2 = plt.subplots(1, 3, figsize=(18, 5))
    fig2.patch.set_facecolor("white")

    pairs = [
        ("openness", "neuroticism", "O", "N"),
        ("extraversion", "sensation_seeking", "E", "SS"),
        ("conscientiousness", "agreeableness", "C", "A"),
    ]

    for ax, (x_col, y_col, x_label, y_label) in zip(axes2, pairs, strict=False):
        for c in range(N_CLUSTERS):
            mask = df["cluster"] == c
            ax.scatter(
                df.loc[mask, x_col],
                df.loc[mask, y_col],
                c=CLUSTER_COLORS[c % len(CLUSTER_COLORS)],
                s=10,
                alpha=0.5,
                label=labels[c],
            )
        ax.set_xlabel(x_label, fontsize=12, fontweight="bold")
        ax.set_ylabel(y_label, fontsize=12, fontweight="bold")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.grid(True, alpha=0.2)

    axes2[0].legend(fontsize=8, loc="upper right", framealpha=0.8)
    fig2.suptitle(
        f"Persona Trait Space — {N_CLUSTERS} Clusters (N={N_PERSONAS})",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    out_fig2 = Path("analysis/figures/persona_cluster_pairplot.png")
    plt.savefig(str(out_fig2), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Saved: {out_fig2}")
    plt.close()

    # --- Summary stats ---
    print("\n=== Summary ===")
    print(f"Total personas: {len(df)}")
    print(f"Clusters: {N_CLUSTERS}")
    for i in range(N_CLUSTERS):
        count = (df["cluster"] == i).sum()
        print(f"  {labels[i]}: {count} ({count / len(df) * 100:.1f}%)")


def _assign_cluster_labels(centroids: np.ndarray) -> list[str]:
    """Assign unique descriptive labels based on each cluster's most distinctive trait."""
    overall_mean = centroids.mean(axis=0)
    deviations = centroids - overall_mean  # shape (K, 6)

    trait_label_map = {
        0: ("Open", "Reserved"),  # O
        1: ("Disciplined", "Flexible"),  # C
        2: ("Social", "Quiet"),  # E
        3: ("Agreeable", "Independent"),  # A
        4: ("Anxious", "Calm"),  # N
        5: ("Thrill-Seeking", "Cautious"),  # SS
    }

    labels: list[str] = []
    used_traits: set[int] = set()

    # Greedily assign the most distinctive (unused) trait to each cluster
    # Sort clusters by max absolute deviation (most distinctive first)
    cluster_order = sorted(
        range(len(centroids)),
        key=lambda i: -np.abs(deviations[i]).max(),
    )

    for ci in cluster_order:
        best_trait = None
        best_dev = -1.0
        for t in range(6):
            if t in used_traits:
                continue
            if abs(deviations[ci, t]) > best_dev:
                best_dev = abs(deviations[ci, t])
                best_trait = t

        if best_trait is None:
            best_trait = int(np.argmax(np.abs(deviations[ci])))

        used_traits.add(best_trait)
        high_label, low_label = trait_label_map[best_trait]
        label = high_label if deviations[ci, best_trait] > 0 else low_label
        labels.append("")  # placeholder

    # Now assign in original order
    result = [""] * len(centroids)
    for ci in cluster_order:
        best_trait = None
        best_dev = -1.0
        for t in range(6):
            if abs(deviations[ci, t]) > best_dev:
                best_dev = abs(deviations[ci, t])
                best_trait = t
        assert best_trait is not None
        high_label, low_label = trait_label_map[best_trait]
        label = high_label if deviations[ci, best_trait] > 0 else low_label
        result[ci] = label

    # Deduplicate: if any labels repeat, append secondary trait
    seen: dict[str, int] = {}
    for i, label in enumerate(result):
        if label in seen:
            # Add secondary trait
            sec = int(np.argsort(-np.abs(deviations[i]))[1])
            high2, low2 = trait_label_map[sec]
            suffix = high2 if deviations[i, sec] > 0 else low2
            result[i] = f"{label}-{suffix}"
            prev_i = seen[label]
            if "-" not in result[prev_i]:
                sec2 = int(np.argsort(-np.abs(deviations[prev_i]))[1])
                high3, low3 = trait_label_map[sec2]
                suffix2 = high3 if deviations[prev_i, sec2] > 0 else low3
                result[prev_i] = f"{result[prev_i]}-{suffix2}"
        seen[label] = i

    return result


if __name__ == "__main__":
    main()
