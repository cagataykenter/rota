"""Rota Pilot Uygulaması — Mobil öncelikli Streamlit uygulaması.

Saha çalışması sürümü: katılımcı kodu girişi, gerçek yönlendirme,
GPS takibi, harita görselleştirme ve Supabase veri saklama.

Çalıştırma: streamlit run src/api/pilot_app.py --server.port 8501
"""

from __future__ import annotations

import os
import uuid

import streamlit as st

_SUPABASE_CONFIGURED = bool(os.environ.get("SUPABASE_URL")) and bool(
    os.environ.get("SUPABASE_SERVICE_KEY")
)

# ---------------------------------------------------------------------------
# Sayfa yapılandırması — ilk Streamlit komutu olmalı
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Rota — Kampüs Navigasyon",
    page_icon="🧭",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Alt modül importları (set_page_config'den sonra)
# ---------------------------------------------------------------------------

from src.api.pilot_gps_page import page_gps_tracking  # noqa: E402
from src.api.pilot_routes import page_route_suggest  # noqa: E402
from src.api.pilot_survey import (  # noqa: E402
    page_persona_result,
    page_post_survey,
    page_survey,
    page_thank_you,
)
from src.api.pilot_survey_bfi import (  # noqa: E402
    page_bfi2xs_result,
    page_bfi2xs_survey,
)

# ---------------------------------------------------------------------------
# Oturum durumu varsayılanları
# ---------------------------------------------------------------------------

DEFAULTS = {
    "page": "login",
    "participant_id": None,
    "participant_code": None,
    "session_id": str(uuid.uuid4()),
    "ab_group": None,
    "persona": None,
    "archetype": None,
    "weights": None,
    "survey_complete": False,
    "gps_consent": False,
    "selected_route": None,
    "route_choice_id": None,
    "post_survey_complete": False,
    "survey_start_time": None,
    "bfi2xs_complete": False,
    "bfi2xs_ocean": None,
    "bfi2xs_persona": None,
    "bfi_survey_start_time": None,
}

for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ---------------------------------------------------------------------------
# Sayfa: Giriş
# ---------------------------------------------------------------------------


def page_login() -> None:
    """Katılımcı kodu giriş sayfası."""
    st.title("🧭 Rota")
    st.subheader("Katılımcı Girişi")
    st.markdown("Araştırmacı tarafından size verilen 6 haneli kodu girin.")

    code = st.text_input(
        "Katılımcı kodunuz:",
        max_chars=6,
        placeholder="ABC123",
    )

    if st.button("Giriş Yap", type="primary", use_container_width=True):
        if not _SUPABASE_CONFIGURED:
            st.error("⚠️ Veritabanı bağlantısı yapılandırılmamış. .env dosyasını kontrol edin.")
            return

        if not code or len(code.strip()) < 4:
            st.error("Lütfen geçerli bir kod girin.")
            return

        participant = _lookup_participant(code.strip().upper())
        if participant is None:
            st.error("Katılımcı kodu bulunamadı. Lütfen size verilen kodu kontrol edin.")
            return

        st.session_state["participant_id"] = participant["id"]
        st.session_state["participant_code"] = participant["participant_code"]
        st.session_state["ab_group"] = participant["ab_group"]

        # Anket tamamlanmışsa durumu geri yükle
        if participant.get("survey_complete"):
            _restore_persona(participant)
            # Tekrar ziyarette BFI-2-XS göster (henüz tamamlanmadıysa)
            if not st.session_state.get("bfi2xs_complete"):
                st.session_state["page"] = "bfi2xs_survey"
            else:
                st.session_state["page"] = "route_suggest"
        else:
            st.session_state["page"] = "welcome"

        _log_event("session_start")
        st.rerun()


def _lookup_participant(code: str) -> dict | None:
    """Supabase'de katılımcı kodunu ara. A/B grubu veritabanından gelir."""
    try:
        from src.api.supabase_client import lookup_participant

        return lookup_participant(code)
    except Exception:
        return None


def _restore_persona(participant: dict) -> None:
    """Daha önce tamamlanmış katılımcı kaydından kişiliği geri yükle."""
    from src.core.persona import PersonaProfile

    if participant.get("openness") is not None:
        persona = PersonaProfile(
            openness=participant["openness"],
            conscientiousness=participant["conscientiousness"],
            extraversion=participant["extraversion"],
            agreeableness=participant["agreeableness"],
            neuroticism=participant["neuroticism"],
            sensation_seeking=participant["sensation_seeking"],
        )
        st.session_state["persona"] = persona
        st.session_state["archetype"] = participant.get("archetype_name")
        st.session_state["survey_complete"] = True


# ---------------------------------------------------------------------------
# Sayfa: Hoş Geldiniz
# ---------------------------------------------------------------------------


def page_welcome() -> None:
    """Hoş geldiniz / tanıtım sayfası."""
    st.title("🧭 Rota")
    st.subheader("Akıllı Kampüs Navigasyon")
    st.markdown("""
    Boğaziçi Üniversitesi kampüsünde kişiselleştirilmiş yürüyüş rotası önerisi.

    **Ne yapacaksınız:**
    1. 📋 Kısa bir kişilik anketi (2 dk)
    2. 🗺️ Kişisel rota önerileri alın
    3. 🚶 Kampüste deneyin

    **Gizlilik:** Verileriniz anonim olarak işlenir (KVKK uyumlu).
    """)

    if st.button("Başlayalım", type="primary", use_container_width=True):
        st.session_state["page"] = "survey"
        _log_event("onboarding_complete")
        st.rerun()


# ---------------------------------------------------------------------------
# Oturum olay kaydı
# ---------------------------------------------------------------------------


def _log_event(event_type: str, metadata: dict | None = None) -> None:
    """Oturum olayını Supabase'e kaydet (sessiz hata)."""
    pid = st.session_state.get("participant_id")
    sid = st.session_state.get("session_id")
    page = st.session_state.get("page", "")
    if not pid or not sid:
        return
    try:
        from src.api.supabase_client import log_session_event

        log_session_event(pid, sid, event_type, page, metadata)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Yönlendirici
# ---------------------------------------------------------------------------

PAGES = {
    "login": page_login,
    "welcome": page_welcome,
    "survey": page_survey,
    "persona_result": page_persona_result,
    "bfi2xs_survey": page_bfi2xs_survey,
    "bfi2xs_result": page_bfi2xs_result,
    "route_suggest": page_route_suggest,
    "gps_tracking": page_gps_tracking,
    "post_survey": page_post_survey,
    "thank_you": page_thank_you,
}


def main() -> None:
    page = st.session_state.get("page", "login")
    handler = PAGES.get(page, page_login)

    # Sayfa görüntüleme kaydı (giriş hariç)
    if page != "login" and st.session_state.get("participant_id"):
        _log_event("page_view")

    handler()


if __name__ == "__main__":
    main()
