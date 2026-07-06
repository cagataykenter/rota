"""Fleet rebalancing simulation model.

Simulates campus fleet (scooters + shuttles) with two rebalancing strategies:
- Demand-density: rebalance based on historical demand counts per zone
- Persona-predictive: rebalance based on predicted persona cluster demand
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import numpy as np

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCOOTER_SPEED_MS = 3.50  # m/s (~12.6 km/h)
SHUTTLE_SPEED_MS = 8.33  # m/s (~30 km/h)
WALK_SPEED_MS = 1.25  # m/s (~4.5 km/h)

# Campus zones (simplified from demand.py)
ZONE_NAMES = [
    "South_Entrance",
    "North_Entrance",
    "Library",
    "Engineering",
    "Science",
    "Social_Sciences",
    "Dormitories",
    "Cafeteria",
    "Sports",
    "Parking",
]

# Zone demand weights (rush hour fractions)
ZONE_DEMAND_WEIGHTS = np.array(
    [
        0.15,
        0.10,
        0.12,
        0.15,
        0.12,
        0.10,
        0.08,
        0.08,
        0.05,
        0.05,
    ]
)

# Inter-zone distances (meters), simplified 10×10 symmetric
_DIST = np.array(
    [
        [0, 1200, 400, 500, 600, 350, 900, 300, 800, 100],
        [1200, 0, 800, 700, 600, 850, 300, 900, 400, 1100],
        [400, 800, 0, 300, 350, 200, 600, 200, 500, 350],
        [500, 700, 300, 0, 250, 400, 500, 350, 400, 450],
        [600, 600, 350, 250, 0, 300, 400, 400, 350, 550],
        [350, 850, 200, 400, 300, 0, 700, 150, 600, 300],
        [900, 300, 600, 500, 400, 700, 0, 700, 200, 850],
        [300, 900, 200, 350, 400, 150, 700, 0, 550, 250],
        [800, 400, 500, 400, 350, 600, 200, 550, 0, 750],
        [100, 1100, 350, 450, 550, 300, 850, 250, 750, 0],
    ]
)


# ---------------------------------------------------------------------------
# Vehicle & Trip
# ---------------------------------------------------------------------------


@dataclass
class Vehicle:
    """A fleet vehicle (scooter or shuttle)."""

    vehicle_id: int
    vehicle_type: str  # "scooter" or "shuttle"
    zone: int  # current zone index
    available: bool = True
    trips_served: int = 0
    total_idle_s: float = 0.0
    total_travel_s: float = 0.0


@dataclass
class TripRequest:
    """A user's trip request."""

    user_id: int
    origin_zone: int
    dest_zone: int
    request_time: float  # seconds into simulation
    persona_cluster: int  # 0-4 archetype
    wait_time_s: float = 0.0
    served: bool = False


# ---------------------------------------------------------------------------
# Rebalancing strategies
# ---------------------------------------------------------------------------


def rebalance_demand_density(
    vehicles: list[Vehicle],
    zone_demand: np.ndarray,
    rng: np.random.Generator,
) -> None:
    """Move idle vehicles toward zones with highest unfulfilled demand."""
    idle = [v for v in vehicles if v.available]
    if not idle:
        return

    # Zone supply: count vehicles per zone
    supply = np.zeros(len(ZONE_NAMES))
    for v in vehicles:
        supply[v.zone] += 1

    # Deficit: demand - supply
    deficit = zone_demand - supply
    target_zones = np.argsort(deficit)[::-1]  # highest deficit first

    for v in idle:
        # Move to zone with highest deficit
        if deficit[v.zone] >= 0:
            continue  # zone already has enough
        best = target_zones[0]
        if deficit[best] > 0:
            v.zone = int(best)
            deficit[best] -= 1


def rebalance_persona_predictive(
    vehicles: list[Vehicle],
    zone_demand: np.ndarray,
    cluster_zone_probs: np.ndarray,
    upcoming_clusters: np.ndarray,
    rng: np.random.Generator,
) -> None:
    """Predict demand by persona cluster and pre-position vehicles."""
    idle = [v for v in vehicles if v.available]
    if not idle:
        return

    # Predict demand distribution from upcoming persona clusters
    predicted = np.zeros(len(ZONE_NAMES))
    for cluster_id in upcoming_clusters:
        predicted += cluster_zone_probs[cluster_id]
    predicted = predicted / (predicted.sum() + 1e-10)

    # Current supply
    supply = np.zeros(len(ZONE_NAMES))
    for v in vehicles:
        supply[v.zone] += 1

    # Deficit based on predicted demand
    deficit = predicted * len(upcoming_clusters) - supply
    target_zones = np.argsort(deficit)[::-1]

    for v in idle:
        if deficit[v.zone] >= 0:
            continue
        best = target_zones[0]
        if deficit[best] > 0:
            v.zone = int(best)
            deficit[best] -= 1


# ---------------------------------------------------------------------------
# Fleet simulation
# ---------------------------------------------------------------------------

# Cluster-zone preference matrix (5 clusters × 10 zones)
# Rows: Efficient, Explorer, Anxious, Social, Eco-Conscious
CLUSTER_ZONE_PROBS = np.array(
    [
        [0.15, 0.15, 0.15, 0.20, 0.15, 0.05, 0.05, 0.05, 0.03, 0.02],
        [0.05, 0.05, 0.10, 0.10, 0.10, 0.10, 0.05, 0.10, 0.20, 0.15],
        [0.10, 0.05, 0.20, 0.10, 0.10, 0.15, 0.15, 0.05, 0.05, 0.05],
        [0.05, 0.10, 0.10, 0.10, 0.05, 0.10, 0.10, 0.20, 0.10, 0.10],
        [0.10, 0.10, 0.15, 0.10, 0.15, 0.10, 0.05, 0.10, 0.10, 0.05],
    ]
)


