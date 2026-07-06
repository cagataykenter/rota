#!/usr/bin/env python3
"""Visualize the Bogazici University campus graph."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import networkx as nx
import osmnx as ox


def main() -> None:
    graphml_path = Path("data/campus/campus_graph.graphml")
    if not graphml_path.exists():
        print("Run download_campus_graph.py first!")
        return

    G = ox.load_graphml(str(graphml_path))
    print(f"Loaded graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # --- Figure 1: Full campus graph colored by highway type ---
    _fig, axes = plt.subplots(1, 2, figsize=(20, 12))

    # Color map for highway types
    highway_colors = {
        "footway": "#2ecc71",  # green
        "steps": "#e74c3c",  # red
        "path": "#27ae60",  # dark green
        "pedestrian": "#16a085",  # teal
        "residential": "#95a5a6",  # gray
        "service": "#bdc3c7",  # light gray
        "tertiary": "#f39c12",  # orange
        "secondary": "#e67e22",  # dark orange
        "primary": "#d35400",  # burnt orange
        "primary_link": "#d35400",
        "secondary_link": "#e67e22",
        "living_street": "#3498db",  # blue
        "unclassified": "#7f8c8d",  # dark gray
    }

    # Extract edge colors
    edge_colors = []
    edge_widths = []
    for _u, _v, data in G.edges(data=True):
        hw = data.get("highway", "unknown")
        if isinstance(hw, list):
            hw = hw[0] if hw else "unknown"
        color = highway_colors.get(hw, "#cccccc")
        edge_colors.append(color)

        # Width by type
        if hw in ("footway", "path", "pedestrian"):
            edge_widths.append(1.5)
        elif hw == "steps":
            edge_widths.append(2.5)
        elif hw in ("primary", "secondary", "primary_link", "secondary_link"):
            edge_widths.append(1.0)
        else:
            edge_widths.append(0.8)

    ax1 = axes[0]
    ax1.set_title(
        "Boğaziçi University — Campus Graph by Highway Type", fontsize=14, fontweight="bold"
    )

    # Get node positions
    pos = {node: (data["x"], data["y"]) for node, data in G.nodes(data=True)}

    # Draw edges
    edge_list = list(G.edges())
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=edge_list,
        edge_color=edge_colors,
        width=edge_widths,
        alpha=0.7,
        arrows=False,
        ax=ax1,
    )

    # Draw nodes (small)
    nx.draw_networkx_nodes(G, pos, node_size=3, node_color="#2c3e50", alpha=0.5, ax=ax1)

    # Legend
    legend_elements = []
    for hw_type, color in [
        ("footway", "#2ecc71"),
        ("steps (stairs)", "#e74c3c"),
        ("path", "#27ae60"),
        ("residential", "#95a5a6"),
        ("service", "#bdc3c7"),
        ("tertiary/secondary", "#f39c12"),
        ("primary", "#d35400"),
        ("living_street", "#3498db"),
    ]:
        legend_elements.append(plt.Line2D([0], [0], color=color, linewidth=2, label=hw_type))

    ax1.legend(handles=legend_elements, loc="lower left", fontsize=8, framealpha=0.9)
    ax1.set_xlabel("Longitude")
    ax1.set_ylabel("Latitude")
    ax1.ticklabel_format(useOffset=False)
    ax1.tick_params(labelsize=8)

    # Sub-campus labels
    campuses = {
        "South Campus\n(Güney)": (29.0510, 41.0834),
        "North Campus\n(Kuzey)": (29.0443, 41.0869),
        "Hisar Campus": (29.0510, 41.0890),
        "Uçaksavar": (29.0401, 41.0854),
    }
    for name, (lon, lat) in campuses.items():
        ax1.annotate(
            name,
            xy=(lon, lat),
            fontsize=8,
            fontweight="bold",
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.8},
        )

    # --- Figure 2: Steps/stairs highlighted ---
    ax2 = axes[1]
    ax2.set_title(
        "Boğaziçi University — Stairways & Pedestrian Paths", fontsize=14, fontweight="bold"
    )

    # Draw all edges faintly
    nx.draw_networkx_edges(
        G, pos, edgelist=edge_list, edge_color="#e0e0e0", width=0.5, alpha=0.3, arrows=False, ax=ax2
    )

    # Highlight steps and footways
    steps_edges = []
    footway_edges = []
    for u, v, data in G.edges(data=True):
        hw = data.get("highway", "")
        if isinstance(hw, list):
            hw = hw[0] if hw else ""
        if hw == "steps":
            steps_edges.append((u, v))
        elif hw in ("footway", "path", "pedestrian"):
            footway_edges.append((u, v))

    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=footway_edges,
        edge_color="#2ecc71",
        width=1.5,
        alpha=0.7,
        arrows=False,
        ax=ax2,
    )
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=steps_edges,
        edge_color="#e74c3c",
        width=3.0,
        alpha=0.9,
        arrows=False,
        ax=ax2,
    )

    nx.draw_networkx_nodes(G, pos, node_size=2, node_color="#2c3e50", alpha=0.3, ax=ax2)

    legend2 = [
        plt.Line2D(
            [0], [0], color="#e74c3c", linewidth=3, label=f"Steps/stairs ({len(steps_edges)} edges)"
        ),
        plt.Line2D(
            [0],
            [0],
            color="#2ecc71",
            linewidth=1.5,
            label=f"Footways/paths ({len(footway_edges)} edges)",
        ),
        plt.Line2D([0], [0], color="#e0e0e0", linewidth=0.5, label="Other roads"),
    ]
    ax2.legend(handles=legend2, loc="lower left", fontsize=8, framealpha=0.9)
    ax2.set_xlabel("Longitude")
    ax2.set_ylabel("Latitude")
    ax2.ticklabel_format(useOffset=False)
    ax2.tick_params(labelsize=8)

    for name, (lon, lat) in campuses.items():
        ax2.annotate(
            name,
            xy=(lon, lat),
            fontsize=8,
            fontweight="bold",
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.8},
        )

    plt.tight_layout()

    output_path = Path("analysis/figures/campus_graph_overview.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(output_path), dpi=200, bbox_inches="tight", facecolor="white")
    print(f"Saved to {output_path}")
    plt.close()

    # --- Figure 3: Edge scenic scores ---
    _fig2, ax3 = plt.subplots(1, 1, figsize=(12, 10))
    ax3.set_title("Boğaziçi University — Edge Scenic Scores", fontsize=14, fontweight="bold")

    scenic_colors = []
    scenic_widths = []
    cmap = plt.cm.RdYlGn
    for _u, _v, data in G.edges(data=True):
        scenic = float(data.get("scenic_score", 0.3))
        scenic_colors.append(cmap(scenic))
        scenic_widths.append(1.0 + scenic * 2.0)

    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=edge_list,
        edge_color=scenic_colors,
        width=scenic_widths,
        alpha=0.7,
        arrows=False,
        ax=ax3,
    )
    nx.draw_networkx_nodes(G, pos, node_size=2, node_color="#2c3e50", alpha=0.3, ax=ax3)

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=mcolors.Normalize(vmin=0, vmax=1))
    sm.set_array([])
    plt.colorbar(sm, ax=ax3, shrink=0.7, label="Scenic Score")

    for name, (lon, lat) in campuses.items():
        ax3.annotate(
            name,
            xy=(lon, lat),
            fontsize=8,
            fontweight="bold",
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.8},
        )

    ax3.set_xlabel("Longitude")
    ax3.set_ylabel("Latitude")
    ax3.ticklabel_format(useOffset=False)
    ax3.tick_params(labelsize=8)

    output_path2 = Path("analysis/figures/campus_scenic_scores.png")
    plt.savefig(str(output_path2), dpi=200, bbox_inches="tight", facecolor="white")
    print(f"Saved to {output_path2}")
    plt.close()

    # --- Stats printout ---
    print("\n=== Graph Statistics ===")
    hw_counts = {}
    for _, _, data in G.edges(data=True):
        hw = data.get("highway", "unknown")
        if isinstance(hw, list):
            hw = hw[0]
        hw_counts[hw] = hw_counts.get(hw, 0) + 1

    for hw, count in sorted(hw_counts.items(), key=lambda x: -x[1]):
        print(f"  {hw:20s}: {count:4d} edges")

    print(f"\n  Total nodes: {G.number_of_nodes()}")
    print(f"  Total edges: {G.number_of_edges()}")
    print(f"  Steps edges: {len(steps_edges)}")
    print(f"  Footway edges: {len(footway_edges)}")


if __name__ == "__main__":
    main()
