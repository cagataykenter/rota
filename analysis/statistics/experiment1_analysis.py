"""Experiment 1 analysis: baseline vs persona-weighted routing.

Produces:
  - Table 5.1: Statistical significance summary
  - Figure 5.1: Persona cluster radar chart (5 archetypes × 6 traits)
  - Figure 5.2: Alignment by persona type (grouped bar chart)
  - Figure 5.3: Travel time by condition (box plot)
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

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path("simulation/output")
FIGURES_DIR = Path("analysis/figures")
TABLES_DIR = Path("analysis/tables")

# Style constants
COLORS = {
    "baseline": "#3498db",
    "persona": "#e74c3c",
}
CLUSTER_COLORS = ["#e74c3c", "#2ecc71", "#3498db", "#f39c12", "#9b59b6"]
CLUSTER_NAMES_SHORT = [
    "Efficient\nCommuter",
    "Explorer",
    "Anxious\nWalker",
    "Social\nNavigator",
    "Eco-\nConscious",
]
TRAIT_LABELS = ["O", "C", "E", "A", "N", "SS"]
TRAIT_FULL = [
    "Openness",
    "Conscientiousness",
    "Extraversion",
    "Agreeableness",
    "Neuroticism",
    "Sensation Seeking",
]

# Archetype centroids from classifier.py
CENTROIDS = np.array(
    [
        [0.35, 0.80, 0.45, 0.55, 0.50, 0.30],  # Efficient Commuter
        [0.80, 0.40, 0.60, 0.50, 0.35, 0.80],  # Explorer
        [0.40, 0.55, 0.30, 0.55, 0.80, 0.20],  # Anxious Walker
        [0.55, 0.50, 0.80, 0.75, 0.35, 0.55],  # Social Navigator
        [0.60, 0.60, 0.50, 0.80, 0.40, 0.40],  # Eco-Conscious
    ]
)


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load run summaries and agent results."""
    summaries = pd.read_csv(OUTPUT_DIR / "run_summaries.csv")
    agents = pd.read_csv(OUTPUT_DIR / "agent_results.csv")
    return summaries, agents


def assign_clusters(agents: pd.DataFrame) -> pd.DataFrame:
    """Assign persona clusters by matching run_id+agent_id across conditions.

    Since baseline agents have neutral traits (all 0.5), we determine clusters
    from persona-condition agents and propagate to baseline counterparts via
    the (run_id, agent_id) key — same seed means same underlying persona.
    """
    personas = pd.read_csv("data/campus/synthetic_personas.csv")
    trait_cols_ref = [
        "openness",
        "conscientiousness",
        "extraversion",
        "agreeableness",
        "neuroticism",
        "sensation_seeking",
    ]
    trait_cols_agent = [
        "persona_o",
        "persona_c",
        "persona_e",
        "persona_a",
        "persona_n",
        "persona_ss",
    ]

    # Fit KMeans on reference personas
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=20)
    kmeans.fit(personas[trait_cols_ref].values)

    label_map = {}
    for c in sorted(personas["cluster"].unique()):
        labels = personas[personas["cluster"] == c]["cluster_label"].unique()
        label_map[c] = labels[0]

    agents = agents.copy()

    # Assign clusters from persona-condition agents (they have real traits)
    persona_mask = agents["condition"] == "persona"
    persona_agents = agents[persona_mask]
    cluster_ids = kmeans.predict(persona_agents[trait_cols_agent].values)
    agents.loc[persona_mask, "cluster"] = cluster_ids
    agents.loc[persona_mask, "cluster_label"] = [label_map[c] for c in cluster_ids]

    # Propagate to baseline agents via (run_id, agent_id) match
    persona_clusters = agents[persona_mask][
        ["run_id", "agent_id", "cluster", "cluster_label"]
    ].rename(columns={"cluster": "_cluster", "cluster_label": "_label"})
    baseline_mask = agents["condition"] == "baseline"
    merged = agents[baseline_mask].merge(
        persona_clusters,
        on=["run_id", "agent_id"],
        how="left",
    )
    agents.loc[baseline_mask, "cluster"] = merged["_cluster"].values
    agents.loc[baseline_mask, "cluster_label"] = merged["_label"].values

    return agents


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------


def cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    """Pooled-variance Cohen's d."""
    n1, n2 = len(a), len(b)
    var1, var2 = a.var(ddof=1), b.var(ddof=1)
    pooled = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    if pooled == 0:
        return 0.0
    return float((b.mean() - a.mean()) / pooled)


