"""Multi-modal campus graph builder.

Creates a multi-layer NetworkX graph with separate layers for
walk, bicycle, scooter, shuttle, and car modes. Transfer edges
connect layers at infrastructure points (bike racks, scooter docks,
shuttle stops, parking lots).

Node naming: (original_node_id, mode) tuples stored as string keys
like "walk_12345", "bike_12345" to stay compatible with NetworkX.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import networkx as nx

from src.agents.demand import CampusZone, snap_zone_to_node

INFRASTRUCTURE_PATH = Path("data/campus/multimodal_infrastructure.json")


class TransportMode(str, Enum):
    WALK = "walk"
    BICYCLE = "bicycle"
    SCOOTER = "scooter"
    SHUTTLE = "shuttle"
    CAR = "car"


@dataclass(frozen=True, slots=True)
class InfrastructurePoint:
    """A point where a non-walk mode is available."""

    name: str
    lat: float
    lon: float
    mode: TransportMode
    capacity: int = 0
    walk_node_id: int | None = None


def _node_key(node_id: int, mode: TransportMode) -> str:
    """Create a namespaced node key for the multi-layer graph."""
    return f"{mode.value}_{node_id}"


def load_infrastructure(
    path: Path = INFRASTRUCTURE_PATH,
) -> dict:
    """Load infrastructure data from JSON."""
    with open(path) as f:
        return json.load(f)


def build_multimodal_graph(
    walk_graph: nx.MultiDiGraph,
    infrastructure: dict | None = None,
) -> nx.DiGraph:
    """Build multi-layer graph from walk graph + infrastructure.

    Returns a DiGraph where each node is mode-namespaced and edges
    carry transport_mode, time_s, distance_m, co2_g, cost_tl attributes.
    """
    if infrastructure is None:
        infrastructure = load_infrastructure()

    mg = nx.DiGraph()
    params = infrastructure.get("mode_parameters", {})
    transfers = infrastructure.get("transfer_penalties_s", {})

    # Layer 1: Walk — copy all edges from walk graph
    _add_walk_layer(mg, walk_graph, params.get("walk", {}))

    # Layer 2: Bicycle — walk edges minus stairs
    bike_nodes = _snap_infra_points(
        walk_graph,
        infrastructure.get("bike_stations", []),
    )
    _add_bike_layer(mg, walk_graph, params.get("bicycle", {}), bike_nodes)

    # Layer 3: Scooter — walk edges minus stairs
    scooter_nodes = _snap_infra_points(
        walk_graph,
        infrastructure.get("scooter_docks", []),
    )
    _add_scooter_layer(
        mg,
        walk_graph,
        params.get("scooter", {}),
        scooter_nodes,
    )

    # Layer 4: Shuttle — edges between consecutive stops
    _add_shuttle_layer(mg, walk_graph, infrastructure.get("shuttle_routes", []))

    # Layer 5: Car — road edges only
    parking_nodes = _snap_infra_points(
        walk_graph,
        infrastructure.get("parking_lots", []),
    )
    _add_car_layer(mg, walk_graph, params.get("car", {}), parking_nodes)

    # Transfer edges between layers
    _add_transfer_edges(
        mg,
        bike_nodes,
        TransportMode.BICYCLE,
        transfers,
    )
    _add_transfer_edges(
        mg,
        scooter_nodes,
        TransportMode.SCOOTER,
        transfers,
    )
    shuttle_stop_nodes = _get_shuttle_stop_nodes(
        walk_graph,
        infrastructure.get("shuttle_routes", []),
    )
    _add_transfer_edges(
        mg,
        shuttle_stop_nodes,
        TransportMode.SHUTTLE,
        transfers,
    )
    _add_transfer_edges(
        mg,
        parking_nodes,
        TransportMode.CAR,
        transfers,
    )

    return mg


# ---------------------------------------------------------------------------
# Layer builders
# ---------------------------------------------------------------------------


def _add_walk_layer(
    mg: nx.DiGraph,
    walk_graph: nx.MultiDiGraph,
    params: dict,
) -> None:
    """Add walk layer — all edges from the original graph."""
    speed_ms = params.get("speed_kmh", 4.5) * 1000 / 3600

    for u, v, data in walk_graph.edges(data=True):
        uk = _node_key(u, TransportMode.WALK)
        vk = _node_key(v, TransportMode.WALK)

        length = data.get("length", 0.0)
        time_s = data.get("walk_time_s", length / speed_ms)

        _ensure_node(mg, uk, u, walk_graph, TransportMode.WALK)
        _ensure_node(mg, vk, v, walk_graph, TransportMode.WALK)

        if not mg.has_edge(uk, vk) or mg[uk][vk]["time_s"] > time_s:
            mg.add_edge(
                uk,
                vk,
                transport_mode=TransportMode.WALK.value,
                time_s=time_s,
                distance_m=length,
                co2_g=0.0,
                cost_tl=0.0,
                original_u=u,
                original_v=v,
                is_steps=data.get("is_steps", False),
                grade=data.get("grade", 0.0) or 0.0,
                scenic_score=data.get("scenic_score", 0.3),
                crowding_level=data.get("crowding_level", 0.4),
                weather_exposure=data.get("weather_exposure", 0.9),
                safety_lighting=data.get("safety_lighting", 0.5),
            )


def _add_bike_layer(
    mg: nx.DiGraph,
    walk_graph: nx.MultiDiGraph,
    params: dict,
    station_nodes: list[int],
) -> None:
    """Add bicycle layer — walk edges minus stairs, faster speed."""
    speed_ms = params.get("speed_kmh", 12) * 1000 / 3600
    elev_penalty = params.get("elevation_penalty", 1.5)

    for u, v, data in walk_graph.edges(data=True):
        if data.get("is_steps"):
            continue

        uk = _node_key(u, TransportMode.BICYCLE)
        vk = _node_key(v, TransportMode.BICYCLE)

        length = data.get("length", 0.0)
        grade = abs(data.get("grade", 0.0) or 0.0)
        time_s = length / speed_ms * (1.0 + elev_penalty * grade)

        _ensure_node(mg, uk, u, walk_graph, TransportMode.BICYCLE)
        _ensure_node(mg, vk, v, walk_graph, TransportMode.BICYCLE)

        if not mg.has_edge(uk, vk) or mg[uk][vk]["time_s"] > time_s:
            mg.add_edge(
                uk,
                vk,
                transport_mode=TransportMode.BICYCLE.value,
                time_s=time_s,
                distance_m=length,
                co2_g=0.0,
                cost_tl=0.0,
                original_u=u,
                original_v=v,
            )


def _add_scooter_layer(
    mg: nx.DiGraph,
    walk_graph: nx.MultiDiGraph,
    params: dict,
    dock_nodes: list[int],
) -> None:
    """Add scooter layer — walk edges minus stairs, electric speed."""
    speed_ms = params.get("speed_kmh", 18) * 1000 / 3600
    co2_per_km = params.get("co2_per_km_g", 15)
    cost_per_min = params.get("cost_per_min_tl", 3.5)
    elev_penalty = params.get("elevation_penalty", 1.2)

    for u, v, data in walk_graph.edges(data=True):
        if data.get("is_steps"):
            continue

        uk = _node_key(u, TransportMode.SCOOTER)
        vk = _node_key(v, TransportMode.SCOOTER)

        length = data.get("length", 0.0)
        grade = abs(data.get("grade", 0.0) or 0.0)
        time_s = length / speed_ms * (1.0 + elev_penalty * grade)

        _ensure_node(mg, uk, u, walk_graph, TransportMode.SCOOTER)
        _ensure_node(mg, vk, v, walk_graph, TransportMode.SCOOTER)

        if not mg.has_edge(uk, vk) or mg[uk][vk]["time_s"] > time_s:
            mg.add_edge(
                uk,
                vk,
                transport_mode=TransportMode.SCOOTER.value,
                time_s=time_s,
                distance_m=length,
                co2_g=co2_per_km * length / 1000,
                cost_tl=cost_per_min * time_s / 60,
                original_u=u,
                original_v=v,
            )


def _add_shuttle_layer(
    mg: nx.DiGraph,
    walk_graph: nx.MultiDiGraph,
    shuttle_routes: list[dict],
) -> None:
    """Add shuttle layer — edges between consecutive stops."""
    for route in shuttle_routes:
        stops = route.get("stops", [])
        freq_min = route.get("frequency_min", 15)
        speed_ms = route.get("speed_kmh", 20) * 1000 / 3600
        co2_per_km = 80  # bus/shuttle

        snapped = []
        for stop in stops:
            zone = CampusZone(
                name=stop["name"],
                lat=stop["lat"],
                lon=stop["lon"],
                zone_type="shuttle_stop",
                capacity=0,
            )
            node_id = snap_zone_to_node(zone, walk_graph)
            snapped.append(node_id)

        for i in range(len(snapped) - 1):
            u, v = snapped[i], snapped[i + 1]
            uk = _node_key(u, TransportMode.SHUTTLE)
            vk = _node_key(v, TransportMode.SHUTTLE)

            # Estimate distance via straight line
            ux, uy = _get_coords(walk_graph, u)
            vx, vy = _get_coords(walk_graph, v)
            dist_m = _haversine_m(uy, ux, vy, vx)
            travel_s = dist_m / speed_ms
            wait_s = freq_min * 60 / 2  # avg wait = half headway

            _ensure_node(mg, uk, u, walk_graph, TransportMode.SHUTTLE)
            _ensure_node(mg, vk, v, walk_graph, TransportMode.SHUTTLE)

            # Forward direction
            mg.add_edge(
                uk,
                vk,
                transport_mode=TransportMode.SHUTTLE.value,
                time_s=travel_s + wait_s,
                distance_m=dist_m,
                co2_g=co2_per_km * dist_m / 1000,
                cost_tl=0.0,
                wait_s=wait_s,
                original_u=u,
                original_v=v,
                route_name=route["name"],
            )
            # Reverse direction (ring service)
            mg.add_edge(
                vk,
                uk,
                transport_mode=TransportMode.SHUTTLE.value,
                time_s=travel_s + wait_s,
                distance_m=dist_m,
                co2_g=co2_per_km * dist_m / 1000,
                cost_tl=0.0,
                wait_s=wait_s,
                original_u=v,
                original_v=u,
                route_name=route["name"],
            )


def _add_car_layer(
    mg: nx.DiGraph,
    walk_graph: nx.MultiDiGraph,
    params: dict,
    parking_nodes: list[int],
) -> None:
    """Add car layer — road-type edges only."""
    speed_ms = params.get("speed_kmh", 30) * 1000 / 3600
    co2_per_km = params.get("co2_per_km_g", 200)
    cost_per_km = params.get("cost_per_km_tl", 2.5)
    road_types = {"primary", "secondary", "residential", "service", "tertiary"}

    for u, v, data in walk_graph.edges(data=True):
        highway = data.get("highway", "")
        if highway not in road_types:
            continue

        uk = _node_key(u, TransportMode.CAR)
        vk = _node_key(v, TransportMode.CAR)

        length = data.get("length", 0.0)
        time_s = length / speed_ms

        _ensure_node(mg, uk, u, walk_graph, TransportMode.CAR)
        _ensure_node(mg, vk, v, walk_graph, TransportMode.CAR)

        if not mg.has_edge(uk, vk) or mg[uk][vk]["time_s"] > time_s:
            mg.add_edge(
                uk,
                vk,
                transport_mode=TransportMode.CAR.value,
                time_s=time_s,
                distance_m=length,
                co2_g=co2_per_km * length / 1000,
                cost_tl=cost_per_km * length / 1000,
                original_u=u,
                original_v=v,
            )


# ---------------------------------------------------------------------------
# Transfer edges
# ---------------------------------------------------------------------------


def _add_transfer_edges(
    mg: nx.DiGraph,
    infra_nodes: list[int],
    mode: TransportMode,
    transfers: dict,
) -> None:
    """Add walk↔mode transfer edges at infrastructure points."""
    walk_to = transfers.get(f"walk_to_{mode.value}", 60)
    mode_to_walk = transfers.get(f"{mode.value}_to_walk", 60)

    for node_id in infra_nodes:
        wk = _node_key(node_id, TransportMode.WALK)
        mk = _node_key(node_id, mode)

        if wk not in mg or mk not in mg:
            continue

        # Walk → Mode
        mg.add_edge(
            wk,
            mk,
            transport_mode="transfer",
            time_s=walk_to,
            distance_m=0.0,
            co2_g=0.0,
            cost_tl=0.0,
            transfer_from=TransportMode.WALK.value,
            transfer_to=mode.value,
        )
        # Mode → Walk
        mg.add_edge(
            mk,
            wk,
            transport_mode="transfer",
            time_s=mode_to_walk,
            distance_m=0.0,
            co2_g=0.0,
            cost_tl=0.0,
            transfer_from=mode.value,
            transfer_to=TransportMode.WALK.value,
        )


def _get_shuttle_stop_nodes(
    walk_graph: nx.MultiDiGraph,
    shuttle_routes: list[dict],
) -> list[int]:
    """Get all unique shuttle stop node IDs."""
    nodes = set()
    for route in shuttle_routes:
        for stop in route.get("stops", []):
            zone = CampusZone(
                name=stop["name"],
                lat=stop["lat"],
                lon=stop["lon"],
                zone_type="shuttle_stop",
                capacity=0,
            )
            nodes.add(snap_zone_to_node(zone, walk_graph))
    return list(nodes)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _snap_infra_points(
    walk_graph: nx.MultiDiGraph,
    points: list[dict],
) -> list[int]:
    """Snap infrastructure points to nearest walk graph nodes."""
    nodes = []
    for pt in points:
        zone = CampusZone(
            name=pt["name"],
            lat=pt["lat"],
            lon=pt["lon"],
            zone_type="infra",
            capacity=pt.get("capacity", 0),
        )
        nodes.append(snap_zone_to_node(zone, walk_graph))
    return nodes


def _ensure_node(
    mg: nx.DiGraph,
    key: str,
    original_id: int,
    walk_graph: nx.MultiDiGraph,
    mode: TransportMode,
) -> None:
    """Add a node to the multi-modal graph if it doesn't exist."""
    if key in mg:
        return
    data = walk_graph.nodes[original_id]
    mg.add_node(
        key,
        original_id=original_id,
        x=float(data.get("x", 0)),
        y=float(data.get("y", 0)),
        elevation=float(data.get("elevation", 0)),
        transport_mode=mode.value,
    )


def _get_coords(
    graph: nx.MultiDiGraph,
    node_id: int,
) -> tuple[float, float]:
    """Get (x/lon, y/lat) for a node."""
    d = graph.nodes[node_id]
    return float(d["x"]), float(d["y"])


def _haversine_m(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """Approximate haversine distance in meters."""
    import math

    r = 6_371_000
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def get_multimodal_graph_stats(mg: nx.DiGraph) -> dict:
    """Return summary statistics for the multi-modal graph."""
    mode_edges: dict[str, int] = {}
    mode_nodes: dict[str, int] = {}
    transfer_count = 0

    for _, _, data in mg.edges(data=True):
        m = data.get("transport_mode", "unknown")
        if m == "transfer":
            transfer_count += 1
        else:
            mode_edges[m] = mode_edges.get(m, 0) + 1

    for _, data in mg.nodes(data=True):
        m = data.get("transport_mode", "unknown")
        mode_nodes[m] = mode_nodes.get(m, 0) + 1

    return {
        "total_nodes": mg.number_of_nodes(),
        "total_edges": mg.number_of_edges(),
        "nodes_by_mode": mode_nodes,
        "edges_by_mode": mode_edges,
        "transfer_edges": transfer_count,
    }
