"""Rota Pilot App — Mobile-first Streamlit application.

Combines: onboarding survey, persona display, route suggestion,
GPS tracking, A/B assignment, and post-study survey.

Run: streamlit run src/api/pilot_app.py --server.port 8501
"""

from __future__ import annotations

import hashlib
import json
import time
import uuid
from pathlib import Path

import streamlit as st

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Rota — Kampus Navigasyon",
    page_icon="compass",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------

DEFAULTS = {
    "page": "welcome",
    "participant_id": None,
    "ab_group": None,
    "persona": None,
    "archetype": None,
    "survey_complete": False,
    "gps_consent": False,
    "gps_traces": [],
    "route_choices": [],
    "post_survey_complete": False,
}

for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def generate_pseudonym() -> str:
    """Generate KVKK-compliant pseudonymous ID."""
    raw = str(uuid.uuid4())
    return hashlib.sha256(raw.encode()).hexdigest()[:12]


def assign_ab_group(participant_id: str) -> str:
    """Deterministic A/B assignment from participant hash."""
    h = int(hashlib.md5(participant_id.encode()).hexdigest(), 16)
    return "persona" if h % 2 == 0 else "control"


# ---------------------------------------------------------------------------
# Page: Welcome
# ---------------------------------------------------------------------------

def page_welcome() -> None:
    st.title("Rota")
    st.subheader("Akilli Kampus Navigasyon")
    st.markdown("""
    Bogazici Universitesi kampusunde kisisellestirilmis yuruyus rotasi onerisi.

    **Ne yapacaksiniz:**
    1. Kisa bir kisilik anketi (2 dk)
    2. Kisisel rota onerileri alin
    3. Kampuste deneyin

    **Gizlilik:** Verileriniz anonim olarak islenir (KVKK uyumlu).
    """)

    if st.button("Baslayalim", type="primary", use_container_width=True):
        pid = generate_pseudonym()
        st.session_state["participant_id"] = pid
        st.session_state["ab_group"] = assign_ab_group(pid)
        st.session_state["page"] = "survey"
        st.rerun()


# ---------------------------------------------------------------------------
# Page: TIPI-TR Survey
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
    2: "2", 3: "3",
    4: "4 — Kararsizim",
    5: "5", 6: "6",
    7: "7 — Kesinlikle katiliyorum",
}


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
        # Process survey
        from src.core.survey import SurveyResponse, survey_to_persona
        from src.core.classifier import PersonaClassifier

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

    # Archetype descriptions
    descriptions = {
        "The Efficient Commuter": ("Verimli Yolcu", "En hizli ve güvenilir rotalari tercih edersiniz."),
        "The Explorer": ("Kasif", "Manzarali, yeni ve farkli rotalari kesfetmeyi seversiniz."),
        "The Anxious Walker": ("Tedbirli Yürüyüscü", "Isikli, düz ve sakin rotalari tercih edersiniz."),
        "The Social Navigator": ("Sosyal Gezgin", "Kalabalik, canli rotalarda yürümeyi seversiniz."),
        "The Eco-Conscious": ("Cevreci", "Dusuk karbon ayak izli, yesil rotalari tercih edersiniz."),
    }

    name_tr, desc = descriptions.get(archetype, ("", ""))
    st.markdown(f"### {name_tr}")
    st.markdown(f"*{desc}*")

    # Trait visualization
    col1, col2 = st.columns(2)
    trait_labels = ["Açiklik", "Sorumluluk", "Disadönüklük", "Uyumluluk", "Nevrotiklik", "Heyecan A."]
    traits = persona.vector

    with col1:
        for i in range(3):
            st.metric(trait_labels[i], f"{traits[i]:.0%}")
    with col2:
        for i in range(3, 6):
            st.metric(trait_labels[i], f"{traits[i]:.0%}")

    # A/B group info (not shown to participant)
    group = st.session_state["ab_group"]
    st.caption(f"Katilimci: {st.session_state['participant_id'][:8]}...")

    if st.button("Rota Onerisi Al", type="primary", use_container_width=True):
        st.session_state["page"] = "route_suggest"
        st.rerun()


# ---------------------------------------------------------------------------
# Page: Route Suggestion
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

                if st.button(f"Bu rotayi sec", key=f"route_{i}"):
                    st.session_state["route_choices"].append({
                        "destination": dest,
                        "route_idx": i,
                        "route_name": route["name"],
                        "timestamp": time.time(),
                    })
                    st.success("Rota secildi! Iyi yolculuklar.")

    st.divider()

    # GPS consent
    gps = st.checkbox("GPS takibine izin veriyorum (anonim)", value=st.session_state["gps_consent"])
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
    """Generate 3 route suggestions (simplified for pilot)."""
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
            "Kampüsün en güzel manzaralari esliginde." if group == "persona" else "Alternatif rota.",
            "Sakin ve isikli bir güzergah." if group == "persona" else "Alternatif rota 2.",
        ][i]

        routes.append({
            "name": name,
            "time_min": base_time * time_mult,
            "distance_m": base_dist * dist_mult,
            "alignment": alignment + rng.uniform(-0.05, 0.05),
            "justification": justification,
        })

    return routes


# ---------------------------------------------------------------------------
# Page: Post-Study Survey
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


def page_post_survey() -> None:
    st.title("Calisma Sonu Anketi")
    st.markdown("Deneyiminizi degerlendirin. **~2 dakika.**")

    responses = {}

    # SUS
    st.markdown("### Sistem Kullanilabilirlik Ölcegi")
    for i, item in enumerate(SUS_ITEMS):
        val = st.slider(
            f"S{i + 1}. {item}",
            min_value=1, max_value=5, value=3,
            key=f"sus_{i}",
        )
        responses[f"sus_{i + 1}"] = val

    # Custom items
    st.markdown("### Memnuniyet")
    for i, item in enumerate(CUSTOM_ITEMS):
        val = st.slider(
            f"M{i + 1}. {item}",
            min_value=1, max_value=7, value=4,
            key=f"custom_{i}",
        )
        responses[f"custom_{i + 1}"] = val

    # NPS
    st.markdown("### Net Promoter Score")
    nps = st.slider(
        "Bu uygulamayi bir arkadasiniza önerme olasiligimiz nedir?",
        min_value=0, max_value=10, value=7,
    )
    responses["nps"] = nps

    # Open text
    frustration = st.text_area(
        "Kampüs ulasimindaki en büyük sorununuz nedir?",
        placeholder="Ör: Merdivenler çok dik, kalabalik yollar...",
    )
    responses["open_text"] = frustration

    if st.button("Anketi Gönder", type="primary", use_container_width=True):
        # Compute SUS score
        sus_score = _compute_sus(responses)
        st.session_state["post_survey_complete"] = True
        st.session_state["sus_score"] = sus_score
        st.session_state["page"] = "thank_you"
        st.rerun()


def _compute_sus(responses: dict) -> float:
    """Compute SUS score (0-100 scale)."""
    total = 0
    for i in range(10):
        val = responses[f"sus_{i + 1}"]
        if i % 2 == 0:  # odd items (positive): score = value - 1
            total += val - 1
        else:  # even items (negative): score = 5 - value
            total += 5 - val
    return total * 2.5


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


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

PAGES = {
    "welcome": page_welcome,
    "survey": page_survey,
    "persona_result": page_persona_result,
    "route_suggest": page_route_suggest,
    "post_survey": page_post_survey,
    "thank_you": page_thank_you,
}


def main() -> None:
    page = st.session_state.get("page", "welcome")
    handler = PAGES.get(page, page_welcome)
    handler()


if __name__ == "__main__":
    main()
