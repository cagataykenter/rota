"""Paired multi-modal Mesa experiment.

Runs walk-only vs multi-modal simulation with identical personas
and trips per run for paired statistical comparison.
"""

from __future__ import annotations

import csv
import json
import time as time_mod
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
from scipy import stats

from simulation.models.campus_model import CampusModel
from simulation.models.multimodal_campus_model import MultiModalCampusModel
from src.core.multimodal_graph import load_infrastructure
from src.core.persona import PersonaProfile, generate_synthetic_personas

GRAPH_PATH = Path("data/campus/campus_graph.graphml")
OUTPUT_DIR = Path("simulation/output")


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------


@dataclass
class MultiModalRunResult:
    """Result from a single paired run."""

    condition: str
    run_id: int
    seed: int
    n_agents: int
    completed_trips: int
    total_trips: int
    avg_time_s: float
    avg_distance_m: float
    avg_alignment: float
    std_alignment: float
    avg_co2_g: float
    avg_transfers: float
    mode_split: dict[str, float] = field(default_factory=dict)
    elapsed_s: float = 0.0


# ---------------------------------------------------------------------------
# Experiment runner
# ---------------------------------------------------------------------------


def run_paired_experiment(
    walk_graph: nx.MultiDiGraph,
    *,
    n_agents: int = 2000,
    trips_per_agent: int = 3,
    n_runs: int = 10,
    base_seed: int = 42,
    infrastructure: dict | None = None,
) -> list[MultiModalRunResult]:
    """Run paired walk-only vs multi-modal experiment."""
    if infrastructure is None:
        infrastructure = load_infrastructure()

    results: list[MultiModalRunResult] = []

    for run_id in range(n_runs):
        seed = base_seed + run_id
        rng = np.random.default_rng(seed)
        personas = generate_synthetic_personas(n_agents, rng=rng, norms="turkish")

        print(f"\n--- Run {run_id + 1}/{n_runs} (seed={seed}) ---")

        # Condition A: Walk-only
        res_walk = _run_walk_only(
            walk_graph,
            personas,
            trips_per_agent,
            seed,
            run_id,
        )
        results.append(res_walk)

        # Condition B: Multi-modal
        res_mm = _run_multimodal(
            walk_graph,
            personas,
            infrastructure,
            trips_per_agent,
            seed,
            run_id,
        )
        results.append(res_mm)

        print(f"  Walk:  align={res_walk.avg_alignment:.4f}  time={res_walk.avg_time_s:.0f}s")
        print(
            f"  MM:    align={res_mm.avg_alignment:.4f}  "
            f"time={res_mm.avg_time_s:.0f}s  "
            f"co2={res_mm.avg_co2_g:.1f}g"
        )

    return results


def _run_walk_only(
    graph: nx.MultiDiGraph,
    personas: list[PersonaProfile],
    trips_per_agent: int,
    seed: int,
    run_id: int,
) -> MultiModalRunResult:
    """Run walk-only baseline."""
    start = time_mod.monotonic()
    model = CampusModel(
        graph,
        personas,
        trips_per_agent=trips_per_agent,
        use_persona_routing=True,
        seed=seed,
    )
    model.run_day()
    summary = model.get_results_summary()
    elapsed = time_mod.monotonic() - start

    return MultiModalRunResult(
        condition="walk_only",
        run_id=run_id,
        seed=seed,
        n_agents=len(personas),
        completed_trips=summary["completed_trips"],
        total_trips=summary["total_trips"],
        avg_time_s=summary["avg_walk_time_s"],
        avg_distance_m=summary["avg_distance_m"],
        avg_alignment=summary["avg_alignment"],
        std_alignment=summary["std_alignment"],
        avg_co2_g=0.0,
        avg_transfers=0.0,
        mode_split={"walk": 1.0},
        elapsed_s=elapsed,
    )


def _run_multimodal(
    walk_graph: nx.MultiDiGraph,
    personas: list[PersonaProfile],
    infrastructure: dict,
    trips_per_agent: int,
    seed: int,
    run_id: int,
) -> MultiModalRunResult:
    """Run multi-modal with persona mode preferences."""
    start = time_mod.monotonic()
    model = MultiModalCampusModel(
        walk_graph,
        personas,
        infrastructure=infrastructure,
        trips_per_agent=trips_per_agent,
        seed=seed,
    )
    model.run_day()
    summary = model.get_results_summary()
    elapsed = time_mod.monotonic() - start

    return MultiModalRunResult(
        condition="multimodal",
        run_id=run_id,
        seed=seed,
        n_agents=len(personas),
        completed_trips=summary["completed_trips"],
        total_trips=summary["total_trips"],
        avg_time_s=summary["avg_time_s"],
        avg_distance_m=summary["avg_distance_m"],
        avg_alignment=summary["avg_alignment"],
        std_alignment=summary["std_alignment"],
        avg_co2_g=summary["avg_co2_g"],
        avg_transfers=summary["avg_transfers"],
        mode_split=summary.get("mode_split", {}),
        elapsed_s=elapsed,
    )


# ---------------------------------------------------------------------------
# Statistical analysis
# ---------------------------------------------------------------------------


