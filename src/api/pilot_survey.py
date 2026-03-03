from __future__ import annotations

import streamlit as st

# ---------------------------------------------------------------------------
# TIPI-TR Survey Data
# ---------------------------------------------------------------------------

TIPI_TR_ITEMS_DATA = [
    ("Disadönük, tutkulu", False),
    ("Elestirel, catismaci", True),
    ("Güvenilir, disiplinli", False),
    ("Kaygi duyan, kolay üzülen", False),
    ("Yeni deneyimlere açik, karmasik", False),
    ("Sakin, az konusan", True),
    ("Sempatik, sicak", False),
    ("Düzensiz, dikkatsiz", True),
    ("Sakin, duygusal olarak dengeli", True),
    ("Geleneksel, yaraticiliktan uzak", True),
]

MOBILITY_ITEMS_DATA = [
    "Yeni yollar kesfetmeyi severim",
    "Hava kosullari rota tercihimi etkiler",
    "Kalabalik yollardan kaçinirim",
    "Merdiven yerine rampa tercih ederim",
    "Hizli ulasim benim için önceliklidir",
]

LIKERT_LABELS = {
    1: "1 — Kesinlikle katilmiyorum",
    2: "2",
    3: "3",
    4: "4 — Kararsizim",
    5: "5",
    6: "6",
    7: "7 — Kesinlikle katiliyorum",
}

# ---------------------------------------------------------------------------
# Post-Study Survey Data
# ---------------------------------------------------------------------------

SUS_ITEMS = [
    "Bu sistemi sik sik kullanmak isterim.",
    "Sistemi gereksiz yere karmasik buldum.",
    "Sistemi kullanmanin kolay oldugunu düsünüyorum.",
    "Sistemi kullanmak için teknik destek gerekir.",
    "Sistemin islevleri iyi entegre edilmis.",
    "Sistemde çok fazla tutarsizlik var.",
    "Çogu insanin bu sistemi hizla ögrenebilecegini düsünüyorum.",
    "Sistemi kullanmak çok zahmetli.",
    "Sistemi kullanirken kendime güveniyordum.",
    "Sistemi kullanmadan önce çok sey ögrenmem gerekti.",
]

CUSTOM_ITEMS = [
    "Rota önerileri benim için anlamliydi.",
    "Kisilik profilim dogru tanimlanmis.",
    "Bu uygulamayi her gün kullanirdim.",
    "Kampüs ulasimim iyilesti.",
    "Baskalarinda tavsiye ederim.",
]


# ---------------------------------------------------------------------------
# Page: TIPI-TR Survey
# ---------------------------------------------------------------------------


def page_survey() -> None:
    st.title("Kisilik Anketi")
    progress = st.progress(0)

    responses = []

    st.markdown("### TIPI-TR (10 soru)")
    st.caption("Kendinizi nasil görüyorsunuz?")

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
        st.rerun()


# ---------------------------------------------------------------------------
# Page: Persona Result
# ---------------------------------------------------------------------------


def page_persona_result() -> None:
    st.title("Sizin Profiliniz")

    archetype = st.session_state["archetype"]
    persona = st.session_state["persona"]

    descriptions = {
        "The Efficient Commuter": (
            "Verimli Yolcu",
            "En hizli ve güvenilir rotalari tercih edersiniz.",
        ),
        "The Explorer": ("Kasif", "Manzarali, yeni ve farkli rotalari kesfetmeyi seversiniz."),
        "The Anxious Walker": (
            "Tedbirli Yürüyüscü",
            "Isikli, düz ve sakin rotalari tercih edersiniz.",
        ),
        "The Social Navigator": (
            "Sosyal Gezgin",
            "Kalabalik, canli rotalarda yürümeyi seversiniz.",
        ),
        "The Eco-Conscious": (
            "Cevreci",
            "Dusuk karbon ayak izli, yesil rotalari tercih edersiniz.",
        ),
    }

    name_tr, desc = descriptions.get(archetype, ("", ""))
    st.markdown(f"### {name_tr}")
    st.markdown(f"*{desc}*")

    col1, col2 = st.columns(2)
    trait_labels = [
        "Açiklik",
        "Sorumluluk",
        "Disadönüklük",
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

    st.session_state["ab_group"]
    st.caption(f"Katilimci: {st.session_state['participant_id'][:8]}...")

    if st.button("Rota Onerisi Al", type="primary", use_container_width=True):
        st.session_state["page"] = "route_suggest"
        st.rerun()


# ---------------------------------------------------------------------------
# Page: Post-Study Survey
# ---------------------------------------------------------------------------


def page_post_survey() -> None:
    st.title("Calisma Sonu Anketi")
    st.markdown("Deneyiminizi degerlendirin. **~2 dakika.**")

    responses: dict = {}

    st.markdown("### Sistem Kullanilabilirlik Ölcegi")
    for i, item in enumerate(SUS_ITEMS):
        val = st.slider(
            f"S{i + 1}. {item}",
            min_value=1,
            max_value=5,
            value=3,
            key=f"sus_{i}",
        )
        responses[f"sus_{i + 1}"] = val

    st.markdown("### Memnuniyet")
    for i, item in enumerate(CUSTOM_ITEMS):
        val = st.slider(
            f"M{i + 1}. {item}",
            min_value=1,
            max_value=7,
            value=4,
            key=f"custom_{i}",
        )
        responses[f"custom_{i + 1}"] = val

    st.markdown("### Net Promoter Score")
    nps = st.slider(
        "Bu uygulamayi bir arkadasiniza önerme olasiligimiz nedir?",
        min_value=0,
        max_value=10,
        value=7,
    )
    responses["nps"] = nps

    frustration = st.text_area(
        "Kampüs ulasimindaki en büyük sorununuz nedir?",
        placeholder="Ör: Merdivenler çok dik, kalabalik yollar...",
    )
    responses["open_text"] = frustration

    if st.button("Anketi Gönder", type="primary", use_container_width=True):
        sus_score = _compute_sus(responses)
        st.session_state["post_survey_complete"] = True
        st.session_state["sus_score"] = sus_score
        st.session_state["page"] = "thank_you"
        st.rerun()


# ---------------------------------------------------------------------------
# Page: Thank You
# ---------------------------------------------------------------------------


def page_thank_you() -> None:
    st.title("Tesekkürler!")
    st.balloons()

    sus = st.session_state.get("sus_score", 0)
    st.metric("SUS Puani", f"{sus:.0f}/100")

    n_routes = len(st.session_state.get("route_choices", []))
    st.metric("Secilen Rota", str(n_routes))

    st.markdown("""
    Katiliminiz için tesekkür ederiz!

    **Sonraki adimlar:**
    - Verileriniz anonim olarak analiz edilecek
    - Sonuçlar tez çalismasinda raporlanacak
    - Bireysel veriler hiçbir zaman paylasulmayacak (KVKK)
    """)


def _compute_sus(responses: dict) -> float:
    total = 0
    for i in range(10):
        val = responses[f"sus_{i + 1}"]
        if i % 2 == 0:
            total += val - 1
        else:
            total += 5 - val
    return total * 2.5
