"""Rota önerisi sayfası — gerçek yönlendirme ve harita.

Kişilik ağırlıklı yol bulma ile kampüs haritası üzerinde
rota gösterimi sağlar.
"""

from __future__ import annotations

import streamlit as st

from src.api.pilot_graph import (
    compute_real_routes,
    get_building_list,
    get_campus_graph,
)
from src.api.pilot_map import render_route_map


def page_route_suggest() -> None:
    """Rota önerisi sayfası — gerçek rotalar ve harita."""
    st.title("🗺️ Rota Önerisi")

    graph, graph_stats = get_campus_graph()
    buildings = get_building_list(id(graph))
    building_names = [b["name"] for b in buildings]

    # Başlangıç seçimi
    origin_name = st.selectbox("📍 Neredesiniz?", building_names, index=0)
    origin = next(b for b in buildings if b["name"] == origin_name)

    # Varış seçimi
    dest_name = st.selectbox(
        "🎯 Nereye gidiyorsunuz?",
        building_names,
        index=min(2, len(building_names) - 1),
    )
    dest = next(b for b in buildings if b["name"] == dest_name)

    if origin["node_id"] == dest["node_id"]:
        st.warning("Başlangıç ve varış noktası aynı olamaz.")
        return

    if st.button("Rota Bul", type="primary", use_container_width=True):
        persona = st.session_state.get("persona")
        ab_group = st.session_state.get("ab_group", "control")

        with st.spinner("Rotalar hesaplanıyor..."):
            routes = compute_real_routes(
                graph, graph_stats,
                origin["node_id"], dest["node_id"],
                persona, ab_group, k=3,
            )

        if not routes:
            st.error("Bu iki nokta arasında rota bulunamadı.")
            return

        st.session_state["computed_routes"] = routes
        st.session_state["current_origin"] = origin
        st.session_state["current_dest"] = dest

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
    if len(routes) == 1:
        st.markdown(f"**{origin_info['name']}** → **{dest_info['name']}** "
                    f"için önerilen rota:")
    else:
        st.markdown(f"**{origin_info['name']}** → **{dest_info['name']}** "
                    f"için {len(routes)} rota bulundu:")

    for i, route in enumerate(routes):
        with st.expander(
            f"Rota {i + 1}: {route['name']}", expanded=(i == 0)
        ):
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Süre", f"{route['time_min']:.0f} dk")
            col2.metric("Mesafe", f"{route['distance_m']:.0f} m")
            col3.metric("Tırmanış", f"{route['elevation_m']:.0f} m")
            col4.metric("Uyum", f"{route['alignment']:.0%}")

            if route.get("steps"):
                st.caption(
                    f"{route['justification']} "
                    f"({route['steps']} merdiven)"
                )
            else:
                st.caption(route["justification"])

            if st.button(
                "✅ Bu rotayı seç",
                key=f"route_{i}",
                use_container_width=True,
            ):
                _save_route_choice(route, origin_info, dest_info)
                st.session_state["selected_route"] = route
                st.session_state["page"] = "gps_tracking"
                st.rerun()

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Yeni Rota Ara", use_container_width=True):
            st.session_state["computed_routes"] = None
            st.rerun()
    with col2:
        if st.button(
            "Çalışmayı Tamamla",
            use_container_width=True,
        ):
            st.session_state["page"] = "post_survey"
            st.rerun()


def _save_route_choice(
    route: dict, origin: dict, dest: dict
) -> None:
    """Rota seçimini Supabase'e kaydet (sessiz hata)."""
    try:
        from src.api.supabase_client import save_route_choice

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
            total_elevation_gain_m=route["elevation_m"],
            steps_count=route.get("steps", 0),
            persona_cost=route["persona_cost"],
            alignment_score=route["alignment"],
            routing_mode=st.session_state.get("ab_group", "control"),
        )
        st.session_state["route_choice_id"] = row_id
    except Exception:
        pass
