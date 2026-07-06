"""Unit tests for fleet rebalancing simulation model."""

from __future__ import annotations

import numpy as np

from simulation.models.fleet_model import (
    CLUSTER_ZONE_PROBS,
    ZONE_NAMES,
    FleetSimResult,
    TripRequest,
    Vehicle,
    rebalance_demand_density,
    rebalance_persona_predictive,
    run_fleet_simulation,
)

# ---------------------------------------------------------------------------
# Vehicle dataclass
# ---------------------------------------------------------------------------


class TestVehicle:
    def test_vehicle_defaults_available(self) -> None:
        v = Vehicle(vehicle_id=0, vehicle_type="scooter", zone=3)
        assert v.available is True
        assert v.trips_served == 0
        assert v.total_idle_s == 0.0
        assert v.total_travel_s == 0.0

    def test_vehicle_type_stored(self) -> None:
        scooter = Vehicle(0, "scooter", 1)
        shuttle = Vehicle(1, "shuttle", 2)
        assert scooter.vehicle_type == "scooter"
        assert shuttle.vehicle_type == "shuttle"

    def test_vehicle_zone_assignment(self) -> None:
        v = Vehicle(vehicle_id=5, vehicle_type="scooter", zone=7)
        assert v.zone == 7
        v.zone = 3
        assert v.zone == 3


class TestTripRequest:
    def test_trip_request_defaults_unserved(self) -> None:
        tr = TripRequest(
            user_id=0,
            origin_zone=1,
            dest_zone=5,
            request_time=100.0,
            persona_cluster=2,
        )
        assert tr.served is False
        assert tr.wait_time_s == 0.0

    def test_trip_request_fields(self) -> None:
        tr = TripRequest(
            user_id=42,
            origin_zone=3,
            dest_zone=7,
            request_time=600.0,
            persona_cluster=4,
        )
        assert tr.user_id == 42
        assert tr.persona_cluster == 4


# ---------------------------------------------------------------------------
# Rebalancing strategies
# ---------------------------------------------------------------------------


class TestRebalanceDemandDensity:
    def test_no_idle_vehicles_noop(self) -> None:
        vehicles = [Vehicle(0, "scooter", 0, available=False)]
        demand = np.array([5.0] + [0.0] * 9)
        rng = np.random.default_rng(42)
        rebalance_demand_density(vehicles, demand, rng)
        assert vehicles[0].zone == 0  # unchanged

    def test_moves_vehicle_to_high_demand_zone(self) -> None:
        """Vehicle in low-demand zone moves to high-demand zone."""
        vehicles = [
            Vehicle(0, "scooter", 0, available=True),
            Vehicle(1, "scooter", 0, available=True),
            Vehicle(2, "scooter", 0, available=True),
        ]
        demand = np.zeros(len(ZONE_NAMES))
        demand[5] = 10.0  # zone 5 has high demand
        rng = np.random.default_rng(42)
        rebalance_demand_density(vehicles, demand, rng)
        zones_after = [v.zone for v in vehicles]
        assert 5 in zones_after

    def test_vehicle_stays_if_zone_has_demand(self) -> None:
        """Vehicle stays when its zone has equal or more demand than supply."""
        vehicles = [Vehicle(0, "scooter", 3, available=True)]
        demand = np.zeros(len(ZONE_NAMES))
        demand[3] = 5.0  # high demand in vehicle's zone
        rng = np.random.default_rng(42)
        rebalance_demand_density(vehicles, demand, rng)
        assert vehicles[0].zone == 3


class TestRebalancePersonaPredictive:
    def test_no_idle_vehicles_noop(self) -> None:
        vehicles = [Vehicle(0, "shuttle", 2, available=False)]
        demand = np.ones(len(ZONE_NAMES))
        clusters = np.array([0, 1, 2])
        rng = np.random.default_rng(42)
        rebalance_persona_predictive(
            vehicles,
            demand,
            CLUSTER_ZONE_PROBS,
            clusters,
            rng,
        )
        assert vehicles[0].zone == 2  # unchanged

    def test_uses_cluster_probs_for_prediction(self) -> None:
        """Vehicles rebalance toward zones predicted by persona clusters."""
        vehicles = [Vehicle(i, "scooter", 0, available=True) for i in range(5)]
        demand = np.zeros(len(ZONE_NAMES))
        # All upcoming are cluster 1 (Explorer) — prefers zones 8, 9
        clusters = np.array([1, 1, 1, 1, 1])
        rng = np.random.default_rng(42)
        rebalance_persona_predictive(
            vehicles,
            demand,
            CLUSTER_ZONE_PROBS,
            clusters,
            rng,
        )
        zones_after = {v.zone for v in vehicles}
        # At least some vehicles should have moved away from zone 0
        assert len(zones_after) > 1 or 0 not in zones_after


