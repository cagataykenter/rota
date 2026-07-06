#!/usr/bin/env python3
"""Network graph visualization — nodes as dots, edges as lines.

Shows the campus as an abstract network diagram for model creation,
with buildings/POIs as labeled nodes and roads as connecting edges.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import geopandas as gpd
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx
import osmnx as ox

BBOX = (29.0363, 41.0780, 29.0573, 41.0918)


def main() -> None:
    # --- Load graph ---
    G = ox.load_graphml("data/campus/campus_graph.graphml")
    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # --- Load buildings ---
    buildings = gpd.read_file("data/campus/buildings.geojson")
    print(f"Buildings: {len(buildings)}")

    # --- Download amenities ---
    amenities = ox.features_from_bbox(BBOX, tags={"amenity": True})
    transit = ox.features_from_bbox(BBOX, tags={"public_transport": True})

    # --- Build positions from graph node coords ---
    # Use geographic coords, scaled to look good
    pos = {}
    for node, data in G.nodes(data=True):
        pos[node] = (float(data["x"]), float(data["y"]))

    # --- Classify edges ---
    steps_edges = []
    footway_edges = []
    road_edges = []
    for u, v, data in G.edges(data=True):
        hw = data.get("highway", "")
        if isinstance(hw, list):
            hw = hw[0]
        if hw == "steps":
            steps_edges.append((u, v))
        elif hw in ("footway", "path", "pedestrian"):
            footway_edges.append((u, v))
        else:
            road_edges.append((u, v))

    # --- Classify graph nodes by nearby features ---
    # Snap buildings/amenities/transit to nearest graph node
    node_types = {}  # node_id -> (type, name, color, size)

    def snap_to_node(lat: float, lon: float) -> int | None:
        best_node = None
        best_dist = float("inf")
        for n, d in G.nodes(data=True):
            dx = float(d["x"]) - lon
            dy = float(d["y"]) - lat
            dist = dx * dx + dy * dy
            if dist < best_dist:
                best_dist = dist
                best_node = n
        # Only snap if within ~80m (~0.0008 degrees)
        if best_dist < 0.0008**2:
            return best_node
        return None

    # Named university buildings → large blue nodes
    named_uni = buildings[
        (buildings["building"].isin(["university", "college", "dormitory"]))
        & (buildings["name"].notna())
    ]
    for _, row in named_uni.iterrows():
        c = row.geometry.centroid
        node = snap_to_node(c.y, c.x)
        if node:
            btype = row["building"]
            color = "#2980b9" if btype == "university" else "#8e44ad"
            name = row.get("name:en") or row["name"]
            if not isinstance(name, str):
                name = str(name)
            # Shorten long names — prefer English name in parentheses
            if "(" in name:
                name = name.split("(")[1].rstrip(")")
            if len(name) > 25:
                name = name[:23] + "…"
            node_types[node] = ("building", name, color, 120)

    # Named amenities → medium colored nodes
    named_amenities = amenities[amenities["name"].notna()]
    amenity_colors = {
        "cafe": "#27ae60",
        "restaurant": "#e67e22",
        "bar": "#8e44ad",
        "pharmacy": "#e74c3c",
        "bank": "#2c3e50",
        "library": "#3498db",
        "hospital": "#c0392b",
        "food_court": "#e67e22",
    }
    for _, row in named_amenities.iterrows():
        c = row.geometry.centroid
        node = snap_to_node(c.y, c.x)
        atype = row.get("amenity", "?")
        if node and node not in node_types:
            color = amenity_colors.get(atype, "#95a5a6")
            name = row["name"]
            if len(name) > 20:
                name = name[:18] + "…"
            node_types[node] = ("amenity", name, color, 60)

    # Transit stops → red diamonds
    transit_placed = set()
    named_transit = transit[transit["name"].notna()]
    for _, row in named_transit.iterrows():
        tname = row["name"]
        if tname in transit_placed:
            continue
        transit_placed.add(tname)
        c = row.geometry.centroid
        node = snap_to_node(c.y, c.x)
        if node and node not in node_types:
            node_types[node] = ("transit", tname, "#c0392b", 80)

    # --- Campus sub-centers ---
    campus_labels = {
        snap_to_node(41.0834, 29.0510): "SOUTH CAMPUS",
        snap_to_node(41.0869, 29.0443): "NORTH CAMPUS",
        snap_to_node(41.0890, 29.0510): "HISAR CAMPUS",
        snap_to_node(41.0854, 29.0401): "UÇAKSAVAR",
    }

    # =====================================================================
    # FIGURE 1: Full network diagram (publication quality)
    # =====================================================================
    fig, ax = plt.subplots(1, 1, figsize=(20, 16))
    fig.patch.set_facecolor("#0a0a1a")
    ax.set_facecolor("#0a0a1a")

    # Draw road edges (thin, dark)
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=road_edges,
        edge_color="#2a2a4a",
        width=0.6,
        alpha=0.4,
        arrows=False,
        ax=ax,
    )

    # Draw footway edges (green glow)
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=footway_edges,
        edge_color="#2ecc71",
        width=1.2,
        alpha=0.6,
        arrows=False,
        ax=ax,
    )

    # Draw steps edges (red, prominent)
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=steps_edges,
        edge_color="#e74c3c",
        width=2.5,
        alpha=0.85,
        arrows=False,
        ax=ax,
    )

    # --- Draw nodes ---
    # Default nodes (small, dim)
    default_nodes = [n for n in G.nodes() if n not in node_types]
    nx.draw_networkx_nodes(
        G,
        pos,
        nodelist=default_nodes,
        node_size=4,
        node_color="#4a4a6a",
        alpha=0.5,
        ax=ax,
        linewidths=0,
    )

    # Intersection nodes (slightly larger where degree > 2)
    intersection_nodes = [n for n in default_nodes if G.degree(n) > 3]
    if intersection_nodes:
        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=intersection_nodes,
            node_size=12,
            node_color="#6a6a9a",
            alpha=0.6,
            ax=ax,
            linewidths=0,
        )

    # Special nodes (buildings, amenities, transit)
    for node, (ntype, _name, color, size) in node_types.items():
        if node not in pos:
            continue
        marker = "o" if ntype != "transit" else "D"
        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=[node],
            node_size=size,
            node_color=color,
            alpha=0.9,
            ax=ax,
            linewidths=1.5,
            edgecolors="white",
            node_shape=marker,
        )

    # --- Labels ---
    # Named features
    label_offset_y = 0.00012
    for node, (ntype, name, color, _size) in node_types.items():
        if node not in pos:
            continue
        x, y = pos[node]
        fontsize = 7.5 if ntype == "building" else 6
        fontweight = "bold" if ntype == "building" else "normal"
        ax.annotate(
            name,
            (x, y + label_offset_y),
            fontsize=fontsize,
            fontweight=fontweight,
            color="white",
            ha="center",
            va="bottom",
            alpha=0.9,
            bbox={
                "boxstyle": "round,pad=0.15",
                "facecolor": color,
                "alpha": 0.6,
                "edgecolor": "none",
            },
        )

    # Campus zone labels (large)
    for node, label in campus_labels.items():
        if node and node in pos:
            x, y = pos[node]
            ax.annotate(
                label,
                (x, y + 0.0004),
                fontsize=13,
                fontweight="bold",
                color="#f1c40f",
                ha="center",
                va="bottom",
                alpha=0.9,
                bbox={
                    "boxstyle": "round,pad=0.3",
                    "facecolor": "#0a0a1a",
                    "edgecolor": "#f1c40f",
                    "linewidth": 1.5,
                    "alpha": 0.8,
                },
            )

    # --- Title & legend ---
    ax.set_title(
        "Boğaziçi University — Campus Network Graph\n"
        f"{G.number_of_nodes()} nodes · {G.number_of_edges()} edges · "
        f"{len(node_types)} labeled features",
        fontsize=18,
        fontweight="bold",
        color="white",
        pad=20,
    )

    legend_items = [
        mpatches.Patch(facecolor="#2980b9", edgecolor="white", label="University Building"),
        mpatches.Patch(facecolor="#8e44ad", edgecolor="white", label="Dormitory"),
        mpatches.Patch(facecolor="#27ae60", edgecolor="white", label="Cafe / Restaurant"),
        mpatches.Patch(facecolor="#c0392b", edgecolor="white", label="Transit Stop"),
        plt.Line2D([0], [0], color="#e74c3c", linewidth=2.5, label="Steps / Stairs"),
        plt.Line2D([0], [0], color="#2ecc71", linewidth=1.2, label="Footway / Path"),
        plt.Line2D([0], [0], color="#2a2a4a", linewidth=0.8, label="Road"),
        plt.Line2D(
            [0],
            [0],
            marker="o",
            color="#0a0a1a",
            markerfacecolor="#6a6a9a",
            markersize=5,
            label="Intersection node",
        ),
    ]
    ax.legend(
        handles=legend_items,
        loc="lower left",
        fontsize=10,
        facecolor="#1a1a2e",
        edgecolor="#4a4a6a",
        labelcolor="white",
        framealpha=0.9,
    )

    ax.set_xlabel("Longitude", color="#888", fontsize=10)
    ax.set_ylabel("Latitude", color="#888", fontsize=10)
    ax.tick_params(colors="#555", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#333")

    plt.tight_layout()
    out = Path("analysis/figures/campus_network_graph.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(out), dpi=200, bbox_inches="tight", facecolor="#0a0a1a")
    print(f"Saved: {out}")
    plt.close()

    # =====================================================================
    # FIGURE 2: Zoomed sub-campus panels
    # =====================================================================
    fig2, axes = plt.subplots(1, 2, figsize=(24, 12))
    fig2.patch.set_facecolor("#0a0a1a")

    zones = [
        ("South Campus (Güney)", (29.046, 29.056), (41.079, 41.087)),
        ("North Campus (Kuzey) + Uçaksavar", (29.036, 29.048), (41.083, 41.091)),
    ]

    for ax_i, (title, (xmin, xmax), (ymin, ymax)) in zip(axes, zones, strict=False):
        ax_i.set_facecolor("#0a0a1a")
        ax_i.set_title(title, fontsize=14, fontweight="bold", color="white", pad=10)

        # Draw all edges
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=road_edges,
            edge_color="#2a2a4a",
            width=0.8,
            alpha=0.4,
            arrows=False,
            ax=ax_i,
        )
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=footway_edges,
            edge_color="#2ecc71",
            width=1.5,
            alpha=0.7,
            arrows=False,
            ax=ax_i,
        )
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=steps_edges,
            edge_color="#e74c3c",
            width=3.0,
            alpha=0.9,
            arrows=False,
            ax=ax_i,
        )

        # Draw all nodes
        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=default_nodes,
            node_size=6,
            node_color="#4a4a6a",
            alpha=0.5,
            ax=ax_i,
            linewidths=0,
        )

        # Draw labeled nodes
        for node, (ntype, name, color, size) in node_types.items():
            if node not in pos:
                continue
            x, y = pos[node]
            if not (xmin <= x <= xmax and ymin <= y <= ymax):
                continue
            marker = "o" if ntype != "transit" else "D"
            nx.draw_networkx_nodes(
                G,
                pos,
                nodelist=[node],
                node_size=size * 1.5,
                node_color=color,
                alpha=0.9,
                ax=ax_i,
                linewidths=2,
                edgecolors="white",
                node_shape=marker,
            )
            ax_i.annotate(
                name,
                (x, y + 0.00008),
                fontsize=8,
                fontweight="bold",
                color="white",
                ha="center",
                va="bottom",
                alpha=0.95,
                bbox={
                    "boxstyle": "round,pad=0.15",
                    "facecolor": color,
                    "alpha": 0.7,
                    "edgecolor": "none",
                },
            )

        ax_i.set_xlim(xmin, xmax)
        ax_i.set_ylim(ymin, ymax)
        ax_i.tick_params(colors="#555", labelsize=7)
        for spine in ax_i.spines.values():
            spine.set_color("#333")

    plt.tight_layout()
    out2 = Path("analysis/figures/campus_network_zoomed.png")
    plt.savefig(str(out2), dpi=200, bbox_inches="tight", facecolor="#0a0a1a")
    print(f"Saved: {out2}")
    plt.close()

    # --- Stats ---
    print("\n=== Network Stats ===")
    print(f"  Graph nodes:    {G.number_of_nodes()}")
    print(f"  Graph edges:    {G.number_of_edges()}")
    print(f"  Steps edges:    {len(steps_edges)}")
    print(f"  Footway edges:  {len(footway_edges)}")
    print(f"  Road edges:     {len(road_edges)}")
    print(f"  Labeled nodes:  {len(node_types)}")
    bcount = sum(1 for _, (t, *_) in node_types.items() if t == "building")
    acount = sum(1 for _, (t, *_) in node_types.items() if t == "amenity")
    tcount = sum(1 for _, (t, *_) in node_types.items() if t == "transit")
    print(f"    Buildings:    {bcount}")
    print(f"    Amenities:    {acount}")
    print(f"    Transit:      {tcount}")


if __name__ == "__main__":
    main()
