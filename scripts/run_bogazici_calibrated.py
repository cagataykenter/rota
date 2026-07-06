#!/usr/bin/env python3
"""Re-run simulations with real Bogazici trait distributions.

Uses Phase 1 means/SDs instead of Turkish national norms to generate
synthetic personas, then runs Experiment 1 (walk-only) and Experiment 4
(multi-modal) and compares results against the national-norm baseline.
"""

from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats as sp_stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from simulation.models.campus_model import CampusModel
from simulation.models.multimodal_campus_model import MultiModalCampusModel
from src.core.graph import load_campus_graph
from src.core.multimodal_graph import load_infrastructure
from src.core.persona import (
    TURKISH_NORMS_MEANS,
    TURKISH_NORMS_STDS,
    generate_synthetic_personas,
)

GRAPH_PATH = Path("data/campus/campus_graph.graphml")
OUTPUT_DIR = Path("simulation/output")
FIGURE_DIR = Path("analysis/figures")

CSV_PATH = PROJECT_ROOT / (
    "Kampüs Yürüyüş Tercihleri Araştırması _ Campus Walking Preferences "
    "Study  (Yanıtlar) - Form Yanıtları 1.csv"
)


def compute_bogazici_norms(csv_path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Compute trait means and SDs from real Phase 1 data."""
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        rows = list(reader)

    traits = []
    for row in rows:
        tipi = [int(row[6 + j]) for j in range(10)]
        e_raw = (tipi[0] + (8 - tipi[5])) / 2
        a_raw = ((8 - tipi[1]) + tipi[6]) / 2
        c_raw = (tipi[2] + (8 - tipi[7])) / 2
        n_raw = (tipi[3] + (8 - tipi[8])) / 2
        o_raw = (tipi[4] + (8 - tipi[9])) / 2
        ss_raw = (int(row[16]) + int(row[17])) / 2

        traits.append(
            [
                (o_raw - 1) / 6,
                (c_raw - 1) / 6,
                (e_raw - 1) / 6,
                (a_raw - 1) / 6,
                (n_raw - 1) / 6,
                (ss_raw - 1) / 6,
            ]
        )

    arr = np.array(traits)
    return arr.mean(axis=0), arr.std(axis=0)


def run_experiment(
    walk_graph,
    infrastructure,
    means: np.ndarray,
    stds: np.ndarray,
    label: str,
    n_agents: int = 2000,
    n_runs: int = 10,
    base_seed: int = 42,
) -> dict:
    """Run walk-only + multi-modal with given norms."""
    walk_results = []
    mm_results = []

    for run_id in range(n_runs):
        seed = base_seed + run_id
        rng = np.random.default_rng(seed)
        personas = generate_synthetic_personas(
            n_agents,
            rng=rng,
            means=means,
            stds=stds,
        )

        # Walk-only
        t0 = time.monotonic()
        model_w = CampusModel(
            walk_graph,
            personas,
            trips_per_agent=3,
            use_persona_routing=True,
            seed=seed,
        )
        model_w.run_day()
        sw = model_w.get_results_summary()
        sw["elapsed_s"] = time.monotonic() - t0
        walk_results.append(sw)

        # Multi-modal
        t0 = time.monotonic()
        model_mm = MultiModalCampusModel(
            walk_graph,
            personas,
            infrastructure=infrastructure,
            trips_per_agent=3,
            seed=seed,
        )
        model_mm.run_day()
        smm = model_mm.get_results_summary()
        smm["elapsed_s"] = time.monotonic() - t0
        mm_results.append(smm)

        print(
            f"  [{label}] Run {run_id + 1}/{n_runs}: "
            f"walk={sw['avg_alignment']:.4f}  "
            f"mm={smm['avg_alignment']:.4f}  "
            f"mm_time={smm['avg_time_s']:.0f}s"
        )

    return {
        "label": label,
        "walk": walk_results,
        "multimodal": mm_results,
    }


def compare_conditions(
    national: dict,
    bogazici: dict,
) -> dict:
    """Statistical comparison between norm calibrations."""
    comparisons = {}

    for condition in ["walk", "multimodal"]:
        nat_align = [r["avg_alignment"] for r in national[condition]]
        bog_align = [r["avg_alignment"] for r in bogazici[condition]]

        nat_arr = np.array(nat_align)
        bog_arr = np.array(bog_align)

        t_stat, p_val = sp_stats.ttest_ind(nat_arr, bog_arr, equal_var=False)
        pooled = np.sqrt((nat_arr.std() ** 2 + bog_arr.std() ** 2) / 2)
        d = (bog_arr.mean() - nat_arr.mean()) / pooled if pooled > 0 else 0

        comparisons[condition] = {
            "national_mean": float(nat_arr.mean()),
            "national_std": float(nat_arr.std()),
            "bogazici_mean": float(bog_arr.mean()),
            "bogazici_std": float(bog_arr.std()),
            "diff": float(bog_arr.mean() - nat_arr.mean()),
            "cohens_d": float(d),
            "p_value": float(p_val),
        }

    return comparisons


def print_summary(comparisons: dict, nat: dict, bog: dict) -> None:
    """Print comparison table."""
    print(f"\n{'=' * 70}")
    print("NATIONAL NORMS vs BOGAZICI-CALIBRATED SIMULATION")
    print(f"{'=' * 70}")

    for cond in ["walk", "multimodal"]:
        c = comparisons[cond]
        sig = (
            "***"
            if c["p_value"] < 0.001
            else ("**" if c["p_value"] < 0.01 else ("*" if c["p_value"] < 0.05 else "ns"))
        )
        print(
            f"  {cond:<15s}  National={c['national_mean']:.4f}  "
            f"Bogazici={c['bogazici_mean']:.4f}  "
            f"d={c['cohens_d']:+.3f}  {sig}"
        )

    # Mode split comparison
    nat_mm = nat["multimodal"]
    bog_mm = bog["multimodal"]

    nat_splits = _avg_mode_split(nat_mm)
    bog_splits = _avg_mode_split(bog_mm)

    print("\n  Mode Split Comparison:")
    print(f"  {'Mode':<12s} {'National':>10s} {'Bogazici':>10s}")
    all_modes = sorted(set(list(nat_splits.keys()) + list(bog_splits.keys())))
    for mode in all_modes:
        print(f"  {mode:<12s} {nat_splits.get(mode, 0):>10.1%} {bog_splits.get(mode, 0):>10.1%}")

    # Time comparison
    nat_time = np.mean([r["avg_time_s"] for r in nat_mm])
    bog_time = np.mean([r["avg_time_s"] for r in bog_mm])
    print(f"\n  Avg MM time: National={nat_time:.0f}s  Bogazici={bog_time:.0f}s")

    print(f"{'=' * 70}\n")


def _avg_mode_split(results: list[dict]) -> dict[str, float]:
    all_modes: set[str] = set()
    for r in results:
        all_modes.update(r.get("mode_split", {}).keys())
    avg = {}
    for mode in all_modes:
        vals = [r.get("mode_split", {}).get(mode, 0) for r in results]
        avg[mode] = float(np.mean(vals))
    return avg


def generate_figures(
    comparisons: dict,
    nat: dict,
    bog: dict,
) -> None:
    """Generate comparison figures."""
    import matplotlib.pyplot as plt

    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    # Figure 1: Alignment comparison (4 bars)
    fig, ax = plt.subplots(figsize=(9, 5))
    labels = [
        "Walk-Only\n(National)",
        "Walk-Only\n(Bogazici)",
        "Multi-Modal\n(National)",
        "Multi-Modal\n(Bogazici)",
    ]
    means = [
        comparisons["walk"]["national_mean"],
        comparisons["walk"]["bogazici_mean"],
        comparisons["multimodal"]["national_mean"],
        comparisons["multimodal"]["bogazici_mean"],
    ]
    stds = [
        comparisons["walk"]["national_std"],
        comparisons["walk"]["bogazici_std"],
        comparisons["multimodal"]["national_std"],
        comparisons["multimodal"]["bogazici_std"],
    ]
    colors = ["#78909C", "#FF7043", "#78909C", "#FF7043"]

    bars = ax.bar(labels, means, yerr=stds, capsize=5, color=colors, edgecolor="white", width=0.5)

    # Annotate d values
    for cond, x_pos in [("walk", 0.5), ("multimodal", 2.5)]:
        c = comparisons[cond]
        sig = (
            "***"
            if c["p_value"] < 0.001
            else ("**" if c["p_value"] < 0.01 else ("*" if c["p_value"] < 0.05 else "ns"))
        )
        ax.text(
            x_pos,
            max(means) * 1.05,
            f"d={c['cohens_d']:+.3f} {sig}",
            ha="center",
            fontsize=10,
            style="italic",
        )

    ax.set_ylabel("Alignment Score")
    ax.set_title(
        "Alignment: National Norms vs Bogazici-Calibrated Personas\n"
        "(2,000 agents × 10 runs per condition)"
    )
    ax.set_ylim(0, max(means) * 1.2)

    plt.tight_layout()
    path = FIGURE_DIR / "fig_bogazici_calibrated_alignment.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")

    # Figure 2: Mode split side-by-side
    nat_splits = _avg_mode_split(nat["multimodal"])
    bog_splits = _avg_mode_split(bog["multimodal"])
    modes = sorted(set(list(nat_splits.keys()) + list(bog_splits.keys())))
    mode_labels_fig = [m.capitalize() for m in modes]

    x = np.arange(len(modes))
    width = 0.35
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(
        x - width / 2,
        [nat_splits.get(m, 0) for m in modes],
        width,
        label="National Norms",
        color="#78909C",
        edgecolor="white",
    )
    ax.bar(
        x + width / 2,
        [bog_splits.get(m, 0) for m in modes],
        width,
        label="Bogazici-Calibrated",
        color="#FF7043",
        edgecolor="white",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(mode_labels_fig)
    ax.set_ylabel("Mode Share")
    ax.set_title("Mode Split: National vs Bogazici-Calibrated Norms")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = FIGURE_DIR / "fig_bogazici_calibrated_mode_split.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def save_results(comparisons: dict) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "bogazici_calibrated_comparison.json"
    with open(path, "w") as f:
        json.dump(comparisons, f, indent=2)
    print(f"  Results saved to {path}")


def main() -> None:
    print("Computing Bogazici norms from Phase 1 data...")
    bog_means, bog_stds = compute_bogazici_norms(CSV_PATH)
    print(f"  Means: {bog_means.round(3)}")
    print(f"  SDs:   {bog_stds.round(3)}")
    print(f"  vs National: {TURKISH_NORMS_MEANS}")

    print("\nLoading campus graph...")
    walk_graph = load_campus_graph(GRAPH_PATH)
    infrastructure = load_infrastructure()
    print(f"  {walk_graph.number_of_nodes()} nodes, {walk_graph.number_of_edges()} edges")

    n_agents = 2000
    n_runs = 10

    print(f"\n--- National Norms ({n_agents} agents, {n_runs} runs) ---")
    national = run_experiment(
        walk_graph,
        infrastructure,
        TURKISH_NORMS_MEANS,
        TURKISH_NORMS_STDS,
        "National",
        n_agents,
        n_runs,
    )

    print(f"\n--- Bogazici-Calibrated ({n_agents} agents, {n_runs} runs) ---")
    bogazici = run_experiment(
        walk_graph,
        infrastructure,
        bog_means,
        bog_stds,
        "Bogazici",
        n_agents,
        n_runs,
    )

    comparisons = compare_conditions(national, bogazici)
    print_summary(comparisons, national, bogazici)
    generate_figures(comparisons, national, bogazici)
    save_results(comparisons)


if __name__ == "__main__":
    main()
