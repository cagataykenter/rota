"""Campus demand model for agent O-D pair generation.

Generates realistic origin-destination pairs and departure times
based on Bogazici University class schedules and campus geography.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import networkx as nx
import numpy as np


# ---------------------------------------------------------------------------
# Campus zones and buildings
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class CampusZone:
    """A campus zone that can be an origin or destination."""

    name: str
    lat: float
    lon: float
    zone_type: str  # "academic", "dormitory", "social", "entrance"
    capacity: int   # relative weight for destination probability


# Bogazici University zones (from OSM data)
CAMPUS_ZONES = [
    # Academic buildings (high destination weight during class hours)
    CampusZone("Albert Long Hall", 41.0840, 29.0500, "academic", 200),
    CampusZone("Science Faculty", 41.0835, 29.0485, "academic", 300),
    CampusZone("Engineering Building", 41.0855, 29.0440, "academic", 400),
    CampusZone("North Campus Faculty", 41.0870, 29.0445, "academic", 350),
    CampusZone("Hisar Campus Building", 41.0890, 29.0510, "academic", 250),

    # Dormitories (high origin weight in morning, high dest at night)
    CampusZone("Superdorm", 41.0860, 29.0415, "dormitory", 500),
    CampusZone("North Dorms", 41.0875, 29.0430, "dormitory", 300),

    # Social / food (high destination at lunch)
    CampusZone("Cafeteria", 41.0845, 29.0470, "social", 400),
    CampusZone("Kilyos Cafe", 41.0830, 29.0505, "social", 150),

    # Campus entrances (origin for commuters)
    CampusZone("South Gate (Bebek)", 41.0790, 29.0495, "entrance", 500),
    CampusZone("North Gate (Hisarüstü)", 41.0900, 29.0420, "entrance", 300),
]


def snap_zone_to_node(zone: CampusZone, graph: nx.MultiDiGraph) -> int:
    """Find the nearest graph node to a campus zone."""
    best_node = None
    best_dist = float("inf")
    for n, d in graph.nodes(data=True):
        dx = float(d["x"]) - zone.lon
        dy = float(d["y"]) - zone.lat
        dist = dx * dx + dy * dy
        if dist < best_dist:
            best_dist = dist
            best_node = n
    return best_node  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Schedule templates
# ---------------------------------------------------------------------------

# Class periods (start_minute from midnight)
CLASS_PERIODS = [
    (8 * 60 + 30, "08:30"),   # first period
    (9 * 60 + 30, "09:30"),
    (10 * 60 + 30, "10:30"),
    (11 * 60 + 30, "11:30"),
    (13 * 60 + 0, "13:00"),   # after lunch
    (14 * 60 + 0, "14:00"),
    (15 * 60 + 0, "15:00"),
    (16 * 60 + 0, "16:00"),
]

# Departure time distributions by time of day
# (center_minute, std_minutes, probability_weight)
DEPARTURE_WAVES = [
    (8 * 60 + 0, 15, 0.25),    # morning rush to first class
    (9 * 60 + 20, 10, 0.10),   # between-class movement
    (10 * 60 + 20, 10, 0.08),
    (11 * 60 + 20, 10, 0.08),
    (12 * 60 + 0, 20, 0.15),   # lunch rush
    (12 * 60 + 50, 15, 0.10),  # post-lunch
    (14 * 60 + 0, 10, 0.08),   # afternoon classes
    (15 * 60 + 0, 10, 0.06),
    (16 * 60 + 50, 20, 0.10),  # end-of-day departure
]


# ---------------------------------------------------------------------------
# Trip generation
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class Trip:
    """A single agent trip with origin, destination, and departure time."""

    agent_id: int
    origin_node: int
    dest_node: int
    origin_zone: str
    dest_zone: str
    departure_minute: int  # minutes from midnight


def generate_daily_trips(
    graph: nx.MultiDiGraph,
    n_agents: int = 2000,
    trips_per_agent: int = 3,
    *,
    rng: np.random.Generator | None = None,
) -> list[Trip]:
    """Generate a day's worth of trips for all agents.

    Each agent makes `trips_per_agent` trips per day:
    - Trip 1: origin (dormitory/entrance) → academic
    - Trip 2: academic → social (lunch)
    - Trip 3: social/academic → dormitory/entrance (return)

    Args:
        graph: Campus graph for node snapping.
        n_agents: Number of agents.
        trips_per_agent: Trips per agent per day.
        rng: Random number generator.

    Returns:
        List of Trip objects sorted by departure time.
    """
    if rng is None:
        rng = np.random.default_rng()

    # Snap zones to graph nodes (filter to largest component)
    largest_cc = max(nx.weakly_connected_components(graph), key=len)
    sub = graph.subgraph(largest_cc)

    zone_nodes: dict[str, int] = {}
    for zone in CAMPUS_ZONES:
        zone_nodes[zone.name] = snap_zone_to_node(zone, sub)

    # Categorize zones
    origins = [z for z in CAMPUS_ZONES if z.zone_type in ("dormitory", "entrance")]
    academics = [z for z in CAMPUS_ZONES if z.zone_type == "academic"]
    socials = [z for z in CAMPUS_ZONES if z.zone_type == "social"]
    returns = [z for z in CAMPUS_ZONES if z.zone_type in ("dormitory", "entrance")]

    origin_probs = _normalize_weights([z.capacity for z in origins])
    academic_probs = _normalize_weights([z.capacity for z in academics])
    social_probs = _normalize_weights([z.capacity for z in socials])
    return_probs = _normalize_weights([z.capacity for z in returns])

    trips: list[Trip] = []

    for agent_id in range(n_agents):
        # Assign home zone
        home_zone = origins[rng.choice(len(origins), p=origin_probs)]
        home_node = zone_nodes[home_zone.name]

        # Trip 1: home → academic (morning)
        acad_zone = academics[rng.choice(len(academics), p=academic_probs)]
        dep1 = _sample_departure(rng, center=8 * 60, std=20, lo=7 * 60 + 30, hi=9 * 60)
        trips.append(Trip(
            agent_id=agent_id,
            origin_node=home_node,
            dest_node=zone_nodes[acad_zone.name],
            origin_zone=home_zone.name,
            dest_zone=acad_zone.name,
            departure_minute=dep1,
        ))

        if trips_per_agent >= 2:
            # Trip 2: academic → social (lunch)
            soc_zone = socials[rng.choice(len(socials), p=social_probs)]
            dep2 = _sample_departure(rng, center=12 * 60, std=20, lo=11 * 60 + 30, hi=13 * 60)
            trips.append(Trip(
                agent_id=agent_id,
                origin_node=zone_nodes[acad_zone.name],
                dest_node=zone_nodes[soc_zone.name],
                origin_zone=acad_zone.name,
                dest_zone=soc_zone.name,
                departure_minute=dep2,
            ))

        if trips_per_agent >= 3:
            # Trip 3: return home (evening)
            dep3 = _sample_departure(rng, center=17 * 60, std=30, lo=15 * 60, hi=18 * 60 + 30)
            last_origin = soc_zone if trips_per_agent >= 2 else acad_zone
            ret_zone = returns[rng.choice(len(returns), p=return_probs)]
            trips.append(Trip(
                agent_id=agent_id,
                origin_node=zone_nodes[last_origin.name],
                dest_node=zone_nodes[ret_zone.name],
                origin_zone=last_origin.name,
                dest_zone=ret_zone.name,
                departure_minute=dep3,
            ))

    trips.sort(key=lambda t: t.departure_minute)
    return trips


def _normalize_weights(weights: list[int]) -> np.ndarray:
    """Normalize integer weights to probability distribution."""
    arr = np.array(weights, dtype=float)
    return arr / arr.sum()


def _sample_departure(
    rng: np.random.Generator,
    center: int,
    std: int,
    lo: int,
    hi: int,
) -> int:
    """Sample a departure time (minutes from midnight), clipped to [lo, hi]."""
    t = rng.normal(center, std)
    return int(np.clip(t, lo, hi))