@dataclass
class FleetSimResult:
    """Result from a single fleet simulation run."""

    condition: str
    run_id: int
    seed: int
    avg_wait_time_s: float
    std_wait_time_s: float
    total_trips_served: int
    total_trips_requested: int
    avg_idle_time_s: float
    zone_idle_counts: list[float]
    elapsed_s: float = 0.0


def run_fleet_simulation(
    n_scooters: int = 30,
    n_shuttles: int = 5,
    n_users: int = 500,
    sim_duration_s: float = 36000.0,  # 10 hours
    rebalance_mode: str = "demand_density",
    seed: int = 42,
) -> FleetSimResult:
    """Run one fleet rebalancing simulation."""
    import time as time_mod

    start_wall = time_mod.monotonic()
    rng = np.random.default_rng(seed)

    # Initialize vehicles
    vehicles: list[Vehicle] = []
    for i in range(n_scooters):
        zone = rng.integers(0, len(ZONE_NAMES))
        vehicles.append(Vehicle(i, "scooter", int(zone)))
    for i in range(n_shuttles):
        zone = rng.integers(0, len(ZONE_NAMES))
        vehicles.append(Vehicle(n_scooters + i, "shuttle", int(zone)))

    # Generate trip requests distributed over simulation time
    requests: list[TripRequest] = []
    for uid in range(n_users):
        cluster = rng.integers(0, 5)
        origin = rng.choice(len(ZONE_NAMES), p=CLUSTER_ZONE_PROBS[cluster])
        dest_probs = ZONE_DEMAND_WEIGHTS.copy()
        dest_probs[origin] = 0
        dest_probs = dest_probs / dest_probs.sum()
        dest = rng.choice(len(ZONE_NAMES), p=dest_probs)
        req_time = rng.uniform(0, sim_duration_s * 0.9)
        requests.append(TripRequest(uid, int(origin), int(dest), req_time, int(cluster)))

    requests.sort(key=lambda r: r.request_time)

    # Zone idle tracking
    zone_idle_s = np.zeros(len(ZONE_NAMES))

    # Simulation loop (event-based)
    current_time = 0.0
    rebalance_interval = 600.0  # 10 minutes
    next_rebalance = rebalance_interval
    req_idx = 0

    while current_time < sim_duration_s:
        # Process requests at current time
        while req_idx < len(requests) and requests[req_idx].request_time <= current_time:
            req = requests[req_idx]
            req_idx += 1

            # Find nearest available vehicle in same zone
            best_v = None
            best_dist = float("inf")
            for v in vehicles:
                if not v.available:
                    continue
                dist = _DIST[req.origin_zone, v.zone]
                if dist < best_dist:
                    best_dist = dist
                    best_v = v

            if best_v is not None:
                speed = SCOOTER_SPEED_MS if best_v.vehicle_type == "scooter" else SHUTTLE_SPEED_MS
                pickup_time = best_dist / speed
                trip_dist = _DIST[req.origin_zone, req.dest_zone]
                trip_time = trip_dist / speed

                req.wait_time_s = pickup_time
                req.served = True
                best_v.available = False
                best_v.trips_served += 1
                best_v.total_travel_s += pickup_time + trip_time

                # Schedule vehicle return (simplified)
                best_v.zone = req.dest_zone
                best_v.available = True  # instant return for simplicity

        # Rebalance
        if current_time >= next_rebalance:
            # Count recent demand by zone
            recent = [
                r
                for r in requests
                if r.request_time > current_time - 1800 and r.request_time <= current_time
            ]
            zone_demand = np.zeros(len(ZONE_NAMES))
            for r in recent:
                zone_demand[r.origin_zone] += 1

            if rebalance_mode == "demand_density":
                rebalance_demand_density(vehicles, zone_demand, rng)
            elif rebalance_mode == "persona_predictive":
                upcoming = [
                    r for r in requests if current_time < r.request_time <= current_time + 1800
                ]
                upcoming_clusters = (
                    np.array([r.persona_cluster for r in upcoming]) if upcoming else np.array([0])
                )
                rebalance_persona_predictive(
                    vehicles,
                    zone_demand,
                    CLUSTER_ZONE_PROBS,
                    upcoming_clusters,
                    rng,
                )

            next_rebalance = current_time + rebalance_interval

        # Track idle time
        for v in vehicles:
            if v.available:
                zone_idle_s[v.zone] += 60  # 1-min tick
                v.total_idle_s += 60

        current_time += 60  # 1-minute ticks

    # Compute results
    served = [r for r in requests if r.served]
    wait_times = [r.wait_time_s for r in served]

    elapsed = time_mod.monotonic() - start_wall

    return FleetSimResult(
        condition=rebalance_mode,
        run_id=0,
        seed=seed,
        avg_wait_time_s=float(np.mean(wait_times)) if wait_times else 0.0,
        std_wait_time_s=float(np.std(wait_times)) if wait_times else 0.0,
        total_trips_served=len(served),
        total_trips_requested=len(requests),
        avg_idle_time_s=float(np.mean([v.total_idle_s for v in vehicles])),
        zone_idle_counts=zone_idle_s.tolist(),
        elapsed_s=elapsed,
    )
