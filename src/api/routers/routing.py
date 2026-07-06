"""Route suggestion endpoint."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException

from src.api.schemas.survey import RouteRequest, RouteResponse, RouteSuggestion
from src.core.classifier import PersonaClassifier
from src.core.persona import PersonaProfile
from src.routing.pathfinding import compute_graph_stats, find_top_k_paths

router = APIRouter(prefix="/api/v1", tags=["routing"])

_classifier = PersonaClassifier.default()

# Lazy-loaded campus graph
_graph = None
_graph_stats = None


def _get_graph():
    """Lazy-load the campus graph."""
    global _graph, _graph_stats
    if _graph is None:
        from src.core.graph import load_campus_graph

        graph_path = Path("data/campus/campus_graph.graphml")
        if not graph_path.exists():
            raise HTTPException(
                status_code=503,
                detail="Campus graph not available. Run download_campus_graph.py first.",
            )
        _graph = load_campus_graph(graph_path)
        _graph_stats = compute_graph_stats(_graph)
    return _graph, _graph_stats


@router.post("/route/suggest", response_model=RouteResponse)
def suggest_routes(req: RouteRequest) -> RouteResponse:
    """Suggest top-K persona-weighted routes."""
    graph, graph_stats = _get_graph()

    persona = PersonaProfile(
        openness=req.openness,
        conscientiousness=req.conscientiousness,
        extraversion=req.extraversion,
        agreeableness=req.agreeableness,
        neuroticism=req.neuroticism,
        sensation_seeking=req.sensation_seeking,
    )

    results = find_top_k_paths(
        graph,
        req.origin_node,
        req.destination_node,
        persona,
        k=req.k,
        graph_stats=graph_stats,
    )

    if not results:
        raise HTTPException(
            status_code=404,
            detail="No path found between origin and destination.",
        )

    classification = _classifier.classify(persona)

    suggestions = [
        RouteSuggestion(
            rank=i,
            path=r.path,
            total_length_m=r.total_length_m,
            total_walk_time_s=r.total_walk_time_s,
            total_elevation_gain_m=r.total_elevation_gain_m,
            scenic_score=r.avg_scenic_score,
            steps_count=r.steps_count,
            persona_cost=r.persona_cost,
        )
        for i, r in enumerate(results)
    ]

    return RouteResponse(
        routes=suggestions,
        persona_type=classification.archetype.name,
    )
