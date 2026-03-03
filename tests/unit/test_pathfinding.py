"""Unit tests for persona-weighted pathfinding."""

from __future__ import annotations

import networkx as nx
import pytest

from src.core.persona import PersonaProfile
from src.routing.pathfinding import (
    GraphStats,
    RouteResult,
    compute_graph_stats,
    find_shortest_path,
    find_top_k_paths,
)


# --- Canonical test personas ---

ANXIOUS = PersonaProfile(
    openness=0.2, conscientiousness=0.8, extraversion=0.3,
    agreeableness=0.5, neuroticism=0.9, sensation_seeking=0.2,
)
ADVENTUROUS = PersonaProfile(
    openness=0.9, conscientiousness=0.3, extraversion=0.8,
    agreeableness=0.6, neuroticism=0.1, sensation_seeking=0.8,
)
BALANCED = PersonaProfile(
    openness=0.5, conscientiousness=0.5, extraversion=0.5,
    agreeableness=0.5, neuroticism=0.5, sensation_seeking=0.5,
)


# --- Test graph ---

def _make_campus_graph() -> nx.MultiDiGraph:
    """Create a graph with multiple paths between nodes to test persona routing.

    Layout:
        1 --- 2 --- 4
        |     |     |
        1 --- 3 --- 4

    Path 1→2→4: fast (flat road, not scenic, crowded, unlit)
    Path 1→3→4: scenic (footway with stairs, slow, uncrowded, well-lit)
    """
    G = nx.MultiDiGraph()

    # Nodes
    G.add_node(1, x=29.050, y=41.080, elevation=10.0)
    G.add_node(2, x=29.052, y=41.080, elevation=12.0)
    G.add_node(3, x=29.051, y=41.079, elevation=50.0)
    G.add_node(4, x=29.053, y=41.080, elevation=15.0)

    # Fast route: 1→2→4 (flat residential road, crowded, no lighting info)
    G.add_edge(1, 2, key=0, length=100.0, walk_time_s=80.0, grade=0.02,
               highway="residential", scenic_score=0.2, is_steps=False,
               crowding_level=0.5, weather_exposure=0.9, safety_lighting=0.5)
    G.add_edge(2, 4, key=0, length=100.0, walk_time_s=80.0, grade=0.03,
               highway="residential", scenic_score=0.2, is_steps=False,
               crowding_level=0.5, weather_exposure=0.9, safety_lighting=0.5)

    # Scenic route: 1→3→4 (steep footway with stairs, scenic, quiet, well-lit)
    G.add_edge(1, 3, key=0, length=150.0, walk_time_s=200.0, grade=0.27,
               highway="steps", scenic_score=0.9, is_steps=True,
               crowding_level=0.1, weather_exposure=0.9, safety_lighting=0.9)
    G.add_edge(3, 4, key=0, length=180.0, walk_time_s=250.0, grade=-0.19,
               highway="footway", scenic_score=0.8, is_steps=False,
               crowding_level=0.2, weather_exposure=0.9, safety_lighting=0.9)

    # Reverse edges
    G.add_edge(2, 1, key=0, length=100.0, walk_time_s=80.0, grade=-0.02,
               highway="residential", scenic_score=0.2, is_steps=False,
               crowding_level=0.5, weather_exposure=0.9, safety_lighting=0.5)
    G.add_edge(4, 2, key=0, length=100.0, walk_time_s=80.0, grade=-0.03,
               highway="residential", scenic_score=0.2, is_steps=False,
               crowding_level=0.5, weather_exposure=0.9, safety_lighting=0.5)
    G.add_edge(3, 1, key=0, length=150.0, walk_time_s=120.0, grade=-0.27,
               highway="steps", scenic_score=0.9, is_steps=True,
               crowding_level=0.1, weather_exposure=0.9, safety_lighting=0.9)
    G.add_edge(4, 3, key=0, length=180.0, walk_time_s=300.0, grade=0.19,
               highway="footway", scenic_score=0.8, is_steps=False,
               crowding_level=0.2, weather_exposure=0.9, safety_lighting=0.9)

    G.graph["crs"] = "EPSG:4326"
    return G


# --- GraphStats tests ---

