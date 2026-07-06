"""Run Experiment 1: Baseline vs Persona-weighted routing.

Usage: python -u scripts/run_experiment_1.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from simulation.experiments.framework import (
    ExperimentConfig,
    ExperimentRunner,
    compare_conditions,
)
from src.core.graph import load_campus_graph

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    # Load campus graph
    graph_path = Path("data/campus/campus_graph.graphml")
    if not graph_path.exists():
        logger.error("Campus graph not found at %s", graph_path)
        sys.exit(1)

    logger.info("Loading campus graph...")
    graph = load_campus_graph(graph_path)
    logger.info(
        "Graph loaded: %d nodes, %d edges", graph.number_of_nodes(), graph.number_of_edges()
    )

    # Load experiment config
    config = ExperimentConfig.from_yaml("simulation/experiments/baseline_vs_persona.yaml")
    logger.info(
        "Experiment: %s (%d conditions × %d runs)",
        config.name,
        len(config.conditions),
        config.n_runs,
    )

    # Run
    runner = ExperimentRunner(config=config)
    runner.run_all(graph, base_seed=42)

    # Save results
    output_path = runner.save_results()
    logger.info("Results saved to %s", output_path)

    # Statistical comparison
    stats = compare_conditions(runner.results, "baseline", "persona", "avg_alignment")
    logger.info("=== Alignment Comparison ===")
    logger.info("  Baseline: %.6f ± %.6f", stats["mean_a"], stats["std_a"])
    logger.info("  Persona:  %.6f ± %.6f", stats["mean_b"], stats["std_b"])
    logger.info("  Difference: %.6f", stats["difference"])
    logger.info("  Cohen's d: %.4f", stats["cohens_d"])
    logger.info("  p-value: %.6f", stats["p_value"])
    logger.info("  Significant: %s", stats["significant"])

    time_stats = compare_conditions(runner.results, "baseline", "persona", "avg_walk_time_s")
    logger.info("=== Walk Time Comparison ===")
    logger.info("  Baseline: %.1f ± %.1f s", time_stats["mean_a"], time_stats["std_a"])
    logger.info("  Persona:  %.1f ± %.1f s", time_stats["mean_b"], time_stats["std_b"])
    logger.info("  Difference: %.1f s", time_stats["difference"])
    logger.info("  p-value: %.6f", time_stats["p_value"])


if __name__ == "__main__":
    main()