# ---------------------------------------------------------------------------
# Fleet simulation (small scale)
# ---------------------------------------------------------------------------


class TestRunFleetSimulation:
    def test_returns_fleet_sim_result(self) -> None:
        result = run_fleet_simulation(
            n_scooters=3,
            n_shuttles=2,
            n_users=20,
            sim_duration_s=600.0,
            seed=42,
        )
        assert isinstance(result, FleetSimResult)

    def test_result_fields_populated(self) -> None:
        result = run_fleet_simulation(
            n_scooters=3,
            n_shuttles=2,
            n_users=20,
            sim_duration_s=600.0,
            seed=42,
        )
        assert result.condition == "demand_density"
        assert result.seed == 42
        assert result.total_trips_requested == 20
        assert result.total_trips_served >= 0
        assert result.avg_wait_time_s >= 0.0
        assert result.elapsed_s > 0.0

    def test_zone_idle_counts_length(self) -> None:
        result = run_fleet_simulation(
            n_scooters=3,
            n_shuttles=2,
            n_users=10,
            sim_duration_s=300.0,
            seed=42,
        )
        assert len(result.zone_idle_counts) == len(ZONE_NAMES)

    def test_persona_predictive_mode(self) -> None:
        result = run_fleet_simulation(
            n_scooters=3,
            n_shuttles=2,
            n_users=20,
            sim_duration_s=600.0,
            rebalance_mode="persona_predictive",
            seed=42,
        )
        assert result.condition == "persona_predictive"
        assert result.total_trips_served >= 0

    def test_deterministic_with_same_seed(self) -> None:
        r1 = run_fleet_simulation(
            n_scooters=3,
            n_shuttles=2,
            n_users=20,
            sim_duration_s=600.0,
            seed=99,
        )
        r2 = run_fleet_simulation(
            n_scooters=3,
            n_shuttles=2,
            n_users=20,
            sim_duration_s=600.0,
            seed=99,
        )
        assert r1.total_trips_served == r2.total_trips_served
        assert r1.avg_wait_time_s == r2.avg_wait_time_s

    def test_different_seeds_produce_different_results(self) -> None:
        r1 = run_fleet_simulation(
            n_scooters=5,
            n_shuttles=2,
            n_users=50,
            sim_duration_s=1800.0,
            seed=1,
        )
        r2 = run_fleet_simulation(
            n_scooters=5,
            n_shuttles=2,
            n_users=50,
            sim_duration_s=1800.0,
            seed=2,
        )
        # At least one metric should differ
        assert (
            r1.avg_wait_time_s != r2.avg_wait_time_s
            or r1.total_trips_served != r2.total_trips_served
        )


class TestStrategyComparison:
    def test_both_strategies_serve_trips(self) -> None:
        dd = run_fleet_simulation(
            n_scooters=5,
            n_shuttles=2,
            n_users=30,
            sim_duration_s=1200.0,
            rebalance_mode="demand_density",
            seed=42,
        )
        pp = run_fleet_simulation(
            n_scooters=5,
            n_shuttles=2,
            n_users=30,
            sim_duration_s=1200.0,
            rebalance_mode="persona_predictive",
            seed=42,
        )
        assert dd.total_trips_served > 0
        assert pp.total_trips_served > 0

    def test_wait_times_are_nonnegative(self) -> None:
        for mode in ("demand_density", "persona_predictive"):
            result = run_fleet_simulation(
                n_scooters=5,
                n_shuttles=2,
                n_users=30,
                sim_duration_s=1200.0,
                rebalance_mode=mode,
                seed=42,
            )
            assert result.avg_wait_time_s >= 0.0
            assert result.std_wait_time_s >= 0.0