def run_analysis(
    summaries: pd.DataFrame,
    agents: pd.DataFrame,
) -> pd.DataFrame:
    """Run all statistical tests for Table 5.1."""
    base_runs = summaries[summaries["condition"] == "baseline"]
    pers_runs = summaries[summaries["condition"] == "persona"]
    base_agents = agents[agents["condition"] == "baseline"]
    pers_agents = agents[agents["condition"] == "persona"]

    rows = []

    # --- Run-level tests ---
    metrics = [
        ("Avg Walk Time (s)", "avg_walk_time_s", base_runs, pers_runs),
        ("Avg Alignment", "avg_alignment", base_runs, pers_runs),
        ("Avg Distance (m)", "avg_distance_m", base_runs, pers_runs),
    ]

    for label, col, ba, pe in metrics:
        a_vals = ba[col].values
        b_vals = pe[col].values
        t, p = stats.ttest_ind(a_vals, b_vals, equal_var=False)
        d = cohens_d(a_vals, b_vals)
        rows.append(
            {
                "Metric": label,
                "Level": "Run (n=30)",
                "Baseline": f"{a_vals.mean():.2f} +/- {a_vals.std():.2f}",
                "Persona": f"{b_vals.mean():.2f} +/- {b_vals.std():.2f}",
                "Diff": f"{b_vals.mean() - a_vals.mean():+.2f}",
                "t": f"{t:.3f}",
                "p": f"{p:.6f}",
                "d": f"{d:.3f}",
                "Sig": "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns",
            }
        )

    # --- Agent-level pooled alignment ---
    a_pool = base_agents["avg_alignment"].values
    b_pool = pers_agents["avg_alignment"].values
    t, p = stats.ttest_ind(a_pool, b_pool, equal_var=False)
    d = cohens_d(a_pool, b_pool)
    rows.append(
        {
            "Metric": "Agent Alignment (pooled)",
            "Level": f"Agent (n={len(a_pool):,})",
            "Baseline": f"{a_pool.mean():.4f} +/- {a_pool.std():.4f}",
            "Persona": f"{b_pool.mean():.4f} +/- {b_pool.std():.4f}",
            "Diff": f"{b_pool.mean() - a_pool.mean():+.4f}",
            "t": f"{t:.3f}",
            "p": f"{p:.6f}",
            "d": f"{d:.3f}",
            "Sig": "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns",
        }
    )

    # --- Per-cluster alignment ---
    for cluster in sorted(pers_agents["cluster_label"].dropna().unique()):
        ba_c = base_agents[base_agents["cluster_label"] == cluster]["avg_alignment"].values
        pe_c = pers_agents[pers_agents["cluster_label"] == cluster]["avg_alignment"].values
        if len(ba_c) > 0 and len(pe_c) > 0:
            t, p = stats.ttest_ind(ba_c, pe_c, equal_var=False)
            d = cohens_d(ba_c, pe_c)
            rows.append(
                {
                    "Metric": f"  {cluster}",
                    "Level": f"Agent (n={len(ba_c):,})",
                    "Baseline": f"{ba_c.mean():.4f}",
                    "Persona": f"{pe_c.mean():.4f}",
                    "Diff": f"{pe_c.mean() - ba_c.mean():+.4f}",
                    "t": f"{t:.3f}",
                    "p": f"{p:.6f}",
                    "d": f"{d:.3f}",
                    "Sig": "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns",
                }
            )

    return pd.DataFrame(rows)


def test_hypotheses(summaries: pd.DataFrame) -> dict[str, bool]:
    """Test sprint hypotheses: >=25% alignment improvement, <=15% time increase."""
    base = summaries[summaries["condition"] == "baseline"]
    pers = summaries[summaries["condition"] == "persona"]

    align_base = base["avg_alignment"].mean()
    align_pers = pers["avg_alignment"].mean()
    align_pct = (align_pers - align_base) / align_base * 100

    time_base = base["avg_walk_time_s"].mean()
    time_pers = pers["avg_walk_time_s"].mean()
    time_pct = (time_pers - time_base) / time_base * 100

    return {
        "alignment_improvement_pct": align_pct,
        "alignment_target_met": align_pct >= 25.0,
        "time_increase_pct": time_pct,
        "time_target_met": time_pct <= 15.0,
    }


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------


