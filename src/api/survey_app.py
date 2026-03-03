"""Streamlit survey form for TIPI-TR + mobility supplement.

Mobile-friendly layout with progress indicator, results display,
and persona profile visualization.

Run: streamlit run src/api/survey_app.py
"""

from __future__ import annotations

import streamlit as st

from src.core.survey import (
    MOBILITY_ITEMS,
    TIPI_TR_ITEMS,
    SurveyResponse,
    survey_to_persona,
)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Rota — Kişilik Anketi",
    page_icon="🧭",
    layout="centered",
)

LIKERT_LABELS = {
    1: "1 — Kesinlikle katılmıyorum",
    2: "2",
    3: "3",
    4: "4 — Kararsızım",
    5: "5",
    6: "6",
    7: "7 — Kesinlikle katılıyorum",
}


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.title("Rota Kişilik Anketi")
st.markdown(
    "Bu anket, kampüs yürüyüş tercihlerinizi kişilik özelliklerinize "
    "göre optimize etmek için tasarlanmıştır. **15 soru, ~2 dakika.**"
)
st.divider()


# ---------------------------------------------------------------------------
# TIPI-TR section
# ---------------------------------------------------------------------------

st.subheader("Bölüm 1: Kişilik Özellikleri (TIPI-TR)")
st.caption(
    "Aşağıdaki ifadelerin sizi ne kadar tanımladığını belirtin. "
    "1 = Kesinlikle katılmıyorum, 7 = Kesinlikle katılıyorum"
)

tipi_values: list[int] = []
for item in TIPI_TR_ITEMS:
    val = st.slider(
        f"**{item.number}.** {item.text_tr}",
        min_value=1,
        max_value=7,
        value=4,
        key=f"tipi_{item.number}",
        help=item.text_en,
    )
    tipi_values.append(val)

st.divider()


# ---------------------------------------------------------------------------
# Mobility supplement section
# ---------------------------------------------------------------------------

st.subheader("Bölüm 2: Kampüs Yürüyüş Tercihleri")
st.caption("Kampüsteki yürüyüş alışkanlıklarınızı değerlendirin.")

mobility_values: list[int] = []
for item in MOBILITY_ITEMS:
    val = st.slider(
        f"**{item.number}.** {item.text_tr}",
        min_value=1,
        max_value=7,
        value=4,
        key=f"mob_{item.number}",
        help=item.text_en,
    )
    mobility_values.append(val)

st.divider()


# ---------------------------------------------------------------------------
# Progress indicator
# ---------------------------------------------------------------------------

total_answered = sum(
    1 for v in tipi_values + mobility_values if v != 4
)
st.progress(total_answered / 15, text=f"Cevaplanma durumu: {total_answered}/15")


# ---------------------------------------------------------------------------
# Submit
# ---------------------------------------------------------------------------

if st.button("Anketi Gönder", type="primary", use_container_width=True):
    all_responses = tuple(tipi_values + mobility_values)
    survey = SurveyResponse(all_responses)
    result = survey_to_persona(survey)

    st.success("Anket başarıyla tamamlandı!")

    # --- Persona Profile ---
    st.subheader("Kişilik Profiliniz")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Dışa Dönüklük (E)", f"{result.persona.extraversion:.2f}")
        st.metric("Uyumluluk (A)", f"{result.persona.agreeableness:.2f}")
        st.metric("Öz Disiplin (C)", f"{result.persona.conscientiousness:.2f}")
    with col2:
        st.metric("Nevrotiklik (N)", f"{result.persona.neuroticism:.2f}")
        st.metric("Deneyime Açıklık (O)", f"{result.persona.openness:.2f}")
        st.metric("Heyecan Arayışı (SS)", f"{result.persona.sensation_seeking:.2f}")

    # --- Routing Weights ---
    st.subheader("Güzergah Ağırlıklarınız")
    weights = result.weights

    weight_data = {
        "Zaman": weights.w_time,
        "Manzara": weights.w_scenic,
        "Yokuş": weights.w_elevation,
        "Güvenilirlik": weights.w_reliability,
        "Karbon": weights.w_carbon,
        "Kalabalık": weights.w_crowding,
        "Hava Durumu": weights.w_weather,
        "Aydınlatma": weights.w_lighting,
    }

    st.bar_chart(weight_data)

    # --- Mobility Preferences ---
    st.subheader("Mobilite Tercihleri")
    mob = result.mobility_scores

    pref_labels = {
        "sensation_seeking": "Macera Arayışı",
        "time_priority": "Zaman Önceliği",
        "elevation_avoidance": "Yokuş Kaçınma",
        "crowd_tolerance": "Kalabalık Toleransı",
    }

    for key, label in pref_labels.items():
        val = mob[key]
        st.progress(val, text=f"{label}: {val:.2f}")
