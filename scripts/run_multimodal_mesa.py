#!/usr/bin/env python3
"""Run paired walk-only vs multi-modal Mesa experiment.

Usage:
    python scripts/run_multimodal_mesa.py
    python scripts/run_multimodal_mesa.py --n-agents 50 --n-runs 2  # smoke test
    python scripts/run_multimodal_mesa.py --n-agents 2000 --n-runs 10  # full
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from simulation.experiments.multimodal_mesa_experiment import (
    analyze_results,
    print_summary,
    run_paired_experiment,
    save_results,
)
from src.core.graph import load_campus_graph
from src.core.multimodal_graph import load_infrastructure

GRAPH_PATH = Path("data/campus/campus_graph.graphml")
OUTPUT_DIR = Path("simulation/output")
FIGURE_DIR = Path("analysis/figures")


def main() -> None:
    """Run the multi-modal Mesa experiment."""
    args = parse_args()

    print("Multi-Modal Mesa Experiment")
    print(f"  Agents: {args.n_agents}")
    print(f"  Runs:   {args.n_runs}")
    print(f"  Seed:   {args.seed}")
    print()

    # Load data
    print("Loading campus graph...")
    walk_graph = load_campus_graph(GRAPH_PATH)
    infrastructure = load_infrastructure()
    print(f"  {walk_graph.number_of_nodes()} nodes, {walk_graph.number_of_edges()} edges")

    # Run experiment
    start = time.monotonic()
    results = run_paired_experiment(
        walk_graph,
        n_agents=args.n_agents,
        trips_per_agent=args.trips_per_agent,
        n_runs=args.n_runs,
        base_seed=args.seed,
        infrastructure=infrastructure,
    )
    total_time = time.monotonic() - start

    # Analyze
    analysis = analyze_results(results)
    print_summary(analysis)
    print(f"Total experiment time: {total_time:.1f}s")

    # Save
    save_results(results, analysis, OUTPUT_DIR)

    # Generate figures
    if not args.no_figures:
        _generate_figures(results, analysis)


def _generate_figures(results: list, analysis: dict) -> None:
    """Generate thesis figures from results."""
    try:
        from analysis.multimodal_mesa_figures import (
            generate_all_figures,
        )

        generate_all_figures(results, analysis, FIGURE_DIR)
    except ImportError:
        print("Figure generation skipped (module not yet available)")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run paired walk-only vs multi-modal experiment",
    )
    parser.add_argument(
        "--n-agents",
        type=int,
        default=2000,
        help="Number of agents per run (default: 2000)",
    )
    parser.add_argument(
        "--n-runs",
        type=int,
        default=10,
        help="Number of paired runs (default: 10)",
    )
    parser.add_argument(
        "--trips-per-agent",
        type=int,
        default=3,
        help="Trips per agent (default: 3)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Base random seed (default: 42)",
    )
    parser.add_argument(
        "--no-figures",
        action="store_true",
        help="Skip figure generation",
    )
    return parser.parse_args()


if __name__ == "__main__":
    main()
