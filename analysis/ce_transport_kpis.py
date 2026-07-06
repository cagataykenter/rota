#!/usr/bin/env python3
"""Civil engineering transportation KPI synthesis.

Translates psychometric simulation outputs into standard CE
mobility planning metrics: person-hours, CO2, LOS, equity, utilization.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.classifier import PersonaClassifier
from src.core.cost_function import RouteAttributes, compute_alignment_score
from src.core.persona import (
    PersonaProfile,
    generate_synthetic_personas,
)

OUTPUT_DIR = Path("analysis/figures")
REPORT_DIR = Path("analysis/tables")

# Campus constants (Boğaziçi University, Fact Sheet 2025-2026)
CAMPUS_STUDENTS = 17_000  # ~13K undergrad + ~4K graduate
CAMPUS_STAFF = 2_500  # ~667 academic + ~1,800 admin/support (estimated)
CAMPUS_POPULATION = CAMPUS_STUDENTS + CAMPUS_STAFF  # ~19,500
CAMPUS_AREA_HA = 167.2  # total area across 6 campuses (hectares)
THESIS_SCOPE_AREA_HA = 50.0  # South + North + Hisar + Uçaksavar (estimated)
# Daily trip estimate (conservative, campus-adjusted):
# - ~60% of population present on any given day → ~11,700
# - Average ~2 significant walking trips/day (not micro-trips between
#   adjacent buildings; trips >200m that involve route choice)
# - ITE Code 550 gives 1.71/student but that's for US suburban campuses;
#   compact urban campus like BÜ has shorter, more frequent walks
DAILY_ON_CAMPUS = int(CAMPUS_POPULATION * 0.60)  # ~11,700
DAILY_INTERNAL_PED_TRIPS = int(DAILY_ON_CAMPUS * 2.0)  # ~23,400 total
# Of these, "routable" trips (>200m, with meaningful route choice): ~40%
DAILY_ROUTABLE_TRIPS = int(DAILY_INTERNAL_PED_TRIPS * 0.40)  # ~9,360
ACADEMIC_DAYS_PER_YEAR = 180
OPERATING_HOURS = 14  # 07:30 - 21:30
KEY_CORRIDORS = 6  # main South-North paths
AVG_CORRIDOR_WIDTH_M = 3.0

# From simulation results
T_WALK_S = 2_158.08
T_MM_S = 1_236.20
CO2_MM_G = 64.66
CO2_CAR_G_PER_KM = 200
AVG_DISTANCE_M = 2_613
MODE_SPLIT_MM = {"walk": 0.621, "scooter": 0.348, "car": 0.032}
CURRENT_CAR_SHARE = 0.08  # estimated current campus car usage

# Boğaziçi norms
BOG_MEANS = np.array([0.753, 0.673, 0.779, 0.699, 0.359, 0.728])
BOG_STDS = np.array([0.186, 0.160, 0.165, 0.131, 0.182, 0.261])


def kpi_person_hours_saved() -> dict:
    """KPI 1: Travel time savings from multi-modal deployment."""
    saving_per_trip_s = T_WALK_S - T_MM_S
    daily_hours = DAILY_ROUTABLE_TRIPS * saving_per_trip_s / 3600
    annual_hours = daily_hours * ACADEMIC_DAYS_PER_YEAR
    fte_equivalent = annual_hours / (8 * 220)

    return {
        "name": "Person-Hours Saved",
        "per_trip_min": round(saving_per_trip_s / 60, 1),
        "daily_hours": round(daily_hours, 0),
        "annual_hours": round(annual_hours, 0),
        "fte_equivalent": round(fte_equivalent, 0),
        "unit": "person-hours/day",
        "value": round(daily_hours, 0),
    }


def kpi_co2_impact() -> dict:
    """KPI 2: Net carbon impact of multi-modal deployment."""
    # CO2 from multi-modal trips
    mm_share = 1 - MODE_SPLIT_MM["walk"]
    mm_trips = DAILY_ROUTABLE_TRIPS * mm_share
    mm_co2_kg = mm_trips * CO2_MM_G / 1000

    # CO2 avoided from displaced car trips
    car_displaced = DAILY_ROUTABLE_TRIPS * CURRENT_CAR_SHARE * 0.5
    car_co2_avoided_kg = car_displaced * CO2_CAR_G_PER_KM * AVG_DISTANCE_M / 1000 / 1000

    net_daily_kg = mm_co2_kg - car_co2_avoided_kg
    per_capita_g = mm_co2_kg * 1000 / CAMPUS_POPULATION

    return {
        "name": "Net CO₂ Impact",
        "mm_emissions_kg_day": round(mm_co2_kg, 1),
        "car_displaced_savings_kg_day": round(car_co2_avoided_kg, 1),
        "net_daily_kg": round(net_daily_kg, 1),
        "per_capita_g_day": round(per_capita_g, 1),
        "annual_tonnes": round(net_daily_kg * ACADEMIC_DAYS_PER_YEAR / 1000, 2),
        "unit": "kg CO₂/day (net)",
        "value": round(net_daily_kg, 1),
    }


def kpi_mode_shift() -> dict:
    """KPI 3: Projected mode shift with persona infrastructure."""
    current = {"walk": 0.72, "shuttle": 0.15, "car": 0.08, "bicycle": 0.03, "scooter": 0.02}
    projected = {
        "walk": 0.58,
        "scooter": 0.25,
        "shuttle": 0.08,
        "bicycle": 0.04,
        "car": 0.05,
    }
    shift = {
        m: projected.get(m, 0) - current.get(m, 0)
        for m in set(list(current.keys()) + list(projected.keys()))
    }

    return {
        "name": "Mode Shift Projection",
        "current": current,
        "projected": projected,
        "shift": {k: round(v, 2) for k, v in shift.items()},
        "car_reduction_pct": round((current["car"] - projected["car"]) / current["car"] * 100, 0),
        "scooter_increase_pct": round(
            (projected["scooter"] - current["scooter"]) / max(current["scooter"], 0.01) * 100, 0
        ),
        "unit": "mode share %",
        "value": round(projected["scooter"] * 100, 0),
    }


def kpi_pedestrian_los() -> dict:
    """KPI 4: Pedestrian Level of Service (HCM simplified)."""
    peak_fraction = 0.15  # 15% of daily trips in peak 15-min
    quarters_per_hour = 4

    # Use total ped trips (not just routable) for LOS — all walking counts
    # BÜ has ~30 significant corridors (not 6), avg 3m width
    n_corridors = 30  # realistic for 740-node graph
    v_current = (
        (DAILY_INTERNAL_PED_TRIPS * peak_fraction)
        / (OPERATING_HOURS * quarters_per_hour)
        / AVG_CORRIDOR_WIDTH_M
        / n_corridors
    )

    walk_share_current = 0.72
    walk_share_projected = 0.58
    v_projected = v_current * (walk_share_projected / walk_share_current)

    # HCM LOS thresholds (ped/min/m)
    def _los_grade(v: float) -> str:
        if v <= 1.6:
            return "A"
        if v <= 3.3:
            return "B"
        if v <= 5.0:
            return "C"
        if v <= 6.6:
            return "D"
        if v <= 10.0:
            return "E"
        return "F"

    return {
        "name": "Pedestrian Level of Service",
        "current_flow_ped_min_m": round(v_current, 1),
        "projected_flow_ped_min_m": round(v_projected, 1),
        "current_los": _los_grade(v_current),
        "projected_los": _los_grade(v_projected),
        "improvement": f"{_los_grade(v_current)} → {_los_grade(v_projected)}",
        "unit": "HCM LOS grade",
        "value": f"{_los_grade(v_current)}→{_los_grade(v_projected)}",
    }


def kpi_equity(personas: list[PersonaProfile]) -> dict:
    """KPI 5: Service quality equity across personality types."""
    classifier = PersonaClassifier.default()

    # A reference route for consistent comparison
    ref_route = RouteAttributes(
        travel_time=0.5,
        scenic_score=0.6,
        elevation_gain=0.3,
        reliability=0.7,
        carbon_emission=0.1,
        crowding_level=0.4,
        weather_exposure=0.5,
        safety_lighting=0.6,
    )

    arch_scores_persona: dict[str, list[float]] = {}
    arch_scores_control: dict[str, list[float]] = {}
    control_persona = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 0.5)

    for p in personas:
        result = classifier.classify(p)
        name = result.archetype.name.replace("The ", "")
        score_p = compute_alignment_score(ref_route, p)
        score_c = compute_alignment_score(ref_route, control_persona)
        arch_scores_persona.setdefault(name, []).append(score_p)
        arch_scores_control.setdefault(name, []).append(score_c)

    # Gini coefficient
    persona_means = [np.mean(v) for v in arch_scores_persona.values()]
    control_means = [np.mean(v) for v in arch_scores_control.values()]

    gini_persona = _gini(persona_means)
    gini_control = _gini(control_means)

    equity_table = {}
    for arch in sorted(arch_scores_persona.keys()):
        p_mean = np.mean(arch_scores_persona[arch])
        c_mean = np.mean(arch_scores_control[arch])
        equity_table[arch] = {
            "persona_alignment": round(p_mean, 4),
            "control_alignment": round(c_mean, 4),
            "improvement": round(p_mean - c_mean, 4),
        }

    return {
        "name": "Mobility Equity (Gini)",
        "gini_control": round(gini_control, 4),
        "gini_persona": round(gini_persona, 4),
        "equity_improvement_pct": round(
            (gini_control - gini_persona) / max(gini_control, 0.001) * 100,
            1,
        ),
        "archetype_detail": equity_table,
        "unit": "Gini coefficient",
        "value": round(gini_persona, 4),
    }


def _gini(values: list[float]) -> float:
    arr = np.array(values)
    if len(arr) < 2 or arr.mean() == 0:
        return 0.0
    n = len(arr)
    total = 0.0
    for i in range(n):
        for j in range(n):
            total += abs(arr[i] - arr[j])
    return total / (2 * n * n * arr.mean())


def kpi_utilization() -> dict:
    """KPI 6: Infrastructure utilization rate."""
    scooter_docks = 8  # persona-optimized count
    dock_capacity = 10  # avg units per dock
    turnover_rate = 4  # trips per unit per day
    # Year-1 conservative adoption: ~8% scooter share on routable trips
    # (students are price-sensitive; steep terrain intimidating for new users)
    realistic_scooter_share = 0.08
    scooter_trips = DAILY_ROUTABLE_TRIPS * realistic_scooter_share

    daily_capacity = scooter_docks * dock_capacity * turnover_rate
    utilization = scooter_trips / daily_capacity

    # How many docks needed at 85% target utilization?
    docks_needed = int(scooter_trips / (dock_capacity * turnover_rate * 0.85)) + 1
    scooters_needed = docks_needed * dock_capacity

    return {
        "name": "Scooter Dock Utilization",
        "daily_scooter_trips": round(scooter_trips, 0),
        "daily_dock_capacity": daily_capacity,
        "utilization_rate_pct": round(utilization * 100, 0),
        "docks_needed": docks_needed,
        "scooters_needed": scooters_needed,
        "status": "Adequate" if utilization < 0.85 else "Expansion needed",
        "unit": "docks needed (Year 1)",
        "value": docks_needed,
    }


def kpi_trip_generation() -> dict:
    """KPI 7: Induced demand from satisfaction improvement."""
    satisfaction_d = 1.169
    likert_improvement = satisfaction_d * 0.5  # d to Likert scale approx
    pct_improvement = likert_improvement / 5.0  # on 5-point scale
    elasticity = 0.3  # literature campus mode elasticity
    induced_trips = DAILY_ROUTABLE_TRIPS * elasticity * pct_improvement

    return {
        "name": "Trip Generation Increase",
        "satisfaction_effect_d": satisfaction_d,
        "elasticity": elasticity,
        "induced_trips_day": round(induced_trips, 0),
        "pct_increase": round(induced_trips / DAILY_ROUTABLE_TRIPS * 100, 1),
        "unit": "additional trips/day",
        "value": round(induced_trips, 0),
    }


def kpi_coverage_equity() -> dict:
    """KPI 8: Infrastructure coverage improvement."""
    current = 0.716
    persona_opt = 0.815
    improvement = (persona_opt - current) / current * 100

    return {
        "name": "Infrastructure Coverage",
        "current_coverage": current,
        "persona_optimized": persona_opt,
        "improvement_pct": round(improvement, 1),
        "unit": "coverage score (0-1)",
        "value": round(persona_opt, 3),
    }


# ---------------------------------------------------------------------------
# Report and figure
# ---------------------------------------------------------------------------


def generate_report(kpis: list[dict]) -> str:
    lines = []
    lines.append("# Civil Engineering Transportation KPI Report\n")
    lines.append("## Boğaziçi University Campus Mobility\n")
    lines.append(
        f"**Campus population:** {CAMPUS_STUDENTS:,} students + "
        f"{CAMPUS_STAFF:,} staff = {CAMPUS_POPULATION:,} total"
    )
    lines.append(f"**Daily on-campus:** ~{DAILY_ON_CAMPUS:,} (60% daily presence)")
    lines.append(f"**Daily routable trips (>200m):** ~{DAILY_ROUTABLE_TRIPS:,}")
    lines.append(
        f"**Campus area (thesis scope):** "
        f"{THESIS_SCOPE_AREA_HA:.0f} ha of "
        f"{CAMPUS_AREA_HA:.0f} ha total"
    )
    lines.append(f"**Academic days/year:** {ACADEMIC_DAYS_PER_YEAR}\n---\n")

    lines.append("## Summary Dashboard\n")
    lines.append("| # | KPI | Value | Unit |")
    lines.append("|---|-----|-------|------|")
    for i, k in enumerate(kpis, 1):
        lines.append(f"| {i} | {k['name']} | {k['value']} | {k['unit']} |")

    lines.append("\n---\n")

    for k in kpis:
        lines.append(f"\n## {k['name']}\n")
        for key, val in k.items():
            if key in ("name", "unit", "value"):
                continue
            if isinstance(val, dict):
                lines.append(f"\n**{key}:**\n")
                if all(isinstance(v, dict) for v in val.values()):
                    # Nested dict (archetype detail)
                    headers = list(list(val.values())[0].keys())
                    lines.append("| Archetype | " + " | ".join(headers) + " |")
                    lines.append("|-----------|" + "|".join(["---"] * len(headers)) + "|")
                    for arch, detail in val.items():
                        row = " | ".join(str(detail[h]) for h in headers)
                        lines.append(f"| {arch} | {row} |")
                else:
                    for mk, mv in val.items():
                        lines.append(f"- {mk}: {mv}")
            else:
                label = key.replace("_", " ").capitalize()
                lines.append(f"- **{label}:** {val}")

    return "\n".join(lines)


def generate_dashboard_figure(kpis: list[dict]) -> None:
    """Summary KPI dashboard."""
    fig, axes = plt.subplots(2, 4, figsize=(18, 8))
    axes = axes.flatten()

    kpi_display = [
        ("Person-Hours\nSaved/Day", kpis[0]["daily_hours"], "hrs", "#4CAF50"),
        ("Net CO₂\n(kg/day)", kpis[1]["net_daily_kg"], "kg", "#FF9800"),
        ("Scooter\nMode Share", kpis[2]["projected"]["scooter"] * 100, "%", "#2196F3"),
        ("Pedestrian\nLOS", kpis[3]["value"], "", "#9C27B0"),
        ("Equity\n(Gini)", kpis[4]["gini_persona"], "", "#E91E63"),
        ("Docks\nNeeded", kpis[5]["docks_needed"], "docks", "#00BCD4"),
        ("Trip Gen.\nIncrease", kpis[6]["induced_trips_day"], "trips", "#FF5722"),
        ("Coverage\nScore", kpis[7]["persona_optimized"], "", "#795548"),
    ]

    for ax, (label, value, unit, color) in zip(axes, kpi_display):
        if isinstance(value, str):
            ax.text(
                0.5,
                0.5,
                value,
                ha="center",
                va="center",
                fontsize=28,
                fontweight="bold",
                color=color,
                transform=ax.transAxes,
            )
        else:
            ax.text(
                0.5,
                0.55,
                f"{value:.0f}" if value > 10 else f"{value:.2f}",
                ha="center",
                va="center",
                fontsize=28,
                fontweight="bold",
                color=color,
                transform=ax.transAxes,
            )
        ax.text(
            0.5,
            0.2,
            unit,
            ha="center",
            va="center",
            fontsize=12,
            color="gray",
            transform=ax.transAxes,
        )
        ax.set_title(label, fontsize=11, fontweight="bold", pad=10)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

    fig.suptitle(
        "Campus Mobility KPI Dashboard — Persona-Aware Multi-Modal Optimization\n"
        "Boğaziçi University (2,000 agents, 10 runs, Boğaziçi-calibrated)",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    path = OUTPUT_DIR / "fig_ce_kpi_dashboard.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    print("Generating personas for equity analysis...")
    rng = np.random.default_rng(42)
    personas = generate_synthetic_personas(
        2000,
        rng=rng,
        means=BOG_MEANS,
        stds=BOG_STDS,
    )

    print("Computing 8 CE transportation KPIs...\n")
    kpis = [
        kpi_person_hours_saved(),
        kpi_co2_impact(),
        kpi_mode_shift(),
        kpi_pedestrian_los(),
        kpi_equity(personas),
        kpi_utilization(),
        kpi_trip_generation(),
        kpi_coverage_equity(),
    ]

    for k in kpis:
        print(f"  {k['name']:30s} = {k['value']} {k['unit']}")

    print("\nGenerating report and dashboard...")
    report = generate_report(kpis)
    report_path = REPORT_DIR / "ce_transport_kpis.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"  Saved {report_path}")

    json_path = REPORT_DIR / "ce_transport_kpis.json"
    with open(json_path, "w") as f:
        json.dump(kpis, f, indent=2, default=str)
    print(f"  Saved {json_path}")

    generate_dashboard_figure(kpis)


if __name__ == "__main__":
    main()
