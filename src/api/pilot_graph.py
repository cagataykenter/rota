"""Kampüs haritası yükleme ve rota hesaplama modülü.

Gerçek OSM verilerinden bina konumları yükler, campus_graph.graphml
üzerinde kişilik ağırlıklı en kısa yol hesaplar. Kenar geometrilerini
kullanarak gerçek yol eğrilerini takip eden rotalar üretir.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import networkx as nx
import streamlit as st

from src.core.cost_function import compute_alignment_score
from src.core.persona import PersonaProfile, derive_weights
from src.routing.pathfinding import (
    GraphStats,
    RouteResult,
    compute_graph_stats,
    find_shortest_path,
)

GRAPH_PATH = Path("data/campus/campus_graph.graphml")
BUILDINGS_GEOJSON = Path("data/campus/buildings.geojson")

# Exclude these from the destination list (not useful for routing)
_EXCLUDE_NAMES = {
    "cami", "camii", "kilise", "müze", "çeşme", "lojman",
    "apartman", "emniyet", "mescid", "kapı", "güvenlik",
    "a kapı", "b kapı", "c kapı", "shed", "park 1", "park 2",
}

_ROUTE_NAMES = ["En Hızlı", "Manzaralı", "Sakin", "Alternatif", "Keşfet"]

_JUSTIFICATIONS_PERSONA = [
    "Kişiliğinize en uygun rota.",
    "Kampüsün en güzel manzaraları eşliğinde.",
    "Sakin ve ışıklı bir güzergâh.",
    "Dengeli bir alternatif rota.",
    "Yeni bir güzergâh denemesi.",
]

_JUSTIFICATIONS_CONTROL = [
    "Önerilen rota.",
    "Alternatif rota.",
    "Alternatif rota 2.",
    "Alternatif rota 3.",
    "Alternatif rota 4.",
]

# WKT LINESTRING regex
_WKT_RE = re.compile(r"LINESTRING\s*\((.+)\)")


@st.cache_resource
def get_campus_graph() -> tuple[nx.MultiDiGraph, GraphStats]:
    """Kampüs haritasını Streamlit worker başına bir kez yükle."""
    from src.core.graph import load_campus_graph

    graph = load_campus_graph(GRAPH_PATH)
    stats = compute_graph_stats(graph)
    return graph, stats


@st.cache_data
def _get_scc(_graph_id: int) -> set:
    """En büyük güçlü bağlantılı bileşeni hesapla."""
    graph, _ = get_campus_graph()
    return max(nx.strongly_connected_components(graph), key=len)


@st.cache_data
def get_building_list(_graph_id: int) -> list[dict]:
    """GeoJSON'dan gerçek bina konumlarını yükle ve graf düğümlerine bağla."""
    graph, _ = get_campus_graph()
    return _load_buildings_from_geojson(graph)


def _load_buildings_from_geojson(
    graph: nx.MultiDiGraph,
) -> list[dict]:
    """buildings.geojson'dan kampüs binalarını yükle."""
    if not BUILDINGS_GEOJSON.exists():
        return []

    with open(BUILDINGS_GEOJSON) as f:
        data = json.load(f)

    buildings = []
    seen_names = set()

    for feat in data.get("features", []):
        props = feat.get("properties", {})
        name = props.get("name") or props.get("name:en") or ""
        if not name:
            continue

        # Skip duplicates
        if name in seen_names:
            continue

        # Skip non-useful places
        name_lower = name.lower()
        if any(excl in name_lower for excl in _EXCLUDE_NAMES):
            continue

        btype = props.get("building", "")
        if btype in ("shed", "roof", "garage"):
            continue

        geom = feat.get("geometry", {})
        lat, lon = _geometry_centroid(geom)
        if lat == 0 and lon == 0:
            continue

        # Only include features within campus bounds
        if not (41.077 < lat < 41.097 and 29.034 < lon < 29.058):
            continue

        node_id = _snap_to_nearest_scc(graph, lat, lon)
        zone_type = _classify_building(name, btype)

        seen_names.add(name)
        buildings.append({
            "name": name,
            "lat": lat,
            "lon": lon,
            "node_id": node_id,
            "zone_type": zone_type,
        })

    buildings.sort(key=lambda b: b["name"])
    return buildings


def _geometry_centroid(geom: dict) -> tuple[float, float]:
    """GeoJSON geometrisinin merkez noktasını hesapla."""
    gtype = geom.get("type", "")
    coords = geom.get("coordinates", [])

    if gtype == "Point":
        return coords[1], coords[0]
    if gtype == "Polygon" and coords:
        ring = coords[0]
        lon = sum(c[0] for c in ring) / len(ring)
        lat = sum(c[1] for c in ring) / len(ring)
        return lat, lon
    if gtype == "MultiPolygon" and coords:
        ring = coords[0][0]
        lon = sum(c[0] for c in ring) / len(ring)
        lat = sum(c[1] for c in ring) / len(ring)
        return lat, lon
    return 0.0, 0.0


def _classify_building(name: str, btype: str) -> str:
    """OSM özelliklerinden bina türünü belirle."""
    nl = name.lower()
    if "yurt" in nl or "dorm" in nl or btype == "dormitory":
        return "dormitory"
    if "kapı" in nl or "gate" in nl:
        return "entrance"
    if any(w in nl for w in ("cafe", "lokanta", "yemekhane", "kantin")):
        return "social"
    if any(w in nl for w in ("spor", "sport")):
        return "social"
    return "academic"


