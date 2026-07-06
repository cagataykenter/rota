"""HMM-based map matching for KVKK-compliant GPS traces.

Uses a Hidden Markov Model with Viterbi decoding to match GPS observations
to graph edges, producing edge-level deviation scores instead of noisy
point-in-buffer metrics.

The emission sigma >= 50m naturally accounts for KVKK spatial cloaking noise,
so the algorithm operates on already-cloaked data without needing raw coords.

References:
    - Newson & Krumm (2009). Hidden Markov Map Matching Through Noise.
    - Bogazici campus graph: 740 nodes, 1892 edges, 4m-135m elevation.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import networkx as nx
import numpy as np

from src.core.gps_processing import GPSPoint, GPSTrace, haversine_distance

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_SIGMA_M = 50.0  # emission noise sigma (>= KVKK grid size)
DEFAULT_BETA_M = 50.0  # transition distance scaling
DEFAULT_CANDIDATE_RADIUS_M = 200.0  # search radius for candidate edges
MAX_ROUTE_DISTANCE_M = 2000.0  # max shortest-path distance for transitions
LOG_ZERO = -1e9  # log(0) substitute


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CandidateEdge:
    """A candidate graph edge for a GPS observation."""

    u: int | str
    v: int | str
    key: int
    distance_m: float  # perpendicular distance from GPS point to edge
    proj_lat: float  # projected point on edge
    proj_lon: float  # projected point on edge


@dataclass(frozen=True, slots=True)
class MatchedPoint:
    """A GPS point matched to a graph edge."""

    observation: GPSPoint
    edge: tuple[int | str, int | str, int]  # (u, v, key)
    distance_m: float  # distance from observation to matched edge
    probability: float  # emission probability


@dataclass(frozen=True, slots=True)
class MatchedTrace:
    """Complete map-matched trace result."""

    participant_id: str
    route_id: str | None
    matched_points: list[MatchedPoint]
    matched_edges: list[tuple[int | str, int | str, int]]  # unique edge seq
    total_log_probability: float


@dataclass(frozen=True, slots=True)
class HMMDeviationResult:
    """Edge-level deviation score from HMM map-matching."""

    deviation_score: float  # D_hmm = 1 - |matched ∩ route| / |route|
    matched_edge_count: int
    route_edge_count: int
    overlap_edge_count: int
    method: str = "hmm"


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------


def _edge_midpoint(
    graph: nx.MultiDiGraph,
    u: int | str,
    v: int | str,
) -> tuple[float, float]:
    """Return midpoint of edge (u, v) using node coordinates."""
    lat_u = float(graph.nodes[u].get("y", graph.nodes[u].get("lat", 0)))
    lon_u = float(graph.nodes[u].get("x", graph.nodes[u].get("lon", 0)))
    lat_v = float(graph.nodes[v].get("y", graph.nodes[v].get("lat", 0)))
    lon_v = float(graph.nodes[v].get("x", graph.nodes[v].get("lon", 0)))
    return ((lat_u + lat_v) / 2, (lon_u + lon_v) / 2)


def _node_coords(
    graph: nx.MultiDiGraph,
    node: int | str,
) -> tuple[float, float]:
    """Return (lat, lon) for a graph node."""
    data = graph.nodes[node]
    lat = float(data.get("y", data.get("lat", 0)))
    lon = float(data.get("x", data.get("lon", 0)))
    return (lat, lon)


def _edge_length_m(
    graph: nx.MultiDiGraph,
    u: int | str,
    v: int | str,
    key: int,
) -> float:
    """Return edge length in meters."""
    data = graph[u][v][key]
    if "length" in data:
        return float(data["length"])
    lat_u, lon_u = _node_coords(graph, u)
    lat_v, lon_v = _node_coords(graph, v)
    return haversine_distance(lat_u, lon_u, lat_v, lon_v)


# ---------------------------------------------------------------------------
# Candidate edge search
# ---------------------------------------------------------------------------


def _point_to_edge_distance(
    lat: float,
    lon: float,
    graph: nx.MultiDiGraph,
    u: int | str,
    v: int | str,
) -> float:
    """Distance from point to edge segment (u->v) in meters."""
    lat_u, lon_u = _node_coords(graph, u)
    lat_v, lon_v = _node_coords(graph, v)
    from src.core.gps_processing import point_to_segment_distance

    return point_to_segment_distance(
        (lat, lon),
        (lat_u, lon_u),
        (lat_v, lon_v),
    )


def build_candidate_edges(
    graph: nx.MultiDiGraph,
    point: GPSPoint,
    radius_m: float = DEFAULT_CANDIDATE_RADIUS_M,
) -> list[CandidateEdge]:
    """Find all graph edges within radius of a GPS observation."""
    candidates: list[CandidateEdge] = []

    for u, v, key in graph.edges(keys=True):
        mid_lat, mid_lon = _edge_midpoint(graph, u, v)
        # Quick filter: rough distance check using midpoint
        rough_dist = haversine_distance(point.lat, point.lon, mid_lat, mid_lon)
        if rough_dist > radius_m * 2:
            continue

        # Precise distance to edge segment
        dist = _point_to_edge_distance(point.lat, point.lon, graph, u, v)
        if dist <= radius_m:
            candidates.append(
                CandidateEdge(
                    u=u,
                    v=v,
                    key=key,
                    distance_m=dist,
                    proj_lat=mid_lat,
                    proj_lon=mid_lon,
                )
            )

    return candidates


# ---------------------------------------------------------------------------
# HMM probabilities
# ---------------------------------------------------------------------------


def emission_probability(
    distance_m: float,
    sigma_m: float = DEFAULT_SIGMA_M,
) -> float:
    """Gaussian emission probability P(observation | edge).

    sigma_m >= 50m ensures KVKK cloaking noise is modeled.
    """
    return math.exp(-0.5 * (distance_m / sigma_m) ** 2)


def emission_log_probability(
    distance_m: float,
    sigma_m: float = DEFAULT_SIGMA_M,
) -> float:
    """Log emission probability."""
    return -0.5 * (distance_m / sigma_m) ** 2


def transition_probability(
    graph: nx.MultiDiGraph,
    edge_a: CandidateEdge,
    edge_b: CandidateEdge,
    gc_distance_m: float,
    beta_m: float = DEFAULT_BETA_M,
) -> float:
    """Transition probability between consecutive candidate edges.

    Based on difference between route distance and great-circle distance.
    """
    try:
        route_dist = nx.shortest_path_length(
            graph,
            edge_a.v,
            edge_b.u,
            weight="length",
        )
    except nx.NetworkXNoPath:
        return 0.0

    if route_dist > MAX_ROUTE_DISTANCE_M:
        return 0.0

    diff = abs(route_dist - gc_distance_m)
    return math.exp(-diff / beta_m)


def transition_log_probability(
    graph: nx.MultiDiGraph,
    edge_a: CandidateEdge,
    edge_b: CandidateEdge,
    gc_distance_m: float,
    beta_m: float = DEFAULT_BETA_M,
) -> float:
    """Log transition probability."""
    try:
        route_dist = nx.shortest_path_length(
            graph,
            edge_a.v,
            edge_b.u,
            weight="length",
        )
    except nx.NetworkXNoPath:
        return LOG_ZERO

    if route_dist > MAX_ROUTE_DISTANCE_M:
        return LOG_ZERO

    diff = abs(route_dist - gc_distance_m)
    return -diff / beta_m


# ---------------------------------------------------------------------------
# Viterbi algorithm
# ---------------------------------------------------------------------------


def match_trace_to_graph(
    graph: nx.MultiDiGraph,
    trace: GPSTrace,
    *,
    sigma_m: float = DEFAULT_SIGMA_M,
    beta_m: float = DEFAULT_BETA_M,
    candidate_radius_m: float = DEFAULT_CANDIDATE_RADIUS_M,
) -> MatchedTrace:
    """Match a GPS trace to graph edges using Viterbi HMM decoding.

    Args:
        graph: Campus graph (MultiDiGraph with 'x','y' node attrs).
        trace: GPS trace to match.
        sigma_m: Emission noise (>= 50m for KVKK).
        beta_m: Transition distance scaling.
        candidate_radius_m: Search radius for candidate edges.

    Returns:
        MatchedTrace with edge sequence and probabilities.
    """
    if len(trace.points) == 0:
        return MatchedTrace(
            participant_id=trace.participant_id,
            route_id=trace.route_id,
            matched_points=[],
            matched_edges=[],
            total_log_probability=LOG_ZERO,
        )

    # Build candidates for each observation
    all_candidates: list[list[CandidateEdge]] = []
    for point in trace.points:
        cands = build_candidate_edges(graph, point, candidate_radius_m)
        all_candidates.append(cands)

    # Handle observations with no candidates
    if any(len(c) == 0 for c in all_candidates):
        # Filter to observations with candidates
        valid = [
            (i, trace.points[i], all_candidates[i])
            for i in range(len(trace.points))
            if all_candidates[i]
        ]
        if not valid:
            return MatchedTrace(
                participant_id=trace.participant_id,
                route_id=trace.route_id,
                matched_points=[],
                matched_edges=[],
                total_log_probability=LOG_ZERO,
            )
        points_filtered = [v[1] for v in valid]
        candidates_filtered = [v[2] for v in valid]
    else:
        points_filtered = list(trace.points)
        candidates_filtered = all_candidates

    n_obs = len(points_filtered)

    # Initialize Viterbi: log probabilities
    # V[t][j] = log prob of best path ending at candidate j at time t
    v_log: list[list[float]] = []
    backptr: list[list[int]] = []

    # t = 0: emission only
    first_probs = [emission_log_probability(c.distance_m, sigma_m) for c in candidates_filtered[0]]
    v_log.append(first_probs)
    backptr.append([-1] * len(candidates_filtered[0]))

    # t = 1..n_obs-1: emission + transition
    for t in range(1, n_obs):
        prev_cands = candidates_filtered[t - 1]
        curr_cands = candidates_filtered[t]
        gc_dist = haversine_distance(
            points_filtered[t - 1].lat,
            points_filtered[t - 1].lon,
            points_filtered[t].lat,
            points_filtered[t].lon,
        )

        curr_v: list[float] = []
        curr_bp: list[int] = []

        for _j, cand_j in enumerate(curr_cands):
            emit = emission_log_probability(cand_j.distance_m, sigma_m)
            best_val = LOG_ZERO
            best_prev = 0

            for i, cand_i in enumerate(prev_cands):
                trans = transition_log_probability(
                    graph,
                    cand_i,
                    cand_j,
                    gc_dist,
                    beta_m,
                )
                val = v_log[t - 1][i] + trans
                if val > best_val:
                    best_val = val
                    best_prev = i

            curr_v.append(best_val + emit)
            curr_bp.append(best_prev)

        v_log.append(curr_v)
        backptr.append(curr_bp)

    # Backtrack
    best_last = int(np.argmax(v_log[-1]))
    total_log_prob = v_log[-1][best_last]

    path_indices: list[int] = [best_last]
    for t in range(n_obs - 1, 0, -1):
        path_indices.append(backptr[t][path_indices[-1]])
    path_indices.reverse()

    # Build result
    matched_points: list[MatchedPoint] = []
    edge_sequence: list[tuple[int | str, int | str, int]] = []

    for t, idx in enumerate(path_indices):
        cand = candidates_filtered[t][idx]
        matched_points.append(
            MatchedPoint(
                observation=points_filtered[t],
                edge=(cand.u, cand.v, cand.key),
                distance_m=cand.distance_m,
                probability=emission_probability(cand.distance_m, sigma_m),
            )
        )
        edge_key = (cand.u, cand.v, cand.key)
        if not edge_sequence or edge_sequence[-1] != edge_key:
            edge_sequence.append(edge_key)

    return MatchedTrace(
        participant_id=trace.participant_id,
        route_id=trace.route_id,
        matched_points=matched_points,
        matched_edges=edge_sequence,
        total_log_probability=total_log_prob,
    )


# ---------------------------------------------------------------------------
# Edge-level deviation scoring
# ---------------------------------------------------------------------------


def compute_deviation_score_hmm(
    matched: MatchedTrace,
    route_edges: list[tuple[int | str, int | str, int]],
) -> HMMDeviationResult:
    """Compute edge-level deviation: D_hmm = 1 - |matched ∩ route| / |route|.

    Args:
        matched: HMM-matched trace result.
        route_edges: Expected route as edge list [(u, v, key), ...].

    Returns:
        HMMDeviationResult with edge-level deviation score.
    """
    if not route_edges:
        return HMMDeviationResult(
            deviation_score=1.0,
            matched_edge_count=len(matched.matched_edges),
            route_edge_count=0,
            overlap_edge_count=0,
        )

    matched_set = set(matched.matched_edges)
    route_set = set(route_edges)
    overlap = matched_set & route_set

    deviation = 1.0 - len(overlap) / len(route_set)

    return HMMDeviationResult(
        deviation_score=deviation,
        matched_edge_count=len(matched_set),
        route_edge_count=len(route_set),
        overlap_edge_count=len(overlap),
    )
