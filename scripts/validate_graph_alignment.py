"""Validate campus graph alignment against real-world reference points.

Compares graph nodes/edges to known geographic landmarks verifiable
on Google Maps / OpenStreetMap to ensure spatial accuracy.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
GRAPH_PATH = PROJECT_ROOT / "data" / "campus" / "campus_graph.graphml"
OUTPUT_FIG = PROJECT_ROOT / "analysis" / "figures" / "fig_graph_alignment_validation.png"

EARTH_RADIUS_M = 6_371_000  # metres

# Thresholds for verdict
THRESHOLD_OK_M = 100.0  # < 100m → OK
THRESHOLD_OFFSET_M = 300.0  # 100-300m → OFFSET, > 300m → MISSING

# Road-check corridor half-width in metres
ROAD_CORRIDOR_M = 80.0


@dataclass
class ReferencePoint:
    """A known geographic landmark for validation."""

    name: str
    lat: float
    lon: float


REFERENCE_POINTS: list[ReferencePoint] = [
    ReferencePoint("Bebek Gate (South entrance)", 41.0800, 29.0504),
    ReferencePoint("North Gate (Hisarüstü)", 41.0851, 29.0444),
    ReferencePoint("Boğaziçi Metro Station (M6)", 41.0856, 29.0388),
    ReferencePoint("Bebek Sahil (waterfront road)", 41.0785, 29.0480),
    ReferencePoint("Rumeli Hisarı (landmark castle)", 41.0843, 29.0557),
]


@dataclass
class RoadCheck:
    """A major road whose presence is verified by sampling a point on it."""

    name: str
    sample_lat: float
    sample_lon: float
    corridor_m: float = ROAD_CORRIDOR_M


ROAD_CHECKS: list[RoadCheck] = [
    RoadCheck("Bebek coastal road (Cevdetpaşa Cad.)", 41.0790, 29.0470),
    RoadCheck("Hisarüstü Caddesi (north approach)", 41.0870, 29.0420),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return distance in metres between two WGS-84 points."""
    rlat1, rlon1 = math.radians(lat1), math.radians(lon1)
    rlat2, rlon2 = math.radians(lat2), math.radians(lon2)
    dlat = rlat2 - rlat1
    dlon = rlon2 - rlon1
    a = math.sin(dlat / 2) ** 2 + math.cos(rlat1) * math.cos(rlat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def verdict(distance_m: float) -> str:
    """Return OK / OFFSET / MISSING based on distance thresholds."""
    if distance_m < THRESHOLD_OK_M:
        return "OK"
    if distance_m < THRESHOLD_OFFSET_M:
        return "OFFSET"
    return "MISSING"


def find_nearest_node(
    graph: nx.Graph,
    lat: float,
    lon: float,
) -> tuple[str, float, float, float]:
    """Return (node_id, node_lat, node_lon, distance_m) for nearest node."""
    best_id: str = ""
    best_dist = float("inf")
    best_lat = 0.0
    best_lon = 0.0
    for node, data in graph.nodes(data=True):
        ny = float(data["y"])
        nx_ = float(data["x"])
        d = haversine_m(lat, lon, ny, nx_)
        if d < best_dist:
            best_id = str(node)
            best_dist = d
            best_lat = ny
            best_lon = nx_
    return best_id, best_lat, best_lon, best_dist


def check_road_presence(
    graph: nx.Graph,
    road: RoadCheck,
) -> tuple[bool, float, str | None]:
    """Check if any edge passes within corridor of sample point.

    Returns (found, min_distance_m, nearest_road_name).
    """
    min_dist = float("inf")
    nearest_name: str | None = None
    for u, v, data in graph.edges(data=True):
        uy, ux = float(graph.nodes[u]["y"]), float(graph.nodes[u]["x"])
        vy, vx = float(graph.nodes[v]["y"]), float(graph.nodes[v]["x"])
        # Use midpoint of edge as proxy
        my, mx = (uy + vy) / 2, (ux + vx) / 2
        d = haversine_m(road.sample_lat, road.sample_lon, my, mx)
        if d < min_dist:
            min_dist = d
            nearest_name = data.get("name")
        # Also check endpoints
        for py, px in [(uy, ux), (vy, vx)]:
            d2 = haversine_m(road.sample_lat, road.sample_lon, py, px)
            if d2 < min_dist:
                min_dist = d2
                nearest_name = data.get("name")
    found = min_dist < road.corridor_m
    return found, min_dist, nearest_name


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------


def plot_validation(
    graph: nx.Graph,
    ref_results: list[dict],
    road_results: list[dict],
) -> None:
    """Generate overlay figure: graph edges + reference points."""
    fig, ax = plt.subplots(figsize=(12, 10))

    # Draw edges
    for u, v, _ in graph.edges(data=True):
        ux = float(graph.nodes[u]["x"])
        uy = float(graph.nodes[u]["y"])
        vx = float(graph.nodes[v]["x"])
        vy = float(graph.nodes[v]["y"])
        ax.plot([ux, vx], [uy, vy], color="#cccccc", linewidth=0.4, zorder=1)

    # Draw nodes
    node_x = [float(d["x"]) for _, d in graph.nodes(data=True)]
    node_y = [float(d["y"]) for _, d in graph.nodes(data=True)]
    ax.scatter(node_x, node_y, s=2, c="#999999", zorder=2, label="Graph nodes")

    # Colour map for verdicts
    verdict_colors = {"OK": "#2ecc71", "OFFSET": "#f39c12", "MISSING": "#e74c3c"}

    # Reference points
    for r in ref_results:
        colour = verdict_colors[r["verdict"]]
        # Expected position (star)
        ax.scatter(
            r["expected_lon"],
            r["expected_lat"],
            marker="*",
            s=200,
            c=colour,
            edgecolors="black",
            linewidths=0.5,
            zorder=4,
        )
        # Nearest node (circle)
        ax.scatter(
            r["nearest_lon"],
            r["nearest_lat"],
            marker="o",
            s=60,
            c=colour,
            edgecolors="black",
            linewidths=0.5,
            zorder=4,
        )
        # Line connecting them
        ax.plot(
            [r["expected_lon"], r["nearest_lon"]],
            [r["expected_lat"], r["nearest_lat"]],
            color=colour,
            linewidth=1.2,
            linestyle="--",
            zorder=3,
        )
        # Label
        ax.annotate(
            f"{r['name']}\n{r['distance_m']:.0f}m ({r['verdict']})",
            xy=(r["expected_lon"], r["expected_lat"]),
            xytext=(8, 8),
            textcoords="offset points",
            fontsize=7,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85),
            zorder=5,
        )

    # Road check sample points
    for rc in road_results:
        marker = "^" if rc["found"] else "x"
        colour = "#2ecc71" if rc["found"] else "#e74c3c"
        ax.scatter(
            rc["sample_lon"],
            rc["sample_lat"],
            marker=marker,
            s=120,
            c=colour,
            edgecolors="black",
            linewidths=0.7,
            zorder=4,
        )
        ax.annotate(
            f"{rc['name']}\n{'FOUND' if rc['found'] else 'NOT FOUND'} ({rc['min_dist_m']:.0f}m)",
            xy=(rc["sample_lon"], rc["sample_lat"]),
            xytext=(8, -16),
            textcoords="offset points",
            fontsize=7,
            fontstyle="italic",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.85),
            zorder=5,
        )

    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_title("Campus Graph Alignment Validation\n(stars = expected, circles = nearest node)")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)

    # Legend patches
    from matplotlib.lines import Line2D

    legend_elems = [
        Line2D(
            [0],
            [0],
            marker="*",
            color="w",
            markerfacecolor="#2ecc71",
            markersize=12,
            label="OK (<100m)",
        ),
        Line2D(
            [0],
            [0],
            marker="*",
            color="w",
            markerfacecolor="#f39c12",
            markersize=12,
            label="OFFSET (100-300m)",
        ),
        Line2D(
            [0],
            [0],
            marker="*",
            color="w",
            markerfacecolor="#e74c3c",
            markersize=12,
            label="MISSING (>300m)",
        ),
        Line2D(
            [0],
            [0],
            marker="^",
            color="w",
            markerfacecolor="#2ecc71",
            markersize=10,
            label="Road found",
        ),
        Line2D(
            [0],
            [0],
            marker="x",
            color="#e74c3c",
            linestyle="None",
            markersize=10,
            label="Road not found",
        ),
    ]
    ax.legend(handles=legend_elems, loc="lower right", fontsize=8)

    OUTPUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_FIG, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"\nFigure saved → {OUTPUT_FIG}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    """Run validation and print report."""
    print(f"Loading graph from {GRAPH_PATH} ...")
    graph = nx.read_graphml(GRAPH_PATH)
    print(f"  Nodes: {graph.number_of_nodes()}, Edges: {graph.number_of_edges()}")

    # --- Reference point validation ---
    print("\n" + "=" * 80)
    print("REFERENCE POINT VALIDATION")
    print("=" * 80)
    header = f"{'Name':<38} {'Expected':>20} {'Nearest':>20} {'Dist(m)':>8} {'Verdict':>8}"
    print(header)
    print("-" * len(header))

    ref_results: list[dict] = []
    for rp in REFERENCE_POINTS:
        node_id, nlat, nlon, dist = find_nearest_node(graph, rp.lat, rp.lon)
        v = verdict(dist)
        print(
            f"{rp.name:<38} "
            f"({rp.lat:.4f},{rp.lon:.4f}) "
            f"({nlat:.4f},{nlon:.4f}) "
            f"{dist:>7.1f}m "
            f"{v:>8}"
        )
        ref_results.append(
            {
                "name": rp.name,
                "expected_lat": rp.lat,
                "expected_lon": rp.lon,
                "nearest_lat": nlat,
                "nearest_lon": nlon,
                "node_id": node_id,
                "distance_m": dist,
                "verdict": v,
            }
        )

    # --- Road presence checks ---
    print("\n" + "=" * 80)
    print("ROAD PRESENCE CHECKS")
    print("=" * 80)
    road_results: list[dict] = []
    for rc in ROAD_CHECKS:
        found, min_dist, nearest_name = check_road_presence(graph, rc)
        status = "FOUND" if found else "NOT FOUND"
        print(f"  {rc.name:<45} {status:<12} (nearest edge: {min_dist:.0f}m, name: {nearest_name})")
        road_results.append(
            {
                "name": rc.name,
                "sample_lat": rc.sample_lat,
                "sample_lon": rc.sample_lon,
                "found": found,
                "min_dist_m": min_dist,
                "nearest_name": nearest_name,
            }
        )

    # --- Summary ---
    ok_count = sum(1 for r in ref_results if r["verdict"] == "OK")
    offset_count = sum(1 for r in ref_results if r["verdict"] == "OFFSET")
    missing_count = sum(1 for r in ref_results if r["verdict"] == "MISSING")
    roads_found = sum(1 for r in road_results if r["found"])

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"  Reference points: {ok_count} OK, {offset_count} OFFSET, {missing_count} MISSING")
    print(
        f"  Roads checked:    {roads_found}/{len(road_results)} found within {ROAD_CORRIDOR_M}m corridor"
    )
    avg_dist = sum(r["distance_m"] for r in ref_results) / len(ref_results)
    print(f"  Mean distance:    {avg_dist:.1f}m")

    # --- Generate figure ---
    plot_validation(graph, ref_results, road_results)


if __name__ == "__main__":
    main()
