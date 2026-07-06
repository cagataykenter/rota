#!/usr/bin/env python3
"""Infrastructure design analysis for Boğaziçi campus.

Classifies edges by mode suitability, runs p-median optimization,
produces design criteria tables and spatial recommendation maps.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import networkx as nx

from simulation.models.infrastructure_optimizer import InfrastructureOptimizer
from src.core.graph import load_campus_graph
from src.core.multimodal_graph import load_infrastructure

GRAPH_PATH = Path("data/campus/campus_graph.graphml")
OUTPUT_DIR = Path("analysis/figures")
REPORT_DIR = Path("analysis/tables")

# ---------------------------------------------------------------------------
# Transport engineering design criteria
# ---------------------------------------------------------------------------

DESIGN_CRITERIA = {
    "bicycle": {
        "max_sustained_grade_pct": 5.0,
        "max_short_grade_pct": 8.0,
        "short_grade_max_length_m": 100,
        "min_lane_width_m": 1.5,
        "min_twoway_width_m": 2.4,
        "min_separation_from_ped_m": 0.5,
        "design_speed_kmh": 20,
        "min_curve_radius_m": 5,
        "min_sight_distance_m": 25,
        "surface": "asphalt or smooth concrete",
        "stairs_allowed": False,
        "reference": "AASHTO Guide for Bicycle Facilities (2012)",
    },
    "scooter": {
        "max_sustained_grade_pct": 10.0,
        "max_short_grade_pct": 15.0,
        "short_grade_max_length_m": 50,
        "min_lane_width_m": 1.2,
        "design_speed_kmh": 25,
        "min_curve_radius_m": 3,
        "dock_spacing_m": 300,
        "max_dock_walking_distance_m": 200,
        "surface": "asphalt, concrete, or paving stone",
        "stairs_allowed": False,
        "charging_required": True,
        "reference": "NACTO Shared Micromobility Guidelines (2019)",
    },
    "pedestrian": {
        "min_sidewalk_width_m": 1.8,
        "min_lighting_lux": 10,
        "recommended_lighting_lux": 50,
        "max_ramp_grade_pct": 8.33,
        "stair_riser_height_cm": "15-18",
        "stair_tread_depth_cm": "28-30",
        "handrail_required_steps": 3,
        "surface": "non-slip, even surface",
        "reference": "TSE (Turkish Standards) + ADA Guidelines",
    },
    "shuttle": {
        "min_road_width_m": 3.5,
        "min_turning_radius_m": 12,
        "stop_spacing_m": "300-500",
        "shelter_required": True,
        "ada_accessible": True,
        "max_grade_pct": 8.0,
        "design_speed_kmh": 30,
        "reference": "AASHTO Green Book + TCRP Report 19",
    },
    "parking": {
        "stall_width_m": 2.5,
        "stall_length_m": 5.0,
        "aisle_width_m": 6.0,
        "max_walking_distance_m": 400,
        "ada_spaces_pct": 5,
        "reference": "ITE Parking Generation (5th Ed.)",
    },
}


# ---------------------------------------------------------------------------
# Edge suitability classification
# ---------------------------------------------------------------------------


@dataclass
class EdgeClassification:
    """Mode suitability classification for a single edge."""

    u: int
    v: int
    length_m: float
    grade_pct: float
    is_stairs: bool
    highway_type: str
    bike_suitable: bool
    scooter_suitable: bool
    shuttle_suitable: bool
    car_suitable: bool
    bike_reason: str
    scooter_reason: str


def classify_edges(graph: nx.MultiDiGraph) -> list[EdgeClassification]:
    """Classify every edge by mode suitability."""
    results = []
    for u, v, data in graph.edges(data=True):
        length = data.get("length", 0)
        grade = abs(data.get("grade", 0)) * 100  # to percentage
        is_stairs = data.get("is_steps", False)
        highway = data.get("highway", "path")

        # Bicycle suitability
        bike_ok = True
        bike_reason = "suitable"
        if is_stairs:
            bike_ok = False
            bike_reason = "stairs"
        elif grade > 8.0:
            bike_ok = False
            bike_reason = f"grade {grade:.1f}% > 8%"
        elif grade > 5.0 and length > 100:
            bike_ok = False
            bike_reason = f"sustained grade {grade:.1f}% > 5% ({length:.0f}m)"

        # Scooter suitability (electric, handles grades better)
        scooter_ok = True
        scooter_reason = "suitable"
        if is_stairs:
            scooter_ok = False
            scooter_reason = "stairs"
        elif grade > 15.0:
            scooter_ok = False
            scooter_reason = f"grade {grade:.1f}% > 15%"
        elif grade > 10.0 and length > 50:
            scooter_ok = False
            scooter_reason = f"sustained grade {grade:.1f}% > 10% ({length:.0f}m)"

        # Shuttle suitability
        road_types = {"primary", "secondary", "tertiary", "residential", "service", "unclassified"}
        shuttle_ok = highway in road_types and not is_stairs and grade <= 8.0

        # Car suitability
        car_ok = highway in road_types and not is_stairs

        results.append(
            EdgeClassification(
                u=u,
                v=v,
                length_m=length,
                grade_pct=grade,
                is_stairs=is_stairs,
                highway_type=highway,
                bike_suitable=bike_ok,
                scooter_suitable=scooter_ok,
                shuttle_suitable=shuttle_ok,
                car_suitable=car_ok,
                bike_reason=bike_reason,
                scooter_reason=scooter_reason,
            )
        )

    return results


def summarize_suitability(
    classifications: list[EdgeClassification],
) -> dict:
    """Compute network-level suitability statistics."""
    total = len(classifications)
    total_length = sum(e.length_m for e in classifications)

    summary = {}
    for mode, field in [
        ("bicycle", "bike_suitable"),
        ("scooter", "scooter_suitable"),
        ("shuttle", "shuttle_suitable"),
        ("car", "car_suitable"),
    ]:
        suitable = [e for e in classifications if getattr(e, field)]
        unsuitable = [e for e in classifications if not getattr(e, field)]
        suitable_length = sum(e.length_m for e in suitable)

        # Rejection reasons
        reasons: Counter[str] = Counter()
        if mode == "bicycle":
            for e in unsuitable:
                reasons[e.bike_reason] += 1
        elif mode == "scooter":
            for e in unsuitable:
                reasons[e.scooter_reason] += 1

        summary[mode] = {
            "suitable_edges": len(suitable),
            "total_edges": total,
            "suitable_pct": len(suitable) / total * 100,
            "suitable_length_m": suitable_length,
            "total_length_m": total_length,
            "suitable_length_pct": suitable_length / total_length * 100,
            "rejection_reasons": dict(reasons.most_common(5)),
        }

    return summary


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------


def fig_suitability_map(
    graph: nx.MultiDiGraph,
    classifications: list[EdgeClassification],
    mode: str,
    field: str,
    title: str,
) -> None:
    """Spatial map showing suitable vs unsuitable edges."""
    fig, ax = plt.subplots(figsize=(10, 12))

    # Plot unsuitable edges first (gray)
    for e in classifications:
        if not getattr(e, field):
            u_data = graph.nodes[e.u]
            v_data = graph.nodes[e.v]
            ax.plot(
                [u_data.get("x", 0), v_data.get("x", 0)],
                [u_data.get("y", 0), v_data.get("y", 0)],
                color="#BDBDBD",
                linewidth=0.5,
                alpha=0.5,
            )

    # Plot suitable edges (colored)
    colors = {
        "bicycle": "#2196F3",
        "scooter": "#FF9800",
        "shuttle": "#9C27B0",
        "car": "#F44336",
    }
    for e in classifications:
        if getattr(e, field):
            u_data = graph.nodes[e.u]
            v_data = graph.nodes[e.v]
            ax.plot(
                [u_data.get("x", 0), v_data.get("x", 0)],
                [u_data.get("y", 0), v_data.get("y", 0)],
                color=colors.get(mode, "#4CAF50"),
                linewidth=1.2,
                alpha=0.8,
            )

    # Sub-campus labels (from harita.bogazici.edu.tr /noktalar)
    subcampuses = [
        ("South Campus\n(Güney)", 41.08351, 29.05246),
        ("North Campus\n(Kuzey)", 41.08591, 29.04442),
        ("Hisar Campus", 41.08885, 29.05085),
        ("Uçaksavar", 41.08574, 29.03908),
    ]
    for name, lat, lon in subcampuses:
        ax.annotate(
            name,
            (lon, lat),
            fontsize=9,
            fontweight="bold",
            color="#212121",
            ha="center",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#616161", alpha=0.9, linewidth=1),
            zorder=15,
        )

    # Key buildings (coordinates from harita.bogazici.edu.tr /noktalar)
    buildings = [
        # South Campus
        ("Perkins Hall", 41.08392, 29.05044),
        ("Rektörlük", 41.08309, 29.05156),
        ("Anderson Hall", 41.08377, 29.05130),
        ("İİBF", 41.08351, 29.05328),
        ("Etiler Kapı", 41.08479, 29.04706),
        ("Bebek Kapı", 41.08006, 29.05041),
        ("Hamlin Hall", 41.08320, 29.05307),
        ("Orta Kantin", 41.08375, 29.05303),
        # North Campus
        ("Bilgisayar Müh.", 41.08596, 29.04394),
        ("Eğitim Fak.", 41.08669, 29.04433),
        ("Fen-Müh. Binası", 41.08589, 29.04519),
        ("Kuzey Kapı", 41.08513, 29.04439),
        ("Teknopark", 41.08625, 29.04363),
        ("Apt. Kuran Küt.", 41.08555, 29.04398),
        # Hisar
        ("Hisar A Blok", 41.08864, 29.05131),
        # Uçaksavar
        ("Spor Salonu", 41.08584, 29.03943),
        ("Garanti Kültür", 41.08603, 29.03908),
    ]
    for name, lat, lon in buildings:
        ax.plot(lon, lat, "s", color="#424242", markersize=3, zorder=12)
        ax.annotate(
            name,
            (lon, lat),
            fontsize=5.5,
            color="#424242",
            xytext=(3, 3),
            textcoords="offset points",
            zorder=13,
        )

    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_aspect("equal")
    ax.grid(alpha=0.2)

    # Add infrastructure points
    infra = load_infrastructure()
    _plot_infra_points(ax, infra, mode)

    plt.tight_layout()
    path = OUTPUT_DIR / f"fig_infra_{mode}_suitability.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def _plot_infra_points(ax, infra: dict, mode: str) -> None:
    """Overlay infrastructure points on map."""
    mode_key = {
        "bicycle": "bike_stations",
        "scooter": "scooter_docks",
        "shuttle": "shuttle_routes",
        "car": "parking_lots",
    }
    key = mode_key.get(mode)
    if not key or key not in infra:
        return

    if key == "shuttle_routes":
        for route in infra[key]:
            lats = [s["lat"] for s in route["stops"]]
            lons = [s["lon"] for s in route["stops"]]
            ax.plot(
                lons,
                lats,
                "D-",
                color="#9C27B0",
                markersize=6,
                linewidth=2,
                alpha=0.8,
                label=route["name"],
            )
            for stop in route["stops"]:
                ax.annotate(stop["name"], (stop["lon"], stop["lat"]), fontsize=6, alpha=0.7)
        ax.legend(fontsize=8)
    else:
        markers = {"bike_stations": "^", "scooter_docks": "s", "parking_lots": "P"}
        for point in infra[key]:
            ax.plot(
                point["lon"],
                point["lat"],
                markers.get(key, "o"),
                color="red",
                markersize=8,
                markeredgecolor="white",
                markeredgewidth=1.5,
            )
            ax.annotate(
                point["name"],
                (point["lon"], point["lat"]),
                fontsize=6,
                alpha=0.7,
                xytext=(3, 3),
                textcoords="offset points",
            )


def fig_suitability_summary(summary: dict) -> None:
    """Bar chart of network suitability by mode."""
    modes = ["bicycle", "scooter", "shuttle", "car"]
    labels = ["Bicycle", "E-Scooter", "Shuttle", "Car"]
    colors = ["#2196F3", "#FF9800", "#9C27B0", "#F44336"]

    edge_pcts = [summary[m]["suitable_pct"] for m in modes]
    length_pcts = [summary[m]["suitable_length_pct"] for m in modes]

    x = np.arange(len(modes))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(
        x - width / 2,
        edge_pcts,
        width,
        label="By edge count",
        color=colors,
        alpha=0.7,
        edgecolor="white",
    )
    ax.bar(
        x + width / 2,
        length_pcts,
        width,
        label="By network length",
        color=colors,
        alpha=1.0,
        edgecolor="white",
    )

    for i, (ep, lp) in enumerate(zip(edge_pcts, length_pcts)):
        ax.text(i - width / 2, ep + 1, f"{ep:.0f}%", ha="center", fontsize=9)
        ax.text(i + width / 2, lp + 1, f"{lp:.0f}%", ha="center", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Suitable (%)")
    ax.set_title(
        "Campus Network Suitability by Transport Mode\n"
        "Based on grade, surface type, and stairway constraints",
        fontsize=12,
    )
    ax.legend()
    ax.set_ylim(0, 105)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_infra_suitability_summary.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def fig_grade_distribution(classifications: list[EdgeClassification]) -> None:
    """Histogram of edge grades with mode thresholds."""
    grades = [e.grade_pct for e in classifications if e.grade_pct > 0]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(grades, bins=30, color="#78909C", edgecolor="white", alpha=0.8)

    # Mode thresholds
    ax.axvline(
        5.0, color="#2196F3", linestyle="--", linewidth=2, label="Bicycle max sustained (5%)"
    )
    ax.axvline(8.0, color="#2196F3", linestyle=":", linewidth=2, label="Bicycle max short (8%)")
    ax.axvline(
        10.0, color="#FF9800", linestyle="--", linewidth=2, label="Scooter max sustained (10%)"
    )
    ax.axvline(15.0, color="#FF9800", linestyle=":", linewidth=2, label="Scooter max short (15%)")

    ax.set_xlabel("Edge Grade (%)")
    ax.set_ylabel("Number of Edges")
    ax.set_title(
        "Campus Edge Grade Distribution with Mode Suitability Thresholds",
        fontsize=12,
    )
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_infra_grade_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Design report
# ---------------------------------------------------------------------------


def generate_design_report(
    summary: dict,
    opt_results: dict,
    graph: nx.MultiDiGraph,
) -> str:
    """Generate markdown design report."""
    report = []
    report.append("# Infrastructure Design Report — Boğaziçi University\n")
    report.append("**Campus:** 740 nodes, 1,892 edges, 4 sub-campuses\n")
    report.append("**Elevation:** 4–135m (SRTM 30m DEM)\n")
    report.append("**Date:** March 2026\n\n---\n")

    # Design criteria table
    report.append("\n## 1. Transport Engineering Design Criteria\n")
    for mode, criteria in DESIGN_CRITERIA.items():
        report.append(f"\n### {mode.capitalize()}\n")
        report.append(f"*Reference: {criteria['reference']}*\n")
        report.append("| Parameter | Value |")
        report.append("|-----------|-------|")
        for k, v in criteria.items():
            if k == "reference":
                continue
            label = k.replace("_", " ").capitalize()
            report.append(f"| {label} | {v} |")
        report.append("")

    # Suitability summary
    report.append("\n## 2. Network Suitability Analysis\n")
    report.append("| Mode | Suitable Edges | Total | % Edges | Suitable Length (m) | % Length |")
    report.append("|------|---------------|-------|---------|-------------------|---------|")
    for mode in ["bicycle", "scooter", "shuttle", "car"]:
        s = summary[mode]
        report.append(
            f"| {mode.capitalize()} | {s['suitable_edges']} | "
            f"{s['total_edges']} | {s['suitable_pct']:.1f}% | "
            f"{s['suitable_length_m']:.0f} | {s['suitable_length_pct']:.1f}% |"
        )

    # Rejection reasons
    report.append("\n### Bicycle Rejection Reasons\n")
    report.append("| Reason | Count |")
    report.append("|--------|-------|")
    for reason, count in summary["bicycle"]["rejection_reasons"].items():
        report.append(f"| {reason} | {count} |")

    report.append("\n### Scooter Rejection Reasons\n")
    report.append("| Reason | Count |")
    report.append("|--------|-------|")
    for reason, count in summary["scooter"]["rejection_reasons"].items():
        report.append(f"| {reason} | {count} |")

    # Optimization results
    report.append("\n## 3. Infrastructure Optimization (p-Median)\n")
    for mode, result in opt_results.items():
        report.append(f"\n### {mode.capitalize()}")
        report.append(f"- Current coverage: {result['current_coverage']:.1f}%")
        report.append(f"- Optimized coverage: {result['optimized_coverage']:.1f}%")
        report.append(f"- Improvement: {result['improvement_pct']:+.1f}%\n")

    # Design recommendations
    report.append("\n## 4. Design Recommendations\n")
    report.append(_generate_recommendations(summary, opt_results))

    return "\n".join(report)


def _generate_recommendations(summary: dict, opt_results: dict) -> str:
    """Generate mode-specific recommendations."""
    lines = []

    bike_pct = summary["bicycle"]["suitable_pct"]
    lines.append("### Bicycle Infrastructure")
    lines.append(
        f"- **Network coverage:** Only {bike_pct:.0f}% of campus edges are suitable for cycling"
    )
    lines.append(
        "- **Primary constraint:** Steep grades (>5% sustained, >8% short) and 84 stairway segments"
    )
    lines.append(
        "- **Recommendation:** Concentrate bike lanes on flat "
        "corridors (South Campus waterfront, North Campus plateau)"
    )
    lines.append("- **NOT recommended:** Hillside connectors between South and North campuses")
    lines.append(
        "- **Design standard:** AASHTO Class II bike lane, 1.5m min width, max 5% sustained grade\n"
    )

    scooter_pct = summary["scooter"]["suitable_pct"]
    lines.append("### E-Scooter Infrastructure")
    lines.append(
        f"- **Network coverage:** {scooter_pct:.0f}% of campus "
        f"edges are suitable (electric motors handle grades)"
    )
    lines.append("- **Dock placement:** 300m spacing per NACTO guidelines")
    lines.append(
        "- **Recommendation:** Scooter docks at every major building cluster + hillside connectors"
    )
    lines.append(
        "- **Priority zones:** South Gate, Engineering, "
        "Cafeteria, North Gate (high-traffic connectors)"
    )
    lines.append(
        "- **Design standard:** Level docking area 2x3m, "
        "charging station, 200m max walking distance\n"
    )

    shuttle_pct = summary["shuttle"]["suitable_pct"]
    lines.append("### Shuttle System")
    lines.append(
        f"- **Road network:** {shuttle_pct:.0f}% of edges are road-type suitable for shuttle"
    )
    lines.append("- **Current:** 2 routes (South-North Ring, Hisar Connector)")
    lines.append(
        "- **Recommendation:** Maintain current routing; add sheltered waiting areas at stops"
    )
    lines.append(
        "- **Design standard:** 12m turning radius, ADA-accessible stops, 15-min frequency\n"
    )

    lines.append("### Pedestrian Improvements")
    lines.append(
        "- **Lighting priority:** Edges with safety_lighting "
        "< 0.3 on corridors used by Anxious Walker archetype"
    )
    lines.append("- **Stairway upgrades:** Handrails on all 84 stairway segments per TSE standards")
    lines.append(
        "- **Recommendation:** Install lighting sensors on "
        "5 lowest-lit corridors between academic buildings\n"
    )

    lines.append("### Parking")
    lines.append("- **Current:** 4 lots (320 total capacity)")
    lines.append(
        "- **Recommendation:** Maintain current capacity; "
        "prioritize entrance-adjacent lots for high-N users"
    )
    lines.append("- **Design standard:** 2.5m x 5.0m stalls, 6.0m aisles, 5% ADA spaces")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading campus graph...")
    graph = load_campus_graph(GRAPH_PATH)
    infra = load_infrastructure()
    print(f"  {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")

    print("\nClassifying edges by mode suitability...")
    classifications = classify_edges(graph)
    summary = summarize_suitability(classifications)

    for mode in ["bicycle", "scooter", "shuttle", "car"]:
        s = summary[mode]
        print(
            f"  {mode:10s}: {s['suitable_pct']:5.1f}% edges, "
            f"{s['suitable_length_pct']:5.1f}% length suitable"
        )

    print("\nRunning infrastructure optimization...")
    optimizer = InfrastructureOptimizer(graph)

    opt_results = {}
    bike_r = optimizer.optimize_bike_stations(infra.get("bike_stations", []))
    opt_results["bicycle"] = {
        "current_coverage": bike_r.current_coverage,
        "optimized_coverage": bike_r.optimized_coverage,
        "improvement_pct": bike_r.improvement_pct,
    }
    print(f"  Bicycle: {bike_r.improvement_pct:+.1f}% coverage gain")

    scooter_r = optimizer.optimize_scooter_docks(infra.get("scooter_docks", []))
    opt_results["scooter"] = {
        "current_coverage": scooter_r.current_coverage,
        "optimized_coverage": scooter_r.optimized_coverage,
        "improvement_pct": scooter_r.improvement_pct,
    }
    print(f"  Scooter: {scooter_r.improvement_pct:+.1f}% coverage gain")

    parking_r = optimizer.optimize_parking(infra.get("parking_lots", []))
    opt_results["parking"] = {
        "current_coverage": parking_r.current_coverage,
        "optimized_coverage": parking_r.optimized_coverage,
        "improvement_pct": parking_r.improvement_pct,
    }
    print(f"  Parking: {parking_r.improvement_pct:+.1f}% coverage gain")

    shuttle_eval = optimizer.evaluate_shuttle_coverage(infra.get("shuttle_routes", []))
    opt_results["shuttle"] = {
        "current_coverage": shuttle_eval.get("coverage_pct", 0),
        "optimized_coverage": shuttle_eval.get("coverage_pct", 0),
        "improvement_pct": 0,
    }
    print(f"  Shuttle: {shuttle_eval.get('coverage_pct', 0):.1f}% coverage")

    print("\nGenerating figures...")
    fig_suitability_summary(summary)
    fig_grade_distribution(classifications)

    for mode, field, title in [
        (
            "bicycle",
            "bike_suitable",
            "Bicycle Network Suitability\n(Blue = suitable, Gray = too steep/stairs)",
        ),
        (
            "scooter",
            "scooter_suitable",
            "E-Scooter Network Suitability\n(Orange = suitable, Gray = stairs)",
        ),
        (
            "shuttle",
            "shuttle_suitable",
            "Shuttle Route Suitability\n(Purple = road-type, Gray = pedestrian-only)",
        ),
    ]:
        fig_suitability_map(graph, classifications, mode, field, title)

    print("\nGenerating design report...")
    report = generate_design_report(summary, opt_results, graph)
    report_path = REPORT_DIR / "infrastructure_design_report.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"  Saved {report_path}")

    # Save summary JSON
    json_path = REPORT_DIR / "infrastructure_suitability.json"
    with open(json_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"  Saved {json_path}")

    print("\nDone.")


if __name__ == "__main__":
    main()
