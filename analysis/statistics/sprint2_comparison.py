#!/usr/bin/env python3
"""Sprint 2 statistical comparison: baseline vs persona-aware routing.

Reads simulation output and produces:
  - Table 5.1: Statistical significance summary (t-tests, effect sizes)
  - Figure 5.2: Alignment score distribution by persona cluster
  - Figure 5.3: Walk time comparison (baseline vs persona)
  - Console report with all statistical tests
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

OUTPUT_DIR = Path("simulation/output")
FIGURES_DIR = Path("analysis/figures")
TABLES_DIR = Path("analysis/tables")

CLUSTER_COLORS = ["#e74c3c", "#2ecc71", "#3498db", "#f39c12", "#9b59b6"]


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load simulation results."""
    summaries = pd.read_csv(OUTPUT_DIR / "run_summaries.csv")
    agents = pd.read_csv(OUTPUT_DIR / "agent_results.csv")
    return summaries, agents


def add_cluster_labels(agents: pd.DataFrame) -> pd.DataFrame:
    """Merge cluster labels from persona CSV."""
    personas = pd.read_csv("data/campus/synthetic_personas.csv")
    cluster_map = personas[["cluster", "cluster_label"]].drop_duplicates()
    # Assign clusters by matching persona traits to nearest cluster
    from sklearn.cluster import KMeans

    trait_cols = [
        "persona_o",
        "persona_c",
        "persona_e",
        "persona_a",
        "persona_n",
        "persona_ss",
    ]
    persona_trait_cols = [
        "openness",
        "conscientiousness",
        "extraversion",
        "agreeableness",
        "neuroticism",
        "sensation_seeking",
    ]

    # Use the KMeans from the persona file to predict clusters
    X_ref = personas[persona_trait_cols].values
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=20)
    kmeans.fit(X_ref)

    X_agents = agents[trait_cols].values
    agents = agents.copy()
    agents["cluster"] = kmeans.predict(X_agents)

    # Map cluster IDs to labels
    label_map = dict(zip(cluster_map["cluster"], cluster_map["cluster_label"], strict=False))
    agents["cluster_label"] = agents["cluster"].map(label_map)

    return agents


