"""Campus demand model for agent O-D pair generation.

Generates realistic origin-destination pairs and departure times
based on Bogazici University class schedules and campus geography.
"""

from __future__ import annotations

from dataclasses import dataclass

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
    capacity: int  # relative weight for destination probability


# Bogazici University zones
# Coordinates from harita.bogazici.edu.tr (verified 2026-03-26)
CAMPUS_ZONES = [
    # Academic buildings (high destination weight during class hours)
    CampusZone("Albert Long Hall", 41.08305, 29.05260, "academic", 200),
    CampusZone("Anderson Hall", 41.08377, 29.05130, "academic", 300),
    CampusZone("Science & Engineering", 41.08589, 29.04519, "academic", 400),
    CampusZone("Faculty of Education", 41.08669, 29.04433, "academic", 350),
    CampusZone("Hisar A Block", 41.08864, 29.05131, "academic", 250),
    # Dormitories (high origin weight in morning, high dest at night)
    CampusZone("Hamlin Hall", 41.08320, 29.05307, "dormitory", 500),
    CampusZone("III. North Dorm", 41.08749, 29.04321, "dormitory", 300),
    # Social / food (high destination at lunch)
    CampusZone("Orta Kantin", 41.08375, 29.05303, "social", 400),
    CampusZone("BURC Student Center", 41.08514, 29.05386, "social", 150),
    # Campus entrances (origin for commuters)
    CampusZone("Bebek Gate", 41.08006, 29.05041, "entrance", 500),
    CampusZone("North Gate", 41.08513, 29.04439, "entrance", 300),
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
    (8 * 60 + 30, "08:30"),  # first period
    (9 * 60 + 30, "09:30"),
    (10 * 60 + 30, "10:30"),
    (11 * 60 + 30, "11:30"),
    (13 * 60 + 0, "13:00"),  # after lunch
    (14 * 60 + 0, "14:00"),
    (15 * 60 + 0, "15:00"),
    (16 * 60 + 0, "16:00"),
]

# Departure time distributions by time of day
# (center_minute, std_minutes, probability_weight)
DEPARTURE_WAVES = [
    (8 * 60 + 0, 15, 0.25),  # morning rush to first class
    (9 * 60 + 20, 10, 0.10),  # between-class movement
    (10 * 60 + 20, 10, 0.08),
    (11 * 60 + 20, 10, 0.08),
    (12 * 60 + 0, 20, 0.15),  # lunch rush
    (12 * 60 + 50, 15, 0.10),  # post-lunch
    (14 * 60 + 0, 10, 0.08),  # afternoon classes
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


def _prepare_zone_pools(
    graph: nx.MultiDiGraph,
) -> tuple[dict[str, int], dict[str, tuple[list[CampusZone], np.ndarray]]]:
    """Snap zones to graph nodes and group by type with probability weights."""
    largest_cc = max(nx.weakly_connected_components(graph), key=len)
    sub = graph.subgraph(largest_cc)

    zone_nodes: dict[str, int] = {}
    for zone in CAMPUS_ZONES:
        zone_nodes[zone.name] = snap_zone_to_node(zone, sub)

    pools: dict[str, tuple[list[CampusZone], np.ndarray]] = {}
    for zone_type in ("origin", "academic", "social", "return"):
        if zone_type in ("origin", "return"):
            zones = [z for z in CAMPUS_ZONES if z.zone_type in ("dormitory", "entrance")]
        else:
            zones = [z for z in CAMPUS_ZONES if z.zone_type == zone_type]
        pools[zone_type] = (zones, _normalize_weights([z.capacity for z in zones]))

    return zone_nodes, pools


def _generate_agent_trips(
    agent_id: int,
    trips_per_agent: int,
    zone_nodes: dict[str, int],
    pools: dict[str, tuple[list[CampusZone], np.ndarray]],
    rng: np.random.Generator,
) -> list[Trip]:
    """Generate trips for a single agent."""
    origins, origin_p = pools["origin"]
    academics, academic_p = pools["academic"]
    socials, social_p = pools["social"]
    returns, return_p = pools["return"]

    home_zone = origins[rng.choice(len(origins), p=origin_p)]
    acad_zone = academics[rng.choice(len(academics), p=academic_p)]

    trips = [
        Trip(
            agent_id=agent_id,
            origin_node=zone_nodes[home_zone.name],
            dest_node=zone_nodes[acad_zone.name],
            origin_zone=home_zone.name,
            dest_zone=acad_zone.name,
            departure_minute=_sample_departure(rng, center=480, std=20, lo=450, hi=540),
        )
    ]

    soc_zone = acad_zone  # default if no trip 2
    if trips_per_agent >= 2:
        soc_zone = socials[rng.choice(len(socials), p=social_p)]
        trips.append(
            Trip(
                agent_id=agent_id,
                origin_node=zone_nodes[acad_zone.name],
                dest_node=zone_nodes[soc_zone.name],
                origin_zone=acad_zone.name,
                dest_zone=soc_zone.name,
                departure_minute=_sample_departure(rng, center=720, std=20, lo=690, hi=780),
            )
        )

    if trips_per_agent >= 3:
        last_origin = soc_zone if trips_per_agent >= 2 else acad_zone
        ret_zone = returns[rng.choice(len(returns), p=return_p)]
        trips.append(
            Trip(
                agent_id=agent_id,
                origin_node=zone_nodes[last_origin.name],
                dest_node=zone_nodes[ret_zone.name],
                origin_zone=last_origin.name,
                dest_zone=ret_zone.name,
                departure_minute=_sample_departure(rng, center=1020, std=30, lo=900, hi=1110),
            )
        )

    return trips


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

    zone_nodes, pools = _prepare_zone_pools(graph)
    trips: list[Trip] = []

    for agent_id in range(n_agents):
        trips.extend(
            _generate_agent_trips(
                agent_id,
                trips_per_agent,
                zone_nodes,
                pools,
                rng,
            )
        )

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
