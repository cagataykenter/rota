from __future__ import annotations

import time

import streamlit as st

# ---------------------------------------------------------------------------
# Campus Destinations
# ---------------------------------------------------------------------------

CAMPUS_DESTINATIONS = [
    "Kütüphane (Library)",
    "Mühendislik Fakültesi",
    "Fen-Edebiyat Fakültesi",
    "Kuzey Yemekhane",
    "Spor Salonu",
    "Güney Giriş",
    "Kuzey Giriş",
    "Yurt (Dormitories)",
]


# ---------------------------------------------------------------------------
# Page: Route Suggestion
# ---------------------------------------------------------------------------


def page_route_suggest() -> None:
    st.title("Rota Önerisi")

    dest = st.selectbox("Nereye gidiyorsunuz?", CAMPUS_DESTINATIONS)

    if st.button("Rota Bul", type="primary", use_container_width=True):
        group = st.session_state["ab_group"]
        persona = st.session_state["persona"]

        with st.spinner("Rotalar hesaplaniyor..."):
            routes = _generate_routes(dest, group, persona)

        for i, route in enumerate(routes):
            with st.expander(f"Rota {i + 1}: {route['name']}", expanded=(i == 0)):
                col1, col2, col3 = st.columns(3)
                col1.metric("Süre", f"{route['time_min']:.0f} dk")
                col2.metric("Mesafe", f"{route['distance_m']:.0f} m")
                col3.metric("Uyum", f"{route['alignment']:.0%}")
                st.caption(route["justification"])

                if st.button("Bu rotayi sec", key=f"route_{i}"):
                    st.session_state["route_choices"].append(
                        {
                            "destination": dest,
                            "route_idx": i,
                            "route_name": route["name"],
                            "timestamp": time.time(),
                        }
                    )
                    st.success("Rota secildi! Iyi yolculuklar.")

    st.divider()

    gps = st.checkbox(
        "GPS takibine izin veriyorum (anonim)",
        value=st.session_state["gps_consent"],
    )
    st.session_state["gps_consent"] = gps
    if gps:
        st.info("GPS verisi 50m hassasiyetle anonim olarak kaydedilecek.")

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Yeni Rota"):
            st.rerun()
    with col2:
        if st.button("Calismay Tamamla"):
            st.session_state["page"] = "post_survey"
            st.rerun()


def _generate_routes(
    dest: str,
    group: str,
    persona: object,
) -> list[dict]:
    import numpy as np

    rng = np.random.default_rng(hash(dest) % (2**31))

    base_time = 5 + rng.uniform(0, 15)
    base_dist = 200 + rng.uniform(0, 800)

    routes = []
    names = ["En Hizli", "Manzarali", "Sakin"]

    for i, name in enumerate(names):
        time_mult = [1.0, 1.3, 1.15][i]
        dist_mult = [1.0, 1.2, 1.1][i]
        alignment = [0.65, 0.80, 0.75][i] if group == "persona" else 0.70

        justification = [
            "En kisa yürüme süresi.",
            "Kampüsün en güzel manzaralari esliginde."
            if group == "persona"
            else "Alternatif rota.",
            "Sakin ve isikli bir güzergah." if group == "persona" else "Alternatif rota 2.",
        ][i]

        routes.append(
            {
                "name": name,
                "time_min": base_time * time_mult,
                "distance_m": base_dist * dist_mult,
                "alignment": alignment + rng.uniform(-0.05, 0.05),
                "justification": justification,
            }
        )

    return routes
