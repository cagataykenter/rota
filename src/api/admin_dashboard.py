"""Admin Dashboard — Real-time field study analytics from Supabase.

Displays live participant, survey, route, GPS, and post-study data.

Run: streamlit run src/api/admin_dashboard.py
"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

from src.api.supabase_admin import (
    get_admin_gps_data,
    get_admin_overview,
    get_admin_post_survey_data,
    get_admin_route_data,
    get_admin_survey_data,
)

st.set_page_config(
    page_title="Rota Admin — Saha Çalışması",
    page_icon="chart_with_upwards_trend",
    layout="wide",
)

# Turkish norms for OCEAN (0-1 scale, from Atak 2013 TIPI-TR)
_TURKISH_NORMS: dict[str, float] = {
    "openness": 0.68,
    "conscientiousness": 0.66,
    "extraversion": 0.56,
    "agreeableness": 0.60,
    "neuroticism": 0.48,
    "sensation_seeking": 0.52,
}
_TRAIT_LABELS: dict[str, str] = {
    "openness": "Openness",
    "conscientiousness": "Conscientiousness",
    "extraversion": "Extraversion",
    "agreeableness": "Agreeableness",
    "neuroticism": "Neuroticism",
    "sensation_seeking": "Sensation Seeking",
}
_NO_DATA = "Henüz veri yok."


# ---------------------------------------------------------------------------
# Auth gate
# ---------------------------------------------------------------------------


def _check_auth() -> bool:
    admin_pw = os.environ.get("ADMIN_PASSWORD", "")
    if not admin_pw:
        st.warning("ADMIN_PASSWORD ortam değişkeni tanımlanmamış.")
        return False
    entered = st.sidebar.text_input("Admin Şifre", type="password")
    if not entered:
        st.info("Devam etmek için admin şifresini giriniz.")
        return False
    if entered != admin_pw:
        st.error("Yanlış şifre.")
        return False
    return True


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------


def page_overview() -> None:
    """Page 1: Overview metrics."""
    st.title("Genel Bakış")
    overview = get_admin_overview()
    total = overview["total"]

    if total == 0:
        st.info(_NO_DATA)
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Participants", total)
    c2.metric("Survey Completion", f"{overview['survey_rate']:.0%}")
    c3.metric("Post-Survey Done", overview["post_done"])
    c4.metric("GPS Consented", overview["gps_consented"])

    st.divider()
    st.subheader("A/B Group Balance")
    ab_df = pd.DataFrame(
        {
            "Group": ["Persona", "Control"],
            "Count": [overview["persona_count"], overview["control_count"]],
        }
    )
    st.bar_chart(ab_df.set_index("Group"))

    archetypes = overview["archetypes"]
    if archetypes:
        st.subheader("Archetype Distribution")
        arch_df = pd.DataFrame(
            list(archetypes.items()),
            columns=["Archetype", "Count"],
        )
        st.bar_chart(arch_df.set_index("Archetype"))


def page_survey() -> None:
    """Page 2: Survey trait analysis."""
    st.title("Anket Sonuçları")
    rows = get_admin_survey_data()
    completed = [r for r in rows if r.get("survey_complete")]

    if not completed:
        st.info(_NO_DATA)
        return

    trait_keys = list(_TRAIT_LABELS.keys())
    df = pd.DataFrame(completed)

    st.subheader("Mean Trait Scores")
    means = {_TRAIT_LABELS[k]: df[k].mean() for k in trait_keys if k in df}
    norms = {_TRAIT_LABELS[k]: _TURKISH_NORMS[k] for k in trait_keys}

    comp_df = pd.DataFrame(
        {
            "Sample Mean": means,
            "Turkish Norm": norms,
        }
    )
    st.bar_chart(comp_df)
    st.caption(f"n = {len(completed)} participants with completed surveys.")

    st.subheader("Trait Distributions")
    cols = st.columns(3)
    for i, k in enumerate(trait_keys):
        if k not in df.columns:
            continue
        with cols[i % 3]:
            st.caption(_TRAIT_LABELS[k])
            hist_df = pd.DataFrame({_TRAIT_LABELS[k]: df[k].dropna()})
            st.bar_chart(
                hist_df.value_counts(bins=10).sort_index(),
            )


def page_routes() -> None:
    """Page 3: Route activity."""
    st.title("Rota Aktivitesi")
    rows = get_admin_route_data()

    if not rows:
        st.info(_NO_DATA)
        return

    df = pd.DataFrame(rows)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Route Choices", len(df))
    persona_df = df[df["routing_mode"] == "persona"]
    baseline_df = df[df["routing_mode"] == "baseline"]
    p_align = persona_df["alignment_score"].mean() if len(persona_df) else 0
    b_align = baseline_df["alignment_score"].mean() if len(baseline_df) else 0
    c2.metric("Persona Avg Alignment", f"{p_align:.4f}")
    c3.metric("Baseline Avg Alignment", f"{b_align:.4f}")

    st.divider()
    st.subheader("Most Popular O-D Pairs")
    df["od_pair"] = df["origin_name"].fillna("?") + " -> " + df["destination_name"].fillna("?")
    od_counts = df["od_pair"].value_counts().head(10)
    st.bar_chart(od_counts)

    st.subheader("Alignment Score by Group")
    if "alignment_score" in df.columns:
        group_align = df.groupby("routing_mode")["alignment_score"].mean()
        st.bar_chart(group_align)


def page_gps() -> None:
    """Page 4: GPS & compliance."""
    st.title("GPS & Uyum")
    rows = get_admin_gps_data()

    if not rows:
        st.info(_NO_DATA)
        return

    df = pd.DataFrame(rows)
    overview = get_admin_overview()

    c1, c2, c3 = st.columns(3)
    c1.metric("GPS Traces Collected", len(df))
    avg_dev = df["deviation_score"].mean() if "deviation_score" in df else 0
    c2.metric("Avg Deviation Score", f"{avg_dev:.3f}")
    total = overview["total"] or 1
    consent_rate = overview["gps_consented"] / total
    c3.metric("GPS Consent Rate", f"{consent_rate:.0%}")

    st.divider()
    if "deviation_score" in df.columns:
        st.subheader("Deviation Score Distribution")
        dev_hist = pd.DataFrame({"Deviation": df["deviation_score"].dropna()})
        st.bar_chart(dev_hist.value_counts(bins=10).sort_index())

    if "total_distance_m" in df.columns:
        st.subheader("Trace Distance Distribution (m)")
        dist_hist = pd.DataFrame({"Distance": df["total_distance_m"].dropna()})
        st.bar_chart(dist_hist.value_counts(bins=10).sort_index())


def page_post_study() -> None:
    """Page 5: Post-study survey results."""
    st.title("Çalışma Sonrası Anket")
    rows = get_admin_post_survey_data()

    if not rows:
        st.info(_NO_DATA)
        return

    df = pd.DataFrame(rows)
    c1, c2, c3 = st.columns(3)
    c1.metric("Responses", len(df))
    c2.metric("Mean SUS Score", f"{df['sus_score'].mean():.1f}")
    c3.metric("Mean Satisfaction", f"{df['custom_mean'].mean():.2f}")

    st.divider()
    st.subheader("SUS Score Distribution")
    sus_hist = pd.DataFrame({"SUS": df["sus_score"].dropna()})
    st.bar_chart(sus_hist.value_counts(bins=10).sort_index())

    st.subheader("NPS Breakdown")
    nps = df["nps_score"].dropna()
    promoters = int((nps >= 9).sum())
    passives = int(((nps >= 7) & (nps < 9)).sum())
    detractors = int((nps < 7).sum())
    nps_df = pd.DataFrame(
        {
            "Category": ["Promoter (9-10)", "Passive (7-8)", "Detractor (0-6)"],
            "Count": [promoters, passives, detractors],
        }
    )
    st.bar_chart(nps_df.set_index("Category"))

    total_nps = len(nps) or 1
    nps_score = ((promoters - detractors) / total_nps) * 100
    st.metric("Net Promoter Score", f"{nps_score:+.0f}")


# ---------------------------------------------------------------------------
# Sidebar + router
# ---------------------------------------------------------------------------

st.sidebar.title("Rota Admin Panel")

if not _check_auth():
    st.stop()

page = st.sidebar.radio(
    "Sayfa",
    [
        "Genel Bakış",
        "Anket Sonuçları",
        "Rota Aktivitesi",
        "GPS & Uyum",
        "Çalışma Sonrası",
    ],
)

_PAGES: dict[str, object] = {
    "Genel Bakış": page_overview,
    "Anket Sonuçları": page_survey,
    "Rota Aktivitesi": page_routes,
    "GPS & Uyum": page_gps,
    "Çalışma Sonrası": page_post_study,
}

handler = _PAGES.get(page, page_overview)
handler()
