"""Multi-modal persona-weighted pathfinding.

Finds top-K routes on the multi-layer campus graph where edge weights
incorporate both route attribute costs and mode preferences from the
persona's delta-derived mode affinity scores.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import groupby

import networkx as nx

from src.core.cost_function import RouteAttributes, compute_route_cost
from src.core.multimodal_graph import TransportMode, _node_key
from src.core.persona import PersonaProfile, derive_multimodal_weights, derive_weights


@dataclass(frozen=True, slots=True)
class RouteSegment:
    """A contiguous segment of a multi-modal route using one mode."""

    mode: str
    path: list[int]  # original node IDs
    coordinates: list[list[float]]  # [[lon, lat], ...]
    time_s: float
    distance_m: float
    co2_g: float
    cost_tl: float


@dataclass(frozen=True, slots=True)
class MultiModalRouteResult:
    """A complete multi-modal route with segments and metrics."""

    segments: list[RouteSegment]
    total_time_s: float
    total_distance_m: float
    total_cost: float  # persona-weighted cost
    modes_used: tuple[str, ...]
    transfer_count: int
    co2_total_g: float
    monetary_cost_tl: float
    alignment_score: float


# ---------------------------------------------------------------------------
# Edge weight function
# ---------------------------------------------------------------------------

_MODE_PENALTY_SCALE = 0.3  # how much mode mismatch penalizes


def _multimodal_edge_weight(
    u: str,
    v: str,
    data: dict,
    mode_prefs: dict[str, float],
    transfer_penalty: float = 120.0,
) -> float:
    """Compute persona-aware edge weight on multi-modal graph.

    Weight = time_s + mode_penalty + transfer_penalty
    where mode_penalty scales inversely with persona's mode preference.
    """
    time_s = data.get("time_s", 0.0)
    mode = data.get("transport_mode", "walk")

    if mode == "transfer":
        return time_s + transfer_penalty

    # Mode penalty: lower preference → higher penalty
    pref = mode_prefs.get(mode, 0.1)
    mode_penalty = _MODE_PENALTY_SCALE * (1.0 - pref) * time_s

    return time_s + mode_penalty


# ---------------------------------------------------------------------------
# Pathfinding
# ---------------------------------------------------------------------------


def find_multimodal_routes(
    mg: nx.DiGraph,
    origin: int,
    destination: int,
    persona: PersonaProfile,
    *,
    mode_prefs: dict[str, float] | None = None,
    k: int = 3,
    available_modes: set[str] | None = None,
) -> list[MultiModalRouteResult]:
    """Find top-K multi-modal routes on the layered graph.

    Args:
        mg: Multi-layer DiGraph from build_multimodal_graph().
        origin: Original walk graph node ID.
        destination: Original walk graph node ID.
        persona: Personality profile for weight derivation.
        mode_prefs: Pre-computed mode preferences (derived if None).
        k: Number of routes to return.
        available_modes: Subset of modes to consider (all if None).
    """
    if mode_prefs is None:
        _, mode_prefs = derive_multimodal_weights(persona)

    if available_modes is None:
        available_modes = {m.value for m in TransportMode}

    # Origin/destination are walk-layer entry points
    origin_key = _node_key(origin, TransportMode.WALK)
    dest_key = _node_key(destination, TransportMode.WALK)

    if origin_key not in mg or dest_key not in mg:
        return []

    # Optionally filter graph to available modes
    if available_modes != {m.value for m in TransportMode}:
        mg = _filter_graph_by_modes(mg, available_modes)

    def weight_fn(u: str, v: str, data: dict) -> float:
        return _multimodal_edge_weight(u, v, data, mode_prefs)

    results = []

    # Strategy: find k diverse routes
    # 1. Walk-only (baseline)
    walk_result = _find_walk_only(mg, origin_key, dest_key, mode_prefs, persona)
    if walk_result:
        results.append(walk_result)

    # 2. Fastest (any mode combination)
    try:
        path = nx.shortest_path(mg, origin_key, dest_key, weight=weight_fn)
        result = _build_result(mg, path, mode_prefs, persona)
        if result and not _is_duplicate(result, results):
            results.append(result)
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        pass

    # 3. Try forced mode starts for diversity
    for mode in available_modes:
        if mode == "walk":
            continue
        if len(results) >= k:
            break
        forced = _find_with_forced_mode(
            mg,
            origin_key,
            dest_key,
            mode,
            mode_prefs,
            persona,
        )
        if forced and not _is_duplicate(forced, results):
            results.append(forced)

    # Sort by total_cost
    results.sort(key=lambda r: r.total_cost)
    return results[:k]


def _extract_route_attributes(
    edges: list[tuple],
    total_time: float,
    total_dist: float,
) -> RouteAttributes:
    """Extract MNL-compatible RouteAttributes from multi-modal edges."""
    # Distance-weighted averages for qualitative attributes
    w_scenic = 0.0
    w_crowding = 0.0
    w_weather = 0.0
    w_lighting = 0.0
    w_elevation = 0.0
    total_w = 0.0
    total_co2 = 0.0

    for _, _, d in edges:
        dist = d.get("distance_m", 0.0)
        if dist <= 0 or d.get("transport_mode") == "transfer":
            continue
        w_scenic += d.get("scenic_score", 0.5) * dist
        w_crowding += d.get("crowding_level", 0.3) * dist
        w_weather += d.get("weather_exposure", 0.5) * dist
        w_lighting += d.get("safety_lighting", 0.5) * dist
        w_elevation += abs(d.get("grade", 0.0)) * dist
        total_co2 += d.get("co2_g", 0.0)
        total_w += dist

    if total_w > 0:
        scenic = w_scenic / total_w
        crowding = w_crowding / total_w
        weather = w_weather / total_w
        lighting = w_lighting / total_w
        elev_raw = w_elevation / total_w
    else:
        scenic = 0.5
        crowding = 0.3
        weather = 0.5
        lighting = 0.5
        elev_raw = 0.0

    time_norm = min(total_time / 2400.0, 1.0)
    elev_norm = min(elev_raw / 15.0, 1.0)  # ~15% grade = max
    co2_norm = min(total_co2 / 500.0, 1.0)  # 500g = max reference

    return RouteAttributes(
        travel_time=time_norm,
        scenic_score=min(1.0, max(0.0, scenic)),
        elevation_gain=elev_norm,
        reliability=0.8,  # default for campus routes
        carbon_emission=co2_norm,
        crowding_level=min(1.0, max(0.0, crowding)),
        weather_exposure=min(1.0, max(0.0, weather)),
        safety_lighting=min(1.0, max(0.0, lighting)),
    )


def _find_walk_only(
    mg: nx.DiGraph,
    origin_key: str,
    dest_key: str,
    mode_prefs: dict[str, float],
    persona: PersonaProfile | None = None,
) -> MultiModalRouteResult | None:
    """Find walk-only route (only walk-layer edges)."""
    walk_sub = nx.subgraph_view(
        mg,
        filter_node=lambda n: n.startswith("walk_"),
        filter_edge=lambda u, v: mg[u][v].get("transport_mode") == "walk",
    )
    try:
        path = nx.shortest_path(
            walk_sub,
            origin_key,
            dest_key,
            weight=lambda u, v, d: d.get("time_s", 1.0),
        )
        return _build_result(mg, path, mode_prefs, persona)
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None


def _find_with_forced_mode(
    mg: nx.DiGraph,
    origin_key: str,
    dest_key: str,
    mode: str,
    mode_prefs: dict[str, float],
    persona: PersonaProfile | None = None,
) -> MultiModalRouteResult | None:
    """Find route that uses a specific non-walk mode if possible."""
    # Find nearest mode-layer node reachable from origin via walk+transfer
    mode_nodes = [n for n in mg.nodes if n.startswith(f"{mode}_")]
    if not mode_nodes:
        return None

    def weight_fn(u: str, v: str, data: dict) -> float:
        return _multimodal_edge_weight(u, v, data, mode_prefs)

    best_result = None
    best_cost = float("inf")

    for mn in mode_nodes[:10]:  # check up to 10 mode entry points
        try:
            p1 = nx.shortest_path(mg, origin_key, mn, weight=weight_fn)
            p2 = nx.shortest_path(mg, mn, dest_key, weight=weight_fn)
            full_path = p1 + p2[1:]  # avoid duplicate at junction
            result = _build_result(mg, full_path, mode_prefs, persona)
            if result and result.total_cost < best_cost:
                best_cost = result.total_cost
                best_result = result
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            continue

    return best_result


# ---------------------------------------------------------------------------
# Result building
# ---------------------------------------------------------------------------


def _build_result(
    mg: nx.DiGraph,
    path: list[str],
    mode_prefs: dict[str, float],
    persona: PersonaProfile | None,
) -> MultiModalRouteResult | None:
    """Convert a node-key path to a MultiModalRouteResult."""
    if len(path) < 2:
        return None

    # Collect edge data along path
    edges = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        if not mg.has_edge(u, v):
            return None
        data = mg[u][v]
        edges.append((u, v, data))

    # Group consecutive edges by transport_mode into segments
    segments = []
    total_time = 0.0
    total_dist = 0.0
    total_co2 = 0.0
    total_cost_tl = 0.0
    transfer_count = 0
    modes_seen = []

    for mode_val, group in groupby(edges, key=lambda e: e[2].get("transport_mode")):
        group_list = list(group)

        if mode_val == "transfer":
            transfer_count += 1
            for _, _, d in group_list:
                total_time += d.get("time_s", 0.0)
            continue

        seg_time = sum(d.get("time_s", 0.0) for _, _, d in group_list)
        seg_dist = sum(d.get("distance_m", 0.0) for _, _, d in group_list)
        seg_co2 = sum(d.get("co2_g", 0.0) for _, _, d in group_list)
        seg_cost = sum(d.get("cost_tl", 0.0) for _, _, d in group_list)

        # Collect original node IDs and coordinates
        node_ids = [mg.nodes[group_list[0][0]].get("original_id", 0)]
        coords = [[mg.nodes[group_list[0][0]].get("x", 0), mg.nodes[group_list[0][0]].get("y", 0)]]
        for _, v, _ in group_list:
            node_ids.append(mg.nodes[v].get("original_id", 0))
            coords.append([mg.nodes[v].get("x", 0), mg.nodes[v].get("y", 0)])

        segments.append(
            RouteSegment(
                mode=mode_val,
                path=node_ids,
                coordinates=coords,
                time_s=seg_time,
                distance_m=seg_dist,
                co2_g=seg_co2,
                cost_tl=seg_cost,
            )
        )

        total_time += seg_time
        total_dist += seg_dist
        total_co2 += seg_co2
        total_cost_tl += seg_cost
        if mode_val not in modes_seen:
            modes_seen.append(mode_val)

    if not segments:
        return None

    # Compute persona-weighted cost using same MNL formula as walk-only
    attrs = _extract_route_attributes(edges, total_time, total_dist)
    if persona is not None:
        weights = derive_weights(persona)
        cost_breakdown = compute_route_cost(attrs, persona, weights=weights)
        base_cost = cost_breakdown.total
    else:
        base_cost = min(total_time / 2400.0, 1.0)

    # Add mode preference and transfer penalties
    mode_penalty = sum(
        seg.time_s / max(total_time, 1) * (1 - mode_prefs.get(seg.mode, 0.1)) for seg in segments
    )
    transfer_penalty = transfer_count * 0.05
    cost = base_cost + _MODE_PENALTY_SCALE * mode_penalty + transfer_penalty

    alignment = max(0.0, 1.0 - cost)

    return MultiModalRouteResult(
        segments=segments,
        total_time_s=total_time,
        total_distance_m=total_dist,
        total_cost=cost,
        modes_used=tuple(modes_seen),
        transfer_count=transfer_count,
        co2_total_g=total_co2,
        monetary_cost_tl=total_cost_tl,
        alignment_score=alignment,
    )


def _is_duplicate(
    result: MultiModalRouteResult,
    existing: list[MultiModalRouteResult],
) -> bool:
    """Check if a result is too similar to existing results."""
    for other in existing:
        if result.modes_used == other.modes_used:
            dist_diff = abs(result.total_distance_m - other.total_distance_m)
            time_diff = abs(result.total_time_s - other.total_time_s)
            if time_diff < 30 and dist_diff < 50:
                return True
    return False


def _filter_graph_by_modes(
    mg: nx.DiGraph,
    modes: set[str],
) -> nx.DiGraph:
    """Return subgraph with only edges of specified modes + transfers."""
    allowed = modes | {"walk", "transfer"}

    def edge_filter(u: str, v: str) -> bool:
        return mg[u][v].get("transport_mode", "walk") in allowed

    return nx.subgraph_view(mg, filter_edge=edge_filter)