def figure_5_1_radar(save: bool = True) -> None:
    """Figure 5.1: Persona cluster radar chart (5 archetypes, 6 traits)."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    n_traits = len(TRAIT_LABELS)
    angles = np.linspace(0, 2 * np.pi, n_traits, endpoint=False).tolist()
    angles += angles[:1]  # close polygon

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw={"projection": "polar"})
    fig.patch.set_facecolor("white")

    for i, (centroid, name) in enumerate(zip(CENTROIDS, CLUSTER_NAMES_SHORT, strict=False)):
        vals = [*centroid.tolist(), centroid[0]]
        label = name.replace("\n", " ")
        ax.fill(angles, vals, alpha=0.15, color=CLUSTER_COLORS[i])
        ax.plot(angles, vals, linewidth=2, color=CLUSTER_COLORS[i], label=label)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(TRAIT_LABELS, fontsize=12, fontweight="bold")
    ax.set_ylim(0, 1.0)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8])
    ax.set_yticklabels(["0.2", "0.4", "0.6", "0.8"], fontsize=9, color="gray")
    ax.set_title(
        "Persona Archetype Profiles (OCEAN + Sensation Seeking)",
        fontsize=13,
        fontweight="bold",
        pad=25,
    )
    ax.legend(loc="upper right", bbox_to_anchor=(1.35, 1.1), fontsize=10)

    if save:
        out = FIGURES_DIR / "fig_5_1_persona_radar.png"
        plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
        print(f"  Saved: {out}")
    plt.close()


def figure_5_2_alignment_bars(agents: pd.DataFrame, save: bool = True) -> None:
    """Figure 5.2: Route-persona alignment by cluster (grouped bar chart)."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    clusters = sorted(agents["cluster_label"].dropna().unique())
    n = len(clusters)
    x = np.arange(n)
    width = 0.35

    base_means, base_sems = [], []
    pers_means, pers_sems = [], []

    valid_clusters = []
    for cluster in clusters:
        ba = agents[(agents["condition"] == "baseline") & (agents["cluster_label"] == cluster)]
        pe = agents[(agents["condition"] == "persona") & (agents["cluster_label"] == cluster)]
        if len(ba) == 0 or len(pe) == 0:
            continue
        valid_clusters.append(cluster)
        base_means.append(ba["avg_alignment"].mean())
        base_sems.append(ba["avg_alignment"].sem())
        pers_means.append(pe["avg_alignment"].mean())
        pers_sems.append(pe["avg_alignment"].sem())

    clusters = valid_clusters
    n = len(clusters)

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("white")

    ax.bar(
        x - width / 2,
        base_means,
        width,
        yerr=base_sems,
        capsize=4,
        label="Baseline",
        color=COLORS["baseline"],
        alpha=0.85,
        edgecolor="white",
        linewidth=0.5,
    )
    ax.bar(
        x + width / 2,
        pers_means,
        width,
        yerr=pers_sems,
        capsize=4,
        label="Persona-Weighted",
        color=COLORS["persona"],
        alpha=0.85,
        edgecolor="white",
        linewidth=0.5,
    )

    # Improvement annotations
    for i in range(n):
        diff = pers_means[i] - base_means[i]
        pct = diff / base_means[i] * 100
        y_pos = max(base_means[i], pers_means[i]) + 0.003
        ax.annotate(
            f"+{pct:.2f}%",
            (x[i], y_pos),
            ha="center",
            fontsize=9,
            fontweight="bold",
            color="#2c3e50",
        )

    short_labels = [c.replace("The ", "") for c in clusters]
    ax.set_xticks(x)
    ax.set_xticklabels(short_labels, fontsize=11)
    ax.set_ylabel("Mean Alignment Score", fontsize=12)
    ax.set_title(
        "Route-Persona Alignment by Archetype (Baseline vs Persona)",
        fontsize=14,
        fontweight="bold",
    )
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.2, axis="y")
    ax.set_axisbelow(True)

    # Set y-axis to start from a meaningful baseline
    all_vals = [v for v in base_means + pers_means if np.isfinite(v)]
    if all_vals:
        y_min = min(all_vals) - 0.01
        y_max = max(all_vals) + 0.008
        ax.set_ylim(y_min, y_max)

    plt.tight_layout()
    if save:
        out = FIGURES_DIR / "fig_5_2_alignment_by_cluster.png"
        plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
        print(f"  Saved: {out}")
    plt.close()


