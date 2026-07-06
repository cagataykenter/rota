"""Rota önerisi sayfası — gerçek yönlendirme ve harita.

Kişilik ağırlıklı yol bulma ile kampüs haritası üzerinde
rota gösterimi sağlar. Yürüyüş ve çoklu ulaşım modlarını destekler.
"""

from __future__ import annotations

import logging

import streamlit as st

from src.api.pilot_graph import (
    compute_real_routes,
    get_building_list,
    get_campus_graph,
)
from src.api.pilot_map import render_route_map
from src.api.pilot_multimodal import compute_multimodal_routes

logger = logging.getLogger(__name__)

_MODE_ICONS: dict[str, str] = {
    "walk": "\U0001f6b6",
    "bicycle": "\U0001f6b2",
    "scooter": "\U0001f6f4",
    "shuttle": "\U0001f68c",
    "car": "\U0001f697",
}


def page_route_suggest() -> None:
    """Rota önerisi sayfası — gerçek rotalar ve harita."""
    st.title("\U0001f5fa\ufe0f Rota Önerisi")

    graph, graph_stats = get_campus_graph()
    buildings = get_building_list(id(graph))
    building_names = [b["name"] for b in buildings]

    # Başlangıç seçimi
    origin_name = st.selectbox("\U0001f4cd Neredesiniz?", building_names, index=0)
    origin = next(b for b in buildings if b["name"] == origin_name)

    # Varış seçimi
    dest_name = st.selectbox(
        "\U0001f3af Nereye gidiyorsunuz?",
        building_names,
        index=min(2, len(building_names) - 1),
    )
    dest = next(b for b in buildings if b["name"] == dest_name)

    if origin["node_id"] == dest["node_id"]:
        st.warning("Başlangıç ve varış noktası aynı olamaz.")
        return

    # Ulaşım modu seçimi
    routing_mode = st.radio(
        "Ulaşım Modu",
        options=["walk_only", "multimodal"],
        format_func=lambda x: (
            "\U0001f6b6 Yalnız Yürüyüş"
            if x == "walk_only"
            else "\U0001f6f4 Çoklu Ulaşım (yürüyüş + scooter + servis)"
        ),
        horizontal=True,
    )

    if st.button("Rota Bul", type="primary", use_container_width=True):
        persona = st.session_state.get("persona")
        ab_group = st.session_state.get("ab_group", "control")

        _emit_event(
            "route_search",
            {
                "origin": origin["name"],
                "destination": dest["name"],
                "transport_mode": routing_mode,
                "ab_condition": ab_group,
            },
        )

        with st.spinner("Rotalar hesaplanıyor..."):
            if routing_mode == "multimodal":
                routes = compute_multimodal_routes(
                    graph,
                    origin["node_id"],
                    dest["node_id"],
                    persona,
                    ab_group,
                    k=3,
                )
            else:
                routes = compute_real_routes(
                    graph,
                    graph_stats,
                    origin["node_id"],
                    dest["node_id"],
                    persona,
                    ab_group,
                    k=3,
                )

        if not routes:
            st.error("Bu iki nokta arasında rota bulunamadı.")
            _emit_event(
                "route_search_no_path",
                {
                    "origin": origin["name"],
                    "destination": dest["name"],
                },
            )
            return

        st.session_state["computed_routes"] = routes
        st.session_state["current_origin"] = origin
        st.session_state["current_dest"] = dest
        st.session_state["routing_mode"] = routing_mode

    # Hesaplanmış rotaları göster
    routes = st.session_state.get("computed_routes")
    if not routes:
        return

    origin_info = st.session_state.get("current_origin", origin)
    dest_info = st.session_state.get("current_dest", dest)
    # Harita — tüm kampüs ağı + rotalar
    deck = render_route_map(routes, buildings, graph=graph)
    st.pydeck_chart(deck, use_container_width=True)

    # Rota kartları
    n_routes = len(routes)
    header = (
        f"**{origin_info['name']}** \u2192 **{dest_info['name']}** "
        f"için {'önerilen rota' if n_routes == 1 else f'{n_routes} rota bulundu'}:"
    )
    st.markdown(header)

    for i, route in enumerate(routes):
        is_mm = route.get("is_multimodal", False)
        if is_mm:
            _render_multimodal_card(i, route, origin_info, dest_info)
        else:
            _render_walk_card(i, route, origin_info, dest_info)

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("\U0001f504 Yeni Rota Ara", use_container_width=True):
            st.session_state["computed_routes"] = None
            st.rerun()
    with col2:
        if st.button("Çalışmayı Tamamla", use_container_width=True):
            st.session_state["page"] = "post_survey"
            st.rerun()


