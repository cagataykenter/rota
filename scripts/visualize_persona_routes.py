#!/usr/bin/env python3
"""Thesis Figure: Persona-dependent route comparison.

Shows how different personality profiles produce different optimal routes
on the same campus graph between the same origin/destination pair.

Generates:
  - analysis/figures/persona_route_comparison.png (3-panel route map)
  - analysis/figures/persona_weight_profiles.png  (weight radar chart)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import osmnx as ox

from src.core.persona import PersonaProfile, derive_weights
from src.routing.pathfinding import (
    compute_graph_stats,
    find_shortest_path,
)

# --- Personas ---

PERSONAS = {
    "Anxious\n(High N, High C)": PersonaProfile(
        openness=0.2,
        conscientiousness=0.8,
        extraversion=0.3,
        agreeableness=0.5,
        neuroticism=0.9,
        sensation_seeking=0.2,
    ),
    "Adventurous\n(High O, High SS)": PersonaProfile(
        openness=0.9,
        conscientiousness=0.3,
        extraversion=0.8,
        agreeableness=0.6,
        neuroticism=0.1,
        sensation_seeking=0.8,
    ),
    "Eco-Conscious\n(High A, Mid C)": PersonaProfile(
        openness=0.6,
        conscientiousness=0.6,
        extraversion=0.5,
        agreeableness=0.9,
        neuroticism=0.3,
        sensation_seeking=0.4,
    ),
}

PERSONA_COLORS = ["#e74c3c", "#2ecc71", "#3498db"]

WEIGHT_LABELS = [
    "Time",
    "Scenic",
    "Elevation",
    "Reliability",
    "Carbon",
    "Crowding",
    "Weather",
    "Lighting",
]

# Sub-campus label positions
CAMPUS_LABELS = {
    "South Campus": (29.0510, 41.0834),
    "North Campus": (29.0443, 41.0869),
    "Hisar": (29.0510, 41.0890),
    "Uçaksavar": (29.0401, 41.0854),
}


def _find_good_od_pair(G: nx.MultiDiGraph) -> tuple[int, int]:
    """Find an origin-destination pair where personas produce diverse routes.

    Searches the largest connected component for node pairs where
    anxious vs adventurous personas choose different paths.
    """
    largest_cc = max(nx.weakly_connected_components(G), key=len)
    subgraph = G.subgraph(largest_cc)

    from src.routing.pathfinding import compute_graph_stats as _cgs

    stats = _cgs(subgraph)
    anxious = PersonaProfile(0.2, 0.8, 0.3, 0.5, 0.9, 0.2)
    adventurous = PersonaProfile(0.9, 0.3, 0.8, 0.6, 0.1, 0.8)

    nodes_by_lat = sorted(
        [(n, float(d["x"]), float(d["y"])) for n, d in subgraph.nodes(data=True)],
        key=lambda x: x[2],
    )

    best_pair = None
    best_diversity = 1.0  # lower overlap = better

    for i in range(0, len(nodes_by_lat), 20):
        for j in range(i + 10, min(i + 60, len(nodes_by_lat)), 8):
            n1, n2 = nodes_by_lat[i][0], nodes_by_lat[j][0]
            r1 = find_shortest_path(subgraph, n1, n2, anxious, graph_stats=stats)
            r2 = find_shortest_path(subgraph, n1, n2, adventurous, graph_stats=stats)
            if r1 and r2 and len(r1.path) >= 6:
                overlap = len(set(r1.path) & set(r2.path)) / max(len(r1.path), len(r2.path))
                if overlap < best_diversity:
                    best_diversity = overlap
                    best_pair = (n1, n2)

    if best_pair:
        print(f"  Best O/D pair: {best_pair[0]} → {best_pair[1]} (overlap={best_diversity:.2f})")
        return best_pair

    # Fallback: just pick distant nodes
    return nodes_by_lat[0][0], nodes_by_lat[-1][0]


def main() -> None:
    # --- Load graph ---
    graphml_path = Path("data/campus/campus_graph.graphml")
    if not graphml_path.exists():
        print("Run download_campus_graph.py first!")
        return

    G = ox.load_graphml(str(graphml_path))
    print(f"Loaded: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # Add annotations that may be missing from GraphML load
    from src.core.edge_annotations import (
        annotate_crowding_level,
        annotate_safety_lighting,
        annotate_surface_types,
        annotate_weather_exposure,
        compute_scenic_scores,
    )
    from src.core.graph import add_grade_impedance

    G = annotate_surface_types(G)
    G = compute_scenic_scores(G)
    G = annotate_crowding_level(G)
    G = annotate_weather_exposure(G)
    G = annotate_safety_lighting(G)
    G = add_grade_impedance(G)

    stats = compute_graph_stats(G)
    origin, dest = _find_good_od_pair(G)
    print(f"Route: {origin} → {dest}")

    # --- Compute routes ---
    routes = {}
    for name, persona in PERSONAS.items():
        result = find_shortest_path(G, origin, dest, persona, graph_stats=stats)
        if result is None:
            print(f"  No path for {name}!")
            continue
        routes[name] = result
        print(
            f"  {name.split(chr(10))[0]:15s}: {len(result.path):3d} nodes, "
            f"{result.total_length_m:.0f}m, {result.total_walk_time_s:.0f}s, "
            f"cost={result.persona_cost:.3f}"
        )

    if len(routes) < 2:
        print("Not enough routes found — try different O/D pair")
        return

    pos = {n: (float(d["x"]), float(d["y"])) for n, d in G.nodes(data=True)}

    # =================================================================
    # FIGURE 1: Three-panel route comparison
    # =================================================================
    fig, axes = plt.subplots(1, 3, figsize=(24, 10))
    fig.patch.set_facecolor("white")

    all_edges = list(G.edges())

    for ax, (name, color) in zip(
        axes, zip(routes.keys(), PERSONA_COLORS, strict=False), strict=False
    ):
        result = routes[name]
        ax.set_facecolor("#f8f8f8")

        # Draw all edges faintly
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=all_edges,
            edge_color="#d0d0d0",
            width=0.4,
            alpha=0.3,
            arrows=False,
            ax=ax,
        )

        # Draw route edges
        route_edges = list(zip(result.path[:-1], result.path[1:], strict=False))
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=route_edges,
            edge_color=color,
            width=3.5,
            alpha=0.9,
            arrows=True,
            arrowsize=8,
            ax=ax,
        )

        # Origin and destination markers
        ox_pos, oy_pos = pos[origin]
        dx_pos, dy_pos = pos[dest]
        ax.plot(ox_pos, oy_pos, "o", color="#2c3e50", markersize=12, zorder=5)
        ax.plot(dx_pos, dy_pos, "s", color="#2c3e50", markersize=12, zorder=5)
        ax.annotate(
            "O",
            (ox_pos, oy_pos),
            fontsize=8,
            fontweight="bold",
            color="white",
            ha="center",
            va="center",
            zorder=6,
        )
        ax.annotate(
            "D",
            (dx_pos, dy_pos),
            fontsize=8,
            fontweight="bold",
            color="white",
            ha="center",
            va="center",
            zorder=6,
        )

        # Panel title with route stats
        title_lines = [
            name,
            f"{result.total_length_m:.0f}m · {result.total_walk_time_s:.0f}s · "
            f"cost={result.persona_cost:.3f}",
        ]
        ax.set_title("\n".join(title_lines), fontsize=12, fontweight="bold", color=color, pad=10)

        # Campus labels
        for campus, (lon, lat) in CAMPUS_LABELS.items():
            ax.annotate(campus, (lon, lat), fontsize=7, ha="center", color="#666", alpha=0.7)

        ax.set_xlabel("Longitude", fontsize=8, color="#888")
        ax.set_ylabel("Latitude", fontsize=8, color="#888")
        ax.ticklabel_format(useOffset=False)
        ax.tick_params(labelsize=7, colors="#888")

    fig.suptitle(
        "Persona-Dependent Route Optimization — Boğaziçi University",
        fontsize=16,
        fontweight="bold",
        y=1.02,
    )

    plt.tight_layout()
    out1 = Path("analysis/figures/persona_route_comparison.png")
    out1.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(out1), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"\nSaved: {out1}")
    plt.close()

    # =================================================================
    # FIGURE 2: Weight radar chart
    # =================================================================
    fig2, axes2 = plt.subplots(1, 3, figsize=(18, 6), subplot_kw={"polar": True})
    fig2.patch.set_facecolor("white")

    angles = np.linspace(0, 2 * np.pi, len(WEIGHT_LABELS), endpoint=False).tolist()
    angles += angles[:1]  # close the polygon

    for ax, (name, color) in zip(
        axes2, zip(PERSONAS.keys(), PERSONA_COLORS, strict=False), strict=False
    ):
        persona = PERSONAS[name]
        weights = derive_weights(persona)
        values = list(weights.as_array())
        values += values[:1]  # close

        ax.fill(angles, values, color=color, alpha=0.25)
        ax.plot(angles, values, color=color, linewidth=2, marker="o", markersize=5)

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(WEIGHT_LABELS, fontsize=8)
        ax.set_ylim(0, max(0.3, max(values) * 1.1))
        ax.set_title(name, fontsize=11, fontweight="bold", color=color, pad=20)

        # Add weight values as annotations
        for angle, val, _label in zip(angles[:-1], values[:-1], WEIGHT_LABELS, strict=False):
            ax.annotate(
                f"{val:.2f}",
                xy=(angle, val),
                fontsize=7,
                ha="center",
                va="bottom",
                color=color,
                fontweight="bold",
            )

    fig2.suptitle(
        "MNL-Derived Weight Profiles by Persona Type",
        fontsize=14,
        fontweight="bold",
        y=1.05,
    )

    plt.tight_layout()
    out2 = Path("analysis/figures/persona_weight_profiles.png")
    plt.savefig(str(out2), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Saved: {out2}")
    plt.close()

    # =================================================================
    # FIGURE 3: γ matrix heatmap
    # =================================================================
    from src.core.persona import DEFAULT_CONFIG

    fig3, ax3 = plt.subplots(1, 1, figsize=(10, 7))
    fig3.patch.set_facecolor("white")

    gamma = DEFAULT_CONFIG.gamma
    trait_labels = ["O", "C", "E", "A", "N", "SS"]

    im = ax3.imshow(gamma, cmap="RdBu_r", aspect="auto", vmin=-0.35, vmax=0.35)

    ax3.set_xticks(range(len(trait_labels)))
    ax3.set_xticklabels(trait_labels, fontsize=11, fontweight="bold")
    ax3.set_yticks(range(len(WEIGHT_LABELS)))
    ax3.set_yticklabels(WEIGHT_LABELS, fontsize=10)

    ax3.set_xlabel("Personality Trait", fontsize=12, fontweight="bold")
    ax3.set_ylabel("Route Attribute Weight", fontsize=12, fontweight="bold")
    ax3.set_title(
        "γ Coefficient Matrix — Personality × Route Attribute Interactions\n"
        "(Phase 1: Literature-Based Hypotheses)",
        fontsize=13,
        fontweight="bold",
        pad=15,
    )

    # Annotate cells
    for i in range(gamma.shape[0]):
        for j in range(gamma.shape[1]):
            val = gamma[i, j]
            if abs(val) > 0.001:
                text_color = "white" if abs(val) > 0.2 else "black"
                ax3.text(
                    j,
                    i,
                    f"{val:+.2f}",
                    ha="center",
                    va="center",
                    fontsize=10,
                    fontweight="bold",
                    color=text_color,
                )

    cbar = plt.colorbar(im, ax=ax3, shrink=0.8, label="γ coefficient")
    cbar.ax.tick_params(labelsize=9)

    plt.tight_layout()
    out3 = Path("analysis/figures/gamma_matrix_heatmap.png")
    plt.savefig(str(out3), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"Saved: {out3}")
    plt.close()

    print("\nAll thesis figures generated!")


if __name__ == "__main__":
    main()