def run_statistical_tests(
    summaries: pd.DataFrame,
    agents: pd.DataFrame,
) -> pd.DataFrame:
    """Run all statistical tests and return results table."""
    baseline_runs = summaries[summaries["condition"] == "baseline"]
    persona_runs = summaries[summaries["condition"] == "persona"]

    baseline_agents = agents[agents["condition"] == "baseline"]
    persona_agents = agents[agents["condition"] == "persona"]

    results = []

    # 1. Walk time: run-level means
    t_stat, p_val = stats.ttest_ind(
        baseline_runs["avg_walk_time_s"],
        persona_runs["avg_walk_time_s"],
    )
    d = _cohens_d(
        baseline_runs["avg_walk_time_s"],
        persona_runs["avg_walk_time_s"],
    )
    results.append(
        {
            "Metric": "Avg Walk Time (s)",
            "Baseline Mean": f"{baseline_runs['avg_walk_time_s'].mean():.1f}",
            "Persona Mean": f"{persona_runs['avg_walk_time_s'].mean():.1f}",
            "t-statistic": f"{t_stat:.3f}",
            "p-value": f"{p_val:.4f}",
            "Cohen's d": f"{d:.3f}",
            "Significant": "Yes" if p_val < 0.05 else "No",
        }
    )

    # 2. Alignment score: run-level means
    t_stat, p_val = stats.ttest_ind(
        baseline_runs["avg_alignment"],
        persona_runs["avg_alignment"],
    )
    d = _cohens_d(
        baseline_runs["avg_alignment"],
        persona_runs["avg_alignment"],
    )
    results.append(
        {
            "Metric": "Avg Alignment Score",
            "Baseline Mean": f"{baseline_runs['avg_alignment'].mean():.4f}",
            "Persona Mean": f"{persona_runs['avg_alignment'].mean():.4f}",
            "t-statistic": f"{t_stat:.3f}",
            "p-value": f"{p_val:.4f}",
            "Cohen's d": f"{d:.3f}",
            "Significant": "Yes" if p_val < 0.05 else "No",
        }
    )

    # 3. Agent-level alignment: pooled across all runs
    t_stat, p_val = stats.ttest_ind(
        baseline_agents["avg_alignment"],
        persona_agents["avg_alignment"],
    )
    d = _cohens_d(
        baseline_agents["avg_alignment"],
        persona_agents["avg_alignment"],
    )
    results.append(
        {
            "Metric": "Agent Alignment (pooled)",
            "Baseline Mean": f"{baseline_agents['avg_alignment'].mean():.4f}",
            "Persona Mean": f"{persona_agents['avg_alignment'].mean():.4f}",
            "t-statistic": f"{t_stat:.3f}",
            "p-value": f"{p_val:.6f}",
            "Cohen's d": f"{d:.3f}",
            "Significant": "Yes" if p_val < 0.05 else "No",
        }
    )

    # 4. Distance comparison
    t_stat, p_val = stats.ttest_ind(
        baseline_runs["avg_distance_m"],
        persona_runs["avg_distance_m"],
    )
    d = _cohens_d(
        baseline_runs["avg_distance_m"],
        persona_runs["avg_distance_m"],
    )
    results.append(
        {
            "Metric": "Avg Distance (m)",
            "Baseline Mean": f"{baseline_runs['avg_distance_m'].mean():.1f}",
            "Persona Mean": f"{persona_runs['avg_distance_m'].mean():.1f}",
            "t-statistic": f"{t_stat:.3f}",
            "p-value": f"{p_val:.4f}",
            "Cohen's d": f"{d:.3f}",
            "Significant": "Yes" if p_val < 0.05 else "No",
        }
    )

    # 5. Per-cluster alignment improvement (persona only)
    if "cluster_label" in persona_agents.columns:
        for cluster in sorted(persona_agents["cluster_label"].dropna().unique()):
            base_mask = baseline_agents["cluster_label"] == cluster
            pers_mask = persona_agents["cluster_label"] == cluster
            if base_mask.sum() > 0 and pers_mask.sum() > 0:
                t_stat, p_val = stats.ttest_ind(
                    baseline_agents.loc[base_mask, "avg_alignment"],
                    persona_agents.loc[pers_mask, "avg_alignment"],
                )
                d = _cohens_d(
                    baseline_agents.loc[base_mask, "avg_alignment"],
                    persona_agents.loc[pers_mask, "avg_alignment"],
                )
                results.append(
                    {
                        "Metric": f"Alignment ({cluster})",
                        "Baseline Mean": f"{baseline_agents.loc[base_mask, 'avg_alignment'].mean():.4f}",
                        "Persona Mean": f"{persona_agents.loc[pers_mask, 'avg_alignment'].mean():.4f}",
                        "t-statistic": f"{t_stat:.3f}",
                        "p-value": f"{p_val:.6f}",
                        "Cohen's d": f"{d:.3f}",
                        "Significant": "Yes" if p_val < 0.05 else "No",
                    }
                )

    return pd.DataFrame(results)


def _cohens_d(group1: pd.Series, group2: pd.Series) -> float:
    """Compute Cohen's d effect size."""
    n1, n2 = len(group1), len(group2)
    var1, var2 = group1.var(), group2.var()
    pooled_std = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    if pooled_std == 0:
        return 0.0
    return float((group2.mean() - group1.mean()) / pooled_std)