def _snap_to_nearest_scc(
    graph: nx.MultiDiGraph, lat: float, lon: float
) -> str:
    """GPS konumunu en yakın bağlantılı graf düğümüne bağla."""
    scc = _get_scc(id(graph))
    best_node = None
    best_dist = float("inf")
    for n, d in graph.nodes(data=True):
        if n not in scc:
            continue
        dx = float(d["x"]) - lon
        dy = float(d["y"]) - lat
        dist = dx * dx + dy * dy
        if dist < best_dist:
            best_dist = dist
            best_node = n
    return best_node


def _parse_wkt_linestring(wkt: str) -> list[list[float]]:
    """WKT LINESTRING'i [[lon, lat], ...] listesine çevir."""
    match = _WKT_RE.match(wkt)
    if not match:
        return []
    coords = []
    for pair in match.group(1).split(","):
        parts = pair.strip().split()
        if len(parts) == 2:
            coords.append([float(parts[0]), float(parts[1])])
    return coords


def path_to_coordinates(
    graph: nx.MultiDiGraph, path: list,
) -> list[list[float]]:
    """Düğüm ID listesini kenar geometrilerini kullanarak koordinatlara çevir.

    Kenar geometrisi varsa gerçek yol eğrilerini kullanır,
    yoksa düz çizgi ile birleştirir.
    """
    if len(path) < 2:
        if path:
            d = graph.nodes[path[0]]
            return [[float(d["x"]), float(d["y"])]]
        return []

    coords = []
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]

        # Get edge data (pick first/shortest edge in MultiDiGraph)
        edge_data = None
        if graph.has_edge(u, v):
            edges = graph[u][v]
            edge_data = edges[min(edges.keys())]

        if edge_data and "geometry" in edge_data:
            geom_str = edge_data["geometry"]
            if isinstance(geom_str, str):
                seg_coords = _parse_wkt_linestring(geom_str)
                if seg_coords:
                    # Check direction: if first point is closer to v than u,
                    # reverse the geometry
                    u_data = graph.nodes[u]
                    ux, uy = float(u_data["x"]), float(u_data["y"])
                    d_start = (seg_coords[0][0] - ux) ** 2 + (seg_coords[0][1] - uy) ** 2
                    d_end = (seg_coords[-1][0] - ux) ** 2 + (seg_coords[-1][1] - uy) ** 2
                    if d_end < d_start:
                        seg_coords = seg_coords[::-1]

                    # Skip first point if it duplicates the last added
                    start = 1 if coords and _close(coords[-1], seg_coords[0]) else 0
                    coords.extend(seg_coords[start:])
                    continue

        # Fallback: straight line from u to v
        u_data = graph.nodes[u]
        pt = [float(u_data["x"]), float(u_data["y"])]
        if not coords or not _close(coords[-1], pt):
            coords.append(pt)

    # Add final node
    if path:
        last = graph.nodes[path[-1]]
        pt = [float(last["x"]), float(last["y"])]
        if not coords or not _close(coords[-1], pt):
            coords.append(pt)

    return coords


def _close(a: list[float], b: list[float], tol: float = 1e-7) -> bool:
    """İki koordinatın yakın olup olmadığını kontrol et."""
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


def _diverse_shortest_paths(
    graph: nx.MultiDiGraph,
    origin: str,
    destination: str,
    persona: PersonaProfile,
    k: int,
    graph_stats: GraphStats,
) -> list[RouteResult]:
    """Ağırlık pertürbasyonu ile k farklı rota üret."""
    seen_paths: set[tuple] = set()
    results: list[RouteResult] = []

    variants = [
        persona,
        PersonaProfile(0.2, 0.9, 0.3, 0.3, 0.9, 0.1),
        PersonaProfile(0.9, 0.2, 0.7, 0.5, 0.1, 0.9),
        PersonaProfile(0.3, 0.7, 0.2, 0.6, 0.9, 0.1),
        PersonaProfile(0.5, 0.5, 0.5, 0.9, 0.3, 0.3),
    ]

    for variant in variants[:k + 2]:
        if len(results) >= k:
            break
        result = find_shortest_path(
            graph, origin, destination, variant, graph_stats=graph_stats,
        )
        if result is None:
            continue
        path_key = tuple(result.path)
        if path_key not in seen_paths:
            seen_paths.add(path_key)
            results.append(result)

    return results


def compute_real_routes(
    graph: nx.MultiDiGraph,
    graph_stats: GraphStats,
    origin: str,
    destination: str,
    persona: PersonaProfile,
    ab_group: str,
    k: int = 3,
) -> list[dict]:
    """Gösterim için gerçek kişilik ağırlıklı rotalar hesapla."""
    if ab_group == "control":
        routing_persona = PersonaProfile(
            openness=0.5, conscientiousness=0.5, extraversion=0.5,
            agreeableness=0.5, neuroticism=0.5, sensation_seeking=0.5,
        )
    else:
        routing_persona = persona

    results = _diverse_shortest_paths(
        graph, origin, destination, routing_persona, k, graph_stats,
    )

    if not results:
        return []

    justifications = (
        _JUSTIFICATIONS_PERSONA if ab_group == "persona"
        else _JUSTIFICATIONS_CONTROL
    )

    routes = []
    single = len(results) == 1
    for i, r in enumerate(results):
        alignment = compute_alignment_score(r.attributes, persona)
        coords = path_to_coordinates(graph, r.path)

        name = "Önerilen Rota" if single else _ROUTE_NAMES[i % len(_ROUTE_NAMES)]
        routes.append({
            "rank": i,
            "name": name,
            "path": r.path,
            "coordinates": coords,
            "time_min": r.total_walk_time_s / 60.0,
            "distance_m": r.total_length_m,
            "elevation_m": r.total_elevation_gain_m,
            "steps": r.steps_count,
            "alignment": alignment,
            "persona_cost": r.persona_cost,
            "justification": justifications[i % len(justifications)],
        })

    return routes
