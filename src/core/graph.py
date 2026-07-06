"""Campus graph construction from OpenStreetMap data.

Downloads, processes, and enriches a pedestrian network graph for
Bogazici University campuses using OSMnx and NetworkX.
"""

from __future__ import annotations

import contextlib
import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import networkx as nx
import osmnx as ox

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Campus configuration
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CampusConfig:
    """Geographic configuration for a campus area."""

    name: str
    bbox: tuple[float, float, float, float]  # (west, south, east, north)
    center: tuple[float, float]  # (lat, lon)
    radius_m: int = 1200

    @property
    def bbox_overpass(self) -> tuple[float, float, float, float]:
        """Return bbox in Overpass order: (south, west, north, east)."""
        w, s, e, n = self.bbox
        return (s, w, n, e)


# Bogazici University — all 4 campuses in Bebek/Hisarüstü
# bbox with ~200m buffer around campus polygons for connecting paths
BOGAZICI = CampusConfig(
    name="Bogazici University",
    bbox=(29.0363, 41.0780, 29.0573, 41.0918),
    center=(41.083, 29.048),
    radius_m=1200,
)

# Sub-campus centers (from OSM way centroids)
SOUTH_CAMPUS = (41.0834, 29.0510)  # Güney Yerleşkesi, Bebek
NORTH_CAMPUS = (41.0869, 29.0443)  # Kuzey Yerleşkesi, Hisarüstü
HISAR_CAMPUS = (41.0890, 29.0510)  # Hisar Kampüs, Nispetiye Cd.
UCAKSAVAR_CAMPUS = (41.0854, 29.0401)  # Uçaksavar Yerleşkesi


# ---------------------------------------------------------------------------
# OSMnx configuration
# ---------------------------------------------------------------------------

EXTRA_WAY_TAGS = [
    "surface",
    "covered",
    "lit",
    "width",
    "incline",
    "wheelchair",
    "handrail",
    "step_count",
    "tactile_paving",
]

EXTRA_NODE_TAGS = [
    "crossing",
    "barrier",
    "entrance",
]


def configure_osmnx() -> None:
    """Configure OSMnx to capture extra tags relevant to pedestrian routing."""
    ox.settings.useful_tags_way += EXTRA_WAY_TAGS
    ox.settings.useful_tags_node += EXTRA_NODE_TAGS
    ox.settings.log_console = False
    ox.settings.use_cache = True
    ox.settings.cache_folder = "data/osm/cache"


# ---------------------------------------------------------------------------
# Graph download
# ---------------------------------------------------------------------------


def download_pedestrian_graph(
    config: CampusConfig = BOGAZICI,
) -> nx.MultiDiGraph:
    """Download the pedestrian walking network from OSM.

    Args:
        config: Campus geographic configuration.

    Returns:
        NetworkX MultiDiGraph with OSM way/node attributes.
    """
    configure_osmnx()
    logger.info("Downloading pedestrian graph for %s...", config.name)

    graph = ox.graph_from_bbox(
        config.bbox,
        network_type="walk",
        retain_all=True,
        truncate_by_edge=True,
    )

    logger.info(
        "Downloaded: %d nodes, %d edges",
        graph.number_of_nodes(),
        graph.number_of_edges(),
    )
    return graph


def download_building_footprints(
    config: CampusConfig = BOGAZICI,
) -> Any:
    """Download building footprints as a GeoDataFrame.

    Args:
        config: Campus geographic configuration.

    Returns:
        GeoDataFrame with building geometries and attributes.
    """
    configure_osmnx()
    logger.info("Downloading buildings for %s...", config.name)

    tags = {"building": True}
    buildings = ox.features_from_bbox(config.bbox, tags=tags)

    logger.info("Downloaded %d buildings", len(buildings))
    return buildings


# ---------------------------------------------------------------------------
# Elevation enrichment
# ---------------------------------------------------------------------------

WALK_SPEED_FLAT_MS = 1.25  # 4.5 km/h baseline
GRADE_PENALTY_FACTOR = 3.0


def add_elevation_from_raster(
    graph: nx.MultiDiGraph,
    dem_path: str | Path = "data/elevation/N41E029.tif",
) -> nx.MultiDiGraph:
    """Add elevation data to graph nodes from a local DEM raster.

    Args:
        graph: NetworkX graph with node coordinates.
        dem_path: Path to GeoTIFF DEM file (e.g., SRTM 30m).

    Returns:
        Graph with 'elevation' on nodes and 'grade'/'grade_abs' on edges.
    """
    dem_path = Path(dem_path)
    if not dem_path.exists():
        msg = f"DEM file not found: {dem_path}. Download SRTM N41E029 first."
        raise FileNotFoundError(msg)

    logger.info("Adding elevation from %s...", dem_path)
    graph = ox.elevation.add_node_elevations_raster(graph, filepath=str(dem_path))
    graph = ox.elevation.add_edge_grades(graph, add_absolute=True)

    # Log elevation range
    elevations = [d.get("elevation", 0) for _, d in graph.nodes(data=True)]
    if elevations:
        logger.info(
            "Elevation range: %.0f–%.0f m",
            min(elevations),
            max(elevations),
        )

    return graph