def plot_alignment_by_cluster(agents: pd.DataFrame) -> None:
    """Figure 5.2: Alignment score distribution by persona cluster."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
    fig.patch.set_facecolor("white")

    clusters = sorted(agents["cluster_label"].dropna().unique())

    for ax, condition in zip(axes, ["baseline", "persona"], strict=False):
        sub = agents[agents["condition"] == condition]
        data = [sub[sub["cluster_label"] == c]["avg_alignment"] for c in clusters]

        bp = ax.boxplot(
            data,
            tick_labels=clusters,
            patch_artist=True,
            medianprops={"color": "black", "linewidth": 2},
        )
        for patch, color in zip(bp["boxes"], CLUSTER_COLORS[: len(clusters)], strict=False):
            patch.set_facecolor(color)
            patch.set_alpha(0.6)

        ax.set_title(condition.capitalize(), fontsize=14, fontweight="bold")
        ax.set_ylabel("Alignment Score" if condition == "baseline" else "")
        ax.tick_params(axis="x", rotation=30)
        ax.grid(True, alpha=0.2, axis="y")

    fig.suptitle(
        "Route-Persona Alignment by Cluster Type",
        fontsize=15,
        fontweight="bold",
    )
    plt.tight_layout()
    out = FIGURES_DIR / "alignment_by_cluster.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Saved: {out}")
    plt.close()


def plot_walk_time_comparison(summaries: pd.DataFrame) -> None:
    """Figure 5.3: Walk time comparison across runs."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor("white")

    baseline = summaries[summaries["condition"] == "baseline"]
    persona = summaries[summaries["condition"] == "persona"]

    # Left: walk time distributions
    ax = axes[0]
    ax.hist(
        baseline["avg_walk_time_s"],
        bins=15,
        alpha=0.6,
        color="#3498db",
        label="Baseline",
        edgecolor="white",
    )
    ax.hist(
        persona["avg_walk_time_s"],
        bins=15,
        alpha=0.6,
        color="#e74c3c",
        label="Persona",
        edgecolor="white",
    )
    ax.set_xlabel("Average Walk Time (s)", fontsize=12)
    ax.set_ylabel("Frequency", fontsize=12)
    ax.set_title("Walk Time Distribution", fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(True, alpha=0.2)

    # Right: alignment distributions
    ax = axes[1]
    ax.hist(
        baseline["avg_alignment"],
        bins=15,
        alpha=0.6,
        color="#3498db",
        label="Baseline",
        edgecolor="white",
    )
    ax.hist(
        persona["avg_alignment"],
        bins=15,
        alpha=0.6,
        color="#e74c3c",
        label="Persona",
        edgecolor="white",
    )
    ax.set_xlabel("Average Alignment Score", fontsize=12)
    ax.set_ylabel("Frequency", fontsize=12)
    ax.set_title("Alignment Score Distribution", fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(True, alpha=0.2)

    fig.suptitle(
        "Baseline vs Persona-Aware Routing (30 Simulation Runs)",
        fontsize=15,
        fontweight="bold",
    )
    plt.tight_layout()
    out = FIGURES_DIR / "baseline_vs_persona_comparison.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Saved: {out}")
    plt.close()


def main() -> None:
    print("Loading simulation results...")
    summaries, agents = load_data()
    print(f"  Run summaries: {len(summaries)} rows")
    print(f"  Agent results: {len(agents)} rows")

    print("\nAdding cluster labels...")
    agents = add_cluster_labels(agents)

    print("\n" + "=" * 70)
    print("STATISTICAL TESTS")
    print("=" * 70)
    results_table = run_statistical_tests(summaries, agents)
    print(results_table.to_string(index=False))

    # Save table
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    results_table.to_csv(TABLES_DIR / "table_5_1_significance.csv", index=False)
    print(f"\nSaved: {TABLES_DIR / 'table_5_1_significance.csv'}")

    # Generate figures
    print("\nGenerating figures...")
    plot_alignment_by_cluster(agents)
    plot_walk_time_comparison(summaries)

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    sig_count = (results_table["Significant"] == "Yes").sum()
    total = len(results_table)
    print(f"  {sig_count}/{total} tests significant at α=0.05")

    # Overall alignment improvement
    base_align = summaries[summaries["condition"] == "baseline"]["avg_alignment"].mean()
    pers_align = summaries[summaries["condition"] == "persona"]["avg_alignment"].mean()
    improvement = (pers_align - base_align) / base_align * 100
    print(f"  Alignment improvement: {improvement:+.2f}%")
    print(f"  Baseline mean alignment: {base_align:.4f}")
    print(f"  Persona mean alignment:  {pers_align:.4f}")


if __name__ == "__main__":
    main()
