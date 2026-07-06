"""TIPI-TR kişilik anketi sayfası ve persona sonuç sayfası.

TIPI-TR (10 madde) + mobilite tercihleri (5 madde) anketi
ve kişilik profili sonuç gösterimi.
"""

from __future__ import annotations

import logging
import time

import streamlit as st

logger = logging.getLogger(__name__)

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
    """TIPI-TR kişilik anketi sayfası.

    Uses ``st.segmented_control`` with no default value so the user must
    actively click each item — defaults-to-neutral was producing
    suspiciously flat profiles in pilot dry-runs. Submit is gated on
    every item being answered.
    """
    st.title("📋 Kişilik Anketi")

    # Başlangıç zamanını + survey_started event kaydet (one-shot)
    if not st.session_state.get("survey_start_time"):
        st.session_state["survey_start_time"] = time.time()
        _emit_event("survey_started", {"instrument": "tipi_tr"})

    st.markdown("### TIPI-TR (10 soru)")
    st.caption(
        "Aşağıdaki ifadelerin sizi ne kadar tanımladığını seçin. "
        "1 = Kesinlikle katılmıyorum, 7 = Kesinlikle katılıyorum."
    )

    likert_options = [1, 2, 3, 4, 5, 6, 7]
    responses: list[int | None] = []

    for i, (text, _is_reverse) in enumerate(TIPI_TR_ITEMS_DATA):
        val = st.segmented_control(
            f"{i + 1}. {text}",
            options=likert_options,
            default=None,
            key=f"tipi_{i}",
        )
        responses.append(val)

    st.markdown("### Mobilite Tercihleri (5 soru)")

    for i, text in enumerate(MOBILITY_ITEMS_DATA):
        val = st.segmented_control(
            f"{11 + i}. {text}",
            options=likert_options,
            default=None,
            key=f"mob_{i}",
        )
        responses.append(val)

    answered = sum(1 for r in responses if r is not None)
    total = len(responses)
    st.progress(answered / total)
    st.caption(f"{answered} / {total} soru yanıtlandı")

    if st.button("Tamamla", type="primary", use_container_width=True):
        if answered < total:
            missing = [str(i + 1) for i, r in enumerate(responses) if r is None]
            st.error(f"Lütfen tüm soruları yanıtlayın. Eksik: {', '.join(missing)}")
            return

        # All answered — safe to cast to int
        int_responses: list[int] = [int(r) for r in responses]  # type: ignore[arg-type]

        from src.core.classifier import PersonaClassifier
        from src.core.survey import SurveyResponse, survey_to_persona

        sr = SurveyResponse(responses=int_responses)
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

        _save_survey_to_supabase(
            int_responses,
            result,
            classification,
            completion_s,
        )
        _emit_event(
            "survey_completed",
            {
                "instrument": "tipi_tr",
                "completion_s": round(completion_s, 1),
                "archetype": classification.archetype.name,
            },
        )

        st.rerun()


def _emit_event(event_type: str, metadata: dict | None = None) -> None:
    """Best-effort event emit to session_events. Logs failures."""
    pid = st.session_state.get("participant_id")
    sid = st.session_state.get("session_id")
    if not pid or not sid:
        return
    try:
        from src.api.supabase_client import log_session_event

        log_session_event(pid, sid, event_type, "survey", metadata)
    except Exception as e:
        logger.warning("emit %s failed: %s", event_type, e)


def _save_survey_to_supabase(
    responses: list[int],
    result: object,
    classification: object,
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
    except Exception as e:
        logger.warning("save TIPI survey failed for %s: %s", pid, e)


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
            "En hızlı ve güvenilir rotaları tercih edersiniz. Zaman sizin için en değerli kaynak.",
        ),
        "The Explorer": (
            "Kaşif",
            "Manzaralı, yeni ve farklı rotaları keşfetmeyi seversiniz. Macera ruhunuz yüksek.",
        ),
        "The Anxious Walker": (
            "Tedbirli Yürüyüşçü",
            "Işıklı, düz ve sakin rotaları tercih edersiniz. Güvenlik sizin için ön planda.",
        ),
        "The Social Navigator": (
            "Sosyal Gezgin",
            "Kalabalık, canlı rotalarda yürümeyi seversiniz. İnsanlarla etkileşim sizin enerjiniz.",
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
        "Açıklık",
        "Sorumluluk",
        "Dışadönüklük",
        "Uyumluluk",
        "Nevrotiklik",
        "Heyecan A.",
    ]
    traits = persona.vector

    with col1:
        for i in range(3):
            st.metric(trait_labels[i], f"{traits[i]:.0%}")
    with col2:
        for i in range(3, 6):
            st.metric(trait_labels[i], f"{traits[i]:.0%}")

    st.caption(f"Katılımcı: {st.session_state.get('participant_code', '---')}")

    if st.button(
        "🗺️ Rota Önerisi Al",
        type="primary",
        use_container_width=True,
    ):
        st.session_state["page"] = "route_suggest"
        st.rerun()
