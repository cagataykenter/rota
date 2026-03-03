"""Tests for HMM map-matching module."""

from __future__ import annotations

import math

import networkx as nx
import pytest

from src.core.gps_processing import GPSPoint, GPSTrace
from src.core.map_matching import (
    DEFAULT_SIGMA_M,
    LOG_ZERO,
    CandidateEdge,
    HMMDeviationResult,
    MatchedTrace,
    build_candidate_edges,
    compute_deviation_score_hmm,
    emission_log_probability,
    emission_probability,
    match_trace_to_graph,
    transition_log_probability,
    transition_probability,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def simple_graph() -> nx.MultiDiGraph:
    """Build a simple 4-node graph for testing.

    Layout (roughly):
        0 ---100m--- 1
        |            |
      100m         100m
        |            |
        3 ---100m--- 2

    Node positions:
        0: (41.085, 29.045)
        1: (41.085, 29.046)   ~100m east
        2: (41.084, 29.046)   ~100m south
        3: (41.084, 29.045)   ~100m west
    """
    g = nx.MultiDiGraph()
    nodes = {
        0: {"y": 41.085, "x": 29.045},
        1: {"y": 41.085, "x": 29.046},
        2: {"y": 41.084, "x": 29.046},
        3: {"y": 41.084, "x": 29.045},
    }
    for n, attrs in nodes.items():
        g.add_node(n, **attrs)

    edges = [
        (0, 1, {"length": 80.0}),
        (1, 2, {"length": 110.0}),
        (2, 3, {"length": 80.0}),
        (3, 0, {"length": 110.0}),
        (0, 2, {"length": 140.0}),  # diagonal
    ]
    for u, v, data in edges:
        g.add_edge(u, v, **data)

    return g


@pytest.fixture()
def trace_along_top_edge() -> GPSTrace:
    """GPS trace roughly following edge 0->1 (top edge)."""
    return GPSTrace(
        participant_id="test_001",
        points=[
            GPSPoint(lat=41.085, lon=29.0450, timestamp=0.0, accuracy_m=10.0),
            GPSPoint(lat=41.085, lon=29.0453, timestamp=5.0, accuracy_m=10.0),
            GPSPoint(lat=41.085, lon=29.0456, timestamp=10.0, accuracy_m=10.0),
            GPSPoint(lat=41.085, lon=29.0460, timestamp=15.0, accuracy_m=10.0),
        ],
        route_id="route_top",
    )


@pytest.fixture()
def trace_along_right_edge() -> GPSTrace:
    """GPS trace roughly following edge 1->2 (right edge)."""
    return GPSTrace(
        participant_id="test_002",
        points=[
            GPSPoint(lat=41.085, lon=29.046, timestamp=0.0, accuracy_m=10.0),
            GPSPoint(lat=41.0847, lon=29.046, timestamp=5.0, accuracy_m=10.0),
            GPSPoint(lat=41.084, lon=29.046, timestamp=10.0, accuracy_m=10.0),
        ],
        route_id="route_right",
    )


# ---------------------------------------------------------------------------
# Emission probability
# ---------------------------------------------------------------------------

class TestEmissionProbability:
    def test_zero_distance_gives_one(self) -> None:
        assert emission_probability(0.0) == pytest.approx(1.0)

    def test_at_sigma_distance(self) -> None:
        expected = math.exp(-0.5)
        assert emission_probability(DEFAULT_SIGMA_M) == pytest.approx(expected)

    def test_large_distance_near_zero(self) -> None:
        p = emission_probability(500.0, sigma_m=50.0)
        assert p < 0.001

    def test_larger_sigma_wider_acceptance(self) -> None:
        p_tight = emission_probability(40.0, sigma_m=20.0)
        p_wide = emission_probability(40.0, sigma_m=100.0)
        assert p_wide > p_tight

    def test_log_consistency(self) -> None:
        dist = 75.0
        p = emission_probability(dist)
        lp = emission_log_probability(dist)
        assert lp == pytest.approx(math.log(p), abs=1e-10)


# ---------------------------------------------------------------------------
# Transition probability
# ---------------------------------------------------------------------------

class TestTransitionProbability:
    def test_consecutive_edges_high_probability(
        self, simple_graph: nx.MultiDiGraph,
    ) -> None:
        """Consecutive edges sharing a node -> route dist ~0 -> high prob."""
        edge_a = CandidateEdge(u=0, v=1, key=0, distance_m=5.0,
                               proj_lat=41.085, proj_lon=29.0455)
        edge_b = CandidateEdge(u=1, v=2, key=0, distance_m=5.0,
                               proj_lat=41.0845, proj_lon=29.046)
        # edge_a.v == edge_b.u == 1, so route_dist=0.
        # gc_distance near 0 (consecutive obs near same spot) -> diff ~0
        p = transition_probability(
            simple_graph, edge_a, edge_b, gc_distance_m=5.0,
        )
        assert p > 0.5

    def test_adjacent_edges(self, simple_graph: nx.MultiDiGraph) -> None:
        """Connected edges should have non-zero transition probability."""
        edge_a = CandidateEdge(u=0, v=1, key=0, distance_m=5.0,
                               proj_lat=41.085, proj_lon=29.0455)
        edge_b = CandidateEdge(u=1, v=2, key=0, distance_m=5.0,
                               proj_lat=41.0845, proj_lon=29.046)
        gc = 80.0  # approximate great-circle distance
        p = transition_probability(simple_graph, edge_a, edge_b, gc)
        assert p > 0.0

    def test_disconnected_gives_zero(self) -> None:
        """No path between edges -> probability = 0."""
        g = nx.MultiDiGraph()
        g.add_node(0, y=41.085, x=29.045)
        g.add_node(1, y=41.085, x=29.046)
        g.add_node(2, y=41.084, x=29.047)
        g.add_node(3, y=41.084, x=29.048)
        g.add_edge(0, 1, length=80.0)
        g.add_edge(2, 3, length=80.0)

        edge_a = CandidateEdge(u=0, v=1, key=0, distance_m=5.0,
                               proj_lat=0, proj_lon=0)
        edge_b = CandidateEdge(u=2, v=3, key=0, distance_m=5.0,
                               proj_lat=0, proj_lon=0)
        p = transition_probability(g, edge_a, edge_b, gc_distance_m=100.0)
        assert p == 0.0

    def test_log_disconnected_gives_log_zero(self) -> None:
        g = nx.MultiDiGraph()
        g.add_node(0, y=0, x=0)
        g.add_node(1, y=0, x=1)
        g.add_node(2, y=1, x=0)
        g.add_node(3, y=1, x=1)
        g.add_edge(0, 1, length=100.0)
        g.add_edge(2, 3, length=100.0)

        edge_a = CandidateEdge(u=0, v=1, key=0, distance_m=5.0,
                               proj_lat=0, proj_lon=0)
        edge_b = CandidateEdge(u=2, v=3, key=0, distance_m=5.0,
                               proj_lat=0, proj_lon=0)
        lp = transition_log_probability(g, edge_a, edge_b, gc_distance_m=100.0)
        assert lp == LOG_ZERO


# ---------------------------------------------------------------------------
# Candidate edge search
# ---------------------------------------------------------------------------

class TestBuildCandidateEdges:
    def test_finds_nearby_edge(self, simple_graph: nx.MultiDiGraph) -> None:
        """Point near node 0 should find edges touching node 0."""
        point = GPSPoint(lat=41.085, lon=29.045, timestamp=0.0, accuracy_m=10.0)
        cands = build_candidate_edges(simple_graph, point, radius_m=200.0)
        assert len(cands) > 0
        # Should find edge 0->1 or 3->0 or 0->2
        edge_keys = {(c.u, c.v) for c in cands}
        assert (0, 1) in edge_keys or (3, 0) in edge_keys

    def test_no_candidates_far_away(
        self, simple_graph: nx.MultiDiGraph,
    ) -> None:
        """Point far from graph should find no candidates."""
        point = GPSPoint(lat=42.0, lon=30.0, timestamp=0.0, accuracy_m=10.0)
        cands = build_candidate_edges(simple_graph, point, radius_m=200.0)
        assert len(cands) == 0

    def test_candidate_distance_within_radius(
        self, simple_graph: nx.MultiDiGraph,
    ) -> None:
        """All returned candidates must be within the search radius."""
        point = GPSPoint(lat=41.085, lon=29.0455, timestamp=0.0, accuracy_m=10.0)
        radius = 150.0
        cands = build_candidate_edges(simple_graph, point, radius_m=radius)
        for c in cands:
            assert c.distance_m <= radius


# ---------------------------------------------------------------------------
# Viterbi matching
# ---------------------------------------------------------------------------

class TestMatchTraceToGraph:
    def test_empty_trace(self, simple_graph: nx.MultiDiGraph) -> None:
        trace = GPSTrace(participant_id="empty", points=[], route_id=None)
        result = match_trace_to_graph(simple_graph, trace)
        assert isinstance(result, MatchedTrace)
        assert len(result.matched_points) == 0
        assert result.total_log_probability == LOG_ZERO

    def test_single_point_trace(self, simple_graph: nx.MultiDiGraph) -> None:
        trace = GPSTrace(
            participant_id="single",
            points=[GPSPoint(lat=41.085, lon=29.045, timestamp=0, accuracy_m=10)],
            route_id=None,
        )
        result = match_trace_to_graph(simple_graph, trace)
        assert len(result.matched_points) == 1

    def test_matches_top_edge(
        self,
        simple_graph: nx.MultiDiGraph,
        trace_along_top_edge: GPSTrace,
    ) -> None:
        """Trace along 0->1 should match to edge (0, 1)."""
        result = match_trace_to_graph(simple_graph, trace_along_top_edge)
        assert len(result.matched_points) == 4
        assert len(result.matched_edges) >= 1
        # At least some points should match to edge (0, 1)
        edges_matched = {mp.edge[:2] for mp in result.matched_points}
        assert (0, 1) in edges_matched

    def test_matches_right_edge(
        self,
        simple_graph: nx.MultiDiGraph,
        trace_along_right_edge: GPSTrace,
    ) -> None:
        """Trace along 1->2 should match to edge (1, 2)."""
        result = match_trace_to_graph(simple_graph, trace_along_right_edge)
        assert len(result.matched_points) == 3
        edges_matched = {mp.edge[:2] for mp in result.matched_points}
        assert (1, 2) in edges_matched

    def test_result_has_valid_probabilities(
        self,
        simple_graph: nx.MultiDiGraph,
        trace_along_top_edge: GPSTrace,
    ) -> None:
        result = match_trace_to_graph(simple_graph, trace_along_top_edge)
        for mp in result.matched_points:
            assert 0.0 <= mp.probability <= 1.0
            assert mp.distance_m >= 0.0

    def test_no_candidates_produces_empty_match(self) -> None:
        """Graph with no edges near trace should produce empty match."""
        g = nx.MultiDiGraph()
        g.add_node(0, y=42.0, x=30.0)
        g.add_node(1, y=42.0, x=30.001)
        g.add_edge(0, 1, length=80.0)

        trace = GPSTrace(
            participant_id="far",
            points=[GPSPoint(lat=41.0, lon=29.0, timestamp=0, accuracy_m=10)],
            route_id=None,
        )
        result = match_trace_to_graph(g, trace)
        assert len(result.matched_points) == 0


# ---------------------------------------------------------------------------
# Edge-level deviation scoring
# ---------------------------------------------------------------------------

class TestHMMDeviationScore:
    def test_perfect_match(self) -> None:
        """All route edges matched -> deviation = 0.0."""
        route = [(0, 1, 0), (1, 2, 0)]
        matched = MatchedTrace(
            participant_id="test",
            route_id="r1",
            matched_points=[],
            matched_edges=[(0, 1, 0), (1, 2, 0)],
            total_log_probability=-1.0,
        )
        result = compute_deviation_score_hmm(matched, route)
        assert result.deviation_score == pytest.approx(0.0)
        assert result.overlap_edge_count == 2

    def test_no_overlap(self) -> None:
        """No route edges matched -> deviation = 1.0."""
        route = [(0, 1, 0), (1, 2, 0)]
        matched = MatchedTrace(
            participant_id="test",
            route_id="r1",
            matched_points=[],
            matched_edges=[(2, 3, 0), (3, 0, 0)],
            total_log_probability=-1.0,
        )
        result = compute_deviation_score_hmm(matched, route)
        assert result.deviation_score == pytest.approx(1.0)
        assert result.overlap_edge_count == 0

    def test_partial_overlap(self) -> None:
        """Half route edges matched -> deviation = 0.5."""
        route = [(0, 1, 0), (1, 2, 0)]
        matched = MatchedTrace(
            participant_id="test",
            route_id="r1",
            matched_points=[],
            matched_edges=[(0, 1, 0), (3, 0, 0)],
            total_log_probability=-1.0,
        )
        result = compute_deviation_score_hmm(matched, route)
        assert result.deviation_score == pytest.approx(0.5)

    def test_empty_route(self) -> None:
        """Empty route -> deviation = 1.0."""
        matched = MatchedTrace(
            participant_id="test",
            route_id="r1",
            matched_points=[],
            matched_edges=[(0, 1, 0)],
            total_log_probability=-1.0,
        )
        result = compute_deviation_score_hmm(matched, [])
        assert result.deviation_score == pytest.approx(1.0)

    def test_extra_matched_edges_dont_hurt(self) -> None:
        """Extra edges in match beyond route don't increase deviation."""
        route = [(0, 1, 0)]
        matched = MatchedTrace(
            participant_id="test",
            route_id="r1",
            matched_points=[],
            matched_edges=[(0, 1, 0), (1, 2, 0), (2, 3, 0)],
            total_log_probability=-1.0,
        )
        result = compute_deviation_score_hmm(matched, route)
        assert result.deviation_score == pytest.approx(0.0)
        assert result.matched_edge_count == 3
        assert result.route_edge_count == 1

    def test_result_type(self) -> None:
        route = [(0, 1, 0)]
        matched = MatchedTrace(
            participant_id="test", route_id="r1",
            matched_points=[], matched_edges=[(0, 1, 0)],
            total_log_probability=-1.0,
        )
        result = compute_deviation_score_hmm(matched, route)
        assert isinstance(result, HMMDeviationResult)
        assert result.method == "hmm"
