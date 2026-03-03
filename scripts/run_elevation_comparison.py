"""Re-run Experiment 1 with elevation-aware graph and compare to flat results.

The original experiments ran on a flat campus graph (elevation=0 everywhere).
Now that SRTM 30m DEM data is integrated (4m-135m), this script re-runs
Experiment 1 and produces a side-by-side comparison.

Usage: python -u scripts/run_elevation_comparison.py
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

GRAPH_PATH = Path("data/campus/campus_graph.graphml")
CONFIG_PATH = Path("simulation/experiments/baseline_vs_persona.yaml")
OUTPUT_DIR = Path("simulation/output/exp1_elevation")


def _verify_elevation(graph: object) -> dict[str, float]:
    """Check that the graph has real elevation data."""
    import networkx as nx

    g: nx.MultiDiGraph = graph  # type: ignore[assignment]
    elevations = [
        float(g.nodes[n].get("elevation", 0.0)) for n in g.nodes
    ]
    grades = [
        abs(float(d.get("grade", 0.0)))
        for _, _, d in g.edges(data=True)
    ]
    stats = {
        "elev_min": min(elevations),
        "elev_max": max(elevations),
        "elev_range": max(elevations) - min(elevations),
        "mean_abs_grade": sum(grades) / len(grades) if grades else 0.0,
        "steep_edges": sum(1 for g in grades if g > 0.05),
    }
    return stats


def main() -> None:
    logger.info("=" * 60)
    logger.info("ELEVATION COMPARISON: Re-running Experiment 1")
    logger.info("=" * 60)

    if not GRAPH_PATH.exists():
        logger.error("Campus graph not found at %s", GRAPH_PATH)
        sys.exit(1)

    # Load graph and verify elevation
    logger.info("Loading elevation-aware campus graph...")
    graph = load_campus_graph(GRAPH_PATH)
    elev = _verify_elevation(graph)
    logger.info(
        "Elevation: %.0fm - %.0fm (range %.0fm), %d steep edges (>5%%)",
        elev["elev_min"], elev["elev_max"],
        elev["elev_range"], elev["steep_edges"],
    )

    if elev["elev_range"] < 1.0:
        logger.error("Graph has no elevation data! Run download_campus_graph.py first.")
        sys.exit(1)

    # Load same experiment config
    config = ExperimentConfig.from_yaml(CONFIG_PATH)
    config.output_dir = str(OUTPUT_DIR)
    logger.info(
        "Experiment: %s (%d conditions x %d runs)",
        config.name, len(config.conditions), config.n_runs,
    )

    # Run experiment with elevation-aware graph
    runner = ExperimentRunner(config=config)
    runner.run_all(graph, base_seed=42)

    # Save results
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = runner.save_results(OUTPUT_DIR / "run_summaries.csv")
    logger.info("Results saved to %s", output_path)

    # Quick comparison
    for metric, label in [
        ("avg_alignment", "Alignment"),
        ("avg_walk_time_s", "Walk Time"),
    ]:
        s = compare_conditions(runner.results, "baseline", "persona", metric)
        logger.info("=== %s ===", label)
        logger.info("  Baseline: %.6f +/- %.6f", s["mean_a"], s["std_a"])
        logger.info("  Persona:  %.6f +/- %.6f", s["mean_b"], s["std_b"])
        logger.info("  Diff: %+.6f, d=%.4f, p=%.6f", s["difference"], s["cohens_d"], s["p_value"])

    logger.info("Done. Run elevation_comparison.py for full analysis.")


if __name__ == "__main__":
    main()
