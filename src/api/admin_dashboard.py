"""Institutional Admin Dashboard — Campus mobility analytics.

Displays simulation data for campus administrators:
- Live congestion heatmap
- Shuttle utilization
- Event mobility planner
- Persona distribution (anonymized)

Run: streamlit run src/api/admin_dashboard.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Rota Admin — Kampus Mobilite",
    page_icon="chart_with_upwards_trend",
    layout="wide",
)

DATA_DIR = Path("simulation/output")
FIGURES_DIR = Path("analysis/figures")


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

@st.cache_data
def load_simulation_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load simulation results."""
    summaries = pd.read_csv(DATA_DIR / "run_summaries.csv")
    agents = pd.read_csv(DATA_DIR / "agent_results.csv")
    return summaries, agents


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

st.sidebar.title("Rota Admin Panel")
page = st.sidebar.radio("Sayfa", [
    "Genel Bakis",
    "Yogunluk Analizi",
    "Filo Kullanimi",
    "Etkinlik Planlama",
    "Persona Dagilimi",
])


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def page_overview() -> None:
    st.title("Kampus Mobilite Genel Bakis")

    summaries, agents = load_simulation_data()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Toplam Simülasyon", len(summaries))
    col2.metric("Toplam Ajan", f"{len(agents):,}")
    col3.metric("Ort. Yürüme Süresi", f"{summaries['avg_walk_time_s'].mean():.0f} s")
    col4.metric("Ort. Uyum Skoru", f"{summaries['avg_alignment'].mean():.4f}")

    st.divider()

    # Comparison chart
    st.subheader("Baseline vs Persona Karsilastirmasi")
    baseline = summaries[summaries["condition"] == "baseline"]
    persona = summaries[summaries["condition"] == "persona"]

    chart_data = pd.DataFrame({
        "Baseline Uyum": baseline["avg_alignment"].values,
        "Persona Uyum": persona["avg_alignment"].values,
    })
    st.line_chart(chart_data)


def page_congestion() -> None:
    st.title("Yogunluk Analizi")

    st.markdown("""
    Kampüs yogunluk haritasi simülasyon verilerine dayanmaktadir.
    Gercek zamanli GPS verileri pilot calisma sirasinda eklenecektir.
    """)

    # Simulated congestion by zone
    zones = [
        "Güney Giris", "Kuzey Giris", "Kütüphane", "Mühendislik",
        "Fen-Edebiyat", "Sosyal Bilimler", "Yurt", "Yemekhane",
        "Spor", "Otopark",
    ]

    rng = np.random.default_rng(42)
    hours = list(range(8, 19))

    congestion = pd.DataFrame(
        rng.uniform(0.1, 0.9, size=(len(hours), len(zones))),
        index=[f"{h}:00" for h in hours],
        columns=zones,
    )
    # Peak hours
    for z in ["Mühendislik", "Kütüphane", "Yemekhane"]:
        congestion.loc["09:00", z] = min(congestion.loc["09:00", z] + 0.3, 1.0)
        congestion.loc["12:00", z] = min(congestion.loc["12:00", z] + 0.4, 1.0)

    st.subheader("Saatlik Yogunluk Isisi Haritasi")
    st.dataframe(
        congestion.style.background_gradient(cmap="RdYlGn_r", vmin=0, vmax=1),
        use_container_width=True,
    )


def page_fleet() -> None:
    st.title("Filo Kullanim Analizi")

    st.markdown("30 scooter + 5 shuttle filo verileri (simülasyon).")

    rng = np.random.default_rng(42)
    hours = list(range(8, 19))

    # Fleet utilization
    scooter_util = 0.3 + 0.4 * np.sin(np.linspace(0, np.pi, len(hours))) + rng.uniform(-0.05, 0.05, len(hours))
    shuttle_util = 0.5 + 0.3 * np.sin(np.linspace(0, np.pi, len(hours))) + rng.uniform(-0.05, 0.05, len(hours))

    util_data = pd.DataFrame({
        "Saat": [f"{h}:00" for h in hours],
        "Scooter": np.clip(scooter_util, 0, 1),
        "Shuttle": np.clip(shuttle_util, 0, 1),
    }).set_index("Saat")

    st.subheader("Filo Kullanim Orani (Saatlik)")
    st.bar_chart(util_data)

    col1, col2 = st.columns(2)
    col1.metric("Ort. Scooter Kullanim", f"{scooter_util.mean():.0%}")
    col2.metric("Ort. Shuttle Kullanim", f"{shuttle_util.mean():.0%}")


def page_event_planner() -> None:
    st.title("Etkinlik Mobilite Planlama")

    st.markdown("Planlanan etkinlikler icin kampüs mobilite etkisi tahmini.")

    event_name = st.text_input("Etkinlik Adi", "Bahar Senligi")
    event_zone = st.selectbox("Konum", [
        "Güney Kampüs", "Kuzey Kampüs", "Spor Kompleksi", "Albert Long Hall",
    ])
    expected = st.number_input("Beklenen Katilimci", min_value=50, max_value=5000, value=500, step=50)
    start_hour = st.slider("Baslangic Saati", 8, 20, 14)

    if st.button("Etki Analizi", type="primary"):
        # Simplified impact estimation
        peak_load = expected / 200  # capacity ratio
        extra_transit_time = expected * 2.5  # seconds of cumulative extra walk

        col1, col2, col3 = st.columns(3)
        col1.metric("Pik Yogunluk", f"{peak_load:.1f}x")
        col2.metric("Ek Toplam Seyahat", f"{extra_transit_time / 3600:.1f} saat")
        col3.metric("Filo Ihtiyaci", f"+{max(0, expected // 100 - 3)} arac")

        if peak_load > 2:
            st.warning("Yüksek yogunluk bekleniyor. Ek shuttle hizmeti önerilir.")
        else:
            st.success("Mevcut filo kapasitesi yeterli.")


def page_persona_dist() -> None:
    st.title("Persona Dagilimi (Anonim)")

    _, agents = load_simulation_data()

    # Use persona condition, run 0
    sub = agents[(agents["condition"] == "persona") & (agents["run_id"] == 0)]

    trait_cols = ["persona_o", "persona_c", "persona_e", "persona_a", "persona_n", "persona_ss"]
    trait_labels = ["Açiklik", "Sorumluluk", "Disadönüklük", "Uyumluluk", "Nevrotiklik", "Heyecan A."]

    st.subheader("Ortalama Kisilik Profili (2,000 ajan)")
    means = sub[trait_cols].mean()
    chart_data = pd.DataFrame({"Özellik": trait_labels, "Ortalama": means.values})
    st.bar_chart(chart_data.set_index("Özellik"))

    st.subheader("Özellik Dagilimlari")
    for col, label in zip(trait_cols, trait_labels):
        st.caption(label)
        st.bar_chart(pd.DataFrame({"value": sub[col]}).value_counts(bins=20).sort_index())


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

PAGES = {
    "Genel Bakis": page_overview,
    "Yogunluk Analizi": page_congestion,
    "Filo Kullanimi": page_fleet,
    "Etkinlik Planlama": page_event_planner,
    "Persona Dagilimi": page_persona_dist,
}

handler = PAGES.get(page, page_overview)
handler()