class TestGraphStats:
    def test_compute_from_graph(self) -> None:
        G = _make_campus_graph()
        stats = compute_graph_stats(G)
        assert stats.max_length > 0
        assert stats.max_walk_time > 0

    def test_max_length_is_correct(self) -> None:
        G = _make_campus_graph()
        stats = compute_graph_stats(G)
        assert stats.max_length == 180.0  # longest edge

    def test_max_walk_time_is_correct(self) -> None:
        G = _make_campus_graph()
        stats = compute_graph_stats(G)
        assert stats.max_walk_time == 300.0  # slowest edge


# --- Shortest path tests ---

class TestFindShortestPath:
    def test_finds_path(self) -> None:
        G = _make_campus_graph()
        result = find_shortest_path(G, 1, 4, BALANCED)
        assert result is not None
        assert result.path[0] == 1
        assert result.path[-1] == 4

    def test_returns_none_for_no_path(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        result = find_shortest_path(G, 1, 2, BALANCED)
        assert result is None

    def test_returns_none_for_missing_node(self) -> None:
        G = _make_campus_graph()
        result = find_shortest_path(G, 1, 999, BALANCED)
        assert result is None

    def test_route_has_positive_length(self) -> None:
        G = _make_campus_graph()
        result = find_shortest_path(G, 1, 4, BALANCED)
        assert result is not None
        assert result.total_length_m > 0

    def test_route_has_positive_walk_time(self) -> None:
        G = _make_campus_graph()
        result = find_shortest_path(G, 1, 4, BALANCED)
        assert result is not None
        assert result.total_walk_time_s > 0

    def test_persona_cost_non_negative(self) -> None:
        G = _make_campus_graph()
        result = find_shortest_path(G, 1, 4, BALANCED)
        assert result is not None
        assert result.persona_cost >= 0

    def test_attributes_in_valid_range(self) -> None:
        G = _make_campus_graph()
        result = find_shortest_path(G, 1, 4, BALANCED)
        assert result is not None
        attrs = result.attributes
        assert 0.0 <= attrs.travel_time <= 1.0
        assert 0.0 <= attrs.scenic_score <= 1.0
        assert 0.0 <= attrs.elevation_gain <= 1.0
        assert 0.0 <= attrs.crowding_level <= 1.0
        assert 0.0 <= attrs.weather_exposure <= 1.0
        assert 0.0 <= attrs.safety_lighting <= 1.0

    def test_anxious_takes_faster_route(self) -> None:
        G = _make_campus_graph()
        anxious_result = find_shortest_path(G, 1, 4, ANXIOUS)
        adventurous_result = find_shortest_path(G, 1, 4, ADVENTUROUS)
        assert anxious_result is not None
        assert adventurous_result is not None
        # Anxious should take the faster (flat) route
        assert anxious_result.total_walk_time_s <= adventurous_result.total_walk_time_s


# --- Top-K paths tests ---

class TestFindTopKPaths:
    def test_finds_multiple_paths(self) -> None:
        G = _make_campus_graph()
        results = find_top_k_paths(G, 1, 4, BALANCED, k=3)
        assert len(results) >= 2  # at least fast and scenic routes

    def test_paths_sorted_by_cost(self) -> None:
        G = _make_campus_graph()
        results = find_top_k_paths(G, 1, 4, BALANCED, k=3)
        costs = [r.persona_cost for r in results]
        assert costs == sorted(costs)

    def test_returns_empty_for_no_path(self) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        results = find_top_k_paths(G, 1, 2, BALANCED, k=3)
        assert results == []

    def test_k_limits_results(self) -> None:
        G = _make_campus_graph()
        results = find_top_k_paths(G, 1, 4, BALANCED, k=1)
        assert len(results) == 1

    def test_different_personas_different_rankings(self) -> None:
        G = _make_campus_graph()
        anxious_results = find_top_k_paths(G, 1, 4, ANXIOUS, k=3)
        adventurous_results = find_top_k_paths(G, 1, 4, ADVENTUROUS, k=3)
        if len(anxious_results) >= 2 and len(adventurous_results) >= 2:
            assert anxious_results[0].persona_cost != pytest.approx(
                adventurous_results[0].persona_cost, abs=0.01
            )
