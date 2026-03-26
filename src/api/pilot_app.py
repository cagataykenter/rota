"""Rota Pilot Uygulamasi — Mobil oncelikli Streamlit uygulamasi."""

from __future__ import annotations

import os
import uuid

import streamlit as st

_SUPABASE_CONFIGURED = bool(os.environ.get("SUPABASE_URL")) and bool(
    os.environ.get("SUPABASE_SERVICE_KEY")
)

st.set_page_config(
    page_title="Rota",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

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
# Ilerleme gostergesi
# ---------------------------------------------------------------------------

_STEP_LABELS = {
    1: "Giris", 2: "Anket", 3: "Profil",
    4: "Rota", 5: "GPS", 6: "Degerlendirme",
}

_PAGE_TO_STEP: dict[str, int] = {
    "login": 1, "welcome": 1, "survey": 2, "persona_result": 3,
    "bfi2xs_survey": 2, "bfi2xs_result": 3, "route_suggest": 4,
    "gps_tracking": 5, "post_survey": 6, "thank_you": 6,
}


def _show_progress(current_step: int, total_steps: int = 6) -> None:
    """Render a progress bar with step labels for mobile UX."""
    st.progress(current_step / total_steps)
    labels = " | ".join(
        f"**{_STEP_LABELS[i]}**" if i == current_step else _STEP_LABELS[i]
        for i in range(1, total_steps + 1)
    )
    st.caption(labels)


# ---------------------------------------------------------------------------
# Oturum durumu varsayilanlari
# ---------------------------------------------------------------------------

DEFAULTS = {
    "page": "login", "participant_id": None, "participant_code": None,
    "session_id": str(uuid.uuid4()), "ab_group": None, "persona": None,
    "archetype": None, "weights": None, "survey_complete": False,
    "gps_consent": False, "selected_route": None, "route_choice_id": None,
    "post_survey_complete": False, "survey_start_time": None,
    "bfi2xs_complete": False, "bfi2xs_ocean": None,
    "bfi2xs_persona": None, "bfi_survey_start_time": None,
}

for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ---------------------------------------------------------------------------
# Sayfa: Giris
# ---------------------------------------------------------------------------


def page_login() -> None:
    """Katilimci kodu giris sayfasi."""
    _show_progress(1)
    st.title("🧭 Rota")
    st.subheader("Katilimci Girisi")
    st.markdown("Arastirmaci tarafindan size verilen 6 haneli kodu girin.")

    code = st.text_input("Katilimci kodunuz:", max_chars=6, placeholder="ABC123")

    if st.button("Giris Yap", type="primary", use_container_width=True):
        if not _SUPABASE_CONFIGURED:
            st.error("Veritabani baglantisi yapilandirilmamis.")
            return
        if not code or len(code.strip()) < 4:
            st.error("Lutfen gecerli bir kod girin.")
            return

        participant = _lookup_participant(code.strip().upper())
        if participant is None:
            st.error("Katilimci kodu bulunamadi.")
            return

        st.session_state["participant_id"] = participant["id"]
        st.session_state["participant_code"] = participant["participant_code"]
        st.session_state["ab_group"] = participant["ab_group"]

        if participant.get("survey_complete"):
            _restore_persona(participant)
            _route_returning_participant(participant)
        else:
            st.session_state["page"] = "welcome"

        _log_event("session_start")
        st.rerun()


def _route_returning_participant(participant: dict) -> None:
    """Decide which page a returning participant should see."""
    all_done = (
        participant.get("survey_complete")
        and participant.get("bfi2xs_complete")
        and participant.get("post_survey_complete")
    )
    if all_done:
        created_at = participant.get("created_at", "")
        milestone = _check_retention_milestone(participant["id"], created_at)
        if milestone:
            _log_event("retention_visit", {"milestone": milestone})
        st.session_state["bfi2xs_complete"] = True
        st.session_state["post_survey_complete"] = True
        st.session_state["page"] = "returning_user"
    elif not st.session_state.get("bfi2xs_complete"):
        st.session_state["page"] = "bfi2xs_survey"
    else:
        st.session_state["page"] = "route_suggest"


def _lookup_participant(code: str) -> dict | None:
    """Supabase'de katilimci kodunu ara."""
    try:
        from src.api.supabase_client import lookup_participant
        return lookup_participant(code)
    except Exception:
        return None


def _restore_persona(participant: dict) -> None:
    """Daha once tamamlanmis katilimci kaydindaki kisiligi geri yukle."""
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
# Sayfa: Hos Geldiniz + KVKK
# ---------------------------------------------------------------------------


def page_welcome() -> None:
    """Hos geldiniz sayfasi — KVKK onayi icerur."""
    _show_progress(1)
    st.title("🧭 Rota")
    st.subheader("Akilli Kampus Navigasyon")
    st.markdown(
        "Bogazici Universitesi kampusunde kisisellestirilmis "
        "yuruyus rotasi onerisi.\n\n"
        "**Ne yapacaksiniz:**\n"
        "1. Kisa bir kisilik anketi (2 dk)\n"
        "2. Kisisel rota onerileri alin\n"
        "3. Kampuste deneyin"
    )

    st.divider()
    st.markdown("#### KVKK Aydinlatma Metni")
    st.markdown(
        "Bu calismaya katilarak:\n"
        "- Kisilik verilerinizin anonim olarak islenecegini\n"
        "- GPS verilerinizin 50m hassasiyetle yuvarlanacagini\n"
        "- Verilerinizin 6 ay sonra silinecegini\n"
        "- Istediginiz zaman verilerinizin silinmesini talep edebileceginizi\n\n"
        "kabul etmis olursunuz."
    )

    kvkk_consent = st.checkbox(
        "KVKK Aydinlatma Metnini okudum ve kabul ediyorum",
        key="kvkk_consent",
    )

    if st.button("Baslayalim", type="primary", use_container_width=True):
        if not kvkk_consent:
            st.error("Devam etmek icin KVKK metnini kabul etmeniz gerekiyor.")
            return
        st.session_state["page"] = "survey"
        _log_event("onboarding_complete")
        st.rerun()


# ---------------------------------------------------------------------------
# Oturum olay kaydi & retention
# ---------------------------------------------------------------------------


def _log_event(event_type: str, metadata: dict | None = None) -> None:
    """Oturum olayini Supabase'e kaydet (sessiz hata)."""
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


def _check_retention_milestone(
    participant_id: str, created_at: str,
) -> str | None:
    """Check if this visit is a D1, D3, D7, or D14 milestone."""
    from datetime import datetime

    try:
        created = datetime.fromisoformat(created_at)
        days = (datetime.now() - created).days
        milestones = {1: "D1", 3: "D3", 7: "D7", 14: "D14"}
        return milestones.get(days)
    except Exception:
        return None


def page_returning_user() -> None:
    """Tekrar gelen kullanici sayfasi — yeni rota onerisi al."""
    _show_progress(4)
    st.title("🧭 Rota")
    st.subheader("Tekrar Hos Geldiniz!")
    archetype = st.session_state.get("archetype", "")
    st.markdown(f"Profiliniz: **{archetype}**")

    if st.button("Yeni Rota Onerisi Al", type="primary", use_container_width=True):
        _log_event("retention_visit")
        st.session_state["page"] = "route_suggest"
        st.rerun()


# ---------------------------------------------------------------------------
# Yonlendirici
# ---------------------------------------------------------------------------

PAGES = {
    "login": page_login, "welcome": page_welcome,
    "survey": page_survey, "persona_result": page_persona_result,
    "bfi2xs_survey": page_bfi2xs_survey, "bfi2xs_result": page_bfi2xs_result,
    "route_suggest": page_route_suggest, "gps_tracking": page_gps_tracking,
    "post_survey": page_post_survey, "thank_you": page_thank_you,
    "returning_user": page_returning_user,
}


def main() -> None:
    page = st.session_state.get("page", "login")
    handler = PAGES.get(page, page_login)

    if page != "login" and st.session_state.get("participant_id"):
        _log_event("page_view")

    step = _PAGE_TO_STEP.get(page)
    if step and handler not in (page_login, page_welcome, page_returning_user):
        _show_progress(step)

    handler()


if __name__ == "__main__":
    main()
