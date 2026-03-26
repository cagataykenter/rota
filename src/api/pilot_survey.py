"""Anket sayfaları — kişilik anketi ve çalışma sonu değerlendirmesi.

TIPI-TR kişilik anketi, persona sonucu, çalışma sonu anketi
(SUS + memnuniyet + NPS) ve teşekkür sayfası.
Tüm yanıtlar Supabase'e kaydedilir.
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
# Çalışma Sonu Anket Verileri
# ---------------------------------------------------------------------------

SUS_ITEMS = [
    "Bu sistemi sık sık kullanmak isterim.",
    "Sistemi gereksiz yere karmaşık buldum.",
    "Sistemi kullanmanın kolay olduğunu düşünüyorum.",
    "Sistemi kullanmak için teknik destek gerekir.",
    "Sistemin işlevleri iyi entegre edilmiş.",
    "Sistemde çok fazla tutarsızlık var.",
    "Çoğu insanın bu sistemi hızla öğrenebileceğini düşünüyorum.",
    "Sistemi kullanmak çok zahmetli.",
    "Sistemi kullanırken kendime güveniyordum.",
    "Sistemi kullanmadan önce çok şey öğrenmem gerekti.",
]

CUSTOM_ITEMS = [
    "Rota önerileri benim için anlamlıydı.",
    "Kişilik profilim doğru tanımlanmış.",
    "Bu uygulamayı her gün kullanırdım.",
    "Kampüs ulaşımım iyileşti.",
    "Başkalarına da tavsiye ederim.",
]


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


# ---------------------------------------------------------------------------
# Sayfa: Çalışma Sonu Anketi
# ---------------------------------------------------------------------------


def page_post_survey() -> None:
    """Çalışma sonu anketi: SUS + memnuniyet + NPS + açık metin."""
    st.title("📝 Çalışma Sonu Anketi")
    st.markdown("Deneyiminizi değerlendirin. **~2 dakika.**")

    responses: dict = {}

    st.markdown("### Sistem Kullanılabilirlik Ölçeği")
    for i, item in enumerate(SUS_ITEMS):
        val = st.slider(
            f"S{i + 1}. {item}",
            min_value=1, max_value=5, value=3,
            key=f"sus_{i}",
        )
        responses[f"sus_{i + 1}"] = val

    st.markdown("### Memnuniyet")
    for i, item in enumerate(CUSTOM_ITEMS):
        val = st.slider(
            f"M{i + 1}. {item}",
            min_value=1, max_value=7, value=4,
            key=f"custom_{i}",
        )
        responses[f"custom_{i + 1}"] = val

    st.markdown("### Net Promoter Score")
    nps = st.slider(
        "Bu uygulamayı bir arkadaşınıza önerme olasılığınız nedir?",
        min_value=0, max_value=10, value=7,
    )
    responses["nps"] = nps

    frustration = st.text_area(
        "Kampüs ulaşımındaki en büyük sorununuz nedir?",
        placeholder="Ör: Merdivenler çok dik, kalabalık yollar...",
    )
    responses["open_text"] = frustration

    if st.button("Anketi Gönder", type="primary", use_container_width=True):
        sus_score = _compute_sus(responses)
        custom_mean = _compute_custom_mean(responses)

        st.session_state["post_survey_complete"] = True
        st.session_state["sus_score"] = sus_score

        _save_post_survey(responses, sus_score, custom_mean)

        st.session_state["page"] = "thank_you"
        st.rerun()


def _save_post_survey(
    responses: dict, sus_score: float, custom_mean: float
) -> None:
    """Çalışma sonu anketini Supabase'e kaydet."""
    pid = st.session_state.get("participant_id")
    if not pid:
        return
    try:
        from src.api.supabase_client import (
            mark_post_survey_complete,
            save_post_survey,
        )

        sus_resp = [responses[f"sus_{i + 1}"] for i in range(10)]
        custom_resp = [responses[f"custom_{i + 1}"] for i in range(5)]

        save_post_survey(
            participant_id=pid,
            sus_responses=sus_resp,
            sus_score=sus_score,
            custom_responses=custom_resp,
            custom_mean=custom_mean,
            nps_score=responses["nps"],
            open_text=responses.get("open_text", ""),
        )
        mark_post_survey_complete(pid)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Sayfa: Teşekkürler
# ---------------------------------------------------------------------------


def page_thank_you() -> None:
    """Teşekkür sayfası — özet bilgilerle."""
    st.title("🎉 Teşekkürler!")
    st.balloons()

    sus = st.session_state.get("sus_score", 0)
    st.metric("SUS Puanı", f"{sus:.0f}/100")

    n_routes = len(st.session_state.get("route_choices", []))
    st.metric("Seçilen Rota", str(n_routes))

    st.markdown("""
    Katılımınız için teşekkür ederiz!

    **Sonraki adımlar:**
    - Verileriniz anonim olarak analiz edilecek
    - Sonuçlar tez çalışmasında raporlanacak
    - Bireysel veriler hiçbir zaman paylaşılmayacak (KVKK)
    """)


# ---------------------------------------------------------------------------
# Yardımcı Fonksiyonlar
# ---------------------------------------------------------------------------


def _compute_sus(responses: dict) -> float:
    """SUS puanı hesapla (0-100)."""
    total = 0
    for i in range(10):
        val = responses[f"sus_{i + 1}"]
        if i % 2 == 0:
            total += val - 1
        else:
            total += 5 - val
    return total * 2.5


def _compute_custom_mean(responses: dict) -> float:
    """5 memnuniyet maddesinin ortalamasını hesapla."""
    vals = [responses[f"custom_{i + 1}"] for i in range(5)]
    return sum(vals) / len(vals)
