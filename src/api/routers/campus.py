"""Campus data endpoints (graph stats, buildings)."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException

from src.api.schemas.survey import BuildingInfo, GraphStats
from src.agents.demand import CAMPUS_ZONES

router = APIRouter(prefix="/api/v1/campus", tags=["campus"])


@router.get("/graph", response_model=GraphStats)
def get_graph_stats() -> GraphStats:
    """Return campus graph statistics."""
    from src.core.graph import load_campus_graph

    graph_path = Path("data/campus/bogazici_campus.graphml")
    if not graph_path.exists():
        raise HTTPException(status_code=503, detail="Campus graph not available.")

    graph = load_campus_graph(graph_path)

    stairway_count = sum(
        1 for _, _, d in graph.edges(data=True) if d.get("is_steps")
    )
    total_length = sum(
        d.get("length", 0.0) for _, _, d in graph.edges(data=True)
    )

    return GraphStats(
        node_count=graph.number_of_nodes(),
        edge_count=graph.number_of_edges(),
        total_length_km=round(total_length / 1000, 2),
        stairway_count=stairway_count,
    )


@router.get("/buildings", response_model=list[BuildingInfo])
def list_buildings() -> list[BuildingInfo]:
    """Return campus building/zone list."""
    return [
        BuildingInfo(
            node_id=0,  # placeholder — snapped at runtime
            name=zone.name,
            lat=zone.lat,
            lon=zone.lon,
            zone_type=zone.zone_type,
        )
        for zone in CAMPUS_ZONES
    ]
