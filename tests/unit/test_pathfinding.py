"""Unit tests for persona-weighted pathfinding."""

from __future__ import annotations

import networkx as nx
import pytest

from src.routing.pathfinding import (
    compute_graph_stats,
    find_shortest_path,
    find_top_k_paths,
)

# --- GraphStats tests ---


class TestGraphStats:
    def test_compute_from_graph(self, campus_test_graph) -> None:
        stats = compute_graph_stats(campus_test_graph)
        assert stats.max_length > 0
        assert stats.max_walk_time > 0

    def test_max_length_is_correct(self, campus_test_graph) -> None:
        stats = compute_graph_stats(campus_test_graph)
        assert stats.max_length == 180.0  # longest edge

    def test_max_walk_time_is_correct(self, campus_test_graph) -> None:
        stats = compute_graph_stats(campus_test_graph)
        assert stats.max_walk_time == 300.0  # slowest edge


# --- Shortest path tests ---


class TestFindShortestPath:
    def test_finds_path(self, campus_test_graph, balanced_persona) -> None:
        result = find_shortest_path(campus_test_graph, 1, 4, balanced_persona)
        assert result is not None
        assert result.path[0] == 1
        assert result.path[-1] == 4

    def test_returns_none_for_no_path(self, balanced_persona) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        result = find_shortest_path(G, 1, 2, balanced_persona)
        assert result is None

    def test_returns_none_for_missing_node(self, campus_test_graph, balanced_persona) -> None:
        result = find_shortest_path(campus_test_graph, 1, 999, balanced_persona)
        assert result is None

    def test_route_has_positive_length(self, campus_test_graph, balanced_persona) -> None:
        result = find_shortest_path(campus_test_graph, 1, 4, balanced_persona)
        assert result is not None
        assert result.total_length_m > 0

    def test_route_has_positive_walk_time(self, campus_test_graph, balanced_persona) -> None:
        result = find_shortest_path(campus_test_graph, 1, 4, balanced_persona)
        assert result is not None
        assert result.total_walk_time_s > 0

    def test_persona_cost_non_negative(self, campus_test_graph, balanced_persona) -> None:
        result = find_shortest_path(campus_test_graph, 1, 4, balanced_persona)
        assert result is not None
        assert result.persona_cost >= 0

    def test_attributes_in_valid_range(self, campus_test_graph, balanced_persona) -> None:
        result = find_shortest_path(campus_test_graph, 1, 4, balanced_persona)
        assert result is not None
        attrs = result.attributes
        assert 0.0 <= attrs.travel_time <= 1.0
        assert 0.0 <= attrs.scenic_score <= 1.0
        assert 0.0 <= attrs.elevation_gain <= 1.0
        assert 0.0 <= attrs.crowding_level <= 1.0
        assert 0.0 <= attrs.weather_exposure <= 1.0
        assert 0.0 <= attrs.safety_lighting <= 1.0

    def test_anxious_takes_faster_route(
        self,
        campus_test_graph,
        anxious_persona,
        adventurous_persona,
    ) -> None:
        anxious_result = find_shortest_path(campus_test_graph, 1, 4, anxious_persona)
        adventurous_result = find_shortest_path(campus_test_graph, 1, 4, adventurous_persona)
        assert anxious_result is not None
        assert adventurous_result is not None
        # Anxious should take the faster (flat) route
        assert anxious_result.total_walk_time_s <= adventurous_result.total_walk_time_s


# --- Top-K paths tests ---


class TestFindTopKPaths:
    def test_finds_multiple_paths(self, campus_test_graph, balanced_persona) -> None:
        results = find_top_k_paths(campus_test_graph, 1, 4, balanced_persona, k=3)
        assert len(results) >= 2  # at least fast and scenic routes

    def test_paths_sorted_by_cost(self, campus_test_graph, balanced_persona) -> None:
        results = find_top_k_paths(campus_test_graph, 1, 4, balanced_persona, k=3)
        costs = [r.persona_cost for r in results]
        assert costs == sorted(costs)

    def test_returns_empty_for_no_path(self, balanced_persona) -> None:
        G = nx.MultiDiGraph()
        G.add_node(1)
        G.add_node(2)
        results = find_top_k_paths(G, 1, 2, balanced_persona, k=3)
        assert results == []

    def test_k_limits_results(self, campus_test_graph, balanced_persona) -> None:
        results = find_top_k_paths(campus_test_graph, 1, 4, balanced_persona, k=1)
        assert len(results) == 1

    def test_different_personas_different_rankings(
        self,
        campus_test_graph,
        anxious_persona,
        adventurous_persona,
    ) -> None:
        anxious_results = find_top_k_paths(campus_test_graph, 1, 4, anxious_persona, k=3)
        adventurous_results = find_top_k_paths(campus_test_graph, 1, 4, adventurous_persona, k=3)
        if len(anxious_results) >= 2 and len(adventurous_results) >= 2:
            assert anxious_results[0].persona_cost != pytest.approx(
                adventurous_results[0].persona_cost, abs=0.01
            )
