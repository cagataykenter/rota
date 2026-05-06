"""GPS takip sayfası — rota seçiminden sonra gösterilir.

Seçilen rotayı harita üzerinde gösterir ve yürüyüş sırasında
GPS takip kontrollerini sağlar.
"""

from __future__ import annotations

import logging
import os

import streamlit as st

from src.api.pilot_gps import render_gps_tracker
from src.api.pilot_graph import get_building_list, get_campus_graph
from src.api.pilot_map import render_route_map

logger = logging.getLogger(__name__)


def page_gps_tracking() -> None:
    """GPS takip sayfası — rota seçtikten sonra gösterilir."""
    st.title("🚶 Yürüyüş Takibi")

    route = st.session_state.get("selected_route")
    if not route:
        st.warning("Önce bir rota seçin.")
        if st.button("Rota Seçimine Dön"):
            st.session_state["page"] = "route_suggest"
            st.rerun()
        return

    # Seçilen rotayı haritada göster
    graph, _ = get_campus_graph()
    buildings = get_building_list(id(graph))
    deck = render_route_map([route], buildings, graph=graph, selected_route_idx=0)
    st.pydeck_chart(deck, use_container_width=True)

    st.markdown(f"""
    **Seçiminiz:** {route['name']}
    | Süre: {route['time_min']:.0f} dk
    | Mesafe: {route['distance_m']:.0f} m
    | Uyum: {route['alignment']:.0%}
    """)

    st.divider()

    # GPS onayı
    consent = st.checkbox(
        "📍 GPS takibine izin veriyorum (anonim, 50m hassasiyet)",
        value=st.session_state.get("gps_consent", False),
    )
    st.session_state["gps_consent"] = consent

    if consent:
        _try_update_gps_consent(True)
        api_base = os.environ.get("API_BASE_URL", "http://localhost:8000")
        gps_token = os.environ.get("GPS_AUTH_TOKEN", "")
        if not gps_token:
            st.warning(
                "GPS endpoint not configured (GPS_AUTH_TOKEN unset). "
                "Tracking will start but points will not be persisted."
            )
        render_gps_tracker(
            participant_id=st.session_state["participant_id"],
            route_choice_id=st.session_state.get("route_choice_id"),
            api_base_url=api_base,
            gps_token=gps_token,
        )
    else:
        st.info("GPS olmadan da devam edebilirsiniz. "
                "Sadece rota seçiminiz kaydedilecektir.")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Yeni Rota Seç", use_container_width=True):
            st.session_state["selected_route"] = None
            st.session_state["page"] = "route_suggest"
            st.rerun()
    with col2:
        if st.button(
            "📝 Çalışmayı Tamamla",
            type="primary",
            use_container_width=True,
        ):
            st.session_state["page"] = "post_survey"
            st.rerun()


def _try_update_gps_consent(consent: bool) -> None:
    """Update GPS consent in Supabase. Logs failures."""
    try:
        from src.api.supabase_client import update_participant_gps_consent

        pid = st.session_state.get("participant_id")
        if pid:
            update_participant_gps_consent(pid, consent=consent)
    except Exception as e:
        logger.warning("update_participant_gps_consent failed: %s", e)
