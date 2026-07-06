"""Rota Pilot Uygulaması — Mobil öncelikli Streamlit uygulaması."""

from __future__ import annotations

import logging
import os
import uuid

import streamlit as st

logger = logging.getLogger(__name__)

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
from src.api.version import get_app_version  # noqa: E402

# ---------------------------------------------------------------------------
# İlerleme göstergesi
# ---------------------------------------------------------------------------

_STEP_LABELS = {
    1: "Giriş",
    2: "Anket",
    3: "Profil",
    4: "Rota",
    5: "GPS",
    6: "Değerlendirme",
}

_PAGE_TO_STEP: dict[str, int] = {
    "login": 1,
    "welcome": 1,
    "survey": 2,
    "persona_result": 3,
    "bfi2xs_survey": 2,
    "bfi2xs_result": 3,
    "route_suggest": 4,
    "gps_tracking": 5,
    "post_survey": 6,
    "thank_you": 6,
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
    _show_progress(1)
    st.title("🧭 Rota")
    st.subheader("Katılımcı Girişi")
    st.markdown("Araştırmacı tarafından size verilen 6 haneli kodu girin.")

    code = st.text_input("Katılımcı kodunuz:", max_chars=6, placeholder="ABC123")

    if st.button("Giriş Yap", type="primary", use_container_width=True):
        if not _SUPABASE_CONFIGURED:
            st.error("Veritabanı bağlantısı yapılandırılmamış.")
            return
        if not code or len(code.strip()) < 4:
            st.error("Lütfen geçerli bir kod girin.")
            return

        participant = _lookup_participant(code.strip().upper())
        if participant is None:
            st.error("Katılımcı kodu bulunamadı.")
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

    # --- Demo modu (yerel test için, Supabase gerektirmez) ---
    _DEMO_MODE = os.environ.get("ROTA_DEMO", "").lower() in ("1", "true", "yes")
    if _DEMO_MODE or not _SUPABASE_CONFIGURED:
        st.divider()
        st.caption("⚡ Demo Modu (veritabanı bağlantısı yok)")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Demo: Persona Grubu", use_container_width=True):
                _start_demo("persona")
        with col2:
            if st.button("Demo: Kontrol Grubu", use_container_width=True):
                _start_demo("control")


def _start_demo(ab_group: str) -> None:
    """Demo oturumu başlat (Supabase olmadan)."""
    st.session_state["participant_id"] = f"demo-{uuid.uuid4().hex[:8]}"
    st.session_state["participant_code"] = "DEMO"
    st.session_state["ab_group"] = ab_group
    st.session_state["page"] = "welcome"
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
    """Supabase'de katılımcı kodunu ara."""
    try:
        from src.api.supabase_client import lookup_participant

        return lookup_participant(code)
    except Exception as e:
        logger.warning("lookup_participant failed for code %s: %s", code, e)
        return None


def _restore_persona(participant: dict) -> None:
    """Daha önce tamamlanmış katılımcı kaydındaki kişiliği geri yükle."""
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
# Sayfa: Hoş Geldiniz + KVKK
# ---------------------------------------------------------------------------


def page_welcome() -> None:
    """Hoş geldiniz sayfası — KVKK onayı içerir."""
    _show_progress(1)
    st.title("🧭 Rota")
    st.subheader("Akıllı Kampüs Navigasyon")
    st.markdown(
        "Boğaziçi Üniversitesi kampüsünde kişiselleştirilmiş "
        "yürüyüş rotası önerisi.\n\n"
        "**Ne yapacaksınız:**\n"
        "1. Kısa bir kişilik anketi (2 dk)\n"
        "2. Kişisel rota önerileri alın\n"
        "3. Kampüste deneyin"
    )

    st.divider()
    st.markdown("#### KVKK Aydınlatma Metni")
    st.markdown(
        "Bu çalışmaya katılarak:\n"
        "- Kişilik verilerinizin anonim olarak işleneceğini\n"
        "- GPS verilerinizin 50m hassasiyetle yuvarlanacağını\n"
        "- Verilerinizin 6 ay sonra silineceğini\n"
        "- İstediğiniz zaman verilerinizin silinmesini talep edebileceğinizi\n\n"
        "kabul etmiş olursunuz."
    )

    kvkk_consent = st.checkbox(
        "KVKK Aydınlatma Metnini okudum ve kabul ediyorum",
        key="kvkk_consent",
    )

    if st.button("Başlayalım", type="primary", use_container_width=True):
        if not kvkk_consent:
            st.error("Devam etmek için KVKK metnini kabul etmeniz gerekiyor.")
            return
        st.session_state["page"] = "survey"
        _log_event("onboarding_complete")
        st.rerun()


# ---------------------------------------------------------------------------
# Oturum olay kaydi & retention
# ---------------------------------------------------------------------------


def _log_event(event_type: str, metadata: dict | None = None) -> None:
    """Persist a session event to Supabase. Logs failures (no user-facing toast)
    so we don't interrupt the participant if telemetry breaks."""
    pid = st.session_state.get("participant_id")
    sid = st.session_state.get("session_id")
    page = st.session_state.get("page", "")
    if not pid or not sid:
        return
    try:
        from src.api.supabase_client import log_session_event

        log_session_event(pid, sid, event_type, page, metadata)
    except Exception as e:
        logger.warning("log_session_event failed (%s): %s", event_type, e)


def _check_retention_milestone(
    participant_id: str,
    created_at: str,
) -> str | None:
    """Check if this visit is a D1, D3, D7, or D14 milestone."""
    from datetime import UTC, datetime

    try:
        created = datetime.fromisoformat(created_at)
        # Supabase returns tz-aware ISO strings; compare in UTC to avoid
        # naive-vs-aware TypeError that would crash every returning user.
        if created.tzinfo is None:
            created = created.replace(tzinfo=UTC)
        days = (datetime.now(UTC) - created).days
        milestones = {1: "D1", 3: "D3", 7: "D7", 14: "D14"}
        return milestones.get(days)
    except Exception as e:
        logger.warning("retention milestone check failed: %s", e)
        return None


def page_returning_user() -> None:
    """Tekrar gelen kullanıcı sayfası — yeni rota önerisi al."""
    _show_progress(4)
    st.title("🧭 Rota")
    st.subheader("Tekrar Hoş Geldiniz!")
    archetype = st.session_state.get("archetype", "")
    st.markdown(f"Profiliniz: **{archetype}**")

    if st.button("Yeni Rota Önerisi Al", type="primary", use_container_width=True):
        _log_event("retention_visit")
        st.session_state["page"] = "route_suggest"
        st.rerun()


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
    "returning_user": page_returning_user,
}


def _render_version_footer() -> None:
    """Show a small build identifier so participant bug reports are
    pinnable to a specific deploy.
    """
    version = get_app_version()
    st.caption(
        f"<div style='text-align:center; opacity:0.5; font-size:11px; "
        f"margin-top:24px;'>Rota · build {version}</div>",
        unsafe_allow_html=True,
    )


def main() -> None:
    page = st.session_state.get("page", "login")
    handler = PAGES.get(page, page_login)

    if page != "login" and st.session_state.get("participant_id"):
        _log_event("page_view")

    step = _PAGE_TO_STEP.get(page)
    if step and handler not in (page_login, page_welcome, page_returning_user):
        _show_progress(step)

    handler()
    _render_version_footer()


if __name__ == "__main__":
    main()
