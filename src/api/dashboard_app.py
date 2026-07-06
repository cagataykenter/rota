"""Streamlit simulation dashboard.

Displays campus map with agent positions and routes, real-time metrics,
and persona distribution. Development tool for simulation analysis.

Run: streamlit run src/api/dashboard_app.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pydeck as pdk
import streamlit as st

st.set_page_config(
    page_title="Rota — Simulation Dashboard",
    page_icon="🗺️",
    layout="wide",
)


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------


@st.cache_resource
def load_graph():
    """Load campus graph (cached)."""
    from src.core.graph import load_campus_graph

    path = Path("data/campus/bogazici_campus.graphml")
    if not path.exists():
        return None
    return load_campus_graph(path)


@st.cache_resource
def load_simulation_results():
    """Load latest simulation results from CSV."""
    results_dir = Path("simulation/output")
    if not results_dir.exists():
        return None

    csv_files = sorted(results_dir.glob("*.csv"), reverse=True)
    if not csv_files:
        return None

    import pandas as pd

    return pd.read_csv(csv_files[0])


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.title("Rota Simulation Dashboard")
st.markdown("Campus mobility simulation analysis for Bogazici University")

# ---------------------------------------------------------------------------
# Campus map
# ---------------------------------------------------------------------------

graph = load_graph()

if graph is not None:
    st.subheader("Campus Graph")

    # Extract node positions
    nodes_data = []
    for n, d in graph.nodes(data=True):
        nodes_data.append(
            {
                "lon": float(d["x"]),
                "lat": float(d["y"]),
                "node_id": n,
            }
        )

    # Extract edges as line segments
    edges_data = []
    for u, v, d in graph.edges(data=True):
        u_data = graph.nodes[u]
        v_data = graph.nodes[v]
        scenic = d.get("scenic_score", 0.3)
        edges_data.append(
            {
                "path": [
                    [float(u_data["x"]), float(u_data["y"])],
                    [float(v_data["x"]), float(v_data["y"])],
                ],
                "scenic": scenic,
                "color": [
                    int(50 + 200 * (1 - scenic)),  # R
                    int(50 + 200 * scenic),  # G
                    100,  # B
                    120,  # A
                ],
            }
        )

    # Map layers
    node_layer = pdk.Layer(
        "ScatterplotLayer",
        data=nodes_data,
        get_position=["lon", "lat"],
        get_radius=5,
        get_fill_color=[70, 130, 180, 200],
        pickable=True,
    )

    edge_layer = pdk.Layer(
        "PathLayer",
        data=edges_data,
        get_path="path",
        get_color="color",
        width_min_pixels=1,
        width_max_pixels=3,
        pickable=True,
    )

    # Center on Bogazici
    view = pdk.ViewState(
        latitude=41.0850,
        longitude=29.0500,
        zoom=14,
        pitch=30,
    )

    col1, col2 = st.columns([3, 1])

    with col1:
        st.pydeck_chart(
            pdk.Deck(
                layers=[edge_layer, node_layer],
                initial_view_state=view,
                map_style="mapbox://styles/mapbox/dark-v10",
            )
        )

    with col2:
        st.metric("Nodes", graph.number_of_nodes())
        st.metric("Edges", graph.number_of_edges())
        stairways = sum(1 for _, _, d in graph.edges(data=True) if d.get("is_steps"))
        st.metric("Stairways", stairways)
        total_len = sum(d.get("length", 0) for _, _, d in graph.edges(data=True))
        st.metric("Total Length", f"{total_len / 1000:.1f} km")

else:
    st.warning("Campus graph not found. Run `scripts/download_campus_graph.py` first.")

# ---------------------------------------------------------------------------
# Simulation results
# ---------------------------------------------------------------------------

st.divider()
st.subheader("Simulation Results")

results = load_simulation_results()

if results is not None:
    import plotly.express as px

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Runs", len(results))
    with col2:
        if "avg_alignment" in results.columns:
            st.metric(
                "Avg Alignment",
                f"{results['avg_alignment'].mean():.4f}",
            )
    with col3:
        if "avg_walk_time_s" in results.columns:
            st.metric(
                "Avg Walk Time",
                f"{results['avg_walk_time_s'].mean():.0f}s",
            )

    # Alignment distribution
    if "avg_alignment" in results.columns and "routing_mode" in results.columns:
        fig = px.box(
            results,
            x="routing_mode",
            y="avg_alignment",
            color="routing_mode",
            title="Alignment Score by Routing Mode",
        )
        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No simulation results found in simulation/output/")

# ---------------------------------------------------------------------------
# Persona distribution
# ---------------------------------------------------------------------------

st.divider()
st.subheader("Persona Archetype Distribution")

from src.core.classifier import DEFAULT_ARCHETYPES, PersonaClassifier  # noqa: E402
from src.core.persona import generate_synthetic_personas  # noqa: E402

n_sample = st.slider("Sample size", 100, 5000, 1000, 100)

personas = generate_synthetic_personas(n_sample, rng=np.random.default_rng(42))
clf = PersonaClassifier.default()
results_cls = clf.classify_batch(personas)
archetype_counts = {}
for r in results_cls:
    name = r.archetype.name
    archetype_counts[name] = archetype_counts.get(name, 0) + 1

col1, col2 = st.columns(2)
with col1:
    st.bar_chart(archetype_counts)
with col2:
    for arch in DEFAULT_ARCHETYPES:
        count = archetype_counts.get(arch.name, 0)
        pct = count / n_sample * 100
        st.write(f"**{arch.name_tr}** ({arch.name}): {count} ({pct:.1f}%)")