def analyze_results(
    results: list[MultiModalRunResult],
) -> dict[str, Any]:
    """Paired t-tests and effect sizes for walk vs multi-modal."""
    walk = [r for r in results if r.condition == "walk_only"]
    mm = [r for r in results if r.condition == "multimodal"]

    # Sort by run_id for pairing
    walk.sort(key=lambda r: r.run_id)
    mm.sort(key=lambda r: r.run_id)

    analysis: dict[str, Any] = {
        "n_runs": len(walk),
        "n_agents": walk[0].n_agents if walk else 0,
    }

    for metric in ("avg_alignment", "avg_time_s", "avg_distance_m"):
        vals_w = np.array([getattr(r, metric) for r in walk])
        vals_m = np.array([getattr(r, metric) for r in mm])
        analysis[metric] = _paired_test(vals_w, vals_m, metric)

    # Mode split summary
    mode_splits = [r.mode_split for r in mm]
    avg_split = _average_mode_split(mode_splits)
    analysis["avg_mode_split"] = avg_split

    # CO2 summary (multi-modal only)
    co2s = np.array([r.avg_co2_g for r in mm])
    analysis["co2_summary"] = {
        "mean": float(co2s.mean()),
        "std": float(co2s.std()),
    }

    # Transfers summary
    transfers = np.array([r.avg_transfers for r in mm])
    analysis["transfers_summary"] = {
        "mean": float(transfers.mean()),
        "std": float(transfers.std()),
    }

    return analysis


def _paired_test(
    a: np.ndarray,
    b: np.ndarray,
    label: str,
) -> dict[str, float]:
    """Run paired t-test and compute Cohen's d."""
    diff = b - a
    t_stat, p_val = stats.ttest_rel(a, b)
    pooled_std = np.sqrt((a.std() ** 2 + b.std() ** 2) / 2)
    cohens_d = float(diff.mean() / pooled_std) if pooled_std > 0 else 0.0

    return {
        "walk_mean": float(a.mean()),
        "walk_std": float(a.std()),
        "mm_mean": float(b.mean()),
        "mm_std": float(b.std()),
        "diff_mean": float(diff.mean()),
        "t_stat": float(t_stat),
        "p_value": float(p_val),
        "cohens_d": cohens_d,
        "significant": p_val < 0.05,
    }


def _average_mode_split(splits: list[dict[str, float]]) -> dict[str, float]:
    """Average mode split across runs."""
    all_modes: set[str] = set()
    for s in splits:
        all_modes.update(s.keys())

    avg: dict[str, float] = {}
    for mode in sorted(all_modes):
        vals = [s.get(mode, 0.0) for s in splits]
        avg[mode] = float(np.mean(vals))
    return avg


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


def print_summary(analysis: dict) -> None:
    """Print comparison table."""
    print(f"\n{'=' * 65}")
    print("MULTI-MODAL MESA EXPERIMENT RESULTS")
    print(f"{'=' * 65}")
    print(f"Runs: {analysis['n_runs']}  |  Agents: {analysis['n_agents']}")
    print(f"{'-' * 65}")

    for metric in ("avg_alignment", "avg_time_s", "avg_distance_m"):
        d = analysis[metric]
        sig = (
            "***"
            if d["p_value"] < 0.001
            else ("**" if d["p_value"] < 0.01 else ("*" if d["p_value"] < 0.05 else "ns"))
        )
        print(
            f"  {metric:<20s}  Walk={d['walk_mean']:.4f}  "
            f"MM={d['mm_mean']:.4f}  d={d['cohens_d']:+.3f}  {sig}"
        )

    print("\nMode Split (multi-modal):")
    for mode, pct in analysis["avg_mode_split"].items():
        print(f"  {mode:<12s}: {pct:.1%}")

    co2 = analysis["co2_summary"]
    print(f"\nCO2: {co2['mean']:.1f} ± {co2['std']:.1f} g/trip")
    tr = analysis["transfers_summary"]
    print(f"Transfers: {tr['mean']:.2f} ± {tr['std']:.2f} per trip")
    print(f"{'=' * 65}\n")


def save_results(
    results: list[MultiModalRunResult],
    analysis: dict,
    output_dir: Path,
) -> None:
    """Save results CSV and analysis JSON."""
    output_dir.mkdir(parents=True, exist_ok=True)

    # CSV
    csv_path = output_dir / "multimodal_mesa_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "condition",
                "run_id",
                "seed",
                "n_agents",
                "completed_trips",
                "total_trips",
                "avg_time_s",
                "avg_distance_m",
                "avg_alignment",
                "std_alignment",
                "avg_co2_g",
                "avg_transfers",
                "mode_split",
                "elapsed_s",
            ],
        )
        writer.writeheader()
        for r in results:
            row = asdict(r)
            row["mode_split"] = json.dumps(row["mode_split"])
            writer.writerow(row)
    print(f"Results saved to {csv_path}")

    # JSON analysis
    json_path = output_dir / "multimodal_mesa_analysis.json"
    with open(json_path, "w") as f:
        json.dump(analysis, f, indent=2, default=str)
    print(f"Analysis saved to {json_path}")
