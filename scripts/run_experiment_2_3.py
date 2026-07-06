"""Run Experiments 2 & 3 plus feasibility proofs for Sprint 6.

Experiment 2: Fleet rebalancing (demand-density vs persona-predictive)
Experiment 3: Behavioral load balancing (standard vs persona-based incentives)
Feasibility 6.3: Serendipity engine (social matching)
Feasibility 6.4: M2M vehicle bidding
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from simulation.models.fleet_model import (
    ZONE_NAMES,
    FleetSimResult,
    run_fleet_simulation,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logger = logging.getLogger(__name__)

FIGURES_DIR = Path("analysis/figures")
TABLES_DIR = Path("analysis/tables")

N_RUNS = 30


# ===================================================================
# EXPERIMENT 2: Fleet Rebalancing
# ===================================================================


def run_experiment_2() -> tuple[list[FleetSimResult], list[FleetSimResult]]:
    """Run 30 runs each of demand-density vs persona-predictive."""
    logger.info("=== EXPERIMENT 2: Fleet Rebalancing ===")

    baseline_results = []
    persona_results = []

    for run_id in range(N_RUNS):
        seed = 42 + run_id

        res_b = run_fleet_simulation(
            rebalance_mode="demand_density",
            seed=seed,
        )
        res_b.run_id = run_id
        baseline_results.append(res_b)

        res_p = run_fleet_simulation(
            rebalance_mode="persona_predictive",
            seed=seed,
        )
        res_p.run_id = run_id
        persona_results.append(res_p)

        if (run_id + 1) % 10 == 0:
            logger.info("  Exp 2: %d/%d runs complete", run_id + 1, N_RUNS)

    return baseline_results, persona_results


def analyze_experiment_2(
    baseline: list[FleetSimResult],
    persona: list[FleetSimResult],
) -> pd.DataFrame:
    """Statistical analysis for Experiment 2."""
    b_wait = np.array([r.avg_wait_time_s for r in baseline])
    p_wait = np.array([r.avg_wait_time_s for r in persona])
    b_served = np.array([r.total_trips_served for r in baseline])
    p_served = np.array([r.total_trips_served for r in persona])
    b_idle = np.array([r.avg_idle_time_s for r in baseline])
    p_idle = np.array([r.avg_idle_time_s for r in persona])

    rows = []
    for label, b_vals, p_vals in [
        ("Avg Wait Time (s)", b_wait, p_wait),
        ("Trips Served", b_served.astype(float), p_served.astype(float)),
        ("Avg Idle Time (s)", b_idle, p_idle),
    ]:
        _t, p = stats.ttest_ind(b_vals, p_vals, equal_var=False)
        n1, n2 = len(b_vals), len(p_vals)
        pooled = np.sqrt(
            ((n1 - 1) * b_vals.var(ddof=1) + (n2 - 1) * p_vals.var(ddof=1)) / (n1 + n2 - 2)
        )
        d = float((p_vals.mean() - b_vals.mean()) / pooled) if pooled > 0 else 0.0
        rows.append(
            {
                "Metric": label,
                "Demand-Density": f"{b_vals.mean():.2f} +/- {b_vals.std():.2f}",
                "Persona-Predict": f"{p_vals.mean():.2f} +/- {p_vals.std():.2f}",
                "Diff": f"{p_vals.mean() - b_vals.mean():+.2f}",
                "p": f"{p:.6f}",
                "d": f"{d:.3f}",
                "Sig": "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns",
            }
        )

    return pd.DataFrame(rows)


def figure_5_4_fleet_heatmap(
    baseline: list[FleetSimResult],
    persona: list[FleetSimResult],
) -> None:
    """Figure 5.4: Fleet idle time by zone (heatmap-like bar chart)."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    b_idle = np.mean([r.zone_idle_counts for r in baseline], axis=0)
    p_idle = np.mean([r.zone_idle_counts for r in persona], axis=0)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
    fig.patch.set_facecolor("white")

    for ax, data, title, color in [
        (axes[0], b_idle, "Demand-Density", "#3498db"),
        (axes[1], p_idle, "Persona-Predictive", "#e74c3c"),
    ]:
        ax.barh(ZONE_NAMES, data / 3600, color=color, alpha=0.8)
        ax.set_xlabel("Total Idle Time (hours)", fontsize=11)
        ax.set_title(title, fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.2, axis="x")

    fig.suptitle(
        "Fleet Idle Time by Campus Zone (30 runs avg)",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    out = FIGURES_DIR / "fig_5_4_fleet_idle_heatmap.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    logger.info("Saved: %s", out)
    plt.close()


# ===================================================================
# EXPERIMENT 3: Behavioral Load Balancing
# ===================================================================


def run_experiment_3(n_runs: int = 30) -> tuple[list[dict], list[dict]]:
    """Simulate congestion event with standard vs behavioral LB."""
    logger.info("=== EXPERIMENT 3: Behavioral Load Balancing ===")

    baseline_results = []
    behavioral_results = []

    for run_id in range(n_runs):
        rng = np.random.default_rng(42 + run_id)

        # Simulate 200 agents converging on one building (Engineering)
        n_agents = 200
        target_zone = 3  # Engineering
        agent_clusters = rng.integers(0, 5, size=n_agents)

        # Baseline: all agents take shortest path to target
        b_congestion = _simulate_congestion_event(
            n_agents,
            target_zone,
            agent_clusters,
            "standard",
            rng,
        )
        baseline_results.append(b_congestion)

        # Behavioral: persona-based incentives
        p_congestion = _simulate_congestion_event(
            n_agents,
            target_zone,
            agent_clusters,
            "behavioral",
            rng,
        )
        behavioral_results.append(p_congestion)

        if (run_id + 1) % 10 == 0:
            logger.info("  Exp 3: %d/%d runs complete", run_id + 1, N_RUNS)

    return baseline_results, behavioral_results


def _simulate_congestion_event(
    n_agents: int,
    target_zone: int,
    agent_clusters: np.ndarray,
    mode: str,
    rng: np.random.Generator,
) -> dict:
    """Simulate congestion at a target zone over 30-minute window."""
    # Capacity of target zone ingress paths
    path_capacity = 50  # agents per 5-min window
    time_steps = 6  # 6 × 5min = 30 minutes

    # Agent arrival distribution
    arrivals = rng.integers(0, time_steps, size=n_agents)
    arrival_bins = np.bincount(arrivals, minlength=time_steps)

    if mode == "behavioral":
        # Agreeable agents (cluster 3=Social, 4=Eco) accept alt routes
        # Neurotic agents (cluster 2=Anxious) get priority
        for i in range(n_agents):
            cluster = agent_clusters[i]
            if cluster in (3, 4) and rng.random() < 0.6:
                # Shift to less congested time slot
                current_slot = arrivals[i]
                min_slot = int(np.argmin(arrival_bins))
                if arrival_bins[min_slot] < arrival_bins[current_slot]:
                    arrival_bins[current_slot] -= 1
                    arrivals[i] = min_slot
                    arrival_bins[min_slot] += 1

    # Compute congestion
    congestion_ratios = arrival_bins / path_capacity
    peak_congestion = float(congestion_ratios.max())
    throughput = float(np.minimum(arrival_bins, path_capacity).sum())
    avg_delay_s = float(
        np.maximum(0, arrival_bins - path_capacity).sum() * 60
    )  # 60s per excess agent

    return {
        "mode": mode,
        "peak_congestion_ratio": peak_congestion,
        "throughput": throughput,
        "avg_delay_s": avg_delay_s,
        "congestion_timeseries": congestion_ratios.tolist(),
    }


def analyze_experiment_3(
    baseline: list[dict],
    behavioral: list[dict],
) -> pd.DataFrame:
    """Statistical analysis for Experiment 3."""
    rows = []
    for metric_name, key in [
        ("Peak Congestion Ratio", "peak_congestion_ratio"),
        ("Total Throughput", "throughput"),
        ("Total Delay (s)", "avg_delay_s"),
    ]:
        b_vals = np.array([r[key] for r in baseline])
        p_vals = np.array([r[key] for r in behavioral])
        _t, p = stats.ttest_ind(b_vals, p_vals, equal_var=False)
        n1, n2 = len(b_vals), len(p_vals)
        pooled = np.sqrt(
            ((n1 - 1) * b_vals.var(ddof=1) + (n2 - 1) * p_vals.var(ddof=1)) / (n1 + n2 - 2)
        )
        d = float((p_vals.mean() - b_vals.mean()) / pooled) if pooled > 0 else 0.0
        rows.append(
            {
                "Metric": metric_name,
                "Standard": f"{b_vals.mean():.2f} +/- {b_vals.std():.2f}",
                "Behavioral": f"{p_vals.mean():.2f} +/- {p_vals.std():.2f}",
                "Diff": f"{p_vals.mean() - b_vals.mean():+.2f}",
                "p": f"{p:.6f}",
                "d": f"{d:.3f}",
                "Sig": "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns",
            }
        )

    return pd.DataFrame(rows)


def figure_5_5_congestion(
    baseline: list[dict],
    behavioral: list[dict],
) -> None:
    """Figure 5.5: Congestion peak comparison (time-series)."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    b_ts = np.mean([r["congestion_timeseries"] for r in baseline], axis=0)
    p_ts = np.mean([r["congestion_timeseries"] for r in behavioral], axis=0)

    time_labels = [f"{i * 5}" for i in range(len(b_ts))]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor("white")

    # Left: time series
    ax = axes[0]
    ax.plot(time_labels, b_ts, "o-", color="#3498db", linewidth=2, label="Standard")
    ax.plot(time_labels, p_ts, "s-", color="#e74c3c", linewidth=2, label="Behavioral")
    ax.axhline(y=1.0, color="gray", linestyle="--", alpha=0.5, label="Capacity")
    ax.set_xlabel("Time (minutes)", fontsize=11)
    ax.set_ylabel("Congestion Ratio (flow/capacity)", fontsize=11)
    ax.set_title("Congestion Time Series", fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(True, alpha=0.2)

    # Right: peak congestion box plot
    ax = axes[1]
    b_peaks = [r["peak_congestion_ratio"] for r in baseline]
    p_peaks = [r["peak_congestion_ratio"] for r in behavioral]
    bp = ax.boxplot(
        [b_peaks, p_peaks],
        tick_labels=["Standard", "Behavioral"],
        patch_artist=True,
        widths=0.5,
        medianprops={"color": "black", "linewidth": 2},
    )
    for patch, color in zip(bp["boxes"], ["#3498db", "#e74c3c"], strict=False):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax.set_ylabel("Peak Congestion Ratio", fontsize=11)
    ax.set_title("Peak Congestion (30 runs)", fontsize=13, fontweight="bold")
    ax.grid(True, alpha=0.2, axis="y")

    fig.suptitle(
        "Experiment 3: Standard vs Behavioral Load Balancing",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    out = FIGURES_DIR / "fig_5_5_congestion_comparison.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    logger.info("Saved: %s", out)
    plt.close()


# ===================================================================
# FEASIBILITY 6.3: Serendipity Engine
# ===================================================================


def run_serendipity_analysis() -> dict:
    """Post-hoc analysis of social matching from existing simulation data."""
    logger.info("=== FEASIBILITY: Serendipity Engine ===")

    agents = pd.read_csv("simulation/output/agent_results.csv")
    persona_cols = ["persona_o", "persona_c", "persona_e", "persona_a", "persona_n", "persona_ss"]

    # Use persona condition, run 0 for analysis
    sub = agents[(agents["condition"] == "persona") & (agents["run_id"] == 0)].copy()
    n = len(sub)

    logger.info("  Analyzing %d agents from persona condition, run 0", n)

    # Compute pairwise cosine similarity (sample 500 for speed)
    sample_size = min(500, n)
    sample = sub.sample(sample_size, random_state=42)
    vectors = sample[persona_cols].values

    # Normalize
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1
    normed = vectors / norms

    sim_matrix = normed @ normed.T

    # Count "compatible" pairs (cosine > 0.7)
    n_pairs = sample_size * (sample_size - 1) // 2
    compatible_mask = sim_matrix > 0.7
    np.fill_diagonal(compatible_mask, False)
    n_compatible = compatible_mask.sum() // 2

    # Natural matches: agents with similar traits on campus at same time
    # Simulate 3-minute time windows across 10-hour day
    rng = np.random.default_rng(42)
    departure_times = rng.uniform(0, 36000, size=sample_size)
    window_s = 180  # 3 minutes

    natural_matches = 0
    nudge_matches = 0

    for i in range(sample_size):
        for j in range(i + 1, sample_size):
            if not compatible_mask[i, j]:
                continue
            time_diff = abs(departure_times[i] - departure_times[j])
            if time_diff <= window_s:
                natural_matches += 1
            elif time_diff <= window_s * 3:  # 1-3 min shift
                nudge_matches += 1

    serendipity_yield = (natural_matches + nudge_matches) / max(n_compatible, 1) * 100

    results = {
        "total_agents": sample_size,
        "total_pairs": n_pairs,
        "compatible_pairs": int(n_compatible),
        "compatibility_rate": n_compatible / n_pairs * 100,
        "natural_matches": natural_matches,
        "nudge_matches": nudge_matches,
        "serendipity_yield": serendipity_yield,
    }

    logger.info(
        "  Compatible pairs (cos>0.7): %d / %d (%.1f%%)",
        n_compatible,
        n_pairs,
        results["compatibility_rate"],
    )
    logger.info("  Natural matches (3-min window): %d", natural_matches)
    logger.info("  Nudge-converted (1-3 min shift): %d", nudge_matches)
    logger.info("  Serendipity yield: %.1f%%", serendipity_yield)

    return results


def figure_7_4_serendipity(results: dict) -> None:
    """Figures 7.4.1 and 7.4.2 for serendipity engine."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.patch.set_facecolor("white")

    # 7.4.1: Match funnel
    ax = axes[0]
    categories = ["All Pairs", "Compatible\n(cos>0.7)", "Natural\nMatches", "Nudge\nMatches"]
    values = [
        results["total_pairs"],
        results["compatible_pairs"],
        results["natural_matches"],
        results["nudge_matches"],
    ]
    colors = ["#95a5a6", "#3498db", "#2ecc71", "#f39c12"]
    ax.barh(categories, values, color=colors, alpha=0.8)
    ax.set_xlabel("Count", fontsize=11)
    ax.set_title("Social Match Funnel", fontsize=13, fontweight="bold")
    ax.set_xscale("symlog")
    ax.grid(True, alpha=0.2, axis="x")

    # 7.4.2: Serendipity yield pie
    ax = axes[1]
    matched = results["natural_matches"] + results["nudge_matches"]
    unmatched = results["compatible_pairs"] - matched
    sizes = [results["natural_matches"], results["nudge_matches"], max(0, unmatched)]
    labels = ["Natural", "Nudge", "Unmatched"]
    colors_pie = ["#2ecc71", "#f39c12", "#e74c3c"]
    ax.pie(
        sizes,
        labels=labels,
        colors=colors_pie,
        autopct="%1.1f%%",
        startangle=90,
        textprops={"fontsize": 11},
    )
    ax.set_title(
        f"Serendipity Yield ({results['serendipity_yield']:.1f}%)", fontsize=13, fontweight="bold"
    )

    fig.suptitle(
        "Serendipity Engine: Social Matching Analysis",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    out = FIGURES_DIR / "fig_7_4_serendipity.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    logger.info("Saved: %s", out)
    plt.close()


# ===================================================================
# FEASIBILITY 6.4: M2M Vehicle Bidding
# ===================================================================


def run_m2m_bidding() -> dict[str, dict]:
    """Run M2M vehicle bidding simulation with 3 strategies."""
    logger.info("=== FEASIBILITY: M2M Vehicle Bidding ===")

    n_vehicles = 10
    n_users = 50
    n_runs = 30
    strategies = ["centralized", "blind_bidding", "psychometric_bidding"]
    all_results: dict[str, list[dict]] = {s: [] for s in strategies}

    for run_id in range(n_runs):
        rng = np.random.default_rng(42 + run_id)

        # Generate users with persona clusters
        user_clusters = rng.integers(0, 5, size=n_users)
        user_locations = rng.uniform(0, 1000, size=(n_users, 2))
        vehicle_locations = rng.uniform(0, 1000, size=(n_vehicles, 2))
        vehicle_energy = rng.uniform(0.3, 1.0, size=n_vehicles)

        for strategy in strategies:
            result = _run_bidding_round(
                user_locations,
                user_clusters,
                vehicle_locations,
                vehicle_energy,
                strategy,
                rng,
            )
            result["run_id"] = run_id
            all_results[strategy].append(result)

    # Aggregate
    summary = {}
    for strategy in strategies:
        runs = all_results[strategy]
        summary[strategy] = {
            "avg_wait_time": np.mean([r["avg_wait_time"] for r in runs]),
            "utilization": np.mean([r["utilization"] for r in runs]),
            "alignment": np.mean([r["alignment"] for r in runs]),
            "fairness_gini": np.mean([r["fairness_gini"] for r in runs]),
        }
        logger.info(
            "  %s: wait=%.1fs, util=%.2f, align=%.3f, gini=%.3f",
            strategy,
            summary[strategy]["avg_wait_time"],
            summary[strategy]["utilization"],
            summary[strategy]["alignment"],
            summary[strategy]["fairness_gini"],
        )

    return summary


def _run_bidding_round(
    user_locs: np.ndarray,
    user_clusters: np.ndarray,
    vehicle_locs: np.ndarray,
    vehicle_energy: np.ndarray,
    strategy: str,
    rng: np.random.Generator,
) -> dict:
    """Run one bidding round."""
    n_users = len(user_locs)
    n_vehicles = len(vehicle_locs)

    # Distance matrix
    dist = np.zeros((n_vehicles, n_users))
    for v in range(n_vehicles):
        for u in range(n_users):
            dist[v, u] = np.linalg.norm(vehicle_locs[v] - user_locs[u])

    # Persona match: cluster similarity
    persona_match = np.zeros((n_vehicles, n_users))
    for v in range(n_vehicles):
        for u in range(n_users):
            # Simple: some vehicles prefer certain clusters
            v_preferred = v % 5
            persona_match[v, u] = 1.0 if user_clusters[u] == v_preferred else 0.5

    assignments = np.full(n_users, -1)
    vehicle_load = np.zeros(n_vehicles)

    if strategy == "centralized":
        # Greedy: assign nearest vehicle
        for u in range(n_users):
            available = [v for v in range(n_vehicles) if vehicle_load[v] < 5]
            if available:
                nearest = min(available, key=lambda v: dist[v, u])
                assignments[u] = nearest
                vehicle_load[nearest] += 1

    elif strategy == "blind_bidding":
        # Vehicles bid based on proximity + energy
        for u in range(n_users):
            available = [v for v in range(n_vehicles) if vehicle_load[v] < 5]
            if available:
                bids = {
                    v: 0.6 * (1 - dist[v, u] / 1500) + 0.4 * vehicle_energy[v] for v in available
                }
                winner = max(bids, key=lambda v: bids[v])
                assignments[u] = winner
                vehicle_load[winner] += 1

    elif strategy == "psychometric_bidding":
        # Bid = α·Proximity + β·Energy + γ·NextDemand + δ·PersonaMatch
        for u in range(n_users):
            available = [v for v in range(n_vehicles) if vehicle_load[v] < 5]
            if available:
                bids = {}
                for v in available:
                    proximity = 1 - dist[v, u] / 1500
                    energy = vehicle_energy[v]
                    demand = 1 - vehicle_load[v] / 5
                    match = persona_match[v, u]
                    bids[v] = 0.3 * proximity + 0.2 * energy + 0.2 * demand + 0.3 * match
                winner = max(bids, key=lambda v: bids[v])
                assignments[u] = winner
                vehicle_load[winner] += 1

    # Compute metrics
    served_mask = assignments >= 0
    wait_times = []
    alignments = []
    for u in range(n_users):
        if served_mask[u]:
            v = assignments[u]
            wait_times.append(dist[v, u] / 3.5)  # scooter speed
            alignments.append(persona_match[v, u])

    # Gini coefficient for fairness
    loads = vehicle_load[vehicle_load > 0]
    if len(loads) > 0:
        sorted_loads = np.sort(loads)
        n = len(sorted_loads)
        gini = float(
            np.sum((2 * np.arange(1, n + 1) - n - 1) * sorted_loads)
            / (n * sorted_loads.sum() + 1e-10)
        )
    else:
        gini = 0.0

    return {
        "avg_wait_time": float(np.mean(wait_times)) if wait_times else 0.0,
        "utilization": float(served_mask.sum() / n_users),
        "alignment": float(np.mean(alignments)) if alignments else 0.0,
        "fairness_gini": gini,
    }


def figure_7_5_bidding(summary: dict[str, dict]) -> None:
    """Figure 7.5.1: Radar chart comparing 3 bidding strategies."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    categories = ["Wait Time\n(inv)", "Utilization", "Alignment", "Fairness\n(inv Gini)"]
    n_cats = len(categories)
    angles = np.linspace(0, 2 * np.pi, n_cats, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw={"projection": "polar"})
    fig.patch.set_facecolor("white")

    colors = {
        "centralized": "#3498db",
        "blind_bidding": "#f39c12",
        "psychometric_bidding": "#e74c3c",
    }
    labels = {
        "centralized": "Centralized",
        "blind_bidding": "Blind Bidding",
        "psychometric_bidding": "Psychometric",
    }

    max_wait = max(v["avg_wait_time"] for v in summary.values())

    for strategy, data in summary.items():
        vals = [
            1 - data["avg_wait_time"] / (max_wait + 1),  # invert: lower wait = better
            data["utilization"],
            data["alignment"],
            1 - data["fairness_gini"],  # invert: lower gini = better
        ]
        vals += vals[:1]
        ax.fill(angles, vals, alpha=0.15, color=colors[strategy])
        ax.plot(angles, vals, linewidth=2, color=colors[strategy], label=labels[strategy])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11, fontweight="bold")
    ax.set_ylim(0, 1.1)
    ax.set_title("M2M Vehicle Bidding: Strategy Comparison", fontsize=13, fontweight="bold", pad=25)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=10)

    plt.tight_layout()
    out = FIGURES_DIR / "fig_7_5_1_bidding_radar.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    logger.info("Saved: %s", out)
    plt.close()


def table_7_5_bidding(summary: dict[str, dict]) -> pd.DataFrame:
    """Table 7.5.1: Strategy comparison."""
    rows = []
    for strategy, data in summary.items():
        rows.append(
            {
                "Strategy": strategy.replace("_", " ").title(),
                "Avg Wait (s)": f"{data['avg_wait_time']:.1f}",
                "Utilization": f"{data['utilization']:.2f}",
                "Alignment": f"{data['alignment']:.3f}",
                "Gini": f"{data['fairness_gini']:.3f}",
            }
        )
    return pd.DataFrame(rows)


# ===================================================================
# MAIN
# ===================================================================


def main() -> None:
    print("=" * 70)
    print("SPRINT 6: Experiments 2-3 + Feasibility Proofs")
    print("=" * 70)

    # --- Experiment 2 ---
    print("\n[1/4] Experiment 2: Fleet Rebalancing")
    b2, p2 = run_experiment_2()
    table_2 = analyze_experiment_2(b2, p2)
    print("\n  TABLE: Experiment 2 Results")
    print(table_2.to_string(index=False))
    figure_5_4_fleet_heatmap(b2, p2)

    # Wait time improvement
    b_wait = np.mean([r.avg_wait_time_s for r in b2])
    p_wait = np.mean([r.avg_wait_time_s for r in p2])
    improvement = (b_wait - p_wait) / b_wait * 100
    print(f"\n  Wait time reduction: {improvement:+.1f}%")
    print(f"  Target (>=20%): {'PASS' if improvement >= 20 else 'FAIL'}")

    # --- Experiment 3 ---
    print("\n[2/4] Experiment 3: Behavioral Load Balancing")
    b3, p3 = run_experiment_3()
    table_3 = analyze_experiment_3(b3, p3)
    print("\n  TABLE: Experiment 3 Results")
    print(table_3.to_string(index=False))
    figure_5_5_congestion(b3, p3)

    # --- Feasibility: Serendipity ---
    print("\n[3/4] Feasibility: Serendipity Engine")
    seren_results = run_serendipity_analysis()
    figure_7_4_serendipity(seren_results)

    # --- Feasibility: M2M Bidding ---
    print("\n[4/4] Feasibility: M2M Vehicle Bidding")
    bidding_results = run_m2m_bidding()
    figure_7_5_bidding(bidding_results)
    table_bid = table_7_5_bidding(bidding_results)
    print("\n  TABLE 7.5.1: Bidding Strategy Comparison")
    print(table_bid.to_string(index=False))

    # Save all tables
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    table_2.to_csv(TABLES_DIR / "table_exp2_fleet.csv", index=False)
    table_3.to_csv(TABLES_DIR / "table_exp3_congestion.csv", index=False)
    table_bid.to_csv(TABLES_DIR / "table_7_5_bidding.csv", index=False)

    print("\n" + "=" * 70)
    print("SPRINT 6 EXPERIMENTS COMPLETE")
    print("=" * 70)
    print(f"  Figures: 4 saved to {FIGURES_DIR}/")
    print(f"  Tables: 3 saved to {TABLES_DIR}/")
    print("Done.")


if __name__ == "__main__":
    main()
