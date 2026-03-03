#!/usr/bin/env python3
"""Download and build the Bogazici University campus graph.

This script orchestrates the full pipeline:
1. Download pedestrian network from OSM
2. Download building footprints
3. Add elevation data (requires SRTM DEM file)
4. Compute walking times with grade impedance
5. Annotate surface types and scenic scores
6. Annotate crowding, weather exposure, and safety lighting
7. Save to data/campus/
8. Print summary

Usage:
    python scripts/download_campus_graph.py
    python scripts/download_campus_graph.py --no-elevation  # skip DEM (for testing)
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.edge_annotations import (
    annotate_crowding_level,
    annotate_safety_lighting,
    annotate_surface_types,
    annotate_weather_exposure,
    compute_scenic_scores,
)
from src.core.graph import (
    BOGAZICI,
    add_elevation_from_raster,
    add_grade_impedance,
    download_building_footprints,
    download_pedestrian_graph,
    graph_summary,
    save_graph,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Download Bogazici campus graph")
    parser.add_argument(
        "--no-elevation",
        action="store_true",
        help="Skip elevation enrichment (useful if DEM not yet downloaded)",
    )
    parser.add_argument(
        "--dem-path",
        type=str,
        default="data/elevation/N41E029.tif",
        help="Path to SRTM DEM GeoTIFF",
    )
    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info("Bogazici University Campus Graph Pipeline")
    logger.info("=" * 60)

    # Step 1: Download pedestrian network
    logger.info("[1/8] Downloading pedestrian network...")
    graph = download_pedestrian_graph(BOGAZICI)

    # Step 2: Download building footprints
    logger.info("[2/8] Downloading building footprints...")
    try:
        buildings = download_building_footprints(BOGAZICI)
        buildings_path = Path("data/campus/buildings.geojson")
        buildings_path.parent.mkdir(parents=True, exist_ok=True)
        buildings.to_file(str(buildings_path), driver="GeoJSON")
        logger.info("Saved %d buildings to %s", len(buildings), buildings_path)
    except Exception:
        logger.warning("Building download failed (non-critical), continuing...")

    # Step 3: Add elevation
    if not args.no_elevation:
        logger.info("[3/8] Adding elevation from DEM...")
        try:
            graph = add_elevation_from_raster(graph, dem_path=args.dem_path)
        except FileNotFoundError as e:
            logger.warning("DEM not found: %s. Skipping elevation.", e)
            logger.warning("Download SRTM N41E029 tile to data/elevation/N41E029.tif")
    else:
        logger.info("[3/8] Skipping elevation (--no-elevation flag)")

    # Step 4: Compute grade impedance
    logger.info("[4/8] Computing walking times with grade impedance...")
    graph = add_grade_impedance(graph)

    # Step 5: Annotate surface types and scenic scores
    logger.info("[5/8] Annotating surface types and scenic scores...")
    graph = annotate_surface_types(graph)
    graph = compute_scenic_scores(graph)

    # Step 6: Annotate crowding, weather, and lighting
    logger.info("[6/8] Annotating crowding, weather exposure, and safety lighting...")
    graph = annotate_crowding_level(graph)
    graph = annotate_weather_exposure(graph)
    graph = annotate_safety_lighting(graph)

    # Step 7: Save
    logger.info("[7/8] Saving graph...")
    graphml_path, json_path = save_graph(graph)

    # Step 8: Print summary
    logger.info("[8/8] Computing summary...")
    summary = graph_summary(graph)
    logger.info("=" * 60)
    logger.info("Campus Graph Summary")
    logger.info("=" * 60)
    logger.info("  Nodes: %d", summary["nodes"])
    logger.info("  Edges: %d", summary["edges"])
    logger.info("  Total length: %.2f km", summary["total_length_km"])
    logger.info("  Steps/stairs: %d edges", summary["steps_edges"])
    if summary["elevation_min"] is not None:
        logger.info(
            "  Elevation: %.0f–%.0f m",
            summary["elevation_min"],
            summary["elevation_max"],
        )
    logger.info("  Highway types: %s", summary["highway_types"])
    logger.info("  GraphML: %s", graphml_path)
    logger.info("  Summary: %s", json_path)
    logger.info("Done!")


if __name__ == "__main__":
    main()
