"""TIPI-TR kişilik anketi sayfası ve persona sonuç sayfası.

TIPI-TR (10 madde) + mobilite tercihleri (5 madde) anketi
ve kişilik profili sonuç gösterimi.
"""

from __future__ import annotations

import time

import streamlit as st

# ---------------------------------------------------------------------------
# TIPI-TR Anket Verileri
# ---------------------------------------------------------------------------

TIPI_TR_ITEMS_DATA = [
    ("Dışadönük, tutkulu", False),
    ("Eleştirel, çatışmacı", True),
    ("Güvenilir, disiplinli", False),
    ("Kaygı duyan, kolay üzülen", False),
    ("Yeni deneyimlere açık, karmaşık", False),
    ("Sakin, az konuşan", True),
    ("Sempatik, sıcak", False),
    ("Düzensiz, dikkatsiz", True),
    ("Sakin, duygusal olarak dengeli", True),
    ("Geleneksel, yaratıcılıktan uzak", True),
]

MOBILITY_ITEMS_DATA = [
    "Yeni yollar keşfetmeyi severim",
    "Hava koşulları rota tercihimi etkiler",
    "Kalabalık yollardan kaçınırım",
    "Merdiven yerine rampa tercih ederim",
    "Hızlı ulaşım benim için önceliklidir",
]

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
# Sayfa: TIPI-TR Kişilik Anketi
# ---------------------------------------------------------------------------


def page_survey() -> None:
    """TIPI-TR kişilik anketi sayfası."""
    st.title("📋 Kişilik Anketi")

    # Başlangıç zamanını kaydet
    if not st.session_state.get("survey_start_time"):
        st.session_state["survey_start_time"] = time.time()

    progress = st.progress(0)
    responses = []

    st.markdown("### TIPI-TR (10 soru)")
    st.caption("Kendinizi nasıl görüyorsunuz?")

    for i, (text, _is_reverse) in enumerate(TIPI_TR_ITEMS_DATA):
        val = st.select_slider(
            f"{i + 1}. {text}",
            options=list(LIKERT_LABELS.keys()),
            format_func=lambda x: LIKERT_LABELS[x],
            value=4,
            key=f"tipi_{i}",
        )
        responses.append(val)
        progress.progress((i + 1) / 15)

    st.markdown("### Mobilite Tercihleri (5 soru)")

    for i, text in enumerate(MOBILITY_ITEMS_DATA):
        val = st.select_slider(
            f"{11 + i}. {text}",
            options=list(LIKERT_LABELS.keys()),
            format_func=lambda x: LIKERT_LABELS[x],
            value=4,
            key=f"mob_{i}",
        )
        responses.append(val)
        progress.progress((10 + i + 1) / 15)

    if st.button("Tamamla", type="primary", use_container_width=True):
        from src.core.classifier import PersonaClassifier
        from src.core.survey import SurveyResponse, survey_to_persona

        sr = SurveyResponse(responses=responses)
        result = survey_to_persona(sr)
        classifier = PersonaClassifier.default()
        classification = classifier.classify(result.persona)

        st.session_state["persona"] = result.persona
        st.session_state["archetype"] = classification.archetype.name
        st.session_state["weights"] = result.weights
        st.session_state["survey_complete"] = True
        st.session_state["page"] = "persona_result"

        # Tamamlanma süresi
        start = st.session_state.get("survey_start_time", time.time())
        completion_s = time.time() - start

        # Supabase'e kaydet
        _save_survey_to_supabase(
            responses, result, classification, completion_s,
        )

        st.rerun()


def _save_survey_to_supabase(
    responses: list[int], result: object, classification: object,
    completion_s: float,
) -> None:
    """Anket yanıtını ve kişilik profilini Supabase'e kaydet."""
    pid = st.session_state.get("participant_id")
    if not pid:
        return
    try:
        from src.api.supabase_client import (
            save_survey_response,
            update_participant_persona,
        )

        save_survey_response(
            participant_id=pid,
            tipi_responses=responses[:10],
            mobility_responses=responses[10:],
            ocean_scores=result.ocean_scores,
            mobility_scores=result.mobility_scores,
            completion_time_s=completion_s,
        )
        p = result.persona
        update_participant_persona(
            pid,
            openness=p.openness,
            conscientiousness=p.conscientiousness,
            extraversion=p.extraversion,
            agreeableness=p.agreeableness,
            neuroticism=p.neuroticism,
            sensation_seeking=p.sensation_seeking,
            archetype_name=classification.archetype.name,
            archetype_confidence=classification.confidence,
        )
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Sayfa: Kişilik Profili Sonucu
# ---------------------------------------------------------------------------


def page_persona_result() -> None:
    """Kişilik sınıflandırma sonucunu gösterir."""
    st.title("🧠 Sizin Profiliniz")

    archetype = st.session_state["archetype"]
    persona = st.session_state["persona"]

    descriptions = {
        "The Efficient Commuter": (
            "Verimli Yolcu",
            "En hızlı ve güvenilir rotaları tercih edersiniz. "
            "Zaman sizin için en değerli kaynak.",
        ),
        "The Explorer": (
            "Kaşif",
            "Manzaralı, yeni ve farklı rotaları keşfetmeyi seversiniz. "
            "Macera ruhunuz yüksek.",
        ),
        "The Anxious Walker": (
            "Tedbirli Yürüyüşçü",
            "Işıklı, düz ve sakin rotaları tercih edersiniz. "
            "Güvenlik sizin için ön planda.",
        ),
        "The Social Navigator": (
            "Sosyal Gezgin",
            "Kalabalık, canlı rotalarda yürümeyi seversiniz. "
            "İnsanlarla etkileşim sizin enerjiniz.",
        ),
        "The Eco-Conscious": (
            "Çevreci",
            "Düşük karbon ayak izli, yeşil rotaları tercih edersiniz. "
            "Sürdürülebilirlik sizin değeriniz.",
        ),
    }

    name_tr, desc = descriptions.get(archetype, ("Bilinmeyen", ""))

    st.markdown(f"### {name_tr}")
    st.markdown(f"*{desc}*")

    st.divider()

    col1, col2 = st.columns(2)
    trait_labels = [
        "Açıklık", "Sorumluluk", "Dışadönüklük",
        "Uyumluluk", "Nevrotiklik", "Heyecan A.",
    ]
    traits = persona.vector

    with col1:
        for i in range(3):
            st.metric(trait_labels[i], f"{traits[i]:.0%}")
    with col2:
        for i in range(3, 6):
            st.metric(trait_labels[i], f"{traits[i]:.0%}")

    st.caption(
        f"Katılımcı: {st.session_state.get('participant_code', '---')}"
    )

    if st.button(
        "🗺️ Rota Önerisi Al",
        type="primary",
        use_container_width=True,
    ):
        st.session_state["page"] = "route_suggest"
        st.rerun()
