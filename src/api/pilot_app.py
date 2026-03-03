"""Rota Pilot App — Mobile-first Streamlit application.

Combines: onboarding survey, persona display, route suggestion,
GPS tracking, A/B assignment, and post-study survey.

Run: streamlit run src/api/pilot_app.py --server.port 8501
"""

from __future__ import annotations

import hashlib
import uuid

import streamlit as st

# ---------------------------------------------------------------------------
# Page config — must be first Streamlit command
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Rota — Kampus Navigasyon",
    page_icon="compass",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Submodule imports (after set_page_config)
# ---------------------------------------------------------------------------

from src.api.pilot_routes import page_route_suggest  # noqa: E402
from src.api.pilot_survey import (  # noqa: E402
    page_persona_result,
    page_post_survey,
    page_survey,
    page_thank_you,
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
