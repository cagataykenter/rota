"""Unit tests for campus demand model."""

from __future__ import annotations

import networkx as nx
import numpy as np

from src.agents.demand import (
    CAMPUS_ZONES,
    generate_daily_trips,
    snap_zone_to_node,
)


def _make_test_graph() -> nx.MultiDiGraph:
    """Create a simple connected graph for demand testing."""
    G = nx.MultiDiGraph()
    # Place nodes at various campus locations
    for i, zone in enumerate(CAMPUS_ZONES):
        G.add_node(i, x=zone.lon, y=zone.lat)
    # Connect them all
    for i in range(len(CAMPUS_ZONES)):
        for j in range(len(CAMPUS_ZONES)):
            if i != j:
                G.add_edge(
                    i,
                    j,
                    key=0,
                    length=100.0,
                    walk_time_s=80.0,
                    grade=0.0,
                    scenic_score=0.5,
                    highway="footway",
                )
    G.graph["crs"] = "EPSG:4326"
    return G


class TestSnapZoneToNode:
    def test_snaps_to_nearest(self) -> None:
        G = _make_test_graph()
        node = snap_zone_to_node(CAMPUS_ZONES[0], G)
        assert node == 0  # closest to first zone's coordinates


class TestGenerateDailyTrips:
    def test_generates_correct_count(self) -> None:
        G = _make_test_graph()
        trips = generate_daily_trips(
            G, n_agents=100, trips_per_agent=3, rng=np.random.default_rng(42)
        )
        assert len(trips) == 300

    def test_single_trip_per_agent(self) -> None:
        G = _make_test_graph()
        trips = generate_daily_trips(
            G, n_agents=50, trips_per_agent=1, rng=np.random.default_rng(42)
        )
        assert len(trips) == 50

    def test_trips_sorted_by_departure(self) -> None:
        G = _make_test_graph()
        trips = generate_daily_trips(
            G, n_agents=100, trips_per_agent=3, rng=np.random.default_rng(42)
        )
        times = [t.departure_minute for t in trips]
        assert times == sorted(times)

    def test_departure_times_in_range(self) -> None:
        G = _make_test_graph()
        trips = generate_daily_trips(
            G, n_agents=100, trips_per_agent=3, rng=np.random.default_rng(42)
        )
        for trip in trips:
            assert 7 * 60 <= trip.departure_minute <= 19 * 60

    def test_all_agent_ids_present(self) -> None:
        G = _make_test_graph()
        trips = generate_daily_trips(
            G, n_agents=50, trips_per_agent=3, rng=np.random.default_rng(42)
        )
        agent_ids = {t.agent_id for t in trips}
        assert agent_ids == set(range(50))

    def test_reproducible_with_seed(self) -> None:
        G = _make_test_graph()
        trips1 = generate_daily_trips(G, n_agents=50, rng=np.random.default_rng(42))
        trips2 = generate_daily_trips(G, n_agents=50, rng=np.random.default_rng(42))
        assert len(trips1) == len(trips2)
        for t1, t2 in zip(trips1, trips2, strict=False):
            assert t1.agent_id == t2.agent_id
            assert t1.departure_minute == t2.departure_minute