def add_grade_impedance(graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """Add grade-based walking time impedance to all edges.

    Uses Tobler's hiking function approximation:
    walk_time = length / speed, where speed is reduced by grade.
    Quadratic penalty: impedance = length * (1 + factor * grade²)
    """
    for _u, _v, _k, data in graph.edges(keys=True, data=True):
        grade = data.get("grade", 0.0)
        if grade is None:
            grade = 0.0
        grade_abs = abs(grade)
        length = data.get("length", 0.0)

        # Tobler-inspired: quadratic grade penalty
        impedance_factor = 1.0 + GRADE_PENALTY_FACTOR * (grade_abs**2)
        walk_time_s = (length / WALK_SPEED_FLAT_MS) * impedance_factor

        data["walk_time_s"] = round(walk_time_s, 1)
        data["impedance_factor"] = round(impedance_factor, 3)

    return graph


# ---------------------------------------------------------------------------
# Re-exports from edge_annotations for backward compatibility
# ---------------------------------------------------------------------------

from src.core.edge_annotations import (  # noqa: E402, F401
    annotate_crowding_level,
    annotate_safety_lighting,
    annotate_surface_types,
    annotate_weather_exposure,
    compute_scenic_scores,
)

# ---------------------------------------------------------------------------
# Graph loading
# ---------------------------------------------------------------------------

# Attributes that should be float when loading from GraphML
_FLOAT_EDGE_ATTRS = {
    "length",
    "walk_time_s",
    "impedance_factor",
    "grade",
    "grade_abs",
    "scenic_score",
    "crowding_level",
    "weather_exposure",
    "safety_lighting",
    "maxspeed",
    "width",
}

_FLOAT_NODE_ATTRS = {"x", "y", "elevation"}

_BOOL_EDGE_ATTRS = {"is_steps", "oneway", "reversed"}


def load_campus_graph(
    path: str | Path = "data/campus/campus_graph.graphml",
) -> nx.MultiDiGraph:
    """Load campus graph from GraphML with proper type casting.

    GraphML serializes all attributes as strings. This function restores
    numeric and boolean types so the routing code works correctly.

    Args:
        path: Path to the GraphML file.

    Returns:
        NetworkX MultiDiGraph with properly typed attributes.
    """
    graph = nx.read_graphml(Path(path))

    # Cast node attributes
    for _, data in graph.nodes(data=True):
        for attr in _FLOAT_NODE_ATTRS:
            if attr in data:
                with contextlib.suppress(ValueError, TypeError):
                    data[attr] = float(data[attr])

    # Cast edge attributes
    for _, _, data in graph.edges(data=True):
        for attr in _FLOAT_EDGE_ATTRS:
            if attr in data:
                with contextlib.suppress(ValueError, TypeError):
                    data[attr] = float(data[attr])
        for attr in _BOOL_EDGE_ATTRS:
            if attr in data:
                val = data[attr]
                if isinstance(val, str):
                    data[attr] = val.lower() in ("true", "1", "yes")

    logger.info(
        "Loaded graph: %d nodes, %d edges from %s",
        graph.number_of_nodes(),
        graph.number_of_edges(),
        path,
    )
    return graph


# ---------------------------------------------------------------------------
# Graph export
# ---------------------------------------------------------------------------


def graph_summary(graph: nx.MultiDiGraph) -> dict[str, Any]:
    """Return a summary of graph statistics."""
    elevations = [d.get("elevation", 0) for _, d in graph.nodes(data=True)]
    edge_lengths = [d.get("length", 0) for _, _, d in graph.edges(data=True)]

    highway_types: dict[str, int] = {}
    steps_count = 0
    for _, _, data in graph.edges(data=True):
        hw = data.get("highway", "unknown")
        if isinstance(hw, list):
            hw = hw[0]
        highway_types[hw] = highway_types.get(hw, 0) + 1
        if data.get("is_steps"):
            steps_count += 1

    return {
        "name": "Bogazici University",
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "elevation_min": round(min(elevations), 1) if elevations else None,
        "elevation_max": round(max(elevations), 1) if elevations else None,
        "total_length_km": round(sum(edge_lengths) / 1000, 2),
        "steps_edges": steps_count,
        "highway_types": dict(sorted(highway_types.items(), key=lambda x: -x[1])),
    }


def save_graph(
    graph: nx.MultiDiGraph,
    output_dir: str | Path = "data/campus",
) -> tuple[Path, Path]:
    """Save graph to GraphML and a JSON summary.

    Args:
        graph: Enriched campus graph.
        output_dir: Directory for output files.

    Returns:
        Tuple of (graphml_path, json_summary_path).
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    graphml_path = output_dir / "campus_graph.graphml"
    json_path = output_dir / "campus_graph_summary.json"

    # Save GraphML
    ox.save_graphml(graph, filepath=str(graphml_path))
    logger.info("Saved GraphML to %s", graphml_path)

    # Save JSON summary
    summary = graph_summary(graph)
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    logger.info("Saved summary to %s", json_path)

    return graphml_path, json_path