def figure_5_3_boxplot(summaries: pd.DataFrame, save: bool = True) -> None:
    """Figure 5.3: Travel time distribution by condition (box plot)."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    base = summaries[summaries["condition"] == "baseline"]["avg_walk_time_s"]
    pers = summaries[summaries["condition"] == "persona"]["avg_walk_time_s"]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    fig.patch.set_facecolor("white")

    # Left: Walk time box plot
    ax = axes[0]
    bp = ax.boxplot(
        [base, pers],
        tick_labels=["Baseline", "Persona"],
        patch_artist=True,
        widths=0.5,
        medianprops={"color": "black", "linewidth": 2},
        flierprops={"marker": "o", "markersize": 4, "alpha": 0.5},
    )
    for patch, color in zip(bp["boxes"], [COLORS["baseline"], COLORS["persona"]], strict=False):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax.set_ylabel("Average Walk Time (s)", fontsize=12)
    ax.set_title("Walk Time Distribution (30 runs)", fontsize=13, fontweight="bold")
    ax.grid(True, alpha=0.2, axis="y")

    # Add mean markers
    for i, data in enumerate([base, pers], 1):
        ax.scatter(i, data.mean(), color="black", marker="D", s=60, zorder=5)

    # Right: Alignment box plot
    ax = axes[1]
    base_a = summaries[summaries["condition"] == "baseline"]["avg_alignment"]
    pers_a = summaries[summaries["condition"] == "persona"]["avg_alignment"]

    bp = ax.boxplot(
        [base_a, pers_a],
        tick_labels=["Baseline", "Persona"],
        patch_artist=True,
        widths=0.5,
        medianprops={"color": "black", "linewidth": 2},
        flierprops={"marker": "o", "markersize": 4, "alpha": 0.5},
    )
    for patch, color in zip(bp["boxes"], [COLORS["baseline"], COLORS["persona"]], strict=False):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax.set_ylabel("Average Alignment Score", fontsize=12)
    ax.set_title("Alignment Distribution (30 runs)", fontsize=13, fontweight="bold")
    ax.grid(True, alpha=0.2, axis="y")

    for i, data in enumerate([base_a, pers_a], 1):
        ax.scatter(i, data.mean(), color="black", marker="D", s=60, zorder=5)

    fig.suptitle(
        "Experiment 1: Baseline vs Persona-Weighted Routing",
        fontsize=15,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    if save:
        out = FIGURES_DIR / "fig_5_3_time_alignment_boxplot.png"
        plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
        print(f"  Saved: {out}")
    plt.close()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    print("=" * 70)
    print("EXPERIMENT 1 ANALYSIS: Baseline vs Persona-Weighted Routing")
    print("=" * 70)

    print("\n[1/5] Loading data...")
    summaries, agents = load_data()
    print(f"  Run summaries: {len(summaries)} rows")
    print(f"  Agent results: {len(agents):,} rows")

    print("\n[2/5] Assigning persona clusters...")
    agents = assign_clusters(agents)
    cluster_dist = agents[agents["condition"] == "persona"]["cluster_label"].value_counts()
    print("  Cluster distribution (persona condition):")
    for label, count in cluster_dist.items():
        print(f"    {label}: {count:,}")

    print("\n[3/5] Statistical analysis...")
    table = run_analysis(summaries, agents)
    print("\n  TABLE 5.1: Statistical Significance Summary")
    print("  " + "-" * 100)
    print(table.to_string(index=False))

    # Save table
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(TABLES_DIR / "table_5_1_experiment1.csv", index=False)
    print(f"\n  Saved: {TABLES_DIR / 'table_5_1_experiment1.csv'}")

    # Hypothesis testing
    print("\n  HYPOTHESIS TESTS:")
    hyp = test_hypotheses(summaries)
    print(
        f"    H1: Alignment improvement >= 25%: {hyp['alignment_improvement_pct']:+.2f}% -> {'PASS' if hyp['alignment_target_met'] else 'FAIL'}"
    )
    print(
        f"    H2: Time increase <= 15%: {hyp['time_increase_pct']:+.2f}% -> {'PASS' if hyp['time_target_met'] else 'FAIL'}"
    )
    print("\n    Note: Without elevation data, alignment improvement is modest.")
    print("    The SRTM N41E029 DEM will increase persona differentiation.")

    print("\n[4/5] Generating figures...")
    figure_5_1_radar()
    figure_5_2_alignment_bars(agents)
    figure_5_3_boxplot(summaries)

    print("\n[5/5] Summary")
    print("  " + "-" * 50)
    sig_count = (table["Sig"] != "ns").sum()
    print(f"  Significant tests: {sig_count}/{len(table)} (alpha=0.05)")
    print(f"  Alignment: +{hyp['alignment_improvement_pct']:.2f}%")
    print(f"  Walk time: {hyp['time_increase_pct']:+.2f}%")
    print("  Figures: 3 saved to analysis/figures/")
    print("  Table: 1 saved to analysis/tables/")
    print("\nDone.")


if __name__ == "__main__":
    main()