def _render_walk_card(
    i: int,
    route: dict,
    origin: dict,
    dest: dict,
) -> None:
    """Yürüyüş rotası kartı."""
    with st.expander(
        f"Rota {i + 1}: {route['name']}",
        expanded=(i == 0),
    ):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Süre", f"{route['time_min']:.0f} dk")
        col2.metric("Mesafe", f"{route['distance_m']:.0f} m")
        col3.metric("Tırmanış", f"{route['elevation_m']:.0f} m")
        col4.metric("Uyum", f"{route['alignment']:.0%}")

        if route.get("steps"):
            st.caption(f"{route['justification']} ({route['steps']} merdiven)")
        else:
            st.caption(route["justification"])

        if st.button(
            "\u2705 Bu rotayı seç",
            key=f"route_{i}",
            use_container_width=True,
        ):
            _save_route_choice(route, origin, dest)
            st.session_state["selected_route"] = route
            st.session_state["page"] = "gps_tracking"
            st.rerun()


def _render_multimodal_card(
    i: int,
    route: dict,
    origin: dict,
    dest: dict,
) -> None:
    """Çoklu ulaşım rotası kartı — segment bilgileri ile."""
    with st.expander(
        f"Rota {i + 1}: {route['name']}",
        expanded=(i == 0),
    ):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Süre", f"{route['time_min']:.1f} dk")
        col2.metric("Mesafe", f"{route['distance_m']:.0f} m")
        col3.metric("CO\u2082", f"{route.get('co2_g', 0):.0f} g")
        col4.metric("Uyum", f"{route['alignment']:.0%}")

        # Parasal maliyet ve aktarma bilgisi
        cost_tl = route.get("monetary_cost_tl", 0)
        transfers = route.get("transfer_count", 0)
        info_parts = []
        if cost_tl > 0:
            info_parts.append(f"\U0001f4b0 {cost_tl:.1f} TL")
        if transfers > 0:
            info_parts.append(f"\U0001f504 {transfers} aktarma")
        if info_parts:
            st.caption(" | ".join(info_parts))

        # Segment detayları
        segments = route.get("segments", [])
        if segments:
            st.markdown("**Güzergâh:**")
            seg_parts = []
            for seg in segments:
                icon = seg.get("icon", "?")
                label = seg.get("label", seg["mode"])
                t = seg.get("time_min", 0)
                d = seg.get("distance_m", 0)
                seg_parts.append(f"{icon} {label} ({t:.1f} dk, {d:.0f} m)")
            st.markdown(" \u2192 ".join(seg_parts))

        st.caption(route["justification"])

        if st.button(
            "\u2705 Bu rotayı seç",
            key=f"route_{i}",
            use_container_width=True,
        ):
            _save_route_choice(route, origin, dest, multimodal=True)
            st.session_state["selected_route"] = route
            st.session_state["page"] = "gps_tracking"
            st.rerun()


def _save_route_choice(
    route: dict,
    origin: dict,
    dest: dict,
    *,
    multimodal: bool = False,
) -> None:
    """Persist the route choice to Supabase. Logs failures rather than
    silently swallowing them — under the previous behavior every save was
    failing silently because of a CHECK-constraint violation in the
    routing_mode column (see migration 004)."""
    try:
        from src.api.supabase_client import save_route_choice

        transport_mode = (
            "multimodal" if multimodal else st.session_state.get("routing_mode", "walk_only")
        )
        ab_condition = st.session_state.get("ab_group", "control")

        row_id = save_route_choice(
            participant_id=st.session_state["participant_id"],
            origin_node=origin["node_id"],
            origin_name=origin["name"],
            destination_node=dest["node_id"],
            destination_name=dest["name"],
            route_rank=route["rank"],
            route_name=route["name"],
            path_nodes=route["path"],
            total_length_m=route["distance_m"],
            total_walk_time_s=route["time_min"] * 60,
            total_elevation_gain_m=route.get("elevation_m", 0),
            steps_count=route.get("steps", 0),
            persona_cost=route["persona_cost"],
            alignment_score=route["alignment"],
            ab_condition=ab_condition,
            transport_mode=transport_mode,
        )
        st.session_state["route_choice_id"] = row_id
    except Exception as e:
        logger.warning("save_route_choice failed: %s", e, exc_info=False)


def _emit_event(event_type: str, metadata: dict | None = None) -> None:
    """Best-effort event emit to session_events. Logs failures."""
    pid = st.session_state.get("participant_id")
    sid = st.session_state.get("session_id")
    if not pid or not sid:
        return
    try:
        from src.api.supabase_client import log_session_event

        log_session_event(pid, sid, event_type, "route_suggest", metadata)
    except Exception as e:
        logger.warning("emit %s failed: %s", event_type, e)
