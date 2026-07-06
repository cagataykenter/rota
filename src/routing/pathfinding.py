"""Persona-weighted pathfinding on campus graph.

Implements A* and top-K route computation where edge weights
are dynamically computed from a persona's mobility preferences.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import islice
from typing import Any

import networkx as nx
import numpy as np

from src.core.cost_function import RouteAttributes, normalize_attribute
from src.core.persona import MobilityWeights, PersonaProfile, derive_weights

# ---------------------------------------------------------------------------
# Route result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class RouteResult:
    """A computed route with attributes and persona-weighted cost."""

    path: list[int]  # ordered node IDs
    total_length_m: float  # sum of edge lengths
    total_walk_time_s: float  # sum of walk times (grade-adjusted)
    total_elevation_gain_m: float  # uphill-only elevation gain
    avg_scenic_score: float  # length-weighted scenic average
    steps_count: int  # number of stairway edges
    attributes: RouteAttributes  # normalized for cost function
    persona_cost: float  # C(r, p)


# ---------------------------------------------------------------------------
# Edge weight functions
# ---------------------------------------------------------------------------


def persona_edge_weight(
    u: int,
    v: int,
    data: dict[str, Any],
    weights: MobilityWeights,
    graph_stats: GraphStats,
) -> float:
    """Compute persona-weighted cost for a single edge.

    This is the weight function passed to nx.shortest_path.
    Cost vector order matches MobilityWeights.as_array():
    [time, 1-scenic, elevation, 1-reliability, carbon, crowding, weather, 1-lighting]
    """
    length = data.get("length", 0.0)
    walk_time = data.get("walk_time_s", length / 1.25)
    grade = data.get("grade", 0.0) or 0.0
    scenic = data.get("scenic_score", 0.3)
    crowding = data.get("crowding_level", 0.4)
    weather = data.get("weather_exposure", 0.9)
    lighting = data.get("safety_lighting", 0.5)

    # Normalize accumulated attributes to [0,1] using graph-wide stats
    t = normalize_attribute(walk_time, 0, graph_stats.max_walk_time)
    s = scenic  # already [0,1]
    e = normalize_attribute(max(0, grade * length), 0, graph_stats.max_elevation_gain)
    r = 1.0  # reliability placeholder (all edges equally reliable for now)
    k = normalize_attribute(length * 0.0001, 0, graph_stats.max_carbon)

    # Weighted cost: w·f where f is the cost-transformed vector
    w = weights.as_array()
    f = np.array([t, 1.0 - s, e, 1.0 - r, k, crowding, weather, 1.0 - lighting])

    return float(np.dot(w, f)) + 1e-10  # epsilon to avoid zero-weight cycles


@dataclass(frozen=True, slots=True)
class GraphStats:
    """Precomputed graph statistics for normalization."""

    max_length: float
    max_walk_time: float
    max_elevation_gain: float
    max_carbon: float


def compute_graph_stats(graph: nx.MultiDiGraph) -> GraphStats:
    """Precompute normalization bounds from graph."""
    lengths = []
    walk_times = []
    elev_gains = []

    for _, _, data in graph.edges(data=True):
        length = data.get("length", 0.0)
        walk_time = data.get("walk_time_s", length / 1.25)
        grade = data.get("grade", 0.0) or 0.0
        elev_gain = max(0, grade * length)

        lengths.append(length)
        walk_times.append(walk_time)
        elev_gains.append(elev_gain)

    return GraphStats(
        max_length=max(lengths) if lengths else 1.0,
        max_walk_time=max(walk_times) if walk_times else 1.0,
        max_elevation_gain=max(elev_gains) if elev_gains else 1.0,
        max_carbon=max(lengths) * 0.0001 if lengths else 1.0,
    )


# ---------------------------------------------------------------------------
# Pathfinding
# ---------------------------------------------------------------------------


def find_shortest_path(
    graph: nx.MultiDiGraph,
    origin: int,
    destination: int,
    persona: PersonaProfile,
    *,
    weights: MobilityWeights | None = None,
    graph_stats: GraphStats | None = None,
) -> RouteResult | None:
    """Find the shortest persona-weighted path between two nodes.

    Uses NetworkX's A* with a persona-dependent edge weight function.

    Args:
        graph: Campus graph with walk_time_s, scenic_score, grade on edges.
        origin: Source node ID.
        destination: Target node ID.
        persona: Big Five personality profile.
        weights: Pre-computed mobility weights (derived from persona if None).
        graph_stats: Pre-computed graph stats (computed if None).

    Returns:
        RouteResult or None if no path exists.
    """
    if weights is None:
        weights = derive_weights(persona)
    if graph_stats is None:
        graph_stats = compute_graph_stats(graph)

    # Convert MultiDiGraph to DiGraph for A* (pick shortest edge for each pair)
    simple_graph = _simplify_for_routing(graph)

    def weight_fn(u: int, v: int, data: dict[str, Any]) -> float:
        return persona_edge_weight(u, v, data, weights, graph_stats)

    try:
        path = nx.shortest_path(
            simple_graph,
            origin,
            destination,
            weight=weight_fn,
        )
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None

    return _build_route_result(graph, path, persona, weights, graph_stats)


def find_top_k_paths(
    graph: nx.MultiDiGraph,
    origin: int,
    destination: int,
    persona: PersonaProfile,
    k: int = 5,
    *,
    weights: MobilityWeights | None = None,
    graph_stats: GraphStats | None = None,
    candidate_pool: int | None = None,
) -> list[RouteResult]:
    """Find top-K diverse paths, ranked by the supplied weights.

    Uses Yen's K-shortest paths via NetworkX, but bounded by
    ``candidate_pool`` so we don't enumerate exponentially many simple
    paths on dense graphs.

    Args:
        graph: Campus graph.
        origin: Source node ID.
        destination: Target node ID.
        persona: Personality profile (used to derive weights if not
            supplied, and always used for alignment scoring).
        k: Number of paths to return.
        weights: Pre-computed mobility weights. If None, derived from
            ``persona`` via the MNL formulation. Pass utilitarian weights
            to get the control-condition routes.
        graph_stats: Pre-computed graph normalization stats.
        candidate_pool: Maximum number of simple paths to enumerate
            before re-ranking. Defaults to ``max(k * 4, 12)``.

    Returns:
        List of RouteResult sorted by ascending cost (under the chosen
        weights), de-duplicated by node sequence.
    """
    if weights is None:
        weights = derive_weights(persona)
    if graph_stats is None:
        graph_stats = compute_graph_stats(graph)
    if candidate_pool is None:
        candidate_pool = max(k * 4, 12)

    simple_graph = _simplify_for_routing(graph)

    def weight_fn(u: int, v: int, data: dict[str, Any]) -> float:
        return persona_edge_weight(u, v, data, weights, graph_stats)

    try:
        path_iter = nx.shortest_simple_paths(
            simple_graph,
            origin,
            destination,
            weight=weight_fn,
        )
        paths = list(islice(path_iter, candidate_pool))
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return []

    results: list[RouteResult] = []
    seen: set[tuple[int, ...]] = set()
    for path in paths:
        key = tuple(path)
        if key in seen:
            continue
        seen.add(key)
        result = _build_route_result(graph, path, persona, weights, graph_stats)
        if result is not None:
            results.append(result)

    results.sort(key=lambda r: r.persona_cost)
    return results[:k]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _simplify_for_routing(graph: nx.MultiDiGraph) -> nx.DiGraph:
    """Convert MultiDiGraph to DiGraph, keeping the edge with min length."""
    simple = nx.DiGraph()
    simple.add_nodes_from(graph.nodes(data=True))

    for u, v, data in graph.edges(data=True):
        if simple.has_edge(u, v):
            existing_len = simple[u][v].get("length", float("inf"))
            new_len = data.get("length", float("inf"))
            if new_len < existing_len:
                simple[u][v].update(data)
        else:
            simple.add_edge(u, v, **data)

    return simple


@dataclass(frozen=True, slots=True)
class _EdgeAccum:
    """Accumulated edge attribute totals along a path."""

    total_length: float
    total_walk_time: float
    total_elev_gain: float
    avg_scenic: float
    avg_crowding: float
    avg_weather: float
    avg_lighting: float
    steps_count: int


def _accumulate_edge_attributes(
    simple: nx.DiGraph,
    path: list[int],
) -> _EdgeAccum | None:
    """Walk a path and accumulate length-weighted edge attributes."""
    length_sum = wt_sum = elev_sum = 0.0
    scenic_sum = crowd_sum = weather_sum = light_sum = 0.0
    steps = 0

    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        if not simple.has_edge(u, v):
            return None
        data = simple[u][v]
        length = data.get("length", 0.0)
        length_sum += length
        wt_sum += data.get("walk_time_s", length / 1.25)
        elev_change = (data.get("grade", 0.0) or 0.0) * length
        if elev_change > 0:
            elev_sum += elev_change
        scenic_sum += data.get("scenic_score", 0.3) * length
        crowd_sum += data.get("crowding_level", 0.4) * length
        weather_sum += data.get("weather_exposure", 0.9) * length
        light_sum += data.get("safety_lighting", 0.5) * length
        if data.get("is_steps", False):
            steps += 1

    total = length_sum
    return _EdgeAccum(
        total_length=length_sum,
        total_walk_time=wt_sum,
        total_elev_gain=elev_sum,
        steps_count=steps,
        avg_scenic=scenic_sum / total if total > 0 else 0.0,
        avg_crowding=crowd_sum / total if total > 0 else 0.4,
        avg_weather=weather_sum / total if total > 0 else 0.9,
        avg_lighting=light_sum / total if total > 0 else 0.5,
    )


def _build_route_result(
    graph: nx.MultiDiGraph,
    path: list[int],
    persona: PersonaProfile,
    weights: MobilityWeights,
    graph_stats: GraphStats,
) -> RouteResult | None:
    """Extract route attributes from a path and compute persona cost."""
    if len(path) < 2:
        return None

    simple = _simplify_for_routing(graph)
    acc = _accumulate_edge_attributes(simple, path)
    if acc is None:
        return None

    n = len(path)
    attrs = RouteAttributes(
        travel_time=normalize_attribute(acc.total_walk_time, 0, graph_stats.max_walk_time * n),
        scenic_score=min(1.0, max(0.0, acc.avg_scenic)),
        elevation_gain=normalize_attribute(
            acc.total_elev_gain, 0, graph_stats.max_elevation_gain * n
        ),
        reliability=1.0,
        carbon_emission=normalize_attribute(
            acc.total_length * 0.0001, 0, graph_stats.max_carbon * n
        ),
        crowding_level=min(1.0, max(0.0, acc.avg_crowding)),
        weather_exposure=min(1.0, max(0.0, acc.avg_weather)),
        safety_lighting=min(1.0, max(0.0, acc.avg_lighting)),
    )

    from src.core.cost_function import compute_route_cost

    cost = compute_route_cost(attrs, persona, weights=weights)

    return RouteResult(
        path=path,
        total_length_m=round(acc.total_length, 1),
        total_walk_time_s=round(acc.total_walk_time, 1),
        total_elevation_gain_m=round(acc.total_elev_gain, 1),
        avg_scenic_score=round(acc.avg_scenic, 3),
        steps_count=acc.steps_count,
        attributes=attrs,
        persona_cost=cost.total,
    )
