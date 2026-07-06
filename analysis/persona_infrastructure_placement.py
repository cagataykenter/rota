#!/usr/bin/env python3
"""Persona-driven infrastructure placement recommendations.

Uses personality-weighted demand to optimize WHERE to place bike racks,
scooter docks, shuttle stops based on WHO uses WHAT.

The pipeline:
  1. Generate personas (Boğaziçi-calibrated)
  2. Derive mode preferences per persona via delta matrix
  3. Compute persona-weighted demand per zone per mode
  4. Run p-median optimization with persona demand weights
  5. Compare: current vs uniform-demand vs persona-demand placement
  6. Output specific lat/lon recommendations with design rationale
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from simulation.models.infrastructure_optimizer import (
    FacilityPlacement,
    InfrastructureOptimizer,
)
from src.agents.demand import CAMPUS_ZONES
from src.core.graph import load_campus_graph
from src.core.multimodal_graph import _haversine_m, load_infrastructure
from src.core.persona import (
    PersonaProfile,
    derive_multimodal_weights,
    generate_synthetic_personas,
)

GRAPH_PATH = Path("data/campus/campus_graph.graphml")
OUTPUT_DIR = Path("analysis/figures")
REPORT_DIR = Path("analysis/tables")

# Boğaziçi norms from Phase 1 real data
BOGAZICI_MEANS = np.array([0.753, 0.673, 0.779, 0.699, 0.359, 0.728])
BOGAZICI_STDS = np.array([0.186, 0.160, 0.165, 0.131, 0.182, 0.261])

MODES = ["walk", "bicycle", "scooter", "shuttle", "car"]


def compute_persona_demand(
    personas: list[PersonaProfile],
    n_zones: int,
) -> dict[str, np.ndarray]:
    """Compute demand weight per zone per mode from persona preferences."""
    zone_mode_demand = {m: np.zeros(n_zones) for m in MODES}

    for persona in personas:
        _, mode_prefs = derive_multimodal_weights(persona)
        # Distribute this persona's demand across zones (uniform)
        # weighted by their mode preference
        for mode, pref in mode_prefs.items():
            zone_mode_demand[mode] += pref / n_zones

    # Normalize each mode's demand to sum to 1
    for mode in MODES:
        total = zone_mode_demand[mode].sum()
        if total > 0:
            zone_mode_demand[mode] /= total

    return zone_mode_demand


def run_placement_optimization(
    graph,
    infra: dict,
    personas: list[PersonaProfile],
) -> dict:
    """Run 3-scenario comparison: current vs uniform vs persona-demand."""
    n_zones = len(CAMPUS_ZONES)
    persona_demand = compute_persona_demand(personas, n_zones)

    results = {}

    for mode, infra_key, n_facilities in [
        ("bicycle", "bike_stations", 8),
        ("scooter", "scooter_docks", 8),
        ("car", "parking_lots", 4),
    ]:
        existing = infra.get(infra_key, [])

        # Scenario 1: Uniform demand (baseline)
        uniform_opt = InfrastructureOptimizer(graph)
        uniform_result = uniform_opt.optimize_facilities(
            existing,
            n_facilities,
            mode,
        )

        # Scenario 2: Persona-weighted demand
        persona_weights = persona_demand[mode]
        # Pad to match zone count
        if len(persona_weights) < n_zones:
            persona_weights = np.pad(
                persona_weights,
                (0, n_zones - len(persona_weights)),
            )
        persona_opt = InfrastructureOptimizer(
            graph,
            demand_weights=persona_weights,
        )
        persona_result = persona_opt.optimize_facilities(
            existing,
            n_facilities,
            mode,
        )

        results[mode] = {
            "current": [_placement_to_dict(p) for p in uniform_result.current],
            "uniform_optimized": [_placement_to_dict(p) for p in uniform_result.optimized],
            "persona_optimized": [_placement_to_dict(p) for p in persona_result.optimized],
            "current_coverage": uniform_result.current_coverage,
            "uniform_coverage": uniform_result.optimized_coverage,
            "persona_coverage": persona_result.optimized_coverage,
        }

        print(
            f"  {mode:10s}: current={uniform_result.current_coverage:.3f}  "
            f"uniform={uniform_result.optimized_coverage:.3f}  "
            f"persona={persona_result.optimized_coverage:.3f}"
        )

    return results


def _placement_to_dict(p: FacilityPlacement) -> dict:
    return {
        "name": p.name,
        "lat": round(p.lat, 6),
        "lon": round(p.lon, 6),
        "node_id": p.node_id,
        "capacity": p.capacity,
        "demand_score": round(p.demand_score, 4),
    }


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------


def fig_placement_map(
    graph,
    results: dict,
    mode: str,
    infra: dict,
) -> None:
    """Map showing current, uniform-optimized, persona-optimized."""
    fig, axes = plt.subplots(1, 3, figsize=(20, 8))

    scenarios = [
        ("current", "Current Placement", "#F44336"),
        ("uniform_optimized", "Uniform-Demand Optimized", "#2196F3"),
        ("persona_optimized", "Persona-Demand Optimized", "#4CAF50"),
    ]

    for ax, (key, title, color) in zip(axes, scenarios):
        # Draw all edges as background
        for u, v, data in graph.edges(data=True):
            ud = graph.nodes[u]
            vd = graph.nodes[v]
            ax.plot(
                [ud.get("x", 0), vd.get("x", 0)],
                [ud.get("y", 0), vd.get("y", 0)],
                color="#E0E0E0",
                linewidth=0.3,
                alpha=0.5,
            )

        # Draw campus zones
        for zone in CAMPUS_ZONES:
            ax.plot(zone.lon, zone.lat, "o", color="#9E9E9E", markersize=4, alpha=0.5)

        # Draw facilities
        placements = results[mode][key]
        for p in placements:
            ax.plot(
                p["lon"],
                p["lat"],
                "D",
                color=color,
                markersize=10,
                markeredgecolor="white",
                markeredgewidth=1.5,
                zorder=5,
            )
            # Draw 200m coverage radius (approximate)
            circle = plt.Circle(
                (p["lon"], p["lat"]),
                0.002,  # ~200m in degrees
                fill=False,
                color=color,
                linewidth=1,
                alpha=0.4,
            )
            ax.add_patch(circle)

        cov = results[mode].get(
            f"{key.split('_')[0]}_coverage", results[mode].get("current_coverage", 0)
        )
        if key == "current":
            cov = results[mode]["current_coverage"]
        elif key == "uniform_optimized":
            cov = results[mode]["uniform_coverage"]
        else:
            cov = results[mode]["persona_coverage"]

        ax.set_title(f"{title}\nCoverage: {cov:.3f}", fontsize=11)
        ax.set_aspect("equal")
        ax.set_xlabel("Longitude")
        if ax == axes[0]:
            ax.set_ylabel("Latitude")
        ax.grid(alpha=0.2)

    mode_label = mode.capitalize()
    if mode == "bicycle":
        mode_label = "Bike Station"
    elif mode == "scooter":
        mode_label = "Scooter Dock"
    elif mode == "car":
        mode_label = "Parking Lot"

    fig.suptitle(
        f"{mode_label} Placement: Current vs Uniform vs "
        f"Persona-Weighted Optimization\n"
        f"(Circles = 200m coverage radius, "
        f"Boğaziçi-calibrated personas, n=2000)",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    path = OUTPUT_DIR / f"fig_infra_placement_{mode}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def fig_demand_heatmap(
    personas: list[PersonaProfile],
) -> None:
    """Heatmap of mode preference by archetype."""
    from src.core.classifier import PersonaClassifier

    classifier = PersonaClassifier.default()

    archetype_prefs: dict[str, list[dict[str, float]]] = {}
    for persona in personas:
        result = classifier.classify(persona)
        name = result.archetype.name.replace("The ", "")
        _, prefs = derive_multimodal_weights(persona)
        archetype_prefs.setdefault(name, []).append(prefs)

    # Average preferences per archetype
    archetypes = sorted(archetype_prefs.keys())
    modes_display = ["walk", "bicycle", "scooter", "shuttle", "car"]
    matrix = np.zeros((len(archetypes), len(modes_display)))

    for i, arch in enumerate(archetypes):
        pref_list = archetype_prefs[arch]
        for j, mode in enumerate(modes_display):
            matrix[i, j] = np.mean([p.get(mode, 0) for p in pref_list])

    fig, ax = plt.subplots(figsize=(9, 6))
    im = ax.imshow(matrix, cmap="YlOrRd", aspect="auto")

    for i in range(len(archetypes)):
        for j in range(len(modes_display)):
            ax.text(
                j,
                i,
                f"{matrix[i, j]:.2f}",
                ha="center",
                va="center",
                fontsize=10,
                color="white" if matrix[i, j] > 0.25 else "black",
            )

    ax.set_xticks(range(len(modes_display)))
    ax.set_xticklabels([m.capitalize() for m in modes_display], fontsize=11)
    ax.set_yticks(range(len(archetypes)))
    ax.set_yticklabels(archetypes, fontsize=10)

    cbar = fig.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("Mode Preference (0-1)")

    ax.set_title(
        "Mode Preference by Persona Archetype\n(Boğaziçi-calibrated, n=2000 — WHO uses WHAT)",
        fontsize=12,
        fontweight="bold",
    )
    plt.tight_layout()
    path = OUTPUT_DIR / "fig_infra_archetype_mode_demand.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def fig_coverage_comparison(results: dict) -> None:
    """Bar chart comparing coverage across 3 scenarios."""
    modes = ["bicycle", "scooter", "car"]
    labels = ["Bike Stations", "Scooter Docks", "Parking Lots"]

    x = np.arange(len(modes))
    width = 0.25

    current = [results[m]["current_coverage"] for m in modes]
    uniform = [results[m]["uniform_coverage"] for m in modes]
    persona = [results[m]["persona_coverage"] for m in modes]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(x - width, current, width, label="Current", color="#F44336", edgecolor="white")
    ax.bar(x, uniform, width, label="Uniform-Demand Optimized", color="#2196F3", edgecolor="white")
    ax.bar(
        x + width,
        persona,
        width,
        label="Persona-Demand Optimized",
        color="#4CAF50",
        edgecolor="white",
    )

    for i in range(len(modes)):
        for j, (vals, offset) in enumerate([(current, -width), (uniform, 0), (persona, width)]):
            ax.text(i + offset, vals[i] + 0.01, f"{vals[i]:.3f}", ha="center", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Demand Coverage Score")
    ax.set_title(
        "Infrastructure Coverage: Current vs Uniform vs Persona-Weighted\n"
        "Persona optimization uses Boğaziçi personality distribution (46% Social Navigator, 42% Explorer)",
        fontsize=11,
    )
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_infra_coverage_comparison.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------


def generate_placement_report(results: dict) -> str:
    """Generate placement recommendation report with coordinates."""
    lines = []
    lines.append("# Persona-Driven Infrastructure Placement Recommendations\n")
    lines.append(
        "Based on Boğaziçi-calibrated personality distribution "
        "(n=26 Phase 1 → 2,000 synthetic agents)\n"
    )
    lines.append(
        "Population: 46% Social Navigator, 42% Explorer, "
        "8% Efficient Commuter, 4% Eco-Conscious, 0% Anxious Walker\n"
    )
    lines.append("---\n")

    for mode, label in [
        ("scooter", "E-Scooter Dock"),
        ("bicycle", "Bike Station"),
        ("car", "Parking Lot"),
    ]:
        r = results[mode]
        lines.append(f"\n## {label} Recommendations\n")
        lines.append(
            f"Current coverage: {r['current_coverage']:.3f} → "
            f"Persona-optimized: {r['persona_coverage']:.3f} "
            f"(+{(r['persona_coverage'] - r['current_coverage']) / max(r['current_coverage'], 0.001) * 100:.1f}%)\n"
        )

        lines.append("### Current Locations\n")
        lines.append("| # | Name | Lat | Lon | Demand Score |")
        lines.append("|---|------|-----|-----|-------------|")
        for i, p in enumerate(r["current"], 1):
            lines.append(
                f"| {i} | {p['name']} | {p['lat']:.6f} | {p['lon']:.6f} | {p['demand_score']:.4f} |"
            )

        lines.append("\n### Persona-Optimized Locations\n")
        lines.append("| # | Name | Lat | Lon | Demand Score | Rationale |")
        lines.append("|---|------|-----|-----|-------------|-----------|")
        for i, p in enumerate(r["persona_optimized"], 1):
            # Find nearest zone for rationale
            rationale = _get_rationale(p, mode)
            lines.append(
                f"| {i} | {p['name']} | {p['lat']:.6f} | "
                f"{p['lon']:.6f} | {p['demand_score']:.4f} | {rationale} |"
            )

        lines.append("")

    return "\n".join(lines)


def _get_rationale(placement: dict, mode: str) -> str:
    """Generate design rationale for a placement."""
    lat, lon = placement["lat"], placement["lon"]

    # Find nearest campus zone
    nearest_zone = None
    nearest_dist = float("inf")
    for zone in CAMPUS_ZONES:
        dist = _haversine_m(lat, lon, zone.lat, zone.lon)
        if dist < nearest_dist:
            nearest_dist = dist
            nearest_zone = zone

    if nearest_zone is None:
        return "Coverage optimization"

    zone_name = nearest_zone.name
    zone_type = nearest_zone.zone_type

    if mode == "scooter":
        return f"Near {zone_name} ({zone_type}) — high SS/E demand corridor"
    elif mode == "bicycle":
        return f"Near {zone_name} ({zone_type}) — flat-grade access point"
    else:
        return f"Near {zone_name} ({zone_type}) — entrance-proximate"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading graph and infrastructure...")
    graph = load_campus_graph(GRAPH_PATH)
    infra = load_infrastructure()

    print("Generating Boğaziçi-calibrated personas (n=2000)...")
    rng = np.random.default_rng(42)
    personas = generate_synthetic_personas(
        2000,
        rng=rng,
        means=BOGAZICI_MEANS,
        stds=BOGAZICI_STDS,
    )

    print("\nRunning 3-scenario placement optimization...")
    results = run_placement_optimization(graph, infra, personas)

    print("\nGenerating figures...")
    fig_demand_heatmap(personas)
    fig_coverage_comparison(results)
    for mode in ["scooter", "bicycle", "car"]:
        fig_placement_map(graph, results, mode, infra)

    print("\nGenerating placement report...")
    report = generate_placement_report(results)
    report_path = REPORT_DIR / "persona_placement_recommendations.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"  Saved {report_path}")

    # Save full results JSON
    json_path = REPORT_DIR / "persona_placement_results.json"
    with open(json_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Saved {json_path}")

    # Print key recommendations
    print("\n" + "=" * 65)
    print("PERSONA-DRIVEN PLACEMENT RECOMMENDATIONS")
    print("=" * 65)
    for mode in ["scooter", "bicycle", "car"]:
        r = results[mode]
        print(f"\n{mode.upper()} ({len(r['persona_optimized'])} facilities):")
        for p in r["persona_optimized"]:
            print(
                f"  ({p['lat']:.5f}, {p['lon']:.5f}) — {p['name']} [demand={p['demand_score']:.3f}]"
            )
    print("=" * 65)


if __name__ == "__main__":
    main()
