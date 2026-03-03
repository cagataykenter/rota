"""Edge annotation functions for campus graph enrichment.

Annotates graph edges with surface types, scenic scores, crowding levels,
weather exposure, and safety lighting from OSM tags and highway types.
"""

from __future__ import annotations

import networkx as nx


# ---------------------------------------------------------------------------
# Surface and scenic (extracted from graph.py)
# ---------------------------------------------------------------------------

def annotate_surface_types(graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """Set default surface types for edges missing surface tags."""
    for _, _, _, data in graph.edges(keys=True, data=True):
        highway = data.get("highway", "")
        if isinstance(highway, list):
            highway = highway[0]

        if "surface" not in data or data["surface"] is None:
            if highway == "steps":
                data["surface"] = "paved"
                data["is_steps"] = True
            elif highway in ("footway", "pedestrian"):
                data["surface"] = "asphalt"
                data["is_steps"] = False
            elif highway == "path":
                data["surface"] = "unpaved"
                data["is_steps"] = False
            else:
                data["surface"] = "asphalt"
                data["is_steps"] = False
        else:
            data["is_steps"] = highway == "steps"

    return graph


_SCENIC_BASE: dict[str, float] = {
    "footway": 0.6,
    "path": 0.7,
    "pedestrian": 0.7,
    "steps": 0.5,
    "living_street": 0.5,
    "residential": 0.4,
    "service": 0.3,
    "tertiary": 0.2,
    "secondary": 0.1,
    "primary": 0.1,
}


def compute_scenic_scores(graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """Compute baseline scenic scores for edges.

    Based on highway type with bonuses for covered and lit paths.
    Manual annotation will override for key edges.
    """
    for _, _, _, data in graph.edges(keys=True, data=True):
        highway = data.get("highway", "")
        if isinstance(highway, list):
            highway = highway[0]

        score = _SCENIC_BASE.get(highway, 0.3)

        if data.get("covered") == "yes":
            score = min(1.0, score + 0.1)
        if data.get("lit") == "yes":
            score = min(1.0, score + 0.05)

        data["scenic_score"] = round(score, 2)

    return graph


# ---------------------------------------------------------------------------
# New MNL attributes: crowding, weather exposure, safety lighting
# ---------------------------------------------------------------------------

_CROWDING_BY_TYPE: dict[str, float] = {
    "primary": 0.9,
    "primary_link": 0.85,
    "secondary": 0.8,
    "secondary_link": 0.75,
    "tertiary": 0.7,
    "service": 0.6,
    "residential": 0.5,
    "living_street": 0.4,
    "pedestrian": 0.3,
    "footway": 0.2,
    "path": 0.15,
    "steps": 0.1,
}


def annotate_crowding_level(graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """Estimate crowding level for edges based on highway type.

    Higher-traffic road types get higher crowding scores [0, 1].
    """
    for _, _, _, data in graph.edges(keys=True, data=True):
        highway = data.get("highway", "")
        if isinstance(highway, list):
            highway = highway[0]
        data["crowding_level"] = _CROWDING_BY_TYPE.get(highway, 0.4)

    return graph


def annotate_weather_exposure(graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """Annotate weather exposure from OSM 'covered' tag.

    Covered paths have low exposure (0.1), all others are fully exposed (0.9).
    """
    for _, _, _, data in graph.edges(keys=True, data=True):
        covered = data.get("covered", "")
        if covered == "yes":
            data["weather_exposure"] = 0.1
        else:
            data["weather_exposure"] = 0.9

    return graph


def annotate_safety_lighting(graph: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """Annotate safety lighting quality from OSM 'lit' tag.

    Well-lit paths score 0.9, unlit 0.1, unknown 0.5.
    """
    for _, _, _, data in graph.edges(keys=True, data=True):
        lit = data.get("lit", "")
        if lit == "yes":
            data["safety_lighting"] = 0.9
        elif lit == "no":
            data["safety_lighting"] = 0.1
        else:
            data["safety_lighting"] = 0.5

    return graph
