"""Çoklu ulaşım (multi-modal) rota hesaplama modülü.

Yürüyüş, bisiklet, scooter, servis ve araç modlarını birleştirerek
kişilik ağırlıklı çoklu ulaşım rotaları üretir. Pilot uygulamada
rota önerisi sayfasından çağrılır.
"""

from __future__ import annotations

import networkx as nx
import streamlit as st

from src.core.multimodal_graph import build_multimodal_graph, load_infrastructure
from src.core.persona import PersonaProfile, derive_multimodal_weights
from src.routing.multimodal_pathfinding import (
    MultiModalRouteResult,
    find_multimodal_routes,
)

# ---------------------------------------------------------------------------
# Mode display constants
# ---------------------------------------------------------------------------

MODE_ICONS: dict[str, str] = {
    "walk": "\U0001f6b6",
    "bicycle": "\U0001f6b2",
    "scooter": "\U0001f6f4",
    "shuttle": "\U0001f68c",
    "car": "\U0001f697",
}

MODE_LABELS_TR: dict[str, str] = {
    "walk": "Yürüyüş",
    "bicycle": "Bisiklet",
    "scooter": "Scooter",
    "shuttle": "Servis",
    "car": "Araç",
}


# ---------------------------------------------------------------------------
# Graph caching
# ---------------------------------------------------------------------------


@st.cache_resource
def get_multimodal_graph(
    _walk_graph: nx.MultiDiGraph,
) -> nx.DiGraph:
    """Çoklu ulaşım graf'ını oluştur ve önbelleğe al."""
    infrastructure = load_infrastructure()
    return build_multimodal_graph(_walk_graph, infrastructure)


# ---------------------------------------------------------------------------
# Route computation
# ---------------------------------------------------------------------------


def compute_multimodal_routes(
    walk_graph: nx.MultiDiGraph,
    origin: int,
    destination: int,
    persona: PersonaProfile,
    ab_group: str,
    k: int = 3,
) -> list[dict]:
    """Çoklu ulaşım rotaları hesapla ve gösterim formatına çevir."""
    mm_graph = get_multimodal_graph(walk_graph)
    _, mode_prefs = derive_multimodal_weights(persona)

    results = find_multimodal_routes(
        mm_graph,
        origin,
        destination,
        persona,
        mode_prefs=mode_prefs,
        k=k,
    )
    if not results:
        return []

    routes = []
    for i, r in enumerate(results):
        segments_info = _format_segments(r)
        modes_str = _format_mode_chain(r)
        all_coords = _collect_segment_coords(r)

        name = modes_str if len(r.modes_used) > 1 else "Yürüyüş"
        routes.append(
            {
                "rank": i,
                "name": name,
                "path": _collect_path_nodes(r),
                "coordinates": all_coords,
                "time_min": r.total_time_s / 60.0,
                "distance_m": r.total_distance_m,
                "elevation_m": 0.0,
                "steps": 0,
                "alignment": r.alignment_score,
                "persona_cost": r.total_cost,
                "co2_g": r.co2_total_g,
                "monetary_cost_tl": r.monetary_cost_tl,
                "segments": segments_info,
                "modes_used": list(r.modes_used),
                "transfer_count": r.transfer_count,
                "is_multimodal": True,
                "justification": _multimodal_justification(r, ab_group),
            }
        )

    return routes


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------


def _format_segments(r: MultiModalRouteResult) -> list[dict]:
    """Rota segmentlerini UI için formatlı dict listesine çevir."""
    return [
        {
            "mode": seg.mode,
            "icon": MODE_ICONS.get(seg.mode, "?"),
            "label": MODE_LABELS_TR.get(seg.mode, seg.mode),
            "time_min": seg.time_s / 60.0,
            "distance_m": seg.distance_m,
            "co2_g": seg.co2_g,
            "cost_tl": seg.cost_tl,
        }
        for seg in r.segments
    ]


def _format_mode_chain(r: MultiModalRouteResult) -> str:
    """Modları ikon zinciri olarak formatla: walk->scooter->walk."""
    icons = [MODE_ICONS.get(seg.mode, "?") for seg in r.segments]
    return "\u2192".join(icons)


def _collect_segment_coords(
    r: MultiModalRouteResult,
) -> list[list[float]]:
    """Tüm segment koordinatlarını birleştir."""
    coords: list[list[float]] = []
    for seg in r.segments:
        start = 1 if coords and seg.coordinates else 0
        coords.extend(seg.coordinates[start:])
    return coords


def _collect_path_nodes(r: MultiModalRouteResult) -> list[int]:
    """Tüm segment düğümlerini birleştir."""
    nodes: list[int] = []
    for seg in r.segments:
        start = 1 if nodes and seg.path else 0
        nodes.extend(seg.path[start:])
    return nodes


def _multimodal_justification(
    r: MultiModalRouteResult,
    ab_group: str,
) -> str:
    """Çoklu ulaşım rotası için açıklama metni üret."""
    if ab_group != "persona":
        return "Çoklu ulaşım alternatifi."
    if len(r.modes_used) == 1:
        return "Yalnız yürüyüş rotası."
    modes_tr = [MODE_LABELS_TR.get(m, m) for m in r.modes_used]
    return f"Kişiliğinize uygun {' + '.join(modes_tr)} rotası."
